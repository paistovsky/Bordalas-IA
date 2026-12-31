"""
EL PANEL SI CAE LA VUELTA (30/12/2026, V7).

LO QUE PASO

    Desde el 30/12 a las 00:07 UTC (01:07 de Madrid) todas las vueltas de
    produccion caen en `BiwengerClient.login()` con «403 Client Error:
    Forbidden» (Biwenger contesta {"status":403,"message":"Not allowed"}).
    El paso «Run Bordalas V10 PRODUCTION» falla y GitHub se salta los que
    vienen detras, entre ellos «Build Sala de Operaciones telemetry» (el
    panel, con las entradas de docs/EL-PANEL-DEL-GESTOR.json) y «Update
    Cloudflare dashboard» (la subida de status.json al KV). El panel web
    del dueño se queda congelado en la ultima vuelta buena, SIN AVISO, y
    tampoco ve las entradas urgentes que apunta el gestor.

    Esto NO se salta el bloqueo de Biwenger: ni cabeceras, ni User-Agent,
    ni otra forma de entrar. Hace que SE VEA.

QUE HACE (con `BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA`, que nace APAGADO)

    1. LA VUELTA CAIDA. `login()` y `get_account()` (src/biwenger/client.py,
       el paso «login» y el paso «cuenta») llaman a `apuntar_la_caida`
       cuando Biwenger no deja entrar, y `select_league()` a
       `apuntar_que_entra` cuando se ha entrado de verdad: token, cuenta y
       liga (arreglo de la revision del 30/12: con el token solo, un 403 en
       GET /account dejaba el libro en `ok`). Queda en
       data/telemetry/la_vuelta_caida.json: hora UTC y de Madrid, paso,
       codigo HTTP, mensaje (sin credenciales, como mucho 200 caracteres),
       desde cuando falla y cuantas vueltas seguidas. Al primer entrar bueno
       se pone en `ok`, con la ultima caida dentro; con `ok` ya puesto no se
       reescribe, para que las vueltas buenas no hagan un commit cada una.
       Durante una caida SI hay un commit por cada vuelta caida: cambian la
       hora y `seguidas`, y eso es lo que el libro tiene que llevar. Es un
       libro (src/estado/los_libros.py): la cache de la vuelta no se guarda
       cuando el job sale rojo, asi que solo git lo lleva de una vuelta
       caida a la siguiente.

       SOLO APUNTA LA VUELTA DE VERDAD (arreglo del 30/12). El login no es
       solo de V10: la verja de produccion corre ANTES de V10, en el mismo
       arbol y con los mismos interruptores, y una de sus sondas
       (`scripts/contar_peticiones_del_ciclo.py`, por `test_peticiones_v1`)
       hace un login de mentira que sale bien. Con el libro en `caida`, esa
       sonda lo ponia en `ok`: la verja salia roja («escribe en los libros
       de Pepe»), V10 no corria (tampoco la primera vuelta en que Biwenger
       volviera a dejar entrar) y `seguidas` volvia a 1 en cada vuelta. Por
       eso `apuntar_*` solo actuan si el proceso es la vuelta: lo marca
       `esta_es_la_vuelta()`, que solo llama el bloque `__main__` de
       src/v10_full_autonomous_live.py (`python -m ...` en el YAML). Un
       login de una prueba, de una sonda o de un script a mano no toca el
       libro. Y la sonda, por si acaso, lleva el libro a su carpeta
       temporal.

       Un 429 que no cede (`LimiteDePeticiones`) no es una vuelta caida: V10
       se retira con 0 y el job sale verde. No se apunta. Y un libro en
       `caida` de hace mas de `HORAS_DE_UNA_CAIDA_VIEJA` horas (el
       interruptor se apago a media caida y se volvio a encender dias
       despues) no se sigue contando: empieza una caida nueva.

    2. EL PANEL. Un paso de bordalas-live.yml, justo despues de V10 y solo
       si algo ha fallado (`if: failure()`), corre este modulo dos veces:

         --antes      si no hay dashboard/data/status.json en el arbol (la
                      cache de la vuelta no guarda dashboard/data: medido en
                      el YAML del 30/12), deja la bandera PIDE y el paso lee
                      el status.json que hay en Cloudflare, el de la ultima
                      vuelta buena (o el de la ultima caida, que lo lleva
                      dentro).
         sin nada     parte del status.json del arbol; si no hay, del de
                      Cloudflare; si Cloudflare dice que no tiene ninguno,
                      de uno minimo valido para el panel. Si Cloudflare no
                      contesta (red, permiso, formato) NO se sube nada: un
                      minimo subido por un fallo de lectura pisaria el panel
                      entero de la ultima vuelta buena, y las vueltas caidas
                      siguientes partirian de ese minimo. Le pone ARRIBA DEL
                      TODO, en las alarmas de
                      INICIO, una URGENTE: «La vuelta de las HH:MM no pudo
                      entrar en Biwenger (HTTP 403). Los datos son de la
                      última vuelta buena, HH:MM.»; refresca `gestor` con las
                      entradas de docs/EL-PANEL-DEL-GESTOR.json (el mismo
                      `el_parte_del_gestor` del tablon); marca los datos como
                      viejos y deja la bandera SUBE (si el panel del gestor
                      no se puede leer, se quedan las entradas que traia la
                      base). El paso, solo con SUBE,
                      sube status.json al KV con el mismo comando de «Update
                      Cloudflare dashboard».

       `meta.generated_at` NO SE TOCA: sigue siendo la hora de la ultima
       vuelta buena, y la cabecera del panel («Última vuelta de Pepe») se
       pone roja sola a las 3 h. Si la vuelta se cayo por otra cosa (la
       verja, un secreto que falta) y no en el login de esta vuelta, el
       aviso lo dice asi: «se cayó antes de montar el panel»; y si el libro
       sigue en caida de una vuelta anterior reciente (menos de
       `HORAS_DE_UNA_CAIDA_VIEJA`, y despues de la ultima vuelta buena), lo
       añade: «La última vuelta que llegó a Biwenger (a las HH:MM) no pudo
       entrar (HTTP 403)...», con la cuenta de vueltas seguidas.

       LA CUENTA NO CHOCA CON LA ULTIMA VUELTA BUENA. Si el libro empezo a
       contar mucho despues de la ultima vuelta buena (mas de
       `HORAS_ENTRE_VUELTAS`: se encendio con la caida ya en marcha, o hubo
       vueltas que no llegaron al login), su `desde` no es el inicio de la
       caida, y el aviso no dice «desde las HH:MM» como si lo fuera: dice
       «No entra desde la última vuelta buena (este aviso cuenta desde las
       HH:MM: N vueltas seguidas)».

       LA RACHA (31/12/2026, V8). Con `BORDALAS_LA_ALARMA_DE_LA_RACHA`
       (apagado), detras de este aviso van «Pepe lleva N h sin entrar en
       Biwenger» y «El cobro de la racha de hoy no se ha hecho»
       (src/telemetry/la_alarma_de_la_racha.py, `_con_la_alarma_de_la_racha`).
       Apagado, el panel es el de siempre, byte a byte.

APAGADO = MAIN

    Apagado, `apuntar_la_caida` y `apuntar_que_entra` no leen ni escriben
    nada, y el modulo sale 0 sin leer ni escribir nada (con y sin
    `--antes`): sin PIDE no se lee Cloudflare y sin SUBE no se sube nada.
    El paso del YAML solo corre si algo fallo antes. El login, apagado,
    hace las mismas peticiones, lanza la misma excepcion y deja el mismo
    token que en main: la huella de 1.500 estados de mentira es la de
    origin/main (d0e4e940). Lo unico que cambia sin interruptor es la
    linea del log «Biwenger no deja entrar: HTTP 403 «Not allowed»», que
    no cambia nada mas (ver `src/biwenger/client.py`).

NUNCA ROMPE LA VUELTA

    Todo atrapa y apunta: `apuntar_*` nunca lanzan (y el login los llama
    dentro de un `try`, despues de haberse guardado la excepcion de
    Biwenger, que es la que sube), y el modulo sale 0 pase lo que pase.
    El paso del YAML va con `continue-on-error`, `|| true` y un tope de 4
    minutos (`timeout-minutes`), para que un wrangler colgado no se coma
    la vuelta y «Guardar los libros» llegue siempre a correr. Y ninguna
    prueba ni sonda de la verja toca el libro de verdad (ver arriba).

AL ENCENDERLO

    La linea en el `env` del YAML, el paso 0 (`python
    scripts/run_validation_gate.py --paso-0`) y, en el mismo commit, dar
    la vuelta a `test_nace_apagado_no_va_en_el_yaml` de
    src/analysis/test_el_panel_si_cae_la_vuelta_v1.py (pasa a
    `test_encendido_va_en_el_yaml`, assert ENV in yaml), como se hizo con
    NO_PISA. El comentario del paso del YAML no nombra el interruptor.
"""

