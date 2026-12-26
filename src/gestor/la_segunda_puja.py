"""
LA SEGUNDA PUJA (23/12/2026, V5, pieza A).

QUE MIDE

    Para un jugador del Computer, la puja RIVAL mas alta que cabe esperar
    (la «segunda», si la nuestra fuera la primera), como multiplo de su
    precio, y cuantos rivales pujaran. Con lo que de verdad paso:

        el escaparate   `data/trading/libro_del_escaparate.jsonl`: los 20
                        del Computer de cada dia de mercado, con su precio
                        (el de la ficha), puntos, partidos y posicion (desde
                        el 17/09). Cada uno es una subasta: tambien las que
                        nadie pujo, que el tablon no ensena.
        el tablon       `data/rival_intelligence/board_events.json`: cada
                        venta del Computer (evento `market`, entrada sin
                        `from`) con el importe del ganador (`amount`, `to`)
                        y, como mucho, DOS pujas perdedoras (`bids`). Las
                        reemisiones del mismo hecho se juntan (la que trae
                        mas pujas).
        si subio        cuanto subio en el reset de ese dia: el libro de la
                        ronda (`priceIncrement` de cada jugador del
                        mercado, desde el 03/12), `price_history.json` (el
                        ultimo precio de las 36 h antes del reset), el
                        escaparate de la vispera o el libro de la
                        valoracion de la vispera, por ese orden.

    De cada subasta resuelta sale R = la mejor puja que no es nuestra /
    precio (0 si nadie mas pujo) y cuantos rivales pujaron (de los que se
    ven: el tablon ensena tres pujas como mucho).

LA ESTIMACION (`estimar`)

    Para un candidato (precio, cuanto sube, puntos por partido, posicion):
    las subastas resueltas del mismo lado (si sube, las que subieron; si
    no, las que no; sin saber si sube, no hay estimacion), cada una con un
    PESO por parecido:

        precio      exp(-(ln(p_i / p))^2 / 2 s^2), s = ln 2 (el doble de
                    precio pesa 0,61)
        subida      la misma campana sobre el % de subida, s = 1,5 puntos
        puntos      la misma sobre los puntos por partido, s = 1,5
        posicion    la misma posicion 1; otra, `PESO_OTRA_POSICION`
        recencia    0,5 ** (dias / `VIDA_MEDIA_DIAS`)

    y de ahi, con los pesos: P(alguien mas puja), cuantos rivales pujan de
    media y los cuantiles de R. Los cuantiles `p20`, `p50`, `p75` y `p90`
    son los de la puja rival mas alta CONTANDO las subastas sin rival
    (R = 0): con P(rival) por debajo de 0,5 el p50 es 0 (no se espera
    rival), y por debajo de 0,8 el p20 es 0. Los `*_si_hay` son los mismos
    solo entre las subastas con rival. Con menos de `MINIMO_EFECTIVO`
    subastas efectivas ((suma de pesos)^2 / suma de pesos^2), None: no se
    sabe.

    LA CAJA DE LOS RIVALES (opcional, `cajas_rivales`): {manager: lo mas
    que puede pujar hoy}. La puja de ese manager en cada subasta se recorta
    a lo que podria pujar hoy por este jugador (y si no le llega ni al
    precio, no cuenta). La foto de la ronda no la trae: hoy no la pasa
    nadie.

LA DECISION (`decidir_la_puja`)

    Con el maximo que la regla de siempre esta dispuesta a pagar
    (`maximo`) y lo minimo que puja la ronda (`minimo`: la ronda pasa
    precio + 1 % terminado en 9.900, sin pasar del maximo):

        sin datos            la puja de siempre (`maximo`)
        no se espera rival   `minimo` (sin prima de mas)
        p20 rival >= maximo  NO SE PUJA: con el maximo se ganaria menos de
                             1 de cada 5 (`UMBRAL_DE_NO_PUJAR`; un empate
                             es perder) y el credito queda libre. Con mas
                             opciones se puja: una puja perdida no cuesta
                             nada y la ronda no anda corta de credito
        si no                la primera en 9.900 por encima del p75 rival,
                             nunca menos que `minimo` ni mas que `maximo`
                             (con el p75 por encima, el maximo)

    Siempre entre `minimo` y `maximo`: nunca por encima de lo que ya
    pujaba la regla de siempre (con sus topes).

    LA GUARDIA DEL 9.900 (26/12/2026, V6). Lo que propone la regla (sin
    rival, por encima del p75, hasta el maximo) termina SIEMPRE en 9.900,
    no baja de lo que pide el vendedor ni de `minimo` y no pasa de
    `maximo`: «el maximo» es la puja mas alta en 9.900 que no pasa de el
    (la del tope por viaje, 3.000.000, es 2.999.900) y el no pujar se mide
    contra ella. Si entre el suelo y el maximo no cabe ninguna en 9.900, la
    regla no propone nada: la de siempre (`SIN_9900`), salvo que el p20
    rival llegue al maximo (no se puja). En la ronda pasa a menos de 64 h
    de la jornada: la de siempre es precio + 1 % (1.879.000 por 1.860.000)
    y el minimo tambien (precio + 1 % en 9.900, 1.879.900, pasa de ella).

    LA RAMA QUE BAJA LA PUJA SOLO EXISTE POR DEBAJO DE 1 M (26/12/2026, V6).
    En la ronda el minimo es precio + 1 % en 9.900 y el maximo la prima de
    la cartera. Con LAS PRIMAS MEDIDAS (las de produccion: +6 % por debajo
    de 1 M, +1 % de ahi para arriba) los dos coinciden de 1 M para arriba,
    y a menos de 64 h de la jornada tambien (el maximo es precio + 1 %):
    ahi SIN_RIVAL y POR_ENCIMA_DEL_P75 pujan el maximo, lo mismo que la de
    siempre. Solo por debajo de 1 M y a 64 h o mas la regla puede pujar
    menos que la de siempre (un jugador de 900.000: 909.900 en vez de
    959.900). En la prueba hacia atras de la ronda (29 pujas) no se dio ni
    una vez: lo unico medido es NO pujar. Por eso en la ronda pujar menos
    va detras de un segundo interruptor (el de bajar la puja,
    `..._BAJA_LA_PUJA` en `la_ronda_de_la_manana`, nace APAGADO): sin el,
    la regla solo decide no pujar y, si puja, puja el maximo (la decision
    guarda lo que habria propuesto en `propuesta`).

LO MEDIDO (23/12/2026, `scripts/la_prueba_de_la_segunda_puja.py`)

    La muestra es corta: 1.780 subastas resueltas del escaparate (17/09 a
    22/12), de las que solo 152 son de jugadores que subian (114 con
    rival). Hacia delante (cada subasta de los que subian desde el 20/10
    con solo las de antes de su dia, n = 116), la mejor rival quedo en o
    por debajo del p20 esperado el 23 % de las veces, del p50 el 44 % y
    del p75 el 72 %: los rivales pujan algo mas de lo que dice el
    estimador. Las campanas y la vida media no se ajustaron a la muestra:
    con vida media de 20 a 90 dias o campanas mas anchas o estrechas el
    Brier de «hay rival» va de 0,169 a 0,175 (ruido); sin pesos, 0,188.

    LO QUE MIDE EL INTERRUPTOR: nuestras pujas que la ronda habria hecho
    (sube la subida minima, juega, cabe en el tope por viaje y ese dia
    compra; 28 desde el 20/10, todas medibles con el tablon, 20 con
    estimacion), con el maximo de la propia ronda (la prima de la cartera
    con LAS PRIMAS MEDIDAS, o precio + 1 % a menos de 64 h): la ronda de
    siempre gana 11 y la regla las mismas 11, a lo mismo (de mas sobre la
    segunda 195.909 en las dos: con rival esperado el p75 pasa casi
    siempre de la prima de la cartera y se puja el maximo). Lo unico que
    cambia es que no puja 7 que se perdieron todas (15,9 M de credito
    que no se habria atado: Marc Bernal, Mamadou Sarr, Rudiger,
    Gerenabarrena, Drkusic, Kochorashvili y Castrin) y no deja ninguna
    ganada (Javi Rodriguez y Otorbi, con el p20 rival en 0, se pujan al
    maximo y se ganan). Los ultimos 14 dias (12): 5 ganadas en los dos
    casos y 5 perdidas ahorradas (10,7 M).

    MEDIDO DE NUEVO (26/12/2026, V6), con la guardia del 9.900 y el
    calendario de cada dia: 1.840 subastas (17/09 a 25/12), 29 pujas de
    la ronda desde el 20/10; la de siempre gana 12 y la regla las mismas
    12 a lo mismo (de mas sobre la segunda 215.809 en las dos), no puja 6
    que se perdieron todas (12,9 M de credito) y no deja ninguna ganada.
    Los importes no cambian: la guardia solo renombra la puja de Otorbi a
    62 h (1.879.000, precio + 1 %: no cabe ninguna en 9.900 entre lo que
    pide y el maximo) de HASTA_EL_MAXIMO a SIN_9900. Con el calendario de
    cada dia las horas de la primera vuelta que compra salen iguales que
    con el de hoy en los 101 dias de mercado: ningun cambio de horario
    cayo cerca de una jornada. Los ultimos 14 dias (13): 6 ganadas en los
    dos casos y 4 perdidas ahorradas (7,7 M).

    POR QUE EL p20 Y NO EL p50: con «no pujar si el p50 rival pasa del
    maximo» se dejaban dos ganadas que no eran pujas casi sin rival, sino
    a cara o cruz: Cabrera el 22/11 (ningun rival; P(ganar) con lo pujado
    0,48) y Javi Rodriguez el 27/11 (rival 2.362.000; 0,44). Una puja
    perdida no cuesta nada y en el libro de la ronda (03/12-23/12) ningun
    candidato se freno por credito (DISPONIBLE, COLCHON, HUECO), solo por
    el tope por viaje. Las que justifican la regla estan muy por debajo
    de 1 de cada 5: Rudiger 0,02, Castrin 0,05, Kochorashvili 0,05,
    Drkusic 0,08, Gerenabarrena 0,09.

    TODAS NUESTRAS PUJAS, con el maximo = lo que pujamos de verdad (muchas
    de otros motores, por encima de lo que pujaria la ronda o de jugadores
    que la ronda no puja: eso no lo cambia el interruptor): desde el 20/10
    (45 medibles) ganadas 23 -> 23, de mas sobre la segunda 2,74 M ->
    1,62 M y 5 perdidas ahorradas (10,7 M). Casi todo lo de mas es de
    pujas que la ronda no hace (Fofana a 7.309.900, 6 M de precio; Guridi
    a 1.019.900, cuando la ronda pujo 969.900).

LO QUE NO HACE

    No escribe en Biwenger ni sale a la red. Lo de arriba (secciones 1 a
    4) es puro: los ficheros los lee `las_subastas_del_disco` (seccion 5),
    que nunca lanza (sin ficheros, []). Nunca lanza: con basura, None.
"""

