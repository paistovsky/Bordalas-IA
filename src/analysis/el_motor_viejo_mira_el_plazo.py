"""
EL MOTOR VIEJO MIRA EL PLAZO (30/12/2026, V7, puntos 1 y 2). Nace APAGADO.

EL CASO (vie 25/12, vuelta 51737996833, 07:24 de Madrid)

    El motor viejo (`autopilot.run_cycle` -> ACCEPT_RECOVERY_OFFER) cobro
    la oferta del Computer por Marc Santos: 744.600, prima +3,4 %. Buen
    precio y mala decision:

      - NO FALTABA CAJA. Saldo 2.224.849 y ninguna puja viva (libro de la
        caja de esa vuelta): 1,22 M por encima del colchon de 1 M. Y el
        primer partido de la J18 (sab 02/01 14:00) estaba a 198,6 h: pleno
        paron.
      - LA GUARDA DE POSICION CONTO A UN SANCIONADO. Defensas de ese dia:
        Iglesias, Kike, Javi, Marc Santos y Abde (defensa en Biwenger
        desde el 23/12, sancionado para la J18). La guarda del cobro
        (`decision_orchestrator.position_floor_lookup`, el minimo de 4
        defensas de `sales_analyzer.MIN_POSITION_COUNTS`) conto 5 cuerpos:
        vendido Marc Santos quedaban 4. Pero uno era Abde: para la J18
        quedaban 3, y hubo que comprar a Lago (1.489.900, puja de la orden
        de ese mismo dia a las 09:14).

QUE HACE, ENCENDIDO

    1. LA GUARDA DE POSICION DEL COBRO NO CUENTA A QUIEN NO LLEGA AL
       PLAZO (`los_que_no_cubren_el_plazo`, desde `position_floor_lookup`,
       la guarda de ACCEPT_RECOVERY_OFFER). Un jugador nuestro con el
       estado de Biwenger 'sanctioned' o 'injured' (los mismos que
       `el_cierre_de_la_jornada.FUERA_SEGURO`) no cubre su puesto en el
       proximo plazo (el primer partido de la proxima ronda): no cuenta
       para el minimo de su posicion. Vender a uno que si cubre se bloquea
       si los que cubren, sin el, quedan por debajo del minimo. Vender al
       que no cubre se mira con la cuenta de siempre (todos los cuerpos):
       no quita a nadie que juegue el plazo, asi que no se frena mas que
       antes (con 3 sanos y 2 lesionados en defensa, vender a un lesionado
       sigue pudiendo cobrarse; con 3 sanos y 1 lesionado, no, como en
       main). La guarda NUNCA afloja: todo lo que bloqueaba main lo sigue
       bloqueando (con los que cubren <= cuerpos, la cuenta solo puede
       bajar). 'doubt' cubre (puede jugar), como en el cierre.

       CON LA CAJA EN ROJO, LA GUARDA DE SIEMPRE (arreglo del 30/12). Si
       la ronda empezaria en rojo (`la_caja_en_rojo`: el saldo del plan, o
       saldo - pujas vivas, el peor caso, por debajo de 0), la guarda
       cuenta a todos, como en main. Un hueco cuesta un jugador; empezar
       en rojo, el once entero (la doctrina del cierre). Sin esto, con la
       plantilla de la J18 (5 defensas, Abde sancionado) y el saldo en
       rojo cerca del saque, ninguna oferta de un defensa sano se podia
       cobrar (4 - 1 < 4): o no se cobraba nada y la ronda empezaba en
       rojo, o se cobraba una mucho mayor que la que tapaba el agujero
       (`offers_to_collect` elige la mas pequeña que tapa entre las que la
       guarda deja). Con la caja por debajo del colchon pero en verde
       (FALTA_DE_CAJA sin rojo) la guarda sigue sin contar a los que no
       llegan: ahi un hueco si cuesta mas que quedarse corto de colchon.

    2. EL COBRO MIRA EL PLAZO (`el_cobro_mira_el_plazo`, desde la cobranza
       de `build_global_decision_uncached`, despues de los protegidos y de
       conservar). ACCEPT_RECOVERY_OFFER solo se propone si:

         - FALTA DE CAJA en el proximo plazo: la caja del reloj de la
           solvencia (`solvency_clock.build_solvency_clock`,
           `effective_balance` = saldo - pujas vivas, el peor caso) queda
           por debajo del colchon de 1 M (`COLCHON`, el de
           `el_cierre_de_la_jornada.COLCHON_DEL_CIERRE`). Las pujas vivas
           las cuenta `pujas_del_dueno.pujas_comprometidas`, la funcion del
           reloj del panel, con DOS de sus tres vias: el tablon y la resta
           de la linea de credito. La tercera (la DIFERENCIA con la foto
           anterior de la bitacora del saldo) no va: la pieza no lee disco
           y esa via solo ve la puja puesta entre dos fotos con el saldo
           quieto. Si el tablon no ve una puja y el maximumBid viene mal,
           el panel podria contar mas pujas que este freno; a 64 h o menos
           se cobra igual.
         - o CERCA DEL PLAZO: el primer partido de la proxima ronda a 64 h
           o menos (`HORAS_DEL_PLAZO`, las de
           `el_cierre_de_la_jornada.HORAS_CIERRE`). Las horas son las del
           reloj (las del cierre del once, T-15 min, mas esos 15 min).

       Si no, la cobranza se queda en NADA (MONITOR_OFFERS, no ejecutable)
       con el motivo legible: EN_EL_PARON_SIN_FALTA_DE_CAJA (a mas de 64
       h) o SIN_PLAZO_SIN_FALTA_DE_CAJA (sin fecha del primer partido). La
       vuelta no se gasta: la siguiente accion del plan (publicar, el
       once...) se queda la escritura, como con los protegidos. A quien se
       deja fuera queda en `state.no_se_cobran_por_el_plazo`, y el
       veredicto en `data.el_motor_viejo_mira_el_plazo` del candidato.

    SI EL RELOJ NO SE PUEDE CALCULAR, se cobra como siempre (motivo
    SIN_RELOJ): no se sabe si falta caja, y frenar una venta que tapa un
    agujero es peor que dejar pasar una de buen precio.

    SIN FECHA DEL PRIMER PARTIDO PERO CON RELOJ (SIN_PLAZO_SIN_FALTA_DE_CAJA)
    NO se cobra, mientras no se sepa la fecha: la caja si se sabe y esta por
    encima del colchon, asi que no hay agujero que tapar ni riesgo de
    empezar en rojo, y lo que se pierde es, como mucho, una venta por
    precio (la oferta suele seguir en la vuelta siguiente). Es a proposito:
    sin la fecha tampoco se sabe si se esta a 64 h o menos, y el freno es
    justo para no vender por precio sin saberlo. Con falta de caja se cobra
    igual (FALTA_DE_CAJA va antes que mirar la fecha).

QUE NO HACE

    No toca las demas guardas de posicion (`position_guardrail`, la de
    ACCEPT_CLUSTER_BEFORE_EXPIRY y la de LIST_FOR_LIQUIDITY desde
    `liquidity_manager`, y la cola de venta): esas siguen contando al
    sancionado y al lesionado (solo actuan con deficit; pendiente de la V7,
    con su propio interruptor y su huella si se quiere), ni el
    motor de ofertas (que sigue diciendo ACCEPT_NOW o ACCEPT_FOR_SOLVENCY),
    ni el ejecutor, ni el cierre, la orden o la ronda, que venden por su
    cuenta y ya miran el plazo. No mira las rondas aparte (un aplazado):
    las horas son las del calendario del motor viejo. Si el aplazado trae
    falta de caja, la caja lo deja pasar igual.

APAGADO

    `los_que_no_cubren_el_plazo` y `el_cobro_mira_el_plazo` devuelven None
    sin mirar nada mas: el orquestador hace lo de main byte a byte (huella
    de `test_el_motor_viejo_mira_el_plazo_v1`).

NUNCA LANZA. El interruptor se lee aqui y solo aqui, al llamarse.
"""

