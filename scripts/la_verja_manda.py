"""
LA VERJA MANDA: la vuelta mira la verja de CI y, si no esta en verde,
corre en MODO SEGURO (05/12/2026, hito 3).

POR QUE

    La verja entera (`scripts/run_validation_gate.py`) va dentro de
    cada vuelta y tarda 3-5 minutos. Desde el 01/10, 8 de las 12
    vueltas rojas las tumbo ELLA (reloj real, disco, huella de 3.11
    frente a 3.13), no Pepe: y una verja roja salta V10, el once, la
    caja, todo. El plan del hito 3 la pasa a CI (`verja.yml`, en cada
    push a main que toque src/, scripts/, config/ o .github/) y la
    vuelta solo pregunta el veredicto:

        verde                    la vuelta corre como siempre.
        rojo, en curso o no hay  MODO SEGURO (`BORDALAS_MODO_SEGURO=1`
                                 en `GITHUB_ENV`): el once de 11, las
                                 cancelaciones, la racha y las ventas
                                 de reparacion de caja SI; pujas y
                                 ventas especulativas NO. Ver
                                 `src/biwenger/write_client.py`.

    Mejor una vuelta que cuida el once con codigo sin verificar que
    ninguna vuelta: el once y la caja son los 55-65 puntos.

QUE COMMIT SE MIRA

    No el HEAD: casi siempre es de «bordalas-ciclo» (los libros, cada
    hora), y esos empujones con GITHUB_TOKEN no lanzan workflows. Se
    mira el ULTIMO COMMIT DE CODIGO: el mas reciente de main que toca
    `src/`, `config/` o `.github/` y no es del bot. Y se busca la
    ultima corrida de `verja.yml` en main que LO INCLUYA (su mismo sha
    o uno posterior que lo contenga: un push de varios commits solo
    lanza la verja en el ultimo).

    En curso: se espera como mucho `ESPERA_MAXIMA` (5 min), mirando
    cada `CADA` segundos. Si sigue en curso, modo seguro.

    NUNCA LANZA. Cualquier fallo (red, permisos, respuesta rara) es
    «no se sabe», y no saber no es verde: modo seguro, y se dice por
    que.

EN LA DUDA, SEGURO, TAMBIEN SI EL PASO SE CORTA (revision del 05/12)

    El paso tiene `timeout-minutes: 7` y `continue-on-error`: si el
    script se pasara del tope, el runner lo mata y la vuelta sigue. Por
    eso, encendido, lo PRIMERO que hace es apuntar
    `BORDALAS_MODO_SEGURO=1` en `GITHUB_ENV`, y solo con el veredicto
    VERDE añade despues `BORDALAS_MODO_SEGURO=0` (en `GITHUB_ENV` manda
    la ultima linea; "0" no es encendido con el patron de la casa). Y
    todo el script tiene ademas un tope de reloj (`TOPE_TOTAL`, 6 min):
    pasado, ni una peticion mas y modo seguro.

INERTE SIN SU INTERRUPTOR

    Solo hace algo con `BORDALAS_LA_VERJA_MANDA` puesto (el patron de
    la casa: 1/true/si/yes). Sin el: ni una peticion, ni una linea en
    `GITHUB_ENV`. El paso del workflow ademas no corre si la variable
    no existe.

USO (en el workflow de la vuelta)

    GITHUB_TOKEN=... python scripts/la_verja_manda.py
"""

from __future__ import annotations

import json
import os
import sys
import time

from datetime import datetime


# El interruptor de este paso. Lo lee este script (y el `if:` del paso).
INTERRUPTOR = "BORDALAS_LA_VERJA_MANDA"

# Lo que este paso enciende para el resto de la vuelta.
MODO_SEGURO = "BORDALAS_MODO_SEGURO"

# El workflow de la verja en CI.
WORKFLOW = "verja.yml"

# Lo que cuenta como codigo: un commit que toca algo de aqui puede
# cambiar lo que Pepe hace.
CARPETAS_DE_CODIGO = ("src", "config", ".github")

# El bot que guarda los libros cada hora (`scripts/guardar_los_libros.py`
# lo commitea con este nombre). Sus commits no son codigo.
EL_BOT = "bordalas-ciclo"

ESPERA_MAXIMA = 300

CADA = 20

# Cuantas corridas de la verja se comparan, como mucho, contra el commit.
CORRIDAS = 20

# El tope de reloj de todo el script, por debajo de los 7 min del paso
# (`timeout-minutes: 7`): pasado, no se hace ni una peticion mas y la
# vuelta va en modo seguro. Cada peticion tiene ademas su tope de 20 s.
TOPE_TOTAL = 360


def encendido(entorno=None) -> bool:
    """El interruptor, con el patron de la casa. Nunca lanza."""

    try:
        e = os.environ if entorno is None else entorno
        return str(e.get(INTERRUPTOR, "")).strip().lower() in {
            "1", "true", "si", "yes",
        }
    except Exception:                               # noqa: BLE001
        return False


