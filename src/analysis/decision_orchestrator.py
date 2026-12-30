import copy

from src.actions.franchise_autopilot import (
    build_franchise_autopilot_state,
)

from src.analysis.computer_offer_reroll_engine import (
    build_computer_offer_reroll_board,
)

from src.analysis.accept_before_expiry_safety_engine import (
    build_accept_before_expiry_safety_board,
)

from src.analysis.market_listing_lifecycle_engine import (
    build_market_listing_lifecycle_board,
)

from src.analysis.lineup_monitor import (
    build_lineup_monitor_state,
)

from src.analysis.liquidity_manager import (
    build_liquidity_state,
)

from src.analysis.offer_analyzer import (
    build_offer_board,
)

from src.analysis.offer_decision_engine import (
    build_offer_decision_board,
)

from src.analysis.portfolio_roi_engine import (
    build_portfolio_roi_board,
)

from src.analysis.solvency_engine import (
    build_solvency_state,
    build_t15_solvency_forecast,
    evaluate_purchase_at_t15,
)

from src.analysis.speculation_engine import (
    build_speculation_board,
)

from src.analysis.action_failure_backoff import (
    apply_backoff_to_candidates,
)

# Los minimos por posicion para poder alinear. Se leen de donde
# ya estaban en vez de escribirlos otra vez aqui: dos listas de
# minimos que se separan es como se acaba vendiendo al ultimo
# portero con la bendicion de un guardarrail.
from src.analysis.sales_analyzer import (
    MIN_POSITION_COUNTS,
)


PRIORITY = {
    # Barrera temporal absoluta.
    "ROUND_LOCK": 2000,

    # Emergencias reales antes de T-15.
    "EMERGENCY_SOLVENCY": 1100,
    "EMERGENCY_LINEUP": 1080,
    "HARD_SAFETY": 1040,

    # Fases previas.
    "SOLVENCY_FINALIZATION": 1010,
    "LINEUP_UPDATE_EMERGENCY": 1000,
    "LINEUP_VERY_HIGH": 980,
    "LINEUP_UPDATE_VERY_HIGH": 975,
    "SOLVENCY_HIGH_ATTENTION": 960,
    "LINEUP_HIGH": 940,
    "LINEUP_UPDATE_HIGH": 935,
    "FRANCHISE_ACTION": 900,
    "FRANCHISE_WAIT": 880,
    "LINEUP_MODERATE": 820,
    "LINEUP_UPDATE_MODERATE": 835,
    "SOLVENCY_PREPARATION": 780,
    "LINEUP_UPDATE_LOW": 760,
    "LINEUP_LOW": 700,
    # Una publicacion a punto de caducar si es urgente: la
    # perdemos en menos de RENEW_URGENT_HOURS.
    "MARKET_LISTING_RENEW_URGENT": 690,

    "INCOMING_OFFERS": 650,
    "COMPUTER_OFFER_REROLL_WATCH": 670,
    "ACCEPT_EXPIRY_WATCH": 665,
    "ACCEPT_EXPIRY_URGENT": 680,
    "PLAYER_RISK_EXIT": 600,
    "LIQUIDITY_MAINTENANCE": 550,
    "SOLVENCY_NORMAL": 500,
    "SPECULATION_BUY": 400,

    # Renovar una publicacion con horas de vida por delante NO
    # es urgente y NO debe adelantar a una puja.
    #
    # El mercado Computer se resetea una vez al dia: la puja que
    # no se hace hoy se pierde para siempre. La publicacion, en
    # cambio, tiene decenas de ciclos por delante y sube a
    # MARKET_LISTING_RENEW_URGENT en cuanto de verdad corre
    # peligro.
    "MARKET_LISTING_RENEW": 350,

    "SPECULATION_WATCH": 300,
    "IDLE": 0,

    # UN AVISO, NO UNA ACCION (19/09/2026)
    #
    #     Por DEBAJO de IDLE, y a proposito. `IDLE` se anade
    #     siempre, y `decision = candidates[0]` sale de una lista
    #     ordenada por prioridad descendente: con -1 esto no
    #     puede presidir el panel NUNCA, por construccion y no
    #     por suerte.
    #
    #     Es la condicion que se pidio: un candidato bloqueado
    #     tiene que VERSE, no tiene que MANDAR. Las vueltas
    #     tranquilas seguiran diciendo IDLE.
    #
    #     No es "menos urgente que no hacer nada": es que no es
    #     una accion. Es la explicacion de por que falta una.
    "PUJA_BLOQUEADA": -1,
}


# ============================================================
# FEATURE FLAGS
# ============================================================

# Todavia permanece desactivado hasta terminar la validacion
# del Orchestrator corregido.
ENABLE_LIVE_COMPUTER_REROLL = True

# Renovacion automatica de publicaciones del mercado.
# Observer hasta validar el lifecycle completo.
ENABLE_LIVE_MARKET_LISTING_RENEW = True

# Aceptacion automatica SOLO para clusters criticos y urgentes.
# El executor hace read-before-write y revalidacion completa.
ENABLE_LIVE_ACCEPT_BEFORE_EXPIRY = True

# Compra especulativa LIVE conservadora:
# solo con saldo positivo y candidato ejecutable.
# El executor refresca y recalcula antes de pujar.
ENABLE_LIVE_SPECULATION_BUY = True


LOCK_PHASES = {
    "ROUND_LOCKED",
    "ROUND_TRANSITION_LOCK",
}


RISKY_PHASES = {
    "FINALIZATION",
    "HARD_SAFETY",
    "ROUND_LOCKED",
    "ROUND_TRANSITION_LOCK",
}


def _euros(value) -> str:
    """
    Un importe legible en castellano, sin tocar el resto del texto.

    Existe porque la primera version formateaba la frase entera y
    despues hacia `.replace(",", ".")` para pasar los miles al
    formato de aqui. Eso tambien se llevaba por delante las comas
    de la prosa que viene detras, en `reasons`, que es justo la
    parte que explica POR QUE se cobra esa oferta.
    """

    try:
        importe = int(value or 0)

    except (TypeError, ValueError):
        return "? EUR"

    return f"{importe:,}".replace(",", ".") + " EUR"


COLLECTABLE_DECISIONS = {
    "ACCEPT_NOW",
    "ACCEPT_FOR_SOLVENCY",
}


def position_floor_lookup(snapshot: dict | None, balance=None) -> dict:
    """
    Por cada jugador nuestro, si venderlo dejaria su posicion por
    debajo del minimo para poder alinear.

    POR QUE HACE FALTA AQUI (18/08/2026)

        La puntuacion de venta mira el exceso de plantilla, pero
        solo para SUMAR: "hay margen en esta posicion", +15. No
        resta nada cuando no hay margen. Es un premio, no un
        freno.

        Mientras nadie cobraba solo, daba igual. Desde hoy Pepe
        acepta ofertas por su cuenta, y la primera cola que salio
        tenia un portero dentro. Con dos porteros venderlo es
        correcto; con uno, nos quedamos sin poder alinear.

        El camino de aceptar por caducidad si consulta el
        guardarrail de posiciones. El de cobrar, recien abierto,
        no consultaba nada.

    EL MOTOR VIEJO MIRA EL PLAZO (30/12/2026): encendido, un sancionado o
    un lesionado no cubre su puesto en el proximo plazo y no cuenta para
    el minimo (el 25/12 contaba Abde, sancionado, y se vendio a Marc
    Santos con tres defensas sanos). Vender a un sano se mira con los
    sanos; vender al que no llega, con la cuenta de siempre (venderlo no
    quita a nadie que juegue el plazo, y asi nunca se bloquea mas que
    antes). Con `balance` (el saldo del plan, desde la cobranza) y la caja
    en rojo (saldo - pujas vivas < 0), la cuenta es la de siempre tambien
    encendido: un hueco cuesta un jugador; empezar en rojo, el once entero.
    Apagado, `fuera` esta vacio y la cuenta es la de siempre. Ver
    `el_motor_viejo_mira_el_plazo`.
    """

    try:
        from src.analysis.el_motor_viejo_mira_el_plazo import (
            los_que_no_cubren_el_plazo,
        )

        fuera = frozenset(
            los_que_no_cubren_el_plazo(
                (snapshot or {}).get("my_team"),
                snapshot=snapshot,
                balance=balance,
            ) or ()
        )
    except Exception:                               # noqa: BLE001
        fuera = frozenset()

    conteo = {}

    # Todos los de cada puesto, tambien los que no llegan al plazo (la
    # cuenta de siempre). Apagado es la misma que `conteo`.
    cuerpos = {}

    for jugador in ((snapshot or {}).get("my_team") or []):

        if not isinstance(jugador, dict):
            continue

        try:
            posicion = int(jugador.get("position") or 0)
        except (TypeError, ValueError):
            continue

        cuerpos[posicion] = cuerpos.get(posicion, 0) + 1

        if fuera:
            try:
                if int(jugador.get("id") or 0) in fuera:
                    continue
            except (TypeError, ValueError):
                pass

        conteo[posicion] = conteo.get(posicion, 0) + 1

    bloqueados = {}

    for jugador in ((snapshot or {}).get("my_team") or []):

        if not isinstance(jugador, dict):
            continue

        try:
            posicion = int(jugador.get("position") or 0)
            player_id = int(jugador.get("id") or 0)
        except (TypeError, ValueError):
            continue

        minimo = MIN_POSITION_COUNTS.get(posicion)

        if minimo is None:
            continue

        # Si al venderlo bajamos del minimo, este no se toca. (Encendido,
        # el que no cubre el plazo va con la cuenta de siempre: venderlo
        # no quita a ningun sano, y se bloquea solo si antes tambien.)
        if fuera and player_id in fuera:
            bloqueados[player_id] = (
                cuerpos.get(posicion, 0) - 1 < minimo
            )
            continue

        bloqueados[player_id] = (
            conteo.get(posicion, 0) - 1 < minimo
        )

    return bloqueados


def safe_int(value, default: int = 0) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return default


def offers_to_collect(
    actionable: list[dict] | None,
    position_floor: dict | None = None,
    deficit: int = 0,
) -> list[dict]:
    """
    De las ofertas que el motor ya ha aprobado, cuales se pueden
    cobrar de verdad y en que orden.

    A QUIEN SE COBRA PRIMERO

        Antes lo que hace falta para tapar el agujero, y despues
        lo que mas prima deja. Las dos son ventas ya aprobadas;
        el orden solo decide cual cae en ESTE ciclo, porque solo
        se ejecuta una accion por ciclo.

    QUE SE CAE DE LA LISTA

        Sin `offer_id` no hay nada que aceptar: el executor la
        rechazaria con INVALID_OFFER_ID despues de haberla
        anunciado como la accion del ciclo, y esa accion perdida
        no vuelve hasta dentro de media hora.

        `NEVER_AUTO_SELL` es cinturon sobre los tirantes. El
        executor tambien lo bloquea, pero un jugador protegido no
        deberia llegar siquiera a proponerse.

        Y el ultimo de su posicion tampoco: cobrar 600.000 EUR
        por el unico portero es un mal negocio aunque la prima
        sea buena, porque el domingo no hay a quien alinear.

    Esta fuera de `build_global_decision` para poder probarla sin
    montar un snapshot entero.
    """

    suelo = position_floor or {}

    def deja_la_posicion_coja(item):
        try:
            player_id = int(item.get("player_id") or 0)
        except (TypeError, ValueError):
            return False

        # Si no sabemos de quien es la oferta, no inventamos que
        # es seguro venderlo.
        if player_id not in suelo:
            return bool(suelo)

        return bool(suelo[player_id])

    # VENDER LO JUSTO, NO LO MAS GORDO (12/09/2026)
    #
    #     Medido en produccion el 05/09: deficit de 421.792 y la
    #     oferta reservada para taparlo era la de Gustavo Puerta,
    #     3.377.100 — ocho veces lo que hacia falta, y ademas es
    #     el plan C del motor de solvencia, el que deja el once
    #     incompleto. El plan A era Lucas Cepeda por 471.200, sin
    #     tocar el once.
    #
    #     La reserva elige por prima, que es razonable para el
    #     precio y ciego para el tamaño. Aqui, entre ofertas YA
    #     APROBADAS, se prefiere la mas pequeña que tape el
    #     agujero. Es el mismo criterio que la cola de venta del
    #     11/09: sacar de la plantilla lo menos posible.
    #
    #     Sin deficit el orden es el de siempre.

    def orden(item):

        importe = safe_int(item.get("amount"))

        tapa = bool(deficit > 0 and importe >= deficit)

        return (
            # ACCEPT_FOR_SOLVENCY primero: ahi el dinero hace
            # falta, no solo compensa.
            0
            if item.get("decision") == "ACCEPT_FOR_SOLVENCY"
            else 1,

            # Las que tapan el agujero, antes que las que no.
            0 if tapa else 1,

            # Y de las que tapan, la mas pequeña. De las que no,
            # la mas grande, que es la que mas se acerca.
            importe if tapa else -importe,

            -float(item.get("premium_percent") or 0.0),
        )

    return sorted(
        (
            item
            for item in (actionable or [])
            if isinstance(item, dict)
            and item.get("decision") in COLLECTABLE_DECISIONS
            and item.get("offer_id") is not None
            and item.get("protection") != "NEVER_AUTO_SELL"
            and not deja_la_posicion_coja(item)
        ),
        key=orden,
    )