from __future__ import annotations

import os


ENV = "BORDALAS_EL_MOTOR_VIEJO_MIRA_EL_PLAZO"   # nace APAGADO

# Los que no llegan al proximo plazo (= el_cierre_de_la_jornada.FUERA_SEGURO).
NO_LLEGAN = frozenset({"injured", "sanctioned"})

# Desde cuantas horas al primer partido de la proxima ronda se cobra sin
# falta de caja (= el_cierre_de_la_jornada.HORAS_CIERRE).
HORAS_DEL_PLAZO = 64

# La caja que tiene que quedar al primer partido de la ronda
# (= el_cierre_de_la_jornada.COLCHON_DEL_CIERRE).
COLCHON = 1_000_000

# El reloj cuenta hasta el cierre del once, 15 minutos antes del primer
# partido (= matchday_calendar_engine.REAL_DEADLINE_MINUTES).
MINUTOS_DEL_CIERRE = 15

FALTA_DE_CAJA = "FALTA_DE_CAJA"
CERCA_DEL_PLAZO = "CERCA_DEL_PLAZO"
EN_EL_PARON = "EN_EL_PARON_SIN_FALTA_DE_CAJA"
SIN_PLAZO = "SIN_PLAZO_SIN_FALTA_DE_CAJA"
SIN_RELOJ = "SIN_RELOJ"