def _pedir_de_verdad(url: str, token: str) -> dict | list:
    """GET a la API de GitHub. Lanza si falla: quien llama lo recoge."""

    import urllib.request

    peticion = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "la-verja-manda",
        },
    )

    with urllib.request.urlopen(peticion, timeout=20) as respuesta:
        return json.loads(respuesta.read().decode("utf-8"))


def _cuando(commit: dict) -> str:
    c = (commit or {}).get("commit") or {}
    return str(
        ((c.get("committer") or {}).get("date"))
        or ((c.get("author") or {}).get("date"))
        or ""
    )


def _es_del_bot(commit: dict) -> bool:
    c = (commit or {}).get("commit") or {}
    nombres = {
        str((c.get("author") or {}).get("name") or ""),
        str((c.get("committer") or {}).get("name") or ""),
    }
    return EL_BOT in nombres


def el_ultimo_commit_de_codigo(pedir, api: str, repo: str, rama: str) -> dict | None:
    """
    El commit mas reciente de `rama` que toca `CARPETAS_DE_CODIGO` y no es
    del bot. `{"sha", "cuando"}` o None si no hay. Lanza si la API falla.
    """

    candidatos = []

    for carpeta in CARPETAS_DE_CODIGO:
        lista = pedir(
            f"{api}/repos/{repo}/commits?sha={rama}&path={carpeta}&per_page=30"
        )

        for commit in lista if isinstance(lista, list) else []:
            if not isinstance(commit, dict) or not commit.get("sha"):
                continue
            if _es_del_bot(commit):
                continue
            candidatos.append(
                {"sha": str(commit["sha"]), "cuando": _cuando(commit)}
            )
            break

    if not candidatos:
        return None

    # Fechas ISO de GitHub (UTC, «Z»): ordenan bien como texto.
    return max(candidatos, key=lambda c: c["cuando"])


def la_corrida_que_lo_incluye(pedir, api: str, repo: str, rama: str, sha: str) -> dict | None:
    """
    La corrida mas reciente de `verja.yml` en `rama` cuyo arbol incluye
    `sha` (el mismo commit o uno posterior que lo contiene). None si no
    hay. Lanza si la API falla.
    """

    datos = pedir(
        f"{api}/repos/{repo}/actions/workflows/{WORKFLOW}/runs"
        f"?branch={rama}&per_page={CORRIDAS}"
    )

    corridas = [
        r for r in ((datos or {}).get("workflow_runs") or [])
        if isinstance(r, dict) and r.get("head_sha")
    ]

    corridas.sort(key=lambda r: str(r.get("created_at") or ""), reverse=True)

    for corrida in corridas:

        if corrida["head_sha"] == sha:
            return corrida

        comparado = pedir(
            f"{api}/repos/{repo}/compare/{sha}...{corrida['head_sha']}"
        )

        if str((comparado or {}).get("status")) in {"ahead", "identical"}:
            return corrida

    return None


def _la_corrida(pedir, api: str, repo: str, run_id) -> dict:
    return pedir(f"{api}/repos/{repo}/actions/runs/{run_id}") or {}


class _SinTiempo(Exception):
    """Se acabo el tope de reloj del script: ni una peticion mas."""


def decidir(
    pedir,
    api: str,
    repo: str,
    rama: str = "main",
    dormir=time.sleep,
    reloj=time.monotonic,
    espera_maxima: int = ESPERA_MAXIMA,
    cada: int = CADA,
    tope_total: int = TOPE_TOTAL,
) -> dict:
    """
    El veredicto de la verja para el codigo de esta vuelta.

        {"seguro": bool, "motivo": str, "sha": ..., "corrida": ...}

    `seguro` True = la vuelta corre en modo seguro. Nunca lanza: si algo
    falla, seguro. Pasados `tope_total` segundos desde que se llama, ni
    una peticion mas: seguro (`SIN_TIEMPO`).
    """

    salida = {"seguro": True, "motivo": None, "sha": None, "corrida": None}

    try:
        inicio = reloj()
        pedir_sin_tope = pedir

        def pedir(url):
            if reloj() - inicio >= tope_total:
                raise _SinTiempo(
                    f"{tope_total} s sin veredicto; no se pide {url}"
                )
            return pedir_sin_tope(url)

        commit = el_ultimo_commit_de_codigo(pedir, api, repo, rama)

        if commit is None:
            salida["motivo"] = (
                "NO_HAY_COMMIT: no se encontro ningun commit de codigo "
                "en main"
            )
            return salida

        salida["sha"] = commit["sha"]

        corrida = la_corrida_que_lo_incluye(
            pedir, api, repo, rama, commit["sha"]
        )

        if corrida is None:
            salida["motivo"] = (
                f"NO_HAY_VERJA: ninguna corrida de {WORKFLOW} incluye "
                f"{commit['sha'][:8]}"
            )
            return salida

        empezo = reloj()

        while str(corrida.get("status")) != "completed":

            if reloj() - empezo >= espera_maxima:
                salida["corrida"] = corrida.get("id")
                salida["motivo"] = (
                    f"EN_CURSO: la verja de {commit['sha'][:8]} sigue "
                    f"«{corrida.get('status')}» tras {espera_maxima} s"
                )
                return salida

            dormir(cada)
            corrida = _la_corrida(pedir, api, repo, corrida.get("id"))

        salida["corrida"] = corrida.get("id")

        if str(corrida.get("conclusion")) == "success":
            salida["seguro"] = False
            salida["motivo"] = (
                f"VERDE: la verja de {commit['sha'][:8]} paso "
                f"(corrida {corrida.get('id')})"
            )
            return salida

        salida["motivo"] = (
            f"ROJA: la verja de {commit['sha'][:8]} acabo "
            f"«{corrida.get('conclusion')}» (corrida {corrida.get('id')})"
        )
        return salida

    except _SinTiempo as error:
        salida["seguro"] = True
        salida["motivo"] = f"SIN_TIEMPO: {error}"
        return salida

    except Exception as error:                      # noqa: BLE001
        salida["seguro"] = True
        salida["motivo"] = (
            f"NO_SE_SABE: {type(error).__name__}: {error}"
        )
        return salida