from __future__ import annotations

import json
import math

from datetime import date, datetime, timedelta, timezone
from pathlib import Path


NOSOTROS = 14175949

UMBRAL_DE_RIVAL = 0.5           # P(alguien mas puja) desde la que se espera rival
UMBRAL_DE_NO_PUJAR = 0.2        # P(ganar con el maximo) por debajo de la que no se puja (el p20)
MINIMO_EFECTIVO = 8.0           # subastas efectivas para dar una estimacion
SIGMA_PRECIO = math.log(2.0)    # la campana del precio (en logaritmo)
SIGMA_SUBIDA = 0.015            # la del % de subida (1,5 puntos)
SIGMA_PUNTOS = 1.5              # la de los puntos por partido
PESO_OTRA_POSICION = 0.8
VIDA_MEDIA_DIAS = 45.0
HORAS_ANTES_DEL_RESET = 36      # la ventana de `price_history` para el precio de la vispera
TERMINACION = 9_900

REGLA_SIN_DATOS = "SIN_DATOS"
REGLA_SIN_RIVAL = "SIN_RIVAL"
REGLA_RIVAL_POR_ENCIMA = "RIVAL_POR_ENCIMA"
REGLA_P75 = "POR_ENCIMA_DEL_P75"
REGLA_MAXIMO = "HASTA_EL_MAXIMO"
REGLA_SIN_9900 = "SIN_9900"     # no cabe una puja en 9.900 entre el suelo y el maximo
# Las reglas que proponen un importe propio: siempre terminado en 9.900.
REGLAS_EN_9900 = frozenset({REGLA_SIN_RIVAL, REGLA_P75, REGLA_MAXIMO})


def _num(valor, defecto=None):
    try:
        if valor is None or isinstance(valor, bool):
            return defecto
        salida = float(valor)
    except (TypeError, ValueError, OverflowError):
        return defecto
    if math.isnan(salida) or math.isinf(salida):
        return defecto
    return salida


def _int(valor, defecto=None):
    try:
        if valor is None or isinstance(valor, bool):
            return defecto
        if isinstance(valor, float) and (math.isnan(valor) or math.isinf(valor)):
            return defecto
        return int(valor)
    except (TypeError, ValueError, OverflowError):
        return defecto


# ============================================================
# 1. LOS IMPORTES Y LOS DIAS
# ============================================================