SE_COBRA = frozenset({FALTA_DE_CAJA, CERCA_DEL_PLAZO, SIN_RELOJ})


def activo() -> bool:
    """`BORDALAS_EL_MOTOR_VIEJO_MIRA_EL_PLAZO`, leido al llamarse, con el
    patron de la casa (lo mismo que `el_paso_0.ENCENDIDO`). El UNICO sitio
    donde se lee. Nunca lanza."""

    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {
            "1", "true", "yes", "si", "sí", "on"}
    except Exception:                               # noqa: BLE001
        return False


def _euros(valor) -> str:
    try:
        return f"{int(valor):,}".replace(",", ".") + " EUR"
    except (TypeError, ValueError):
        return "? EUR"


def _horas(valor) -> str:
    return f"{float(valor):.1f}".replace(".", ",")


def _el_id(jugador):
    try:
        return int(jugador.get("id") or 0)
    except (TypeError, ValueError, AttributeError):
        return None


# ============================================================
# 1. LA GUARDA DE POSICION
# ============================================================

def los_que_no_cubren(jugadores) -> frozenset:
    """Los ids de `jugadores` (el `my_team` de la foto) con un estado de
    `NO_LLEGAN`. Puro: no lee el interruptor. Con basura, vacio. Nunca
    lanza."""

    try:
        if not isinstance(jugadores, (list, tuple)):
            return frozenset()

        fuera = set()

        for jugador in jugadores:
            if not isinstance(jugador, dict):
                continue

            estado = str(jugador.get("status") or "").strip().lower()

            if estado not in NO_LLEGAN:
                continue

            pid = _el_id(jugador)

            if pid:
                fuera.add(pid)

        return frozenset(fuera)

    except Exception:                               # noqa: BLE001
        return frozenset()


def la_caja_en_rojo(snapshot=None, balance=None) -> bool | None:
    """Si la ronda empezaria en rojo: `balance` (el saldo del plan) menos
    las pujas vivas (`las_pujas_vivas`, el peor caso: la caja del reloj de
    `el_plazo_del_cobro`) por debajo de 0. Como las pujas nunca restan
    menos de 0, un saldo negativo ya es rojo. None si `balance` no se lee.
    Puro: no lee el interruptor. Nunca lanza."""

    try:
        if balance is None or isinstance(balance, bool):
            return None
        saldo = int(balance)
    except (TypeError, ValueError, OverflowError):
        return None

    try:
        comprometido = max(0, int(las_pujas_vivas(snapshot, saldo).get("committed") or 0))
    except Exception:                               # noqa: BLE001
        comprometido = 0

    return saldo - comprometido < 0


