"""
LA PRUEBA DE LA SEGUNDA PUJA (23/12/2026, V5, pieza A)

QUE HACE

    Repite hacia atras nuestras pujas por jugadores del Computer (el
    libro de pujas, `data/trading/bid_outcome_ledger.json`, y las ventas
    del tablon en las que salimos) con la regla de
    `BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA` (`src/gestor/la_segunda_puja.py`),
    en dos tablas:

    1. LA RONDA (la que mide el interruptor): solo las pujas que la ronda
       habria hecho, con los interruptores de produccion (LA CARTERA y LAS
       PRIMAS MEDIDAS; sin CUALQUIER SUBIDA):
         - sube al menos `la_subida_minima` de su precio, juega (3 partidos
           y 3 puntos por partido, si el escaparate lo sabe) y `la_puja`
           cabe en `TOPE_POR_VIAJE`;
         - ese dia de mercado hay una vuelta a `HORAS_SIN_COMPRAR` o mas de
           la jornada (la primera es la que puja). EL CALENDARIO DE CADA
           DIA (26/12/2026, V6): en cada vuelta, el que se sabia entonces
           (`data/calendar/calendar_changes.jsonl` con solo los cambios
           vistos hasta esa hora), no el de hoy: un partido que se movio
           despues no cambia cuanto faltaba aquel dia.
       El maximo es el de la propia ronda: la prima de la cartera con su
       tope si en esa vuelta faltaban `HORAS_PRIMA` o mas, si no `la_puja`.
       Se compara la ronda de siempre (puja su maximo) con la regla. Las
       pujas que retiramos antes del reset tambien cuentan: lo que se mira
       es la mejor puja rival, y el tablon la ensena igual.
    2. TODAS NUESTRAS PUJAS (aparte): el maximo es lo que pujamos de
       verdad, que muchas veces viene de otro motor (por encima de lo que
       pujaria la ronda, o de jugadores que la ronda no puja). Lo que se
       ahorra ahi no es de este interruptor.

    La regla: el minimo es precio + 1 % terminado en 9.900, sin pasar del
    maximo; si con el maximo se ganaria menos de 1 de cada 5 (el p20 rival
    llega al maximo), no se puja; sin rival esperado, el minimo; si no, la
    primera en 9.900 por encima del p75 rival, hasta el maximo.

    La estimacion de cada puja usa SOLO las subastas de antes de su dia
    (sin fuga de futuro). Lo que habria pasado se sabe porque el tablon
    ensena la mejor puja rival de cada subasta: con la puja nueva se gana
    si la pasa (un empate cuenta como perdida).

    Dice: cuantas se habrian ganado, cuanto se habria pagado de mas sobre
    la segunda (la mejor rival; sin rival, el precio), cuantas pujas
    perdidas se habrian ahorrado (el credito que habrian dejado libre) y
    que ganadas se habrian perdido. El credito liberado NO es ahorro: hoy
    esas pujas perdidas lo ataban sin gastarlo, y con la regla pasa al
    siguiente candidato que frenan los topes (exposicion posible, que esta
    prueba no ve: la mide la semana de sombra con la otra pasada). Y la
    calibracion hacia delante del estimador sobre todas las subastas de
    los que subian (que parte de las veces la mejor rival quedo por debajo
    del p20, p50 y p75 esperados).

    Con `--sombra`, LA SEMANA DE SOMBRA (`BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_EN_SOMBRA`):
    cruza lo que el libro de la ronda apunto de cada candidato (`segunda`)
    con el tablon del reset: (1) las que no se habrian pujado, cuantas se
    habrian perdido igual con el maximo y cuantas ganado; (2) las que se
    habrian pujado mas bajo, cuantas habrian ganado igual y lo ahorrado;
    (3) en que parte la mejor rival quedo en o por debajo del p20, p50 y
    p75 apuntados. SOLO CUENTAN los candidatos que la de siempre pujaba
    (freno PUJA; con el interruptor, tambien SEGUNDA_PUJA_POR_ENCIMA; con
    LA OTRA PASADA de la ronda, `de_siempre`): a los que freno otra cosa y
    la regla tampoco puja no se les pujaba con regla ni sin ella. Los que
    hoy frena un tope y la regla si pujaria (con la puja rebajada o con el
    credito que deja libre un NO_PUJAR) son LAS QUE SOLO CABEN CON LA
    REGLA: se cruzan con el tablon (cuantas se ganan, lo pagado y la caja
    que quedaria). Las que la regla queria pujar y le quito el credito otra
    (desplazadas) cuentan como no pujadas. Y escribe EL CRITERIO DE
    ENCENDIDO (`la_segunda_puja.el_criterio_de_encendido`): 0 ganadas
    dejadas con muestra suficiente (n y casos por rama) y ninguna que solo
    quepa con la regla; dice si se enciende solo el no pujar o tambien el
    de bajar la puja. Tambien cuenta en que vuelta cambio la segunda de
    cada candidato dentro del dia (`segunda_cambia` del libro). Con
    `--desde`, solo desde ese dia de mercado. LAS LINEAS DE ANTES DE LA V6
    (del 26/12 a la publicacion del 29/12) traen la puja rebajada en
    `importe`: se leen como las de la V6 sin el de bajar la puja (importe =
    maximo, lo rebajado en `propuesta`), salvo con `--baja-la-puja` (ver
    `la_sombra`).

    Ni red, ni Biwenger, ni escrituras: solo lee los libros.

USO

    python scripts/la_prueba_de_la_segunda_puja.py
    python scripts/la_prueba_de_la_segunda_puja.py --detalle     # puja a puja
    python scripts/la_prueba_de_la_segunda_puja.py --desde 2026-10-20
    python scripts/la_prueba_de_la_segunda_puja.py --sombra      # la semana de sombra
    python scripts/la_prueba_de_la_segunda_puja.py --sombra --desde 2026-12-26
    python scripts/la_prueba_de_la_segunda_puja.py --sombra --baja-la-puja
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys

from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.gestor import la_segunda_puja as LSP          # noqa: E402

NOSOTROS = LSP.NOSOTROS
ESTA_SEMANA = ("Castrín", "Kochorashvili", "Drkusic", "Rüdiger", "Gerenabarrena", "Guridi",
               "Fofana")
CAMBIOS_DEL_CALENDARIO = Path("data") / "calendar" / "calendar_changes.jsonl"
DESDE = "2026-10-20"


def euros(x) -> str:
    try:
        return f"{int(x):,}".replace(",", ".")
    except Exception:                               # noqa: BLE001
        return "-"


def la_puja_minima(precio) -> int | None:
    """Lo minimo de la ronda con la regla: precio + 1 % redondeado a miles
    (`la_ronda_de_la_manana.la_puja`) y terminado en 9.900 (`en_9900`)."""
    try:
        from src.actions.la_ronda_de_la_manana import en_9900, la_puja

        return en_9900(la_puja(int(precio)))
    except Exception:                               # noqa: BLE001
        return None


def _vispera(dia):
    return (date.fromisoformat(dia) - timedelta(days=1)).isoformat()


# ------------------------------------------------------------------
# NUESTRAS PUJAS
# ------------------------------------------------------------------

def nuestras_pujas(libro, ventas, escaparate_de) -> list:
    """
    Una fila por subasta del Computer en la que pujamos: del libro de
    pujas (la ultima de cada jugador y dia; las de un manager fuera) y del
    tablon (las ventas en las que salimos y el libro no tiene).

        {dia, pid, nombre, importe, precio, base, origen, ganada, rival,
         venta, retirada}

    `ganada` y `rival` (la mejor puja que no es nuestra, None si no hubo)
    salen del tablon; sin venta en el tablon, `venta` False y la fila no
    se puede medir.
    """
    filas = {}
    bids = (libro or {}).get("bids") if isinstance(libro, dict) else None
    for fila in (bids or {}).values() if isinstance(bids, dict) else []:
        if not isinstance(fila, dict) or fila.get("outcome") not in ("WON", "LOST"):
            continue
        if fila.get("seller_user_id"):
            continue                                # un manager: no es subasta
        pid = LSP._int(fila.get("player_id"))
        dia = LSP.dia_de_mercado(fila.get("placed_at"))
        if pid is None or dia is None:
            continue
        if fila.get("placed_at_is_resolution"):
            dia = _vispera(dia)                     # apuntada al resolverse
        clave = (dia, pid)
        if clave in filas and str(filas[clave]["_at"]) > str(fila.get("placed_at")):
            continue
        filas[clave] = {"_at": fila.get("placed_at"), "dia": dia, "pid": pid,
                        "nombre": fila.get("player_name") or str(pid),
                        "importe": LSP._int(fila.get("amount")),
                        "precio": LSP._int(fila.get("market_price")),
                        "origen": fila.get("target_source") or "?",
                        "resultado_del_libro": fila.get("outcome")}
    for (dia, pid), pujas in (ventas or {}).items():
        mias = [i for u, i in pujas if u == NOSOTROS]
        if not mias:
            continue
        fila = filas.setdefault((dia, pid), {"_at": None, "dia": dia, "pid": pid,
                                             "nombre": str(pid), "importe": None,
                                             "precio": None, "origen": "TABLON",
                                             "resultado_del_libro": None})
        fila["importe"] = max(mias)                 # el tablon manda: es lo que valio
    salida = []
    for (dia, pid), fila in sorted(filas.items()):
        pujas = (ventas or {}).get((dia, pid))
        fila.pop("_at", None)
        fila["venta"] = pujas is not None
        fila["retirada"] = False
        if pujas is not None:
            fila["ganada"] = bool(pujas) and pujas[0][0] == NOSOTROS
            otras = [i for u, i in pujas if u != NOSOTROS]
            fila["rival"] = max(otras) if otras else None
            # No salimos en el tablon: o nos ganaron tres (el tablon ensena
            # tres pujas) o la puja no llego al reset (la retiramos: Tarrega,
            # Otorbi). Con menos de tres pujas, o con la nuestra por encima
            # de la mas baja que se ve, no estaba: lo que paso no se mide (la
            # mejor rival si se sabe: es la mas alta que se ve).
            if not any(u == NOSOTROS for u, _ in pujas) and fila.get("importe"):
                fila["retirada"] = len(pujas) < 3 or fila["importe"] > min(i for _, i in pujas)
        else:
            fila["ganada"] = fila.get("resultado_del_libro") == "WON"
            fila["rival"] = None
        fila["base"] = escaparate_de.get((dia, pid)) or fila.get("precio")
        if not fila.get("precio"):
            fila["precio"] = fila["base"]
        if fila.get("importe") and fila.get("base"):
            salida.append(fila)
    return salida


# ------------------------------------------------------------------
# LO QUE HABRIA PUJADO LA RONDA
# ------------------------------------------------------------------

def _visto(valor):
    """`detected_at` de un cambio del calendario, en UTC (None si no se
    sabe: cuenta como visto siempre)."""
    try:
        t = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
        return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)
    except Exception:                               # noqa: BLE001
        return None


def los_cambios_del_calendario(ruta=None) -> list:
    """Los cambios apuntados del calendario, en el orden en que se vieron:
    [(visto en UTC o None, (jornada, local, visitante), kickoff)]. Vacio
    sin el fichero. Nunca lanza."""
    salida = []
    for r in LSP.leer_jsonl(RAIZ / CAMBIOS_DEL_CALENDARIO if ruta is None else ruta):
        if r.get("new_kickoff") and r.get("matchday") is not None:
            salida.append((_visto(r.get("detected_at")),
                           (r.get("matchday"), r.get("home"), r.get("away")), r["new_kickoff"]))
    return salida


def el_calendario(ruta=None, hasta=None, cambios=None) -> dict:
    """El calendario rehecho con los cambios apuntados (la ultima hora de
    cada partido): `{"matches": [{matchday, kickoff}]}`, lo que lee
    `la_proxima_jornada`. Con `hasta` (datetime), EL CALENDARIO DE ENTONCES:
    solo los cambios vistos hasta ese instante (un partido que se movio
    despues sigue a su hora de antes; uno que aun no se habia visto, no
    esta). `cambios`: los de `los_cambios_del_calendario` (si no, se leen
    de `ruta`). Vacio sin el fichero. Nunca lanza."""
    partidos = {}
    try:
        lista = cambios if cambios is not None else los_cambios_del_calendario(ruta)
        for visto, clave, kickoff in lista:
            if hasta is not None and visto is not None and visto > hasta:
                continue
            partidos[clave] = kickoff
    except Exception:                               # noqa: BLE001
        pass
    return {"matches": [{"matchday": md, "kickoff": k} for (md, _, _), k in partidos.items()]}


def las_horas_de_la_ronda(dia, calendario) -> float | None:
    """Las horas a la jornada en la primera vuelta del dia de mercado `dia`
    en que la ronda compra (a `HORAS_SIN_COMPRAR` o mas; una vuelta cada
    hora desde las 07:15 hasta la zona de silencio de las 04:45). None si
    en todo el dia no compra (cerca de la jornada) o sin calendario.

    `calendario`: un dict (el mismo en todas las vueltas) o la lista de
    `los_cambios_del_calendario`: entonces EL CALENDARIO DE CADA DIA, en
    cada vuelta el que se sabia a esa hora (`el_calendario(hasta=...)`)."""
    try:
        from src.actions.la_ronda_de_la_manana import HORAS_SIN_COMPRAR
        from src.analysis.la_proxima_jornada import horas_al_proximo_cierre

        reset = LSP.el_reset(dia)
        if reset is None or not calendario:
            return None
        de_cada_dia = isinstance(calendario, (list, tuple))
        if not de_cada_dia and not calendario.get("matches"):
            return None
        for vuelta in range(22):
            cuando = reset + timedelta(minutes=15 + 60 * vuelta)
            cal = el_calendario(hasta=cuando, cambios=calendario) if de_cada_dia else calendario
            if not cal.get("matches"):
                return None
            horas = horas_al_proximo_cierre(cuando, cal)
            if horas is None:
                return None
            if horas >= HORAS_SIN_COMPRAR:
                return horas
        return None
    except Exception:                               # noqa: BLE001
        return None


@contextmanager
def _las_primas_de_produccion():
    """LAS PRIMAS MEDIDAS, encendidas en produccion, solo mientras se
    calcula la puja de la cartera."""
    from src.actions.la_ronda_de_la_manana import ENV_PRIMAS_MEDIDAS

    antes = os.environ.get(ENV_PRIMAS_MEDIDAS)
    os.environ[ENV_PRIMAS_MEDIDAS] = "1"
    try:
        yield
    finally:
        os.environ.pop(ENV_PRIMAS_MEDIDAS, None)
        if antes is not None:
            os.environ[ENV_PRIMAS_MEDIDAS] = antes


def el_maximo_de_la_ronda(precio, sube, horas) -> int | None:
    """Lo que pujaria la ronda de siempre (LA CARTERA con LAS PRIMAS
    MEDIDAS): a `HORAS_PRIMA` o mas de la jornada, la prima de la cartera
    con el tope por viaje; si no, `la_puja`. None con basura."""
    try:
        from src.actions import la_ronda_de_la_manana as R

        puja = R.la_puja(int(precio))
        if horas is not None and horas >= R.HORAS_PRIMA and puja <= R.TOPE_POR_VIAJE:
            with _las_primas_de_produccion():
                puja = min(R.la_puja_de_la_cartera(int(precio), sube), R.TOPE_POR_VIAJE)
        return puja
    except Exception:                               # noqa: BLE001
        return None


def por_que_no_la_pujaria(f, s, horas) -> str | None:
    """El freno de la ronda (con los interruptores de produccion) para la
    puja `f` con su subasta `s`, o None si la habria pujado."""
    from src.actions import la_ronda_de_la_manana as R

    base, sube = f.get("base"), LSP._int(s.get("sube"))
    if sube is None:
        return "SIN_SUBIDA"
    minima = R.la_subida_minima(base)
    if sube <= 0:
        return "NO_SUBE"
    if minima is None or sube < minima:
        return "SUBIDA_MINIMA"
    partidos, ppp = LSP._int(s.get("partidos")), LSP._num(s.get("ppp"))
    if partidos is not None and (partidos < R.PARTIDOS_MINIMOS
                                 or (ppp or 0) < R.PUNTOS_POR_PARTIDO):
        return "NO_JUEGA"
    if R.la_puja(base) > R.TOPE_POR_VIAJE:
        return "TOPE_POR_VIAJE"
    if horas is None:
        return "CERCA_DE_LA_JORNADA"
    return None


def la_subasta_de(f, por_subasta, precios=None) -> dict:
    """La subasta de la puja `f` (del escaparate), con la subida de
    `price_history` si el escaparate no la sabe."""
    s = dict(por_subasta.get((f["dia"], f["pid"])) or {})
    if s.get("sube") is None:
        antes = LSP.precio_antes_del_reset(precios, f["pid"], f["dia"])
        s["sube"] = (f["base"] - antes) if antes else None
    return s


def las_de_la_ronda(filas, por_subasta, precios=None, calendario=None) -> tuple:
    """(las pujas que la ronda habria hecho, copiadas con su `maximo` y sus
    `horas`; {freno: cuantas} de las que no). Nunca lanza."""
    salida, fuera = [], {}
    horas_del_dia = {}
    for f in filas:
        try:
            s = la_subasta_de(f, por_subasta, precios)
            if f["dia"] not in horas_del_dia:
                horas_del_dia[f["dia"]] = las_horas_de_la_ronda(f["dia"], calendario)
            horas = horas_del_dia[f["dia"]]
            freno = por_que_no_la_pujaria(f, s, horas)
            if freno is not None:
                fuera[freno] = fuera.get(freno, 0) + 1
                continue
            g = dict(f)
            g["horas"] = round(horas, 1)
            g["maximo"] = el_maximo_de_la_ronda(f["base"], LSP._int(s.get("sube")), horas)
            if g["maximo"]:
                salida.append(g)
        except Exception:                           # noqa: BLE001
            fuera["ERROR"] = fuera.get("ERROR", 0) + 1
    return salida, fuera


# ------------------------------------------------------------------
# LA REGLA, HACIA ATRAS
# ------------------------------------------------------------------

def repetir(filas, subastas, por_subasta, precios=None) -> list:
    """Cada puja con la regla nueva (la estimacion, solo con las subastas
    de antes de su dia). El maximo es `maximo` si la fila lo trae (el de
    la ronda) y si no lo que pujamos (`importe`). Anade `estimacion`,
    `decision`, `nueva` (el importe o None si no se puja), `ganada_nueva`
    y, con `maximo`, `ganada_maximo` (la ronda de siempre)."""
    for f in filas:
        s = la_subasta_de(f, por_subasta, precios)
        est = LSP.estimar(subastas, precio=f["base"], sube=s.get("sube"), ppp=s.get("ppp"),
                          posicion=s.get("posicion"), hasta=f["dia"], hoy=f["dia"])
        maximo = f.get("maximo") or f["importe"]
        minimo = min(maximo, la_puja_minima(f["precio"]) or maximo)
        # Lo que pedia el Computer (`precio`): con el maximo de la ronda, la
        # guardia del 9.900 no baja de ahi. Con lo que pujamos de verdad (la
        # tabla de todas), sin suelo: esa puja ya paso por Biwenger (hay
        # ganadas por debajo del `market_price` del libro, de agosto). La
        # base de los multiplos, el escaparate.
        dec = LSP.decidir_la_puja(est, precio=f["base"], maximo=maximo, minimo=minimo,
                                  pide=f["precio"] if f.get("maximo") else 0)
        f["estimacion"], f["decision"] = est, dec
        f["nueva"] = dec["importe"] if dec["accion"] == "PUJAR" else None
        f["ganada_nueva"] = _gana(f["nueva"], f["rival"])
        if f.get("maximo"):
            f["ganada_maximo"] = _gana(f["maximo"], f["rival"])
    return filas


def _gana(importe, rival) -> bool:
    """Una puja gana si pasa a la mejor rival (sin rival, gana)."""
    if importe is None:
        return False
    return rival is None or importe > rival


def _segunda(f):
    """Lo minimo que habria hecho falta: la mejor rival o, sin rival, el
    precio."""
    return f["rival"] if f["rival"] else f["precio"]


def resumen(filas, de_siempre="importe") -> dict:
    """Lo de siempre frente a la regla. `de_siempre`: "importe" (lo que
    pasó de verdad con lo que pujamos; las retiradas no se miden) o
    "maximo" (la ronda de siempre pujando su maximo; las retiradas si se
    miden: la mejor rival se sabe igual)."""
    ronda = de_siempre == "maximo"
    medibles = [f for f in filas if f["venta"] and (ronda or not f["retirada"])]

    def _ganada(f):
        return f["ganada_maximo"] if ronda else f["ganada"]

    con_estimacion = [f for f in medibles if f["estimacion"] is not None]
    ganadas = [f for f in medibles if _ganada(f)]
    perdidas = [f for f in medibles if not _ganada(f)]
    nuevas_ganadas = [f for f in medibles if f["ganada_nueva"]]
    no_pujadas = [f for f in medibles if f["nueva"] is None]
    ahorradas = [f for f in no_pujadas if not _ganada(f)]
    dejadas = [f for f in medibles if _ganada(f) and not f["ganada_nueva"]]
    perdidas_igual = [f for f in medibles if not _ganada(f) and f["nueva"] is not None]
    reglas = {}
    for f in medibles:
        reglas[f["decision"]["regla"]] = reglas.get(f["decision"]["regla"], 0) + 1
    margen = [f["rival"] - f[de_siempre] for f in perdidas if f["rival"]]
    return {
        "pujas": len(filas), "medibles": len(medibles), "con_estimacion": len(con_estimacion),
        "retiradas": sum(1 for f in filas if f["venta"] and f["retirada"]),
        "ganadas": len(ganadas), "perdidas": len(perdidas),
        "de_mas_hoy": sum(f[de_siempre] - _segunda(f) for f in ganadas),
        "pagado_hoy": sum(f[de_siempre] for f in ganadas),
        "ganadas_nueva": len(nuevas_ganadas),
        "de_mas_nueva": sum(f["nueva"] - _segunda(f) for f in nuevas_ganadas),
        "pagado_nueva": sum(f["nueva"] for f in nuevas_ganadas),
        "no_pujadas": len(no_pujadas),
        "perdidas_ahorradas": len(ahorradas),
        "credito_liberado": sum(f[de_siempre] for f in ahorradas),
        "perdidas_igual": len(perdidas_igual),
        "credito_aun_perdido": sum(f["nueva"] for f in perdidas_igual),
        "ganadas_dejadas": dejadas,
        "reglas": reglas,
        "nos_ganan_por": statistics.median(margen) if margen else None,
    }


def calibracion(subastas, desde=DESDE) -> dict:
    """Hacia delante, sobre las subastas de los que subian desde `desde`:
    en que parte la mejor rival quedo en o por debajo del p20, p50 y p75
    esperados (con solo las de antes de su dia)."""
    n = c20 = c50 = c75 = 0
    for x in subastas:
        if not (LSP._num(x.get("sube")) or 0) > 0 or str(x.get("dia")) < desde:
            continue
        est = LSP.estimar(subastas, precio=x["precio"], sube=x["sube"], ppp=x.get("ppp"),
                          posicion=x.get("posicion"), hasta=x["dia"], hoy=x["dia"])
        if est is None:
            continue
        r, _ = LSP._la_rival(x, x["precio"], NOSOTROS, None)
        n += 1
        c20 += r <= est["p20"]
        c50 += r <= est["p50"]
        c75 += r <= est["p75"]
    return {"n": n, "p20": (c20 / n) if n else None, "p50": (c50 / n) if n else None,
            "p75": (c75 / n) if n else None}


# ------------------------------------------------------------------
# LA SEMANA DE SOMBRA
# ------------------------------------------------------------------

def la_sombra(libro_de_la_ronda, eventos, desde=None, baja_la_puja=False) -> list:
    """
    Lo que apunto la sombra (o el interruptor) en el libro de la ronda,
    cruzado con el tablon: una fila por dia de mercado y jugador con
    `segunda` (o que solo puja la regla):

        {dia, pid, accion, regla, maximo, importe, propuesta, rival_p20,
         rival_p50, rival_p75, freno, puja, at, saldo, exacta, de_siempre,
         con_la_regla, vueltas, cambios, resuelta, rival, ganada}

    De las lineas del dia, la que manda es la de la vuelta en que la ronda
    lo pujo (freno PUJA: despues ya tiene puja viva y no vuelve a salir);
    con el interruptor, la ultima con SEGUNDA_PUJA_POR_ENCIMA; si no, la
    ultima. Con LA OTRA PASADA (`exacta`: las filas traen `de_siempre` y
    `con_la_regla`), manda la primera vuelta en que la de siempre lo puja
    (o, si solo lo puja la regla, la primera en que lo puja ella), y del
    dia: `de_siempre`, que la de siempre lo puja en alguna vuelta, y
    `con_la_regla`, lo que puja la regla la primera vez que lo puja (None
    si no lo puja). `freno` y `puja`, lo que hizo la ronda en esa vuelta;
    `at`, la hora de esa vuelta; `saldo`, el de esa vuelta; `vueltas`,
    [{at, ciclo}] de cada vuelta del dia en que su segunda cambio
    (`segunda_cambia` del libro; la primera cuenta) y `cambios`, cuantas
    veces cambio despues de la primera. `resuelta`, que el tablon ya tiene
    ese reset; `rival`, la mejor puja que no es nuestra (0 si nadie mas
    pujo); `ganada`, que nos lo llevamos. `desde` (`AAAA-MM-DD`): solo
    desde ese dia de mercado.

    LAS LINEAS DE ANTES DE LA V6 (revision del 26/12/2026). Desde el 26/12
    la sombra de la V5 apunta en `segunda.importe` lo que propone la regla,
    que puede ser menos que el maximo (SIN_RIVAL o POR_ENCIMA_DEL_P75, por
    debajo de 1 M y a 64 h o mas). La V6, sin el de bajar la puja (como en
    produccion), apunta importe = maximo y lo que proponia en `propuesta`.
    Leida tal cual, una de esas filas de la V5 en que el rival gana por
    menos que la de siempre contaria como «mas baja que se pierde» (una
    ganada dejada: NO_ENCENDER), cuando el interruptor tal como se
    encenderia habria pujado el maximo y ganado. Por eso, con
    `baja_la_puja` False (por defecto), las lineas sin `segunda_cambia`
    (la V6 lo pone en toda linea con `segunda`; la V5 nunca) con PUJAR,
    importe < maximo y sin `propuesta` se leen como las escribiria la V6:
    propuesta = importe e importe = maximo. Con `baja_la_puja` True (para
    medir la rama que baja con lo que apunto la V5), tal cual. Las lineas
    de la V6 siempre tal cual. Nunca lanza.
    """
    filas, vistas, dias = {}, {}, {}
    prioridad = {"PUJA": 2, "SEGUNDA_PUJA_POR_ENCIMA": 1}
    try:
        for linea in libro_de_la_ronda or []:
            if not isinstance(linea, dict):
                continue
            dia = str(linea.get("dia") or "")[:10]
            if not dia or (desde is not None and dia < str(desde)[:10]):
                continue
            for m in linea.get("mercado") or []:
                if not isinstance(m, dict):
                    continue
                seg = m.get("segunda")
                pid = LSP._int(m.get("id"))
                con = LSP._int(m.get("con_la_regla"))
                if pid is None or (not isinstance(seg, dict) and con is None):
                    continue
                if not isinstance(seg, dict):
                    # Uno que solo puja la regla y no tiene segunda (el de
                    # un manager, con el credito que dejo libre otro).
                    seg = {"accion": "PUJAR", "importe": con}
                maximo = LSP._int(seg.get("maximo"))
                importe = LSP._int(seg.get("importe"))
                propuesta = LSP._int(seg.get("propuesta"))
                # Una linea de antes de la V6 con la puja rebajada: como la
                # V6 sin el de bajar la puja (ver el docstring).
                if (not baja_la_puja and "segunda_cambia" not in linea
                        and seg.get("accion") == "PUJAR" and propuesta is None
                        and importe is not None and maximo is not None and importe < maximo):
                    propuesta, importe = importe, maximo
                clave = (dia, pid)
                fila = {
                    "dia": dia, "pid": pid, "accion": seg.get("accion"),
                    "regla": seg.get("regla"), "maximo": maximo,
                    "importe": importe,
                    "propuesta": propuesta,
                    "rival_p20": LSP._int(seg.get("rival_p20")),
                    "rival_p50": LSP._int(seg.get("rival_p50")),
                    "rival_p75": LSP._int(seg.get("rival_p75")),
                    "freno": m.get("freno"), "puja": LSP._int(m.get("puja")),
                    "at": linea.get("at"), "saldo": LSP._int(linea.get("saldo")),
                    "exacta": "de_siempre" in m, "de_siempre": m.get("de_siempre") is True,
                    "con_la_regla": con}
                # La vuelta en que cambio su segunda (o la primera del dia):
                # el libro apunta cada vuelta en que cambia (`segunda_cambia`),
                # asi que basta con compararla con la de la linea anterior.
                texto = json.dumps(m.get("segunda"), sort_keys=True, default=str)
                anterior = vistas.get(clave)
                if anterior is None or anterior["texto"] != texto:
                    vueltas = (anterior or {}).get("vueltas") or []
                    vueltas = vueltas + [{"at": linea.get("at"), "ciclo": linea.get("ciclo")}]
                    vistas[clave] = {"texto": texto, "vueltas": vueltas}
                # Lo del dia, con la otra pasada.
                d = dias.setdefault(clave, {"exacta": False, "de_siempre": None,
                                            "con_la_regla": None})
                if fila["exacta"]:
                    d["exacta"] = True
                    if fila["de_siempre"] and d["de_siempre"] is None:
                        d["de_siempre"] = fila
                    if con is not None and d["con_la_regla"] is None:
                        d["con_la_regla"] = fila
                ya = filas.get(clave)
                if ya is None or prioridad.get(fila["freno"], 0) >= prioridad.get(ya["freno"], 0):
                    filas[clave] = fila
        # Con la otra pasada manda la vuelta en que puja la de siempre (o,
        # si solo puja la regla, la primera en que puja ella).
        for clave, d in dias.items():
            if d["exacta"]:
                manda = d["de_siempre"] or d["con_la_regla"] or filas[clave]
                filas[clave] = {**manda, "exacta": True,
                                "de_siempre": d["de_siempre"] is not None,
                                "con_la_regla": (d["con_la_regla"] or {}).get("con_la_regla")}
        ventas = LSP.las_ventas(eventos)
        resueltos = LSP.los_dias_resueltos(eventos)
        for (dia, pid), f in filas.items():
            vueltas = (vistas.get((dia, pid)) or {}).get("vueltas") or []
            f["vueltas"] = vueltas
            f["cambios"] = max(0, len(vueltas) - 1)
            pujas = ventas.get((dia, pid))
            f["resuelta"] = dia in resueltos
            otras = [i for u, i in (pujas or []) if u != NOSOTROS]
            f["rival"] = max(otras) if otras else (0 if f["resuelta"] else None)
            f["ganada"] = bool(pujas) and pujas[0][0] == NOSOTROS
    except Exception:                               # noqa: BLE001
        pass
    return [filas[k] for k in sorted(filas)]


def _lo_que_cuenta(f) -> tuple:
    """(cuenta, con_la_regla, nueva) de una fila de `la_sombra`: si la de
    siempre lo pujaba, lo que pujaria la regla (None: no lo puja) y si es
    de los que solo caben con la regla. Con la otra pasada (`exacta`), lo
    exacto; sin ella, por el freno (PUJA o SEGUNDA_PUJA_POR_ENCIMA) y, en
    las nuevas, los de un tope de credito en que la regla puja menos
    (`LSP.es_nueva_que_cabe`)."""
    if f.get("exacta"):
        cuenta = bool(f.get("de_siempre"))
        con = f.get("con_la_regla")
        return cuenta, con, (not cuenta and con is not None)
    cuenta = f.get("freno") in LSP.FRENOS_QUE_CUENTAN
    con = f.get("importe") if f.get("accion") == "PUJAR" else None
    nueva = not cuenta and LSP.es_nueva_que_cabe(f.get("freno"), f.get("accion"),
                                                 f.get("importe"), f.get("maximo"))
    return cuenta, con, nueva


def el_resumen_de_la_sombra(filas) -> dict:
    """Los chequeos de la semana de sombra sobre `la_sombra`: SOLO las ya
    resueltas en el tablon que la de siempre pujaba (freno PUJA, o
    SEGUNDA_PUJA_POR_ENCIMA con el interruptor: `LSP.FRENOS_QUE_CUENTAN`;
    con la otra pasada, `de_siempre`); las de otro freno que la regla
    tampoco puja van en `fuera_por_freno` y no cuentan. Las ganadas
    dejadas: las no pujadas que la de siempre ganaba, las mas bajas que se
    pierden y la de siempre ganaba, y las DESPLAZADAS (la regla las queria
    pujar y otra le quito el credito) que la de siempre ganaba.

    LAS QUE SOLO CABEN CON LA REGLA (`nuevas`): las que hoy frena un tope y
    la regla si pujaria (con la puja rebajada o con el credito que deja
    libre un NO_PUJAR). Son compras de mas: se cruzan con el tablon
    (`nuevas_ganadas`, `nuevas_pagado` y `caja_tras_las_nuevas`, {dia: el
    saldo de esa vuelta menos lo que se habria pagado}) y el criterio no
    se da por bueno mientras haya alguna. Con el criterio de encendido
    (`criterio`, de `LSP.el_criterio_de_encendido`) y los cambios de la
    segunda dentro del dia (`con_cambios`)."""
    resueltas = [f for f in filas if f.get("resuelta") and f.get("rival") is not None]
    r, fuera = [], {}
    for f in resueltas:
        cuenta, _, nueva = _lo_que_cuenta(f)
        if cuenta:
            r.append(f)
        elif not nueva:
            fuera[str(f.get("freno"))] = fuera.get(str(f.get("freno")), 0) + 1
    con_de = {id(f): _lo_que_cuenta(f)[1] for f in filas}
    no = [f for f in r if con_de[id(f)] is None and f.get("accion") != "PUJAR"]
    desplazadas = [f for f in r if con_de[id(f)] is None and f.get("accion") == "PUJAR"]
    no_perdidas = [f for f in no if not _gana(f["maximo"], f["rival"] or None)]
    no_ganadas = [f for f in no if _gana(f["maximo"], f["rival"] or None)]
    desplazadas_ganadas = [f for f in desplazadas if _gana(f["maximo"], f["rival"] or None)]
    bajas = [f for f in r if con_de[id(f)] is not None and f.get("maximo")
             and con_de[id(f)] < f["maximo"]]
    bajas_ganan = [f for f in bajas if _gana(con_de[id(f)], f["rival"] or None)]
    bajas_pierden = [f for f in bajas if not _gana(con_de[id(f)], f["rival"] or None)
                     and _gana(f["maximo"], f["rival"] or None)]
    con = [f for f in r if f.get("rival_p50") is not None and f.get("rival_p75") is not None]
    # Las que solo caben con la regla: todas las apuntadas (resueltas o no)
    # cuentan para el criterio; con el tablon, cuantas se ganan y lo pagado.
    nuevas = [f for f in filas if _lo_que_cuenta(f)[2]]
    nuevas_resueltas = [f for f in nuevas if f.get("resuelta") and f.get("rival") is not None]
    nuevas_ganadas = [f for f in nuevas_resueltas if _gana(con_de[id(f)], f["rival"] or None)]
    caja = {}
    for f in nuevas_ganadas:
        if f.get("saldo") is not None:
            caja[f["dia"]] = caja.get(f["dia"], f["saldo"]) - (con_de[id(f)] or 0)

    def _parte(clave):
        vale = [f for f in con if f.get(clave) is not None]
        return (sum(1 for f in vale if f["rival"] <= f[clave]) / len(vale)) if vale else None

    dejadas = no_ganadas + bajas_pierden + desplazadas_ganadas
    return {
        "apuntadas": len(filas), "resueltas": len(resueltas), "cuentan": len(r),
        "fuera_por_freno": dict(sorted(fuera.items())),
        "no_pujar": len(no), "no_pujar_perdidas_igual": len(no_perdidas),
        "credito_liberado": sum(f["maximo"] or 0 for f in no_perdidas),
        "no_pujar_dejadas": no_ganadas,
        "mas_bajas": len(bajas), "mas_bajas_ganan": len(bajas_ganan),
        "ahorro": sum(f["maximo"] - con_de[id(f)] for f in bajas_ganan),
        "mas_bajas_pierden": bajas_pierden,
        "desplazadas": len(desplazadas), "desplazadas_dejadas": desplazadas_ganadas,
        "ganadas_dejadas": dejadas,
        "nuevas": nuevas, "nuevas_resueltas": len(nuevas_resueltas),
        "nuevas_ganadas": nuevas_ganadas,
        "nuevas_pagado": sum(con_de[id(f)] or 0 for f in nuevas_ganadas),
        "caja_tras_las_nuevas": dict(sorted(caja.items())),
        "calibradas": len(con), "bajo_p20": _parte("rival_p20"),
        "bajo_p50": _parte("rival_p50"), "bajo_p75": _parte("rival_p75"),
        "con_cambios": [f for f in filas if f.get("cambios")],
        "criterio": LSP.el_criterio_de_encendido(len(r), dejadas, len(bajas), len(no),
                                                 len(nuevas)),
    }


# ------------------------------------------------------------------
# LA SALIDA
# ------------------------------------------------------------------

def _linea(f) -> str:
    est = f["estimacion"] or {}
    dec = f["decision"]
    maximo = f.get("maximo")
    siempre = f["ganada_maximo"] if maximo else f["ganada"]
    hoy = "GANA" if siempre else "pierde"
    nueva = ("no puja" if f["nueva"] is None else
             f"{euros(f['nueva'])} {'GANA' if f['ganada_nueva'] else 'pierde'}")
    return (f"  {f['dia']} {f['nombre'][:16]:16s} precio {euros(f['base']):>10s} "
            f"{'ronda' if maximo else 'pujamos'} {euros(maximo or f['importe']):>10s} {hoy:6s} "
            f"rival {euros(f['rival']):>10s} | "
            f"P(rival) {est.get('p_rival', '-')!s:6s} p20 {euros(dec.get('rival_p20')):>10s} "
            f"p50 {euros(dec.get('rival_p50')):>10s} "
            f"p75 {euros(dec.get('rival_p75')):>10s} -> {dec['regla']:18s} {nueva}")


def _imprimir(titulo, r, de_siempre="importe") -> None:
    print(titulo)
    print("-" * 78)
    if de_siempre == "maximo":
        print(f"  pujas de la ronda: {r['pujas']} (medibles con el tablon: {r['medibles']}, "
              f"retiradas incluidas; con estimacion: {r['con_estimacion']}; sin estimacion = "
              f"la puja de siempre)")
    else:
        print(f"  pujas: {r['pujas']} (medibles con el tablon: {r['medibles']}; retiradas antes "
              f"del reset, fuera: {r['retiradas']}; con estimacion: {r['con_estimacion']}; sin "
              f"estimacion = la puja de siempre)")
    print(f"  reglas: {r['reglas']}")
    print(f"  {'LA RONDA DE SIEMPRE' if de_siempre == 'maximo' else 'LO QUE PASO'}: "
          f"ganadas {r['ganadas']}, perdidas {r['perdidas']}; pagado en las "
          f"ganadas {euros(r['pagado_hoy'])}, de mas sobre la segunda {euros(r['de_mas_hoy'])}"
          + (f"; nos ganan por {euros(r['nos_ganan_por'])} de mediana" if r["nos_ganan_por"] else ""))
    print(f"  CON LA REGLA:     ganadas {r['ganadas_nueva']}; pagado {euros(r['pagado_nueva'])}, "
          f"de mas sobre la segunda {euros(r['de_mas_nueva'])}")
    print(f"  no se pujan {r['no_pujadas']}: pujas perdidas ahorradas {r['perdidas_ahorradas']} "
          f"(credito liberado {euros(r['credito_liberado'])}); perdidas que se pujan igual "
          f"{r['perdidas_igual']} ({euros(r['credito_aun_perdido'])})")
    if r["credito_liberado"]:
        # El credito liberado no es ahorro: hoy esas pujas perdidas lo
        # ataban sin gastarlo; con la regla pasa al siguiente candidato que
        # frenan los topes, que puede ganar (esta prueba no lo ve; la
        # semana de sombra lo mide con la otra pasada).
        print(f"  OJO: esos {euros(r['credito_liberado'])} no son ahorro sino EXPOSICION "
              f"POSIBLE: con la regla quedan para otros candidatos que hoy frena un tope "
              f"(compras de mas que aqui no se miden).")
    dejadas = r["ganadas_dejadas"]
    print(f"  ganadas que se dejarian: {len(dejadas)}"
          + (" -> " + ", ".join(f"{x['nombre']} {x['dia']} ({euros(x.get('maximo') or x['importe'])})"
                                for x in dejadas[:12]) if dejadas else ""))
    print()


def _los_grupos(filas, desde=DESDE):
    ultimo = max((y["dia"] for y in filas), default="2026-12-23")
    hace_14 = (date.fromisoformat(ultimo) - timedelta(days=13)).isoformat()
    return ((f"DESDE EL {desde[8:10]}/{desde[5:7]} (con muestra del estimador)",
             [x for x in filas if x["dia"] >= desde]),
            ("ULTIMOS 14 DIAS", [x for x in filas if x["dia"] >= hace_14]))


def _imprimir_la_sombra(r, desde=None) -> None:
    """Lo que imprime `--sombra` con el resumen `r` de
    `el_resumen_de_la_sombra`: los tres chequeos (solo lo que la de siempre
    pujaba), las que solo caben con la regla, los cambios de la segunda
    dentro del dia y EL CRITERIO DE ENCENDIDO (con la n)."""
    print("LA SEMANA DE SOMBRA DE LA SEGUNDA PUJA"
          + (f" (desde el {desde})" if desde else ""))
    print("=" * 78)
    print(f"Candidatos con la segunda apuntada en el libro de la ronda: {r['apuntadas']} "
          f"(ya resueltos en el tablon: {r['resueltas']}; de ellos, con freno PUJA, los que "
          f"cuentan: n = {r['cuentan']}, minimo {LSP.MINIMO_QUE_CUENTAN}).")
    if r["fuera_por_freno"]:
        print(f"No cuentan (otro freno los paraba con regla o sin ella): {r['fuera_por_freno']}")
    if r["nuevas"]:
        caja = r["caja_tras_las_nuevas"]
        print(f"SOLO CABEN CON LA REGLA {len(r['nuevas'])} (hoy los frena un tope; la regla "
              f"los pujaria con la puja rebajada o con el credito que deja libre un NO_PUJAR: "
              f"compras de mas, no ganadas dejadas): resueltas {r['nuevas_resueltas']}, se "
              f"habrian ganado {len(r['nuevas_ganadas'])} pagando "
              f"{euros(r['nuevas_pagado'])}"
              + (f"; la caja de esa vuelta tras pagarlas, como poco "
                 f"{euros(min(caja.values()))}" if caja else "")
              + " -> " + ", ".join(f"{x['pid']} {x['dia']} ({euros(x.get('con_la_regla') or x.get('importe'))})"
                                   for x in r["nuevas"][:12]))
    if r["cuentan"]:
        print(f"(1) No se habrian pujado {r['no_pujar']}: con el maximo se habrian perdido "
              f"igual {r['no_pujar_perdidas_igual']} (credito libre "
              f"{euros(r['credito_liberado'])}); ganadas que se dejarian "
              f"{len(r['no_pujar_dejadas'])}"
              + (" -> " + ", ".join(f"{x['pid']} {x['dia']}" for x in r["no_pujar_dejadas"])
                 if r["no_pujar_dejadas"] else ""))
        print(f"(2) Se habrian pujado mas bajo {r['mas_bajas']}: ganan igual "
              f"{r['mas_bajas_ganan']} (ahorro {euros(r['ahorro'])}); se perderian por pujar "
              f"menos {len(r['mas_bajas_pierden'])}"
              + (" -> " + ", ".join(f"{x['pid']} {x['dia']}" for x in r["mas_bajas_pierden"])
                 if r["mas_bajas_pierden"] else ""))
        if r["desplazadas"]:
            print(f"    Desplazadas {r['desplazadas']} (la regla las queria pujar y otra le quito "
                  f"el credito): ganadas que se dejarian {len(r['desplazadas_dejadas'])}"
                  + (" -> " + ", ".join(f"{x['pid']} {x['dia']}"
                                        for x in r["desplazadas_dejadas"])
                     if r["desplazadas_dejadas"] else ""))
        if r["calibradas"]:
            print(f"(3) Calibracion (n = {r['calibradas']}): la mejor rival en o por debajo del "
                  f"p20 apuntado el {100 * (r['bajo_p20'] or 0):.0f} % (deberia 20 %), del p50 "
                  f"el {100 * (r['bajo_p50'] or 0):.0f} % (50 %) y del p75 el "
                  f"{100 * (r['bajo_p75'] or 0):.0f} % (75 %).")
    if r["con_cambios"]:
        print(f"La segunda cambio dentro del dia en {len(r['con_cambios'])} (jugador, dia): "
              + "; ".join(f"{x['pid']} {x['dia']} en "
                          + ", ".join(f"{str(v.get('at') or '?')[11:16]}"
                                      + (f" (ciclo {v['ciclo']})" if v.get("ciclo") else "")
                                      for v in x["vueltas"][1:])
                          for x in r["con_cambios"][:12]))
    print()
    c = r["criterio"]
    print(f"EL CRITERIO DE ENCENDIDO: {LSP.CRITERIO_DE_ENCENDIDO}")
    print(f"  VEREDICTO: {c['veredicto']} (n = {c['medidas']}; sin pujar {c['rama_de_no_pujar']}, "
          f"mas bajas {c['rama_que_baja']}, solo caben con la regla {c['nuevas_que_caben']}). "
          f"{c['frase']}")
    for aviso in c["avisos"]:
        if aviso not in (c["frase"] or ""):
            print(f"  OJO: {aviso}")


def main_sombra(desde=None, baja_la_puja=False) -> int:
    f = LSP.las_fuentes()
    filas = la_sombra(f["libro_de_la_ronda"], f["eventos"], desde=desde,
                      baja_la_puja=baja_la_puja)
    r = el_resumen_de_la_sombra(filas)
    _imprimir_la_sombra(r, desde)
    if not r["apuntadas"]:
        print("Nada que medir: sin la sombra encendida el libro no apunta la segunda.")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--detalle", action="store_true")
    ap.add_argument("--desde", default=None)
    ap.add_argument("--sombra", action="store_true",
                    help="la semana de sombra: el libro de la ronda frente al tablon")
    ap.add_argument("--baja-la-puja", action="store_true",
                    help="con --sombra: las lineas de antes de la V6 con la puja rebajada, "
                         "tal cual (para medir la rama que baja)")
    args = ap.parse_args(argv)
    if args.sombra:
        return main_sombra(args.desde, baja_la_puja=args.baja_la_puja)

    f = LSP.las_fuentes()
    subastas = LSP.las_subastas(f["escaparates"], f["eventos"], precios=f["precios"],
                                libro_de_la_ronda=f["libro_de_la_ronda"],
                                valoracion=f["valoracion"])
    ventas = LSP.las_ventas(f["eventos"])
    escaparate_de = {(x["dia"], x["pid"]): x["precio"] for x in subastas}
    por_subasta = {(x["dia"], x["pid"]): x for x in subastas}
    libro = LSP.leer_json(LSP.RAIZ / LSP.LIBRO_DE_PUJAS, {})
    filas = nuestras_pujas(libro, ventas, escaparate_de)
    if args.desde:
        filas = [x for x in filas if x["dia"] >= args.desde]
    # EL CALENDARIO DE CADA DIA (26/12/2026): los cambios, no el de hoy.
    de_la_ronda, fuera = las_de_la_ronda(filas, por_subasta, f["precios"],
                                         los_cambios_del_calendario())
    repetir(filas, subastas, por_subasta, f["precios"])
    repetir(de_la_ronda, subastas, por_subasta, f["precios"])

    suben = [x for x in subastas if (LSP._num(x.get("sube")) or 0) > 0]
    print("LA PRUEBA DE LA SEGUNDA PUJA")
    print("=" * 78)
    print(f"Muestra del estimador: {len(subastas)} subastas del escaparate ya resueltas "
          f"({min((x['dia'] for x in subastas), default='-')} a "
          f"{max((x['dia'] for x in subastas), default='-')}); de los que subian, {len(suben)} "
          f"({sum(1 for x in suben if any(u != NOSOTROS for u, _ in x['pujas']))} con rival).")
    cal = calibracion(subastas)
    if cal["n"]:
        print(f"Calibracion hacia delante (los que subian, desde el 20/10, n = {cal['n']}): "
              f"la mejor rival quedo en o por debajo del p20 esperado el {100 * cal['p20']:.0f} % "
              f"(deberia 20 %), del p50 el {100 * cal['p50']:.0f} % (50 %) y del p75 el "
              f"{100 * cal['p75']:.0f} % (75 %).")
    print()
    print("1. LA RONDA: nuestras pujas que la ronda habria hecho, con SU maximo "
          "(lo que mide el interruptor)")
    print("=" * 78)
    print(f"  de {len(filas)} pujas nuestras, la ronda habria pujado {len(de_la_ronda)}; "
          f"fuera: {dict(sorted(fuera.items()))}")
    print("  (las horas a la jornada, con el calendario que se sabia en cada vuelta de cada "
          "dia: no el de hoy)")
    print()
    for titulo, grupo in _los_grupos(de_la_ronda):
        _imprimir(titulo, resumen(grupo, "maximo"), "maximo")
    print("ESTA SEMANA Y LOS CASOS DEL ENCARGO (con el maximo de la ronda)")
    print("-" * 78)
    for x in de_la_ronda:
        if x["nombre"] in ESTA_SEMANA and x["dia"] >= "2026-12-01" and x["venta"]:
            print(_linea(x))
    print()
    print("2. TODAS NUESTRAS PUJAS, con el maximo = lo que pujamos de verdad (muchas de otros "
          "motores: lo que cambia aqui no lo cambia el interruptor)")
    print("=" * 78)
    print()
    for titulo, grupo in (("TODAS", filas),) + _los_grupos(filas):
        _imprimir(titulo, resumen(grupo))
    print("OJO CON LA MUESTRA: son pocas pujas (cada «medible» es una subasta) y el estimador se "
          "apoya en ~150 subastas de los que subian; una semana rara mueve los numeros. Lo que "
          "se ahorra en las ganadas es seguro (la regla nunca puja mas que el maximo); lo que se "
          "deja de ganar depende de que la mejor rival de entonces sea la de ahora.")
    if args.detalle:
        print()
        print("PUJA A PUJA: LA RONDA")
        print("-" * 78)
        for x in de_la_ronda:
            if x["venta"]:
                print(_linea(x) + ("  [retirada]" if x["retirada"] else ""))
        print()
        print("PUJA A PUJA: TODAS")
        print("-" * 78)
        for x in filas:
            if x["venta"]:
                print(_linea(x) + ("  [retirada: no cuenta]" if x["retirada"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