from __future__ import annotations

import json
import os
import re
import sys

from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo

    MADRID = ZoneInfo("Europe/Madrid")
except Exception:                                   # noqa: BLE001
    MADRID = timezone(timedelta(hours=1))


ENV = "BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA"


def activo() -> bool:
    """Si el panel se monta cuando cae la vuelta. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {
            "1", "true", "yes", "si", "sí", "on"}
    except Exception:                               # noqa: BLE001
        return False


# Si este proceso es la vuelta de produccion (V10). Solo entonces
# `apuntar_*` tocan el libro: ver «SOLO APUNTA LA VUELTA DE VERDAD».
ES_LA_VUELTA = False


def esta_es_la_vuelta() -> None:
    """La llama SOLO el bloque `__main__` de src/v10_full_autonomous_live.py,
    antes de la vuelta. No lee ni escribe nada (apagado, `apuntar_*` siguen
    sin hacer nada). Nunca lanza."""
    global ES_LA_VUELTA
    ES_LA_VUELTA = True


# Rutas relativas, como los libros y el panel (`dashboard_state`): el job
# corre en la raiz del repo, y el paso del YAML y wrangler las nombran
# igual. Las pruebas pasan las suyas.
LA_VUELTA_CAIDA = Path("data") / "telemetry" / "la_vuelta_caida.json"
# El panel va fuera de data/ (no es un libro: lo rehace cada vuelta). Se
# arma con `Path(a, b, c)` y no con `/` porque el censo de los libros
# (`los_libros.escritos_por_el_codigo`) busca «data/» en cualquier parte de
# la ruta y leeria «dashboard/data/status.json» como un libro «data/status.json».
EL_PANEL = Path("dashboard", "data", "status.json")
PIDE = Path("data") / "telemetry" / "el_panel_si_cae_la_vuelta.pide"
SUBE = Path("data") / "telemetry" / "el_panel_si_cae_la_vuelta.sube"
LA_DE_KV = Path("data") / "telemetry" / "el_panel_si_cae_la_vuelta.de_kv.json"
# La foto de V10 de la ultima vuelta buena (la cache de la vuelta la
# restaura): su hora es la de la ultima vuelta buena cuando no hay panel.
LA_ULTIMA_V10 = Path("data") / "trading" / "v10_full_autonomous_status.json"

CAIDA = "caida"
OK = "ok"
VERSION = 1

TIPO = "la_vuelta_caida"
CLAVE = f"{TIPO}:"
URGENTE = "urgente"
MAX_MENSAJE = 200

# Una caida apuntada en el login es «de esta vuelta» si lleva su misma
# vuelta de GitHub (run id y intento) o, sin ella, si es de hace menos de
# esto (la vuelta tiene un tope de 30 min).
MINUTOS_DE_LA_MISMA_VUELTA = 45

# Una caida apuntada hace mas de esto no se sigue: empieza otra. Entre dos
# vueltas seguidas nunca pasan mas de 3 h (la mas larga, de 04:50 a 07:15
# de Madrid; ver la cabecera de bordalas-live.yml).
HORAS_DE_UNA_CAIDA_VIEJA = 6

# Si el `desde` del libro es posterior a la ultima vuelta buena en mas de
# esto (las 3 h entre dos vueltas y la media hora de tope de una vuelta), el
# libro no vio el principio de la caida: no se cuenta «desde» como si lo
# fuera (ver LA CUENTA NO CHOCA CON LA ULTIMA VUELTA BUENA).
HORAS_ENTRE_VUELTAS = 3.5

_EMAIL = re.compile(r"[^\s@\"'«»<>()]+@[^\s@\"'«»<>()]+\.[A-Za-z]{2,}")


# ============================================================
# AYUDAS (nunca lanzan)
# ============================================================

def _utc(t=None) -> datetime:
    if t is None:
        return datetime.now(timezone.utc)
    if t.tzinfo is None:
        return t.replace(tzinfo=timezone.utc)
    return t.astimezone(timezone.utc)


def _iso_utc(t) -> str | None:
    try:
        return _utc(t).isoformat(timespec="seconds").replace("+00:00", "Z")
    except Exception:                               # noqa: BLE001
        return None


def _iso_madrid(t) -> str | None:
    try:
        return _utc(t).astimezone(MADRID).isoformat(timespec="seconds")
    except Exception:                               # noqa: BLE001
        return None


def _hora(valor) -> datetime | None:
    """Una hora ISO con zona (UTC si no la lleva). None si no se lee."""
    try:
        if not valor:
            return None
        t = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
        return _utc(t)
    except Exception:                               # noqa: BLE001
        return None


def _hora_de_madrid(valor) -> datetime | None:
    """Una hora ISO SIN zona es hora de Madrid (la `generated_at` del
    panel); con zona, la suya. None si no se lee."""
    try:
        if not valor:
            return None
        t = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=MADRID)
        return t.astimezone(timezone.utc)
    except Exception:                               # noqa: BLE001
        return None


def _hhmm(t) -> str:
    try:
        return _utc(t).astimezone(MADRID).strftime("%H:%M")
    except Exception:                               # noqa: BLE001
        return "?"


def _mismo_dia(t, respecto) -> bool | None:
    """Si `t` es del mismo dia de Madrid que `respecto` (None si no se sabe)."""
    try:
        return _utc(t).astimezone(MADRID).date() == _utc(respecto).astimezone(MADRID).date()
    except Exception:                               # noqa: BLE001
        return None


def _el_dia(t) -> str:
    try:
        return _utc(t).astimezone(MADRID).strftime("%d/%m")
    except Exception:                               # noqa: BLE001
        return "?"


def _a_las(t, respecto) -> str:
    """«a las 01:07» el mismo dia de Madrid que `respecto`; si no, «el
    29/12 a las 01:07»."""
    if _mismo_dia(t, respecto) is False:
        return f"el {_el_dia(t)} a las {_hhmm(t)}"
    return f"a las {_hhmm(t)}"


def _desde(t, respecto) -> str:
    """«desde las 01:07» o «desde el 29/12 a las 01:07»."""
    if _mismo_dia(t, respecto) is False:
        return f"desde el {_el_dia(t)} a las {_hhmm(t)}"
    return f"desde las {_hhmm(t)}"


def _la_de(t, respecto) -> str:
    """«01:07» o «del 29/12 a las 01:07» (detras de «la última vuelta
    buena,»)."""
    if _mismo_dia(t, respecto) is False:
        return f"del {_el_dia(t)} a las {_hhmm(t)}"
    return _hhmm(t)


def limpio(texto) -> str | None:
    """Una linea, sin emails y como mucho `MAX_MENSAJE` caracteres."""
    try:
        if texto is None:
            return None
        t = " ".join(str(texto).split())
        t = _EMAIL.sub("***", t)
        return t[:MAX_MENSAJE]
    except Exception:                               # noqa: BLE001
        return None


def _leer(ruta) -> dict | None:
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
        return datos if isinstance(datos, dict) else None
    except Exception:                               # noqa: BLE001
        return None


def _escribir(ruta, datos, *, sangria=2) -> None:
    """Escribe entero o nada (fichero aparte y `replace`)."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(ruta.name + ".tmp")
    try:
        if isinstance(datos, str):
            tmp.write_text(datos, encoding="utf-8")
        else:
            tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=sangria) + "\n",
                           encoding="utf-8")
        os.replace(tmp, ruta)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def la_vuelta(entorno=None) -> str | None:
    """La vuelta de GitHub (`run id.intento`), o None fuera de Actions."""
    try:
        entorno = os.environ if entorno is None else entorno
        run = str(entorno.get("GITHUB_RUN_ID") or "").strip()
        if not run:
            return None
        intento = str(entorno.get("GITHUB_RUN_ATTEMPT") or "1").strip() or "1"
        return f"{run}.{intento}"
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 1. LA VUELTA CAIDA (la llama el login)
# ============================================================

