from __future__ import annotations

import json
import os
from datetime import date, datetime, time, timezone
from pathlib import Path

from src.autopilot import (
    _publicar_peticiones,
    refresh_snapshot,
    run_cycle,
)

from src.biwenger.peticiones import LimiteDePeticiones
from src.analysis.controlled_speculation_live import (
    build_controlled_run,
    print_result as print_controlled_buy,
)
from src.analysis.position_manager_shadow_v106 import (
    sync_current as sync_position_manager,
    print_board as print_position_manager,
)
from src.analysis.dynamic_counteroffer_repricing_v107 import (
    sync_current as sync_counter_repricing,
    print_board as print_counter_repricing,
)
from src.actions.live_sale_executor import execute_sale_listing
from src.biwenger.write_client import BiwengerWriteClient


STATUS_PATH = Path("data/trading/v10_full_autonomous_status.json")

EXIT_ACTIONS = {
    "TAKE_PROFIT",
    "CUT_LOSS",
    "ROTATE_CAPITAL",
}


def _json_default(value):
    """Serializa tipos auxiliares presentes en resultados LIVE anidados."""
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, set):
        return sorted(value)
    raise TypeError(
        f"Object of type {type(value).__name__} is not JSON serializable"
    )


def _write_used(cycle: dict) -> bool:
    legacy = cycle.get("execution", {}) or {}
    competitive = cycle.get("competitive_execution", {}) or {}
    return bool(
        legacy.get("write_performed")
        or competitive.get("write_performed")
    )


def _cycle_write_execution(
    cycle: dict,
) -> tuple[str | None, dict | None]:
    """Devuelve la escritura real consumida por el ciclo principal."""
    for source, key in (
        ("AUTOPILOT", "execution"),
        ("COMPETITIVE", "competitive_execution"),
    ):
        execution = cycle.get(key, {}) or {}
        if execution.get("write_performed"):
            return source, execution

    return None, None


def _compact_execution(
    *,
    source: str | None,
    action: str | None,
    result: dict | None,
    write_used: bool,
) -> dict:
    result = result or {}
    return {
        "source": source,
        "action": action,
        "status": result.get("status"),
        "write_performed": bool(write_used),
        "success": result.get(
            "success",
            (
                result.get(
                    "writes_biwenger",
                    result.get("sent"),
                )
                if write_used
                else None
            ),
        ),
        "reason": result.get("reason"),
        "http_status": result.get("http_status"),
    }


def _best_exit(board: dict) -> dict | None:
    items = [
        item
        for item in (board.get("actionable", []) or [])
        if item.get("action") in EXIT_ACTIONS
    ]
    if not items:
        return None
    return sorted(
        items,
        key=lambda x: (
            int(x.get("priority") or 0),
            abs(int(x.get("unrealized_pnl") or 0)),
        ),
        reverse=True,
    )[0]


def _best_cancel(board: dict) -> dict | None:
    """
    CANCEL_COUNTER tiene prioridad 100 en el motor, por encima de
    RAISE_COUNTER (90), porque mantener viva una contraoferta que
    el rival puede aceptar sobre un jugador que ya es NEVER_SELL
    es la situacion mas peligrosa del tablero.

    Hasta ahora esa accion no la consumia nadie: se emitia, se
    imprimia y se olvidaba. cancel_bid() no tenia un solo
    llamante en todo el repositorio.

    Se cancela counter_offer_id -NUESTRA contraoferta-, nunca
    incoming_offer_id, que es la oferta del rival.
    """
    items = [
        item
        for item in (board.get("actions", []) or [])
        if item.get("action") == "CANCEL_COUNTER"
        and int(item.get("counter_offer_id") or 0) > 0
    ]
    if not items:
        return None
    return sorted(
        items,
        key=lambda x: (
            int(x.get("priority") or 0),
            float(x.get("urgency_score") or 0),
        ),
        reverse=True,
    )[0]


def _temporal_block(cycle: dict) -> str | None:
    """
    Devuelve la fase si las operaciones estan bloqueadas.

    Las escrituras V10 -contraoferta, cancelacion, salida- no
    pasaban por ninguna barrera temporal: solo el ejecutor legacy
    la respetaba. Un ciclo que arranca en fase NORMAL y termina
    90 segundos despues ya dentro del bloqueo podia escribir.
    """
    state = (
        (
            cycle.get(
                "result",
                {},
            )
            or {}
        ).get(
            "state",
            {},
        )
        or {}
    )

    if bool(
        state.get(
            "operations_locked",
            False,
        )
    ):
        return str(
            state.get(
                "phase",
                "UNKNOWN",
            )
        )

    return None


def _best_raise(board: dict) -> dict | None:
    items = [
        item
        for item in (board.get("actions", []) or [])
        if item.get("action") == "RAISE_COUNTER"
        and int(item.get("incoming_offer_id") or 0) > 0
        and int(item.get("recommended_counter") or 0) > 0
    ]
    if not items:
        return None
    return sorted(
        items,
        key=lambda x: (
            float(x.get("urgency_score") or 0),
            int(x.get("raise_by") or 0),
        ),
        reverse=True,
    )[0]


def _verify_v10_write(action: str) -> dict:
    """Actualiza una sola vez tras una escritura nacida fuera de run_cycle."""
    print()
    print(
        f"Verificando {action} con un unico refresco post-escritura..."
    )

    try:
        snapshot_file, _ = refresh_snapshot()
    except Exception as error:
        # La escritura ya fue consumida: un fallo de verificacion no debe
        # habilitar otra accion ni ocultar lo ocurrido.
        return {
            "attempted": True,
            "success": False,
            "snapshot_file": None,
            "error": f"{type(error).__name__}: {error}",
        }

    return {
        "attempted": True,
        "success": True,
        "snapshot_file": snapshot_file,
        "error": None,
    }


def _estado_publicado(cycle: dict | None) -> dict:
    """
    El tablero del reset, con la misma forma que el dashboard.

    POR QUE HAY QUE ARMARLO Y NO BASTA CON `cycle`

        `run_cycle` devuelve {snapshot, result, execution,
        post_action}, y su `result["state"]` NO lleva ni el
        tablero de adquisicion, ni los bolsillos compactados, ni
        el reloj del mercado: eso lo monta la telemetria, que
        corre DESPUES en otro proceso.

        Leer `cycle["state"]` -o incluso `result["state"]`-
        buscando `acquisition` devuelve vacio: cero candidatos,
        cero pujas y ni un error en el log. Encendido y mudo,
        que es la peor forma de estar apagado.

    NO CUESTA NI UNA PETICION

        El tablon y el retrato de la competencia se piden UNA
        vez por vuelta y quedan cacheados desde el 07/09.
        `load_rival_intelligence` y `board_del_ciclo` devuelven
        lo ya pedido; aqui no se abre ninguna conexion nueva.

    Nunca lanza. Devuelve la forma aunque falte todo.
    """

    publicado = {
        "acquisition": {},
        "exposure": {},
        "market_clock": {},
        "rival_intelligence": {},
        "solvency_clock": None,
        "operations_locked": False,
        "phase": None,

        # EL DINERO, PUBLICADO AQUI (12/09/2026)
        #
        #     `balance` y `speculation` SI vienen en
        #     `result["state"]` —esta funcion ya los usa para el
        #     reloj de solvencia— pero estaban solo dentro, y el
        #     carril se los buscaba por su cuenta en
        #     `cycle["state"]`, que no existe.
        #
        #     Se publican para que las dos rutas lean LOS MISMOS
        #     CAMPOS DEL MISMO SITIO. Un tercer camino a los
        #     mismos datos es un cuarto fallo esperando.
        "balance": None,
        "speculation": {},
    }

    try:
        from src.autopilot import (
            board_del_ciclo,
            load_rival_intelligence,
        )
        from src.analysis.acquisition_board import (
            build_acquisition_board,
        )
        from src.analysis.market_clock import build_market_clock
        from src.analysis.solvency_clock import (
            build_solvency_clock,
        )

        snapshot = (cycle or {}).get("snapshot") or {}

        estado = (
            (cycle or {}).get("result") or {}
        ).get("state") or {}

        especulacion = estado.get("speculation") or {}
        bolsillo = especulacion.get("budget") or {}
        fichajes = especulacion.get("acquisition_budget") or {}

        publicado["operations_locked"] = bool(
            estado.get("operations_locked")
        )
        publicado["phase"] = estado.get("phase")

        publicado["balance"] = estado.get("balance")

        publicado["speculation"] = especulacion

        publicado["exposure"] = {
            "available_budget": bolsillo.get("available_budget"),
            "cash_budget": bolsillo.get("cash_budget"),
        }

        publicado["market_clock"] = build_market_clock(snapshot)

        # EL RELOJ DE SOLVENCIA, EN SU VERSION ESTRICTA
        #
        #     La telemetria se lo calcula contando la venta de
        #     rescate que taparia la deuda. Aqui no hay orden de
        #     ventas montada, asi que se calcula sin ella.
        #
        #     La diferencia siempre cae del lado de NO pujar: si
        #     hay deuda y aqui no consta como tapada, no se puja.
        #     Que un dia se deje de pujar por prudencia es
        #     barato; lo caro es lo contrario.
        publicado["solvency_clock"] = build_solvency_clock(
            estado.get("balance"),
            estado.get("hours_to_deadline"),
            market_clock=publicado["market_clock"],

            # El cierre del calendario, del que salen las horas:
            # con el, el plazo se publica con su fecha.
            first_kickoff=(estado.get("deadline") or {}).get(
                "first_kickoff"
            ),
            real_deadline=(estado.get("deadline") or {}).get(
                "real_deadline"
            ),
        )

        inteligencia = load_rival_intelligence(snapshot)
        tablon = board_del_ciclo(snapshot)

        # `is_us` NO viene en el retrato crudo: lo pone la
        # telemetria al compactarlo. Sin el, "nuestra plantilla"
        # sale 0, las fichas libres salen enormes y la
        # barandilla de fichas deja de morder. Se marca aqui.
        yo = tablon.get("current_user_id") or inteligencia.get(
            "current_user_id"
        )

        publicado["rival_intelligence"] = {
            "managers": [
                {
                    "user_id": m.get("user_id"),
                    "roster_count": m.get("roster_count"),
                    "is_us": (
                        yo is not None
                        and str(m.get("user_id")) == str(yo)
                    ),
                }
                for m in (inteligencia.get("managers") or [])
                if isinstance(m, dict)
            ]
        }

        publicado["acquisition"] = build_acquisition_board(
            snapshot=snapshot,
            rival_intelligence=inteligencia,
            current_user_id=tablon.get("current_user_id"),
            available_budget=(
                bolsillo.get("available_budget") or None
            ),
            acquisition_budget=(
                (
                    fichajes.get("available_budget")
                    or fichajes.get("total_budget")
                )
                if fichajes.get("enabled")
                else None
            ),
        )

        return publicado

    except Exception:                               # noqa: BLE001
        return publicado


