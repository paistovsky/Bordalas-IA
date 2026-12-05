"""
EL MERCADO DE JORNADA PERFECTA, LEIDO UNA VEZ POR VUELTA (05/12/2026, V2)

QUE LEE

    https://www.jornadaperfecta.com/mercado/ trae en el HTML

        const marketCaching=[{...}, {...}, ...]

    con unos 550 jugadores. De cada uno se guarda lo que hace falta para
    comparar con Biwenger y nada mas:

        id          `remote_player`, que ES el id de Biwenger (cruzado el
                    05/12 con Boye 12494, Hinojo 14466, Lemar 11196,
                    Roberto Fernandez 35678, Moscardo 42412, Zabiri 42610 y
                    Guevara 17369)
        estado      `status`: check (disponible), available, doubt, warned
                    (apercibido, NO lesionado), injured, penalized
        desc        el motivo que escribe JP («molestias musculares»)
        precio      `price`, que coincide al euro con Biwenger
        nombre, equipo, posicion, slug

    Y la «Proxima sincronizacion HH:MMh» de la pagina, que es la del precio:
    el estado medico cambia fuera de ese ciclo (el doubt de Boye ya estaba
    antes de las 10:40 del 05/12 y la pagina anunciaba las 10:35).

POR QUE

    Se adelanta al estado de Biwenger: a las 10:39 del 05/12 Boye salia en
    JP como «doubt» (molestias musculares) y en Biwenger como «ok». Ver
    docs/LAS-FUENTES-DEL-VIGIA.md (en main), fuente 1.

LAS REGLAS DE LA LECTURA

    - Como mucho UNA peticion por vuelta: entre dos peticiones pasan al
      menos `MINUTOS_ENTRE_PETICIONES`, haya salido bien o mal (la hora del
      intento se apunta en la cache). La vuelta es cada hora.
    - Tiempo corto: 4 s para conectar, 10 s sin bytes y 20 s en total. Los
      20 s son un tope DE RELOJ para la vuelta (revision del 05/12): la
      descarga va en un hilo aparte y la vuelta deja de esperarla a los
      20 s, este donde este (resolviendo el nombre, conectando o con una
      pagina que gotea). Ver `_pedir`.
    - La cache (`data/intelligence/jp_mercado.json`) guarda la lectura
      buena con su hora (`leido_en`) y el ultimo intento (`pedido_en`,
      `error`). Si la red falla, se sigue con la ultima buena y se dice.
    - NUNCA LANZA. Lo descargado es DATO NO FIABLE: solo se sacan esos
      campos, con su tipo comprobado y su largo recortado; un texto que
      pida hacer algo se queda en texto.
    - robots.txt de JP (leido el 05/12): para `*` solo veta /wp-admin/,
      /?, /search/, /tag/, /hsamp y /pintar_alineacion; /mercado/ esta
      permitido. Veta entero a ClaudeBot, Claude-SearchBot y GPTBot, que
      son rastreadores de empresas de IA y no este lector. Es decision del
      dueño (docs/LAS-FUENTES-DEL-VIGIA.md).

QUIEN LO LLAMA

    Solo `src/intelligence/el_adelanto_jp.py`, y solo con
    `BORDALAS_EL_ADELANTO_JP` puesto. Este modulo no mira el interruptor:
    es la herramienta; el interruptor lo mira quien la usa.

    No es `jornada_perfecta_market_provider.py`: ese baja tambien /chollos/
    y seis articulos, se refresca cada 2 h desde el motor de especulacion y
    normaliza para otra cosa. Este es pequeño, con su propia cache, y no
    toca a aquel.
"""

from __future__ import annotations

import json
import re
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse


URL = "https://www.jornadaperfecta.com/mercado/"

CACHE = Path("data") / "intelligence" / "jp_mercado.json"

VERSION = 1

# Como mucho una peticion por vuelta (la vuelta es cada hora).
MINUTOS_ENTRE_PETICIONES = 30

# Tiempo corto: conectar, sin bytes, y el total de la descarga.
SEGUNDOS_CONECTAR = 4
SEGUNDOS_SIN_BYTES = 10
SEGUNDOS_EN_TOTAL = 20

# La pagina pesa ~490 KB sin comprimir (05/12). Mas de esto no es ella.
TOPE_BYTES = 5_000_000

# Son ~550. Mas de esto no es el mercado.
TOPE_JUGADORES = 3000

# El mismo agente con el que se verifico la fuente el 05/12
# (docs/LAS-FUENTES-DEL-VIGIA.md): generico, sin datos de nadie.
CABECERAS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "es-ES,es;q=0.9",
}

_INICIO = re.compile(r"(?:const|let|var)\s+marketCaching\s*=\s*")