def apuntar_la_caida(paso, codigo, mensaje, *, ruta=None, ahora=None,
                     entorno=None) -> dict | None:
    """
    Apunta que esta vuelta no pudo entrar. Apagado, o si el proceso no es
    la vuelta (`esta_es_la_vuelta`), no lee ni escribe nada y devuelve
    None. Encendido devuelve la fila escrita (None si no pudo). Nunca
    lanza: lo que falle se dice en una linea y la vuelta sigue (la
    excepcion que sube es la de Biwenger, no esta).
    """
    if not activo() or not ES_LA_VUELTA:
        return None
    try:
        ruta = Path(ruta or LA_VUELTA_CAIDA)
        ahora = _utc(ahora)
        vuelta = la_vuelta(entorno)
        antes = _leer(ruta) or {}
        # Una caida de hace mas de HORAS_DE_UNA_CAIDA_VIEJA (o sin hora que
        # se lea) no se sigue: esta empieza otra.
        hora_antes = _hora(antes.get("hora_utc"))
        seguida = bool(
            antes.get("estado") == CAIDA and hora_antes is not None
            and (ahora - hora_antes).total_seconds() <= HORAS_DE_UNA_CAIDA_VIEJA * 3600)
        misma = bool(seguida and vuelta is not None and antes.get("vuelta") == vuelta)
        desde = (_hora(antes.get("desde_utc")) if seguida else None) or ahora
        try:
            seguidas = int(antes.get("seguidas") or 1) if seguida else 0
        except (TypeError, ValueError):
            seguidas = 1
        if not misma:
            seguidas += 1
        try:
            intentos = int(antes.get("intentos_en_la_vuelta") or 1) + 1 if misma else 1
        except (TypeError, ValueError):
            intentos = 1
        try:
            codigo = int(codigo) if codigo is not None else None
        except (TypeError, ValueError):
            codigo = None
        fila = {
            "version": VERSION,
            "estado": CAIDA,
            "paso": limpio(paso) or "?",
            "codigo": codigo,
            "mensaje": limpio(mensaje),
            "hora_utc": _iso_utc(ahora),
            "hora_madrid": _iso_madrid(ahora),
            "desde_utc": _iso_utc(desde),
            "desde_madrid": _iso_madrid(desde),
            "seguidas": seguidas,
            "vuelta": vuelta,
            "intentos_en_la_vuelta": intentos,
        }
        _escribir(ruta, fila)
        return fila
    except Exception as error:                      # noqa: BLE001
        try:
            print(f"EL PANEL SI CAE LA VUELTA: no se pudo apuntar la caida "
                  f"({type(error).__name__}); la vuelta sigue.")
        except Exception:                           # noqa: BLE001
            pass
        return None