def _pujar_en_el_reset(cycle: dict | None) -> dict:
    """
    Las pujas de la ventana del reset, ejecutadas de verdad.

    LO QUE HACE Y LO QUE NO

        Puja por hasta `MAX_PUJAS_PRIMER_DIA` en los ultimos
        minutos antes del reset, y SOLO ahi. Cada puja al precio
        topado por la curva.

        No vende, no acepta ofertas y no toca el once.

    LAS PUERTAS ESTAN EN `plan_del_reset`, NO AQUI

        Esta funcion no decide: pregunta y ejecuta. Si algun dia
        hay que endurecer una condicion, se endurece en un sitio
        y esta no cambia.

    Nunca lanza: una subasta que revienta no puede tumbar el
    ciclo entero.
    """

    vacio = {
        "available": False,
        "execute": False,
        "bids": [],
        "sent": [],
        "failed": [],
        "reason": None,
    }

    try:
        from src.analysis.la_subasta import plan_desde_el_estado

        publicado = _estado_publicado(cycle)

        # QUIEN YA TIENE PUJA NUESTRA EN ESTA VENTANA, DEL LIBRO
        #
        #     Hay DOS disparos externos a cinco minutos y los dos
        #     caen dentro de la ventana. Sin esto, el segundo
        #     volveria a pujar por los mismos y comprometeria
        #     capacidad por duplicado.
        #
        #     Del libro y no del tablero: `has_live_bid` depende
        #     de que la foto haya llegado fresca; el libro se
        #     escribe en el mismo instante en que se puja.
        from datetime import datetime, timedelta, timezone

        from src.analysis.la_subasta import VENTANA_MINUTOS
        from src.intelligence.bid_outcome_ledger import (
            pujados_desde,
        )

        segundos = (
            (publicado.get("market_clock") or {}).get(
                "seconds_to_reset"
            )
        )

        try:
            abierta_hace = max(
                0, VENTANA_MINUTOS * 60 - int(segundos or 0)
            )
        except (TypeError, ValueError):
            abierta_hace = 0

        desde = (
            datetime.now(timezone.utc)
            - timedelta(seconds=abierta_hace)
        )

        ya_pujados = pujados_desde(desde)

        # SOLO PARA EL COLCHON (01/11/2026), y solo con su
        # interruptor: el plan sigue saliendo de la foto de la
        # vuelta. Si el motor viejo ya escribio en `run_cycle`, la
        # foto de `post_action` trae su puja; y lo que el libro
        # apunta desde que se abrio la ventana y la foto no trae
        # tambien cuenta. Apagado no se miran.
        despues = (
            cycle.get("post_action") if isinstance(cycle, dict) else None
        )

        plan = plan_desde_el_estado(
            publicado,
            (cycle or {}).get("snapshot"),
            en_vivo=True,
            ya_pujados=ya_pujados,
            foto_del_colchon=(
                despues.get("snapshot")
                if isinstance(despues, dict)
                else None
            ),
            pujas_desde=desde,
        )

        # LA ORDEN DEL GESTOR MANDA (29/09/2026): lo que dice
        # `no_pujar` no se puja, aunque el plan lo quiera.
        from src.actions.la_orden_del_gestor import vetados as _vetados

        _fuera = _vetados()
        if _fuera and plan.get("bids"):
            quitadas = [b for b in plan["bids"] if int(b.get("id") or 0) in _fuera]
            if quitadas:
                plan = {**plan, "bids": [b for b in plan["bids"] if b not in quitadas]}
                print(f"  La orden del gestor quita: {[b.get('name') for b in quitadas]}")

        if ya_pujados:
            print(
                f"  Ya hay {len(ya_pujados)} puja(s) nuestras en "
                f"esta ventana, del libro: no se repiten."
            )

        print()
        print("=" * 100)
        print("LA SUBASTA DEL RESET")
        print("=" * 100)
        print(f"  {plan['reason']}")

        # `_euros` y no `.replace(",", ".")` sobre la linea
        # entera: eso se come las comas del nombre.
        from src.analysis.la_subasta import _euros

        for puja in plan["bids"]:
            print(
                f"    {str(puja.get('name'))[:22]:<22}"
                f"{_euros(puja.get('bid')):>12}"
                f"   se lo lleva "
                f"{100 * (puja.get('win_odds') or 0):.0f} %"
            )

        if not plan.get("execute"):
            # Sin pujar (SIN_COLCHON y demas), lo que el colchon conto
            # sin estar en la foto de la vuelta (`sin_foto`,
            # `de_otra_foto`) existe igual: tambien se reserva, y las
            # del plan no (no se mandaron). Apagado no hace nada y la
            # salida es la de siempre (el revisor, 01/11).
            bloque = _reservar_lo_pujado(cycle, plan, None)
            return {**vacio, "available": True, **plan,
                    **_con_el_bloque(bloque)}

        enviadas = []
        fallidas = []
        # Lo que contesto cada una, para el estado de la vuelta (solo
        # lo usa el colchon puesto; apagado no sale de aqui).
        respuestas = []

        from src.biwenger.write_client import (
            BiwengerWriteClient,
        )

        escritor = BiwengerWriteClient()

        for puja in plan["bids"]:

            try:
                resultado = escritor.place_bid(
                    player_id=int(puja["id"]),
                    amount=int(puja["bid"]),
                    seller_user_id=puja.get("seller_id"),
                    execute=True,
                )

                respuestas.append((puja, resultado, None))

                enviadas.append(
                    {
                        "id": puja["id"],
                        "name": puja.get("name"),
                        "amount": puja["bid"],
                        "market_price": puja.get("market_price"),
                        "win_odds": puja.get("win_odds"),
                        "seller_id": puja.get("seller_id"),
                        "rate_percent_per_day": puja.get(
                            "rate_percent_per_day"
                        ),
                        "sent": bool(resultado.get("sent")),
                    }
                )

            except Exception as error:              # noqa: BLE001
                respuestas.append(
                    (puja, None, f"{type(error).__name__}: {error}")
                )
                fallidas.append(
                    {
                        "id": puja.get("id"),
                        "name": puja.get("name"),
                        "error": (
                            f"{type(error).__name__}: {error}"
                        ),
                    }
                )

        print()
        print(
            f"  ENVIADAS {len(enviadas)}  ·  FALLIDAS "
            f"{len(fallidas)}"
        )

        # AL LIBRO DE PUJAS, que hoy tiene UN registro. Sin esto
        # no se podria medir nunca si esto funciona.
        _anotar_en_el_libro(enviadas)

        # UN SOLO COLCHON EN LA VUELTA (01/11/2026): con el colchon
        # puesto, la orden, los chollos y la ronda, que pujan
        # despues con `cycle["snapshot"]`, ven lo que la cesta acaba
        # de pujar; y los pasos de despues (otros procesos), por el
        # bloque `subasta` del estado (02/11/2026). Apagado no hace
        # nada y la salida es la de siempre.
        bloque = _reservar_lo_pujado(cycle, plan, respuestas)

        return {
            **plan,
            "available": True,
            "sent": enviadas,
            "failed": fallidas,
            **_con_el_bloque(bloque),
        }

    except Exception as error:                      # noqa: BLE001
        return {
            **vacio,
            "reason": (
                f"La subasta no pudo correr: "
                f"{type(error).__name__}: {error}"
            ),
        }


def _reservar_lo_pujado(
    cycle: dict | None,
    plan: dict | None,
    respuestas: list | None = None,
) -> dict | None:
    """
    Con `BORDALAS_LA_SUBASTA_EN_EL_COLCHON` (preguntado a
    `la_subasta._en_el_colchon`, el unico que lo lee), cambia
    `cycle["snapshot"]` por la misma foto con lo que la cesta
    pujo, y lo que el colchon conto sin estar en ella, como pujas
    vivas nuestras (`la_subasta_en_el_colchon.con_lo_pujado`), y
    devuelve el bloque `subasta` del estado de la vuelta
    (`el_bloque_de_la_vuelta`). Apagado devuelve None y no toca
    nada.

        respuestas  [(puja, resultado, error)] de lo mandado; None
                    si no se mando nada (la salida sin ejecutar):
                    entonces de las del plan no se reserva ninguna,
                    solo lo que el colchon conto sin estar en la foto
                    (`sin_foto`, `de_otra_foto`).

    Lo que se reserva es `la_subasta_en_el_colchon.la_reserva`, la
    misma cuenta que el bloque: no la que Biwenger rechazo sin duda
    (un 4xx), y lo de `sin_foto` como puja viva pero sin bajar
    `maximumBid` (los revisores, 02/11).

    POR QUE (el revisor, 01/11/2026)

        La orden, los chollos y la ronda pujan DESPUES en la
        misma vuelta, y cada uno saca su colchon de esa foto. Sin
        esto, ninguno ve la cesta y cada uno vuelve a gastar el
        colchon entero: cesta 1.152.876 y ronda 1.010.000 sobre un
        colchon de 1.179.775. Y la mejora del once y la rotacion
        (que pujan) y el cierre y el parte (en sus cuentas) son
        OTROS procesos que leen la foto del disco, de antes de la
        cesta: lo ven por el bloque (02/11/2026).

    Es lo que traeria una foto nueva, sin pedirla. La foto vieja
    no se toca: se cambia la que cuelga de `cycle`. Lo que se
    intento pujar cuenta aunque no se sepa si entro. Nunca lanza.
    """

    try:
        from src.analysis.la_subasta import _en_el_colchon

        if not _en_el_colchon():
            return None

        from src.analysis.la_subasta import _euros
        from src.analysis.la_subasta_en_el_colchon import (
            con_lo_pujado,
            el_bloque_de_la_vuelta,
            la_reserva,
        )

        plan = plan if isinstance(plan, dict) else {}
        reserva = la_reserva(plan, respuestas)
        pujas = reserva["pujas"]
        bloque = el_bloque_de_la_vuelta(plan, respuestas)

        if (
            pujas
            and isinstance(cycle, dict)
            and isinstance(cycle.get("snapshot"), dict)
        ):
            cycle["snapshot"] = con_lo_pujado(
                cycle["snapshot"], pujas, reserva["sin_tope"]
            )

            print(
                f"  Reservado en la foto de la vuelta: {len(pujas)} "
                f"puja(s), {_euros(sum(i for _, i in pujas))} EUR (la "
                f"orden, los chollos y la ronda lo ven; la mejora y el "
                f"cierre lo cuentan por el estado de la vuelta)."
            )

        return bloque

    except Exception:                               # noqa: BLE001
        return None


