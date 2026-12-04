"""
EL QUE SE QUEDA SIN DATO (04/12/2026). Interruptor
`BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO`, nace APAGADO.

EL CASO (vie 04/12/2026, J15, Alaves-Espanyol a las 21:00)

    La vuelta de las 20:07 guardo un 4-4-2 sin Cabrera (Clave del
    Espanyol, 90 % a las 18:07) y con Ramon Enriquez (Revulsivo, 40 %).
    Cabrera salio SIN DATO: `starter_probability` None, y el motor lo
    puso por debajo de cualquiera con pronostico.

    Se creyo que era titular y que lo habiamos sacado por un fallo. No:
    la pagina de FF del Espanyol, «Alineacion confirmada J15», lo tenia
    de SUPLENTE (`isSuplente`, 0 %), igual que a Pol Lozano; los
    centrales eran Riedel y Drkusic. El once salio bien por el motivo
    equivocado.

LA CAUSA

    A las 19:12 UTC FF acababa de pasar a «confirmada» la pagina del
    Espanyol y del Alaves y solo servia las filas de los once titulares
    (todos al 100 %). `parse_team_page` solo lee filas, asi que los
    suplentes no tenian fila, no casaban con nadie
    (`metadata.unmatched`) y se quedaban sin ficha: SIN DATO, no 0 %.
    Una hora despues FF ya servia el banquillo (23 filas) y los dio al
    0 %. Y aun asi la confirmada nunca lista a los no convocados: esos
    se quedan sin fila desde que sale.

    Y LA OTRA MITAD. Con su 0 % (la vuelta de las 21:07) Cabrera volvia
    a ganarle a Ramon (vara 0,34 contra 0,315): la vara le da a un Clave
    un 50 % de salir del banquillo (`HIERARCHY_BENCH_APPEARANCE`). El
    monitor pidio volver a meter a un suplente confirmado; no se
    escribio solo porque la jornada ya estaba bloqueada.

LO QUE HACE, CON EL INTERRUPTOR PUESTO

    1. FUERA DE LA CONFIRMADA (el tablero, `resolver`). Si la pagina de
       un equipo es la CONFIRMADA de la jornada del tablero y trae al
       menos once filas al 100 %, el jugador de ese equipo que tenia
       ficha en el tablero anterior de la misma jornada y cuyo id de FF
       no esta entre las filas recibe una ficha EXPLICITA: 0 %, BENCH,
       `match.method` FUERA_DE_LA_CONFIRMADA, con la jerarquia y la
       disponibilidad de su ficha anterior. Sin ficha anterior se queda
       sin dato, como hoy: un fallo de nombre no se convierte en un 0 %.

    2. EL ULTIMO DATO DEL DIA (el tablero, `resolver`). La red que se
       pidio: un jugador NUESTRO, del once guardado en Biwenger y con
       estado `ok`, que en esta vuelta se queda sin ficha, no se cae del
       once por eso: se le copia su ficha del tablero anterior si es de
       la misma jornada y del mismo dia de Madrid, con `match.method`
       EL_ULTIMO_DATO_DEL_DIA y `ultimo_dato_bueno.at` (la hora del dato
       de verdad, que no se renueva al copiarlo otra vez).

       NUNCA CON LA CONFIRMADA DE ESTA JORNADA. Si su pagina de esta
       vuelta es la confirmada de la jornada, no estar en ella es un
       DATO (no juega de titular), no una falta de dato. Copiar el 90 %
       de las 17:12 habria mantenido a Cabrera, suplente confirmado, en
       el once: justo lo que proponia la bitacora del 04/12 y lo que
       esto NO hace. Por eso las dos cosas van con el mismo interruptor.

    3. EL SUPLENTE DE LA CONFIRMADA NO SALE DEL BANQUILLO (el lookup y
       el motor). Una ficha al 0 % de la confirmada de la jornada del
       tablero (las de FUERA_DE_LA_CONFIRMADA y los `isSuplente` que FF
       si sirve) lleva en el lookup `suplente_en_la_confirmada`, y en el
       once QUE SE ESCRIBE (`lineup_monitor`, `con_la_confirmada`) su
       vara es 0: no se le da la entrada desde el banquillo de su
       escalon como si fuera un pronostico. Quien valora (venta, cierre,
       deuda, fichajes) ve la vara de siempre: una jornada en el banco
       no hace vendible a un Clave. Sin esto, el punto 1 empeoraria el
       once: el 0 % de Cabrera le ganaria a Ramon.

    Si no hay nadie a quien le toque, el tablero, el lookup y el once
    son los de siempre aunque el interruptor este puesto.

LO QUE NO HACE

    No inventa un dato a quien nunca lo tuvo hoy (Risco y Sergio
    Martinez, que no casan en ninguna vuelta), no toca a quien no es
    nuestro ni esta en el once para el ultimo dato, no cambia la regla
    del Dios (un Dios suplente confirmado sigue jugando con el bono) y
    no cambia el casado de nombres, que funcionaba («Cabrera» con
    «Leandro Cabrera», 0,95 por nombre).

Apagado, el tablero es byte a byte el de main (con su huella en la
guardia `test_el_que_se_queda_sin_dato_v1`), el lookup no lleva ni una
clave nueva y el monitor llama a `build_lineup` como siempre. Nunca
lanza: si algo falla, lo de siempre.
"""