def apuntar_que_entra(*, ruta=None, ahora=None) -> dict | None:
    """
    Despues de entrar de verdad (login, cuenta y liga: lo llama el final de
    `select_league`): si lo apuntado es una caida, lo pone en `ok`
    con la ultima caida dentro. Si no hay nada o ya esta en `ok`, no
    escribe. Apagado, o si el proceso no es la vuelta, no lee ni escribe
    nada. Nunca lanza.
    """
    if not activo() or not ES_LA_VUELTA:
        return None
    try:
        ruta = Path(ruta or LA_VUELTA_CAIDA)
        antes = _leer(ruta)
        if not antes or antes.get("estado") != CAIDA:
            return None
        ahora = _utc(ahora)
        fila = {
            "version": VERSION,
            "estado": OK,
            "hora_utc": _iso_utc(ahora),
            "hora_madrid": _iso_madrid(ahora),
            "ultima_caida": {
                "paso": antes.get("paso"),
                "codigo": antes.get("codigo"),
                "mensaje": antes.get("mensaje"),
                "desde_utc": antes.get("desde_utc"),
                "desde_madrid": antes.get("desde_madrid"),
                "hasta_utc": antes.get("hora_utc"),
                "hasta_madrid": antes.get("hora_madrid"),
                "seguidas": antes.get("seguidas"),
            },
        }
        _escribir(ruta, fila)
        return fila
    except Exception as error:                      # noqa: BLE001
        try:
            print(f"EL PANEL SI CAE LA VUELTA: no se pudo apuntar que se entra "
                  f"({type(error).__name__}); la vuelta sigue.")
        except Exception:                           # noqa: BLE001
            pass
        return None