_PROXIMA = re.compile(
    r"Pr(?:o|ó|&oacute;)xima\s+sincronizaci(?:o|ó|&oacute;)n\s*(\d{1,2}:\d{2})",
    re.IGNORECASE,
)

_CONTROL = re.compile(r"[\x00-\x1f\x7f]+")


# ============================================================
# LEER EL HTML
# ============================================================

def _texto(valor, largo: int) -> str:
    """Un texto corto y sin caracteres de control. Nunca lanza."""

    try:
        if valor is None:
            return ""
        return _CONTROL.sub(" ", str(valor)).strip()[:largo]
    except Exception:                               # noqa: BLE001
        return ""


def _entero(valor):
    """Un entero positivo o None (bool no cuenta)."""

    if isinstance(valor, bool):
        return None
    try:
        numero = int(str(valor).strip())
    except (TypeError, ValueError):
        return None
    return numero if numero > 0 else None


def fila(crudo) -> dict | None:
    """
    Una fila de marketCaching, reducida a lo que se usa. `None` si no
    trae un id de Biwenger valido. Nunca lanza.
    """

    try:
        if not isinstance(crudo, dict):
            return None
        jugador_id = _entero(crudo.get("remote_player"))
        if jugador_id is None:
            return None
        return {
            "id": jugador_id,
            "nombre": _texto(crudo.get("name"), 80),
            "equipo": _texto(crudo.get("team"), 40),
            "posicion": _texto(crudo.get("position"), 20),
            "estado": _texto(crudo.get("status"), 20).lower(),
            "desc": _texto(crudo.get("desc"), 200),
            "precio": _entero(crudo.get("price")),
            "slug": _texto(crudo.get("playerUrl") or crudo.get("url"), 80),
        }
    except Exception:                               # noqa: BLE001
        return None


def _fila_guardada(guardada) -> dict | None:
    """Una fila de la cache, comprobada otra vez (la cache es disco que
    cualquiera pudo tocar). `None` si no vale. Nunca lanza."""

    try:
        if not isinstance(guardada, dict):
            return None
        jugador_id = _entero(guardada.get("id"))
        if jugador_id is None:
            return None
        return {
            "id": jugador_id,
            "nombre": _texto(guardada.get("nombre"), 80),
            "equipo": _texto(guardada.get("equipo"), 40),
            "posicion": _texto(guardada.get("posicion"), 20),
            "estado": _texto(guardada.get("estado"), 20).lower(),
            "desc": _texto(guardada.get("desc"), 200),
            "precio": _entero(guardada.get("precio")),
            "slug": _texto(guardada.get("slug"), 80),
        }
    except Exception:                               # noqa: BLE001
        return None


def extraer(html) -> dict:
    """
    `{"jugadores": [fila, ...], "proxima_sincronizacion": "HH:MM" | None,
    "error": None | texto}` del HTML de /mercado/. Nunca lanza.

    El JSON se lee con `raw_decode` desde el `[`: un `];` dentro de un
    texto de JP no lo corta, como haria una expresion regular.
    """

    salida = {"jugadores": [], "proxima_sincronizacion": None, "error": None}

    try:
        if not isinstance(html, str) or not html:
            salida["error"] = "pagina vacia"
            return salida

        proxima = _PROXIMA.search(html)
        if proxima:
            salida["proxima_sincronizacion"] = proxima.group(1)

        inicio = _INICIO.search(html)
        if inicio is None:
            salida["error"] = "no se encontro marketCaching"
            return salida

        try:
            datos, _ = json.JSONDecoder().raw_decode(html, inicio.end())
        except ValueError as error:
            salida["error"] = f"marketCaching no es JSON: {error}"[:200]
            return salida

        if not isinstance(datos, list):
            salida["error"] = "marketCaching no es una lista"
            return salida

        vistos = set()
        for crudo in datos[:TOPE_JUGADORES]:
            reducida = fila(crudo)
            if reducida is None or reducida["id"] in vistos:
                continue
            vistos.add(reducida["id"])
            salida["jugadores"].append(reducida)

        if not salida["jugadores"]:
            salida["error"] = "marketCaching sin ningun id de Biwenger"

        return salida

    except Exception as error:                      # noqa: BLE001
        salida["error"] = f"{type(error).__name__}: {error}"[:200]
        return salida


# ============================================================
# LA PETICION
# ============================================================