def los_que_no_cubren_el_plazo(jugadores, snapshot=None, balance=None) -> frozenset | None:
    """Apagado, None: la guarda de siempre. Encendido, `los_que_no_cubren`;
    pero si se pasa `balance` y la caja esta en rojo (`la_caja_en_rojo`), o
    ese `balance` no se lee, vacio: la guarda de siempre (ver CON LA CAJA EN
    ROJO, LA GUARDA DE SIEMPRE). Sin `balance`, no se mira la caja. Nunca
    lanza."""

    if not activo():
        return None

    try:
        if balance is not None and la_caja_en_rojo(snapshot, balance) is not False:
            return frozenset()
    except Exception:                               # noqa: BLE001
        return frozenset()

    return los_que_no_cubren(jugadores)


# ============================================================
# 2. EL COBRO
# ============================================================

def las_pujas_vivas(snapshot, balance=None) -> dict:
    """Lo comprometido en pujas vivas, con la funcion del reloj del panel
    (`pujas_del_dueno.pujas_comprometidas`) y dos de sus tres vias: el
    tablon y la resta de la linea de credito. Sin `antes`/`ahora`: la via
    de la DIFERENCIA necesita la foto anterior de la bitacora del saldo
    (disco) y la pieza no la lee (ver el docstring del modulo). Forma fija:
    `{"committed", "source", "available"}`. Nunca lanza."""

    try:
        from src.analysis.bid_exposure_engine import build_bid_exposure
        from src.analysis.pujas_del_dueno import (
            pujas_comprometidas,
            valor_de_plantilla,
        )

        foto = snapshot if isinstance(snapshot, dict) else {}
        estado = ((foto.get("market") or {}).get("status") or {})

        pujas = pujas_comprometidas(
            exposicion=build_bid_exposure(foto),
            # El saldo de la misma foto que el maximumBid (la resta solo
            # cuadra con los dos de la misma foto); sin el, el del plan.
            balance=estado.get("balance") if estado.get("balance") is not None else balance,
            maximum_bid=estado.get("maximumBid"),
            valor_plantilla=valor_de_plantilla(foto.get("my_team")),
        )

        return {
            "committed": max(0, int(pujas.get("committed") or 0)),
            "source": pujas.get("source"),
            "available": bool(pujas.get("available")),
        }

    except Exception as error:                      # noqa: BLE001
        return {"committed": 0, "source": None, "available": False,
                "error": f"{type(error).__name__}: {error}"}