def es_de_esta_vuelta(caida, ahora=None, entorno=None) -> bool:
    """Si la caida apuntada es la de la vuelta que esta corriendo."""
    try:
        if not isinstance(caida, dict) or caida.get("estado") != CAIDA:
            return False
        vuelta = la_vuelta(entorno)
        if vuelta is not None and caida.get("vuelta") is not None:
            return caida.get("vuelta") == vuelta
        hora = _hora(caida.get("hora_utc"))
        if hora is None:
            return False
        edad = (_utc(ahora) - hora).total_seconds() / 60
        return -5 <= edad <= MINUTOS_DE_LA_MISMA_VUELTA
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# 2. EL PANEL (lo corre el paso del YAML)
# ============================================================

def leer_el_panel(ruta) -> dict | None:
    """Un status.json del panel: un dict con `meta` o `summary`."""
    datos = _leer(ruta)
    if datos and ("meta" in datos or "summary" in datos):
        return datos
    return None


def leer_el_de_kv(ruta) -> dict | None:
    """
    Lo que `wrangler kv key get` dejo en el fichero. Puede traer delante
    alguna linea suya (el letrero de wrangler): se lee el primer objeto
    JSON desde la primera llave.
    """
    try:
        texto = Path(ruta).read_text(encoding="utf-8", errors="replace")
        decodificador = json.JSONDecoder()
        inicio = texto.find("{")
        # Si el letrero trajera alguna llave suelta, se prueba desde la
        # siguiente (como mucho unas pocas).
        for _ in range(20):
            if inicio < 0:
                return None
            try:
                datos, _fin = decodificador.raw_decode(texto[inicio:])
                if isinstance(datos, dict) and ("meta" in datos or "summary" in datos):
                    return datos
            except ValueError:
                pass
            inicio = texto.find("{", inicio + 1)
        return None
    except Exception:                               # noqa: BLE001
        return None


# Lo que dice `wrangler kv key get` cuando la clave no existe («Value not
# found»; la API, «key not found»). Solo con eso se monta el minimo:
# cualquier otra respuesta que no sea un panel es que Cloudflare no
# contesto, y entonces no se sube nada. Sin el codigo a secas (10009): un
# panel roto lo podria llevar dentro, en un saldo o un id.
_NO_EXISTE = ("value not found", "key not found")


def kv_dice_que_no_existe(ruta) -> bool:
    """Si lo que dejo `wrangler kv key get` dice que la clave no existe (y
    no trae ningun objeto JSON: un panel que no se pudo leer no es «no
    existe»). Nunca lanza."""
    try:
        texto = Path(ruta).read_text(encoding="utf-8", errors="replace").lower()
        return "{" not in texto and any(frase in texto for frase in _NO_EXISTE)
    except Exception:                               # noqa: BLE001
        return False


