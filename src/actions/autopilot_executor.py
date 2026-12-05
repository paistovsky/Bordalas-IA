from src.analysis.accept_before_expiry_live_selector import (
    select_emergency_accept_offer,
)

from src.analysis.speculation_engine import (
    build_speculation_board,
)

from src.analysis.market_listing_lifecycle_engine import (
    build_market_listing_lifecycle_board,
    resolve_renewal_price,
)

from src.analysis.computer_offer_reroll_engine import (
    record_reroll,
    revalidate_reroll_offer,
)

from src.analysis.market_analyzer import (
    get_latest_snapshot,
    load_snapshot,
)

from src.collectors.league_collector import (
    collect_league_snapshot,
)

from src.analysis.lineup_monitor import (
    save_lineup_monitor_state,
)

from src.biwenger.write_client import (
    BiwengerWriteClient,
)

# EL DESVIO DE PUJA (13/09/2026). Ultima capa, sobre el importe
# que ya eligio el motor. No toca la matematica de `optimal_bid`.
from src.analysis.bid_jitter import apply_bid_jitter


HARD_SAFETY_ALLOWED_ACTIONS = {
    "LIST_FOR_LIQUIDITY",
    "ACCEPT_RECOVERY_OFFER",
    "ACCEPT_CLUSTER_BEFORE_EXPIRY",
    "SAVE_LINEUP",
}

# Reroll nunca se autoriza dentro de Hard Safety.
REROLL_ACTION = "REROLL_COMPUTER_OFFER"
RENEW_LISTING_ACTION = "RENEW_MARKET_LISTING"
ACCEPT_EXPIRY_ACTION = "ACCEPT_CLUSTER_BEFORE_EXPIRY"
SPECULATION_BUY_ACTION = "BUY_SPECULATION"


# ==================================================
# DEDUPLICACION DE PUJAS SALIENTES
# ==================================================

ACTIVE_OFFER_STATUS = {
    "waiting",
    "pending",
}


def get_own_user_id(
    snapshot: dict,
) -> int | None:

    valor = (
        (
            snapshot.get(
                "league",
                {},
            )
            or {}
        ).get(
            "user",
            {},
        )
        or {}
    ).get(
        "id"
    )

    try:
        return (
            int(valor)
            if valor is not None
            else None
        )

    except (TypeError, ValueError):
        return None


def find_own_pending_bid(
    snapshot: dict,
    player_id: int,
) -> dict | None:
    """
    Busca una puja SALIENTE nuestra, todavia viva, por este
    jugador.

    La rama BUY_SPECULATION revalidaba saldo, presupuesto,
    propiedad y precio, pero no miraba si ya teniamos una puja
    pendiente por el mismo jugador. Como una puja no se resuelve
    hasta el cierre de mercado, el jugador seguia en el mercado y
    el saldo no se descontaba, asi que el mismo objetivo volvia a
    salir como executable_buys[0] en cada ciclo: una puja nueva
    cada 30 minutos sobre lo mismo.

    Filtra por direccion a proposito. En el snapshot real las
    ofertas entrantes llegan con from=None y las nuestras con
    from=<nuestro id>; mirar solo requestedPlayers, como hace
    find_existing_offer en live_bid_executor, puede confundir una
    oferta entrante con una puja propia.
    """

    own_user_id = (
        get_own_user_id(
            snapshot
        )
    )

    if own_user_id is None:
        return None

    ofertas = (
        (
            snapshot.get(
                "market",
                {},
            )
            or {}
        ).get(
            "offers",
            [],
        )
        or []
    )

    for oferta in ofertas:

        origen = oferta.get(
            "from"
        )

        origen_id = (
            origen.get("id")
            if isinstance(origen, dict)
            else origen
        )

        try:
            origen_id = (
                int(origen_id)
                if origen_id is not None
                else None
            )

        except (TypeError, ValueError):
            origen_id = None

        if origen_id != own_user_id:
            continue

        estado = str(
            oferta.get(
                "status",
                "",
            )
        ).lower()

        if (
            estado
            and
            estado not in ACTIVE_OFFER_STATUS
        ):
            continue

        for solicitado in (
            oferta.get(
                "requestedPlayers",
                [],
            )
            or []
        ):

            solicitado_id = (
                solicitado.get("id")
                if isinstance(solicitado, dict)
                else solicitado
            )

            try:
                solicitado_id = int(solicitado_id)

            except (TypeError, ValueError):
                continue

            if solicitado_id == int(player_id):
                return oferta

    return None


# EL RELEVO NO SE VENDE (revision del 01/11/2026): cuando lo que bloquea
# una aceptacion es SOLO el relevo de un cambio de la mejora del once,
# el bloqueo lo dice (`EL_RELEVO`) en vez del generico. Mismo estado
# (BLOCKED_PROTECTED_PLAYER / INVALID_SELECTED_OFFER), solo otro motivo y
# la clave `guardia`. Apagado (`los_que_entran` vacio) no se llega nunca.
MOTIVO_EL_RELEVO = (
    "EL_RELEVO: la oferta es del que entra por un cambio vivo de la mejora "
    "del once; vendido, la mejora soltaria el cambio y el que sale ya no se "
    "venderia (BORDALAS_EL_RELEVO_NO_SE_VENDE)."
)


def _solo_por_el_relevo(player_id) -> bool:
    """True si `player_id` esta bloqueado SOLO por EL RELEVO NO SE VENDE
    (no por `conservar`, la cartera ni la rotacion). Nunca lanza."""
    try:
        from src.actions.la_mejora_del_once import los_que_entran
        from src.actions.la_orden_del_gestor import conservados
        from src.actions.la_ronda_de_la_manana import los_que_aguanta
        from src.actions.la_rotacion import los_que_rota

        pid = int(player_id)
        return (pid in los_que_entran() and pid not in conservados()
                and pid not in los_que_aguanta() and pid not in los_que_rota())
    except Exception:                               # noqa: BLE001
        return False


def refresh_snapshot_for_write_revalidation() -> tuple[str, dict]:
    """
    Read-before-write obligatorio para operaciones delicadas.

    Refresca Biwenger y carga un snapshot nuevo justo antes
    de decidir si se permite la escritura.
    """
    collect_league_snapshot()

    snapshot_file = get_latest_snapshot()
    snapshot = load_snapshot(
        snapshot_file
    )

    return (
        snapshot_file,
        snapshot,
    )


def build_noop_result(
    decision: dict,
    status: str,
    reason: str,
    success: bool = True,
) -> dict:

    return {
        "action":
            decision.get(
                "action"
            ),

        "status":
            status,

        "reason":
            reason,

        "write_performed":
            False,

        "success":
            success,

        "http_status":
            None,

        "response":
            None,
    }


def resultado_de_publicar(
    action: str | None,
    player: dict | None,
    result: dict | None,
) -> dict:
    """
    Lo que devuelve LIST_FOR_LIQUIDITY con lo que contesto el
    escritor.

    POR QUE EXISTE (LA RANURA NO SE TIRA, 12/10/2026)

        `list_player_for_sale` frena a los protegidos de la orden
        del gestor ANTES de enviar nada (`sent: False`, `blocked:
        PROTEGIDO_POR_LA_ORDEN_DEL_GESTOR`). Aqui se devolvia
        `write_performed: True` igual, y el ciclo daba por gastada
        su unica escritura: 36 «FAILED Publicacion de Yamal» del
        02/10 al 12/10 en el autopilot_log, y en cada una el
        competitivo (autopilot.py, «una sola escritura por ciclo») y
        V10 (`_write_used`) se quedaban sin turno.

    LA REGLA

        `write_performed` significa «se envio una escritura»
        (dashboard_state, 19/08): por eso vale True aunque Biwenger
        conteste con error, y eso no se toca. Lo que el escritor
        frena con `blocked` no ha salido hacia Biwenger: no es una
        escritura. Sale `write_performed: False`, status BLOCKED,
        success False. Asi el backoff no castiga lo que no se
        intento (`register_action_outcome` solo cuenta escrituras
        reales) y el resto del ciclo puede escribir.

    QUE NO HACE

        Un FAILED con la peticion enviada (HTTP 4xx/5xx) sigue
        siendo escritura. El ensayo (`BORDALAS_ENSAYO`, `sent:
        False` sin `blocked`) tampoco cambia: en produccion esa
        peticion SI se habria enviado, y el ensayo tiene que ver la
        misma vuelta. Nunca lanza.
    """

    try:
        jugador = player or {}
        respuesta = result if isinstance(result, dict) else {}

        exito = bool(
            respuesta.get(
                "success",
                False,
            )
        )

        frenada = (
            respuesta.get("blocked")
            if not respuesta.get("sent")
            else None
        )

        if frenada:
            return {
                "action":
                    action,

                "status":
                    "BLOCKED",

                "reason": (
                    f"Publicacion de {jugador.get('name')} frenada "
                    f"por el escritor ({frenada}): no ha salido "
                    "nada hacia Biwenger."
                ),

                "write_performed":
                    False,

                "success":
                    False,

                "blocked":
                    frenada,

                "http_status":
                    None,

                "response":
                    None,

                "player":
                    player,
            }

        return {
            "action":
                action,

            "status":
                (
                    "LISTED"
                    if exito
                    else "FAILED"
                ),

            "reason":
                (
                    f"Publicacion de "
                    f"{jugador.get('name')}."
                ),

            "write_performed":
                True,

            "success":
                exito,

            "http_status":
                respuesta.get(
                    "http_status"
                ),

            "response":
                respuesta.get(
                    "response"
                ),

            "player":
                player,
        }

    except Exception as error:                      # noqa: BLE001
        # Lo de antes: si no se sabe que paso, se cuenta como
        # escritura y no se manda otra en la vuelta.
        return {
            "action":
                action,

            "status":
                "FAILED",

            "reason": (
                f"Publicacion: no se pudo leer la respuesta "
                f"({type(error).__name__}: {error})."
            ),

            "write_performed":
                True,

            "success":
                False,

            "http_status":
                None,

            "response":
                None,

            "player":
                player,
        }


