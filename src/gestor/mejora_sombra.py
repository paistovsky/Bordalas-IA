"""
LA MEJORA NUEVA EN SOMBRA (05/12/2026, hito 7). Interruptor
`BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA`, nace APAGADO.

POR QUE EXISTE

    La mejora del once de siempre (`src/actions/la_mejora_del_once.py`)
    contesto NADA_QUE_HACER en 72 de 72 vueltas, y cuando pujo, puso +1 %
    en subastas que se ganan con +9 % (perdimos 22 de 29 disputadas con
    prima <= 2 %). El hito 7 la rehace en el paquete del cerebro unico
    (`src/gestor/`) y, antes de que toque dinero, la deja correr EN SOMBRA:
    en cada vuelta dice que haria y lo apunta. Se juzga con PUNTOS REALES
    hacia atras (`scripts/la_prueba_de_la_mejora.py`), nunca con su xP.

QUE HACE (solo con el interruptor; apagado, ni se lee nada)

    1. Los candidatos: los del Computer de hoy (el escaparate del panel),
       que no son nuestros, ni estan vetados por la orden (`no_pujar`), ni
       tienen ya una puja nuestra viva.
    2. Cada uno contra los titulares de su puesto del once guardado que no
       estan protegidos (`proteger` de `config/los_objetivos.json` y, si
       vive, de la orden): el sustituido es el que mas gana. Yamal (26271,
       `SIEMPRE_PROTEGIDOS`) no sale NUNCA, lea lo que lea de `proteger`:
       es el suelo de la casa. Y si `proteger` no se lee entero (no es una
       lista, viene vacia o una fila no trae su jugador), no se propone
       nada (SIN_DATOS: objetivos), como sin el fichero.
    3. EL CRITERIO UNICO (el del hito 2, en `los_objetivos.criterio_unico`):
       FF >= 80, sin parte medico, y mejorar al sustituido en >= 1,5 pts por
       partido en los ultimos 4 jugados; el portero, ademas, >= 5,3 en los
       ultimos 4 (o >= 5,2 de temporada con >= 4 en los ultimos 4) y <= 4,5
       M; el medio, >= 4 en los ultimos 4. Y el xP a 3 rondas
       (`src/gestor/xp.py`) por ronda tiene que ganar al menos la
       `ganancia_minima` de su puesto (0,3 con necesidad; 0,5 sin ella).
    4. La puja, la de `src/gestor/puja.py` (tesis PUNTOS), dentro de
       `maximumBid`.
    5. LAS REGLAS DE CAJA DE LA CASA (V3, 09/12/2026). La base: la
       caja_peor de `la_caja_de_la_vuelta` (hito 6) si es de esta vuelta;
       si no, la foto (saldo - pujas vivas); si no, el panel. La puja se
       resuelve en el proximo reset (07:00 de Madrid). Con todas las pujas
       propuestas contadas como vivas DESDE AHORA (Biwenger mira saldo -
       pujas vivas, se resuelvan cuando se resuelvan):
         - al empezar CADA ronda y CADA fase de una ronda partida (un
           partido suelto como el Rayo-Athletic de la J8, la parte 2 de la
           J23), desde ahora hasta el primer plazo despues de cobrar al
           sustituido: saldo - pujas + lo ya cobrado >= 0 (con
           rollingLockout es lo que cuenta: en rojo al empezar, la ronda no
           puntua);
         - al empezar una ronda normal (la que abre su jornada): ademas,
           el colchon de 1 M de la pizarra;
         - si se resuelve con una ronda en juego: saldo - pujas >= 1 M sin
           ventas (la pizarra: ninguna puja de las 07:00 con la ronda en
           juego que deje menos de 1 M);
         - sin calendario: saldo - pujas >= 1 M sin ventas. Tambien cuando
           el calendario no trae NINGUNA ronda ni fase que empiece despues
           de resolverse (fin de temporada o un calendario cortado): sin
           eso no queda ningun punto donde mirar la caja y la compra
           pasaria sin regla.
       EL COMPUTER SOLO COMPRA A LAS 07:00. La venta del sustituido se
       cobra con una oferta suya: si ya tiene una viva que caduca despues
       del momento de vender (el reset en que se resuelve la puja, o el
       final de la ronda si esta en juego), desde ese momento y por lo que
       ofrece; si no, se pone a la venta entonces y su oferta llega en el
       reset SIGUIENTE: se cuenta el 95 % de su precio y solo desde esas
       07:00. Las fases salen del calendario entero (`marcar_las_fases`).
       Lo que rompe una regla no se propone (`NO_CABE_EN_LA_CAJA`, con la
       regla rota: EN_ROJO si deja la caja por debajo de 0, SIN_COLCHON si
       solo por debajo de 1 M).
       En la V2 la venta contaba desde el mismo reset de la puja, solo se
       miraba hasta el primer plazo y la comprobacion aparte era la misma
       funcion: en la prueba hacia atras no corto nada en 40 dias.
    6. Se eligen, por ganancia por ronda, hasta `MAXIMO_POR_VUELTA`
       cambios sin repetir jugador, y se apunta UNA linea por vuelta en
       `data/gestor/plan_sombra.jsonl`: la caja, los cambios (con cuanto
       y desde cuando se cobra cada venta), la linea de la caja punto a
       punto, los mejores descartados con su motivo, el modelo de puja y
       las violaciones de caja (contadas otra vez aparte, con la linea de
       la caja: tienen que ser 0).
       OJO, lo que esa cuenta aparte NO prueba: es otra SUMA (un paseo por
       el tiempo), pero sobre los MISMOS puntos de `la_caja_del_plan` y la
       MISMA hora de cobro de cada venta (`cuando_se_cobra`). Si falta una
       fase o una venta lleva mal su hora, fallan las dos a la vez y la
       fila dice 0: solo prueba que las cuentas cuadran. La comprobacion
       mas independiente es la de despues, la de la prueba hacia atras
       (`la_caja_en_cada_ronda` de `scripts/la_prueba_de_la_mejora.py`):
       la caja de la bitacora en cada ronda y fase de su ventana, no solo
       en las que aqui caben (una fase que aqui se queda fuera por el
       corte del horizonte o por `las_que_vienen`, alli sale), y cada
       venta desde la mas tardia de su hora de aqui y la de su propia
       regla, escrita alli aparte (una venta que aqui se cuenta antes de
       tiempo, alli no tapa la ronda). Lo que tampoco ve alli: las rondas
       salen de las mismas `las_rondas` y `marcar_las_fases` (una fase
       que esas no traen falta en las dos); una ronda sin fila de la
       bitacora en las 6 h de antes de su saque no se mira (se dice
       cuantas: `rondas_sin_caja_mirada`); y el cobro con una oferta viva
       del Computer (la prueba no tiene ofertas guardadas).

LO QUE NO HACE

    NUNCA ESCRIBE EN BIWENGER: no importa el escritor ni llama a la red
    (hay una prueba que lo comprueba). No toca la orden, ni la mejora de
    siempre, ni ningun libro de otro. Lo que corre en la vuelta nunca
    lanza: `en_la_vuelta` se llama al final de la mejora de siempre
    (`la_mejora_del_once.main`) y, apagado, vuelve sin hacer nada.
"""

from __future__ import annotations

import json
import os
import unicodedata

from datetime import datetime, timedelta, timezone
from pathlib import Path


ENV = "BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA"          # nace APAGADO

ENCENDIDO = frozenset({"1", "true", "si", "yes"})

RAIZ = Path(__file__).resolve().parents[2]
# El libro, relativo a la raiz (la vuelta corre desde ella), como los de
# `la_caja_de_la_vuelta`: asi lo ve el censo de los libros.
PLAN = Path("data") / "gestor" / "plan_sombra.jsonl"
OBJETIVOS = RAIZ / "config" / "los_objetivos.json"
ORDEN = RAIZ / "config" / "la_orden_del_gestor.json"
STATUS = RAIZ / "dashboard" / "data" / "status.json"
CALENDARIO = RAIZ / "data" / "calendar" / "laliga_calendar.json"
CIERRES = RAIZ / "data" / "intelligence" / "puntos_por_jornada.jsonl"
ESCAPARATE = RAIZ / "data" / "trading" / "libro_del_escaparate.jsonl"
TABLON = RAIZ / "data" / "rival_intelligence" / "board_events.json"
PRECIOS = RAIZ / "data" / "autopilot" / "price_history.json"
PUJAS = RAIZ / "data" / "trading" / "bid_outcome_ledger.json"
CAJA = RAIZ / "data" / "trading" / "la_caja_de_la_vuelta.json"
FOTOS = RAIZ / "data"