def los_que_se_pueden_publicar(
    to_list: list[dict] | None,
    ids_protegidos: set | frozenset | None = None,
    ids_conservados: set | frozenset | None = None,
) -> dict:
    """
    `to_list` sin los jugadores que el escritor se niega a publicar.

    POR QUE EXISTE (LA RANURA NO SE TIRA, 12/10/2026)

        El orquestador tiene UNA escritura por vuelta. Del 02/10
        14:09 al 12/10 13:09 el autopilot_log apunta 36 veces
        «FAILED Publicacion de Yamal»: LIST_FOR_LIQUIDITY publicaba
        `to_list[0]`, que era Yamal, y `list_player_for_sale` lo
        frena (PROTEGIDO_POR_LA_ORDEN_DEL_GESTOR). La vuelta se
        quedaba sin su escritura y Olasagasti, el siguiente sin
        publicar, no salia nunca: sin publicar no hay oferta del
        Computer.

        Y con saldo negativo la solvencia gana a SAVE_LINEUP (960
        contra 935 desde el viernes 08:45, 1100 contra 1000 en
        HARD_SAFETY): una publicacion que el escritor va a rechazar
        se come las ultimas escrituras del once.

    LA REGLA

        Fuera de la cola los que devuelve
        `la_orden_del_gestor.protegidos()` (`proteger` + `fichar` de
        la orden viva), que es EXACTAMENTE la puerta que cierra
        `write_client.list_player_for_sale`. La misma funcion, no una
        copia: si mañana cambia la puerta, cambia esto. El siguiente
        sin proteger pasa a ser el primero; si no queda ninguno, no
        hay candidata de publicar.

        `ids_protegidos` es para las pruebas; en produccion va a
        None y se lee la orden.

    QUE NO HACE

        No toca prioridades, ni el orden del resto de la cola, ni el
        precio. No aplica la regla de los intocables por nombre: el
        escritor no la aplica al publicar, y Yamal ya va en
        `proteger`. Con la orden apagada o caducada `protegidos()`
        es vacio y la cola sale como entra.

        Nunca lanza: si algo falla devuelve la cola tal cual, que es
        lo que habia (y el escritor sigue frenando).

    CONSERVAR SE RESPETA (23/12/2026)

        Con CONSERVAR SE RESPETA puesto, fuera tambien los de
        `la_orden_del_gestor.conservados()` (`conservar`, mas `proteger`
        y `fichar`), con el motivo CONSERVADO_POR_LA_ORDEN_DEL_GESTOR:
        la liquidez publica para que el motor viejo cobre, y sus dos
        cobros no venden a un conservado. `ids_conservados` es para las
        pruebas; en produccion va a None y se lee la orden (solo si
        tampoco se pasan `ids_protegidos`). Apagado, nada de esto: ni se
        lee. Ver `src/analysis/conservar_se_respeta.py`.
    """

    try:
        cola = list(to_list or [])

        # CONSERVAR SE RESPETA: se mira antes de leer los protegidos (si
        # no se pasan, es produccion). Apagado, vacio.
        leer_la_orden = ids_protegidos is None

        if ids_protegidos is None:
            from src.actions.la_orden_del_gestor import protegidos

            ids_protegidos = protegidos()

        vetados = {
            int(pid)
            for pid in (ids_protegidos or ())
            if pid is not None
        }

        try:
            from src.analysis.conservar_se_respeta import (
                los_que_no_publica_la_liquidez,
            )

            conservados = los_que_no_publica_la_liquidez(
                ids_conservados, leer=leer_la_orden
            )
        except Exception:                           # noqa: BLE001
            conservados = frozenset()

        if not vetados and not conservados:
            return {
                "to_list": cola,
                "no_se_publican": [],
            }

        quedan = []
        fuera = []

        for jugador in cola:
            try:
                pid = int(
                    (jugador or {}).get("id")
                )
            except (TypeError, ValueError, AttributeError):
                pid = None

            if pid is not None and pid in vetados:
                fuera.append(
                    {
                        "id": pid,
                        "name": jugador.get("name"),
                        "motivo": "PROTEGIDO_POR_LA_ORDEN_DEL_GESTOR",
                    }
                )
            elif pid is not None and pid in conservados:
                fuera.append(
                    {
                        "id": pid,
                        "name": jugador.get("name"),
                        "motivo": "CONSERVADO_POR_LA_ORDEN_DEL_GESTOR",
                    }
                )
            else:
                quedan.append(jugador)

        return {
            "to_list": quedan,
            "no_se_publican": fuera,
        }

    except Exception as error:                      # noqa: BLE001
        return {
            "to_list": to_list or [],
            "no_se_publican": [],
            "error": f"{type(error).__name__}: {error}",
        }


def los_que_se_pueden_rerollear(
    reroll_candidates: list[dict] | None,
    quien_los_vende: dict | None = None,
) -> dict:
    """
    Los candidatos a reroll sin las ofertas de jugadores que otro
    modulo va a vender.

    EL REROLL RESPETA A LOS DEMAS (12/10/2026)

        El reroll (670) gana la escritura de la vuelta y tiraba ofertas
        que la ronda, los chollos, la mejora, la orden del gestor o el
        cierre iban a cobrar en esa misma vuelta. Ver
        `src/analysis/los_que_otros_venden.py`.

    `quien_los_vende` ({player_id: [modulos]}) es para las pruebas; en
    produccion va a None y se leen los libros. No toca prioridades ni
    umbrales: el resto de candidatos sale en el mismo orden.

    Nunca lanza. Si algo falla, ningun candidato: un reroll es una
    mejora que puede esperar a la vuelta siguiente; una oferta tirada
    que otro iba a cobrar no vuelve. El executor lo vuelve a mirar en
    `revalidate_reroll_offer`.
    """

    try:
        lista = list(reroll_candidates or [])

        if not lista:
            return {"reroll_candidates": [], "no_se_rerollean": []}

        from src.analysis.los_que_otros_venden import (
            los_de_la_oferta,
            quien_los_vende as _quien,
        )

        if quien_los_vende is None:
            quien_los_vende = _quien()

        quien = {
            int(pid): list(modulos or [])
            for pid, modulos in (quien_los_vende or {}).items()
        }

        quedan, fuera = [], []

        for oferta in lista:
            suyos = sorted(los_de_la_oferta(oferta) & set(quien))

            if not suyos:
                quedan.append(oferta)
                continue

            fuera.append(
                {
                    "offer_id": oferta.get("offer_id"),
                    "player_ids": suyos,
                    "names": [
                        p.get("name")
                        for p in (oferta.get("players") or [])
                        if isinstance(p, dict)
                    ],
                    "amount": oferta.get("amount"),
                    "motivo": "LO_VENDE_OTRO_MODULO",
                    "modulos": sorted(
                        {m for pid in suyos for m in quien[pid]}
                    ),
                }
            )

        return {"reroll_candidates": quedan, "no_se_rerollean": fuera}

    except Exception as error:                      # noqa: BLE001
        return {
            "reroll_candidates": [],
            "no_se_rerollean": [],
            "error": f"{type(error).__name__}: {error}",
        }


def hours_remaining(
    seconds: int | None,
) -> float | None:

    if seconds is None:
        return None

    return max(
        seconds / 3600,
        0.0,
    )


def get_hard_safety(
    solvency: dict,
) -> dict:

    return (
        solvency.get(
            "hard_safety",
            {},
        )
        or {}
    )


def get_deadline_phase(
    solvency: dict,
) -> str:

    deadline = (
        solvency.get(
            "deadline",
            {},
        )
        or {}
    )

    return str(
        deadline.get(
            "phase",
            "CALENDAR_UNKNOWN",
        )
    )


def build_temporal_gate(
    solvency: dict,
) -> dict:

    deadline = (
        solvency.get(
            "deadline",
            {},
        )
        or {}
    )

    phase = get_deadline_phase(
        solvency
    )

    return {
        "phase":
            phase,

        "operations_locked":
            bool(
                deadline.get(
                    "operations_locked",
                    False,
                )
                or
                phase in LOCK_PHASES
            ),

        "hard_safety_mode":
            bool(
                deadline.get(
                    "hard_safety_mode",
                    False,
                )
                or
                phase == "HARD_SAFETY"
            ),

        "target_matchday":
            deadline.get(
                "target_matchday"
            ),

        "next_matchday":
            deadline.get(
                "next_matchday"
            ),

        "real_deadline":
            deadline.get(
                "real_deadline"
            ),

        "first_kickoff":
            deadline.get(
                "first_kickoff"
            ),

        "next_round_unlock":
            deadline.get(
                "next_round_unlock"
            ),
    }




def se_sabe_que_hay_puesto(speculation: dict | None) -> bool:
    """
    Si la exposicion de pujas se ha podido leer.

    DOCTRINA 24, EN EL SITIO QUE NOS COSTO NUEVE PUJAS

        `players_with_live_bid` devuelve un conjunto, y un
        conjunto vacio significaba DOS cosas: "no tenemos nada
        puesto" y "no he podido mirar". El que lo recibia leia la
        segunda como via libre.

        De ahi salieron las nueve escrituras de Maffeo del 18/09:
        la exposicion caida daba `set()` y el camino de escritura
        entendia "ninguna puja viva, adelante".

        Esto se pregunta APARTE porque el contrato de la funcion
        —devolver un conjunto— lo usan dos sitios y no se rompe
        por esto. Quien necesite distinguir, pregunta.

    Forma fija. Nunca lanza.
    """

    exposicion = (
        (speculation or {}).get("bid_exposure")
        or {}
    )

    return bool(
        isinstance(exposicion, dict)
        and exposicion.get("available")
    )


def players_with_live_bid(
    speculation: dict | None,
) -> set:
    """
    Jugadores por los que YA tenemos una puja viva.

    OJO: UN CONJUNTO VACIO NO DICE QUE NO HAYA NINGUNA. Puede ser
    que la exposicion no se haya podido leer. Antes de usar esto
    para DECIDIR UNA ESCRITURA hay que preguntar
    `se_sabe_que_hay_puesto()`; para ordenar o filtrar una lista
    que luego no escribe, el conjunto basta.

    Una puja no se resuelve hasta el reset, asi que el jugador
    sigue en el mercado y sigue siendo el mejor objetivo del
    tablero. Sin este filtro el ciclo lo elige otra vez, el
    executor responde SPECULATION_BID_ALREADY_PENDING sin
    escribir, y la vuelta se gasta en nada.

    Es el hambre de acciones otra vez, en su tercera forma: no
    una accion que falla ni una que no urge, sino una que ya
    esta hecha.
    """

    exposicion = (
        (speculation or {}).get("bid_exposure")
        or {}
    )

    ocupados = set()

    for operacion in (
        exposicion.get("operations") or []
    ):
        for player_id in (
            operacion.get("player_ids") or []
        ):
            try:
                ocupados.add(int(player_id))

            except (TypeError, ValueError):
                continue

    return ocupados