def _jornada_para_el_desvio(snapshot, decision) -> int | None:
    """
    La jornada que siembra el desvio de puja.

    Tiene que ser la MISMA que usa `acquisition_board` al pintar
    la pantalla: si no, el importe que se ve y el que se puja
    serian distintos, y la pantalla estaria mintiendo sobre lo
    que va a pasar.

    Sale del calendario, como alli. Si no se puede leer, va None
    y la semilla se queda con jugador y fecha: degradar, nunca
    romper.
    """

    try:
        from src.analysis.calendar_state import build_calendar_state

        jornada = (build_calendar_state(snapshot) or {}).get(
            "target_matchday"
        )

        if jornada is not None:
            return jornada

    except Exception:                               # noqa: BLE001
        pass

    return ((decision or {}).get("data") or {}).get("matchday")


def validate_temporal_write_gate(
    decision: dict,
) -> dict | None:
    """
    Segunda barrera independiente del Orchestrator.

    Si por un bug llegase una decision ejecutable durante
    ROUND_LOCKED o ROUND_TRANSITION_LOCK, el executor se
    niega a escribir.

    En HARD_SAFETY solo se permiten acciones destinadas a:
    - generar liquidez;
    - recuperar saldo;
    - guardar el XI.
    """

    gate = (
        decision.get(
            "temporal_gate",
            {},
        )
        or {}
    )

    action = (
        decision.get(
            "action"
        )
    )

    phase = str(
        gate.get(
            "phase",
            "UNKNOWN",
        )
    )

    if gate.get(
        "operations_locked",
        False,
    ):

        return build_noop_result(
            decision=
                decision,

            status=
                "TEMPORAL_LOCK",

            reason=(
                f"Escritura bloqueada por fase temporal "
                f"{phase}."
            ),

            success=
                True,
        )

    if (
        gate.get(
            "hard_safety_mode",
            False,
        )
        and
        action
        not in HARD_SAFETY_ALLOWED_ACTIONS
    ):

        return build_noop_result(
            decision=
                decision,

            status=
                "HARD_SAFETY_BLOCK",

            reason=(
                f"La accion {action} no esta autorizada "
                "durante HARD_SAFETY."
            ),

            success=
                True,
        )

    return None


def _el_once_se_puede_escribir(lineup) -> bool:
    """
    Si un once con menos de 11 alineables sin aviso se puede escribir
    igual: solo con la marca del once que se puede escribir y sus
    dudosos autorizados (`el_once_que_se_puede_escribir.admite`). No lee
    el interruptor: sin la marca, False. Nunca lanza.
    """

    try:
        from src.analysis.el_once_que_se_puede_escribir import admite

        return bool(admite(lineup))

    except Exception:                               # noqa: BLE001
        return False


def _el_once_no_se_toca():
    """
    EL ONCE NO SE TOCA EN JUEGO (21/11/2026): el motivo si el once no se
    puede guardar ahora (interruptor encendido y ronda en juego), None
    si se puede o no se sabe. Nunca lanza.
    """

    try:
        from src.analysis.el_once_no_se_toca_en_juego import (
            por_que_no_se_guarda,
        )

        return por_que_no_se_guarda()

    except Exception:                               # noqa: BLE001
        return None