def es_minimo(status) -> bool:
    """Si un panel es el minimo (el que se monta sin datos): el de esta
    vuelta, o el de una vuelta caida anterior que viene de Cloudflare."""
    try:
        if not isinstance(status, dict):
            return True
        meta = status.get("meta")
        return bool(isinstance(meta, dict) and meta.get("minimo"))
    except Exception:                               # noqa: BLE001
        return False


def la_base(arbol=None, de_kv=None) -> tuple:
    """`(status, origen)`: el del arbol, el de Cloudflare o (None, "minimo")."""
    datos = leer_el_panel(arbol or EL_PANEL)
    if datos is not None:
        return datos, "arbol"
    datos = leer_el_de_kv(de_kv or LA_DE_KV)
    if datos is not None:
        return datos, "cloudflare"
    return None, "minimo"


def la_ultima_buena(status, ultima_v10=None) -> datetime | None:
    """La hora de la ultima vuelta buena: la del panel (`generated_at`,
    hora de Madrid) o, sin panel, la de la foto de V10."""
    try:
        if isinstance(status, dict):
            hora = _hora_de_madrid((status.get("meta") or {}).get("generated_at"))
            if hora is not None:
                return hora
    except Exception:                               # noqa: BLE001
        pass
    try:
        v10 = _leer(ultima_v10 or LA_ULTIMA_V10) or {}
        return _hora(v10.get("timestamp"))
    except Exception:                               # noqa: BLE001
        return None


def el_minimo(ultima_buena=None) -> dict:
    """Un status.json minimo que el panel pinta: la cabecera con la hora
    de la ultima vuelta buena (si se sabe), y nada mas que las alarmas y
    el gestor que se le pongan encima."""
    generado = None
    if ultima_buena is not None:
        generado = _utc(ultima_buena).astimezone(MADRID).replace(tzinfo=None).isoformat(
            timespec="seconds")
    return {
        "meta": {"generated_at": generado, "mode": "LIVE", "minimo": True},
        "summary": {},
    }


def _la_cuenta(caida, hora, ultima_buena) -> str:
    """La frase de cuantas vueltas van sin entrar (vacia si no hay nada que
    contar). Si el libro empezo a contar mucho despues de la ultima vuelta
    buena, no dice «desde» como si fuera el inicio de la caida. Nunca
    lanza."""
    try:
        try:
            seguidas = int(caida.get("seguidas") or 0)
        except (TypeError, ValueError):
            seguidas = 0
        desde = _hora(caida.get("desde_utc"))
        if desde is None or seguidas < 1:
            return ""
        if (ultima_buena is not None
                and (desde - _utc(ultima_buena)).total_seconds()
                > HORAS_ENTRE_VUELTAS * 3600):
            return (f" No entra desde la última vuelta buena (este aviso cuenta "
                    f"{_desde(desde, hora)}: {seguidas} "
                    f"{'vuelta' if seguidas == 1 else 'vueltas seguidas'}).")
        if seguidas > 1:
            return f" Van {seguidas} vueltas seguidas sin entrar, {_desde(desde, hora)}."
        return ""
    except Exception:                               # noqa: BLE001
        return ""


def _la_caida_reciente(caida, hora, ultima_buena) -> str:
    """Cuando la vuelta se cayo antes de llegar a Biwenger: si el libro
    sigue en caida de una vuelta anterior reciente (menos de
    `HORAS_DE_UNA_CAIDA_VIEJA` y despues de la ultima vuelta buena), la
    frase que lo dice, con su codigo y su cuenta. Vacia si no. Nunca
    lanza."""
    try:
        if not isinstance(caida, dict) or caida.get("estado") != CAIDA:
            return ""
        cuando = _hora(caida.get("hora_utc"))
        if cuando is None:
            return ""
        edad = (_utc(hora) - cuando).total_seconds()
        if edad < -300 or edad > HORAS_DE_UNA_CAIDA_VIEJA * 3600:
            return ""
        if ultima_buena is not None and _utc(ultima_buena) > cuando:
            return ""
        codigo = caida.get("codigo")
        que = (f"HTTP {codigo}" if codigo is not None
               else f"sin respuesta: {caida.get('mensaje') or 'no se sabe'}")
        texto = (f" La última vuelta que llegó a Biwenger ({_a_las(cuando, hora)}) no pudo "
                 f"entrar ({que}).")
        if caida.get("mensaje") and codigo is not None:
            texto += f" Biwenger dijo: «{caida.get('mensaje')}»."
        return texto + _la_cuenta(caida, hora, ultima_buena)
    except Exception:                               # noqa: BLE001
        return ""