def el_plazo_del_cobro(snapshot=None, balance=None, hours_to_deadline=None,
                       deadline=None) -> dict:
    """
    Si el motor viejo puede cobrar ahora una oferta (vender). Puro: no lee
    el interruptor, ni el reloj del sistema, ni disco.

    `balance` y `hours_to_deadline` son los del orquestador (el saldo de la
    solvencia y `hours_remaining(seconds_to_deadline)`, las horas al cierre
    del once); `deadline` trae `first_kickoff` y `real_deadline`.

    Devuelve `{"se_cobra", "motivo", "caja", "saldo", "pujas", "colchon",
    "horas", "horas_del_plazo", "primer_partido", "texto"}`. Nunca lanza.
    """

    plazo = {"se_cobra": True, "motivo": SIN_RELOJ, "caja": None, "saldo": None,
             "pujas": None, "colchon": COLCHON, "horas": None,
             "horas_del_plazo": HORAS_DEL_PLAZO, "primer_partido": None, "texto": None}

    try:
        from src.analysis.solvency_clock import build_solvency_clock

        cierre = deadline if isinstance(deadline, dict) else {}
        pujas = las_pujas_vivas(snapshot, balance)

        reloj = build_solvency_clock(
            balance,
            hours_to_deadline,
            committed_bids=pujas["committed"],
            first_kickoff=cierre.get("first_kickoff"),
            real_deadline=cierre.get("real_deadline"),
        )

        plazo["primer_partido"] = cierre.get("first_kickoff")

        if not isinstance(reloj, dict) or not reloj.get("available"):
            plazo["texto"] = (
                "Sin reloj de solvencia ("
                + str((reloj or {}).get("reason") if isinstance(reloj, dict) else reloj)
                + "): se cobra como siempre."
            )
            return plazo

        caja = int(reloj.get("effective_balance"))
        horas_cierre = reloj.get("hours_to_deadline")
        horas = (None if horas_cierre is None
                 else round(float(horas_cierre) + MINUTOS_DEL_CIERRE / 60.0, 2))

        plazo.update({"caja": caja, "saldo": reloj.get("balance"),
                      "pujas": reloj.get("committed_bids"), "horas": horas})

        if caja < COLCHON:
            plazo.update({
                "se_cobra": True, "motivo": FALTA_DE_CAJA,
                "texto": (f"Falta caja para el proximo plazo: saldo - pujas vivas = "
                          f"{_euros(caja)}, por debajo del colchon de {_euros(COLCHON)}."),
            })

        elif horas is not None and horas <= HORAS_DEL_PLAZO:
            plazo.update({
                "se_cobra": True, "motivo": CERCA_DEL_PLAZO,
                "texto": (f"El primer partido de la proxima ronda esta a {_horas(horas)} h "
                          f"(<= {HORAS_DEL_PLAZO} h): se cobra como siempre."),
            })

        elif horas is None:
            plazo.update({
                "se_cobra": False, "motivo": SIN_PLAZO,
                "texto": (f"NADA: {SIN_PLAZO}. No se sabe cuando es el primer partido de "
                          f"la proxima ronda y no falta caja (saldo - pujas vivas = "
                          f"{_euros(caja)}, colchon {_euros(COLCHON)}): no se vende por "
                          f"precio."),
            })

        else:
            plazo.update({
                "se_cobra": False, "motivo": EN_EL_PARON,
                "texto": (f"NADA: {EN_EL_PARON}. El primer partido de la proxima ronda "
                          f"esta a {_horas(horas)} h (mas de {HORAS_DEL_PLAZO} h) y no falta "
                          f"caja (saldo - pujas vivas = {_euros(caja)}, colchon "
                          f"{_euros(COLCHON)}): no se vende por precio."),
            })

        return plazo

    except Exception as error:                      # noqa: BLE001
        plazo.update({"se_cobra": True, "motivo": SIN_RELOJ,
                      "texto": (f"Sin reloj de solvencia ({type(error).__name__}: {error}): "
                                f"se cobra como siempre.")})
        return plazo


def _fuera(item, motivo) -> dict:
    fila = item if isinstance(item, dict) else {}
    return {
        "player_id": fila.get("player_id"),
        "name": fila.get("player_name") or fila.get("name"),
        "offer_id": fila.get("offer_id"),
        "amount": fila.get("amount"),
        "motivo": motivo,
    }


def el_cobro_mira_el_plazo(cobrables, snapshot=None, balance=None, hours_to_deadline=None,
                           deadline=None) -> dict | None:
    """
    Apagado, None: la cobranza de siempre (el orquestador no toca nada).

    Encendido, `{"quedan", "fuera", "plazo"}`: con `plazo["se_cobra"]` la
    cola entera queda (`fuera` vacio); si no, no queda ninguna y cada una
    sale en `fuera` con el motivo del plazo. Nunca lanza: si algo falla
    dentro, la cola queda entera (se cobra como siempre).
    """

    if not activo():
        return None

    cola = list(cobrables) if isinstance(cobrables, (list, tuple)) else []

    try:
        plazo = el_plazo_del_cobro(snapshot=snapshot, balance=balance,
                                   hours_to_deadline=hours_to_deadline, deadline=deadline)

        if plazo.get("se_cobra"):
            return {"quedan": cola, "fuera": [], "plazo": plazo}

        return {"quedan": [], "fuera": [_fuera(item, plazo["motivo"]) for item in cola],
                "plazo": plazo}

    except Exception as error:                      # noqa: BLE001
        return {"quedan": cola, "fuera": [],
                "plazo": {"se_cobra": True, "motivo": SIN_RELOJ,
                          "texto": f"{type(error).__name__}: {error}"}}