def _anadir(ruta_env: str | None, valor: str) -> bool:
    """Añade `BORDALAS_MODO_SEGURO=<valor>` al `GITHUB_ENV`. Nunca lanza."""

    try:
        if not ruta_env:
            return False

        with open(ruta_env, "a", encoding="utf-8") as fichero:
            fichero.write(f"{MODO_SEGURO}={valor}\n")

        return True

    except Exception:                               # noqa: BLE001
        return False


def de_entrada(ruta_env: str | None) -> bool:
    """
    Lo primero, encendido y antes de preguntar nada:
    `BORDALAS_MODO_SEGURO=1` al `GITHUB_ENV`. Si el paso se corta (el
    tope del runner), la vuelta va en modo seguro. Nunca lanza.
    """

    return _anadir(ruta_env, "1")


def apuntar(veredicto: dict, ruta_env: str | None) -> bool:
    """
    El veredicto al `GITHUB_ENV` de la vuelta, detras de la linea de
    `de_entrada`. Solo con el VERDE (`seguro` False),
    `BORDALAS_MODO_SEGURO=0`, que manda por ser la ultima. Con
    cualquier otro veredicto (o uno que no se entiende),
    `BORDALAS_MODO_SEGURO=1` otra vez, por si no se pudo apuntar de
    entrada. Nunca lanza.
    """

    try:
        verde = (
            isinstance(veredicto, dict)
            and veredicto.get("seguro") is False
        )
    except Exception:                               # noqa: BLE001
        verde = False

    return _anadir(ruta_env, "0" if verde else "1")


def main(entorno=None, pedir=None, dormir=time.sleep, reloj=time.monotonic) -> int:
    """Siempre devuelve 0: este paso no puede tumbar la vuelta."""

    e = os.environ if entorno is None else entorno

    if not encendido(e):
        print(f"LA VERJA MANDA: apagado ({INTERRUPTOR}); no se mira nada.")
        return 0

    # En la duda, seguro: antes de la primera peticion. Si el paso se
    # corta, esta es la linea que queda en `GITHUB_ENV`.
    de_entrada(e.get("GITHUB_ENV"))

    try:
        api = str(e.get("GITHUB_API_URL") or "https://api.github.com").rstrip("/")
        repo = str(e.get("GITHUB_REPOSITORY") or "")
        token = str(e.get("GITHUB_TOKEN") or "")

        if pedir is None:
            def pedir(url):
                return _pedir_de_verdad(url, token)

        if not repo:
            veredicto = {
                "seguro": True,
                "motivo": "NO_SE_SABE: falta GITHUB_REPOSITORY",
            }
        else:
            veredicto = decidir(pedir, api, repo, "main", dormir, reloj)

    except Exception as error:                      # noqa: BLE001
        veredicto = {
            "seguro": True,
            "motivo": f"NO_SE_SABE: {type(error).__name__}: {error}",
        }

    escrito = apuntar(veredicto, e.get("GITHUB_ENV"))

    try:
        hora = datetime.now().astimezone().isoformat(timespec="seconds")
    except Exception:                               # noqa: BLE001
        hora = "?"

    if veredicto.get("seguro"):
        print(
            f"::warning::MODO SEGURO en esta vuelta ({hora}): "
            f"{veredicto.get('motivo')}"
        )
        print(
            f"  {MODO_SEGURO}=1 "
            + ("apuntado en GITHUB_ENV." if escrito else "NO se pudo apuntar.")
        )
    else:
        print(f"LA VERJA MANDA ({hora}): {veredicto.get('motivo')}")
        print(
            f"  {MODO_SEGURO}=0 "
            + ("apuntado en GITHUB_ENV (manda sobre el 1 de entrada)."
               if escrito else
               "NO se pudo apuntar: la vuelta ira en modo seguro.")
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