def best_acquisition_target(
    acquisition_board: dict | None,
    exclude_ids: set | None = None,
) -> dict | None:
    """
    El mejor objetivo del tablero de adquisicion, o None.

    Se ordena por valor esperado, que es lo mismo que hace la
    tabla del dashboard: asi la primera fila que ves con PUJAR es
    la que el ciclo va a ejecutar.

    `exclude_ids` aparta a los que ya tienen puja nuestra viva,
    para que el ciclo baje al siguiente en vez de repetir.
    """

    if not acquisition_board:
        return None

    if not acquisition_board.get("available"):
        return None

    excluidos = exclude_ids or set()

    pujables = [
        objetivo
        for objetivo in (
            acquisition_board.get("targets") or []
        )
        if objetivo.get("decision") == "BID"
        and int(objetivo.get("bid") or 0) > 0
        and int(objetivo.get("id") or 0) not in excluidos
    ]

    if not pujables:
        return None

    pujables.sort(
        key=lambda item: (
            -int(item.get("expected_value") or 0),
            int(item.get("bid") or 0),
        )
    )

    return pujables[0]


def build_action_queue(
    candidates: list[dict],
    *,
    shadow: bool = False,
) -> list[dict]:
    """
    Separa la preocupacion principal de las acciones posibles.

    En LIVE solo cuentan candidatos executable=True.
    En SHADOW tambien cuentan shadow_executable=True, pero el
    resultado nunca se envia al executor de produccion.
    """

    queue = []

    for candidate in candidates:

        executable = bool(
            candidate.get("executable", False)
        )

        shadow_executable = bool(
            candidate.get(
                "shadow_executable",
                False,
            )
        )

        if executable or (
            shadow
            and shadow_executable
        ):
            queue.append(candidate)

    queue.sort(
        key=lambda item: int(
            item.get("priority", 0) or 0
        ),
        reverse=True,
    )

    return queue


def build_shadow_speculation_candidate(
    *,
    speculation: dict,
    solvency: dict,
    phase: str,
    hard_safety_mode: bool,
    operations_locked: bool,
) -> dict | None:
    """
    Construye una compra especulativa solo para Market Brain
    SHADOW cuando el engine ya la considera comprable y la
    simulacion T-15 confirma que la deuda adicional es segura.

    No cambia ENABLE_LIVE_SPECULATION_BUY ni el executor actual.
    """

    if operations_locked or hard_safety_mode:
        return None

    if phase not in {"NORMAL", "PREPARATION"}:
        return None

    budget = (
        speculation.get("budget", {})
        or {}
    )

    if not budget.get("enabled", False):
        return None

    executable_buys = (
        speculation.get("executable_buys", [])
        or []
    )

    if not executable_buys:
        return None

    player = executable_buys[0]

    price = int(
        player.get("price", 0) or 0
    )

    if price <= 0:
        return None

    purchase_forecast = evaluate_purchase_at_t15(
        solvency=solvency,
        purchase_amount=price,
    )

    if not purchase_forecast.get("safe", False):
        return None

    return {
        "type": "SPECULATION_BUY_SHADOW",
        "priority": PRIORITY["SPECULATION_BUY"],
        "action": "BUY_SPECULATION",
        "executable": False,
        "shadow_executable": True,
        "executor": None,
        "shadow_executor": "MARKET_BRAIN_V10",
        "reason": (
            "Market Brain V10 SHADOW: oportunidad especulativa "
            "compatible con la solvencia proyectada T-15."
        ),
        "data": {
            "player": player,
            "budget": budget,
            "t15_purchase_forecast": purchase_forecast,
        },
    }


def build_lineup_state_from_monitor(
    monitor: dict,
) -> dict:

    lineup = (
        monitor.get(
            "lineup",
            {},
        )
        or {}
    )

    playable_count = int(
        lineup.get(
            "playable_count",
            0,
        )
        or 0
    )

    missing = max(
        11
        - playable_count,
        0,
    )

    return {
        "lineup":
            lineup,

        "playable_count":
            playable_count,

        "missing":
            missing,

        "shortages":
            lineup.get(
                "matchday_shortages",
                {},
            )
            or {},

        "complete":
            playable_count >= 11,
    }


def calculate_lineup_priority(
    missing: int,
    seconds_to_deadline: int | None,
    lineup_risk: str,
    pressure_score: int,
    phase: str,
) -> int:

    if missing <= 0:
        return 0

    if phase in LOCK_PHASES:
        return PRIORITY["EMERGENCY_LINEUP"]

    if phase == "HARD_SAFETY":
        return PRIORITY["EMERGENCY_LINEUP"]

    if phase == "FINALIZATION":
        return 1020

    if phase == "HIGH_ATTENTION":
        return PRIORITY["LINEUP_VERY_HIGH"]

    if phase == "PREPARATION":
        return PRIORITY["LINEUP_HIGH"]

    if seconds_to_deadline is None:

        return (
            PRIORITY[
                "LINEUP_MODERATE"
            ]
            + min(
                pressure_score,
                50,
            )
        )

    hours = hours_remaining(
        seconds_to_deadline
    )

    if hours is not None and hours <= 48:

        return PRIORITY[
            "LINEUP_HIGH"
        ]

    return (
        PRIORITY[
            "LINEUP_LOW"
        ]
        + min(
            missing * 10,
            40,
        )
    )


def _el_once_no_se_toca() -> bool:
    """
    EL ONCE NO SE TOCA EN JUEGO (21/11/2026): True si el interruptor
    esta encendido y hay una ronda en juego. Apagado o sin saberlo,
    False (lo de siempre). Nunca lanza.
    """

    try:
        from src.analysis.el_once_no_se_toca_en_juego import (
            por_que_no_se_guarda,
        )

        return bool(por_que_no_se_guarda())

    except Exception:                               # noqa: BLE001
        return False


def calculate_lineup_update_priority(
    phase: str,
    seconds_to_deadline: int | None,
) -> int:

    if phase in LOCK_PHASES:
        return 0

    if phase == "HARD_SAFETY":
        return PRIORITY[
            "LINEUP_UPDATE_EMERGENCY"
        ]

    if phase == "FINALIZATION":
        return PRIORITY[
            "LINEUP_UPDATE_VERY_HIGH"
        ]

    if phase == "HIGH_ATTENTION":
        return PRIORITY[
            "LINEUP_UPDATE_HIGH"
        ]

    if phase == "PREPARATION":
        return PRIORITY[
            "LINEUP_UPDATE_MODERATE"
        ]

    if seconds_to_deadline is None:
        return PRIORITY[
            "LINEUP_UPDATE_MODERATE"
        ]

    return PRIORITY[
        "LINEUP_UPDATE_LOW"
    ]


def calculate_franchise_priority(
    franchise_state: str,
    lineup_risk: str,
    seconds_to_deadline: int | None,
    missing: int,
    phase: str,
    balance: int,
) -> int:

    if franchise_state in {
        "CANCEL_BID",
        "PLACE_FRANCHISE_BID",
    }:

        base = PRIORITY[
            "FRANCHISE_ACTION"
        ]

    elif (
        franchise_state
        == "WAIT_FRANCHISE_RESOLUTION"
    ):

        base = PRIORITY[
            "FRANCHISE_WAIT"
        ]

    else:
        return 0

    # En lock no se actua.
    if phase in LOCK_PHASES:
        return 0

    # A T-90/T-15 ya no iniciamos operaciones Franchise.
    if phase in {
        "HARD_SAFETY",
        "FINALIZATION",
    }:

        if (
            franchise_state
            == "WAIT_FRANCHISE_RESOLUTION"
        ):
            return 500

        return 0

    # Con saldo negativo cerca del deadline,
    # solvencia debe ganar.
    if (
        balance < 0
        and
        phase
        in {
            "HIGH_ATTENTION",
            "PREPARATION",
        }
    ):
        base -= 150

    if missing > 0:

        if phase == "HIGH_ATTENTION":
            return min(
                base,
                700,
            )

        if phase == "PREPARATION":
            return min(
                base,
                820,
            )

    if seconds_to_deadline is None:
        return max(
            base - 100,
            0,
        )

    if (
        lineup_risk
        in {
            "ALTO",
            "MUY_ALTO",
            "CRITICO",
        }
        and
        phase
        != "NORMAL"
    ):

        return min(
            base,
            800,
        )

    return base


# ============================================================
# LA HORA DE PUJAR (22/09/2026)
# ============================================================
#
#     `la_hora_de_pujar` es puro: recibe los segundos al reset y
#     devuelve el numero. Quien los tiene que buscar es esto, y
#     SOLO CON EL INTERRUPTOR PUESTO: apagado sale por la primera
#     linea sin mirar el reloj de mercado.
#
#     El reloj se construye del snapshot, que es lo mismo que hace
#     `autopilot` unas lineas antes. No se le pasa por argumento
#     para no cambiar la firma de `build_global_decision`, que la
#     llaman cuatro sitios.


def _la_hora_de_pujar(snapshot: dict) -> dict:
    """Cuanto vale pujar en esta vuelta. Nunca lanza."""

    try:
        from src.analysis.la_hora_de_pujar import (
            activa,
            prioridad_de_la_puja,
        )

        if not activa():
            return prioridad_de_la_puja(None)

        from src.analysis.market_clock import build_market_clock

        reloj = build_market_clock(snapshot) or {}

        return prioridad_de_la_puja(reloj.get("seconds_to_reset"))

    except Exception as error:                      # noqa: BLE001
        return {
            "prioridad": PRIORITY["SPECULATION_BUY"],
            "activa": False,
            "en_la_ventana": None,
            "interruptor": "BORDALAS_PUJAR_EN_LA_VENTANA",
            "reason": (
                f"No se pudo mirar la hora de pujar: "
                f"{type(error).__name__}: {error}"
            ),
        }


def calculate_solvency_priority(
    balance: int,
    phase: str,
    seconds_to_deadline: int | None,
) -> int:

    if balance >= 0:
        return 0

    if phase in LOCK_PHASES:

        # La jornada ya ha cerrado.
        # No intentamos "arreglar" la jornada anterior.
        return 0

    if phase == "HARD_SAFETY":
        return PRIORITY[
            "EMERGENCY_SOLVENCY"
        ]

    if phase == "FINALIZATION":
        return PRIORITY[
            "SOLVENCY_FINALIZATION"
        ]

    if phase == "HIGH_ATTENTION":
        return PRIORITY[
            "SOLVENCY_HIGH_ATTENTION"
        ]

    if phase == "PREPARATION":
        return PRIORITY[
            "SOLVENCY_PREPARATION"
        ]

    if seconds_to_deadline is None:

        return PRIORITY[
            "SOLVENCY_HIGH_ATTENTION"
        ]

    # En NORMAL estar en negativo es legal:
    # debemos vigilar y generar liquidez,
    # pero no tiene por que bloquear Franchise/mercado.
    return PRIORITY[
        "SOLVENCY_NORMAL"
    ]


# LAS FASES EN LAS QUE EL RELOJ YA APRIETA
#
#     Son las mismas que usa `calculate_solvency_priority` para
#     escalar. Fuera de ellas -o sea, en NORMAL- estar en rojo es
#     legal y esta escrito asi desde siempre: "en NORMAL estar en
#     negativo es legal: debemos vigilar y generar liquidez, pero
#     no tiene por que bloquear Franchise/mercado".
FASES_CON_PRISA = frozenset({
    "HARD_SAFETY",
    "FINALIZATION",
    "HIGH_ATTENTION",
    "PREPARATION",
})