def _con_el_bloque(bloque) -> dict:
    """`{"bloque_de_la_vuelta": bloque}` si hay bloque (solo con el
    colchon puesto); si no, {}: apagado, la salida de siempre."""

    return (
        {"bloque_de_la_vuelta": bloque}
        if isinstance(bloque, dict)
        else {}
    )


def _el_bloque_de_la_subasta(subasta) -> dict:
    """
    `{"subasta": bloque}` para el estado de la vuelta, si la cesta
    lo dejo (solo con `BORDALAS_LA_SUBASTA_EN_EL_COLCHON`); si no,
    {}: apagado, el estado de siempre, byte a byte. Va antes de
    `carril` y del resto: la cesta es lo primero que escribe en la
    vuelta, y quien lee los bloques en orden (el cierre) ve despues
    lo que la revision o la orden retiren. Nunca lanza.
    """

    try:
        bloque = (
            subasta.get("bloque_de_la_vuelta")
            if isinstance(subasta, dict)
            else None
        )
        return {"subasta": bloque} if isinstance(bloque, dict) else {}
    except Exception:                               # noqa: BLE001
        return {}


# ============================================================
# LA HUCHA (02/11/2026, `src/analysis/la_hucha.py`)
# ============================================================
#
#     Con `BORDALAS_LA_HUCHA` puesto, la vuelta lleva la cuenta de la
#     hucha: se saca de la foto mas fresca de `run_cycle` (la de
#     `post_action` si el motor viejo ya escribio; si no, la de la
#     vuelta), ANTES de la cesta, y cada motor que puja despues (el
#     carril, la orden, los chollos y la ronda) la recibe con lo que
#     los de delante ya pujaron encima: la cesta, el BUY V10, el carril,
#     la orden y los chollos. Es lo que daria una foto nueva sin
#     pedirla: nadie gasta dos veces lo mismo libre. El estado de la
#     vuelta lleva el bloque `hucha` para el panel.
#
#     Apagada: `_la_hucha_de_la_vuelta` es None, a nadie se le pasa
#     nada, no hay bloque y la vuelta es la de siempre, byte a byte.

def _la_foto_de_la_hucha(cycle) -> dict | None:
    """La foto mas fresca de `run_cycle`. Nunca lanza."""

    try:
        c = cycle if isinstance(cycle, dict) else {}
        post = c.get("post_action")
        post = post if isinstance(post, dict) else {}
        foto = post.get("snapshot")
        return foto if isinstance(foto, dict) else c.get("snapshot")
    except Exception:                               # noqa: BLE001
        return None


def _la_hucha_de_la_vuelta(cycle) -> dict | None:
    """None apagada; encendida, la hucha de la foto mas fresca.
    Nunca lanza."""

    try:
        from src.analysis import la_hucha

        if not la_hucha.activa():
            return None

        return la_hucha.de_la_snapshot(_la_foto_de_la_hucha(cycle))
    except Exception:                               # noqa: BLE001
        return None


def _con_la_hucha(hucha) -> dict:
    """El argumento `hucha` para los que pujan, solo si esta activa
    (encendida y vigente); si no, {} y a nadie se le pasa nada."""

    try:
        from src.analysis import la_hucha

        return {"hucha": hucha} if la_hucha.esta_activa(hucha) else {}
    except Exception:                               # noqa: BLE001
        return {}


def _mas_lo_pujado(hucha, importe):
    """La hucha con lo que acaba de pujar un motor. Apagada, None."""

    if hucha is None:
        return None

    try:
        from src.analysis import la_hucha

        return la_hucha.mas_lo_pujado(hucha, importe)
    except Exception:                               # noqa: BLE001
        return hucha


def _lo_pujado_por_la_cesta(subasta) -> int:
    """Lo que la cesta mando en esta vuelta. Nunca lanza."""

    try:
        return sum(
            int(e.get("amount") or 0)
            for e in (subasta or {}).get("sent") or []
            if isinstance(e, dict) and e.get("sent")
        )
    except Exception:                               # noqa: BLE001
        return 0


def _lo_de_la_cesta_para_el_buy(subasta) -> dict:
    """V10 CUENTA LO PUJADO (`src/analysis/v10_cuenta_lo_pujado.py`): las
    pujas que la cesta mando en esta vuelta, para la caja del BUY
    (`pujas_de_la_vuelta`). Apagado, o sin nada enviado, {} (la llamada
    de siempre). Si la pieza no se pudiera importar, {}. Nunca lanza."""

    try:
        from src.analysis.v10_cuenta_lo_pujado import lo_de_la_cesta

        salida = lo_de_la_cesta(subasta)
        return salida if isinstance(salida, dict) else {}
    except Exception:                               # noqa: BLE001
        return {}


def _el_bloque_de_la_hucha(hucha, cycle) -> dict:
    """`{"hucha": ...}` encendida (con el mercado del Computer de la
    foto, para saber si su jugador esta hoy); apagada, {}. Nunca lanza."""

    if hucha is None:
        return {}

    try:
        from src.actions.la_orden_del_gestor import _pid, leer_la_foto
        from src.analysis import la_hucha

        foto = _la_foto_de_la_hucha(cycle) or {}
        yo = _pid((foto.get("league") or {}).get("user"))
        mercado = leer_la_foto(foto, yo).get("mercado") if foto else None

        return la_hucha.el_bloque(hucha, mercado)
    except Exception:                               # noqa: BLE001
        return {}


def _anotar_en_el_libro(enviadas: list | None) -> None:
    """
    Cada puja enviada, al libro. Nunca lanza.

    Es lo que permitira decir dentro de una semana si el modo
    cartera gana dinero o no.
    """

    if not enviadas:
        return

    try:
        from src.intelligence.bid_outcome_ledger import (
            record_bid,
        )

        for puja in enviadas:
            try:
                record_bid(
                    player_id=int(puja.get("id")),
                    amount=int(puja.get("amount")),
                    player_name=puja.get("name"),
                    market_price=puja.get("market_price"),
                    recommended_bid=puja.get("amount"),
                    win_probability=puja.get("win_odds"),
                    intent="SPECULATION",

                    # De donde salio esta puja. Sin esto, dentro
                    # de una semana no se podria separar lo que
                    # gano el modo cartera de lo que gano el
                    # camino de siempre.
                    target_source="SUBASTA_CARTERA",

                    seller_user_id=puja.get("seller_id"),
                    market_rate_percent_per_day=puja.get(
                        "rate_percent_per_day"
                    ),
                )

            except Exception:                       # noqa: BLE001
                continue

    except Exception:                               # noqa: BLE001
        pass


# EL INTERRUPTOR DE LA RENOVACION
#
#     ENCENDIDO el 10/09/2026, despues de dispararla a mano con
#     el dueno delante: trece listados renovados, trece ofertas
#     intactas, y los dos unicos fallos -HTTP 400- explicados y
#     arreglados (se pedia por debajo del precio de mercado).
#
#     Se apago un dia entero a proposito. Ya no hay razon:
#     renovar no mueve dinero, no ocupa fichas, no mata la
#     oferta viva y no puede vender -camino aparte y guardia-.
#
#     Con False vuelve a calcular y no escribir.
RENOVACION_EN_VIVO = True


# EL INTERRUPTOR DEL ESCAPARATE
#
#     ENCENDIDO el 13/09/2026, con autorizacion expresa del
#     dueno. Antes de hoy `publicar()` existia y no lo llamaba
#     nadie: Trent llevaba medio dia comprado para revender y
#     parado en el banquillo.
#
#     LO QUE HACE Y LO QUE NO
#
#         publica  un viaje del carril que no esta en venta
#         no toca  nada que el libro no marque RENDIJA
#         no toca  a un titular, ni aunque el libro lo marque
#         no vende nada: listar no es vender, y quien juzga las
#                  ofertas sigue siendo `que_cobrar`
#
#     Se apaga sin desplegar con `ESCAPARATE_APAGADO=1`, igual
#     que las otras rutas: el dia que haya que pararlo no se
#     puede depender de un commit.
ESCAPARATE_EN_VIVO = True

ESCAPARATE_APAGADO_ENV = "ESCAPARATE_APAGADO"


def _escaparate_en_vivo() -> bool:
    """¿Publica de verdad? Nunca lanza."""

    try:
        import os

        apagado = str(
            os.getenv(ESCAPARATE_APAGADO_ENV, "0")
        ).strip().lower() in ("1", "true", "si", "yes")

        return bool(ESCAPARATE_EN_VIVO) and not apagado

    except Exception:                               # noqa: BLE001
        # Si no se sabe, NO se escribe.
        return False