KAPPA = 1_000_000               # el colchon del plan al primer partido
EN_ROJO = 0                     # la regla de Biwenger: saldo - pujas >= 0 al empezar
MAXIMO_POR_VUELTA = 2           # portero y medio compiten por la caja
VENTA = 0.95                    # lo que se espera cobrar del sustituido sin oferta
HORAS_DE_PARTIDO = 3            # una ronda sigue en juego 3 h tras su ultimo saque
VERSION_DE_LA_FILA = 2          # la V3: reglas de la casa y linea de la caja
SANOS = frozenset({"ok", "warned"})
DESCARTADOS_QUE_SE_APUNTAN = 8

# Lo de siempre si `los_objetivos.json` no se puede leer (el mismo fichero).
CRITERIO_DE_SERIE = {
    "partidos_de_la_forma": 4, "ff_minimo": 80, "sin_parte_medico": True,
    "mejora_minima_pts_ronda": 1.5,
    "portero": {"ultimos_4_minimo": 5.3, "o_temporada_minimo": 5.2,
                "con_ultimos_4_minimo": 4.0, "precio_maximo": 4_500_000},
    "medio": {"ultimos_4_minimo": 4.0},
}
GANANCIA_DE_SERIE = {1: 0.3, 2: 0.5, 3: 0.3, 4: 0.5}

# EL SUELO DE LA CASA (revision del 12/12): Yamal no sale nunca, lea lo que
# lea de `proteger` (un `los_objetivos.json` tocado a mano que no se lee
# bien no puede dejarlo a la venta). Por su id y por su nombre, como los
# INTOCABLES de la orden (que aqui no se importa: el gestor no toca el
# escritor).
SIEMPRE_PROTEGIDOS = frozenset({26271})
# Se comparan llanos (`_el_nombre_llano`): sin tildes, en minusculas y con
# un solo espacio, asi «Lamíne  YAMAL» tambien es el.
NOMBRES_QUE_NUNCA_SALEN = frozenset({"yamal", "lamine yamal"})