def calculate_accept_expiry_priority(
    balance: int,
    phase: str,
) -> int:
    """
    Una oferta cuya perdida rompe SOLVENCY_GUARANTEE es una accion de
    solvencia, no una simple decision comercial.

    POR EL RELOJ, NO POR EL SIGNO (24/09/2026)

        Esto escalaba a EMERGENCY_SOLVENCY + 10 -1110- en cuanto
        el saldo era negativo, en CUALQUIER fase salvo el cierre.
        Y el propio docstring daba por hecho lo contrario: "la
        ventana urgente ya esta limitada a las seis horas
        anteriores al deadline".

        Con una accion por vuelta, un martes en rojo -que la
        doctrina permite expresamente: "se puede ir en rojo de
        lunes a jueves"- el ciclo se dedicaba a la solvencia y no
        volvia a mirar el mercado.

        El numero NO se ha movido: EMERGENCY_SOLVENCY sigue
        valiendo 1100. Lo que cambia es CUANDO se dispara: cuando
        el reloj aprieta, que es lo que el docstring ya decia.

        En NORMAL sigue devolviendo ACCEPT_EXPIRY_URGENT (680),
        que sigue ganando a comprar (400): aceptar una buena
        oferta antes de que caduque sigue siendo prioritario. Lo
        que ya no hace es aplastarlo todo un martes.

    EL VIERNES NO CAMBIA NADA. A T-6 h la fase es HIGH_ATTENTION o
    mas apretada, y ahi la escalada es la de siempre.
    """
    if phase in LOCK_PHASES:
        return 0

    if balance < 0 and phase in FASES_CON_PRISA:
        return PRIORITY["EMERGENCY_SOLVENCY"] + 10

    return PRIORITY["ACCEPT_EXPIRY_URGENT"]


def add_temporal_gate(
    candidates: list[dict],
    temporal_gate: dict,
) -> None:

    for candidate in candidates:

        candidate[
            "temporal_gate"
        ] = dict(
            temporal_gate
        )


_ULTIMA_DECISION: dict = {
    "clave": None,
    "resultado": None,
}


def _clave_de_ciclo(
    snapshot: dict | None,
    failure_backoff: dict | None,
    acquisition_board: dict | None,
) -> str | None:
    """
    Que identifica una decision ya calculada, o None si no se
    puede identificar con seguridad.

    Solo el snapshot manda, y solo cuando la llamada viene
    limpia. Si trae `failure_backoff` o `acquisition_board`, el
    resultado depende de esos datos y no de una cadena: se
    recalcula y punto. Es justo lo que hace la primera pasada del
    ciclo, la que debe calcularse siempre.

    `timestamp` viene del propio fichero de snapshot y es unico
    por descarga. Snapshot nuevo, clave nueva, recalculo. Que es
    exactamente lo que tiene que pasar despues de escribir en
    Biwenger.
    """

    if failure_backoff is not None:
        return None

    if acquisition_board is not None:
        return None

    marca = (snapshot or {}).get("timestamp")

    if not marca:
        # Sin fecha no se cachea. Ausencia de dato no es dato:
        # dos snapshots sin marca no son el mismo snapshot.
        return None

    return str(marca)


def reset_decision_cache() -> None:
    """
    Olvida la ultima decision. Para los tests y para cualquiera
    que necesite forzar un recalculo dentro del mismo proceso.
    """

    _ULTIMA_DECISION["clave"] = None
    _ULTIMA_DECISION["resultado"] = None


def build_global_decision(
    snapshot: dict,
    failure_backoff: dict | None = None,
    acquisition_board: dict | None = None,
) -> dict:
    """
    La decision del ciclo, calculada una sola vez por snapshot.

    EL CICLO HACIA EL MISMO TRABAJO CINCO VECES (19/08/2026)

        Los ciclos tardaban 15m44s con el cron cada 30 minutos, y
        en Actions se acumulaba cola: un ciclo programado llevaba
        una hora esperando turno.

        `build_global_decision` se llamaba cuatro o cinco veces
        por ciclo sobre los mismos datos:

            1. run_cycle, analisis inicial          234 s
            2. run_cycle, recalculo post-escritura  143 s
            3. V10.6 Position Manager
            4. el ledger V10.5, dentro de esa misma
               sincronizacion
            5. build_dashboard, ya en otro proceso

        Las tres del medio son literalmente la misma llamada con
        el mismo snapshot. Cada una volvia a montar solvencia,
        liquidez, ofertas y especulacion, y a refrescar el
        calendario de LaLiga por HTTP.

        Lo llamativo es que el problema ya se habia visto a
        medias: `sync_position_manager(refresh=False)`, "V10.7
        comparte el mismo snapshot; no vuelve a descargar
        Biwenger". Se compartia el SNAPSHOT y no la DECISION. Se
        ahorro la descarga y se dejo el calculo entero.

    QUE NO CAMBIA

        Nadie recibe un resultado distinto del que recibia antes.
        La copia se hace en profundidad al entrar y al salir, asi
        que un consumidor que modifique lo suyo -y hay al menos
        uno que lo hace, `result["state"]["sale_intent"]`- no
        contamina al siguiente.

        Y la caché es de un solo hueco: no crece, no persiste
        entre procesos y no sobrevive a un snapshot nuevo.
    """

    clave = _clave_de_ciclo(
        snapshot,
        failure_backoff,
        acquisition_board,
    )

    if (
        clave is not None
        and _ULTIMA_DECISION["clave"] == clave
    ):
        return copy.deepcopy(
            _ULTIMA_DECISION["resultado"]
        )

    resultado = build_global_decision_uncached(
        snapshot,
        failure_backoff=failure_backoff,
        acquisition_board=acquisition_board,
    )

    if clave is not None:
        _ULTIMA_DECISION["clave"] = clave
        _ULTIMA_DECISION["resultado"] = copy.deepcopy(
            resultado
        )

    return resultado