from __future__ import annotations

import copy
import os

from datetime import datetime
from zoneinfo import ZoneInfo


ENV = "BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO"   # nace APAGADO

ENCENDIDO = frozenset({"1", "true", "si", "sí", "yes", "on"})

METODO_FUERA = "FUERA_DE_LA_CONFIRMADA"
METODO_ULTIMO = "EL_ULTIMO_DATO_DEL_DIA"

# La marca del lookup que lee el motor.
CLAVE = "suplente_en_la_confirmada"

# Las claves que el lookup y `board_from_single_source` dejan pasar.
CLAVES_DEL_LOOKUP = (CLAVE, "ultimo_dato_bueno")

# Una confirmada de verdad trae a los once titulares al 100 %. Con
# menos, la pagina esta a medias o rota y no se deduce nada de quien
# falta en ella.
TITULARES = 11

MADRID = ZoneInfo("Europe/Madrid")


def activa() -> bool:
    """`BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO`, leido al llamarse. El UNICO
    sitio donde se lee. Nunca lanza."""

    try:
        return str(os.environ.get(ENV, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


# ------------------------------------------------------------------
# PIEZAS PURAS
# ------------------------------------------------------------------

def _int(valor):
    try:
        if valor is None or isinstance(valor, bool):
            return None
        return int(valor)
    except (TypeError, ValueError):
        return None


def _misma_jornada(una, otra) -> bool:
    """Como en el proveedor: un None no es ninguna jornada."""
    a, b = _int(una), _int(otra)
    return a is not None and b is not None and a == b


def es_confirmada_de_esta_jornada(pagina, jornada) -> bool:
    """La pagina (lo de `la_jornada_de_la_pagina`) es la CONFIRMADA de la
    jornada `jornada`. Sin jornada legible, no."""

    if not isinstance(pagina, dict):
        return False

    return (
        pagina.get("lineup") == "CONFIRMADA"
        and _misma_jornada(pagina.get("matchday"), jornada)
    )


def confirmada_entera(pagina, filas, jornada) -> bool:
    """CONFIRMADA de esta jornada y con al menos once filas al 100 %."""

    if not es_confirmada_de_esta_jornada(pagina, jornada):
        return False

    al_100 = 0

    for fila in filas or []:
        try:
            if isinstance(fila, dict) and float(fila.get("probability")) >= 100.0:
                al_100 += 1
        except (TypeError, ValueError):
            continue

    return al_100 >= TITULARES


def _ff_id(ficha):
    return _int(((ficha or {}).get("ff") or {}).get("id"))


def _cuando(valor):
    """Un instante con zona, o None."""
    try:
        momento = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if momento.tzinfo is None:
        return None
    return momento


def del_mismo_dia(cuando, ahora) -> bool:
    """`cuando` (ISO) es del mismo dia de Madrid que `ahora`. Sin hora
    legible, no."""

    momento = _cuando(cuando)

    if momento is None or not isinstance(ahora, datetime) or ahora.tzinfo is None:
        return False

    return momento.astimezone(MADRID).date() == ahora.astimezone(MADRID).date()


def ficha_fuera_de_la_confirmada(anterior: dict, pagina: dict) -> dict:
    """La ficha EXPLICITA al 0 % de quien no esta en la confirmada: la
    suya de antes, con la titularidad de esta pagina."""

    ficha = copy.deepcopy(anterior)

    # El parte de baja lo pone el proveedor con el de esta vuelta.
    ficha.pop("absence", None)
    ficha.pop("ultimo_dato_bueno", None)

    ficha["starter_probability"] = 0.0
    ficha["consensus"] = "BENCH"
    ficha["match"] = {
        "method": METODO_FUERA,
        "score": None,
        "margin": None,
        "price_gap_percent": None,
        "confidence": ((anterior.get("match") or {}).get("confidence")),
    }
    ficha["ff_page_matchday"] = (pagina or {}).get("matchday")
    ficha["ff_page_lineup"] = "CONFIRMADA"
    ficha["ff_de_otra_jornada"] = False

    return ficha


def ficha_del_ultimo_dato(anterior: dict, desde) -> dict:
    """La ficha de antes, marcada. `ultimo_dato_bueno.at` es la hora del
    dato de verdad: si ya venia copiada, la de entonces."""

    ficha = copy.deepcopy(anterior)

    ficha.pop("absence", None)

    previo = anterior.get("ultimo_dato_bueno") or {}

    ficha["match"] = {
        **(anterior.get("match") or {}),
        "method": METODO_ULTIMO,
    }
    ficha["ultimo_dato_bueno"] = {
        "at": previo.get("at") or desde,
        "method": (
            previo.get("method")
            or (anterior.get("match") or {}).get("method")
        ),
    }

    return ficha


def el_once_guardado(foto) -> set:
    """Los ids del once que hay puesto en Biwenger (`live_lineup`). Si no
    se puede leer, vacio: sin saber el once, la red no se tiende."""

    try:
        from src.analysis.lineup_monitor import live_lineup

        once = live_lineup(foto) or {}

        return {
            int(pid) for pid in (once.get("player_ids") or [])
            if _int(pid) is not None
        }

    except Exception:                               # noqa: BLE001
        return set()


def los_estados(foto) -> dict:
    """`{id: estado de Biwenger en minusculas}` de nuestra plantilla."""

    estados = {}

    for jugador in ((foto or {}).get("my_team") or []):
        if not isinstance(jugador, dict):
            continue
        pid = _int(jugador.get("id"))
        if pid is not None:
            estados[pid] = str(jugador.get("status") or "").strip().lower()

    return estados


# ------------------------------------------------------------------
# EL TABLERO
# ------------------------------------------------------------------

def resolver(
    *,
    objetivos,
    cubiertos,
    anterior,
    jornada,
    paginas,
    foto,
    ahora,
) -> tuple:
    """
    Las fichas que faltan, para `refresh_board`. Devuelve
    `(fichas_nuevas, resumen)`; el resumen es
    `{"fuera_de_la_confirmada", "el_ultimo_dato_del_dia", "sin_resolver"}`
    con nombres (`sin_resolver`: los del once guardado que se quedan sin
    dato igualmente). No lee el interruptor (lo lee quien llama).

        objetivos  los del tablero (`build_targets`)
        cubiertos  los ids que ya tienen ficha en esta vuelta
        anterior   el tablero anterior (la cache), o None
        jornada    la del tablero
        paginas    `{equipo: {"page": la_jornada_de_la_pagina,
                   "filas": [...]}}` de las paginas bajadas EN ESTA
                   vuelta
        foto       el snapshot (el once guardado y los estados)
        ahora      con zona

    Nunca lanza: con basura, nada.
    """

    resumen = {
        "fuera_de_la_confirmada": [],
        "el_ultimo_dato_del_dia": [],
        "sin_resolver": [],
    }

    nuevas = []

    try:
        cubiertos = set(cubiertos or ())

        previas = {}

        if isinstance(anterior, dict) and _misma_jornada(
            anterior.get("matchday"), jornada
        ):
            for ficha in anterior.get("players") or []:
                if (
                    isinstance(ficha, dict)
                    and _int(ficha.get("player_id")) is not None
                    and ficha.get("starter_probability") is not None
                ):
                    previas[int(ficha["player_id"])] = ficha

        desde = (anterior or {}).get("updated_at") if isinstance(anterior, dict) else None

        once = el_once_guardado(foto)
        estados = los_estados(foto)

        for objetivo in objetivos or []:

            if not isinstance(objetivo, dict):
                continue

            pid = _int(objetivo.get("id"))

            if pid is None or pid in cubiertos:
                continue

            nombre = objetivo.get("name")
            del_once = (
                objetivo.get("scope") == "ROSTER"
                and pid in once
            )

            previa = previas.get(pid)
            bajada = (paginas or {}).get(objetivo.get("team"))
            pagina = (bajada or {}).get("page") or {}

            # 1. LA CONFIRMADA DE ESTA JORNADA: no estar es un dato.
            if bajada is not None and es_confirmada_de_esta_jornada(pagina, jornada):

                ids = {
                    _int(fila.get("ff_id"))
                    for fila in (bajada.get("filas") or [])
                    if isinstance(fila, dict)
                }

                if (
                    previa is not None
                    and confirmada_entera(pagina, bajada.get("filas"), jornada)
                    and _ff_id(previa) is not None
                    and _ff_id(previa) not in ids
                ):
                    nuevas.append(ficha_fuera_de_la_confirmada(previa, pagina))
                    resumen["fuera_de_la_confirmada"].append(nombre)
                    cubiertos.add(pid)

                elif del_once:
                    resumen["sin_resolver"].append(nombre)

                # Nunca el ultimo dato con la confirmada de esta jornada.
                continue

            # 1b. Una CONFIRMADA cuya jornada no se lee: tampoco la red.
            if bajada is not None and pagina.get("lineup") == "CONFIRMADA" and _int(pagina.get("matchday")) is None:
                if del_once:
                    resumen["sin_resolver"].append(nombre)
                continue

            # 2. EL ULTIMO DATO DEL DIA: solo los nuestros del once, sanos.
            if not del_once:
                continue

            cuando = ((previa or {}).get("ultimo_dato_bueno") or {}).get("at")

            if (
                previa is not None
                and estados.get(pid) in ("ok", "warned")
                and del_mismo_dia(cuando or desde, ahora)
            ):
                nuevas.append(ficha_del_ultimo_dato(previa, desde))
                resumen["el_ultimo_dato_del_dia"].append(nombre)
                cubiertos.add(pid)

            else:
                resumen["sin_resolver"].append(nombre)

    except Exception:                               # noqa: BLE001
        return [], {clave: [] for clave in resumen}

    return nuevas, resumen


# ------------------------------------------------------------------
# EL LOOKUP Y EL MOTOR
# ------------------------------------------------------------------

def las_marcas(ficha, jornada_del_tablero) -> dict:
    """
    Lo que el lookup añade a una ficha del tablero: `{}` casi siempre.

        suplente_en_la_confirmada  True si esta al 0 % (o menos) en la
            CONFIRMADA de la jornada del tablero
        ultimo_dato_bueno          el de la ficha, si lo trae

    No lee el interruptor (lo lee quien llama). Nunca lanza.
    """

    try:
        marcas = {}

        if not isinstance(ficha, dict):
            return marcas

        probabilidad = ficha.get("starter_probability")

        if (
            probabilidad is not None
            and float(probabilidad) <= 0
            and ficha.get("ff_page_lineup") == "CONFIRMADA"
            and ficha.get("ff_de_otra_jornada") is not True
            and _misma_jornada(ficha.get("ff_page_matchday"), jornada_del_tablero)
        ):
            marcas[CLAVE] = True

        if isinstance(ficha.get("ultimo_dato_bueno"), dict):
            marcas["ultimo_dato_bueno"] = dict(ficha["ultimo_dato_bueno"])

        return marcas

    except Exception:                               # noqa: BLE001
        return {}


def sin_banquillo(senal, probabilidad) -> bool:
    """Para el motor: el suplente de la confirmada no sale del banquillo.
    True solo con la marca del lookup y una probabilidad de 0 o menos."""

    try:
        return bool(
            isinstance(senal, dict)
            and senal.get(CLAVE) is True
            and probabilidad is not None
            and float(probabilidad) <= 0
        )
    except (TypeError, ValueError):
        return False