# SIN COMPRA V10 (05/12/2026, hito 4 «menos escritores»)
#
#     Puesto, V10 deja de escribir por su cuenta en dos sitios:
#
#         BUY_V10       el BUY se calcula en SOMBRA
#                       (`execute_live=False`): el libro de posiciones
#                       se sigue reconciliando y el panel ve el BUY,
#                       pero no se envia ninguna puja.
#         EXIT_LISTING  la salida de V10.6 no publica a nadie.
#
#     LO QUE SIGUE IGUAL, A PROPOSITO
#
#         CANCEL_COUNTER  es una GUARDIA, no una compra: retira una
#                         contraoferta nuestra viva sobre un NEVER_SELL
#                         (si el rival la acepta, se va el jugador). Va
#                         primera y no mira este interruptor.
#         RAISE_COUNTER   subir una contraoferta (V10.7) tampoco lo mira:
#                         no es compra ni publicacion; si se quiere fuera,
#                         con su propio interruptor.
#         V10.6 y V10.7   se siguen calculando (`sync_position_manager`,
#                         `sync_counter_repricing`): de ahi sale el
#                         candidato de CANCEL_COUNTER.
#
#     Quitado o vacio: todo como siempre, la misma llamada y el mismo
#     estado (el bloque `sin_compra_v10` solo esta puesto).
SIN_COMPRA_V10_ENV = "BORDALAS_SIN_COMPRA_V10"


def _sin_compra_v10() -> bool:
    """¿Esta puesto `BORDALAS_SIN_COMPRA_V10`? Nunca lanza."""

    try:
        return str(
            os.environ.get(SIN_COMPRA_V10_ENV, "")
        ).strip().lower() in {"1", "true", "si", "yes"}

    except Exception:                               # noqa: BLE001
        # Si no se sabe, lo de siempre.
        return False


def _correr_el_carril(cycle: dict, accion_principal, hucha=None):
    """
    El carril de la rendija. Nunca lanza: si algo falla, el ciclo
    sigue y el motivo queda escrito.

    SINTOMA (12/09/2026, foto de las 14:22)

        Dos dias encendido, llamado y con dinero, y VIAJES
        COMPLETADOS en 0. No era ninguna de las cinco puertas: le
        llegaba la lista de candidatos VACIA.

        La misma foto, el mismo segundo:

            la pantalla   Trent 2.760.000 +2,67 %, Ruben Garcia
                          2.680.000 +1,57 %, y tres que pasan el
                          tope
            el ejecutor   "0 llegan al suelo, 0 fuera. No habia
                          candidatos que mirar."

        Dos listas distintas, y la del ejecutor vacia.

    CAUSA — Y ESTABA ESCRITA OCHENTA LINEAS MAS ARRIBA

        Esto hacia `cycle["state"]`, y `run_cycle` NO devuelve
        eso: devuelve {snapshot, result, execution, post_action}.
        El docstring de `_estado_publicado` lo dice literalmente
        —"leer `cycle["state"]` buscando `acquisition` devuelve
        vacio: cero candidatos, cero pujas y ni un error en el
        log"— y esta funcion se caia justo en ese agujero. La
        nota que avisaba y el codigo que se estrellaba convivian
        en el mismo fichero.

        No se caia solo `objetivos`. Se caia TODO lo que sale de
        ahi: `caja` None, `comprometido` None, `presupuesto`
        None, y la curva cayendo a su defecto `[[1.0, 0]]`, o sea
        una prima de puja del 0,00 %.

    LA PRUEBA CRUZADA

        `la_subasta` SI compro esta mañana —Fortuño y Diego
        Conde, adjudicados a las 07:00— y `_pujar_en_el_reset` es
        la unica funcion del fichero que llamaba a
        `_estado_publicado`. La que come del plato lleno actua;
        la que come del vacio no. No eran dos teorias
        compitiendo: una nunca se sento a la mesa.

    CONSECUENCIA

        UN SOLO SITIO decide que es "el tablero de esta vuelta".
        Las dos rutas leen de ahi, y los mismos campos.

    LA HUCHA (02/11/2026): con la hucha de la vuelta activa (`hucha`,
    con lo pujado antes encima), el carril solo gasta lo libre
    (`hucha_libre`). Sin ella, lo de siempre.

    SIN CARRIL (05/12/2026, hito 4): con `BORDALAS_SIN_CARRIL` puesto
    no se llama a `correr`: ni pujas RENDIJA ni libros del carril. Se
    devuelve la misma forma, con `ran_at` (la vuelta paso por aqui),
    `apagado: True` y el motivo. `RENDIJA_APAGADA` no sirve para esto:
    solo cambia el texto del permiso (ver `la_rendija.sin_carril`).
    Quitado, como siempre.
    """

    try:
        from src.analysis.la_rendija import SIN_CARRIL_ENV, sin_carril

        if sin_carril():
            return {
                "ran_at": datetime.now(timezone.utc).isoformat(),
                "available": True,
                "executed": False,
                "apagado": True,
                "bids": [],
                "failed": [],
                "blocked_by": "SIN_CARRIL",
                "reason": (
                    f"Carril apagado con {SIN_CARRIL_ENV}: no corre ni "
                    f"puja (RENDIJA). Las pujas ya puestas y los viajes "
                    f"abiertos no se tocan."
                ),
            }

    except Exception:                               # noqa: BLE001
        # Si no se sabe, lo de siempre: el carril corre.
        pass

    try:
        from src.actions.carril_executor import correr

        con_la_hucha = {}

        if hucha is not None:
            from src.analysis import la_hucha

            if la_hucha.esta_activa(hucha):
                con_la_hucha["hucha_libre"] = la_hucha.lo_libre(hucha)

        # EL MISMO PLATO QUE `_pujar_en_el_reset`. No se arma
        # aqui nada por cuenta propia.
        publicado = _estado_publicado(cycle)

        tablero = publicado.get("acquisition") or {}

        especulacion = publicado.get("speculation") or {}

        from src.analysis.market_rate_gate import (
            build_market_rates,
        )

        # LA PRIMA DE PUJA, de la curva calibrada en vivo. No se
        # escribe: sale del modelo de puja de los rivales.
        curva = (
            (tablero.get("premium_model") or {}).get("curve")
            or [[1.0, 0]]
        )

        return correr(
            accion_principal=accion_principal,
            cierres=_cierres_de_viajes(),
            objetivos=tablero.get("targets") or [],
            rates=build_market_rates(),
            prima_de_puja=(float(curva[0][0]) - 1.0) * 100.0,
            curva=float(curva[0][0]),

            # EL CARRIL TIENE BOLSILLO PROPIO (12/09/2026).
            #
            #     Su tope son 3.000.000 en euros, acotado por la
            #     caja LIBRE. `presupuesto` se sigue pasando
            #     porque otras cuentas lo miran, pero ya no
            #     decide el tope.
            caja=publicado.get("balance"),

            # Lo ya apartado en pujas vivas NO es caja. El motor
            # de especular ya descuenta lo del carril de lo suyo;
            # esto es el mismo descuento en el otro sentido.
            comprometido=(
                (especulacion.get("bid_exposure") or {}).get(
                    "committed_total"
                )
            ),
            presupuesto=(
                (tablero.get("budgets") or {}).get(
                    "speculation"
                )
            ),
            disparo=_disparo_de_este_ciclo(),

            # LO QUE YA TENEMOS PUESTO (19/09/2026)
            #
            #     Es el MISMO `bid_exposure` que ya se usa dos
            #     lineas arriba para `comprometido`. De ahi sale
            #     si ya hay una puja viva por este jugador —y de
            #     no mirarlo salieron 16 escrituras reales contra
            #     Biwenger para 4 operaciones distintas.
            speculation=especulacion,
            **con_la_hucha,
        )

    except Exception as error:                      # noqa: BLE001
        return {
            "available": False,
            "executed": False,
            "reason": (
                f"El carril no se pudo correr: "
                f"{type(error).__name__}: {error}"
            ),
        }


def _titulares_del_once(cycle) -> list:
    """
    Los ids del once titular. Lista vacia si no se sabe.

    De `user_lineup.data.lineup.players`, que es lo que Biwenger
    publica como alineacion puesta. Vacia significa NO SE SABE, y
    quien la recibe se abstiene — nunca "no hay titulares".
    """

    try:
        alineacion = (
            (
                ((cycle or {}).get("snapshot") or {}).get(
                    "user_lineup"
                )
                or {}
            ).get("data")
            or {}
        ).get("lineup") or {}

        return [
            int(jugador.get("id"))
            for jugador in (alineacion.get("players") or [])
            if isinstance(jugador, dict) and jugador.get("id")
        ]

    except Exception:                               # noqa: BLE001
        return []