def el_texto(caida, *, ahora, ultima_buena, de_esta_vuelta, minimo=False) -> str:
    """La frase del aviso, en llano."""
    if de_esta_vuelta:
        hora = _hora(caida.get("hora_utc")) or _utc(ahora)
    else:
        hora = _utc(ahora)
    hh = _hhmm(hora)
    if de_esta_vuelta and caida.get("codigo") is not None:
        texto = (f"La vuelta de las {hh} no pudo entrar en Biwenger "
                 f"(HTTP {caida.get('codigo')}).")
    elif de_esta_vuelta:
        texto = (f"La vuelta de las {hh} no pudo entrar en Biwenger "
                 f"(sin respuesta: {caida.get('mensaje') or 'no se sabe'}).")
    else:
        texto = (f"La vuelta de las {hh} se cayó antes de montar el panel "
                 f"(mira el registro de la vuelta en GitHub).")
    if minimo and ultima_buena is None:
        texto += (" No hay aquí datos de la última vuelta buena: el panel solo trae "
                  "este aviso y las entradas del gestor.")
    elif minimo:
        texto += (f" La última vuelta buena fue {_a_las(ultima_buena, hora)}; sus "
                  f"datos no están aquí: el panel solo trae este aviso y las entradas "
                  f"del gestor.")
    elif ultima_buena is None:
        texto += " Los datos son de la última vuelta buena (no se sabe de cuándo)."
    else:
        texto += f" Los datos son de la última vuelta buena, {_la_de(ultima_buena, hora)}."
    if de_esta_vuelta and caida.get("mensaje") and caida.get("codigo") is not None:
        texto += f" Biwenger dice: «{caida.get('mensaje')}»."
    if de_esta_vuelta:
        texto += _la_cuenta(caida, hora, ultima_buena)
    else:
        texto += _la_caida_reciente(caida, hora, ultima_buena)
    return texto


def con_el_aviso(status: dict, alarma: dict, ahora=None) -> dict:
    """El status con nuestra alarma la PRIMERA de `alarmas` (la de una
    vuelta caida anterior se quita: no se apilan) y la cuenta rehecha."""
    parte = status.get("alarmas") if isinstance(status.get("alarmas"), dict) else None
    otras = [
        a for a in ((parte or {}).get("alarmas") or [])
        if isinstance(a, dict) and a.get("clave") != CLAVE and a.get("tipo") != TIPO
    ]
    lista = [alarma] + otras
    nuevo = dict(parte) if parte else {
        "ok": True, "version": 2, "at": _iso_madrid(ahora), "ronda_en_juego": None,
        "sin_mirar": [],
    }
    nuevo.update({
        "alarmas": lista,
        "n": len(lista),
        "urgentes": sum(1 for a in lista if a.get("gravedad") == URGENTE),
        "avisos": sum(1 for a in lista if a.get("gravedad") == "aviso"),
        "infos": sum(1 for a in lista if a.get("gravedad") == "info"),
    })
    status["alarmas"] = nuevo
    return status


def el_panel(base, *, caida, ahora, gestor, origen, ultima_buena, entorno=None) -> dict:
    """
    El panel de una vuelta caida, sin tocar el disco: la base (o el
    minimo) con el aviso arriba, el gestor de ahora y los datos marcados
    como viejos. `meta.generated_at` no se toca.
    """
    ahora = _utc(ahora)
    # Un minimo que viene de Cloudflare (de una vuelta caida anterior) sigue
    # sin datos: el texto no puede decir que los hay.
    minimo = base is None or es_minimo(base)
    status = json.loads(json.dumps(base if base is not None else el_minimo(ultima_buena)))
    caida = caida if isinstance(caida, dict) else {}
    de_esta = es_de_esta_vuelta(caida, ahora, entorno)
    texto = el_texto(caida, ahora=ahora, ultima_buena=ultima_buena,
                     de_esta_vuelta=de_esta, minimo=minimo)
    hora = (_hora(caida.get("hora_utc")) if de_esta else None) or ahora
    desde = (_hora(caida.get("desde_utc")) if de_esta else None) or hora
    resumen = {
        "at": _iso_madrid(ahora),
        "hora_de_la_vuelta": _iso_madrid(hora),
        "ultima_buena": _iso_madrid(ultima_buena) if ultima_buena else None,
        "en_el_login": de_esta,
        "paso": caida.get("paso") if de_esta else None,
        "codigo": caida.get("codigo") if de_esta else None,
        "mensaje": caida.get("mensaje") if de_esta else None,
        "seguidas": caida.get("seguidas") if de_esta else None,
        "desde": _iso_madrid(desde),
        "origen": origen,
        "texto": texto,
    }
    alarma = {
        "tipo": TIPO,
        "gravedad": URGENTE,
        "jugador_id": None,
        "nombre": None,
        "texto": texto,
        "desde": _iso_madrid(desde),
        "clave": CLAVE,
        "datos": {k: resumen[k] for k in ("paso", "codigo", "mensaje", "seguidas",
                                          "hora_de_la_vuelta", "ultima_buena", "origen")},
    }
    meta = dict(status.get("meta") or {}) if isinstance(status.get("meta"), dict) else {}
    meta["datos_viejos"] = True
    meta["vuelta_caida"] = resumen
    status["meta"] = meta
    if not isinstance(status.get("summary"), dict):
        status["summary"] = {}
    status["la_vuelta_caida"] = resumen
    # Si el panel del gestor no se pudo leer, se quedan las entradas que
    # traia la base (las de la ultima vuelta buena) en vez de ninguna.
    if (isinstance(gestor, dict) and gestor.get("ok")) or not isinstance(
            status.get("gestor"), dict):
        status["gestor"] = gestor
    if isinstance(status.get("cycle"), dict):
        status["cycle"]["stale"] = True
    return con_el_aviso(status, alarma, ahora)