def build_global_decision_uncached(
    snapshot: dict,
    failure_backoff: dict | None = None,
    acquisition_board: dict | None = None,
) -> dict:
    """
    Construye UNA unica decision global sin ejecutar escrituras.

    La jornada real y sus fases temporales gobiernan las
    prioridades. El round interno de Biwenger NO decide
    el deadline.

    `acquisition_board` es el tablero que pinta el dashboard:
    valoracion en euros, modelo de puja rival y barreras de
    rendimiento. Cuando llega, manda el sobre el scoring antiguo
    para decidir a quien se compra.

    Hasta el 16/08/2026 no llegaba nunca, y eso significaba que
    el dashboard proponia cuatro pujas mientras el ciclo
    ejecutaba una quinta que no salia en ninguna pantalla.
    """

    solvency = (
        build_solvency_state(
            snapshot
        )
    )

    t15_forecast = (
        build_t15_solvency_forecast(
            solvency
        )
    )

    franchise = (
        build_franchise_autopilot_state(
            snapshot
        )
    )

    lineup_monitor = (
        build_lineup_monitor_state(
            snapshot=
                snapshot,

            persist=
                False,
        )
    )

    lineup_state = (
        build_lineup_state_from_monitor(
            lineup_monitor
        )
    )

    liquidity = (
        build_liquidity_state(
            snapshot
        )
    )

    offers = (
        build_offer_board(
            snapshot
        )
    )

    offer_decisions = (
        build_offer_decision_board(
            snapshot
        )
    )

    offer_reroll = (
        build_computer_offer_reroll_board(
            snapshot=
                snapshot,

            # Observer integration:
            # NO persistimos historial ni ejecutamos escrituras.
            persist_history=
                False,
        )
    )

    accept_expiry_safety = (
        build_accept_before_expiry_safety_board(
            snapshot
        )
    )

    listing_lifecycle = (
        build_market_listing_lifecycle_board(
            snapshot
        )
    )

    portfolio = (
        build_portfolio_roi_board(
            snapshot
        )
    )

    speculation = (
        build_speculation_board(
            snapshot
        )
    )

    balance = int(
        solvency.get(
            "balance",
            0,
        )
        or 0
    )

    deadline = (
        solvency.get(
            "deadline",
            {},
        )
        or {}
    )

    calendar = (
        deadline.get(
            "calendar",
            {},
        )
        or {}
    )

    phase = str(
        deadline.get(
            "phase",
            "CALENDAR_UNKNOWN",
        )
    )

    seconds_to_deadline = (
        solvency.get(
            "seconds_to_deadline"
        )
    )

    lineup_risk = (
        solvency.get(
            "lineup_risk",
            "DESCONOCIDO",
        )
    )

    pressure_score = int(
        deadline.get(
            "lineup_pressure_score",
            0,
        )
        or 0
    )

    hard_safety = (
        get_hard_safety(
            solvency
        )
    )

    temporal_gate = (
        build_temporal_gate(
            solvency
        )
    )

    operations_locked = bool(
        temporal_gate[
            "operations_locked"
        ]
    )

    hard_safety_mode = bool(
        temporal_gate[
            "hard_safety_mode"
        ]
    )

    missing = int(
        lineup_state[
            "missing"
        ]
    )

    playable_count = int(
        lineup_state[
            "playable_count"
        ]
    )

    franchise_state = (
        franchise.get(
            "state",
            "NO_FRANCHISE",
        )
    )

    recovery = (
        liquidity.get(
            "recovery",
            {},
        )
        or {}
    )

    to_list = (
        liquidity.get(
            "to_list",
            [],
        )
        or []
    )

    # LA RANURA NO SE TIRA (12/10/2026). Las dos publicaciones de
    # liquidez -la del saldo negativo y la de mantenimiento- leen
    # este `to_list`. Fuera los que el escritor se niega a publicar
    # (36 «FAILED Publicacion de Yamal» del 02/10 al 12/10): si no,
    # la unica escritura de la vuelta se tira. Ver
    # `los_que_se_pueden_publicar`.
    publicables = los_que_se_pueden_publicar(
        to_list
    )

    to_list = publicables["to_list"]

    # EL PROTEGIDO NO GASTA LA VUELTA (04/11/2026). Encendido, los
    # protegidos de la orden (la misma puerta que el escritor) no entran
    # en el plan como renovacion ni como oferta a cobrar: la siguiente se
    # queda la vuelta. Apagado, None y nada cambia. Ver
    # `src/analysis/el_protegido_no_gasta_la_vuelta.py`. Si no se pudiera
    # importar, None: el plan de siempre (y el escritor sigue frenando).
    try:
        from src.analysis.el_protegido_no_gasta_la_vuelta import (
            fuera_los_protegidos,
            los_del_plan,
        )

        protegidos_del_plan = los_del_plan()

    except Exception:                               # noqa: BLE001
        protegidos_del_plan = None

    no_se_renuevan = []

    no_se_cobran = []

    # CONSERVAR SE RESPETA (23/12/2026): solo encendido, la lista.
    no_se_cobran_por_conservar = None

    # EL MOTOR VIEJO MIRA EL PLAZO (30/12/2026): solo encendido, la lista.
    no_se_cobran_por_el_plazo = None

    el_plazo_del_cobro = None

    candidates = []

    # ========================================================
    # LOCK TEMPORAL ABSOLUTO
    # ========================================================

    if operations_locked:

        if phase == "ROUND_TRANSITION_LOCK":

            reason = (
                "La jornada acaba de comenzar. "
                "Bordalas IA mantiene un bloqueo de seguridad "
                "hasta dos horas despues del primer kickoff. "
                "Despues empezara a trabajar para la jornada "
                "siguiente."
            )

        else:

            reason = (
                "La jornada ya ha alcanzado su deadline T-15. "
                "No se realizaran cambios hasta superar el "
                "bloqueo de transicion posterior al kickoff."
            )

        candidates.append(
            {
                "type":
                    phase,

                "priority":
                    PRIORITY[
                        "ROUND_LOCK"
                    ],

                "action":
                    "WAIT",

                "executable":
                    False,

                "executor":
                    None,

                "reason":
                    reason,

                "data": {
                    "target_matchday":
                        deadline.get(
                            "target_matchday"
                        ),

                    "next_matchday":
                        deadline.get(
                            "next_matchday"
                        ),

                    "first_kickoff":
                        deadline.get(
                            "first_kickoff"
                        ),

                    "next_round_unlock":
                        deadline.get(
                            "next_round_unlock"
                        ),
                },
            }
        )

    # ========================================================
    # SOLVENCIA NEGATIVA
    # ========================================================

    if (
        balance < 0
        and
        not operations_locked
    ):

        solvency_priority = (
            calculate_solvency_priority(
                balance=
                    balance,

                phase=
                    phase,

                seconds_to_deadline=
                    seconds_to_deadline,
            )
        )

        if (
            recovery.get(
                "needed",
                True,
            )
            and
            recovery.get(
                "possible",
                False,
            )
            and
            recovery.get(
                "selected"
            )
        ):

            # Offer Decision Engine V2 es la unica autoridad
            # para decidir si una oferta concreta debe aceptarse.
            # El recovery clasico sigue calculando si el plan es
            # financiable, pero ya NO genera ACCEPT_RECOVERY_OFFER.
            candidates.append(
                {
                    "type":
                        "SOLVENCY_GUARANTEE",

                    "priority":
                        solvency_priority,

                    "action":
                        "MONITOR_SOLVENCY",

                    "executable":
                        False,

                    "executor":
                        None,

                    "reason": (
                        f"Saldo negativo: {balance:,.0f} EUR. "
                        f"Fase: {phase}. "
                        "Existe liquidez suficiente para garantizar "
                        "la recuperacion, pero las ofertas concretas "
                        "son gobernadas por Offer Decision Engine V2."
                    ),

                    "data": {
                        "recovery":
                            recovery,
                    },
                }
            )

        elif to_list:

            player = (
                to_list[
                    0
                ]
            )

            candidates.append(
                {
                    "type":
                        "SOLVENCY_LIQUIDITY",

                    "priority":
                        solvency_priority,

                    "action":
                        "LIST_FOR_LIQUIDITY",

                    "executable":
                        True,

                    "executor":
                        "AUTOPILOT",

                    "reason": (
                        f"Saldo negativo: {balance:,.0f} EUR. "
                        f"Fase: {phase}. "
                        "Todavia faltan ofertas suficientes y hay "
                        "jugadores sin publicar. Se publicara uno "
                        "para generar liquidez futura."
                    ),

                    "data": {
                        "player":
                            player,

                        "recovery":
                            recovery,
                    },
                }
            )

        else:

            candidates.append(
                {
                    "type":
                        "WAIT_FOR_LIQUIDITY",

                    "priority":
                        solvency_priority,

                    "action":
                        "WAIT",

                    "executable":
                        False,

                    "executor":
                        None,

                    "reason": (
                        f"Saldo negativo: {balance:,.0f} EUR. "
                        f"Fase: {phase}. "
                        "Toda la plantilla util esta publicada, "
                        "pero las ofertas disponibles todavia no "
                        "cubren el deficit completo."
                    ),

                    "data": {
                        "recovery":
                            recovery,

                        "incoming_offers":
                            liquidity.get(
                                "incoming_offers",
                                [],
                            ),
                    },
                }
            )

    # ========================================================
    # XI INCOMPLETO
    # ========================================================

    if (
        missing > 0
        and
        not operations_locked
    ):

        lineup_priority = (
            calculate_lineup_priority(
                missing=
                    missing,

                seconds_to_deadline=
                    seconds_to_deadline,

                lineup_risk=
                    lineup_risk,

                pressure_score=
                    pressure_score,

                phase=
                    phase,
            )
        )

        if lineup_priority >= 1050:
            lineup_type = "EMERGENCY_LINEUP"

        elif lineup_priority >= 970:
            lineup_type = "LINEUP_VERY_HIGH"

        elif lineup_priority >= 900:
            lineup_type = "LINEUP_HIGH"

        elif lineup_priority >= 800:
            lineup_type = "LINEUP_MODERATE"

        else:
            lineup_type = "LINEUP_LOW"

        candidates.append(
            {
                "type":
                    lineup_type,

                "priority":
                    lineup_priority,

                "action":
                    (
                        "REBUILD_LINEUP"
                        if playable_count < 9
                        else "COMPLETE_LINEUP"
                    ),

                "executable":
                    False,

                "executor":
                    None,

                "reason": (
                    f"XI valido: {playable_count}/11. "
                    f"Faltan {missing}. "
                    f"Riesgo XI: {lineup_risk}. "
                    f"Fase: {phase}. "
                    f"Presion temporal: {pressure_score}/100."
                ),

                "data":
                    lineup_state,
            }
        )

    # ========================================================
    # CAMBIO RELEVANTE DEL XI
    # ========================================================

    if (
        not operations_locked
        and
        lineup_monitor.get(
            "should_save",
            False,
        )
        and
        lineup_monitor.get(
            "complete",
            False,
        )
        # EL ONCE NO SE TOCA EN JUEGO (21/11/2026): con una ronda en
        # juego el once no se propone (`el_once_no_se_toca_en_juego`).
        and not _el_once_no_se_toca()
    ):

        lineup_update_priority = (
            calculate_lineup_update_priority(
                phase=
                    phase,

                seconds_to_deadline=
                    seconds_to_deadline,
            )
        )

        if lineup_update_priority > 0:

            candidates.append(
                {
                    "type":
                        "LINEUP_UPDATE",

                    "priority":
                        lineup_update_priority,

                    "action":
                        "SAVE_LINEUP",

                    "executable":
                        True,

                    "executor":
                        "AUTOPILOT",

                    "reason": (
                        "Lineup Monitor ha detectado un cambio "
                        "relevante en el XI recomendado para la "
                        f"Jornada {deadline.get('target_matchday')}."
                    ),

                    "data": {
                        "lineup_monitor":
                            lineup_monitor,
                    },
                }
            )

    # ========================================================
    # FRANCHISE
    # ========================================================

    franchise_priority = (
        calculate_franchise_priority(
            franchise_state=
                franchise_state,

            lineup_risk=
                lineup_risk,

            seconds_to_deadline=
                seconds_to_deadline,

            missing=
                missing,

            phase=
                phase,

            balance=
                balance,
        )
    )

    if (
        franchise_priority > 0
        and
        franchise_state
        in {
            "CANCEL_BID",
            "PLACE_FRANCHISE_BID",
        }
    ):

        candidates.append(
            {
                "type":
                    "FRANCHISE_ACTION",

                "priority":
                    franchise_priority,

                "action":
                    franchise_state,

                "executable":
                    False,

                "executor":
                    "EXISTING_FRANCHISE_FLOW",

                "reason":
                    franchise.get(
                        "reason"
                    ),

                "data":
                    franchise,
            }
        )

    elif (
        franchise_priority > 0
        and
        franchise_state
        == "WAIT_FRANCHISE_RESOLUTION"
    ):

        candidates.append(
            {
                "type":
                    "FRANCHISE_WAIT",

                "priority":
                    franchise_priority,

                "action":
                    "WAIT",

                "executable":
                    False,

                "executor":
                    None,

                "reason":
                    franchise.get(
                        "reason"
                    ),

                "data":
                    franchise,
            }
        )

    # ========================================================
    # HARD SAFETY
    # ========================================================

    if (
        hard_safety_mode
        and
        not operations_locked
    ):

        candidates.append(
            {
                "type":
                    "HARD_SAFETY",

                "priority":
                    PRIORITY[
                        "HARD_SAFETY"
                    ],

                "action":
                    "SAFETY_MODE",

                "executable":
                    False,

                "executor":
                    None,

                "reason": (
                    "Estamos entre T-90 y T-15. "
                    "Solo se permiten acciones orientadas a "
                    "cerrar un XI valido y alcanzar saldo >= 0."
                ),

                "data":
                    hard_safety,
            }
        )

    # ========================================================
    # MANTENIMIENTO DE LIQUIDEZ
    # ========================================================

    if (
        balance >= 0
        and
        to_list
        and
        phase not in RISKY_PHASES
    ):

        player = (
            to_list[
                0
            ]
        )

        candidates.append(
            {
                "type":
                    "LIQUIDITY_MAINTENANCE",

                "priority":
                    PRIORITY[
                        "LIQUIDITY_MAINTENANCE"
                    ],

                "action":
                    "LIST_FOR_LIQUIDITY",

                "executable":
                    True,

                "executor":
                    "AUTOPILOT",

                "reason": (
                    "Hay un jugador sin publicar. "
                    "Se mantendra disponible para generar "
                    "ofertas futuras."
                ),

                "data": {
                    "player":
                        player,
                },
            }
        )

    # ========================================================
    # OFFER DECISION ENGINE V2 - OBSERVER
    # ========================================================

    evaluated_offers = (
        offer_decisions.get(
            "decisions",
            [],
        )
        or []
    )

    if evaluated_offers:

        protections = [
            item
            for item in evaluated_offers
            if item.get("decision")
            == "NEVER_SELL"
        ]

        solvency_reserves = [
            item
            for item in evaluated_offers
            if item.get("decision")
            == "HOLD_SOLVENCY_RESERVED"
        ]

        good_offers = [
            item
            for item in evaluated_offers
            if item.get("decision")
            == "KEEP_GOOD_OFFER"
        ]

        hold_offers = [
            item
            for item in evaluated_offers
            if item.get("decision")
            == "HOLD_OFFER"
        ]

        actionable = [
            item
            for item in evaluated_offers
            if item.get("decision")
            in {
                "ACCEPT_FOR_SOLVENCY",
                "ACCEPT_NOW",
                "REROLL_CANDIDATE",
            }
        ]

        summary_counts = {
            "PROTECTIONS":
                len(protections),

            "SOLVENCY_RESERVES":
                len(solvency_reserves),

            "GOOD_OFFERS":
                len(good_offers),

            "HOLD_OFFERS":
                len(hold_offers),

            "ACTIONABLE":
                len(actionable),
        }

        # ====================================================
        # Y ALGUIEN TIENE QUE COBRARLA (18/08/2026)
        # ====================================================
        #
        # Aqui se calculaba `actionable` -las ofertas que hay que
        # aceptar- y solo se usaba para CONTAR cuantas hay en un
        # texto. La accion emitida era MONITOR_OFFERS, con
        # `executable: False` y `executor: None`.
        #
        # O sea: la decision se calculaba, se contaba y se tiraba.
        #
        # El motivo esta unas lineas mas arriba, en el bloque de
        # solvencia: "Offer Decision Engine V2 es la unica
        # autoridad para decidir si una oferta concreta debe
        # aceptarse... el recovery clasico ya NO genera
        # ACCEPT_RECOVERY_OFFER".
        #
        # Se apago el camino viejo y no se encendio el nuevo. El
        # executor `ACCEPT_RECOVERY_OFFER` seguia intacto -llama a
        # `writer.accept_offer`- pero ya no se lo pedia nadie.
        #
        # Se vio el 18/08 despues de arreglar cuatro cosas
        # seguidas para que Pepe decidiera bien que oferta cobrar:
        # el orden de las ramas, el doble regimen, la tierra de
        # nadie y la prima que valia cero. Todas correctas, y
        # ninguna llegaba al gatillo.
        #
        # A QUIEN SE COBRA PRIMERO
        #
        #     Antes lo que hace falta para tapar el agujero, y
        #     despues lo que mas prima deja. Las dos son ventas
        #     que el motor ya ha aprobado; el orden solo decide
        #     cual de ellas cae en este ciclo, porque solo se
        #     ejecuta una accion por ciclo.
        # ====================================================

        cobrables = offers_to_collect(
            actionable,
            # EL MOTOR VIEJO MIRA EL PLAZO: con el saldo, la guarda sabe si
            # la caja esta en rojo (y entonces cuenta como siempre).
            # Apagado, la de siempre.
            position_floor=position_floor_lookup(snapshot, balance=balance),

            # Con el saldo en rojo, entre las ofertas ya
            # aprobadas se cobra la mas pequeña que lo tape.
            deficit=max(-safe_int(balance), 0),
        )

        # EL PROTEGIDO NO GASTA LA VUELTA (04/11/2026): encendido, la
        # oferta de un protegido de la orden no es la que se cobra.
        if protegidos_del_plan is not None:
            cobrables_sin_protegidos = fuera_los_protegidos(
                cobrables,
                protegidos_del_plan,
            )

            cobrables = cobrables_sin_protegidos["quedan"]

            no_se_cobran = cobrables_sin_protegidos["fuera"]

        # CONSERVAR SE RESPETA (23/12/2026): encendido, tampoco la oferta
        # de un conservado (el ejecutor la frenaba despues de elegirla y la
        # vuelta se quedaba sin accion). Apagado, None: lo de siempre.
        try:
            from src.analysis.conservar_se_respeta import (
                fuera_los_conservados,
            )

            cobrables_sin_conservados = fuera_los_conservados(cobrables)
        except Exception:                           # noqa: BLE001
            cobrables_sin_conservados = None

        if cobrables_sin_conservados is not None:
            cobrables = cobrables_sin_conservados["quedan"]

            no_se_cobran_por_conservar = cobrables_sin_conservados["fuera"]

        # EL MOTOR VIEJO MIRA EL PLAZO (30/12/2026): encendido, se cobra
        # solo con falta de caja en el proximo plazo (saldo - pujas vivas
        # por debajo del colchon de 1 M, la cuenta del reloj de la
        # solvencia) o a 64 h o menos de su primer partido. Si no, NADA y
        # la vuelta queda para la siguiente accion (el 25/12 se vendio a
        # Marc Santos en pleno paron, con 2,2 M en caja). Apagado, None.
        try:
            from src.analysis.el_motor_viejo_mira_el_plazo import (
                el_cobro_mira_el_plazo,
            )

            el_plazo_del_cobro = el_cobro_mira_el_plazo(
                cobrables,
                snapshot=snapshot,
                balance=balance,
                hours_to_deadline=hours_remaining(seconds_to_deadline),
                deadline=deadline,
            )

            cobrables_del_plazo = (
                None
                if el_plazo_del_cobro is None
                else (
                    list(el_plazo_del_cobro["quedan"]),
                    list(el_plazo_del_cobro["fuera"]),
                )
            )
        except Exception:                           # noqa: BLE001
            el_plazo_del_cobro = None

            cobrables_del_plazo = None

        if cobrables_del_plazo is not None:
            cobrables, no_se_cobran_por_el_plazo = cobrables_del_plazo

        a_cobrar = cobrables[0] if cobrables else None

        candidates.append(
            {
                "type":
                    "OFFER_DECISION_INTELLIGENCE",

                "priority":
                    PRIORITY[
                        "INCOMING_OFFERS"
                    ],

                # Las protecciones y reservas son ESTADO, no
                # acciones. Pero una oferta aprobada SI es una
                # accion, y hasta hoy no se emitia ninguna.
                "action":
                    "ACCEPT_RECOVERY_OFFER"
                    if a_cobrar
                    else "MONITOR_OFFERS",

                "executable":
                    bool(a_cobrar),

                "executor":
                    "AUTOPILOT" if a_cobrar else None,

                "reason": (
                    (
                        f"Cobrar la oferta por "
                        f"{a_cobrar.get('player_name')}: "
                        f"{_euros(a_cobrar.get('amount'))}, "
                        f"prima "
                        f"{float(a_cobrar.get('premium_percent') or 0):.1f} %, "
                        f"venta "
                        f"{float(a_cobrar.get('sale_score') or 0):.0f}/100. "
                        + " ".join(
                            (a_cobrar.get("reasons") or [])[:1]
                        )
                    )
                    if a_cobrar
                    else (
                        f"Offer Decision Engine V2 controla "
                        f"{len(evaluated_offers)} ofertas: "
                        f"{len(protections)} protegidas, "
                        f"{len(solvency_reserves)} reservas de "
                        f"solvencia, {len(good_offers)} buenas "
                        f"para conservar, {len(hold_offers)} en "
                        f"espera y {len(actionable)} con signal "
                        f"accionable. Ninguna para cobrar ahora."
                    )
                ),

                "data": {
                    # Lo que el executor necesita para cobrarla.
                    "offer":
                        a_cobrar,

                    "queued_to_collect":
                        cobrables,

                    "protections":
                        protections,

                    "solvency_reserves":
                        solvency_reserves,

                    "good_offers":
                        good_offers,

                    "hold_offers":
                        hold_offers,

                    "actionable":
                        actionable,

                    "summary_counts":
                        summary_counts,

                    "offer_decisions":
                        offer_decisions,
                },
            }
        )

        # EL MOTOR VIEJO MIRA EL PLAZO: solo encendido, el veredicto en el
        # candidato y, si frena el cobro, el motivo legible en su `reason`.
        if el_plazo_del_cobro is not None:
            try:
                plazo_del_cobro = el_plazo_del_cobro.get("plazo") or {}

                candidates[-1]["data"]["el_motor_viejo_mira_el_plazo"] = {
                    "plazo": plazo_del_cobro,
                    "fuera": el_plazo_del_cobro.get("fuera"),
                }

                # Que guarda de posicion se uso: con la caja en rojo, la
                # de siempre (cuenta a todos); si no, sin los que no llegan.
                try:
                    from src.analysis.el_motor_viejo_mira_el_plazo import (
                        la_caja_en_rojo,
                    )

                    candidates[-1]["data"]["el_motor_viejo_mira_el_plazo"][
                        "la_guarda"
                    ] = (
                        "LA_DE_SIEMPRE_CON_LA_CAJA_EN_ROJO"
                        if la_caja_en_rojo(snapshot, balance) is not False
                        else "SIN_LOS_QUE_NO_LLEGAN"
                    )
                except Exception:                   # noqa: BLE001
                    pass

                if el_plazo_del_cobro.get("fuera") and plazo_del_cobro.get("texto"):
                    candidates[-1]["reason"] = (
                        str(plazo_del_cobro["texto"])
                        + " Ofertas que no se cobran: "
                        + ", ".join(
                            f"{f.get('name')} ({_euros(f.get('amount'))})"
                            for f in el_plazo_del_cobro["fuera"]
                        )
                        + "."
                    )
            except Exception:                       # noqa: BLE001
                pass


    # ========================================================
    # COMPUTER OFFER INTELLIGENCE - OBSERVER
    # ========================================================
    #
    # IMPORTANTE:
    # - Esta capa NO ejecuta rechazo ni relistado.
    # - Solo incorpora la inteligencia de Reroll Engine
    #   al Orchestrator y a la telemetria.
    # ========================================================

    # EL REROLL RESPETA A LOS DEMAS (12/10/2026). Fuera las ofertas
    # de jugadores que la ronda, los chollos, la mejora, la orden o el
    # cierre van a vender: el reroll se comia la escritura y tiraba la
    # oferta que ellos iban a cobrar. Ver `los_que_se_pueden_rerollear`.
    rerolleables = los_que_se_pueden_rerollear(
        offer_reroll.get(
            "reroll_candidates",
            [],
        )
        or []
    )

    reroll_candidates = rerolleables["reroll_candidates"]

    if (
        reroll_candidates
        and
        not operations_locked
    ):

        best_reroll = (
            reroll_candidates[
                0
            ]
        )

        player_names = ", ".join(
            player.get(
                "name",
                "?"
            )

            for player
            in best_reroll.get(
                "players",
                [],
            )
        )

        candidates.append(
            {
                "type":
                    "COMPUTER_OFFER_REROLL_WATCH",

                "priority":
                    PRIORITY[
                        "COMPUTER_OFFER_REROLL_WATCH"
                    ],

                "action":
                    (
                        "REROLL_COMPUTER_OFFER"
                        if ENABLE_LIVE_COMPUTER_REROLL
                        else "REROLL_CANDIDATE"
                    ),

                "executable":
                    bool(
                        ENABLE_LIVE_COMPUTER_REROLL
                    ),

                "executor":
                    (
                        "AUTOPILOT"
                        if ENABLE_LIVE_COMPUTER_REROLL
                        else None
                    ),

                "reason": (
                    f"Reroll Engine considera mejorable la "
                    f"oferta Computer de {player_names}. "
                    "La simulacion mantiene SOLVENCY_GUARANTEE. "
                    + (
                        "Reroll LIVE habilitado: el executor volvera "
                        "a revalidar con snapshot fresco antes de escribir."
                        if ENABLE_LIVE_COMPUTER_REROLL
                        else
                        "El rechazo automatico sigue desactivado."
                    )
                ),

                "data": {
                    "offer":
                        best_reroll,

                    "offer_reroll":
                        offer_reroll,
                },
            }
        )



    # ========================================================
    # ACCEPT-BEFORE-EXPIRY SAFETY V2.1 - OBSERVER
    # ========================================================
    #
    # Esta capa sustituye al watcher legacy de caducidad.
    # La necesidad de aceptar se decide simulando la pérdida
    # simultánea de clusters de ofertas y recalculando
    # SOLVENCY_GUARANTEE desde cero.
    #
    # Aún NO ejecuta ACCEPT_OFFER automáticamente.
    # ========================================================

    urgent_expiry_clusters = (
        accept_expiry_safety.get(
            "urgent_clusters",
            [],
        )
        or []
    )

    watch_expiry_clusters = (
        accept_expiry_safety.get(
            "watch_clusters",
            [],
        )
        or []
    )

    if (
        urgent_expiry_clusters
        and
        not operations_locked
    ):

        urgent_cluster = (
            urgent_expiry_clusters[
                0
            ]
        )

        player_names = ", ".join(
            urgent_cluster.get(
                "player_names",
                [],
            )
        )

        candidates.append(
            {
                "type":
                    "ACCEPT_BEFORE_EXPIRY_SAFETY",

                "priority":
                    calculate_accept_expiry_priority(
                        balance=balance,
                        phase=phase,
                    ),

                "action":
                    "ACCEPT_CLUSTER_BEFORE_EXPIRY",

                "executable":
                    bool(
                        ENABLE_LIVE_ACCEPT_BEFORE_EXPIRY
                    ),

                "executor":
                    (
                        "AUTOPILOT"
                        if ENABLE_LIVE_ACCEPT_BEFORE_EXPIRY
                        else None
                    ),

                "reason": (
                    f"Cluster crítico de ofertas: {player_names}. "
                    "Perderlo rompe SOLVENCY_GUARANTEE y el límite "
                    "efectivo ya está dentro del margen operativo. "
                    + (
                        "Aceptacion LIVE habilitada: el executor "
                        "refrescara Biwenger y revalidara TODO antes "
                        "de aceptar una sola oferta."
                        if ENABLE_LIVE_ACCEPT_BEFORE_EXPIRY
                        else
                        "Observer: aceptacion LIVE desactivada."
                    )
                ),

                "data": {
                    "cluster":
                        urgent_cluster,

                    "accept_expiry_safety":
                        accept_expiry_safety,
                },
            }
        )

    elif (
        watch_expiry_clusters
        and
        not operations_locked
    ):

        watch_cluster = (
            watch_expiry_clusters[
                0
            ]
        )

        player_names = ", ".join(
            watch_cluster.get(
                "player_names",
                [],
            )
        )

        candidates.append(
            {
                "type":
                    "ACCEPT_BEFORE_EXPIRY_WATCH",

                "priority":
                    PRIORITY[
                        "ACCEPT_EXPIRY_WATCH"
                    ],

                "action":
                    "WATCH_CRITICAL_EXPIRY_CLUSTER",

                "executable":
                    False,

                "executor":
                    None,

                "reason": (
                    f"Cluster crítico de ofertas: {player_names}. "
                    "Perderlo rompería SOLVENCY_GUARANTEE, pero "
                    "todavía no estamos dentro del margen operativo "
                    "de aceptación. Debe conservarse y vigilarse."
                ),

                "data": {
                    "cluster":
                        watch_cluster,

                    "accept_expiry_safety":
                        accept_expiry_safety,
                },
            }
        )

    # ========================================================
    # MARKET LISTING LIFECYCLE
    # ========================================================

    renewal_candidates = (
        listing_lifecycle.get(
            "renew_required",
            [],
        )
        or []
    )

    urgent_renewals = (
        listing_lifecycle.get(
            "renew_urgent",
            [],
        )
        or []
    )

    # EL PROTEGIDO NO GASTA LA VUELTA (04/11/2026). El 04/11 Boye estaba
    # en `proteger`, era el primero de la cola y el escritor frenaba su
    # renovacion en cada vuelta; la de Chust no se proponia nunca.
    # Encendido, la renovacion de un protegido no entra en el plan y la
    # siguiente se queda la vuelta. El tablero de publicaciones (el
    # panel) no se toca.
    if protegidos_del_plan is not None:
        renovables = fuera_los_protegidos(
            renewal_candidates,
            protegidos_del_plan,
        )

        renewal_candidates = renovables["quedan"]

        no_se_renuevan = renovables["fuera"]

        urgent_renewals = fuera_los_protegidos(
            urgent_renewals,
            protegidos_del_plan,
        )["quedan"]

    if (
        renewal_candidates
        and
        not operations_locked
    ):

        # Solo una renovacion por ciclo, y siempre la que de
        # verdad corre peligro antes que la que aun tiene
        # medio dia de vida.
        renewal_urgent = bool(
            urgent_renewals
        )

        renewal = (
            urgent_renewals[0]
            if renewal_urgent
            else renewal_candidates[0]
        )

        renewal_priority_key = (
            "MARKET_LISTING_RENEW_URGENT"
            if renewal_urgent
            else "MARKET_LISTING_RENEW"
        )

        candidates.append(
            {
                "type":
                    renewal_priority_key,

                "priority":
                    PRIORITY[
                        renewal_priority_key
                    ],

                "renew_urgent":
                    renewal_urgent,

                "action":
                    (
                        "RENEW_MARKET_LISTING"
                        if ENABLE_LIVE_MARKET_LISTING_RENEW
                        else "RENEW_MARKET_LISTING_WATCH"
                    ),

                "executable":
                    bool(
                        ENABLE_LIVE_MARKET_LISTING_RENEW
                    ),

                "executor":
                    (
                        "AUTOPILOT"
                        if ENABLE_LIVE_MARKET_LISTING_RENEW
                        else None
                    ),

                "reason": (
                    f"La publicacion de {renewal.get('name')} "
                    "caduca antes de terminar el siguiente ciclo "
                    "Computer. "
                    + (
                        f"Quedan "
                        f"{renewal.get('hours_to_expiry')} h: "
                        "urgente. "
                        if renewal_urgent
                        else
                        f"Aun quedan "
                        f"{renewal.get('hours_to_expiry')} h, "
                        "no adelanta a una puja. "
                    )
                    + (
                        "Renovacion LIVE habilitada."
                        if ENABLE_LIVE_MARKET_LISTING_RENEW
                        else
                        "Observer: renovacion automatica desactivada."
                    )
                ),

                "data": {
                    "listing":
                        renewal,
                },
            }
        )

    # ========================================================
    # RIESGO DE CARTERA
    # ========================================================

    urgent_exits = [
        player

        for player in portfolio.get(
            "exits",
            [],
        )

        if player.get(
            "portfolio_action"
        )
        in {
            "EXIT_RISK",
            "CUT_LOSS",
            "TAKE_PROFIT",
        }
    ]

    if (
        urgent_exits
        and
        phase not in RISKY_PHASES
    ):

        urgent_exits.sort(
            key=lambda player:
                player.get(
                    "portfolio_priority",
                    0,
                ),
            reverse=True,
        )

        best_exit = (
            urgent_exits[
                0
            ]
        )

        candidates.append(
            {
                "type":
                    "PLAYER_RISK_EXIT",

                "priority":
                    PRIORITY[
                        "PLAYER_RISK_EXIT"
                    ],

                "action":
                    "CONSIDER_PLAYER_EXIT",

                "executable":
                    False,

                "executor":
                    None,

                "reason":
                    best_exit.get(
                        "portfolio_reason"
                    ),

                "data": {
                    "player":
                        best_exit,
                },
            }
        )

    # ========================================================
    # ESPECULACION
    # ========================================================

    budget = (
        speculation.get(
            "budget",
            {},
        )
        or {}
    )

    # EL OTRO BOLSILLO (21/08/2026)
    #
    # `budget` es el de especular. Mejorar el once tiene el suyo,
    # con las mismas puertas de solvencia y otra cantidad detras.
    acquisition_budget = (
        speculation.get(
            "acquisition_budget",
            {},
        )
        or {}
    )

    executable_buys = (
        speculation.get(
            "executable_buys",
            [],
        )
        or []
    )

    speculation_phase_allowed = (
        phase
        in {
            "NORMAL",
            "PREPARATION",
        }
    )

    # ============================================================
    # SE PUEDE COMPRAR CON SALDO NEGATIVO
    #
    # Aqui habia un `balance >= 0` que bloqueaba la compra entera
    # mientras se debiese un euro. Retirado el 17/08/2026 por
    # decision del dueño, y no es una relajacion: es quitar una
    # puerta vieja que contradecia al sistema que vino despues.
    #
    # QUIEN PROTEGE AHORA
    #
    #     `budget.get("enabled")`, que ya esta en esta misma
    #     condicion y es mucho mas fino. Con saldo negativo, el
    #     presupuesto de especulacion exige TODO esto antes de
    #     abrir un euro:
    #
    #       - SOLVENCY_GUARANTEE garantizada: que el plan de
    #         ventas cubra la deuda.
    #       - `debt_window_open`: que el calendario permita
    #         endeudarse ahora. Siempre se puede vender la vispera
    #         de la jornada; a noventa minutos del partido, no.
    #       - `temporary_debt.allowed` y un `headroom` positivo,
    #         que es cuanta deuda MAS es segura.
    #
    #     Y el importe de la puja sale de ese mismo presupuesto,
    #     asi que la exposicion queda acotada por el headroom, no
    #     por la caja.
    #
    # O sea que el freno no desaparece: pasa de "¿tienes dinero?"
    # a "¿puedes devolverlo y te da tiempo a venderlo?", que es la
    # pregunta correcta en un fantasy.
    # ============================================================

    # ============================================================
    # LA QUINTA PARED (21/08/2026)
    #
    # La puerta de entrada a comprar era:
    #
    #     budget["enabled"] and executable_buys
    #
    # Las dos cosas son de ESPECULAR. `budget` es el presupuesto
    # de apuestas y `executable_buys` es la lista del scoring
    # antiguo. O sea: para fichar un titular habia que tener antes
    # permiso para apostar y una apuesta pendiente.
    #
    # Con el presupuesto de especulacion por debajo de 150.000 EUR
    # -que es lo normal con la caja baja- esta puerta se cerraba
    # entera y el tablero de adquisicion no llegaba ni a mirarse,
    # tuviera lo que tuviera dentro.
    #
    # Ahora hay dos llaves. La de especular es la de siempre y no
    # se toca. La de fichar exige su propio presupuesto y que el
    # tablero traiga algo pujable. Ninguna de las dos abre nada
    # que las puertas de solvencia no hayan abierto ya: Hard
    # Safety, la ventana de deuda y MAX_SAFE_DEBT siguen delante
    # de las dos.
    # ============================================================

    hay_lista_de_especulacion = bool(executable_buys)

    hay_objetivo_de_fichaje = bool(
        (acquisition_board or {}).get("available")
        and int(
            (acquisition_board or {}).get("biddable") or 0
        )
        > 0
    )

    if (
        speculation_phase_allowed
        and
        (
            (
                budget.get("enabled")
                and hay_lista_de_especulacion
            )
            or
            (
                acquisition_budget.get("enabled")
                and hay_objetivo_de_fichaje
            )
        )
        and
        not hard_safety_mode
    ):

        # ----------------------------------------------------
        # QUIEN ELIGE AL OBJETIVO
        # ----------------------------------------------------
        #
        # Si tenemos el tablero de adquisicion, el objetivo sale
        # de ahi: es el que esta valorado en euros, con su puja
        # optima calculada contra la participacion medida de cada
        # rival y pasado por las barreras de rendimiento.
        #
        # `executable_buys` es la lista del scoring antiguo. Solo
        # se usa si el tablero no esta disponible, para no dejar
        # a Pepe sin operar por un fallo de telemetria.
        #
        # Y SI NO SE PUDO MIRAR LO PUESTO, LA LISTA SE VACIA:
        # un conjunto vacio de pujas vivas no autoriza a repetir
        # (doctrina 24). El respaldo prefiere no operar a operar
        # a ciegas.
        # LA ORDEN DEL GESTOR (17/10/2026): los `no_pujar` ni se eligen.
        # Antes solo los paraba el executor, y el ciclo volvia a elegir
        # al vetado cada hora (Manu Sanchez): una vuelta perdida sin
        # pasar al siguiente. Con la orden apagada, vacio.
        try:
            from src.actions.la_orden_del_gestor import vetados as _vetados

            no_se_pujan = set(_vetados())
        except Exception:                           # noqa: BLE001
            no_se_pujan = set()

        executable_buys = [
            player
            for player in executable_buys
            if int(player.get("id") or 0) not in no_se_pujan
        ]

        pendientes_legacy = (
            [
                player
                for player in executable_buys
                if int(player.get("id") or 0)
                not in players_with_live_bid(speculation)
            ]
            if se_sabe_que_hay_puesto(speculation)
            else []
        )

        # Sin lista antigua no hay respaldo, y ahora se puede
        # llegar aqui sin ella: la via de fichajes no la necesita.
        # `executable_buys[0]` sobre una lista vacia reventaba el
        # ciclo entero.
        #
        # EL RESPALDO TAMBIEN SE ABSTIENE A CIEGAS (19/09/2026)
        #
        #     Sin esta condicion el arreglo de arriba no servia de
        #     nada: con `pendientes_legacy` vacia se caia a
        #     `executable_buys[0]` sin filtrar, que es
        #     exactamente el camino que repite una puja ya
        #     puesta. Vaciar la lista y luego coger el primero de
        #     la lista sin vaciar es no haber hecho nada.
        objetivo = (
            pendientes_legacy[0]
            if pendientes_legacy
            else (
                executable_buys[0]
                if executable_buys
                and se_sabe_que_hay_puesto(speculation)
                else None
            )
        )

        fuente_objetivo = "SPECULATION_SCORING"
        puja_recomendada = 0
        motivo_objetivo = None

        # Los que ya tienen puja nuestra viva no se repiten: el
        # ciclo baja al siguiente de la lista.
        #
        # Y SI NO SE HA PODIDO MIRAR, NO SE ELIGE (19/09/2026)
        #
        #     Un conjunto vacio significaba "no tenemos nada
        #     puesto" y "no he podido mirar" a la vez, y este
        #     sitio leia la segunda como via libre. De ahi
        #     salieron las nueve escrituras de Maffeo del 18/09.
        lo_puesto_se_sabe = se_sabe_que_hay_puesto(speculation)

        ya_pujados = players_with_live_bid(
            speculation
        )

        mejor = (
            best_acquisition_target(
                acquisition_board,
                exclude_ids=set(ya_pujados) | no_se_pujan,
            )
            if lo_puesto_se_sabe
            else None
        )

        # ----------------------------------------------------
        # LA PUERTA TRASERA DEL BECARIO
        # ----------------------------------------------------
        #
        # Si el tablero esta DISPONIBLE y aun asi no devuelve
        # objetivo, la respuesta correcta es "hoy no se compra
        # nada mas", no "que elija el scoring antiguo".
        #
        # Paso el 16/08/2026 a las 20:48: con las tres pujas
        # buenas ya colocadas, el tablero se quedaba sin
        # candidatos libres y el ciclo siguiente habria vuelto a
        # la lista vieja para comprar algo que el analista habia
        # descartado. El becario entrando por la ventana.
        #
        # El respaldo existe para cuando el tablero FALLA, no
        # para cuando dice que no.
        tablero_manda = bool(
            (acquisition_board or {}).get("available")
        )

        if tablero_manda and mejor is None:
            objetivo = None

        elif mejor is not None:
            objetivo = {
                **(mejor.get("player") or {}),
                "id": mejor.get("id"),
                "name": mejor.get("name"),
                "price": mejor.get("market_price"),
            }
            fuente_objetivo = "ACQUISITION_BOARD"
            puja_recomendada = int(
                mejor.get("bid") or 0
            )
            motivo_objetivo = mejor.get("reason")

        # LA HUCHA (02/11/2026, `src/analysis/la_hucha.py`). Con
        # `BORDALAS_LA_HUCHA` y la hucha activa, el objetivo que no cabe
        # en lo libre de la foto de la vuelta no se elige para comprar:
        # queda en observacion (SPECULATION_WATCH, LA_HUCHA). Si se
        # eligiera, el ejecutor lo pararia igual (SPECULATION_SIN_HUCHA)
        # pero la compra (400) le quitaria cada vuelta el hueco a renovar
        # sin prisa (350). Apagada, None y nada cambia.
        frenado_por_la_hucha = None

        if objetivo is not None:
            try:
                from src.analysis.la_hucha import frena_la_especulacion

                frenado_por_la_hucha = frena_la_especulacion(
                    snapshot,
                    objetivo.get("id"),
                    max(
                        int(puja_recomendada or 0),
                        int(objetivo.get("price") or 0),
                    ),
                )
            except Exception:                       # noqa: BLE001
                frenado_por_la_hucha = None

        if objetivo is None:

            candidates.append(
                {
                    "type":
                        "SPECULATION_WATCH",

                    "priority":
                        PRIORITY[
                            "SPECULATION_WATCH"
                        ],

                    "action":
                        "WATCH_SPECULATION",

                    "executable":
                        False,

                    "executor":
                        None,

                    "reason": (
                        "Todos los objetivos valorados que "
                        "compensan ya tienen puja nuestra viva. "
                        "No se compra por comprar."
                    ),

                    "data": {
                        "already_bid":
                            sorted(ya_pujados),
                    },
                }
            )

        elif frenado_por_la_hucha is not None:

            candidates.append(
                {
                    "type":
                        "SPECULATION_WATCH",

                    "priority":
                        PRIORITY[
                            "SPECULATION_WATCH"
                        ],

                    "action":
                        "WATCH_SPECULATION",

                    "executable":
                        False,

                    "executor":
                        None,

                    "reason": (
                        f"{objetivo.get('name')}: no cabe en lo libre "
                        "de la hucha. No se compra con el dinero "
                        "apartado."
                    ),

                    "data": {
                        "motivo":
                            "LA_HUCHA",

                        "player":
                            objetivo,

                        "hucha":
                            frenado_por_la_hucha,
                    },
                }
            )

        else:
            # LA PRIORIDAD DE PUJAR, POR EL RELOJ (22/09/2026)
            #
            #     400 fijo pierde contra cobrar (650), caducidad
            #     urgente (680) y renovar urgente (690) —y gana a
            #     renovar sin prisa (350) a las cuatro de la
            #     tarde, cuando la puja no corre ninguna prisa—.
            #
            #     Lo que se pierde por esperar una vuelta NO es lo
            #     mismo a cada hora: dentro de la ventana del
            #     reset se pierde EL JUGADOR, porque la subasta se
            #     resuelve y no vuelve. Fuera, nada.
            #
            #     APAGADO de fabrica: sin
            #     `BORDALAS_PUJAR_EN_LA_VENTANA` esto devuelve el
            #     mismo 400 de siempre. Ver `la_hora_de_pujar`.
            hora_de_pujar = _la_hora_de_pujar(snapshot)

            candidates.append(
                {
                    "type":
                        "SPECULATION_BUY",

                "priority":
                    hora_de_pujar["prioridad"],

                "hora_de_pujar":
                    hora_de_pujar,

                "action":
                    "BUY_SPECULATION",

                "executable":
                    bool(
                        ENABLE_LIVE_SPECULATION_BUY
                    ),

                "executor":
                    (
                        "AUTOPILOT"
                        if ENABLE_LIVE_SPECULATION_BUY
                        else None
                    ),

                "reason": (
                    (
                        f"{objetivo.get('name')}: "
                        f"{motivo_objetivo} "
                        if motivo_objetivo
                        else
                        "Existe una oportunidad especulativa "
                        "dentro del presupuesto autorizado. "
                    )
                    + (
                        "Compra LIVE habilitada con read-before-write "
                        "y revalidacion completa."
                        if ENABLE_LIVE_SPECULATION_BUY
                        else
                        "Observer: compra automatica desactivada."
                    )
                ),

                "data": {
                    "player":
                        objetivo,

                    "budget":
                        budget,

                    # El presupuesto de fichar viaja con la
                    # decision para que quien escribe en Biwenger
                    # revalide contra el mismo numero con el que
                    # se decidio, y no contra el de especular.
                    "acquisition_budget":
                        acquisition_budget,

                    "intent":
                        (mejor or {}).get("intent"),

                    "target_source":
                        fuente_objetivo,

                    "recommended_bid":
                        puja_recomendada,

                    "acquisition_target":
                        mejor,
                },
            }
        )

    elif (
        speculation.get(
            "buy_candidates"
        )
        and
        phase not in LOCK_PHASES
    ):

        candidates.append(
            {
                "type":
                    "SPECULATION_WATCH",

                "priority":
                    PRIORITY[
                        "SPECULATION_WATCH"
                    ],

                "action":
                    "WATCH_SPECULATION",

                "executable":
                    False,

                "executor":
                    None,

                "reason": (
                    "Existen senales especulativas para "
                    "vigilar, pero no una compra automatica "
                    "autorizada."
                ),

                "data": {
                    "candidates":
                        speculation[
                            "buy_candidates"
                        ][
                            :5
                        ],
                },
            }
        )

    # ========================================================
    # UNA PUJA BLOQUEADA TIENE QUE VERSE (19/09/2026)
    # ========================================================
    #
    #     El 19/09 la cola salia con cinco entradas y ninguna era
    #     una puja, teniendo `biddable: 1` y a Chust valorado en
    #     2.278.096. Costo media manana entender por que.
    #
    #     El motivo era que TODO el bloque de compra cuelga de
    #     `acquisition_budget.enabled`, y con el saldo en rojo
    #     sale `SIN_CAPACIDAD`. Dentro hay dos salidas
    #     —SPECULATION_BUY y SPECULATION_WATCH— y no se ejecuta
    #     ninguna: no se anade NADA.
    #
    #     `SOLVENCY_GUARANTEE` sale con `executable: false` y su
    #     motivo, y nadie se pregunta por que no esta. Esto hace
    #     lo mismo con la puja.
    #
    #     NO ES EJECUTABLE Y NO PUEDE PRESIDIR: `build_action_queue`
    #     filtra `executable=True`, asi que no entra en la cola
    #     ejecutable; y su prioridad esta por debajo de IDLE, que
    #     se anade siempre, asi que no puede ser `candidates[0]`.
    hay_pujable = (
        safe_int(
            (acquisition_board or {}).get("biddable")
        )
        > 0
    )

    ya_hay_puja = any(
        item.get("type")
        in ("SPECULATION_BUY", "SPECULATION_WATCH")
        for item in candidates
    )

    if hay_pujable and not ya_hay_puja:

        motivo_presupuesto = (
            acquisition_budget.get("blocked_by")
            or (
                "PRESUPUESTO_APAGADO"
                if not acquisition_budget.get("enabled")
                else "FASE"
            )
        )

        candidates.append(
            {
                "type":
                    "PUJA_BLOQUEADA",

                "priority":
                    PRIORITY[
                        "PUJA_BLOQUEADA"
                    ],

                "action":
                    "NONE",

                "executable":
                    False,

                "executor":
                    None,

                "blocked_by":
                    motivo_presupuesto,

                "reason": (
                    f"Hay "
                    f"{safe_int((acquisition_board or {}).get('biddable'))}"
                    f" candidato(s) pujable(s) y no se genera "
                    f"ninguna puja: "
                    f"{acquisition_budget.get('reason') or motivo_presupuesto}"
                ),

                "data": {
                    "biddable": safe_int(
                        (acquisition_board or {}).get("biddable")
                    ),
                    "actionable": safe_int(
                        (acquisition_board or {}).get("actionable")
                    ),
                    "acquisition_budget": acquisition_budget,
                },
            }
        )

    candidates.append(
        {
            "type":
                "IDLE",

            "priority":
                PRIORITY[
                    "IDLE"
                ],

            "action":
                "WAIT",

            "executable":
                False,

            "executor":
                None,

            "reason":
                (
                    "No existe ninguna accion "
                    "prioritaria en este ciclo."
                ),

            "data":
                {},
        }
    )

    add_temporal_gate(
        candidates=
            candidates,

        temporal_gate=
            temporal_gate,
    )

    candidates.sort(
        key=lambda item:
            item[
                "priority"
            ],
        reverse=True,
    )

    # Una accion que acaba de fallar al escribir en Biwenger no
    # puede monopolizar la cola ciclo tras ciclo. Se desactiva
    # temporalmente -no se borra- para que el resto avance.
    backoff_report = (
        apply_backoff_to_candidates(
            candidates=
                candidates,

            state=
                failure_backoff,
        )
    )

    # V10.1: la preocupacion principal sigue siendo candidates[0]
    # para preservar compatibilidad. En paralelo exponemos la
    # primera accion realmente ejecutable y una cola SHADOW.
    action_queue = build_action_queue(
        candidates
    )

    action_decision = (
        action_queue[0]
        if action_queue
        else None
    )

    shadow_candidates = list(candidates)

    shadow_speculation = (
        build_shadow_speculation_candidate(
            speculation=speculation,
            solvency=solvency,
            phase=phase,
            hard_safety_mode=hard_safety_mode,
            operations_locked=operations_locked,
        )
    )

    # Si BUY_SPECULATION ya existe como accion LIVE, no duplicamos
    # el mismo jugador en la cola shadow.
    if (
        shadow_speculation is not None
        and not any(
            item.get("action") == "BUY_SPECULATION"
            and item.get("executable", False)
            for item in shadow_candidates
        )
    ):
        shadow_candidates.append(
            shadow_speculation
        )

    shadow_action_queue = build_action_queue(
        shadow_candidates,
        shadow=True,
    )

    shadow_action_decision = (
        shadow_action_queue[0]
        if shadow_action_queue
        else None
    )

    return {
        "decision":
            candidates[
                0
            ],

        "action_decision":
            action_decision,

        "action_queue":
            action_queue,

        "failure_backoff":
            backoff_report,

        "acquisition_board":
            acquisition_board,

        "shadow_action_decision":
            shadow_action_decision,

        "shadow_action_queue":
            shadow_action_queue,

        "candidates":
            candidates,

        "state": {
            "balance":
                balance,

            "phase":
                phase,

            "target_matchday":
                deadline.get(
                    "target_matchday"
                ),

            "next_matchday":
                deadline.get(
                    "next_matchday"
                ),

            "calendar":
                calendar,

            "deadline":
                deadline,

            "temporal_gate":
                temporal_gate,

            "operations_locked":
                operations_locked,

            "seconds_to_deadline":
                seconds_to_deadline,

            "hours_to_deadline":
                hours_remaining(
                    seconds_to_deadline
                ),

            "lineup_risk":
                lineup_risk,

            "lineup_pressure_score":
                pressure_score,

            "hard_safety":
                hard_safety,

            "solvency":
                solvency,

            "t15_forecast":
                t15_forecast,

            "franchise":
                franchise,

            "lineup":
                lineup_state,

            "lineup_monitor":
                lineup_monitor,

            "liquidity":
                liquidity,

            # A quien se ha dejado sin publicar y por que. Un filtro
            # que no se puede mirar es un filtro que nadie revisa.
            "no_se_publican":
                publicables.get(
                    "no_se_publican",
                    [],
                ),

            # EL PROTEGIDO NO GASTA LA VUELTA (04/11/2026): solo
            # encendido, a quien no se renueva ni se cobra por la orden.
            **(
                {
                    "no_se_renuevan":
                        no_se_renuevan,

                    "no_se_cobran":
                        no_se_cobran,
                }
                if protegidos_del_plan is not None
                else {}
            ),

            # CONSERVAR SE RESPETA (23/12/2026): solo encendido, a quien
            # no se cobra por estar en `conservar`.
            **(
                {
                    "no_se_cobran_por_conservar":
                        no_se_cobran_por_conservar,
                }
                if no_se_cobran_por_conservar is not None
                else {}
            ),

            # EL MOTOR VIEJO MIRA EL PLAZO (30/12/2026): solo encendido, las
            # ofertas que no se cobran por no faltar caja ni estar cerca del
            # plazo (vacio si se cobra o no hay ninguna).
            **(
                {
                    "no_se_cobran_por_el_plazo":
                        no_se_cobran_por_el_plazo,
                }
                if no_se_cobran_por_el_plazo is not None
                else {}
            ),

            "offers":
                offers,

            "offer_decisions":
                offer_decisions,

            "offer_reroll":
                offer_reroll,

            # Las ofertas que no se rerollean porque otro modulo va a
            # vender a su jugador, y quien.
            "no_se_rerollean":
                rerolleables.get(
                    "no_se_rerollean",
                    [],
                ),

            "accept_expiry_safety":
                accept_expiry_safety,

            "listing_lifecycle":
                listing_lifecycle,

            "portfolio":
                portfolio,

            "speculation":
                speculation,
        },
    }