def activa() -> bool:
    """`BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA`, leido al llamarse. El UNICO
    sitio donde se lee. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# AYUDAS QUE NUNCA LANZAN
# ============================================================

def _int(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        return int(x)
    except (TypeError, ValueError, OverflowError):
        return defecto


def _num(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        v = float(x)
        if v != v or v in (float("inf"), float("-inf")):
            return defecto
        return v
    except (TypeError, ValueError, OverflowError):
        return defecto


def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _lista(x) -> list:
    return x if isinstance(x, list) else []


def _hora(valor):
    if valor is None:
        return None
    try:
        t = valor if isinstance(valor, datetime) else datetime.fromisoformat(
            str(valor).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return t


def _iso(t):
    t = _hora(t)
    return t.isoformat() if t else None


def _r(x, n=2):
    v = _num(x)
    return None if v is None else round(v, n)


# ============================================================
# 1. LOS OBJETIVOS Y LA ORDEN (puro)
# ============================================================

def los_objetivos(datos) -> dict:
    """
    `config/los_objetivos.json` ya leido, limpio:

        {"criterio", "ganancia": {pos: minima}, "necesidad": {pos: texto},
         "proteger": [{player_id, hasta}], "conservar": {ids}}

    Con basura o sin fichero, lo de serie (`CRITERIO_DE_SERIE`) y sin
    protegidos (`correr`, sin el fichero, no propone nada: no sabria a
    quien guardar). Nunca lanza.

    `conservar` se lee pero la mejora NO lo usa, a proposito: como en la
    rotacion (`src/actions/la_rotacion.py`), `conservar` es para los
    vendedores de liquidez, y la mejora cambia a un titular por otro
    mejor; los que mide la `necesidad` (Remiro, Olasagasti) estan en
    `conservar` y son justo los que se quieren mejorar. Para que nunca se
    proponga vender a uno, `proteger`. Antes de que la pieza puje de
    verdad, el dueno del plan tiene que decidirlo.
    """
    salida = {"criterio": dict(CRITERIO_DE_SERIE), "ganancia": dict(GANANCIA_DE_SERIE),
              "necesidad": {}, "proteger": [], "conservar": set()}
    try:
        d = _dict(datos)
        criterio = _dict(d.get("criterio_unico"))
        if criterio:
            salida["criterio"] = {**CRITERIO_DE_SERIE, **criterio,
                                  "portero": {**CRITERIO_DE_SERIE["portero"],
                                              **_dict(criterio.get("portero"))},
                                  "medio": {**CRITERIO_DE_SERIE["medio"],
                                            **_dict(criterio.get("medio"))}}
        for clave, fila in _dict(d.get("necesidad")).items():
            pos = _int(clave)
            if pos in GANANCIA_DE_SERIE and isinstance(fila, dict):
                g = _num(fila.get("ganancia_minima"))
                if g is not None:
                    salida["ganancia"][pos] = g
                salida["necesidad"][pos] = fila.get("necesidad")
        for fila in _lista(d.get("proteger")):
            pid = _el_id(fila.get("player_id") if isinstance(fila, dict) else fila)
            if pid is not None:
                salida["proteger"].append({"player_id": pid, "hasta": _dict(fila).get("hasta")})
        salida["conservar"] = {_int(_dict(f).get("player_id")) for f in _lista(d.get("conservar"))
                               if _int(_dict(f).get("player_id")) is not None}
    except Exception:                               # noqa: BLE001
        pass
    return salida


def _el_id(x):
    """El id de un jugador: un entero positivo, o un texto de solo
    cifras. None con cualquier otra cosa (un bool, un decimal, un objeto).
    Nunca lanza."""
    try:
        if isinstance(x, bool):
            return None
        if isinstance(x, int):
            return x if x > 0 else None
        if isinstance(x, str) and x.strip().isdigit():
            return _el_id(int(x.strip()))
        return None
    except Exception:                               # noqa: BLE001
        return None


def _el_nombre_llano(nombre) -> str:
    """El nombre sin tildes, en minusculas y con un solo espacio entre
    palabras («Lamíne  YAMAL» -> «lamine yamal»), para compararlo con
    `NOMBRES_QUE_NUNCA_SALEN`. Con basura, "". Nunca lanza."""
    try:
        sin_tildes = unicodedata.normalize("NFKD", str(nombre or ""))
        sin_tildes = "".join(c for c in sin_tildes if not unicodedata.combining(c))
        return " ".join(sin_tildes.lower().split())
    except Exception:                               # noqa: BLE001
        return ""


def el_proteger_se_lee(datos) -> bool:
    """
    Si `proteger` de los objetivos (el fichero ya leido) se lee ENTERO:
    una lista no vacia y cada fila un jugador, o con su id suelto o con
    un objeto con su `player_id` (los dos los lee `los_objetivos`). Con
    cualquier otra cosa (sin la clave, un objeto, una lista vacia, una
    fila sin `player_id` o con `id`) no se sabe a quien guardar y `correr`
    no propone nada (SIN_DATOS: objetivos). Revision del 12/12: con
    `{"proteger": {"player_id": 26271}}` la sombra proponia vender a
    Yamal. Nunca lanza.
    """
    try:
        filas = _dict(datos).get("proteger")
        if not isinstance(filas, list) or not filas:
            return False
        return all(_el_id(f.get("player_id") if isinstance(f, dict) else f) is not None
                   for f in filas)
    except Exception:                               # noqa: BLE001
        return False


def la_orden_vive(orden, ahora) -> bool:
    """Si la orden del gestor sigue viva (`caduca` despues de `ahora`)."""
    try:
        caduca = _hora(_dict(orden).get("caduca"))
        return caduca is not None and _hora(ahora) is not None and caduca > _hora(ahora)
    except Exception:                               # noqa: BLE001
        return False


def los_protegidos(objetivos, orden, ahora) -> set:
    """Los `proteger` de los objetivos (los que no han pasado su `hasta`)
    y, si la orden vive, los suyos. Nunca lanza."""
    salida = set()
    try:
        t = _hora(ahora)
        for fila in _dict(objetivos).get("proteger") or []:
            hasta = _hora(_dict(fila).get("hasta"))
            if hasta is None or t is None or hasta > t:
                salida.add(_int(fila.get("player_id")))
        if la_orden_vive(orden, ahora):
            for fila in _lista(_dict(orden).get("proteger")):
                salida.add(_int(_dict(fila).get("player_id")))
    except Exception:                               # noqa: BLE001
        pass
    salida.discard(None)
    return salida


def los_vetados(orden, ahora) -> set:
    """Los `no_pujar` de la orden, si vive. Nunca lanza."""
    try:
        if not la_orden_vive(orden, ahora):
            return set()
        return {_int(_dict(f).get("player_id")) for f in _lista(_dict(orden).get("no_pujar"))
                if _int(_dict(f).get("player_id")) is not None}
    except Exception:                               # noqa: BLE001
        return set()


# ============================================================
# 2. EL CRITERIO UNICO (puro)
# ============================================================

def cumple_el_criterio(entra, sale, criterio) -> tuple:
    """
    `(True, None)` o `(False, motivo)`. `entra` y `sale`: {posicion, ff,
    estado, forma, temporada, precio}. Nunca lanza.
    """
    try:
        c = {**CRITERIO_DE_SERIE, **_dict(criterio)}
        pos = _int(entra.get("posicion"))
        ff = _num(entra.get("ff"))
        if ff is None or ff < _num(c.get("ff_minimo"), 80):
            return False, "FF_BAJO"
        if c.get("sin_parte_medico") and str(entra.get("estado") or "ok") not in SANOS:
            return False, "PARTE_MEDICO"
        f_entra, f_sale = _num(entra.get("forma")), _num(sale.get("forma"))
        if f_entra is None:
            return False, "SIN_FORMA"
        if f_sale is not None and f_entra - f_sale < _num(c.get("mejora_minima_pts_ronda"), 1.5):
            return False, "NO_MEJORA_1_5"
        if pos == 1:
            por = {**CRITERIO_DE_SERIE["portero"], **_dict(c.get("portero"))}
            temporada = _num(entra.get("temporada"))
            vale = f_entra >= _num(por.get("ultimos_4_minimo"), 5.3) or (
                temporada is not None and temporada >= _num(por.get("o_temporada_minimo"), 5.2)
                and f_entra >= _num(por.get("con_ultimos_4_minimo"), 4.0))
            if not vale:
                return False, "PORTERO_FLOJO"
            tope = _num(por.get("precio_maximo"))
            if tope is not None and (_num(entra.get("precio")) or 0) > tope:
                return False, "PORTERO_CARO"
        elif pos == 3:
            med = {**CRITERIO_DE_SERIE["medio"], **_dict(c.get("medio"))}
            if f_entra < _num(med.get("ultimos_4_minimo"), 4.0):
                return False, "MEDIO_FLOJO"
        return True, None
    except Exception:                               # noqa: BLE001
        return False, "ERROR"


# ============================================================
# 3. LA CAJA DEL PLAN (puro)
# ============================================================

def el_proximo_reset(ahora):
    """Las proximas 07:00 de Madrid despues de `ahora` (en UTC)."""
    try:
        from src.gestor.puja import el_reset

        t = _hora(ahora)
        hoy = el_reset(t.astimezone(_madrid()).date().isoformat())
        if hoy is not None and hoy > t:
            return hoy
        manana = (t.astimezone(_madrid()).date() + timedelta(days=1)).isoformat()
        return el_reset(manana)
    except Exception:                               # noqa: BLE001
        return None


def _madrid():
    try:
        from zoneinfo import ZoneInfo

        return ZoneInfo("Europe/Madrid")
    except Exception:                               # noqa: BLE001
        return timezone(timedelta(hours=1))


def el_reset_mas_cercano(cuando):
    """Las 07:00 de Madrid mas cercanas a `cuando` (en UTC): las ofertas
    del Computer caducan en un reset, y la hora que se calcula con
    `hours_to_expiry` lleva el retraso de la foto. None si no se puede."""
    try:
        from src.gestor.puja import el_reset

        t = _hora(cuando)
        dia = t.astimezone(_madrid()).date()
        candidatos = [el_reset((dia + timedelta(days=d)).isoformat()) for d in (-1, 0, 1)]
        candidatos = [c for c in candidatos if c is not None]
        return min(candidatos, key=lambda c: abs(c - t)) if candidatos else None
    except Exception:                               # noqa: BLE001
        return None


def marcar_las_fases(rondas, todas=None) -> list:
    """
    Copia de `rondas` con `fase`: True si la ronda NO abre su jornada (un
    partido suelto como el Rayo-Athletic de la J8, la parte 2 de la J23 del
    07/02, una aplazada), False si la abre (la ronda normal, o el adelantado
    que la empieza, como la J23 del 02/12).

    `todas`: las rondas del calendario entero, tambien las ya jugadas (asi
    la parte 2 de la J23 sabe que la parte 1 ya fue). Sin ellas se mira
    dentro de `rondas`, un suelto y una aplazada son siempre fase y la
    ronda que ya trae `fase` se queda como viene. Pura, nunca lanza.

    OJO CON LA J23 (para el dueno del plan): lo que abre la jornada es lo
    PRIMERO que se juega de ella, aunque sea poco. El adelantado del 02/12
    (2 partidos) se lleva el colchon de 1 M y el bloque grande del 07/02 (8
    partidos) queda como FASE y solo pide >= 0. Es lo que dice la pizarra
    («control de caja al empezar esa fase»), pero el bloque grande nunca
    pide el colchon; si se quiere, se cambia aqui.
    """
    try:
        base = [r for r in _lista(todas) if isinstance(r, dict)] if todas else []
        con_todas = bool(base)
        if not con_todas:
            base = [r for r in _lista(rondas) if isinstance(r, dict)]
        abre = {}
        for r in sorted((r for r in base if _hora(r.get("inicio")) is not None),
                        key=lambda r: _hora(r.get("inicio"))):
            abre.setdefault(r.get("jornada"), _hora(r.get("inicio")))
        salida = []
        for r in _lista(rondas):
            if not isinstance(r, dict):
                continue
            if not con_todas and "fase" in r:
                salida.append(dict(r))
                continue
            ini = _hora(r.get("inicio"))
            primera = abre.get(r.get("jornada"))
            fase = bool(r.get("suelto_sin_plazo")) or (
                ini is not None and primera is not None and ini > primera)
            if not con_todas and str(r.get("clase") or "").upper() == "APLAZADA":
                fase = True
            salida.append({**r, "fase": fase})
        return salida
    except Exception:                               # noqa: BLE001
        return [dict(r) for r in _lista(rondas) if isinstance(r, dict)]


def la_caja_del_plan(base, rondas, ahora, *, fuente=None, maximo_de_puja=None,
                     resuelve=None, cobros=None) -> dict:
    """
    Lo que hace falta para comprobar una puja con las reglas de la casa:

        base                 la caja_peor de ahora (saldo - pujas vivas)
        resuelve             cuando se resuelve (el proximo reset)
        en_juego             la ronda en juego en ese momento (o None)
        cobra_desde          el momento de vender al sustituido: el reset
                             en que se resuelve la puja o, si la ronda esta
                             en juego, su final (+3 h). Con una oferta viva
                             del Computer que caduque despues, se cobra ya
        cobra_sin_oferta     sin esa oferta: el reset SIGUIENTE a ese
                             momento (el Computer solo compra a las 07:00)
        cobros               [{cuando, importe}]: otras entradas que ya se
                             saben (la prueba hacia atras: las ventas de lo
                             que la sombra ya compro). En la vuelta, []
        puntos               [{cuando, umbral, que, jornada}]: el empiece
                             de cada ronda normal (PLAZO, umbral `KAPPA`),
                             de cada fase de una ronda partida (FASE) y de
                             cada partido suelto (SUELTO), estos dos con
                             umbral 0; desde ahora hasta el primer plazo
                             despues de la ultima entrada, incluido
        maximo_de_puja       `maximumBid`

    `rondas`: las de `la_caja_de_la_vuelta.las_rondas` (con `inicio`,
    `fin`, `es_plazo` y `suelto_sin_plazo`), mejor ya pasadas por
    `marcar_las_fases` con el calendario entero. Sin rondas, ningun punto:
    la comprobacion pide entonces base - pujas >= `KAPPA`.

    `con_calendario` es True solo si alguna ronda o fase EMPIEZA despues
    de `resuelve`. La que se esta jugando no basta: si es la ultima que
    queda (fin de temporada, o un calendario cortado) y acaba antes del
    reset, no hay en_juego ni puntos y la compra pasaria sin ninguna
    regla; con False se pide la de sin calendario (1 M sin ventas). Nunca
    lanza.
    """
    t = _hora(ahora)
    salida = {"fuente": fuente, "base": _int(base), "kappa": KAPPA,
              "ahora": _iso(t), "resuelve": None, "en_juego": None, "cobra_desde": None,
              "cobra_sin_oferta": None, "cobros": [], "puntos": [],
              "maximo_de_puja": _int(maximo_de_puja), "con_calendario": False}
    try:
        res = _hora(resuelve) or el_proximo_reset(t)
        salida["resuelve"] = _iso(res)
        for c in _lista(cobros):
            cuando, importe = _hora(_dict(c).get("cuando")), _int(_dict(c).get("importe"))
            if cuando is not None and importe:
                salida["cobros"].append({"cuando": _iso(cuando), "importe": importe})
        validas = []
        for r in marcar_las_fases(rondas):
            ini, fin = _hora(_dict(r).get("inicio")), _hora(_dict(r).get("fin"))
            if ini is not None:
                validas.append((ini, fin or ini, r))
        validas.sort(key=lambda x: x[0])
        # Hace falta algo que EMPIECE despues de resolverse: la ronda que
        # se juega ahora y acaba antes del reset no deja ningun punto.
        desde = res or t
        salida["con_calendario"] = any(desde is None or ini > desde for ini, _, _ in validas)
        cobra = res
        for ini, fin, r in validas:
            if res is not None and ini <= res <= fin + timedelta(hours=HORAS_DE_PARTIDO):
                salida["en_juego"] = {"jornada": r.get("jornada"), "inicio": _iso(ini),
                                      "fin": _iso(fin)}
                cobra = fin + timedelta(hours=HORAS_DE_PARTIDO)
        salida["cobra_desde"] = _iso(cobra)
        sin_oferta = el_proximo_reset(cobra) if cobra is not None else None
        salida["cobra_sin_oferta"] = _iso(sin_oferta)
        # Hasta el primer plazo despues de la ultima entrada de dinero: a
        # partir de ahi la caja ya no cambia con lo que se sabe.
        entradas = [x for x in [res, sin_oferta] + [_hora(c["cuando"]) for c in salida["cobros"]]
                    if x is not None]
        horizonte = max(entradas) if entradas else None
        for ini, fin, r in validas:
            if t is not None and ini <= t:
                continue
            if r.get("fase"):
                salida["puntos"].append({
                    "cuando": _iso(ini), "umbral": EN_ROJO,
                    "que": "SUELTO" if r.get("suelto_sin_plazo") else "FASE",
                    "jornada": r.get("jornada")})
            elif r.get("es_plazo"):
                salida["puntos"].append({"cuando": _iso(ini), "umbral": KAPPA, "que": "PLAZO",
                                         "jornada": r.get("jornada")})
                if horizonte is not None and ini > horizonte:
                    break
    except Exception:                               # noqa: BLE001
        pass
    return salida


def _las_entradas(caja, ventas) -> list:
    """[(cuando, importe)] de lo que entra en la caja despues de ahora:
    `ventas` es un numero (todo desde `cobra_desde`, como en la V2) o una
    lista de {importe, cobra} (cada venta desde su cobro); y los `cobros`
    de la caja. Sin hora, no entra nunca."""
    caja = _dict(caja)
    entradas = []
    if isinstance(ventas, (list, tuple)):
        for v in ventas:
            importe = _int(_dict(v).get("importe"), 0) or 0
            if importe:
                entradas.append((_hora(_dict(v).get("cobra")), importe))
    else:
        importe = _int(ventas, 0) or 0
        if importe:
            entradas.append((_hora(caja.get("cobra_desde")), importe))
    for c in _lista(caja.get("cobros")):
        importe = _int(_dict(c).get("importe"), 0) or 0
        if importe:
            entradas.append((_hora(_dict(c).get("cuando")), importe))
    return entradas


def comprobar_la_caja(caja, pujas, ventas=0) -> list:
    """
    Las violaciones de las reglas de la casa (lista vacia si ninguna) de
    unas pujas propuestas (`pujas`, el total, vivas desde ahora) con las
    ventas de sus sustituidos (`ventas`: un numero que se cobra desde
    `cobra_desde`, o una lista de {importe, cobra}) contra `caja`
    (`la_caja_del_plan`). En cada punto: base - pujas + lo cobrado ANTES de
    ese momento >= su umbral; la que baja de 0 dice EN_ROJO, la que solo
    baja de 1 M, SIN_COLCHON. Nunca lanza: con basura, una violacion (no se
    propone a ciegas).
    """
    try:
        caja = _dict(caja)
        base = _int(caja.get("base"))
        if base is None:
            return ["SIN_CAJA"]
        pujado = _int(pujas, 0) or 0
        entradas = _las_entradas(caja, ventas)
        maximo = _int(caja.get("maximo_de_puja"))
        malas = []
        if maximo is not None and pujado > maximo:
            malas.append(f"MAXIMO_DE_PUJA: {pujado} > {maximo}")
        if caja.get("en_juego") or not caja.get("con_calendario"):
            if base - pujado < KAPPA:
                que = "EN_JUEGO_AL_RESOLVER" if caja.get("en_juego") else "SIN_CALENDARIO"
                malas.append(f"{que}: {base - pujado} < {KAPPA}")
        for p in _lista(caja.get("puntos")):
            cuando = _hora(_dict(p).get("cuando"))
            entra = sum(importe for c, importe in entradas
                        if c is not None and cuando is not None and c < cuando)
            queda = base - pujado + entra
            umbral = _int(p.get("umbral"), KAPPA)
            if queda < umbral:
                regla = "EN_ROJO" if queda < EN_ROJO else "SIN_COLCHON"
                malas.append(f"{p.get('que')} {p.get('cuando')}: {queda} < {umbral} ({regla})")
        return malas
    except Exception as error:                      # noqa: BLE001
        return [f"ERROR: {type(error).__name__}"]


def cuando_se_cobra(caja, oferta, precio) -> dict:
    """
    {venta, cobra, venta_de, oferta}: cuanto se espera cobrar del
    sustituido y DESDE CUANDO, con el Computer que solo compra a las 07:00.

        oferta viva que caduca despues de `cobra_desde`
                    lo que ofrece, desde `cobra_desde` (venta_de
                    OFERTA_DEL_COMPUTER)
        si no       el 95 % de `precio`, desde `cobra_sin_oferta` (la
                    oferta del reset siguiente; venta_de 95_POR_CIENTO)

    `oferta`: {importe, caduca} (`las_ofertas_vivas`) o un importe suelto,
    que sin caducidad no vale despues del reset. Nunca lanza.
    """
    try:
        caja = _dict(caja)
        o = oferta if isinstance(oferta, dict) else {"importe": oferta}
        importe = _int(o.get("importe"))
        importe = importe if importe and importe > 0 else None
        caduca, momento = _hora(o.get("caduca")), _hora(caja.get("cobra_desde"))
        if importe and caduca is not None and momento is not None and caduca > momento:
            return {"venta": importe, "cobra": _iso(momento), "venta_de": "OFERTA_DEL_COMPUTER",
                    "oferta": importe}
        return {"venta": int((_num(precio) or 0) * VENTA), "cobra": caja.get("cobra_sin_oferta"),
                "venta_de": "95_POR_CIENTO", "oferta": importe}
    except Exception:                               # noqa: BLE001
        return {"venta": 0, "cobra": None, "venta_de": "ERROR", "oferta": None}


# ============================================================
# 4. LA PROPUESTA (pura)
# ============================================================

def _ficha(p, liga, ff=None):
    """Lo que la mejora mira de un jugador: la ficha del escaparate o del
    once, completada con la de toda la liga."""
    p, lc = _dict(p), _dict(liga.get(_int(_dict(p).get("id"))))
    puntos = p.get("points") if p.get("points") is not None else lc.get("points")
    jugados = p.get("played") if p.get("played") is not None else lc.get("played")
    if jugados is None and p.get("played_home") is not None:
        jugados = (_int(p.get("played_home"), 0) or 0) + (_int(p.get("played_away"), 0) or 0)
    return {
        "id": _int(p.get("id")), "nombre": p.get("name") or lc.get("name"),
        "posicion": _int(p.get("position") if p.get("position") is not None else lc.get("position")),
        "team_id": _int(lc.get("team_id") if lc.get("team_id") is not None else p.get("team_id")),
        "points": puntos, "played": jugados,
        "precio": _int(p.get("price") if p.get("price") is not None else lc.get("price")),
        "ff": _num(ff if ff is not None else p.get("starter_probability")),
        "estado": lc.get("status") or p.get("status"),
        "sube": (None if _num(lc.get("price_increment", p.get("price_increment"))) is None
                 else _num(lc.get("price_increment", p.get("price_increment"))) > 0),
    }


def proponer(*, once, mercado, liga, ctx, modelo, caja, objetivos, cierres=(),
             protegidos=frozenset(), vetados=frozenset(), ya_pujados=frozenset(),
             plantilla=frozenset(), ofertas=None, probabilidades=None) -> dict:
    """
    El plan de UNA vuelta. Puro: todo lo que necesita llega por argumento.

        once            los 11 del once guardado (fichas con id, position…)
        mercado         los del Computer de hoy (fichas del escaparate)
        liga            {id: ficha de todaLaLiga}
        ctx             `xp.contexto`
        modelo          `puja.el_modelo`
        caja            `la_caja_del_plan`
        objetivos       `los_objetivos`
        cierres         las fotos de cierre de ANTES de ahora ({id: [pts,
                        jugados, ...]}), en orden
        ofertas         {id: {importe, caduca}} de las ofertas vivas del
                        Computer por los nuestros (`las_ofertas_vivas`;
                        un importe suelto, sin caducidad, no vale despues
                        del reset: ver `cuando_se_cobra`)
        probabilidades  {id: % de FF} de los nuestros

    Devuelve {"cambios", "descartados", "candidatos", "violaciones",
    "motivo"}. Nunca lanza.
    """
    from src.gestor import puja as P, xp as X

    salida = {"cambios": [], "descartados": [], "candidatos": 0, "violaciones": [],
              "motivo": None}
    try:
        liga = liga if isinstance(liga, dict) else {}
        objetivos = objetivos if isinstance(objetivos, dict) else los_objetivos(None)
        criterio = objetivos.get("criterio") or CRITERIO_DE_SERIE
        ganancia = objetivos.get("ganancia") or GANANCIA_DE_SERIE
        ofertas = ofertas if isinstance(ofertas, dict) else {}
        probabilidades = probabilidades if isinstance(probabilidades, dict) else {}
        n_forma = _int(criterio.get("partidos_de_la_forma"), X.FORMA) or X.FORMA
        nuestros = {_int(x) for x in plantilla or ()} | {
            _int(_dict(p).get("id")) for p in once or []}

        def con_forma(f):
            serie = X.la_serie(f["id"], cierres, f["points"], f["played"])
            f["forma"] = X.forma(serie, n_forma)
            f["temporada"] = X.de_temporada(f["points"], f["played"])
            f["xp"] = X.xp_rondas(ctx, {"points": f["points"], "played": f["played"],
                                       "position": f["posicion"], "team_id": f["team_id"]},
                                  f["ff"])
            return f

        # Los protegidos que llegan y, pase lo que pase, el suelo de la
        # casa: Yamal no es nunca el sustituido.
        guardados = {_int(x) for x in protegidos or ()} | set(SIEMPRE_PROTEGIDOS)
        titulares = []
        for p in once or []:
            pid = _int(_dict(p).get("id"))
            nombre = _el_nombre_llano(_dict(p).get("name") or _dict(liga.get(pid)).get("name"))
            if pid is None or pid in guardados or nombre in NOMBRES_QUE_NUNCA_SALEN:
                continue
            ff = probabilidades.get(pid)
            if ff is None:
                ff = _dict(p).get("starter_probability")
            titulares.append(con_forma(_ficha(p, liga, ff)))

        posibles = []
        for p in mercado or []:
            f = _ficha(p, liga)
            if f["id"] is None or f["id"] in nuestros:
                continue
            salida["candidatos"] += 1
            if f["id"] in vetados:
                salida["descartados"].append({"id": f["id"], "nombre": f["nombre"],
                                              "motivo": "VETADO_POR_LA_ORDEN"})
                continue
            if f["id"] in ya_pujados:
                salida["descartados"].append({"id": f["id"], "nombre": f["nombre"],
                                              "motivo": "YA_HAY_PUJA_NUESTRA"})
                continue
            if not f["precio"] or f["posicion"] is None:
                continue
            f = con_forma(f)
            mejor, motivo = None, "SIN_TITULAR_DE_SU_PUESTO"
            for s in titulares:
                if s["posicion"] != f["posicion"]:
                    continue
                ok, por_que = cumple_el_criterio(f, s, criterio)
                if not ok:
                    motivo = por_que
                    continue
                xe, xs = f["xp"].get("por_ronda"), s["xp"].get("por_ronda")
                if xe is None:
                    motivo = "SIN_XP"
                    continue
                gana = xe - (xs or 0.0)
                if gana < (ganancia.get(f["posicion"]) if ganancia.get(f["posicion"]) is not None
                           else 0.5):
                    motivo = "GANA_POCO"
                    continue
                if mejor is None or gana > mejor[0]:
                    mejor = (gana, s)
            if mejor is None:
                salida["descartados"].append({"id": f["id"], "nombre": f["nombre"],
                                              "posicion": f["posicion"], "forma": _r(f["forma"]),
                                              "motivo": motivo})
                continue
            gana, s = mejor
            puja = P.la_puja(modelo, f["precio"], sube=f["sube"],
                             puntos=P.da_puntos(f["forma"], f["ff"], f["posicion"]),
                             tesis="PUNTOS", maximo=_dict(caja).get("maximo_de_puja"))
            if puja is None:
                salida["descartados"].append({"id": f["id"], "nombre": f["nombre"],
                                              "motivo": "SIN_PUJA_POSIBLE"})
                continue
            cobro = cuando_se_cobra(caja, ofertas.get(s["id"]), s["precio"])
            posibles.append({
                "entra": f["id"], "entra_nombre": f["nombre"], "sale": s["id"],
                "sale_nombre": s["nombre"], "posicion": f["posicion"],
                "ganancia_por_ronda": _r(gana, 3),
                "xp_entra": _r(f["xp"].get("por_ronda"), 3), "xp_sale": _r(s["xp"].get("por_ronda"), 3),
                "xp_rondas_entra": f["xp"].get("rondas"), "xp_motivo": f["xp"].get("motivo"),
                "forma_entra": _r(f["forma"]), "forma_sale": _r(s["forma"]),
                "ff_entra": f["ff"], "ff_sale": s["ff"], "sube": f["sube"],
                "precio": f["precio"], "puja": puja["importe"], "prima": puja["prima"],
                "p_ganar": _r(puja["p_ganar"], 3), "p_rival": _r(puja["p_rival"], 3),
                "regla_de_la_puja": puja["regla"], "venta": cobro["venta"],
                "venta_de": cobro["venta_de"], "cobra": cobro["cobra"],
                "oferta_viva": cobro["oferta"],
                "pts_ronda_por_millon": _r(gana / (puja["importe"] / 1e6), 3)
                if puja["importe"] else None,
            })

        posibles.sort(key=lambda c: (-(c["ganancia_por_ronda"] or 0), c["puja"]))
        usados, pujado, ventas = set(), 0, []
        for c in posibles:
            if len(salida["cambios"]) >= MAXIMO_POR_VUELTA:
                break
            if c["entra"] in usados or c["sale"] in usados:
                continue
            venta = {"importe": c["venta"], "cobra": c["cobra"]}
            malas = comprobar_la_caja(caja, pujado + c["puja"], ventas + [venta])
            if malas:
                salida["descartados"].append({"id": c["entra"], "nombre": c["entra_nombre"],
                                              "motivo": "NO_CABE_EN_LA_CAJA", "puja": c["puja"],
                                              "sale": c["sale_nombre"], "por_que": malas[:3]})
                continue
            usados |= {c["entra"], c["sale"]}
            pujado += c["puja"]
            ventas.append(venta)
            c["caja_al_resolver"] = (_int(_dict(caja).get("base"), 0) or 0) - pujado
            salida["cambios"].append(c)

        salida["violaciones"] = violaciones(salida["cambios"], caja)
        # Los que no caben en la caja van delante: son los que cumplian todo
        # lo demas, y en la V2 el recorte a 8 los tiraba sin decirlo.
        salida["descartados"] = sorted(
            salida["descartados"],
            key=lambda d: d.get("motivo") != "NO_CABE_EN_LA_CAJA")[:DESCARTADOS_QUE_SE_APUNTAN]
        salida["motivo"] = "PROPONE" if salida["cambios"] else "NADA_QUE_PROPONER"
    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"ERROR: {type(error).__name__}: {error}"
    return salida


def la_linea_de_la_caja(cambios, caja) -> list:
    """
    La caja de la casa punto a punto con los cambios elegidos, contada
    APARTE de `comprobar_la_caja`: un paseo por el tiempo con los cobros
    de cada cambio (su `venta` desde su `cobra`) y los de la caja.

        [{cuando, que, jornada, caja, umbral, ok}]

    Los puntos: el reset si la ronda esta en juego (EN_JUEGO_AL_RESOLVER) o, sin
    calendario, el reset (SIN_CALENDARIO), los dos con 1 M y sin ventas;
    y el empiece de cada ronda y fase de `caja["puntos"]`. Las pujas
    cuentan desde ahora (son pujas vivas). Sin base, []. Nunca lanza.

    LO QUE NO ES: una comprobacion independiente de las fases ni de las
    horas de cobro. Lee los mismos `caja["puntos"]` y el mismo `cobra` de
    cada cambio que `comprobar_la_caja`: una fase que `la_caja_del_plan`
    no vea, o una venta con mala hora, se le escapa igual. Lo que si
    prueba es que la suma cuadra. Lo mas independiente es
    `la_caja_en_cada_ronda` de la prueba hacia atras: la caja de verdad en
    cada ronda de su ventana, no solo en las de `caja["puntos"]`, y cada
    venta desde la mas tardia de este `cobra` y el de su propia regla
    (`el_cobro_por_su_regla`, alli). No ve lo que tampoco ve alli: una
    fase que `las_rondas` y `marcar_las_fases` no traen (las dos las
    usan), una ronda sin fila fresca de la bitacora, ni el cobro con una
    oferta viva del Computer (no hay guardadas). Ver QUE HACE, 6.
    """
    try:
        caja = _dict(caja)
        base = _int(caja.get("base"))
        if base is None:
            return []
        cambios = [c for c in _lista(cambios) if isinstance(c, dict)]
        pujado = sum(_int(c.get("puja"), 0) or 0 for c in cambios)
        dinero = [(_hora(c.get("cobra")), _int(c.get("venta"), 0) or 0) for c in cambios]
        dinero += [(_hora(_dict(c).get("cuando")), _int(_dict(c).get("importe"), 0) or 0)
                   for c in _lista(caja.get("cobros"))]
        dinero = sorted((t, x) for t, x in dinero if t is not None and x)
        puntos = []
        if caja.get("en_juego") or not caja.get("con_calendario"):
            puntos.append((_hora(caja.get("resuelve")) or _hora(caja.get("ahora")),
                           "EN_JUEGO_AL_RESOLVER" if caja.get("en_juego") else "SIN_CALENDARIO",
                           _dict(caja.get("en_juego")).get("jornada"), KAPPA, False))
        for p in _lista(caja.get("puntos")):
            puntos.append((_hora(_dict(p).get("cuando")), p.get("que"), p.get("jornada"),
                           _int(p.get("umbral"), KAPPA), True))
        linea = []
        for cuando, que, jornada, umbral, con_cobros in sorted(
                puntos, key=lambda x: (x[0] is None, x[0] or datetime.min.replace(tzinfo=timezone.utc))):
            cobrado = 0
            if con_cobros and cuando is not None:
                for t, importe in dinero:
                    if t >= cuando:
                        break
                    cobrado += importe
            queda = base - pujado + cobrado
            linea.append({"cuando": _iso(cuando), "que": que, "jornada": jornada,
                          "caja": queda, "umbral": umbral, "ok": queda >= umbral})
        return linea
    except Exception as error:                      # noqa: BLE001
        return [{"cuando": None, "que": f"ERROR: {type(error).__name__}", "jornada": None,
                 "caja": None, "umbral": None, "ok": False}]


def violaciones(cambios, caja) -> list:
    """La comprobacion APARTE de la caja de los cambios elegidos (el
    criterio de encendido pide 0 en el 100 % de las vueltas), con
    `la_linea_de_la_caja` y `maximumBid`. Puede fallar: si los cambios
    rompen una regla de la casa, lo dice. Con los mismos puntos y las
    mismas horas de cobro que `comprobar_la_caja`: 0 aqui dice que las
    dos sumas cuadran, no que no falte una fase ni que una venta lleve
    bien su hora (eso lo mira la prueba hacia atras; ver
    `la_linea_de_la_caja`). Nunca lanza."""
    try:
        cambios = [c for c in _lista(cambios) if isinstance(c, dict)]
        if not cambios:
            return []
        caja = _dict(caja)
        if _int(caja.get("base")) is None:
            return ["SIN_CAJA"]
        malas = []
        pujado = sum(_int(c.get("puja"), 0) or 0 for c in cambios)
        maximo = _int(caja.get("maximo_de_puja"))
        if maximo is not None and pujado > maximo:
            malas.append(f"MAXIMO_DE_PUJA: {pujado} > {maximo}")
        for p in la_linea_de_la_caja(cambios, caja):
            if p["ok"]:
                continue
            if p["que"] in ("EN_JUEGO_AL_RESOLVER", "SIN_CALENDARIO"):
                malas.append(f"{p['que']}: {p['caja']} < {p['umbral']}")
                continue
            regla = "EN_ROJO" if (p["caja"] is None or p["caja"] < EN_ROJO) else "SIN_COLCHON"
            malas.append(f"{p['que']} {p['cuando']}: {p['caja']} < {p['umbral']} ({regla})")
        return malas
    except Exception as error:                      # noqa: BLE001
        return [f"ERROR: {type(error).__name__}"]


# ============================================================
# 5. EL DISCO Y LA VUELTA
# ============================================================

def _leer(ruta, defecto):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return defecto


def _leer_jsonl(ruta) -> list:
    filas = []
    try:
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if not linea:
                continue
            try:
                filas.append(json.loads(linea))
            except ValueError:
                continue
    except Exception:                               # noqa: BLE001
        pass
    return filas


def _la_ultima_foto(carpeta=None) -> dict:
    try:
        fotos = sorted(Path(carpeta or FOTOS).glob("snapshot_*.json"))
        return _leer(fotos[-1], {}) if fotos else {}
    except Exception:                               # noqa: BLE001
        return {}


def los_cierres_de_antes(filas, ahora) -> list:
    """Las fotos de cierre (`puntos_por_jornada.jsonl`) cerradas antes de
    `ahora`, en orden: solo su `players`. Nunca lanza."""
    try:
        t = _hora(ahora)
        buenas = []
        for f in filas or []:
            cuando = _hora(_dict(f).get("cerrada_en")) or _hora(_dict(f).get("at"))
            if cuando is not None and (t is None or cuando < t) and isinstance(f.get("players"), dict):
                buenas.append((cuando, f["players"]))
        buenas.sort(key=lambda x: x[0])
        return [p for _, p in buenas]
    except Exception:                               # noqa: BLE001
        return []


def el_modelo_de_puja(escaparates, eventos, precios, cierres_filas, libro_de_pujas):
    """El modelo de `puja`, con la forma de cada subasta medida con los
    cierres de antes de su dia. Nunca lanza (modelo vacio)."""
    from src.gestor import puja as P, xp as X

    try:
        ordenados = sorted(
            ((_hora(_dict(f).get("cerrada_en")), _dict(f).get("players"))
             for f in cierres_filas or [] if _hora(_dict(f).get("cerrada_en"))
             and isinstance(_dict(f).get("players"), dict)),
            key=lambda x: x[0])

        def forma_de(pid, dia, ficha):
            reset = P.el_reset(dia)
            antes = [pl for t, pl in ordenados if reset is not None and t < reset]
            return X.forma(X.la_serie(pid, antes, ficha.get("points"), ficha.get("played")))

        subastas = P.las_subastas(escaparates, eventos, precios=precios, forma_de=forma_de)
        return P.el_modelo(subastas, libro_de_pujas)
    except Exception:                               # noqa: BLE001
        return P.entrenar([])


def la_base(status, ahora, *, caja_ruta=None, carpeta_fotos=None, calendario=None) -> dict:
    """
    {fuente, base, maximo_de_puja, rondas, ya_pujados, cobros}: la
    caja_peor de `la_caja_de_la_vuelta` si es de esta vuelta; si no, la
    foto; si no, el panel. Las rondas, las de la caja o las del
    calendario, con `fase` mirada en el calendario entero
    (`marcar_las_fases`). Nunca lanza.

    Con la caja de la vuelta, la base es su caja_peor de AHORA, y sus
    cobros seguros de despues van aparte, en `cobros`, con su hora (para
    `la_caja_del_plan`). La caja_peor del proximo plazo ya los sumaba, y
    la V3 aplica la base tambien a las fases de ANTES del plazo: un cobro
    del jueves habria contado en el suelto del miercoles. Hoy no cambia
    nada (los cobros seguros no tienen fuente y siempre son []).
    """
    salida = {"fuente": None, "base": None, "maximo_de_puja": None, "rondas": [],
              "ya_pujados": set(), "cobros": []}
    try:
        from src.analysis import la_caja_de_la_vuelta as C

        todas = C.las_rondas(calendario or {})
        rondas_del_calendario = marcar_las_fases(C.las_que_vienen(todas, ahora), todas)
        caja = C.leer(caja_ruta or CAJA)
        if caja and C.es_de_esta_vuelta(caja, ahora=ahora):
            t = _hora(ahora) or datetime.now(timezone.utc)
            desglose = C.el_desglose(caja, t)
            if desglose:
                # Los que `el_desglose` no ha sumado a la de ahora (los que
                # tienen hora y es despues de ahora) entran con su hora.
                cobros = []
                for c in _lista(_dict(caja.get("foto")).get("cobros_seguros")):
                    cuando, importe = _hora(_dict(c).get("cuando")), _int(_dict(c).get("importe"))
                    if cuando is not None and cuando > t and importe:
                        cobros.append({"cuando": _iso(cuando), "importe": importe})
                rondas = (marcar_las_fases(caja.get("plazos"), todas) if caja.get("plazos")
                          else rondas_del_calendario)
                salida.update({"fuente": "LA_CAJA_DE_LA_VUELTA", "base": desglose["caja_peor"],
                               "maximo_de_puja": _int(_dict(caja.get("foto")).get("maximo_de_puja")),
                               "rondas": rondas, "cobros": cobros,
                               "ya_pujados": {_int(k) for k in desglose["por_jugador"]}})
                return salida
        foto = C.la_foto(_la_ultima_foto(carpeta_fotos))
        if foto and foto.get("saldo") is not None:
            pujas = {_int(k): _int(_dict(v).get("amount"), 0) or 0
                     for k, v in _dict(foto.get("pujas_vivas")).items()}
            salida.update({"fuente": "LA_FOTO", "base": foto["saldo"] - sum(pujas.values()),
                           "maximo_de_puja": foto.get("maximo_de_puja"),
                           "rondas": rondas_del_calendario, "ya_pujados": set(pujas)})
            return salida
        resumen = _dict(_dict(status).get("summary"))
        saldo = _int(resumen.get("balance"))
        if saldo is not None:
            comprometido = _int(_dict(_dict(status).get("pujas_del_dueno")).get("committed"))
            if comprometido is None:
                comprometido = _int(_dict(_dict(status).get("solvency_clock")).get("committed_bids"), 0)
            pujados = set()
            for op in _lista(_dict(_dict(status).get("exposure")).get("operations")):
                pujados |= {_int(x) for x in _lista(_dict(op).get("player_ids"))
                            if _int(x) is not None}
            salida.update({"fuente": "EL_PANEL", "base": saldo - (comprometido or 0),
                           "maximo_de_puja": _int(resumen.get("maximum_bid")),
                           "rondas": rondas_del_calendario, "ya_pujados": pujados})
    except Exception:                               # noqa: BLE001
        pass
    return salida


def las_ofertas(status) -> dict:
    """{id: importe} de las ofertas vivas del Computer por los nuestros
    (`offers` del panel). Nunca lanza."""
    salida = {}
    try:
        for o in _lista(_dict(status).get("offers")):
            o = _dict(o)
            ids = _lista(o.get("player_ids"))
            if str(o.get("counterparty") or "").upper() != "COMPUTER" or len(ids) != 1:
                continue
            if o.get("expired"):
                continue
            pid, importe = _int(ids[0]), _int(o.get("amount"))
            if pid is not None and importe:
                salida[pid] = max(salida.get(pid, 0), importe)
    except Exception:                               # noqa: BLE001
        pass
    return salida


def la_hora_del_panel(status):
    """La hora a la que se hizo el panel (`meta.generated_at`), en UTC.
    `src/telemetry/dashboard_state.py` la apunta con `datetime.now()` sin
    zona y la vuelta corre con TZ Europe/Madrid: sin zona es hora de
    MADRID (como
    `la_rotacion.la_hora_de_la_foto`). None si no esta o no se lee. Nunca
    lanza."""
    try:
        valor = _dict(_dict(status).get("meta")).get("generated_at")
        if valor is None:
            return None
        t = valor if isinstance(valor, datetime) else datetime.fromisoformat(
            str(valor).replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=_madrid())
        return t.astimezone(timezone.utc)
    except Exception:                               # noqa: BLE001
        return None


def las_ofertas_vivas(status, ahora) -> dict:
    """
    {id: {importe, caduca}} de las ofertas vivas del Computer por los
    nuestros (`offers` del panel, las mismas que `las_ofertas`). `caduca`:
    la hora del panel (`la_hora_del_panel`; sin ella, `ahora`) +
    `hours_to_expiry`, llevada a las 07:00 mas cercanas (caducan en un
    reset); sin `hours_to_expiry`, None, y entonces la oferta no cuenta
    despues del reset (`cuando_se_cobra`). Nunca lanza.

    POR QUE LA HORA DEL PANEL: `hours_to_expiry` se cuenta desde que se
    hizo el panel, no desde ahora. Con un panel de mas de unas 12 h,
    `ahora` + horas caia en el reset SIGUIENTE y la oferta del Computer
    parecia viva un dia mas. En la vuelta da igual (el panel se hace justo
    antes), pero no con una foto vieja.
    """
    salida = {}
    try:
        t = la_hora_del_panel(status) or _hora(ahora)
        for o in _lista(_dict(status).get("offers")):
            o = _dict(o)
            ids = _lista(o.get("player_ids"))
            if str(o.get("counterparty") or "").upper() != "COMPUTER" or len(ids) != 1:
                continue
            if o.get("expired"):
                continue
            pid, importe = _int(ids[0]), _int(o.get("amount"))
            if pid is None or not importe or importe <= 0:
                continue
            horas = _num(o.get("hours_to_expiry"))
            caduca = (el_reset_mas_cercano(t + timedelta(hours=horas))
                      if t is not None and horas is not None and horas > 0 else None)
            antes = salida.get(pid)
            if antes is None or importe > antes["importe"]:
                salida[pid] = {"importe": importe, "caduca": _iso(caduca)}
    except Exception:                               # noqa: BLE001
        pass
    return salida


def apuntar(fila, ruta=None) -> bool:
    """Una linea mas en el plan en sombra. True si se escribio. Nunca
    lanza."""
    try:
        Path(ruta or PLAN).parent.mkdir(parents=True, exist_ok=True)
        # `Path(ruta or PLAN)` tal cual: es lo que lee el censo de los
        # libros (`los_libros.escritos_por_el_codigo`).
        with Path(ruta or PLAN).open("a", encoding="utf-8") as f:
            f.write(json.dumps(fila, ensure_ascii=False, default=str) + "\n")
        return True
    except Exception:                               # noqa: BLE001
        return False


def correr(*, ahora=None, rutas=None, apuntar_en=None) -> dict:
    """
    UNA vuelta de la mejora nueva en sombra: lee, propone y apunta una
    linea. `rutas` cambia de donde se lee (claves: status, calendario,
    cierres, escaparate, tablon, precios, pujas, caja, fotos, objetivos,
    orden); `apuntar_en`, donde se escribe. Apagada, no lee nada y
    devuelve {"activa": False, "motivo": "APAGADA"}. Nunca lanza.
    """
    salida = {"activa": activa(), "motivo": None, "apuntada": False, "fila": None}
    if not salida["activa"]:
        salida["motivo"] = "APAGADA"
        return salida
    try:
        from src.gestor import puja as P, xp as X

        r = {"status": STATUS, "calendario": CALENDARIO, "cierres": CIERRES,
             "escaparate": ESCAPARATE, "tablon": TABLON, "precios": PRECIOS, "pujas": PUJAS,
             "caja": CAJA, "fotos": FOTOS, "objetivos": OBJETIVOS, "orden": ORDEN,
             **_dict(rutas)}
        t = _hora(ahora) or datetime.now(timezone.utc)
        status = _dict(_leer(r["status"], {}))
        calendario = _dict(_leer(r["calendario"], {}))
        filas_cierres = _leer_jsonl(r["cierres"])
        # Sin `los_objetivos.json` no se sabe a quien guardar (Yamal esta en
        # su `proteger`): no se propone nada (SIN_DATOS), como el parte que
        # vende sin la orden. Tampoco si su `proteger` no se lee entero
        # (`el_proteger_se_lee`, revision del 12/12): leido a medias guarda
        # a menos de los que dice. Si se lee y otra clave trae basura, lo
        # de serie en esa clave (`los_objetivos`). Yamal, ademas, no sale
        # nunca (`SIEMPRE_PROTEGIDOS`, en `proponer`).
        datos_de_objetivos = _leer(r["objetivos"], None)
        objetivos = los_objetivos(datos_de_objetivos)
        orden = _dict(_leer(r["orden"], {}))

        liga = {}
        for p in _lista(_dict(status.get("todaLaLiga")).get("players")):
            if _int(_dict(p).get("id")) is not None:
                liga[_int(p["id"])] = p
        once = _lista(_dict(status.get("lineup")).get("players"))
        mercado = _lista(_dict(status.get("libro_del_escaparate")).get("players"))
        plantilla = {_int(_dict(p).get("id")) for p in
                     _lista(_dict(status.get("roster")).get("players"))}
        probabilidades = {}
        for bloque in ("roster", "lineup"):
            for p in _lista(_dict(status.get(bloque)).get("players")):
                pid = _int(_dict(p).get("id"))
                if pid is not None and p.get("starter_probability") is not None \
                        and pid not in probabilidades:
                    probabilidades[pid] = p.get("starter_probability")

        base = la_base(status, t, caja_ruta=r["caja"], carpeta_fotos=r["fotos"],
                       calendario=calendario)
        caja = la_caja_del_plan(base["base"], base["rondas"], t, fuente=base["fuente"],
                                maximo_de_puja=base["maximo_de_puja"], cobros=base["cobros"])
        clasificacion = _dict(_dict(status.get("league_center")).get("laliga")).get("standings")
        ctx = X.contexto(list(liga.values()), calendario, clasificacion, t)
        modelo = el_modelo_de_puja(_leer_jsonl(r["escaparate"]), _leer(r["tablon"], []),
                                   _dict(_leer(r["precios"], {})).get("players"),
                                   filas_cierres, _leer(r["pujas"], None))

        sin_objetivos = (not isinstance(datos_de_objetivos, dict)
                         or not el_proteger_se_lee(datos_de_objetivos))
        if not once or not mercado or base["base"] is None or sin_objetivos:
            plan = {"cambios": [], "descartados": [], "candidatos": len(mercado),
                    "violaciones": [],
                    "motivo": "SIN_DATOS: " + ", ".join(
                        x for x, falta in (("once", not once), ("mercado", not mercado),
                                           ("caja", base["base"] is None),
                                           ("objetivos", sin_objetivos)) if falta)}
        else:
            plan = proponer(
                once=once, mercado=mercado, liga=liga, ctx=ctx, modelo=modelo, caja=caja,
                objetivos=objetivos, cierres=los_cierres_de_antes(filas_cierres, t),
                protegidos=los_protegidos(objetivos, orden, t),
                vetados=los_vetados(orden, t), ya_pujados=base["ya_pujados"],
                plantilla=plantilla, ofertas=las_ofertas_vivas(status, t),
                probabilidades=probabilidades)

        fila = {
            "version": VERSION_DE_LA_FILA, "at": t.isoformat(),
            "vuelta": os.environ.get("GITHUB_RUN_ID"),
            "motivo": plan["motivo"], "caja": caja,
            "cambios": plan["cambios"], "descartados": plan["descartados"],
            "linea_de_la_caja": la_linea_de_la_caja(plan["cambios"], caja),
            "candidatos": plan["candidatos"], "violaciones": plan["violaciones"],
            "xp": {"con_calendario": ctx.get("con_calendario"), "motivo": ctx.get("motivo"),
                   "rondas": [x.get("label") for x in ctx.get("rondas") or []]},
            "modelo_de_puja": {**P.resumen(modelo), "ajuste": modelo.get("ajuste")},
        }
        salida["fila"] = fila
        salida["motivo"] = plan["motivo"]
        salida["apuntada"] = apuntar(fila, apuntar_en)
    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"ERROR: {type(error).__name__}: {error}"
    return salida


def en_la_vuelta() -> dict | None:
    """Lo que llama la mejora de siempre al acabar. Apagada, None sin leer
    nada. Encendida, corre, imprime un resumen y nunca lanza."""
    try:
        if not activa():
            return None
        r = correr()
        fila = r.get("fila") or {}
        caja = fila.get("caja") or {}
        print("=" * 100)
        print("LA MEJORA NUEVA EN SOMBRA (no escribe en Biwenger)")
        print("=" * 100)
        print(f"  {r.get('motivo')}  caja {caja.get('fuente')} {caja.get('base')}  "
              f"resuelve {caja.get('resuelve')}  en juego {bool(caja.get('en_juego'))}  "
              f"apuntada {r.get('apuntada')}")
        for c in fila.get("cambios") or []:
            print(f"  entra {c['entra_nombre']} por {c['sale_nombre']}: "
                  f"{c['ganancia_por_ronda']:+} pts/ronda, puja {c['puja']:,} "
                  f"({c['prima']:+.1%}, P(ganar) {c['p_ganar']}, {c['regla_de_la_puja']}); "
                  f"venta {c.get('venta') or 0:,} desde {c.get('cobra')} ({c.get('venta_de')})")
        if fila.get("violaciones"):
            print(f"  VIOLACIONES DE CAJA: {fila['violaciones']}")
        return r
    except Exception as error:                      # noqa: BLE001
        print(f"  la mejora nueva en sombra: {type(error).__name__}")
        return None


def main() -> int:
    if not activa():
        print(f"LA MEJORA NUEVA EN SOMBRA: apagada ({ENV}).")
        return 0
    en_la_vuelta()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