def _llenar_el_escaparate(cycle, accion_principal):
    """
    Publica el viaje del carril que se compro y no esta en venta.

    SINTOMA (13/09/2026)

        Trent comprado el 12 para revender, ganado en el reset de
        las 07:00, y a mediodia seguia en el banquillo SIN
        PUBLICAR. Los otros cinco suplentes si estaban.

        `publicar()` y `que_publicar()` existian y NO LOS LLAMABA
        NADIE. Tercera vez del mismo patron —el carril, el plato
        vacio, y esto—: la pieza montada y sin enchufar.

        Un viaje comprado y fuera del escaparate es medio viaje:
        se ha pagado la compra y no se ha puesto a la venta, asi
        que no llega ninguna oferta y la plusvalia no existe.

    LAS CONDICIONES, QUE SON DURAS

        solo viajes del carril   lo que el libro marca RENDIJA;
                                 lo demas no se toca
        nunca un titular         ni aunque el libro lo marque
        zona de silencio         por la misma puerta que la
                                 renovacion
        una por vuelta
        idempotente              contra LA FOTO, no la memoria
        el precio                de la regla de salida que ya
                                 existe

    Nunca lanza: si algo falla el ciclo sigue y el motivo queda
    escrito.
    """

    salida = {
        "available": False,
        "executed": False,
        "listed": [],
        "failed": [],
        "reason": None,
    }

    try:
        import os

        from datetime import datetime, timezone

        from src.actions.escaparate_executor import (
            publicar,
            que_publicar,
        )
        from src.analysis.libro_de_viajes import abiertos
        from src.analysis.zona_de_silencio import (
            permite_escribir,
        )
        from src.telemetry.dashboard_state import (
            compact_listings,
        )

        estado = (
            (cycle or {}).get("result") or {}
        ).get("state") or {}

        plantilla = (
            (cycle or {}).get("snapshot") or {}
        ).get("my_team") or []

        # LA ZONA DE SILENCIO, PRIMERO. Por la misma puerta que
        # la renovacion: la hora decide, no quien llama.
        silencio = permite_escribir(
            datetime.now(timezone.utc),
            os.environ.get("GITHUB_EVENT_NAME"),
        )

        if not silencio.get("allowed"):
            return {
                **salida,
                "available": True,
                "reason": (
                    f"No se publica: {silencio.get('reason')}"
                ),
            }

        # SOLO VIAJES DEL CARRIL. Del libro, y los de coste
        # desconocido tambien: publicar no depende del coste.
        libro = abiertos(plantilla=plantilla)

        viajes = [
            v
            for v in (
                (libro.get("viajes") or [])
                + (libro.get("sin_coste") or [])
            )
            if str(v.get("via") or "").upper() == "RENDIJA"
        ]

        if not viajes:
            return {
                **salida,
                "available": True,
                "reason": (
                    "Ningun viaje del carril abierto y sin "
                    "publicar."
                ),
            }

        plan = que_publicar(
            ganadas=viajes,
            plantilla=plantilla,
            # CONTRA LA FOTO, no contra la memoria: lo que
            # Biwenger dice que esta publicado AHORA.
            ya_listados=(compact_listings(estado) or {}).get(
                "rows"
            )
            or [],

            # Y SI NO SE PUDO MIRAR, QUE NO PUBLIQUE (19/09/2026)
            #
            #     `rows: []` valia por "no hay nada publicado" y
            #     por "no pude leerlo". La segunda es la que
            #     publico a Trent dieciseis veces.
            lo_publicado_se_sabe=bool(
                (compact_listings(estado) or {}).get("available")
            ),
            titulares=_titulares_del_once(cycle),
        )

        if not plan.get("publicar"):
            return {
                **salida,
                "available": True,
                "reason": plan.get("reason"),
                "plan": plan,
            }

        hecho = publicar(
            plan["publicar"],
            en_vivo=_escaparate_en_vivo(),
        )

        return {
            **hecho,
            "plan": plan,
            "silencio": silencio,
        }

    except Exception as error:                      # noqa: BLE001
        return {
            **salida,
            "reason": (
                f"El escaparate no se pudo llenar: "
                f"{type(error).__name__}: {error}"
            ),
        }


def _cierres_de_viajes():
    """Los viajes ya cerrados. Sin ellos no se sabe el cupo."""

    try:
        import json
        from pathlib import Path

        libro = (
            Path("data") / "trading" / "libro_de_salidas.jsonl"
        )

        if not libro.exists():
            return []

        return [
            json.loads(linea)
            for linea in libro.read_text(
                encoding="utf-8"
            ).splitlines()
            if linea.strip()
        ]

    except Exception:                               # noqa: BLE001
        return []


def _disparo_de_este_ciclo():
    """
    Que ha disparado esta vuelta: el cron o algo deliberado.

    Importa porque los disparos de las 04:45 y 04:50 caen DENTRO
    de la zona de silencio A PROPOSITO, y la zona los salva si
    se le dice que son deliberados. Sin esto, el carril se
    bloqueaba justo en la ventana del reset.
    """

    try:
        import os

        return os.getenv("GITHUB_EVENT_NAME") or "schedule"

    except Exception:                               # noqa: BLE001
        return "schedule"


def _renovar_en_la_ventana(cycle: dict | None) -> dict:
    """
    Renovar los listados que no llegan vivos a la proxima
    ventana.

    QUE ES RENOVAR: volver a listar al mismo precio. Biwenger
    mata la oferta viva y publica una nueva en el reset -entre
    las 07:03 y las 07:09, medido sobre siete dias-.

    NO VENDE. El camino esta aislado en `renovar_executor`, que
    solo sabe llamar a `list_player_for_sale`, y hay guardia.

    Nunca lanza: una renovacion que revienta no puede tumbar el
    ciclo.
    """

    vacio = {
        "available": False,
        "execute": False,
        "renewals": [],
        "sent": [],
        "reason": None,
    }

    try:
        import os

        from datetime import datetime, timezone

        from src.analysis.renovar_ofertas import (
            filas_desde_lo_publicado,
            que_renovar,
        )
        from src.analysis.zona_de_silencio import permite_escribir
        from src.actions.renovar_executor import renovar
        from src.telemetry.dashboard_state import (
            compact_listings,
        )

        estado = (
            (cycle or {}).get("result") or {}
        ).get("state") or {}

        # LA ZONA DE SILENCIO, PRIMERO.
        #
        #     Entre las 05:00 y las 07:00 de Madrid no se
        #     escribe, salvo que la vuelta la haya disparado
        #     alguien a proposito. La hora se calcula en Madrid
        #     con su horario de verano, no en UTC.
        silencio = permite_escribir(
            datetime.now(timezone.utc),
            os.environ.get("GITHUB_EVENT_NAME"),
        )

        filas = filas_desde_lo_publicado(
            compact_listings(estado),
            estado.get("offers"),
            {"players": (cycle or {}).get("snapshot", {}).get("my_team")},
        )

        segundos = (estado.get("market_clock") or {}).get(
            "seconds_to_reset"
        )

        # DEL LIBRO, NO DE LA FOTO. Ver `renovados_en_esta_ventana`.
        from src.actions.renovar_executor import (
            renovados_en_esta_ventana,
        )

        ya_renovados = renovados_en_esta_ventana(segundos)

        plan = que_renovar(
            filas,
            segundos,
            puede_escribir=bool(silencio.get("allowed")),
            ya_renovados=ya_renovados,
        )

        print()
        print("=" * 100)
        print("LA RENOVACION DE LA VENTANA")
        print("=" * 100)
        print(f"  {silencio.get('reason')}")
        print(f"  {plan.get('reason')}")

        for fila in (plan.get("renewals") or []):
            print(
                f"    RENUEVA {str(fila.get('name'))[:20]:<21}"
                f"  caduca en "
                f"{fila.get('listing_hours_to_expiry')} h"
            )

        for fila in (plan.get("at_risk") or []):
            print(
                f"    EN RIESGO {str(fila.get('name'))[:18]:<19}"
                f"  {fila.get('reason')}"
            )

        # LA ENTRADA EN LA VENTANA, AL LIBRO
        #
        #     Se apunta aunque no haya trabajo: "entre y no habia
        #     nada" es informacion, y muy distinta de "no entre".
        #     Es lo que permite que la pantalla anuncie la
        #     ausencia en vez de callarla.
        # SOLO SI LA VENTANA ESTA ABIERTA DE VERDAD.
        #
        #     Aqui ponia `blocked_by != "FUERA_DE_VENTANA"`, y
        #     esa condicion se quedo sin sentido en cuanto se
        #     quito la puerta de la ventana de `que_renovar`:
        #     `blocked_by` ya no vale nunca FUERA_DE_VENTANA, asi
        #     que apuntaba una entrada EN CADA VUELTA.
        #
        #     Con el libro lleno de entradas falsas, la alarma de
        #     "24 h sin entrar" no habria saltado jamas. Es
        #     exactamente el fallo que ese panel existe para
        #     evitar, cometido al construirlo.
        #
        #     Se pregunta a la ventana, que es quien lo sabe.
        from src.analysis.la_subasta import ventana_abierta

        if ventana_abierta(segundos).get("abierta"):

            from src.intelligence.libro_de_la_ventana import (
                apuntar_ventana,
            )

            apuntar_ventana(
                seconds_to_reset=segundos,
                bids=len(
                    (globals().get("_ultima_subasta") or {}).get(
                        "bids"
                    )
                    or []
                ),
                renewals=len(plan.get("renewals") or []),
                trigger=os.environ.get("GITHUB_EVENT_NAME"),
                executed=bool(plan.get("execute")),
            )

        if not plan.get("execute"):
            return {**vacio, "available": True, **plan}

        resultado = renovar(
            plan["renewals"],
            en_vivo=RENOVACION_EN_VIVO,
        )

        print(f"  {resultado.get('reason')}")

        return {
            **plan,
            "available": True,
            "sent": resultado.get("sent") or [],
            "failed": resultado.get("failed") or [],
            "live": RENOVACION_EN_VIVO,
        }

    except Exception as error:                      # noqa: BLE001
        return {
            **vacio,
            "reason": (
                f"La renovacion no pudo correr: "
                f"{type(error).__name__}: {error}"
            ),
        }


def _abrir_la_caja_de_la_vuelta(cycle) -> dict:
    """
    La caja de la vuelta (`src/analysis/la_caja_de_la_vuelta.py`), junto
    al estado de V10 (`STATUS_PATH`). Solo con
    `BORDALAS_LA_CAJA_DE_LA_VUELTA`. Lo normal es que `run_cycle` ya la
    haya abierto antes de escribir: entonces es la misma vuelta y, si tiene
    apuntes, se queda su foto con ellos; sin apuntes se pone la de
    `run_cycle` (se apunta la reapertura). Si alli no se pudo, se abre aqui
    con la foto de `run_cycle` (la de despues si el motor viejo escribio).

    NO IMPRIME NADA, ni encendida: la pantalla de la vuelta tiene huella en
    la verja (`test_la_subasta_en_el_colchon_v1`) y una linea mas la pondria
    en rojo al encender esto. Lo que dice la caja esta en su fichero y en
    `libro_de_la_caja.jsonl`. Nunca lanza.
    """
    try:
        from src.analysis.la_caja_de_la_vuelta import abrir_desde_el_ciclo

        return abrir_desde_el_ciclo(cycle, carpeta=Path(STATUS_PATH).parent)
    except Exception as error:                      # noqa: BLE001
        return {"activa": None, "motivo": f"ERROR: {type(error).__name__}"}