def execute_autopilot_decision(
    decision: dict,
    execute: bool = False,
) -> dict:
    """
    Ejecuta como maximo UNA escritura real.

    Acciones LIVE soportadas:
    - LIST_FOR_LIQUIDITY
    - ACCEPT_RECOVERY_OFFER
    - ACCEPT_CLUSTER_BEFORE_EXPIRY
    - REROLL_COMPUTER_OFFER
    - RENEW_MARKET_LISTING
    - BUY_SPECULATION
    - SAVE_LINEUP

    El flujo Franchise existente permanece fuera hasta
    integrarlo explicitamente.
    """

    action = (
        decision.get(
            "action"
        )
    )

    # --------------------------------------------------------
    # BARRERA TEMPORAL INDEPENDIENTE
    # --------------------------------------------------------

    temporal_block = (
        validate_temporal_write_gate(
            decision
        )
    )

    if temporal_block is not None:

        return temporal_block

    # --------------------------------------------------------
    # DECISION NO EJECUTABLE
    # --------------------------------------------------------

    if not decision.get(
        "executable",
        False,
    ):

        return build_noop_result(
            decision=
                decision,

            status=
                "NOT_EXECUTABLE",

            reason=(
                "La decision global no requiere "
                "una escritura."
            ),
        )

    # --------------------------------------------------------
    # OBSERVER
    # --------------------------------------------------------

    if not execute:

        return build_noop_result(
            decision=
                decision,

            status=
                "DRY_RUN",

            reason=(
                "Observer: no se ha modificado Biwenger."
            ),
        )

    # ========================================================
    # PUBLICAR PARA LIQUIDEZ
    # ========================================================

    if action == "LIST_FOR_LIQUIDITY":

        player = (
            (
                decision.get(
                    "data",
                    {},
                )
                or {}
            )
            .get(
                "player"
            )
        )

        if not player:

            return {
                "action":
                    action,

                "status":
                    "INVALID_DECISION",

                "reason":
                    "Falta el jugador a publicar.",

                "write_performed":
                    False,

                "success":
                    False,

                "http_status":
                    None,

                "response":
                    None,
            }

        player_id = int(
            player[
                "id"
            ]
        )

        price = int(
            player[
                "listing_price"
            ]
        )

        if price <= 0:

            return {
                "action":
                    action,

                "status":
                    "INVALID_PRICE",

                "reason":
                    "El precio de publicacion no es valido.",

                "write_performed":
                    False,

                "success":
                    False,

                "http_status":
                    None,

                "response":
                    None,
            }

        writer = (
            BiwengerWriteClient()
        )

        # EL MODO SEGURO (05/12/2026): publicar por liquidez ES reparacion
        # de caja y pasa. Apagado, `{}`: la llamada de siempre.
        from src.biwenger.write_client import de_reparacion_de_caja

        result = (
            writer.list_player_for_sale(
                player_id=
                    player_id,

                price=
                    price,

                execute=
                    True,

                **de_reparacion_de_caja(
                    writer.list_player_for_sale
                ),
            )
        )

        return resultado_de_publicar(
            action=
                action,

            player=
                player,

            result=
                result,
        )

    # ========================================================
    # ACEPTAR OFERTA PARA SOLVENCIA
    # ========================================================

    if action == "ACCEPT_RECOVERY_OFFER":

        offer = (
            (
                decision.get(
                    "data",
                    {},
                )
                or {}
            )
            .get(
                "offer"
            )
        )

        if not offer:

            return {
                "action":
                    action,

                "status":
                    "INVALID_DECISION",

                "reason":
                    "Falta la oferta de recuperacion.",

                "write_performed":
                    False,

                "success":
                    False,

                "http_status":
                    None,

                "response":
                    None,
            }

        # LA ORDEN DEL GESTOR (29/09/2026): los de `conservar` no los
        # vende Pepe por su cuenta. Solo la propia orden los vende.
        # LA CARTERA (16/10/2026): lo que aguanta la ronda tampoco; la caja
        # de la jornada la cuadra el cierre.
        # LA ROTACION (17/10/2026): ni el que sale de una pareja con la puja
        # viva (hasta saber si llega el que entra).
        # EL RELEVO NO SE VENDE (01/11/2026): ni el que entra por un cambio
        # vivo de la mejora del once (vendido, la mejora suelta el cambio y
        # el que sale ya no se vende). Apagado, nadie.
        from src.actions.la_orden_del_gestor import conservados as _conservados
        from src.actions.la_ronda_de_la_manana import los_que_aguanta as _aguanta
        from src.actions.la_rotacion import los_que_rota as _rota
        from src.actions.la_mejora_del_once import los_que_entran as _relevo

        if (
            offer.get(
                "protection"
            )
            == "NEVER_AUTO_SELL"
            or (offer.get("player_id") is not None
                and int(offer.get("player_id"))
                in (_conservados() | _aguanta() | _rota() | _relevo()))
        ):

            bloqueo = {
                "action":
                    action,

                "status":
                    "BLOCKED_PROTECTED_PLAYER",

                "reason": (
                    "La oferta pertenece a un jugador "
                    "NEVER_AUTO_SELL."
                ),

                "write_performed":
                    False,

                "success":
                    False,

                "http_status":
                    None,

                "response":
                    None,
            }

            if (
                offer.get("protection") != "NEVER_AUTO_SELL"
                and _solo_por_el_relevo(offer.get("player_id"))
            ):
                bloqueo["reason"] = MOTIVO_EL_RELEVO
                bloqueo["guardia"] = "EL_RELEVO"

            return bloqueo

        offer_id = (
            offer.get(
                "offer_id"
            )
        )

        if offer_id is None:

            return {
                "action":
                    action,

                "status":
                    "INVALID_OFFER_ID",

                "reason":
                    "La oferta no tiene offer_id.",

                "write_performed":
                    False,

                "success":
                    False,

                "http_status":
                    None,

                "response":
                    None,
            }

        writer = (
            BiwengerWriteClient()
        )

        # EL MODO SEGURO (05/12/2026): aceptar para la solvencia ES
        # reparacion de caja y pasa. Apagado, `{}`: la llamada de siempre.
        from src.biwenger.write_client import de_reparacion_de_caja

        result = (
            writer.accept_offer(
                offer_id=
                    int(
                        offer_id
                    ),

                execute=
                    True,

                **de_reparacion_de_caja(
                    writer.accept_offer
                ),
            )
        )

        # LA ORDEN EN EL ESCRITOR (05/11/2026): el escritor la ha frenado
        # (la oferta pide a uno de la orden del gestor, aunque no sea el de
        # esta fila: una oferta por varios llega aqui partida en una fila
        # por jugador). No ha salido nada: ni escritura gastada ni rastro.
        # Apagado, el escritor nunca devuelve `blocked`.
        if isinstance(result, dict) and result.get("blocked"):

            return {
                "action":
                    action,

                "status":
                    "BLOCKED_PROTECTED_PLAYER",

                "reason":
                    result.get("reason"),

                "write_performed":
                    False,

                "success":
                    False,

                "http_status":
                    None,

                "response":
                    None,

                "guardia":
                    result.get("guardia"),

                "de_la_orden":
                    result.get("de_la_orden"),

                "offer":
                    offer,
            }

        # CADA ESCRITURA DEJA RASTRO (19/09/2026)
        #
        #     Aceptar ofertas era una de las tres familias que no
        #     escribian libro, asi que al desglosar el
        #     desperdicio salia una raya en vez de un numero. Y
        #     es justo la que la regla del deficit va a usar en
        #     cuanto se encienda.
        #
        #     Blindado: una oferta ya aceptada por Biwenger no
        #     puede caerse por un fallo apuntandola.
        try:
            from src.actions.el_rastro import apuntar_escritura

            apuntar_escritura(
                "aceptar",
                resultado=result,
                contenido={"offer_id": int(offer_id)},
                extra={"offer_id": int(offer_id)},
            )

        except Exception:                           # noqa: BLE001
            pass

        return {
            "action":
                action,

            "status":
                (
                    "OFFER_ACCEPTED"
                    if result.get(
                        "success"
                    )
                    else "FAILED"
                ),

            "reason": (
                "Oferta aceptada para "
                f"{offer.get('player_name')}."
            ),

            "write_performed":
                True,

            "success":
                bool(
                    result.get(
                        "success",
                        False,
                    )
                ),

            "http_status":
                result.get(
                    "http_status"
                ),

            "response":
                result.get(
                    "response"
                ),

            "offer":
                offer,
        }

    # ========================================================
    # ACCEPT BEFORE EXPIRY - LIVE CONTROLADO
    # ========================================================

    if action == ACCEPT_EXPIRY_ACTION:

        data = (
            decision.get(
                "data",
                {},
            )
            or {}
        )

        requested_cluster = (
            data.get(
                "cluster",
                {},
            )
            or {}
        )

        requested_offer_ids = (
            requested_cluster.get(
                "offer_ids",
                [],
            )
            or []
        )

        if not requested_offer_ids:

            return build_noop_result(
                decision=decision,
                status="INVALID_EXPIRY_CLUSTER",
                reason=(
                    "Aceptacion bloqueada: la decision no contiene "
                    "offer_ids del cluster."
                ),
                success=False,
            )

        # ----------------------------------------------------
        # READ-BEFORE-WRITE
        # ----------------------------------------------------

        try:

            (
                fresh_snapshot_file,
                fresh_snapshot,
            ) = (
                refresh_snapshot_for_write_revalidation()
            )

        except Exception as error:

            return build_noop_result(
                decision=decision,
                status="ACCEPT_REVALIDATION_REFRESH_FAILED",
                reason=(
                    "No se pudo obtener un snapshot fresco antes "
                    f"de aceptar: {type(error).__name__}: {error}"
                ),
                success=False,
            )

        selection = (
            select_emergency_accept_offer(
                snapshot=
                    fresh_snapshot,

                offer_ids=
                    requested_offer_ids,
            )
        )

        if not selection.get(
            "ready",
            False,
        ):

            return {
                **build_noop_result(
                    decision=decision,
                    status=selection.get(
                        "status",
                        "ACCEPT_BLOCKED",
                    ),
                    reason=selection.get(
                        "reason",
                        "Aceptacion bloqueada por Safety Gate.",
                    ),
                    success=True,
                ),

                "revalidation_snapshot":
                    fresh_snapshot_file,

                "selection":
                    selection,
            }

        selected = (
            selection.get(
                "selected",
                {},
            )
            or {}
        )

        offer_decision = (
            selected.get(
                "offer_decision",
                {},
            )
            or {}
        )

        # Barrera explicita adicional: nunca vendemos protegidos.
        if (
            offer_decision.get(
                "decision"
            )
            == "NEVER_SELL"
            or
            offer_decision.get(
                "protection"
            )
            == "NEVER_AUTO_SELL"
        ):

            return {
                **build_noop_result(
                    decision=decision,
                    status="BLOCKED_PROTECTED_PLAYER",
                    reason=(
                        "Accept-Before-Expiry bloqueado: "
                        "el selector ha devuelto un jugador protegido."
                    ),
                    success=False,
                ),

                "revalidation_snapshot":
                    fresh_snapshot_file,

                "selection":
                    selection,
            }

        offer_id = (
            selected.get(
                "offer_id"
            )
        )

        player_id = (
            selected.get(
                "player_id"
            )
        )

        # LA ORDEN DEL GESTOR (29/09/2026): `conservar`. Y LA CARTERA
        # (16/10/2026): lo que aguanta la ronda. Y LA ROTACION (17/10/2026):
        # el que sale de una pareja con la puja viva. Y EL RELEVO NO SE
        # VENDE (01/11/2026): el que entra por un cambio vivo de la mejora.
        from src.actions.la_orden_del_gestor import conservados as _conservados
        from src.actions.la_ronda_de_la_manana import los_que_aguanta as _aguanta
        from src.actions.la_rotacion import los_que_rota as _rota
        from src.actions.la_mejora_del_once import los_que_entran as _relevo

        if (
            offer_id is None
            or
            player_id is None
            or
            int(player_id) in (_conservados() | _aguanta() | _rota() | _relevo())
        ):

            bloqueo = {
                **build_noop_result(
                    decision=decision,
                    status="INVALID_SELECTED_OFFER",
                    reason=(
                        "Accept-Before-Expiry bloqueado: "
                        "la oferta seleccionada no es valida."
                    ),
                    success=False,
                ),

                "revalidation_snapshot":
                    fresh_snapshot_file,

                "selection":
                    selection,
            }

            if (
                offer_id is not None
                and player_id is not None
                and _solo_por_el_relevo(player_id)
            ):
                bloqueo["reason"] = (
                    "Accept-Before-Expiry bloqueado: " + MOTIVO_EL_RELEVO
                )
                bloqueo["guardia"] = "EL_RELEVO"

            return bloqueo

        # ----------------------------------------------------
        # UNICA ESCRITURA REAL DEL CICLO
        # ----------------------------------------------------

        writer = (
            BiwengerWriteClient()
        )

        # EL MODO SEGURO (05/12/2026, revision del hito 3): aceptar antes
        # de que caduque el grupo ES reparacion de caja (solo se propone
        # si perderlo rompe SOLVENCY_GUARANTEE, y se revalida con la foto
        # fresca). Sin la marca, el escritor la frenaba sin enviar,
        # `write_performed` False y sin backoff: con 1110 de prioridad
        # se comia la escritura de cada vuelta (el once incluido) hasta
        # 6 h. Apagado, `{}`: la llamada de siempre.
        from src.biwenger.write_client import de_reparacion_de_caja

        result = (
            writer.accept_offer(
                offer_id=
                    int(
                        offer_id
                    ),

                execute=
                    True,

                **de_reparacion_de_caja(
                    writer.accept_offer
                ),
            )
        )

        # LA ORDEN EN EL ESCRITOR (05/11/2026): frenada por el escritor (la
        # oferta pide a uno de la orden del gestor). No ha salido nada.
        # Apagado, el escritor nunca devuelve `blocked`.
        if isinstance(result, dict) and result.get("blocked"):

            return {
                **build_noop_result(
                    decision=decision,
                    status="BLOCKED_PROTECTED_PLAYER",
                    reason=result.get("reason"),
                    success=False,
                ),

                "guardia":
                    result.get("guardia"),

                "de_la_orden":
                    result.get("de_la_orden"),

                "offer":
                    selected,

                "player_id":
                    int(
                        player_id
                    ),

                "revalidation_snapshot":
                    fresh_snapshot_file,

                "selection":
                    selection,
            }

        success = bool(
            result.get(
                "success",
                False,
            )
        )

        return {
            "action":
                action,

            "status":
                (
                    "EXPIRY_OFFER_ACCEPTED"
                    if success
                    else "FAILED"
                ),

            "reason":
                (
                    f"Oferta de {selected.get('player_name')} aceptada "
                    "tras revalidacion fresca de solvencia. "
                    "No se ejecutara otra venta en este ciclo."
                    if success
                    else
                    "Biwenger no confirmo la aceptacion de la oferta."
                ),

            "write_performed":
                True,

            "success":
                success,

            "http_status":
                result.get(
                    "http_status"
                ),

            "response":
                result.get(
                    "response"
                ),

            "offer":
                selected,

            "player_id":
                int(
                    player_id
                ),

            "revalidation_snapshot":
                fresh_snapshot_file,

            "selection":
                selection,
        }

    # ========================================================
    # REROLL COMPUTER OFFER
    # ========================================================

    if action == REROLL_ACTION:

        data = (
            decision.get(
                "data",
                {},
            )
            or {}
        )

        requested_offer = (
            data.get(
                "offer",
                {},
            )
            or {}
        )

        offer_id = (
            requested_offer.get(
                "offer_id"
            )
        )

        if offer_id is None:

            return build_noop_result(
                decision=decision,
                status="INVALID_OFFER_ID",
                reason=(
                    "Reroll bloqueado: la decision no contiene "
                    "un offer_id valido."
                ),
                success=False,
            )

        # ----------------------------------------------------
        # READ-BEFORE-WRITE
        # ----------------------------------------------------

        try:

            (
                fresh_snapshot_file,
                fresh_snapshot,
            ) = (
                refresh_snapshot_for_write_revalidation()
            )

        except Exception as error:

            return build_noop_result(
                decision=decision,
                status="REVALIDATION_REFRESH_FAILED",
                reason=(
                    "No se pudo obtener un snapshot fresco antes "
                    f"del reroll: {type(error).__name__}: {error}"
                ),
                success=False,
            )

        validation = (
            revalidate_reroll_offer(
                snapshot=
                    fresh_snapshot,

                offer_id=
                    int(
                        offer_id
                    ),
            )
        )

        if not validation.get(
            "authorized",
            False,
        ):

            return {
                **build_noop_result(
                    decision=decision,
                    status=validation.get(
                        "status",
                        "REROLL_BLOCKED",
                    ),
                    reason=validation.get(
                        "reason",
                        "Reroll bloqueado por Safety Gate.",
                    ),
                    success=True,
                ),

                "revalidation_snapshot":
                    fresh_snapshot_file,

                "revalidation":
                    validation,
            }

        fresh_offer = (
            validation.get(
                "offer",
                {},
            )
            or {}
        )

        player_ids = (
            fresh_offer.get(
                "player_ids",
                [],
            )
            or []
        )

        if len(player_ids) != 1:

            return {
                **build_noop_result(
                    decision=decision,
                    status="INVALID_REROLL_PLAYER",
                    reason=(
                        "Reroll bloqueado: la oferta fresca no "
                        "contiene exactamente un jugador."
                    ),
                    success=False,
                ),

                "revalidation_snapshot":
                    fresh_snapshot_file,
            }

        player_id = int(
            player_ids[
                0
            ]
        )

        # ----------------------------------------------------
        # UNICA ESCRITURA REAL DEL CICLO
        # ----------------------------------------------------

        writer = (
            BiwengerWriteClient()
        )

        result = (
            writer.reject_offer(
                offer_id=
                    int(
                        offer_id
                    ),

                execute=
                    True,
            )
        )

        # CADA ESCRITURA DEJA RASTRO (19/09/2026)
        #
        #     `record_reroll` solo se llama si `success`, y anota
        #     en el HISTORIAL del motor, no en un libro de
        #     escrituras: un reroll fallido no dejaba ni una
        #     linea. Esto anota el envio, salga como salga.
        try:
            from src.actions.el_rastro import apuntar_escritura

            apuntar_escritura(
                "reroll",
                resultado=result,
                player_id=player_id,
                amount=fresh_offer.get("amount"),
                contenido={"offer_id": int(offer_id)},
                extra={"offer_id": int(offer_id)},
            )

        except Exception:                           # noqa: BLE001
            pass

        success = bool(
            result.get(
                "success",
                False,
            )
        )

        if success:

            record_reroll(
                player_id=
                    player_id,

                offer_id=
                    int(
                        offer_id
                    ),

                # Sin el importe, best_offer_seen nunca llega al
                # disco y el motor no recuerda lo que rechazo.
                amount=
                    fresh_offer.get(
                        "amount"
                    ),
            )

        return {
            "action":
                action,

            "status":
                (
                    "OFFER_REROLLED"
                    if success
                    else "FAILED"
                ),

            "reason":
                (
                    "Oferta Computer rechazada tras revalidacion "
                    "fresca. El jugador permanece publicado y "
                    "esperara un nuevo ciclo Computer."
                    if success
                    else
                    "Biwenger no confirmo el rechazo de la oferta."
                ),

            "write_performed":
                True,

            "success":
                success,

            "http_status":
                result.get(
                    "http_status"
                ),

            "response":
                result.get(
                    "response"
                ),

            "offer":
                fresh_offer,

            "player_id":
                player_id,

            "revalidation_snapshot":
                fresh_snapshot_file,

            "revalidation":
                validation,
        }

    # ========================================================
    # RENOVAR PUBLICACION DE MERCADO
    # ========================================================

    if action == RENEW_LISTING_ACTION:

        data = (
            decision.get(
                "data",
                {},
            )
            or {}
        )

        requested = (
            data.get(
                "listing",
                {},
            )
            or {}
        )

        player_id = (
            requested.get(
                "player_id"
            )
        )

        if player_id is None:

            return build_noop_result(
                decision=decision,
                status="INVALID_LISTING_PLAYER",
                reason="Renovacion bloqueada: falta player_id.",
                success=False,
            )

        try:
            (
                fresh_snapshot_file,
                fresh_snapshot,
            ) = refresh_snapshot_for_write_revalidation()

        except Exception as error:

            return build_noop_result(
                decision=decision,
                status="RENEW_REVALIDATION_REFRESH_FAILED",
                reason=(
                    "No se pudo refrescar Biwenger antes de renovar: "
                    f"{type(error).__name__}: {error}"
                ),
                success=False,
            )

        lifecycle = (
            build_market_listing_lifecycle_board(
                fresh_snapshot
            )
        )

        fresh_listing = next(
            (
                item
                for item in lifecycle.get(
                    "renew_required",
                    [],
                )
                if int(
                    item.get(
                        "player_id",
                        0,
                    )
                    or 0
                )
                == int(
                    player_id
                )
            ),
            None,
        )

        if fresh_listing is None:

            return {
                **build_noop_result(
                    decision=decision,
                    status="RENEW_NO_LONGER_REQUIRED",
                    reason=(
                        "La publicacion ya no necesita renovacion "
                        "en el snapshot fresco."
                    ),
                    success=True,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
            }

        listed_price = int(
            fresh_listing.get(
                "listed_price",
                0,
            )
            or 0
        )

        if listed_price <= 0:

            return {
                **build_noop_result(
                    decision=decision,
                    status="INVALID_LISTING_PRICE",
                    reason=(
                        "Renovacion bloqueada: precio de publicacion invalido."
                    ),
                    success=False,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
            }

        # ----------------------------------------------------
        # SUELO DE PRECIO
        # ----------------------------------------------------
        #
        # Observado en produccion:
        #
        #   2026-08-11  Alvaro Fidalgo
        #               publicado 1.183.812 / valor 1.060.000
        #               -> HTTP 204, renovacion OK
        #
        #   2026-08-16  Yeray
        #               publicado 1.941.001 / valor 1.950.000
        #               -> HTTP 400, renovacion rechazada
        #
        # La unica diferencia medible es que Yeray estaba
        # publicado POR DEBAJO de su valor de mercado: su precio
        # habia subido despues de publicarlo.
        #
        # Es una hipotesis con dos observaciones, no una certeza.
        # Por eso la correccion es conservadora: subimos el
        # precio al valor de mercado cuando se ha quedado corto.
        # Nunca lo bajamos. En el peor caso la renovacion vuelve
        # a fallar y el backoff la aparta; en el mejor, deja de
        # fallar. Pedir mas dinero nunca nos perjudica.
        market_value = int(
            (
                (
                    fresh_listing.get(
                        "listing",
                        {},
                    )
                    or {}
                ).get(
                    "player",
                    {},
                )
                or {}
            ).get(
                "price",
                0,
            )
            or 0
        )

        renewal_pricing = (
            resolve_renewal_price(
                listed_price=
                    listed_price,

                market_value=
                    market_value,
            )
        )

        renewal_price = (
            renewal_pricing[
                "renewal_price"
            ]
        )

        price_raised = (
            renewal_pricing[
                "price_raised"
            ]
        )

        # EL PROTEGIDO NO GASTA LA VUELTA (04/11/2026): se importa ANTES
        # de escribir, para que nada despues del envio pueda lanzar. Si no
        # se pudiera importar, la salida de siempre.
        try:
            from src.analysis.el_protegido_no_gasta_la_vuelta import (
                la_que_frena_el_escritor,
            )

        except Exception:                           # noqa: BLE001
            la_que_frena_el_escritor = None

        writer = BiwengerWriteClient()

        result = (
            writer.list_player_for_sale(
                player_id=
                    int(
                        player_id
                    ),

                price=
                    renewal_price,

                execute=True,
            )
        )

        success = bool(
            result.get(
                "success",
                False,
            )
        )

        salida = {
            "action":
                action,

            "status":
                (
                    "LISTING_RENEWED"
                    if success
                    else "FAILED"
                ),

            "reason":
                (
                    (
                        "Publicacion renovada usando POST /market."
                        if success
                        else
                        "Biwenger no confirmo la renovacion."
                    )
                    + (
                        f" Precio subido de {listed_price} a "
                        f"{renewal_price} para no publicar por "
                        "debajo del valor de mercado."
                        if price_raised
                        else ""
                    )
                ),

            "write_performed":
                True,

            "success":
                success,

            "http_status":
                result.get(
                    "http_status"
                ),

            "response":
                result.get(
                    "response"
                ),

            "player_id":
                int(
                    player_id
                ),

            "listed_price":
                listed_price,

            "renewal_price":
                renewal_price,

            "market_value":
                market_value,

            "price_raised_to_market_value":
                price_raised,

            "revalidation_snapshot":
                fresh_snapshot_file,

            "listing":
                fresh_listing,
        }

        # EL PROTEGIDO NO GASTA LA VUELTA (04/11/2026). El 04/11 la
        # guarda del escritor freno la renovacion de Boye (en `proteger`)
        # sin enviar nada, y aqui salia «Biwenger no confirmo»,
        # `write_performed: True` y backoff: la vuelta perdia su unica
        # escritura. Encendido, lo frenado es BLOCKED, con su `blocked`,
        # y no es escritura. Apagado (o enviado), `salida` tal cual.
        if la_que_frena_el_escritor is None:
            return salida

        return la_que_frena_el_escritor(
            salida,
            result,
        )

    # ========================================================
    # COMPRA ESPECULATIVA - LIVE CONTROLADO
    # ========================================================

    if action == SPECULATION_BUY_ACTION:

        data = (
            decision.get(
                "data",
                {},
            )
            or {}
        )

        requested_player = (
            data.get(
                "player",
                {},
            )
            or {}
        )

        requested_player_id = (
            requested_player.get(
                "id"
            )
        )

        if requested_player_id is None:

            return build_noop_result(
                decision=decision,
                status="INVALID_SPECULATION_PLAYER",
                reason=(
                    "Compra especulativa bloqueada: "
                    "falta player_id."
                ),
                success=False,
            )

        # LA ORDEN DEL GESTOR (17/10/2026): los `no_pujar` tampoco los
        # puja esta rama. `vetados` se escribio para que la subasta y el
        # carril ni lo intenten y esta se quedo fuera: tras vetar a Manu
        # Sanchez volvio a pujar por el cada hora, y solo la paro el
        # colchon. Con la orden apagada, `vetados` viene vacio.
        from src.actions.la_orden_del_gestor import vetados as _vetados

        try:
            requested_player_id = int(requested_player_id)
        except (TypeError, ValueError, OverflowError):

            return build_noop_result(
                decision=decision,
                status="INVALID_SPECULATION_PLAYER",
                reason=(
                    "Compra especulativa bloqueada: "
                    "el player_id no vale."
                ),
                success=False,
            )

        if requested_player_id in _vetados():

            return build_noop_result(
                decision=decision,
                status="SPECULATION_VETADA_POR_LA_ORDEN",
                reason=(
                    "La orden del gestor lo tiene en `no_pujar`."
                ),
                success=True,
            )

        # ----------------------------------------------------
        # READ-BEFORE-WRITE
        # ----------------------------------------------------

        try:

            (
                fresh_snapshot_file,
                fresh_snapshot,
            ) = refresh_snapshot_for_write_revalidation()

        except Exception as error:

            return build_noop_result(
                decision=decision,
                status="SPECULATION_REVALIDATION_REFRESH_FAILED",
                reason=(
                    "No se pudo obtener snapshot fresco antes "
                    f"de pujar: {type(error).__name__}: {error}"
                ),
                success=False,
            )

        fresh_board = (
            build_speculation_board(
                fresh_snapshot
            )
        )

        fresh_budget = (
            fresh_board.get(
                "budget",
                {},
            )
            or {}
        )

        # Saldo negativo.
        #
        # Esta rama exigia saldo positivo y punto, aunque el motor
        # de presupuesto autorizase la operacion. Era un bloqueo
        # de mas: en Biwenger se puede operar en negativo y sanear
        # antes del inicio de jornada, y el juego mismo dice hasta
        # donde -maximumBid-.
        #
        # "balance >= 0" no es una comprobacion de seguridad, es
        # una aproximacion tosca a una. La de verdad la hace
        # calculate_speculation_budget, que con saldo negativo
        # exige SOLVENCY_GUARANTEE cubierta, ventana de deuda
        # abierta, permiso temporal vigente y margen dentro de
        # MAX_SAFE_DEBT. Cuatro condiciones en vez de una, y todas
        # miran si podremos pagar, que es lo que importaba.
        #
        # Asi que en vez de vetar el saldo negativo, se exige que
        # el motor lo haya autorizado explicitamente.
        fresh_balance = int(
            fresh_budget.get(
                "balance",
                0,
            )
            or 0
        )

        fresh_mode = str(
            fresh_budget.get(
                "mode",
                "",
            )
            or ""
        )

        if (
            fresh_balance < 0
            and fresh_mode not in {"DEBT", "CASH_AND_DEBT"}
        ):

            return {
                **build_noop_result(
                    decision=decision,
                    status="SPECULATION_NEGATIVE_BALANCE_BLOCK",
                    reason=(
                        "Saldo negativo y el presupuesto no viene "
                        "de una via de deuda autorizada "
                        f"(modo={fresh_mode or 'desconocido'})."
                    ),
                    success=True,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
                "speculation":
                    fresh_board,
            }

        if not fresh_budget.get(
            "enabled",
            False,
        ):

            return {
                **build_noop_result(
                    decision=decision,
                    status="SPECULATION_BUDGET_DISABLED",
                    reason=(
                        fresh_budget.get(
                            "reason",
                            "El presupuesto especulativo ya no esta habilitado.",
                        )
                    ),
                    success=True,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
                "speculation":
                    fresh_board,
            }

        fresh_player = next(
            (
                player
                for player in (
                    fresh_board.get(
                        "executable_buys",
                        [],
                    )
                    or []
                )
                if int(
                    player.get(
                        "id",
                        0,
                    )
                    or 0
                )
                == int(
                    requested_player_id
                )
            ),
            None,
        )

        # ----------------------------------------------------
        # DE QUIEN ES EL OBJETIVO
        # ----------------------------------------------------
        #
        # Esta puerta exigia que el jugador figurase en
        # `executable_buys`, que es la lista del scoring antiguo.
        #
        # Con ella puesta daba igual que el orchestrator mandase
        # el objetivo del tablero de adquisicion: si el scoring
        # antiguo no lo habia elegido, el executor lo rechazaba.
        # El analista mandaba y el executor solo obedecia al
        # becario.
        #
        # Cuando el objetivo viene del tablero de adquisicion se
        # revalida por su cuenta -sigue en mercado, precio, suelo
        # del vendedor, presupuesto y sin puja duplicada- en vez
        # de pedirle permiso a la lista antigua.
        target_source = str(
            data.get(
                "target_source",
                "SPECULATION_SCORING",
            )
        )

        from_acquisition = (
            target_source == "ACQUISITION_BOARD"
        )

        if fresh_player is None and from_acquisition:

            catalogo = (
                (
                    (
                        fresh_snapshot.get("catalog")
                        or {}
                    ).get("data")
                    or {}
                ).get("players")
                or {}
            )

            if isinstance(catalogo, dict):
                catalogo = list(catalogo.values())

            ficha_catalogo = next(
                (
                    ficha
                    for ficha in catalogo
                    if isinstance(ficha, dict)
                    and int(ficha.get("id", 0) or 0)
                    == int(requested_player_id)
                ),
                None,
            )

            if ficha_catalogo is not None:

                # La ficha del catalogo no trae `ownership_state`:
                # ese campo lo pone el tablero antiguo. Sin
                # ponerlo aqui, la comprobacion de mas abajo
                # comparaba None contra "EN_MERCADO" y bloqueaba
                # SIEMPRE al objetivo del tablero de adquisicion.
                #
                # Paso el 16/08/2026 a las 20:03: el filtro de
                # pujas vivas hizo bien su trabajo, aparto a Yusi
                # y eligio a Castrin, y el executor respondio
                # "ya no esta disponible en el mercado" con
                # Castrin publicado en el mercado.
                en_venta = {
                    int(
                        (venta.get("player") or {}).get("id")
                        or 0
                    )
                    for venta in (
                        (
                            fresh_snapshot.get("market")
                            or {}
                        ).get("sales")
                        or []
                    )
                }

                fresh_player = {
                    **ficha_catalogo,
                    "ownership_state": (
                        "EN_MERCADO"
                        if int(requested_player_id) in en_venta
                        else "NO_DISPONIBLE"
                    ),
                }

        if fresh_player is None:

            return {
                **build_noop_result(
                    decision=decision,
                    status="SPECULATION_NO_LONGER_EXECUTABLE",
                    reason=(
                        "El jugador ya no aparece ni en el "
                        "tablero fresco ni en el catalogo."
                    ),
                    success=True,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
                "speculation":
                    fresh_board,
            }

        if fresh_player.get(
            "ownership_state"
        ) != "EN_MERCADO":

            return {
                **build_noop_result(
                    decision=decision,
                    status="SPECULATION_PLAYER_NOT_ON_MARKET",
                    reason=(
                        "El objetivo especulativo ya no esta "
                        "disponible en el mercado."
                    ),
                    success=True,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
                "speculation":
                    fresh_board,
            }

        # DEDUPLICACION: una puja viva por este jugador significa
        # que ya comprometimos ese dinero. Volver a pujar duplica
        # el compromiso sin que el saldo lo refleje, porque la
        # puja no se resuelve hasta el cierre de mercado.
        puja_viva = (
            find_own_pending_bid(
                snapshot=
                    fresh_snapshot,

                player_id=
                    int(
                        requested_player_id
                    ),
            )
        )

        if puja_viva is not None:

            return {
                **build_noop_result(
                    decision=decision,
                    status="SPECULATION_BID_ALREADY_PENDING",
                    reason=(
                        f"Ya existe una puja nuestra viva por "
                        f"este jugador "
                        f"(oferta {puja_viva.get('id')}, "
                        f"{puja_viva.get('amount')} EUR). "
                        f"No se duplica."
                    ),
                    success=True,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
                "speculation":
                    fresh_board,
                "existing_bid":
                    puja_viva,
            }

        market_sales = (
            fresh_snapshot.get(
                "market",
                {},
            ).get(
                "sales",
                [],
            )
            or []
        )

        fresh_sale = next(
            (
                sale
                for sale in market_sales
                if int(
                    (
                        sale.get(
                            "player",
                            {},
                        )
                        or {}
                    ).get(
                        "id",
                        0,
                    )
                    or 0
                )
                == int(
                    requested_player_id
                )
            ),
            None,
        )

        if fresh_sale is None:

            return {
                **build_noop_result(
                    decision=decision,
                    status="SPECULATION_MARKET_SALE_NOT_FOUND",
                    reason=(
                        "El jugador parece estar en mercado, "
                        "pero no se encontro su venta fresca."
                    ),
                    success=False,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
            }

        # ----------------------------------------------------
        # SUELO DEL VENDEDOR
        # ----------------------------------------------------
        #
        # El 16/08/2026 Pepe pujo 480.000 EUR por Iker Munoz.
        # Pollo17 lo tenia publicado a 1.370.000. La puja se
        # acepto -Biwenger la admite- pero no puede ganar jamas:
        # esta un 185 % por debajo de lo que pide el dueno. Y
        # mientras vive, descuenta 480.000 de la puja maxima.
        #
        # El fallo estaba justo aqui: se tenia la venta fresca
        # delante (`fresh_sale`) y se cogia el precio del
        # CATALOGO en vez del precio PEDIDO.
        #
        # En las ventas del Computer los dos coinciden, por eso
        # no se habia notado. En las de rivales no: de 32 ventas
        # de rivales ese dia, las primas iban del -2 % al +185 %.
        listed_price = int(
            fresh_sale.get(
                "price",
                0,
            )
            or 0
        )

        catalog_price = int(
            fresh_player.get(
                "price",
                0,
            )
            or 0
        )

        # La puja recomendada por el tablero de adquisicion ya
        # esta calculada contra la participacion medida de cada
        # rival: pujar el minimo cuando hay tres rivales activos
        # es regalar la subasta.
        #
        # Nunca por debajo de lo que pide el vendedor, y nunca
        # por debajo del valor de catalogo.
        recommended_bid = int(
            data.get(
                "recommended_bid",
                0,
            )
            or 0
        )

        bid_amount = max(
            catalog_price,
            listed_price,
            recommended_bid,
        )

        seller = (
            fresh_sale.get(
                "user"
            )
            or {}
        )

        if listed_price > catalog_price:

            datos = decision.get("data") or {}

            # Mismo criterio que abajo: el limite que se aplica es
            # el de la via por la que se decidio la puja.
            via_xi = str(
                datos.get("intent")
                or (datos.get("acquisition_target") or {}).get(
                    "intent"
                )
                or ""
            ).upper() == "XI_UPGRADE"

            bolsillo = (
                datos.get("acquisition_budget") or {}
                if via_xi
                else {}
            )

            if not bolsillo.get("enabled"):
                bolsillo = datos.get("budget") or {}

            authorised = int(
                bolsillo.get(
                    "single_operation_limit",
                    0,
                )
                or 0
            )

            if authorised > 0 and bid_amount > authorised:

                return {
                    **build_noop_result(
                        decision=decision,
                        status="SPECULATION_ABOVE_SELLER_FLOOR",
                        reason=(
                            f"{seller.get('name') or 'El vendedor'} "
                            f"pide {listed_price:,} EUR y el "
                            f"jugador vale {catalog_price:,}. "
                            f"Pujar por debajo de lo que pide no "
                            f"puede ganar, y pagar lo que pide "
                            f"supera el limite autorizado de "
                            f"{authorised:,} EUR."
                        ).replace(",", "."),
                        success=True,
                    ),
                    "revalidation_snapshot":
                        fresh_snapshot_file,
                    "listed_price":
                        listed_price,
                    "catalog_price":
                        catalog_price,
                }

        if bid_amount <= 0:

            return {
                **build_noop_result(
                    decision=decision,
                    status="SPECULATION_INVALID_BID_AMOUNT",
                    reason=(
                        "El precio fresco del jugador no es valido."
                    ),
                    success=False,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
            }

        # ----------------------------------------------------
        # CONTRA QUE PRESUPUESTO SE REVALIDA (21/08/2026)
        # ----------------------------------------------------
        #
        # Aqui se comprobaba SIEMPRE contra el presupuesto de
        # especulacion. Una puja para mejorar el once decidida con
        # el presupuesto de fichajes -mucho mayor- llegaba a esta
        # linea y se caia sola con SPECULATION_BUDGET_CHANGED.
        #
        # El presupuesto se elige por la misma via por la que se
        # decidio la puja. Es lectura fresca igual que antes: sale
        # del tablero recien construido, no del que viajaba en la
        # decision.
        intento = str(
            (
                (decision.get("data") or {}).get("intent")
                or (
                    (decision.get("data") or {}).get(
                        "acquisition_target"
                    )
                    or {}
                ).get("intent")
                or ""
            )
        ).upper()

        if intento == "XI_UPGRADE":

            presupuesto_via = (
                fresh_board.get("acquisition_budget")
                or {}
            )

            # Si el presupuesto de fichajes no esta disponible o
            # viene bloqueado, se vuelve al de especulacion. Mas
            # estrecho, pero nunca sin techo.
            if not presupuesto_via.get("enabled"):
                presupuesto_via = fresh_budget

        else:
            presupuesto_via = fresh_budget

        single_limit = int(
            presupuesto_via.get(
                "single_operation_limit",
                0,
            )
            or 0
        )

        total_budget = int(
            presupuesto_via.get(
                "total_budget",
                0,
            )
            or 0
        )

        # Lo que queda despues de descontar las pujas vivas de
        # ciclos anteriores. Comparar contra total_budget dejaba
        # pasar una puja nueva cada 30 minutos sobre el mismo
        # presupuesto entero.
        available_budget = int(
            presupuesto_via.get(
                "available_budget",
                total_budget,
            )
            or 0
        )

        if (
            bid_amount > single_limit
            or
            bid_amount > total_budget
            or
            bid_amount > available_budget
        ):

            return {
                **build_noop_result(
                    decision=decision,
                    status="SPECULATION_BUDGET_CHANGED",
                    reason=(
                        "El precio fresco ya no cabe dentro "
                        "del presupuesto especulativo."
                    ),
                    success=True,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
                "speculation":
                    fresh_board,
            }

        # ================================================
        # EL DESVIO, LA ULTIMA CAPA (13/09/2026)
        # ================================================
        #
        #     "Pollo se llevo a Natan por 7 euros. Eso es que sabe
        #      que Pepe puja a 0 o a 5 clavaos."
        #
        #     La curva de primas se publica en `status.json` y el
        #     precio de mercado lo ve toda la liga: con esos dos
        #     datos se enumera nuestro conjunto de pujas
        #     candidatas con una calculadora.
        #
        #     Va AQUI, despues de que el motor haya decidido y
        #     despues de que el presupuesto haya dado el visto
        #     bueno, por dos motivos:
        #
        #       - la matematica de `optimal_bid` no se toca;
        #       - el techo que se le pasa ya lleva dentro los tres
        #         limites que acaban de comprobarse, asi que el
        #         desvio no puede provocar el rechazo que la linea
        #         de arriba acaba de evitar.
        techo_desvio = min(
            valor
            for valor in (
                single_limit,
                total_budget,
                available_budget,
            )
            if valor > 0
        ) if any(
            valor > 0
            for valor in (single_limit, total_budget, available_budget)
        ) else bid_amount

        desvio = apply_bid_jitter(
            bid_amount,
            catalog_price or listed_price or bid_amount,
            ceiling=techo_desvio,
            player_id=requested_player_id,
            matchday=_jornada_para_el_desvio(
                fresh_snapshot,
                decision,
            ),
        )

        bid_amount = int(desvio["bid"])

        # UN SOLO COLCHON (17/10/2026). Este presupuesto autoriza deuda
        # hasta MAX_SAFE_DEBT y no ve las pujas de la ronda, los chollos
        # ni la mejora: pujo 1.778.494 por Manu Sanchez con la caja en
        # -432.317. Con la cartera y `BORDALAS_UN_SOLO_COLCHON`, la puja
        # tiene que caber en el colchon de la cartera, y cuenta entera.
        from src.actions.la_ronda_de_la_manana import (
            cabe_en_el_colchon,
            la_puerta_de_sube,
            un_solo_colchon_activo,
        )

        # SOLO SI SUBE (17/10/2026): con `BORDALAS_EL_MOTOR_VIEJO_SOLO_SI_SUBE`,
        # solo por el que sube de verdad hoy en la foto fresca (la vara de
        # la mejora). Lo que bajaba el dia de la puja dejo -716.045.
        no_sube = la_puerta_de_sube(fresh_snapshot, requested_player_id)

        if no_sube is not None:

            return {
                **build_noop_result(
                    decision=decision,
                    status=no_sube,
                    reason=(
                        "No sube de verdad hoy: el motor viejo solo "
                        "puja por el que sube."
                    ),
                    success=True,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
            }

        if un_solo_colchon_activo():

            colchon = cabe_en_el_colchon(
                fresh_snapshot,
                requested_player_id,
                bid_amount,
            )

            if not colchon["cabe"]:

                return {
                    **build_noop_result(
                        decision=decision,
                        status="SPECULATION_SIN_COLCHON",
                        reason=(
                            f"La puja de {bid_amount:,} EUR no cabe "
                            f"en el colchon de la cartera "
                            f"({colchon['colchon']})."
                        ).replace(",", "."),
                        success=True,
                    ),
                    "revalidation_snapshot":
                        fresh_snapshot_file,
                    "colchon":
                        colchon,
                }

        # LA HUCHA (02/11/2026, `src/analysis/la_hucha.py`). El colchon
        # cuenta el 92 % de la cartera y el presupuesto de fichar, deuda:
        # un solo XI_UPGRADE se podria gastar la hucha entera. Con
        # `BORDALAS_LA_HUCHA` y la hucha activa, la puja tiene que caber
        # en lo libre de la foto fresca (sin credito ni exencion: es una
        # compra sin venta emparejada). Apagada, None y nada cambia.
        from src.analysis.la_hucha import frena_la_especulacion

        sin_hucha = frena_la_especulacion(
            fresh_snapshot,
            requested_player_id,
            bid_amount,
        )

        if sin_hucha is not None:

            return {
                **build_noop_result(
                    decision=decision,
                    status="SPECULATION_SIN_HUCHA",
                    reason=(
                        f"La puja de {bid_amount:,} EUR tocaria la "
                        f"hucha (libre "
                        f"{(sin_hucha.get('hucha') or {}).get('libre')})."
                    ).replace(",", "."),
                    success=True,
                ),
                "revalidation_snapshot":
                    fresh_snapshot_file,
                "hucha":
                    sin_hucha,
            }

        seller = (
            fresh_sale.get(
                "user",
                {},
            )
            or {}
        )

        seller_user_id = (
            seller.get(
                "id"
            )
        )

        # Computer / mercado general puede no tener seller id.
        if seller_user_id is not None:

            try:
                seller_user_id = int(
                    seller_user_id
                )
            except (
                TypeError,
                ValueError,
            ):
                seller_user_id = None

        writer = (
            BiwengerWriteClient()
        )

        result = (
            writer.place_bid(
                player_id=
                    int(
                        requested_player_id
                    ),

                amount=
                    int(
                        bid_amount
                    ),

                seller_user_id=
                    seller_user_id,

                execute=
                    True,
            )
        )

        success = bool(
            result.get(
                "success",
                False,
            )
        )

        # El libro de pujas. Apunta que pusimos y con que expectativa,
        # para poder cerrarlo despues contra el tablon y saber por
        # cuanto nos ganan. Hoy nadie comprueba si el 83 % de la
        # columna GANAR se cumple: esto es lo que lo hara comprobable.
        #
        # Fase observador: no decide nada. Y blindado, porque una
        # escritura ya confirmada por Biwenger no puede caerse por un
        # fallo apuntandola.
        if success:

            try:
                from src.intelligence.bid_outcome_ledger import (
                    record_bid,
                )

                fila = (
                    data.get(
                        "acquisition_target"
                    )
                    or {}
                )

                record_bid(
                    int(requested_player_id),
                    int(bid_amount),
                    player_name=fresh_player.get("name"),
                    our_value=fila.get("our_value"),
                    win_probability=fila.get("win_probability"),
                    market_price=fila.get("market_price"),
                    recommended_bid=recommended_bid,
                    intent=(
                        data.get("intent")
                        or fila.get("intent")
                    ),
                    target_source=data.get("target_source"),
                    seller_user_id=seller_user_id,

                    # El ritmo con el que se decidio comprar. Sin
                    # esto no se podra saber si la regla nueva
                    # funciono.
                    market_rate_percent_per_day=(
                        (fila.get("market_gate") or {}).get(
                            "rate_percent_per_day"
                        )
                    ),
                    market_gate=(
                        (fila.get("market_gate") or {}).get("gate")
                    ),
                    trend_days=(
                        (fila.get("market_gate") or {}).get(
                            "trend_days"
                        )
                    ),
                )

            except Exception:
                pass

        return {
            "action":
                action,

            "status":
                (
                    "SPECULATION_BID_PLACED"
                    if success
                    else "FAILED"
                ),

            "reason":
                (
                    f"Puja especulativa por "
                    f"{fresh_player.get('name')} tras "
                    "revalidacion fresca."
                    if success
                    else
                    "Biwenger no confirmo la puja especulativa."
                ),

            "write_performed":
                True,

            "success":
                success,

            "http_status":
                result.get(
                    "http_status"
                ),

            "response":
                result.get(
                    "response"
                ),

            "player":
                fresh_player,

            "player_id":
                int(
                    requested_player_id
                ),

            "bid_amount":
                int(
                    bid_amount
                ),

            # De que motor salio el objetivo. Si algun dia
            # aparece SPECULATION_SCORING es que el tablero de
            # adquisicion fallo y volvimos a la lista antigua.
            "target_source":
                target_source,

            "seller_user_id":
                seller_user_id,

            "revalidation_snapshot":
                fresh_snapshot_file,

            "speculation":
                fresh_board,
        }

    # ========================================================
    # GUARDAR XI
    # ========================================================

    if action == "SAVE_LINEUP":

        # EL ONCE NO SE TOCA EN JUEGO (21/11/2026)
        #
        #     Con el interruptor encendido y una ronda en juego, el once
        #     no se guarda: valdria para los partidos que quedan de esa
        #     ronda. Sin escritura y sin castigo; el plan ya no deberia
        #     proponerlo (`el_once_no_se_toca_en_juego`).
        no_se_toca = _el_once_no_se_toca()

        if no_se_toca:

            return build_noop_result(
                decision=
                    decision,

                status=
                    "ROUND_IN_PROGRESS",

                reason=
                    no_se_toca,

                success=
                    True,
            )

        monitor = (
            (
                decision.get(
                    "data",
                    {},
                )
                or {}
            )
            .get(
                "lineup_monitor",
                {},
            )
            or {}
        )

        lineup = (
            monitor.get(
                "lineup",
                {},
            )
            or {}
        )

        selected = (
            lineup.get(
                "selected",
                [],
            )
            or []
        )

        if len(
            selected
        ) != 11:

            return {
                "action":
                    action,

                "status":
                    "BLOCKED_INCOMPLETE_LINEUP",

                "reason":
                    "El XI no contiene exactamente 11 jugadores.",

                "write_performed":
                    False,

                "success":
                    False,

                "http_status":
                    None,

                "response":
                    None,
            }

        # EL ONCE QUE SE PUEDE ESCRIBIR (31/10/2026)
        #
        #     Un once con menos de 11 alineables sin aviso pasa SOLO si
        #     trae la marca del once que se puede escribir y cada dudoso
        #     dentro es alineable y va autorizado: un Dios en duda, o los
        #     menos dudosos posibles cuando ningun dibujo se llena sin
        #     ellos (`el_once_que_se_puede_escribir.admite`). Sin la marca
        #     -interruptor apagado- el bloqueo de siempre.
        if int(
            lineup.get(
                "playable_count",
                0,
            )
            or 0
        ) < 11 and not _el_once_se_puede_escribir(lineup):

            return {
                "action":
                    action,

                "status":
                    "BLOCKED_INVALID_LINEUP",

                "reason": (
                    "El XI contiene 11 nombres, pero no "
                    "11 jugadores validos para la jornada."
                ),

                "write_performed":
                    False,

                "success":
                    False,

                "http_status":
                    None,

                "response":
                    None,
            }

        player_ids = [
            int(
                player[
                    "id"
                ]
            )

            for player in selected
        ]

        formation = (
            lineup.get(
                "formation_name"
            )
        )

        if not formation:

            return {
                "action":
                    action,

                "status":
                    "INVALID_FORMATION",

                "reason":
                    "La formacion no esta disponible.",

                "write_performed":
                    False,

                "success":
                    False,

                "http_status":
                    None,

                "response":
                    None,
            }

        writer = (
            BiwengerWriteClient()
        )

        result = (
            writer.save_lineup(
                player_ids=
                    player_ids,

                formation=
                    formation,

                reserve_ids=
                    [],

                execute=
                    True,
            )
        )

        # CADA ESCRITURA DEJA RASTRO (19/09/2026)
        #
        #     Biwenger no devuelve id al guardar una alineacion,
        #     asi que la identidad es la HUELLA de lo que se
        #     envio —los once y la formacion—, no la hora. Dos
        #     guardados identicos son el mismo hecho; uno con
        #     otra formacion es otro.
        try:
            from src.actions.el_rastro import apuntar_escritura

            apuntar_escritura(
                "alineacion",
                resultado=result,
                contenido={
                    "player_ids": sorted(
                        int(x) for x in (player_ids or [])
                    ),
                    "formation": formation,
                },
                extra={
                    "formation": formation,
                    "player_ids": list(player_ids or []),
                },
            )

        except Exception:                           # noqa: BLE001
            pass

        success = bool(
            result.get(
                "success",
                False,
            )
        )

        if success:

            save_lineup_monitor_state(
                lineup
            )

            # ================================================
            # DESPUES DE ESCRIBIR, VOLVER A LEER (20/08/2026)
            # ================================================
            #
            #     "Creo que sí lo ha ajustado, pero ¿por qué
            #      sigue saliendo el mensaje?"
            #
            # Porque el aviso se pintaba con la foto de ANTES de
            # escribir. El ciclo baja un snapshot al empezar,
            # escribe el XI, y `build_dashboard` lee ese mismo
            # snapshot, en el que Biwenger todavia tiene el once
            # viejo. Resultado: el cartel rojo aguanta un ciclo
            # entero despues de haberlo arreglado.
            #
            # Las otras escrituras -pujas, ofertas, ventas- ya
            # refrescaban. El XI era la unica que no, asi que era
            # la unica que se desmentia a si misma en pantalla.
            #
            # Blindado: si el refresco falla, la escritura sigue
            # siendo buena. Lo unico que se pierde es que el
            # cartel tarde un ciclo mas, que es justo como estaba
            # hasta hoy.
            try:
                refresh_snapshot_for_write_revalidation()

            except Exception as error:              # noqa: BLE001
                print(
                    "XI guardado, pero no se pudo releer "
                    f"Biwenger despues ({error}). El aviso del "
                    "dashboard puede tardar un ciclo en "
                    "apagarse."
                )

        return {
            "action":
                action,

            "status":
                (
                    "LINEUP_SAVED"
                    if success
                    else "FAILED"
                ),

            "reason":
                "Actualizacion del XI recomendado.",

            "write_performed":
                True,

            "success":
                success,

            "http_status":
                result.get(
                    "http_status"
                ),

            "response":
                result.get(
                    "response"
                ),

            "formation":
                formation,

            "player_ids":
                player_ids,
        }

    return {
        "action":
            action,

        "status":
            "UNSUPPORTED_AUTOPILOT_ACTION",

        "reason": (
            "Esta accion aun no tiene executor LIVE "
            "dentro del Autopilot v3."
        ),

        "write_performed":
            False,

        "success":
            False,

        "http_status":
            None,

        "response":
            None,
    }