def _pedir(url: str, segundos: float = SEGUNDOS_EN_TOTAL) -> str:
    """
    Una peticion GET, corta y con tope de tamaño. Lanza si algo va mal
    (lo recoge `leer_el_mercado`, que no lanza).

    EL TOPE DE RELOJ ES DE VERDAD (revision del 05/12)

        Antes se leia con `iter_content(65536)`, que no devuelve nada
        hasta llenar los 64 KB, y el reloj solo se miraba entre trozo y
        trozo: una pagina que gotea sin pasar nunca 10 s callada (el
        tiempo de espera de `requests` es ENTRE bytes) alargaba la
        descarga sin tope (medido con un servidor local: a 2.000 B/s,
        33 s; a 600 B/s, 109 s). Y el paso del job que monta el panel no
        tiene `timeout-minutes`: detras van el cierre de la jornada, el
        parte y la rotacion.

        Ahora:
          - la descarga (`_descargar`) va en un hilo aparte, y la vuelta
            la espera como mucho `segundos` (20). Pasado eso lanza
            `TimeoutError` y sigue, este el hilo donde este: resolviendo
            el nombre (que no tiene tiempo de espera), conectando o
            leyendo. Es un hilo «daemon»: no retiene el proceso al salir.
          - dentro del hilo, el patron de `_bajar` (el informe de la
            mañana): `raw.read1`, que devuelve lo que haya llegado sin esperar a
            llenar el trozo, y el reloj mirado tras cada trozo; asi el hilo
            tambien se rinde por su cuenta poco despues del tope (como
            mucho una espera del socket, que nunca pasa de
            `SEGUNDOS_SIN_BYTES`; la resolucion del nombre, que no tiene
            espera, queda fuera) y no se queda bajando.

        Medido con el mismo servidor local que gotea: la vuelta se rinde a
        los 20,0 s a 2.000 B/s y a 600 B/s; el hilo solo, a los 20,1 s.
    """

    limite = time.monotonic() + max(0.0, float(segundos))
    resultado: dict = {}

    def _la_descarga_del_mercado_de_jp():
        try:
            resultado["html"] = _descargar(url, limite)
        except Exception as fallo:                  # noqa: BLE001
            resultado["fallo"] = fallo
        except BaseException as fallo:              # noqa: BLE001
            # Que la vuelta lo recoja como un fallo mas (nunca lanza).
            resultado["fallo"] = RuntimeError(f"{type(fallo).__name__}: {fallo}")

    hilo = threading.Thread(
        target=_la_descarga_del_mercado_de_jp, name="jp-mercado", daemon=True
    )
    hilo.start()
    hilo.join(max(0.0, limite - time.monotonic()))

    if hilo.is_alive():
        raise TimeoutError(f"la descarga pasa de {segundos} s (tope de reloj)")
    if "fallo" in resultado:
        raise resultado["fallo"]
    return resultado["html"]


def _descargar(url: str, limite: float, reloj=time.monotonic) -> str:
    """
    La descarga misma, con tope de tamaño y de RELOJ: `limite` en
    `reloj()` (por defecto `time.monotonic`). Pasado el limite lanza
    `TimeoutError`. Lanza si algo va mal. `reloj` se pasa en las pruebas.
    """

    import requests

    def _queda() -> float:
        queda = limite - reloj()
        if queda <= 0:
            raise TimeoutError(f"la descarga pasa de {SEGUNDOS_EN_TOTAL} s")
        return queda

    # Ninguna espera del socket pasa de lo que queda de reloj.
    espera = max(0.5, min(SEGUNDOS_SIN_BYTES, _queda()))

    with requests.get(
        url,
        headers=CABECERAS,
        timeout=(min(SEGUNDOS_CONECTAR, espera), espera),
        stream=True,
    ) as respuesta:
        if respuesta.status_code != 200:
            raise RuntimeError(f"HTTP {respuesta.status_code}")

        host = (urlparse(str(respuesta.url)).hostname or "").lower()
        if not (host == "jornadaperfecta.com" or host.endswith(".jornadaperfecta.com")):
            raise RuntimeError(f"redirigido fuera de JP ({host or '?'})")

        crudo = getattr(respuesta, "raw", None)
        if hasattr(crudo, "read1"):
            def _trozos():
                while True:
                    trozo = crudo.read1(65536, decode_content=True)
                    if not trozo:
                        return
                    yield trozo
            fuente = _trozos()
        else:                                       # urllib3 sin read1
            fuente = respuesta.iter_content(chunk_size=8192)

        trozos = []
        total = 0
        for trozo in fuente:
            if not trozo:
                continue
            total += len(trozo)
            if total > TOPE_BYTES:
                raise RuntimeError(f"la pagina pasa de {TOPE_BYTES} bytes")
            trozos.append(trozo)
            _queda()

    return b"".join(trozos).decode("utf-8", errors="replace")


# ============================================================
# LA CACHE
# ============================================================

def _iso(cuando: datetime) -> str:
    return cuando.astimezone(timezone.utc).isoformat(timespec="seconds")


def _fecha(valor) -> datetime | None:
    """Un ISO a `datetime` con zona (sin zona se supone UTC), o None."""

    if not valor:
        return None
    try:
        cuando = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if cuando.tzinfo is None:
        cuando = cuando.replace(tzinfo=timezone.utc)
    return cuando