def _el_gestor(ruta=None) -> dict:
    try:
        from src.telemetry.el_tablon import el_parte_del_gestor

        return el_parte_del_gestor(ruta)
    except Exception as error:                      # noqa: BLE001
        return {"ok": False, "entradas": [], "n": 0,
                "error": f"{type(error).__name__}: {error}"}


def _con_la_alarma_de_la_racha(status, **libros) -> dict:
    """
    LA ALARMA DE LA RACHA (31/12/2026, V8): justo cuando no se entra en
    Biwenger es cuando la racha diaria (250.000 € cada 5 dias) se puede
    perder. Con su interruptor, el panel de la vuelta caida lleva detras de
    este aviso «Pepe lleva N h sin entrar en Biwenger» (desde 18 h) y «El
    cobro de la racha de hoy no se ha hecho», de los libros que ya hay
    (src/telemetry/la_alarma_de_la_racha.py). Apagado, el mismo panel sin
    leer nada. Nunca lanza.
    """
    try:
        from src.telemetry.la_alarma_de_la_racha import en_el_panel_caido

        return en_el_panel_caido(status, **libros)
    except Exception:                               # noqa: BLE001
        return status


def correr(antes=False, *, arbol=None, de_kv=None, pide=None, sube=None, caida_ruta=None,
           ultima_v10=None, gestor_ruta=None, ahora=None, entorno=None) -> int:
    """
    Lo que hace el paso del YAML. Apagado: nada, ni leer, y 0. Encendido:
    con `antes`, la bandera PIDE si no hay panel en el arbol; sin `antes`,
    el panel de la vuelta caida en `arbol` y la bandera SUBE. Siempre 0.
    """
    if not activo():
        return 0
    try:
        arbol = Path(arbol or EL_PANEL)
        if antes:
            if leer_el_panel(arbol) is None:
                _escribir(pide or PIDE, "1\n")
                print("EL PANEL SI CAE LA VUELTA: no hay panel en el arbol; se pide el de "
                      "Cloudflare.")
            return 0
        ahora = _utc(ahora)
        base, origen = la_base(arbol, de_kv)
        if base is None and not kv_dice_que_no_existe(de_kv or LA_DE_KV):
            # Ni panel en el arbol ni el de Cloudflare, y Cloudflare no ha
            # dicho que no lo tenga: no contesto. No se sube nada y Cloudflare
            # se queda con lo que tenia (el panel de la ultima vuelta buena).
            print("EL PANEL SI CAE LA VUELTA: no hay panel en el arbol y no se pudo leer el "
                  "de Cloudflare; no se sube nada (Cloudflare se queda como estaba).")
            return 0
        ultima = la_ultima_buena(base, ultima_v10)
        caida = _leer(caida_ruta or LA_VUELTA_CAIDA)
        nuevo = el_panel(base, caida=caida, ahora=ahora, gestor=_el_gestor(gestor_ruta),
                         origen=origen, ultima_buena=ultima, entorno=entorno)
        nuevo = _con_la_alarma_de_la_racha(nuevo, base=base, ahora=ahora, caida=caida,
                                           caida_ruta=caida_ruta, ultima_v10=ultima_v10)
        _escribir(arbol, nuevo)
        _escribir(sube or SUBE, "1\n")
        print(f"EL PANEL SI CAE LA VUELTA: {nuevo['la_vuelta_caida']['texto']}")
        print(f"EL PANEL SI CAE LA VUELTA: panel desde {origen}, "
              f"{(nuevo.get('gestor') or {}).get('n', 0)} entradas del gestor; se sube.")
        return 0
    except Exception as error:                      # noqa: BLE001
        try:
            print(f"EL PANEL SI CAE LA VUELTA: no se pudo ({type(error).__name__}: "
                  f"{limpio(error)}); el panel se queda como estaba.")
        except Exception:                           # noqa: BLE001
            pass
        return 0


def main(argv=None) -> int:
    try:
        argv = sys.argv[1:] if argv is None else list(argv)
        return correr(antes="--antes" in argv)
    except Exception:                               # noqa: BLE001
        return 0


if __name__ == "__main__":
    sys.exit(main())