def por_encima_en_9900(importe):
    """El primer importe terminado en 9.900 ESTRICTAMENTE por encima de
    `importe` (para ganarle). None con basura."""
    x = _num(importe)
    if x is None or x < 0:
        return None
    base = int(math.floor(x)) + 1
    r = base // 10_000 * 10_000 + TERMINACION
    return r if r >= base else r + 10_000


def desde_en_9900(importe):
    """El primer importe terminado en 9.900 que NO baja de `importe` (la
    regla de `la_ronda_de_la_manana.en_9900`). None con basura."""
    x = _num(importe)
    if x is None or x < 0:
        return None
    base = int(math.ceil(x))
    r = base // 10_000 * 10_000 + TERMINACION
    return r if r >= base else r + 10_000


def hasta_en_9900(importe):
    """El mayor importe terminado en 9.900 que NO pasa de `importe` (para
    no pujar mas que el maximo). None con basura o por debajo de 9.900."""
    x = _num(importe)
    if x is None or x < TERMINACION:
        return None
    techo = int(math.floor(x))
    r = techo // 10_000 * 10_000 + TERMINACION
    return r if r <= techo else r - 10_000


def _madrid():
    try:
        from zoneinfo import ZoneInfo

        return ZoneInfo("Europe/Madrid")
    except Exception:                               # noqa: BLE001
        return timezone(timedelta(hours=1))


def el_reset(dia):
    """Las 07:00 de Madrid de un dia de mercado (`AAAA-MM-DD`), en UTC, o
    None."""
    try:
        d = date.fromisoformat(str(dia)[:10])
        return datetime(d.year, d.month, d.day, 7, 0, tzinfo=_madrid()).astimezone(timezone.utc)
    except Exception:                               # noqa: BLE001
        return None