def _cargar(ruta: Path) -> dict:
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
        return datos if isinstance(datos, dict) else {}
    except Exception:                               # noqa: BLE001
        return {}


def _guardar_la_cache_del_mercado(ruta: Path, datos: dict) -> str | None:
    """Escritura atomica. Devuelve el error, si lo hay. Nunca lanza."""

    try:
        destino = Path(ruta)
        destino.parent.mkdir(parents=True, exist_ok=True)
        temporal = destino.with_suffix(".json.tmp")
        temporal.write_text(
            json.dumps(datos, ensure_ascii=False), encoding="utf-8"
        )
        temporal.replace(destino)
        return None
    except Exception as error:                      # noqa: BLE001
        return f"{type(error).__name__}: {error}"[:200]


def _vacio(error=None) -> dict:
    return {
        "ok": False,
        "fuente": "ninguna",
        "pidio": False,
        "leido_en": None,
        "pedido_en": None,
        "edad_horas": None,
        "error": error,
        "proxima_sincronizacion": None,
        "n": 0,
        "jugadores": {},
    }


def leer_el_mercado(
    ahora: datetime | None = None,
    ruta: Path | None = None,
    pedir=None,
    refrescar: bool = True,
) -> dict:
    """
    El mercado de JP: de la red si toca (y como mucho una vez cada
    `MINUTOS_ENTRE_PETICIONES`), si no de la cache.

    Devuelve SIEMPRE esta forma, y nunca lanza:

        ok                      hay jugadores que usar
        fuente                  "red" | "cache" | "ninguna"
        pidio                   si esta llamada salio a la red
        leido_en                hora (UTC, ISO) de la lectura buena que se usa
        pedido_en               hora del ultimo intento
        edad_horas              ahora - leido_en
        error                   el del ultimo intento, si fallo
        proxima_sincronizacion  la que anunciaba la pagina ("HH:MM")
        n, jugadores            {id de Biwenger: fila}

    `pedir(url) -> str` se puede pasar (las pruebas no salen a la red).
    `refrescar=False` no pide nunca.
    """

    try:
        ahora = ahora or datetime.now(timezone.utc)
        if ahora.tzinfo is None:
            ahora = ahora.replace(tzinfo=timezone.utc)
        ruta = Path(ruta or CACHE)

        cache = _cargar(ruta)
        ultimo_intento = _fecha(cache.get("pedido_en"))

        toca = bool(refrescar) and (
            ultimo_intento is None
            or ultimo_intento > ahora                # un reloj que volvio atras
            or ahora - ultimo_intento >= timedelta(minutes=MINUTOS_ENTRE_PETICIONES)
        )

        pidio = False
        error = None

        if toca:
            pidio = True
            try:
                html = (pedir or _pedir)(URL)
                leido = extraer(html)
                if leido["error"]:
                    raise RuntimeError(leido["error"])
                cache = {
                    "version": VERSION,
                    "fuente": URL,
                    "leido_en": _iso(ahora),
                    "pedido_en": _iso(ahora),
                    "error": None,
                    "proxima_sincronizacion": leido["proxima_sincronizacion"],
                    "n": len(leido["jugadores"]),
                    "jugadores": leido["jugadores"],
                }
            except Exception as fallo:              # noqa: BLE001
                error = f"{type(fallo).__name__}: {fallo}"[:300]
                cache = {**cache, "pedido_en": _iso(ahora), "error": error}

            error_al_guardar = _guardar_la_cache_del_mercado(ruta, cache)
            if error_al_guardar and not error:
                error = f"no se pudo guardar la cache: {error_al_guardar}"

        else:
            error = cache.get("error")

        jugadores = {}
        for guardada in (cache.get("jugadores") or [])[:TOPE_JUGADORES]:
            reducida = _fila_guardada(guardada)
            if reducida is not None:
                jugadores[reducida["id"]] = reducida

        leido_en = _fecha(cache.get("leido_en"))

        return {
            "ok": bool(jugadores),
            "fuente": (
                ("red" if pidio and not error else "cache")
                if jugadores else "ninguna"
            ),
            "pidio": pidio,
            "leido_en": _iso(leido_en) if leido_en else None,
            "pedido_en": cache.get("pedido_en"),
            "edad_horas": (
                round((ahora - leido_en).total_seconds() / 3600, 2)
                if leido_en else None
            ),
            "error": error,
            "proxima_sincronizacion": cache.get("proxima_sincronizacion"),
            "n": len(jugadores),
            "jugadores": jugadores,
        }

    except Exception as fallo:                      # noqa: BLE001
        return _vacio(f"{type(fallo).__name__}: {fallo}"[:300])