def _el_refresco_de_ff_de_la_vuelta(cycle) -> dict:
    """QUE SE VEA SI FF FALLA (V7): `{"starter_refresh": ...}` con el de
    `run_cycle`; sin el, {}. Nunca lanza."""
    try:
        valor = (cycle or {}).get("starter_refresh")
        return {"starter_refresh": valor} if isinstance(valor, dict) else {}
    except Exception:                               # noqa: BLE001
        return {}


def run_full_autonomous_cycle() -> dict:
    print("\n" + "=" * 100)
    print("BORDALAS IA - V10.13.1 FULL AUTONOMOUS LIVE")
    print("=" * 100)

    # 1) Existing production engine first.
    cycle = run_cycle(
        live=True,
        competitive_live=True,
    )

    # LA CAJA DE LA VUELTA (05/12/2026, hito 6, EN SOMBRA): con
    # `BORDALAS_LA_CAJA_DE_LA_VUELTA`, `run_cycle` ya abrio el libro de caja
    # de esta vuelta antes de escribir; aqui se vuelve a abrir (con apuntes
    # se queda la foto primera; sin ellos, la de despues) o, si alli no se
    # pudo, se abre con la foto de despues. Solo apunta: no decide nada.
    # Apagada no lee ni escribe nada. Nunca lanza.
    _abrir_la_caja_de_la_vuelta(cycle)

    # LA HUCHA (02/11/2026): apagada, None y nada cambia.
    hucha = _la_hucha_de_la_vuelta(cycle)

    execution_source, cycle_execution = _cycle_write_execution(cycle)
    write_used = _write_used(cycle)
    action_taken = (
        cycle_execution.get("action")
        if cycle_execution
        else None
    )
    action_result = cycle_execution
    v10_verification = {
        "attempted": False,
        "success": None,
        "snapshot_file": None,
        "error": None,
    }

    # ==========================================================
    # 1-bis) LA SUBASTA DEL RESET (09/09/2026)
    # ==========================================================
    #
    #     Va ANTES de la puerta de "una escritura por ciclo",
    #     porque en la ventana del reset la regla es otra: se
    #     puja por varios a la vez, que es todo el punto.
    #
    #     Fuera de la ventana ni se entera: `plan_del_reset`
    #     devuelve `execute: False` y esto no toca nada.
    #
    #     Y no consume `write_used`: una puja no es una compra.
    #     El balance no se mueve hasta el reset, asi que el resto
    #     del ciclo puede seguir haciendo su unica accion.
    subasta = _pujar_en_el_reset(cycle)
    hucha = _mas_lo_pujado(hucha, _lo_pujado_por_la_cesta(subasta))

    # La renovacion apunta la entrada en la ventana con lo que
    # hicieron LAS DOS, asi que necesita ver esto.
    globals()["_ultima_subasta"] = subasta

    # ==========================================================
    # 1-ter) LA RENOVACION DE LA VENTANA (10/09/2026)
    # ==========================================================
    #
    #     La misma ventana hace doble turno: colocar pujas y
    #     renovar lo que se muere. Va DESPUES de la subasta y
    #     tampoco consume `write_used`: renovar no es comprar, no
    #     mueve dinero ni ocupa fichas.
    #
    #     Y va despues de cobrar -que lo hace `run_cycle` mas
    #     arriba-, porque cobrar una oferta y renovarla en la
    #     misma vuelta es perder el dinero.
    #
    #     APAGADA: `RENOVACION_EN_VIVO = False`.
    renovacion = _renovar_en_la_ventana(cycle)

    # ==========================================================
    # 1-quater) LA RACHA DIARIA (28/09/2026)
    # ==========================================================
    #
    #     250.000 EUR cada cinco dias que el dueno cobraba a mano.
    #     Solo escribe si la racha que ya leyo la vuelta llega a 5.
    #     No consume `write_used`. APAGADA: `BORDALAS_COBRA_LA_RACHA`.
    #     Nunca lanza.
    from src.actions.la_racha import cobrar as _cobrar_la_racha

    racha = _cobrar_la_racha(cycle)
    print(f"Racha diaria: {racha.get('racha')} -> {racha.get('motivo')}")

    # SIN COMPRA V10 (05/12/2026): puesto, el BUY va en sombra y la
    # salida de V10.6 no publica; CANCEL_COUNTER sigue. Quitado, nada.
    sin_compra_v10 = _sin_compra_v10()
    lo_que_no_hizo_v10 = {}

    if sin_compra_v10 and not write_used:
        # EN SOMBRA: la misma tuberia sin escribir (`execute_live=False`
        # y sin la palabra de paso). Reconcilia el libro de posiciones
        # como siempre; `writes_biwenger` sale False. Nunca lanza, salvo
        # el limite de peticiones, que `main` trata aparte (se retira).
        try:
            buy = build_controlled_run(
                refresh=False,
                execute_live=False,
                **_lo_de_la_cesta_para_el_buy(subasta),
            )
            print_controlled_buy(buy)

        except LimiteDePeticiones:
            raise

        except Exception as error:                  # noqa: BLE001
            buy = {
                "writes_biwenger": False,
                "ready": False,
                "status": "SOMBRA_SIN_CALCULAR",
                "reason": f"{type(error).__name__}: {error}",
            }

        print(
            f"V10: BUY en sombra por {SIN_COMPRA_V10_ENV} "
            f"({buy.get('status')}). No se envia ninguna puja."
        )
        lo_que_no_hizo_v10["buy"] = {
            "status": buy.get("status"),
            "ready": bool(buy.get("ready")),
            "writes_biwenger": bool(buy.get("writes_biwenger")),
        }

    # ==========================================================
    # 2) If no prior write, allow BUY V10.
    if not write_used and not sin_compra_v10:
        buy = build_controlled_run(
            # run_cycle ya creo el snapshot autoritativo de este ciclo.
            # El executor BUY conserva su lectura directa read-before-write.
            refresh=False,
            execute_live=True,
            live_confirmation="BORDALAS",
            # V10 CUENTA LO PUJADO: lo que la cesta acaba de pujar, que
            # la foto no trae. Apagado, nada (la llamada de siempre).
            **_lo_de_la_cesta_para_el_buy(subasta),
        )
        print_controlled_buy(buy)

        if hucha is not None:
            from src.analysis.la_hucha import lo_pujado_por_el_buy

            hucha = _mas_lo_pujado(hucha, lo_pujado_por_el_buy(buy))

        if buy.get("writes_biwenger"):
            write_used = True
            action_taken = "BUY_V10"
            action_result = buy
            execution_source = "V10_BUY"
            v10_verification = _verify_v10_write(
                action_taken
            )

    # 3) V10.6 comparte el snapshot mas reciente del ciclo.
    position = sync_position_manager(refresh=False)
    print_position_manager(position.get("board", {}) or {})

    # 4) V10.7 comparte el mismo snapshot; no vuelve a descargar Biwenger.
    counter = sync_counter_repricing(refresh=False)
    print_counter_repricing(counter.get("board", {}) or {})

    # 5) If still no write, execute ONE best autonomous action.
    temporal_block = _temporal_block(cycle)

    if temporal_block:
        print()
        print(
            f"V10: escrituras bloqueadas por fase "
            f"{temporal_block}. Ninguna accion autonoma."
        )

    if not write_used and not temporal_block:
        cancel_candidate = _best_cancel(counter.get("board", {}) or {})
        counter_candidate = _best_raise(counter.get("board", {}) or {})
        exit_candidate = _best_exit(position.get("board", {}) or {})

        # CANCEL_COUNTER va primero: prioridad 100 en el motor,
        # por encima de RAISE_COUNTER (90). Mantener viva una
        # contraoferta sobre un NEVER_SELL puede costar el jugador.
        if cancel_candidate:
            writer = BiwengerWriteClient()

            action_result = writer.cancel_bid(
                offer_id=int(
                    cancel_candidate["counter_offer_id"]
                ),
                execute=True,
            )
            write_used = bool(
                action_result.get("success")
            )
            action_taken = "CANCEL_COUNTER"
            execution_source = "V10_CANCEL"
            if write_used:
                v10_verification = _verify_v10_write(
                    action_taken
                )

        elif counter_candidate:
            writer = BiwengerWriteClient()

            offer_id = int(counter_candidate["incoming_offer_id"])
            amount = int(counter_candidate["recommended_counter"])

            action_result = writer.counter_offer(
                offer_id=offer_id,
                amount=amount,
                execute=True,
            )
            write_used = bool(
                action_result.get("success")
            )
            action_taken = "RAISE_COUNTER"
            execution_source = "V10_COUNTER"
            if write_used:
                v10_verification = _verify_v10_write(
                    action_taken
                )

        elif exit_candidate and sin_compra_v10:
            # SIN COMPRA V10: la salida de V10.6 no publica. Se apunta
            # a quien habria publicado, y nada mas. V10.6 trae el
            # nombre en `player_name`, no en `name`: con solo `name`
            # salia «EXIT_LISTING de None».
            nombre_de_la_salida = (
                exit_candidate.get("name")
                or exit_candidate.get("player_name")
            )
            lo_que_no_hizo_v10["exit_listing"] = {
                "player_id": exit_candidate.get("player_id"),
                "name": nombre_de_la_salida,
                "action": exit_candidate.get("action"),
                "price": exit_candidate.get("current_value"),
            }
            print(
                f"V10: EXIT_LISTING de {nombre_de_la_salida} "
                f"({exit_candidate.get('action')}) no se publica: "
                f"{SIN_COMPRA_V10_ENV}."
            )

        elif exit_candidate:
            player_id = int(exit_candidate["player_id"])
            price = int(exit_candidate["current_value"])

            action_result = execute_sale_listing(
                player_id=player_id,
                price=price,
                execute=True,
            )
            write_used = bool(action_result.get("sent"))
            action_taken = "EXIT_LISTING"
            execution_source = "V10_EXIT"
            if write_used:
                v10_verification = _verify_v10_write(
                    action_taken
                )

    # ==========================================================
    # 3) EL CARRIL DE LA RENDIJA (12/09/2026)
    # ==========================================================
    #
    #     Va DESPUES de la accion principal y NO consume
    #     `write_used`: una puja de revender no compite por el
    #     hueco de la vuelta. Perderla no cuesta nada -esta
    #     medido- y cuesta centimos de peticiones.
    #
    #     ESTE BLOQUE ES LO QUE FALTABA. La rendija se encendio
    #     el 11/09 y al dia siguiente no habia comprado nada: no
    #     era ninguna de las cinco puertas, era que NADIE LA
    #     LLAMABA. `en_vivo = True` era la bandera del modulo, y
    #     la pantalla decia EN VIVO sobre codigo que no corria.
    #
    #     Si revienta, no tumba el ciclo: `correr` nunca lanza.
    carril = _correr_el_carril(cycle, action_taken, **_con_la_hucha(hucha))

    if hucha is not None:
        from src.analysis.la_hucha import lo_pujado_por_el_carril

        hucha = _mas_lo_pujado(hucha, lo_pujado_por_el_carril(carril))

    # Y EL ESCAPARATE, DESPUES DE COMPRAR.
    #
    #     El orden importa: primero se compra, luego se publica
    #     lo comprado. Un viaje que entra en esta vuelta se
    #     publica en la siguiente, cuando el reset ya lo ha
    #     resuelto y el jugador esta en la plantilla.
    escaparate = _llenar_el_escaparate(cycle, action_taken)

    # ==========================================================
    # 3-bis) LA REVISION DE LAS PUJAS VIVAS (29/09/2026)
    # ==========================================================
    #
    #     En la ventana del reset, retira nuestras pujas por jugadores
    #     que Biwenger ya marca lesionados, en duda o sancionados (caso
    #     Zubeldia, laboratorio E6). No toca las de la orden del gestor.
    #     APAGADA: `BORDALAS_REVISA_LAS_PUJAS_VIVAS`. Nunca lanza.
    from src.actions.la_revision_de_pujas import correr as _revisar_pujas

    try:
        _segundos = (_estado_publicado(cycle).get("market_clock") or {}).get(
            "seconds_to_reset"
        )
    except Exception:                                   # noqa: BLE001
        _segundos = None

    revision_de_pujas = _revisar_pujas(cycle, _segundos)
    print(
        f"La revision de las pujas vivas: {revision_de_pujas.get('motivo')} "
        f"retiradas={[(r.get('player_id'), r.get('estado')) for r in revision_de_pujas.get('retiradas') or []]} "
        f"avisos={[(a.get('player_id'), a.get('estado')) for a in revision_de_pujas.get('avisos') or []]}"
    )

    # ==========================================================
    # 4) LA ORDEN DEL GESTOR (29/09/2026)
    # ==========================================================
    #
    #     Lo ultimo de la vuelta, para que lo que ordena el gestor
    #     (fichar, no pujar, vender para pagar) no lo deshaga nadie
    #     despues. Solo ejecuta `config/la_orden_del_gestor.json`, que
    #     caduca sola. No consume `write_used`. APAGADA:
    #     `BORDALAS_LA_ORDEN_DEL_GESTOR`. Nunca lanza.
    from src.actions.la_orden_del_gestor import correr as _la_orden

    orden_del_gestor = _la_orden(cycle, **_con_la_hucha(hucha))

    if hucha is not None:
        from src.analysis.la_hucha import lo_pujado_en

        hucha = _mas_lo_pujado(hucha, lo_pujado_en(orden_del_gestor.get("hechas")))
    print(
        f"La orden del gestor: {orden_del_gestor.get('motivo')} "
        f"{[(a.get('accion'), a.get('nombre')) for a in orden_del_gestor.get('acciones') or []]}"
    )

    # ==========================================================
    # 5) LOS CHOLLOS DEL PRECIO FIJO (02/10/2026)
    # ==========================================================
    #
    #     Lo ultimo de todo: van detras de las pujas normales y de la
    #     orden. Solo en la ultima vuelta antes del reset. APAGADA:
    #     `BORDALAS_LOS_CHOLLOS`. Nunca lanza.
    from src.actions.los_chollos import correr as _los_chollos

    try:
        _min_reset = (_segundos or 0) / 60 if _segundos is not None else None
    except Exception:                                   # noqa: BLE001
        _min_reset = None

    chollos = _los_chollos(cycle, _min_reset, **_con_la_hucha(hucha))

    if hucha is not None:
        from src.analysis.la_hucha import lo_pujado_en

        hucha = _mas_lo_pujado(hucha, lo_pujado_en(chollos.get("hechas")))
    print(
        f"Los chollos: {chollos.get('motivo')} "
        f"{[(a.get('accion'), a.get('player_id'), a.get('importe')) for a in chollos.get('acciones') or []]}"
    )

    # ==========================================================
    # 6) LA RONDA DE LA MAÑANA (12/10/2026)
    # ==========================================================
    #
    #     Detras de los chollos: compra al Computer a quien sube (E1) a
    #     precio + 1 % (E9) y se lo revende antes de la jornada (E28).
    #     En CADA vuelta fuera de la zona de silencio. APAGADA:
    #     `BORDALAS_LA_RONDA_DE_LA_MANANA`. Nunca lanza.
    from src.actions.la_ronda_de_la_manana import correr as _la_ronda

    # LA CAJA VE LA ORDEN (09/12/2026, V3): la foto de la ronda es la del
    # principio de la vuelta y no trae la puja que la orden acaba de poner.
    # Con `BORDALAS_LA_CAJA_VE_LA_ORDEN`, la ronda recibe las `hechas` de
    # la orden y las cuenta como pujas vivas en su caja. Quitado, `{}`: la
    # llamada de siempre.
    try:
        from src.actions.la_caja_ve_la_orden import para_la_ronda as _para_la_ronda

        _lo_de_la_orden = _para_la_ronda(orden_del_gestor)
    except Exception:                                   # noqa: BLE001
        _lo_de_la_orden = {}

    # LA RONDA NO PISA EL CIERRE, LO DE ESTA VUELTA (segunda revision,
    # 17/12/2026): con su interruptor (lo lee la ronda), la caja del cierre
    # de la ronda descuenta tambien lo que ya pujaron en esta vuelta la
    # cesta, el BUY de V10, el carril, la orden y los chollos: su foto es la
    # del principio de la vuelta. Quitado, `{}`: la llamada de siempre.
    try:
        from src.actions.la_ronda_de_la_manana import (
            lo_pujado_antes_de_la_ronda as _lo_pujado_antes_de_la_ronda,
        )

        _lo_pujado_antes = _lo_pujado_antes_de_la_ronda(
            subasta=subasta,
            buy=action_result if action_taken == "BUY_V10" else None,
            carril=carril,
            orden=orden_del_gestor,
            chollos=chollos,
        )
        # Solo su clave: cualquier otra cosa, la llamada de siempre.
        _lo_pujado_antes = (
            {"lo_pujado_antes": _lo_pujado_antes["lo_pujado_antes"]}
            if isinstance(_lo_pujado_antes, dict) and "lo_pujado_antes" in _lo_pujado_antes
            else {}
        )
    except Exception:                                   # noqa: BLE001
        _lo_pujado_antes = {}

    ronda = _la_ronda(cycle, _min_reset, **_con_la_hucha(hucha), **_lo_de_la_orden,
                      **_lo_pujado_antes)

    if hucha is not None:
        from src.analysis.la_hucha import lo_pujado_en

        hucha = _mas_lo_pujado(hucha, lo_pujado_en(ronda.get("hechas")))
    print(
        f"La ronda de la mañana: {ronda.get('motivo')} "
        f"{[(a.get('accion'), a.get('player_id'), a.get('importe')) for a in ronda.get('acciones') or []]}"
    )

    payload = {
        "version": "V10.13.1",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        # De que vuelta es (12/10/2026): los pasos de despues (la mejora
        # del once, el cierre) solo cuentan lo de ESTA vuelta; la cache
        # puede traer el estado de la anterior si esta no lo escribe.
        "run_id": os.environ.get("GITHUB_RUN_ID"),
        "full_autonomous_live": True,
        "write_used": write_used,
        "action_taken": action_taken,
        "action_result": action_result,
        "execution": _compact_execution(
            source=execution_source,
            action=action_taken,
            result=action_result,
            write_used=write_used,
        ),
        "snapshot_policy": {
            "initial": 1,
            "legacy_post_write": bool(
                cycle.get("post_action")
            ),
            "v10_post_write": bool(
                v10_verification.get("success")
            ),
            "maximum_full_reads": 2,
        },
        "v10_write_verification": v10_verification,
        # UN SOLO COLCHON ENTRE PROCESOS (02/11/2026): solo con
        # `BORDALAS_LA_SUBASTA_EN_EL_COLCHON`, lo que la cesta dejo
        # reservado, con `hechas` como las de la ronda, para la
        # mejora, la rotacion, el cierre y el parte. Apagado no esta.
        **_el_bloque_de_la_subasta(subasta),
        "carril": carril,
        "escaparate": escaparate,
        # SIN COMPRA V10 (05/12/2026): solo puesto; quitado no esta.
        **(
            {
                "sin_compra_v10": {
                    "activo": True,
                    "interruptor": SIN_COMPRA_V10_ENV,
                    **lo_que_no_hizo_v10,
                }
            }
            if sin_compra_v10
            else {}
        ),
        "racha": racha,
        "orden_del_gestor": orden_del_gestor,
        "revision_de_pujas": revision_de_pujas,
        "chollos": chollos,
        "ronda": ronda,
        # LA HUCHA (02/11/2026): solo con `BORDALAS_LA_HUCHA`; apagada
        # no esta y el estado es el de siempre.
        **_el_bloque_de_la_hucha(hucha, cycle),
        # QUE SE VEA SI FF FALLA (30/12/2026, V7, solo informa): como quedo
        # el pronostico de FF en esta vuelta (`autopilot.el_refresco_de_ff`),
        # para status.json (`pronostico_de_ff`). No lo lee ningun motor. Sin
        # dato, ni la clave: el estado de siempre.
        **_el_refresco_de_ff_de_la_vuelta(cycle),
    }

    STATUS_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATUS_PATH.write_text(
        json.dumps(
            payload,
            ensure_ascii=False,
            indent=2,
            default=_json_default,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 100)
    print("V10.13.1 SUMMARY")
    print("=" * 100)
    print("Full autonomous LIVE: YES")
    print(f"Write used: {'YES' if write_used else 'NO'}")
    print(f"Action: {action_taken or 'NONE'}")
    print(
        "Full Biwenger snapshots: "
        f"{1 + int(bool(cycle.get('post_action'))) + int(bool(v10_verification.get('success')))}"
        "/2 max"
    )
    print("=" * 100)

    return payload


def _lo_que_la_cesta_dejo(limite, cesta_de_antes=None,
                          motivo="LIMITE_DE_PETICIONES") -> None:
    """
    UN SOLO COLCHON ENTRE PROCESOS, TAMBIEN CON UN 429 (02/11/2026)

    Si un 429 que no cede sale de la vuelta DESPUES de la cesta (las
    escrituras del paso 5 de v10 no lo paran), `main` se retira con
    0 sin escribir el estado de la vuelta y la cache deja el de la
    anterior. La mejora y el cierre lo descartan (es de otra vuelta)
    y trabajan con la foto del disco, de antes de la cesta: no ven
    lo que acaba de pujar (el revisor, 02/11: caja 370.175 contra
    -331.576 de verdad).

    Con el colchon puesto, y solo si la cesta de ESTA llamada dejo
    algo (`hechas` o `sin_foto`), se escribe un estado minimo de esta
    vuelta: `run_id`, hora, `retirada` y el bloque `subasta`. El
    resto de la vuelta no se sabe y no se inventa. Apagado no hay
    bloque y no se escribe nada, como siempre. Nunca lanza.

    UN SOLO LOGIN (31/12/2026, V8): `motivo` es el de la `retirada`.
    Por defecto el de siempre (el 429); con el freno de un 403
    (`BORDALAS_UN_SOLO_LOGIN`), `main` pasa «BIWENGER_FRENA».
    """

    try:
        subasta = globals().get("_ultima_subasta")

        if subasta is cesta_de_antes:
            return

        bloque = _el_bloque_de_la_subasta(subasta)
        dentro = bloque.get("subasta") or {}

        if not (dentro.get("hechas") or dentro.get("sin_foto")):
            return

        payload = {
            "version": "V10.13.1",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "run_id": os.environ.get("GITHUB_RUN_ID"),
            "full_autonomous_live": True,
            "retirada": {
                "motivo": motivo,
                "detalle": str(limite),
            },
            **bloque,
        }

        STATUS_PATH.parent.mkdir(parents=True, exist_ok=True)
        STATUS_PATH.write_text(
            json.dumps(
                payload,
                ensure_ascii=False,
                indent=2,
                default=_json_default,
            ),
            encoding="utf-8",
        )

        print(
            "La cesta ya habia pujado en esta vuelta: el estado de "
            "la vuelta se escribe solo con su bloque `subasta`, para "
            "que la mejora y el cierre lo cuenten."
        )

    except Exception:                               # noqa: BLE001
        pass


def main() -> int:
    """
    El ciclo, con una sola salida especial: el limite de
    peticiones.

    EL INCIDENTE DEL 27/09/2026

        Biwenger empezo a devolver 429 a la cuenta entera y este
        `main` no tenia NINGUN try: la excepcion salia del
        proceso, el paso de Actions se ponia rojo y el workflow
        hubo que desactivarlo a mano.

        Un 429 no es un fallo nuestro. Es el servidor diciendo
        "ahora no". La sesion ya reintenta con espera creciente
        antes de llegar aqui; si aun asi no cede, lo unico
        correcto es retirarse sin tocar nada y volver en la
        siguiente vuelta.

    LO QUE NO CAMBIA

        Cualquier OTRA excepcion sigue subiendo igual que
        siempre y sigue poniendo el paso en rojo. Aqui solo se
        aparta el caso que no es un error.

    Y si la cesta ya habia pujado en esta llamada, con su colchon
    puesto, se deja su bloque en el estado de la vuelta
    (`_lo_que_la_cesta_dejo`). Apagado, como siempre: nada.

    UN SOLO LOGIN (31/12/2026, V8): con `BORDALAS_UN_SOLO_LOGIN`,
    Biwenger «frena» a Pepe con un 403, o con un 429 que vuelve tras
    su espera y su reintento (V8.1), y el resto del
    proceso falla en el acto (`src/biwenger/un_solo_login.py`). Los
    dos frenos se apartan aqui, sin traceback, con el recuento
    publicado y lo que la cesta dejo:

        · el del 429 (`BiwengerFrenaPorElLimite`) es
          `LimiteDePeticiones`: la salida de arriba, con 0;
        · el del 403 (`BiwengerFrena`) SALE 1, a proposito. Un 403 es
          Biwenger diciendo «no» (el 30/12, 21 horas de «Not
          allowed»), y un 403 al login sale 1 con o sin el
          interruptor. El del freno llega aqui cuando el 403 lo aguanto
          un `try` (el perfil de un rival, una puja del bucle) y la
          siguiente llamada sin `try` se encuentra el freno; con 0, la
          misma caida acabaria en verde o en rojo segun donde cayo el
          403. Con 1: el paso queda en rojo, corre «El panel si cae la
          vuelta» (que avisa en el panel si su interruptor, el de la V7,
          esta puesto) y GitHub se salta los pasos de
          despues (el panel normal, la mejora, el cierre, el parte, la
          rotacion), que volverian a entrar en Biwenger cada uno justo
          despues de un «no». «Guardar los libros» corre siempre.

    Apagado no se lanza ningun freno: esta rama no se alcanza y la
    salida es la de siempre.
    """

    # La cesta de ESTA llamada, no la de otra anterior en el mismo
    # proceso: solo se mira si `_ultima_subasta` cambia.
    cesta_de_antes = globals().get("_ultima_subasta")

    # UN SOLO LOGIN (31/12/2026, V8): la clase del freno del 403. Si el
    # modulo no se pudiera importar, una que nadie lanza (lo de siempre).
    freno_de_biwenger = _el_freno_de_biwenger()

    try:
        run_full_autonomous_cycle()

    except LimiteDePeticiones as limite:

        print()
        print("=" * 100)
        print("LIMITE DE PETICIONES DE BIWENGER")
        print(f"{limite}")
        print(
            "El ciclo se retira limpiamente. NO es un fallo: no "
            "se ha tocado nada y se vuelve en la siguiente "
            "vuelta."
        )
        print("=" * 100)

        _lo_que_la_cesta_dejo(limite, cesta_de_antes)

        _publicar_peticiones()

        # Cero a proposito: el paso de Actions no debe ponerse
        # rojo por esto, o el dueño acaba desactivando el
        # workflow como el 27/09.
        return 0

    except freno_de_biwenger as freno:

        # UN SOLO LOGIN (31/12/2026, V8): el freno del 403. Ver el
        # docstring: sale 1 a proposito.
        print()
        print("=" * 100)
        print("BIWENGER HA FRENADO A PEPE")
        print(f"{freno}")
        print(
            "La vuelta acaba aqui y sale en rojo a proposito, como "
            "cuando Biwenger no deja entrar: corre «El panel si cae "
            "la vuelta» y GitHub se salta los pasos de despues, que "
            "volverian a entrar en Biwenger. Desde el freno no ha "
            "salido nada mas a Biwenger."
        )
        print("=" * 100)

        _lo_que_la_cesta_dejo(freno, cesta_de_antes, motivo="BIWENGER_FRENA")

        _publicar_peticiones()

        return 1

    _publicar_peticiones()

    return 0


class _NadieLaLanza(Exception):
    """UN SOLO LOGIN (31/12/2026, V8): lo que aparta `main` si no se
    pudiera importar el freno. Nadie la lanza: la rama no se alcanza."""


def _el_freno_de_biwenger():
    """
    UN SOLO LOGIN (31/12/2026, V8): `BiwengerFrena` de
    `src/biwenger/un_solo_login.py`, con import defensivo (si no se
    pudiera importar, `_NadieLaLanza`). Solo la clase: no lee el
    interruptor ni el entorno. Nunca lanza.
    """

    try:
        from src.biwenger.un_solo_login import BiwengerFrena

        return BiwengerFrena
    except Exception:                               # noqa: BLE001
        return _NadieLaLanza


if __name__ == "__main__":
    # EL PANEL SI CAE LA VUELTA (30/12/2026, V7): este proceso es la
    # vuelta. Solo con esta marca el login apunta en el libro de la vuelta
    # caida; el login de una prueba o de una sonda de la verja (que corre
    # antes, en el mismo arbol) no lo toca. Solo marca: no lee ni escribe
    # nada, y apagado su interruptor no cambia nada. Nunca rompe la vuelta.
    try:
        from src.telemetry import el_panel_si_cae_la_vuelta as _la_vuelta_caida

        _la_vuelta_caida.esta_es_la_vuelta()
    except Exception:                               # noqa: BLE001
        pass

    # UN SOLO LOGIN (31/12/2026, V8): con su interruptor, al acabar la
    # vuelta (tambien si cae), una linea: «Logins en esta vuelta: N».
    # Apagado no dice nada. Nunca lanza: la salida de la vuelta es la de
    # `main()`. Ver `src/biwenger/un_solo_login.py`.
    try:
        raise SystemExit(main())
    finally:
        try:
            from src.biwenger import un_solo_login as _un_solo_login

            _un_solo_login.decir_los_logins()
        except Exception:                           # noqa: BLE001
            pass