def dia_de_mercado(cuando):
    """El dia de mercado de un instante (datetime, ISO o epoch): antes de
    las 07:00 de Madrid, el de la vispera. None con basura."""
    try:
        if isinstance(cuando, datetime):
            t = cuando
        elif _num(cuando) is not None and not isinstance(cuando, str):
            t = datetime.fromtimestamp(float(cuando), timezone.utc)
        else:
            t = datetime.fromisoformat(str(cuando).replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        local = t.astimezone(_madrid())
        d = local.date()
        if local.hour < 7:
            d -= timedelta(days=1)
        return d.isoformat()
    except Exception:                               # noqa: BLE001
        return None


def _dia_del_evento(epoch):
    """El dia de mercado que resuelve un evento `market` (llega con el
    reset de las 07:00: es el de la vispera de su dia en Madrid)."""
    try:
        local = datetime.fromtimestamp(float(epoch), timezone.utc).astimezone(_madrid())
        return (local.date() - timedelta(days=1)).isoformat()
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 2. LAS SUBASTAS (puro: los ficheros los lee quien llama)
# ============================================================

def las_ventas(eventos) -> dict:
    """
    `{(dia de mercado, jugador): [(manager, importe), ...]}` de las ventas
    del Computer del tablon (eventos `market`, entradas con `to` y sin
    `from`), de mayor a menor: la ganadora y las perdedoras que se ven.
    Si Biwenger reemite la misma venta (el tablon repite), se queda la que
    trae mas pujas. Nunca lanza.
    """
    salida = {}
    try:
        for e in eventos or []:
            if not isinstance(e, dict) or e.get("type") != "market":
                continue
            dia = _dia_del_evento(e.get("date"))
            if dia is None:
                continue
            for c in e.get("content") or []:
                if not isinstance(c, dict) or c.get("from") or not isinstance(c.get("to"), dict):
                    continue
                pid, importe = _int(c.get("player")), _int(c.get("amount"))
                if pid is None or importe is None or importe <= 0:
                    continue
                pujas = [(_int(c["to"].get("id")), importe)]
                for b in c.get("bids") or []:
                    if isinstance(b, dict) and (_int(b.get("amount")) or 0) > 0:
                        pujas.append((_int((b.get("user") or {}).get("id")
                                           if isinstance(b.get("user"), dict) else None),
                                      _int(b["amount"])))
                pujas.sort(key=lambda x: -x[1])
                if len(pujas) >= len(salida.get((dia, pid)) or []):
                    salida[(dia, pid)] = pujas
    except Exception:                               # noqa: BLE001
        pass
    return salida


def los_dias_resueltos(eventos) -> set:
    """Los dias de mercado que el tablon ya resolvio (con algun evento
    `market`). Un dia sin evento no se sabe: no se cuenta como «nadie
    pujo». Nunca lanza."""
    dias = set()
    try:
        for e in eventos or []:
            if isinstance(e, dict) and e.get("type") == "market":
                d = _dia_del_evento(e.get("date"))
                if d:
                    dias.add(d)
    except Exception:                               # noqa: BLE001
        pass
    return dias


def _serie(precios, pid):
    try:
        s = (precios or {}).get(str(pid)) or (precios or {}).get(pid)
        return s if isinstance(s, dict) else None
    except Exception:                               # noqa: BLE001
        return None


def precio_antes_del_reset(precios, pid, dia):
    """El ultimo precio de `precios` (`price_history.players`: `{id: {"t":
    [...], "p": [...]}}`) en las `HORAS_ANTES_DEL_RESET` horas antes del
    reset de `dia` (el de la vispera). None si no hay."""
    try:
        serie, reset = _serie(precios, pid), el_reset(dia)
        if serie is None or reset is None:
            return None
        corte = reset.timestamp()
        antes = None
        for t, valor in zip(serie.get("t") or [], serie.get("p") or []):
            t, valor = _num(t), _int(valor)
            if t is not None and valor and corte - HORAS_ANTES_DEL_RESET * 3600 < t < corte:
                antes = valor
        return antes
    except Exception:                               # noqa: BLE001
        return None


def precio_en(precios, pid, cuando):
    """El precio de `precios` en un instante (el ultimo punto de antes).
    None si no hay."""
    try:
        serie = _serie(precios, pid)
        ts = cuando.timestamp() if isinstance(cuando, datetime) else _num(cuando)
        if serie is None or ts is None:
            return None
        salida = None
        for t, valor in zip(serie.get("t") or [], serie.get("p") or []):
            t = _num(t)
            if t is not None and t <= ts and _int(valor):
                salida = _int(valor)
        return salida
    except Exception:                               # noqa: BLE001
        return None


def _vispera(dia):
    try:
        return (date.fromisoformat(str(dia)[:10]) - timedelta(days=1)).isoformat()
    except Exception:                               # noqa: BLE001
        return None


def las_subidas_de_la_ronda(filas) -> dict:
    """`{(dia, jugador): priceIncrement}` del libro de la ronda (las filas
    de `mercado` de cada linea). Nunca lanza."""
    salida = {}
    try:
        for fila in filas or []:
            if not isinstance(fila, dict):
                continue
            dia = str(fila.get("dia") or "")[:10]
            for m in fila.get("mercado") or []:
                if isinstance(m, dict) and _int(m.get("id")) is not None and _int(m.get("sube")) is not None:
                    salida.setdefault((dia, _int(m["id"])), _int(m["sube"]))
    except Exception:                               # noqa: BLE001
        pass
    return salida


def los_precios_de_la_valoracion(filas) -> dict:
    """`{(dia, jugador): precio}` del libro de la valoracion. Nunca lanza."""
    salida = {}
    try:
        for fila in filas or []:
            if isinstance(fila, dict) and _int(fila.get("id")) is not None and _int(fila.get("price")):
                salida[(str(fila.get("dia") or "")[:10], _int(fila["id"]))] = _int(fila["price"])
    except Exception:                               # noqa: BLE001
        pass
    return salida


def la_subida(pid, dia, precio, *, precios=None, subidas_de_la_ronda=None,
              escaparate_de=None, valoracion=None):
    """
    Cuanto subio (euros) en el reset de `dia` un jugador que vale `precio`
    ese dia, de la primera fuente que lo sepa: el libro de la ronda, el
    precio de la vispera en `price_history`, el escaparate de la vispera,
    la valoracion de la vispera. (subida, previo) o (None, None).
    """
    try:
        precio = _int(precio)
        if not precio:
            return None, None
        sube = (subidas_de_la_ronda or {}).get((dia, pid))
        if sube is not None:
            return int(sube), precio - int(sube)
        antes = precio_antes_del_reset(precios, pid, dia)
        if not antes:
            v = _vispera(dia)
            antes = (escaparate_de or {}).get((v, pid)) or (valoracion or {}).get((v, pid))
        if not antes:
            return None, None
        return precio - int(antes), int(antes)
    except Exception:                               # noqa: BLE001
        return None, None


def las_subastas(escaparates, eventos, *, precios=None, libro_de_la_ronda=None,
                 valoracion=None) -> list:
    """
    Una subasta por jugador y dia del escaparate que el tablon ya
    resolvio:

        {dia, pid, precio, sube, pct, ppp, partidos, posicion, pujas}

    `precio` el del escaparate (el de la ficha ese dia); `sube` lo que
    subio en el reset (None si no se sabe) y `pct` sobre el precio de la
    vispera; `ppp` puntos por partido de la temporada ese dia (None sin
    partidos) y `partidos` los jugados; `pujas` `[(manager, importe)]` de mayor a menor (vacia si
    nadie lo compro). Nunca lanza.
    """
    salida = []
    try:
        ventas = las_ventas(eventos)
        resueltos = los_dias_resueltos(eventos)
        subidas = las_subidas_de_la_ronda(libro_de_la_ronda)
        val = los_precios_de_la_valoracion(valoracion)
        escaparate_de = {}
        for fila in escaparates or []:
            if not isinstance(fila, dict):
                continue
            dia = str(fila.get("dia_de_mercado") or "")[:10]
            for p in fila.get("players") or []:
                if isinstance(p, dict) and _int(p.get("id")) is not None and _int(p.get("price")):
                    escaparate_de[(dia, _int(p["id"]))] = _int(p["price"])
        vistas = set()
        for fila in escaparates or []:
            if not isinstance(fila, dict):
                continue
            dia = str(fila.get("dia_de_mercado") or "")[:10]
            if not dia or dia not in resueltos:
                continue
            for p in fila.get("players") or []:
                if not isinstance(p, dict):
                    continue
                pid, precio = _int(p.get("id")), _int(p.get("price"))
                if pid is None or not precio or precio <= 0 or (dia, pid) in vistas:
                    continue
                vistas.add((dia, pid))
                sube, previo = la_subida(pid, dia, precio, precios=precios,
                                         subidas_de_la_ronda=subidas,
                                         escaparate_de=escaparate_de, valoracion=val)
                partidos = _int(p.get("played"))
                puntos = _num(p.get("points"))
                salida.append({
                    "dia": dia, "pid": pid, "precio": precio, "sube": sube,
                    "pct": (sube / previo) if sube is not None and previo else None,
                    "ppp": (puntos / partidos) if partidos and puntos is not None else None,
                    "partidos": partidos,
                    "posicion": _int(p.get("position")),
                    "pujas": list(ventas.get((dia, pid)) or []),
                })
    except Exception:                               # noqa: BLE001
        pass
    return salida


# ============================================================
# 3. LA ESTIMACION
# ============================================================

def _la_rival(subasta, precio_hoy, yo, cajas_rivales):
    """(R, cuantos rivales): la mejor puja que no es nuestra / precio de la
    subasta (0 si no hubo) y cuantos rivales distintos se ven. Con
    `cajas_rivales`, la puja de cada manager recortada a lo que podria
    pujar hoy por el candidato (`precio_hoy`)."""
    precio = _num(subasta.get("precio"))
    mejor, quienes = 0.0, set()
    for u, importe in subasta.get("pujas") or []:
        importe = _num(importe)
        if u == yo or importe is None or not precio:
            continue
        m = importe / precio
        if cajas_rivales is not None and u in cajas_rivales and precio_hoy:
            tope = _num(cajas_rivales.get(u))
            if tope is not None:
                if tope < precio_hoy:
                    continue
                m = min(m, tope / precio_hoy)
        quienes.add(u)
        mejor = max(mejor, m)
    return mejor, len(quienes)


def _campana(x, centro, sigma):
    return math.exp(-0.5 * ((x - centro) / sigma) ** 2)


def _cuantil(pares, q):
    """El cuantil q de [(valor, peso)]: el valor mas pequeño cuyo peso
    acumulado llega a q del total."""
    total = sum(w for _, w in pares)
    if total <= 0:
        return None
    acumulado = 0.0
    for v, w in sorted(pares):
        acumulado += w
        if acumulado >= q * total - 1e-12:
            return v
    return sorted(pares)[-1][0]


def _el_dia(hoy):
    if hoy is None:
        return None
    if isinstance(hoy, (datetime, date)) and not isinstance(hoy, str):
        return dia_de_mercado(hoy) if isinstance(hoy, datetime) else hoy.isoformat()
    return str(hoy)[:10]


def _las_filas(subastas, *, precio, sube=None, ppp=None, puntos=None, partidos=None,
               posicion=None, cajas_rivales=None, hasta=None, hoy=None, yo=NOSOTROS,
               vida_media=None) -> list:
    """
    La muestra de `estimar`, con sus pesos: [(R, rivales, peso, dia)] de
    las subastas del mismo lado (sube / no sube) de antes de `hasta`. []
    sin precio, sin saber si sube o sin muestra. Pura.
    """
    p = _num(precio)
    s = _num(sube)
    if p is None or p <= 0 or s is None:
        return []
    if ppp is None and _num(partidos) and _num(puntos) is not None:
        ppp = _num(puntos) / _num(partidos)
    q, pos = _num(ppp), _int(posicion)
    pct = s / (p - s) if s is not None and p - s > 0 else None
    corte = str(hasta)[:10] if hasta is not None else None
    vida_media = VIDA_MEDIA_DIAS if vida_media is None else _num(vida_media, 0.0)

    muestra = []
    for x in subastas or []:
        if not isinstance(x, dict) or not _num(x.get("precio")) or _num(x.get("precio")) <= 0:
            continue
        if corte is not None and not str(x.get("dia") or "")[:10] < corte:
            continue
        xs = _num(x.get("sube"))
        if xs is None or (xs > 0) != (s > 0):
            continue
        muestra.append(x)
    if not muestra:
        return []
    ref = _el_dia(hoy) or max(str(x.get("dia") or "") for x in muestra)
    try:
        ref_d = date.fromisoformat(ref[:10])
    except Exception:                               # noqa: BLE001
        ref_d = None

    filas = []
    for x in muestra:
        w = _campana(math.log(_num(x["precio"]) / p), 0.0, SIGMA_PRECIO)
        xp = _num(x.get("pct"))
        if pct is not None and xp is not None:
            w *= _campana(xp, pct, SIGMA_SUBIDA)
        xq = _num(x.get("ppp"))
        if q is not None and xq is not None:
            w *= _campana(xq, q, SIGMA_PUNTOS)
        xpos = _int(x.get("posicion"))
        if pos is not None and xpos is not None and xpos != pos:
            w *= PESO_OTRA_POSICION
        if ref_d is not None and vida_media:
            try:
                dias = (ref_d - date.fromisoformat(str(x.get("dia"))[:10])).days
                w *= 0.5 ** (max(0, dias) / float(vida_media))
            except Exception:                       # noqa: BLE001
                pass
        if w > 0:
            r, n = _la_rival(x, p, yo, cajas_rivales)
            filas.append((r, n, w, str(x.get("dia") or "")))
    return filas


def estimar(subastas, *, precio, sube=None, ppp=None, puntos=None, partidos=None,
            posicion=None, cajas_rivales=None, hasta=None, hoy=None, yo=NOSOTROS,
            vida_media=None):
    """
    La puja rival mas alta que cabe esperar por un jugador del Computer
    que vale `precio`:

        {"p_rival", "se_espera_rival", "n_rivales", "p20", "p50", "p75",
         "p90", "p50_si_hay", "p75_si_hay", "p90_si_hay", "n", "n_efectivo",
         "desde", "hasta"}

    `p20`/`p50`/`p75`/`p90`: multiplos del precio, contando las subastas
    sin rival como 0 (el `p20` es el cuantil `UMBRAL_DE_NO_PUJAR`: una
    puja que no lo pasa gana menos de 1 de cada 5). `sube`: lo que sube hoy (euros; > 0 sube); sin saber
    si sube, None (el que sube lo puja casi siempre alguien y el que no,
    casi nadie: mezclarlos no dice nada). `ppp` o
    `puntos` y `partidos`: puntos por partido. `hasta` (`AAAA-MM-DD`):
    solo las subastas de ANTES de ese dia (sin fuga de futuro). `hoy`: el
    dia desde el que se mide la recencia (por defecto el ultimo de la
    muestra). None sin precio o con menos de `MINIMO_EFECTIVO` subastas
    efectivas. Pura. Nunca lanza.
    """
    try:
        filas = _las_filas(subastas, precio=precio, sube=sube, ppp=ppp, puntos=puntos,
                           partidos=partidos, posicion=posicion, cajas_rivales=cajas_rivales,
                           hasta=hasta, hoy=hoy, yo=yo, vida_media=vida_media)
        if not filas:
            return None
        total = sum(w for _, _, w, _ in filas)
        cuadrados = sum(w * w for _, _, w, _ in filas)
        efectivo = total * total / cuadrados if cuadrados > 0 else 0.0
        if total <= 0 or efectivo < MINIMO_EFECTIVO:
            return None
        p_rival = sum(w for r, _, w, _ in filas if r > 0) / total
        todos = [(r, w) for r, _, w, _ in filas]
        con = [(r, w) for r, _, w, _ in filas if r > 0]

        def _r(v):
            return None if v is None else round(float(v), 4)

        return {
            "p_rival": round(p_rival, 4),
            "se_espera_rival": p_rival >= UMBRAL_DE_RIVAL,
            "n_rivales": round(sum(n * w for _, n, w, _ in filas) / total, 2),
            "p20": _r(_cuantil(todos, UMBRAL_DE_NO_PUJAR)),
            "p50": _r(_cuantil(todos, 0.50)), "p75": _r(_cuantil(todos, 0.75)),
            "p90": _r(_cuantil(todos, 0.90)),
            "p50_si_hay": _r(_cuantil(con, 0.50)) if con else None,
            "p75_si_hay": _r(_cuantil(con, 0.75)) if con else None,
            "p90_si_hay": _r(_cuantil(con, 0.90)) if con else None,
            "n": len(filas), "n_efectivo": round(efectivo, 1),
            "desde": min(d for _, _, _, d in filas), "hasta": max(d for _, _, _, d in filas),
        }
    except Exception:                               # noqa: BLE001
        return None


def p_ganar(subastas, importe, *, precio, **clase):
    """P(una puja de `importe` supera a la mejor rival) con la muestra y
    los pesos de `estimar` (un empate cuenta como perdida). None si
    `estimar` no daria estimacion. Nunca lanza."""
    try:
        p, i = _num(precio), _num(importe)
        if p is None or p <= 0 or i is None:
            return None
        filas = _las_filas(subastas, precio=p, **clase)
        total = sum(w for _, _, w, _ in filas)
        cuadrados = sum(w * w for _, _, w, _ in filas)
        if total <= 0 or total * total / cuadrados < MINIMO_EFECTIVO:
            return None
        x = i / p
        return round(sum(w for r, _, w, _ in filas if r < x - 1e-12) / total, 4)
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 4. LA DECISION
# ============================================================

def decidir_la_puja(estimacion, *, precio, maximo, minimo=None, pide=None) -> dict:
    """
    Cuanto pujar por un jugador que vale `precio` (el de la ficha: la base
    de los multiplos), con la regla de siempre dispuesta a pagar `maximo`,
    la puja mas baja `minimo` (por defecto `maximo`) y lo que pide el
    vendedor `pide` (por defecto `precio`: ninguna puja baja de ahi):

        {"accion": "PUJAR" | "NO_PUJAR", "importe", "regla", "maximo",
         "minimo", "pide", "techo", "p_rival", "rival_p20", "rival_p50",
         "rival_p75", "frase"}

    `rival_p20`/`rival_p50`/`rival_p75` en euros (0: sin rival). `techo`:
    la puja mas alta en 9.900 que cabe entre el suelo (`minimo` y `pide`)
    y `maximo` (None si no cabe ninguna). Las reglas:

        SIN_DATOS            estimacion None o sin `p20`, `p50` y `p75`:
                             `maximo`, lo de siempre
        SIN_RIVAL            la primera en 9.900 que no baja del suelo
        RIVAL_POR_ENCIMA     no se puja: el p20 rival llega al `techo` (con
                             lo mas que se pujaria se ganaria menos de 1
                             de cada 5)
        POR_ENCIMA_DEL_P75   la primera en 9.900 por encima del p75 rival
                             (y del suelo)
        HASTA_EL_MAXIMO      el p75 rival pasa del `techo`: el `techo`
        SIN_9900             no cabe ninguna puja en 9.900 entre el suelo
                             y `maximo` (p. ej. 500.000 a menos de 64 h:
                             la de siempre es 505.000): `maximo`, lo de
                             siempre (si el p20 rival no lo pasa)

    LA GUARDIA DEL 9.900: el importe de SIN_RIVAL, POR_ENCIMA_DEL_P75 y
    HASTA_EL_MAXIMO (`REGLAS_EN_9900`) termina SIEMPRE en 9.900, no baja de
    `pide` ni de `minimo` y no pasa de `maximo`. Ninguna puja pasa de
    `maximo` ni baja de `minimo`. Con basura en `maximo`, o un `maximo`
    que no llega a lo que pide, NO_PUJAR (SIN_DATOS); si algo falla por
    dentro con un `maximo` bueno, SIN_DATOS (`maximo`). Pura. Nunca lanza.

    En la ronda, con LAS PRIMAS MEDIDAS, `minimo` y `maximo` solo se
    separan por debajo de 1 M y a 64 h o mas de la jornada: de ahi para
    arriba SIN_RIVAL y POR_ENCIMA_DEL_P75 dan el `maximo` (ver LA RAMA QUE
    BAJA LA PUJA en la cabecera).
    """
    salida = {"accion": "NO_PUJAR", "importe": None, "regla": REGLA_SIN_DATOS,
              "maximo": _int(maximo), "minimo": _int(minimo), "pide": None, "techo": None,
              "p_rival": None, "rival_p20": None, "rival_p50": None, "rival_p75": None,
              "frase": None}
    tope = None
    try:
        tope = _int(maximo)
        if tope is None or tope <= 0:
            salida["frase"] = "Sin maximo: no se puja."
            return salida
        suelo = _int(minimo)
        suelo = tope if suelo is None or suelo <= 0 else min(suelo, tope)
        salida["minimo"] = suelo
        p = _num(precio)
        pedido = _num(pide) if pide is not None else p
        pedido = int(math.ceil(pedido)) if pedido is not None and pedido > 0 else None
        salida["pide"] = pedido
        if pedido is not None and tope < pedido:
            salida["frase"] = (f"El maximo ({tope:,}) no llega a lo que pide ({pedido:,}): "
                               f"no se puja.".replace(",", "."))
            return salida
        est = estimacion if isinstance(estimacion, dict) else None
        if est is None or p is None or p <= 0 or _num(est.get("p50")) is None \
                or _num(est.get("p75")) is None or _num(est.get("p20")) is None:
            salida.update(accion="PUJAR", importe=tope, regla=REGLA_SIN_DATOS,
                          frase="Sin datos de la segunda puja: la puja de siempre.")
            return salida
        r20 = int(round(_num(est["p20"]) * p))
        r50 = int(round(_num(est["p50"]) * p))
        r75 = int(round(_num(est["p75"]) * p))
        salida.update(p_rival=_num(est.get("p_rival")), rival_p20=r20, rival_p50=r50,
                      rival_p75=r75)
        # LA GUARDIA DEL 9.900: la primera en 9.900 que no baja del suelo
        # (lo minimo de la ronda y lo que pide) y la mas alta que no pasa
        # del maximo. Si la primera pasa del maximo, no cabe ninguna.
        primera = desde_en_9900(max(suelo, pedido or 0))
        techo = hasta_en_9900(tope)
        cabe = primera is not None and techo is not None and primera <= techo
        salida["techo"] = techo if cabe else None
        sin_9900 = (f"No cabe una puja en 9.900 entre {max(suelo, pedido or 0):,} y el "
                    f"maximo ({tope:,}): la puja de siempre.").replace(",", ".")
        if not est.get("se_espera_rival") or r50 <= 0:
            if not cabe:
                salida.update(accion="PUJAR", importe=tope, regla=REGLA_SIN_9900, frase=sin_9900)
                return salida
            salida.update(accion="PUJAR", importe=primera, regla=REGLA_SIN_RIVAL,
                          frase=(f"No se espera rival (P {_num(est.get('p_rival'), 0):.2f}); "
                                 f"lo minimo ({primera:,}).".replace(",", ".")))
            return salida
        limite = techo if cabe else tope
        if r20 >= limite:
            salida.update(regla=REGLA_RIVAL_POR_ENCIMA,
                          frase=(f"La puja rival esperada pasa del maximo ({limite:,}) en mas "
                                 f"de 4 de cada 5 parecidos (p20 {r20:,}, p50 {r50:,}): "
                                 f"no se puja.".replace(",", ".")))
            return salida
        if not cabe:
            salida.update(accion="PUJAR", importe=tope, regla=REGLA_SIN_9900, frase=sin_9900)
            return salida
        objetivo = por_encima_en_9900(r75) or techo
        importe = min(techo, max(primera, objetivo))
        regla = REGLA_P75 if objetivo <= techo else REGLA_MAXIMO
        salida.update(accion="PUJAR", importe=importe, regla=regla,
                      frase=(f"Rival esperado (p50 {r50:,} y p75 {r75:,}): "
                             f"{importe:,}.".replace(",", ".")))
        return salida
    except Exception:                               # noqa: BLE001
        # Con un maximo bueno, lo de siempre (estimacion con basura que
        # desborda, p. ej.); sin el, no se puja.
        if tope is not None and tope > 0:
            return {**salida, "accion": "PUJAR", "importe": tope, "regla": REGLA_SIN_DATOS,
                    "frase": "Sin datos de la segunda puja: la puja de siempre."}
        return {**salida, "accion": "NO_PUJAR", "importe": None, "regla": REGLA_SIN_DATOS}


# ============================================================
# 4b. EL CRITERIO DE ENCENDIDO (26/12/2026, V6)
# ============================================================
#
#     La sombra de la ronda (su interruptor EN_SOMBRA) decide y
#     apunta sin cambiar nada; tras la semana de sombra se decide la puja
#     de verdad. Cuentan los candidatos a los que la de siempre llego a
#     pujar (freno PUJA en sombra; con el interruptor, tambien
#     SEGUNDA_PUJA_POR_ENCIMA: la de siempre pasaba los mismos topes; con
#     LA OTRA PASADA de la ronda, exactamente los que la de siempre puja).
#     Los que freno otra cosa y la regla tampoco puja (el tope por viaje, lo
#     disponible, la hucha, el colchon, el cierre, el hueco) no dicen nada.
#
#     LAS QUE SOLO CABEN CON LA REGLA: los que hoy frena un tope y la regla
#     si pujaria (con la puja rebajada, o con el credito que deja libre un
#     NO_PUJAR) son compras que la de siempre no hace: no hay «ganada
#     dejada» que medir, sino gasto de mas. Mientras haya alguna, no se
#     enciende sin mirarlas (`nuevas_que_caben`).
#
#     LAS RAMAS: NO pujar se mide en la ronda (6 casos hacia atras); pujar
#     MENOS que la de siempre, con LAS PRIMAS MEDIDAS, solo existe por
#     debajo de 1 M a 64 h o mas de la jornada, y hacia atras no se dio
#     ni una vez. Por eso va detras de su propio interruptor
#     (`..._BAJA_LA_PUJA`, nace APAGADO) y el veredicto dice cual se puede
#     encender: ENCENDER_SOLO_NO_PUJAR (el de la puja segun la segunda, sin
#     el de bajar) o ENCENDER (los dos).

FRENOS_QUE_CUENTAN = frozenset({"PUJA", "SEGUNDA_PUJA_POR_ENCIMA"})
# Los frenos de credito: con la puja rebajada (o con el credito que deja
# libre un NO_PUJAR) el candidato puede pasar a caber. El tope por viaje no:
# al que no cabe en el la regla ni lo mira.
FRENOS_DE_TOPE = frozenset({"TOPE_TOTAL", "DISPONIBLE", "HUCHA", "SOLO_CON_CAJA",
                            "NO_PISA_EL_CIERRE", "COLCHON"})
# La muestra minima: candidatos resueltos que cuentan (al ritmo medido,
# unos 6 por semana: dos semanas) y casos de cada rama para darla por
# probada. Con 0 dejadas de 6, si de verdad se dejara 1 de cada 7, saldria
# asi el 40 % de las veces.
MINIMO_QUE_CUENTAN = 10
MINIMO_POR_RAMA = 3

CRITERIO_DE_ENCENDIDO = (
    "Encender tras la semana de sombra solo si `python scripts/la_prueba_de_la_segunda_puja.py "
    "--sombra` da 0 ganadas dejadas (ni una no pujada que la puja de siempre ganaba, ni una "
    "pujada mas baja que se pierde y la de siempre ganaba, ni una que la regla queria pujar "
    "y le quito el credito otra), contando solo los candidatos con freno PUJA (los que la de "
    f"siempre pujaba), con al menos {MINIMO_QUE_CUENTAN} resueltos y al menos "
    f"{MINIMO_POR_RAMA} de la rama de NO pujar. Si hay candidatos que hoy frena un tope y "
    "solo caben con la regla (con la puja rebajada o con el credito que deja libre un "
    "NO_PUJAR), esa rama no se mide como ganadas dejadas: no se enciende sin mirarla. La "
    "rama que BAJA la puja va aparte (su interruptor, ..._BAJA_LA_PUJA): con "
    "las primas medidas solo existe por debajo de 1 M a 64 h o mas de la jornada, y se "
    f"enciende solo con al menos {MINIMO_POR_RAMA} casos medidos; si no, ENCENDER_SOLO_NO_PUJAR "
    "(la puja segun la segunda sin bajar la puja).")


def es_nueva_que_cabe(freno, accion, importe, maximo) -> bool:
    """Una decision (o una fila del libro) que hoy frena un tope de credito
    (`FRENOS_DE_TOPE`, con la puja de siempre) y en la que la regla puja
    menos que la de siempre: con la regla puede pasar a caber. Pura. Nunca
    lanza."""
    try:
        i, m = _int(importe), _int(maximo)
        return (freno in FRENOS_DE_TOPE and accion == "PUJAR" and i is not None
                and m is not None and i < m)
    except Exception:                               # noqa: BLE001
        return False


def el_criterio_de_encendido(medidas, ganadas_dejadas, mas_bajas, no_pujadas,
                             nuevas_que_caben=0) -> dict:
    """
    El veredicto de la semana de sombra, con lo que cuenta (los candidatos
    que la de siempre pujaba): `medidas` resueltas en el tablon,
    `ganadas_dejadas` (cuantas o la lista), `mas_bajas` (la rama que BAJA
    la puja: pujar menos que la de siempre), `no_pujadas` (la rama de no
    pujar) y `nuevas_que_caben` (los que hoy frena un tope y la regla si
    pujaria: con la puja rebajada o con el credito que deja libre un
    NO_PUJAR):

        {"veredicto", "cumple", "baja_la_puja", "frase", "avisos", "medidas",
         "rama_que_baja", "rama_de_no_pujar", "nuevas_que_caben"}

    `veredicto`, de menos a mas:

        SIN_MEDIDA              nada resuelto que cuente
        NO_ENCENDER             deja alguna ganada
        SIN_MEDIDA_SUFICIENTE   menos de `MINIMO_QUE_CUENTAN` medidas
        ENCENDER_SIN_PROBAR     0 dejadas, pero la rama de NO pujar tiene
                                menos de `MINIMO_POR_RAMA` casos, o hay
                                nuevas que solo caben con la regla: el
                                interruptor ejecutaria algo sin medir
        ENCENDER_SOLO_NO_PUJAR  0 dejadas y NO pujar probado, pero la rama
                                que BAJA tiene menos de `MINIMO_POR_RAMA`
                                casos: se enciende la puja segun la segunda
                                sin `..._BAJA_LA_PUJA`
        ENCENDER                todo probado: los dos interruptores

    `cumple`: se puede encender la puja segun la segunda (solo
    ENCENDER_SOLO_NO_PUJAR y ENCENDER); `baja_la_puja`: tambien el de bajar
    la puja (solo ENCENDER). Los `avisos` dicen que rama falta. Pura. Nunca
    lanza.
    """
    def _veces(k):
        return f"{k} vez" if k == 1 else f"{k} veces"

    def _n(x):
        if isinstance(x, (list, tuple, set, dict)):
            return len(x)
        return max(0, _int(x, 0) or 0)

    salida = {"veredicto": "SIN_MEDIDA", "cumple": False, "baja_la_puja": False,
              "frase": None, "avisos": [], "medidas": 0, "rama_que_baja": 0,
              "rama_de_no_pujar": 0, "nuevas_que_caben": 0}
    try:
        n, dejadas, bajas, no = _n(medidas), _n(ganadas_dejadas), _n(mas_bajas), _n(no_pujadas)
        nuevas = _n(nuevas_que_caben)
        salida.update(medidas=n, rama_que_baja=bajas, rama_de_no_pujar=no,
                      nuevas_que_caben=nuevas)
        # Lo que impide encender la puja segun la segunda (`razones`) y lo
        # que solo impide encender tambien el de bajar la puja.
        razones = []
        if nuevas > 0:
            razones.append(
                f"La rama de pujas que solo caben con la regla no se mide ({nuevas} "
                f"candidato{'s' if nuevas != 1 else ''}): hoy los frena un tope y la regla "
                "si los pujaria (con la puja rebajada o con el credito que deja libre un "
                "NO_PUJAR). Son compras de mas, no ganadas dejadas.")
        if no < MINIMO_POR_RAMA:
            razones.append(
                f"La rama de NO pujar se ha dado {_veces(no)} (minimo "
                f"{MINIMO_POR_RAMA}): la sombra NO la prueba.")
        salida["avisos"].extend(razones)
        if bajas < MINIMO_POR_RAMA:
            salida["avisos"].append(
                f"La rama que BAJA la puja se ha dado {_veces(bajas)} "
                f"(minimo {MINIMO_POR_RAMA}): la sombra NO la prueba (encendida con "
                "el interruptor de bajar la puja (..._BAJA_LA_PUJA), pujar menos que la de siempre "
                "sale sin medir; con las primas medidas solo existe por debajo de 1 M).")
        if n == 0:
            salida["frase"] = ("SIN MEDIDA: ningun candidato con freno PUJA resuelto en el "
                               "tablon. No se enciende.")
            return salida
        if dejadas > 0:
            salida.update(veredicto="NO_ENCENDER",
                          frase=(f"NO SE ENCIENDE: deja {dejadas} ganada"
                                 f"{'s' if dejadas != 1 else ''} de {n} medidas."))
            return salida
        if n < MINIMO_QUE_CUENTAN:
            salida.update(veredicto="SIN_MEDIDA_SUFICIENTE",
                          frase=(f"SIN MEDIDA SUFICIENTE: 0 ganadas dejadas, pero en solo {n} "
                                 f"medida{'s' if n != 1 else ''} (n = {n}; minimo "
                                 f"{MINIMO_QUE_CUENTAN}). No se enciende."))
            return salida
        if razones:
            salida.update(veredicto="ENCENDER_SIN_PROBAR",
                          frase=(f"0 ganadas dejadas en {n} medidas, PERO " + " ".join(razones)
                                 + " No se enciende."))
            return salida
        salida["cumple"] = True
        if bajas >= MINIMO_POR_RAMA:
            salida.update(veredicto="ENCENDER", baja_la_puja=True,
                          frase=(f"SE PUEDE ENCENDER: 0 ganadas dejadas en {n} medidas, con "
                                 f"{no} sin pujar y {bajas} mas bajas."))
        else:
            salida.update(veredicto="ENCENDER_SOLO_NO_PUJAR",
                          frase=(f"SE PUEDE ENCENDER SOLO NO PUJAR: 0 ganadas dejadas en {n} "
                                 f"medidas, con {no} sin pujar; la rama que BAJA la puja se ha "
                                 f"dado {_veces(bajas)}: "
                                 "se enciende la puja segun la segunda, no el de bajar la "
                                 "puja (..._BAJA_LA_PUJA)."))
        return salida
    except Exception:                               # noqa: BLE001
        return salida


# ============================================================
# 5. EL DISCO (lo unico que lee ficheros; nunca lanza)
# ============================================================

RAIZ = Path(__file__).resolve().parents[2]
TABLON = Path("data") / "rival_intelligence" / "board_events.json"
ESCAPARATE = Path("data") / "trading" / "libro_del_escaparate.jsonl"
PRECIOS = Path("data") / "autopilot" / "price_history.json"
LIBRO_DE_LA_RONDA = Path("data") / "trading" / "libro_de_la_ronda.jsonl"
VALORACION = Path("data") / "intelligence" / "libro_de_la_valoracion.jsonl"
LIBRO_DE_PUJAS = Path("data") / "trading" / "bid_outcome_ledger.json"

_CACHE: dict = {}


def leer_json(ruta, defecto=None):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return defecto


def leer_jsonl(ruta) -> list:
    filas = []
    try:
        with Path(ruta).open(encoding="utf-8") as fh:
            for linea in fh:
                try:
                    fila = json.loads(linea)
                except Exception:                   # noqa: BLE001
                    continue
                if isinstance(fila, dict):
                    filas.append(fila)
    except Exception:                               # noqa: BLE001
        return []
    return filas


def las_fuentes(raiz=None) -> dict:
    """Los cinco libros, leidos de `raiz` (por defecto la del repositorio):
    {"eventos", "escaparates", "precios", "libro_de_la_ronda",
    "valoracion"}. Lo que falta, vacio. Nunca lanza."""
    base = Path(raiz) if raiz is not None else RAIZ
    eventos = leer_json(base / TABLON, [])
    precios = leer_json(base / PRECIOS, {})
    return {
        "eventos": eventos if isinstance(eventos, list) else [],
        "escaparates": leer_jsonl(base / ESCAPARATE),
        "precios": ((precios or {}).get("players") or {}) if isinstance(precios, dict) else {},
        "libro_de_la_ronda": leer_jsonl(base / LIBRO_DE_LA_RONDA),
        "valoracion": leer_jsonl(base / VALORACION),
    }


def _huella(base) -> tuple:
    salida = []
    for rel in (TABLON, ESCAPARATE, PRECIOS, LIBRO_DE_LA_RONDA, VALORACION):
        try:
            st = (base / rel).stat()
            salida.append((str(rel), st.st_mtime_ns, st.st_size))
        except Exception:                           # noqa: BLE001
            salida.append((str(rel), None, None))
    return tuple(salida)


def las_subastas_del_disco(raiz=None) -> list:
    """`las_subastas` con los libros de `raiz`, recordadas mientras los
    ficheros no cambien (la vuelta horaria no relee 8 MB en cada llamada).
    Sin libros, []. Nunca lanza."""
    try:
        base = Path(raiz) if raiz is not None else RAIZ
        clave = (str(base), _huella(base))
        if _CACHE.get("clave") == clave:
            return list(_CACHE.get("subastas") or [])
        f = las_fuentes(base)
        subastas = las_subastas(f["escaparates"], f["eventos"], precios=f["precios"],
                                libro_de_la_ronda=f["libro_de_la_ronda"],
                                valoracion=f["valoracion"])
        _CACHE.clear()
        _CACHE.update(clave=clave, subastas=subastas)
        return list(subastas)
    except Exception:                               # noqa: BLE001
        return []
