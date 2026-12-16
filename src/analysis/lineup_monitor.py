import json

from datetime import datetime

from pathlib import Path

from src.analysis.lineup_engine import (
    build_lineup,
)


STATE_DIRECTORY = (
    Path("data")
    / "lineup_monitor"
)


STATE_FILE = (
    STATE_DIRECTORY
    / "state.json"
)


# ============================================================
# STATE
# ============================================================


def ensure_state_directory() -> None:

    STATE_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )


def get_selected_ids(
    lineup: dict,
) -> list[int]:

    return sorted(
        int(
            player[
                "id"
            ]
        )

        for player in lineup.get(
            "selected",
            []
        )
    )


def get_selected_lookup(
    lineup: dict,
) -> dict[int, dict]:

    return {
        int(
            player[
                "id"
            ]
        ):
            player

        for player in lineup.get(
            "selected",
            []
        )
    }


def load_lineup_monitor_state() -> dict | None:

    if not STATE_FILE.exists():

        return None

    try:

        with open(
            STATE_FILE,
            "r",
            encoding="utf-8",
        ) as file:

            return (
                json.load(
                    file
                )
            )

    except (
        OSError,
        json.JSONDecodeError,
    ):

        return None


def save_lineup_monitor_state(
    lineup: dict,
) -> None:

    ensure_state_directory()

    selected = []

    for player in lineup.get(
        "selected",
        [],
    ):

        selected.append(
            {
                "id":
                    int(
                        player[
                            "id"
                        ]
                    ),

                "name":
                    player.get(
                        "name"
                    ),

                "lineup_position":
                    int(
                        player.get(
                            "lineup_position",
                            0,
                        )
                        or 0
                    ),


                "automatic_lineup":
                    bool(
                        player.get(
                            "automatic_lineup",
                            False,
                        )
                    ),

                "availability_label":
                    player.get(
                        "availability_label"
                    ),

                "external_lineup_status":
                    player.get(
                        "external_lineup_status",
                        "UNKNOWN",
                    ),

                "external_lineup_confidence":
                    player.get(
                        "external_lineup_confidence",
                        0,
                    ),
            }
        )

    state = {
        "saved_at":
            datetime.now().isoformat(
                timespec="seconds"
            ),

        "formation_name":
            lineup.get(
                "formation_name"
            ),

        "playable_count":
            lineup.get(
                "playable_count"
            ),

        "external_source_state":
            lineup.get(
                "external_source_state"
            ),

        "external_updated_at":
            lineup.get(
                "external_updated_at"
            ),

        "selected_ids":
            get_selected_ids(
                lineup
            ),

        "selected":
            selected,
    }

    with open(
        STATE_FILE,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            state,
            file,
            ensure_ascii=False,
            indent=2,
        )


# ============================================================
# CAMBIOS EXTERNOS
# ============================================================


def is_external_deterioration(
    previous: str,
    current: str,
) -> bool:

    ranking = {
        "TITULAR":
            5,

        "PROBABLE":
            4,

        "UNKNOWN":
            3,

        "DUDA":
            2,

        "SUPLENTE":
            1,

        "NO_CONVOCADO":
            0,
    }

    return (
        ranking.get(
            current,
            3,
        )
        <
        ranking.get(
            previous,
            3,
        )
    )


def is_serious_external_deterioration(
    previous: str,
    current: str,
) -> bool:

    return bool(
        previous
        in {
            "TITULAR",
            "PROBABLE",
        }

        and
        current
        in {
            "DUDA",
            "SUPLENTE",
            "NO_CONVOCADO",
        }
    )


# ============================================================
# COMPARE
# ============================================================


def compare_lineups(
    previous_state: dict | None,
    current_lineup: dict,
) -> dict:

    current_ids = (
        get_selected_ids(
            current_lineup
        )
    )

    current_lookup = (
        get_selected_lookup(
            current_lineup
        )
    )

    if previous_state is None:

        return {
            "baseline":
                True,

            "changed":
                False,

            "significant_change":
                False,

            "added":
                [],

            "removed":
                [],

            "state_changes":
                [],

            "external_changes":
                [],

            "reason":
                (
                    "No existe estado anterior. "
                    "Se creara la linea base del XI."
                ),
        }

    previous_ids = {
        int(
            player_id
        )

        for player_id in previous_state.get(
            "selected_ids",
            []
        )
    }

    current_id_set = set(
        current_ids
    )

    added_ids = (
        current_id_set
        - previous_ids
    )

    removed_ids = (
        previous_ids
        - current_id_set
    )

    previous_lookup = {
        int(
            player[
                "id"
            ]
        ):
            player

        for player in previous_state.get(
            "selected",
            []
        )
    }

    added = [
        current_lookup[
            player_id
        ]

        for player_id in added_ids

        if player_id in current_lookup
    ]

    removed = [
        previous_lookup[
            player_id
        ]

        for player_id in removed_ids

        if player_id in previous_lookup
    ]

    state_changes = []

    external_changes = []

    shared_ids = (
        previous_ids
        & current_id_set
    )

    significant_change = bool(
        added
        or removed
    )

    for player_id in shared_ids:

        previous = (
            previous_lookup.get(
                player_id,
                {}
            )
        )

        current = (
            current_lookup.get(
                player_id,
                {}
            )
        )


        previous_auto = bool(
            previous.get(
                "automatic_lineup",
                False,
            )
        )

        current_auto = bool(
            current.get(
                "automatic_lineup",
                False,
            )
        )

        previous_position = int(
            previous.get(
                "lineup_position",
                0,
            )
            or 0
        )

        current_position = int(
            current.get(
                "lineup_position",
                0,
            )
            or 0
        )

        if (
            previous_auto
            != current_auto

            or
            previous_position
            != current_position
        ):

            state_changes.append(
                {
                    "id":
                        player_id,

                    "name":
                        current.get(
                            "name",
                            previous.get(
                                "name"
                            ),
                        ),


                    "previous_automatic":
                        previous_auto,

                    "current_automatic":
                        current_auto,

                    "previous_position":
                        previous_position,

                    "current_position":
                        current_position,
                }
            )

        previous_external = (
            previous.get(
                "external_lineup_status",
                "UNKNOWN",
            )
        )

        current_external = (
            current.get(
                "external_lineup_status",
                "UNKNOWN",
            )
        )

        if (
            previous_external
            != current_external
        ):

            deterioration = (
                is_external_deterioration(
                    previous=
                        previous_external,

                    current=
                        current_external,
                )
            )

            serious = (
                is_serious_external_deterioration(
                    previous=
                        previous_external,

                    current=
                        current_external,
                )
            )

            external_changes.append(
                {
                    "id":
                        player_id,

                    "name":
                        current.get(
                            "name",
                            previous.get(
                                "name"
                            ),
                        ),

                    "previous":
                        previous_external,

                    "current":
                        current_external,

                    "confidence":
                        current.get(
                            "external_lineup_confidence",
                            0,
                        ),

                    "deterioration":
                        deterioration,

                    "serious":
                        serious,
                }
            )

            if serious:

                significant_change = True


        if (
            previous_auto
            and
            not current_auto
        ):

            significant_change = True

    previous_formation = (
        previous_state.get(
            "formation_name"
        )
    )

    current_formation = (
        current_lineup.get(
            "formation_name"
        )
    )

    formation_changed = (
        previous_formation
        != current_formation
    )

    if formation_changed:

        significant_change = True

    changed = bool(
        added
        or removed
        or state_changes
        or external_changes
        or formation_changed
    )

    if not changed:

        reason = (
            "El XI recomendado no ha cambiado."
        )

    elif significant_change:

        reason = (
            "Se ha detectado un cambio relevante "
            "en el XI recomendado."
        )

    else:

        reason = (
            "Hay cambios menores en el estado "
            "del XI, pero no requieren actuacion."
        )

    return {
        "baseline":
            False,

        "changed":
            changed,

        "significant_change":
            significant_change,

        "formation_changed":
            formation_changed,

        "previous_formation":
            previous_formation,

        "current_formation":
            current_formation,

        "added":
            added,

        "removed":
            removed,

        "state_changes":
            state_changes,

        "external_changes":
            external_changes,

        "reason":
            reason,
    }


# ============================================================
# EL ONCE QUE HAY DE VERDAD EN BIWENGER
# ============================================================
#
# EL CASO (20/08/2026, dos horas antes del cierre)
#
#     "Tengo esta alineación en Biwenger y esta es la que tiene
#      Pepe. ¿Qué está pasando?"
#
#     Pepe recomendaba un 5-3-2 con Bigas. En Biwenger habia un
#     4-3-3 con Lucas Cepeda. Y el dashboard decia 11/11 en verde.
#
#     El monitor comparaba el XI recomendado de hoy contra el
#     ultimo XI que EL MISMO se habia anotado en
#     `data/lineup_monitor/state.json`. Nunca contra Biwenger.
#
#     Peor: la primera vez, el autopilot guardaba esa "linea base"
#     en el fichero SIN haberla enviado. Desde ese momento la
#     recomendacion coincidia con su propia libreta, salia
#     KEEP_LINEUP y no se escribia nunca mas. Se estaba comparando
#     consigo mismo.
#
# LA REGLA NUEVA, EN PALABRAS DEL DUEÑO
#
#     "Que haga lo que tenga que hacer, pero que siempre lea lo
#      que hay en Biwenger y luego lo ajuste."
#
#     Es read-before-write, la misma regla que ya gobierna las
#     compras y las ventas. La verdad esta fuera, no en un fichero
#     nuestro.
#
# DONDE ESTABA EL DATO
#
#     En el snapshot, desde el primer dia:
#     `rounds.data.league.standings[<mi id>].lineup` trae
#     `players` -mi once puesto- y `type` -mi dibujo-. Y mi id
#     esta en `league.user.id`.
#
#     Novena vez que el dato existe, se guarda y no lo mira nadie.


def _safe_int(value, default: int = 0) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return default


def live_lineup(snapshot: dict) -> dict | None:
    """El XI que Biwenger tiene puesto ahora mismo.

    SE LEE DONDE SE ESCRIBE (22/08/2026)

        Esto leia el once de
        `rounds.data.league.standings[].lineup`, que NO es el once
        de ahora: es el que quedo congelado en una jornada YA
        JUGADA. En el snapshot del 17/08 ese bloque apuntaba a
        `round.id 4899`, la jornada 1.

        El dueño lo vio de la forma mas simple posible: su
        Biwenger tenia el 4-4-2 correcto, con Pablo Ibáñez dentro,
        y el cartel seguia diciendo "dibujo 5-3-2, deberia entrar
        Pablo Ibáñez". Era su alineacion de la jornada 1, cuando
        ni siquiera tenia a ese jugador.

        Pepe escribe el once con `PUT /user`. Leerlo de la
        clasificacion de una jornada cerrada era escribir en un
        sitio y leer en otro: no podian coincidir nunca desde el
        momento en que la plantilla cambia.

        Y no era solo el cartel. Desde el 21/08 la decision de
        reescribir el once depende de esta comparacion, asi que un
        "no coincide" eterno se lleva por delante la unica accion
        que Pepe hace por ciclo -alinear va a prioridad 760 y
        fichar a 400- cada media hora, para siempre.

    LO QUE NO SE SABE, NO SE INVENTA

        Si el once real no viene en el snapshot se devuelve None.
        Antes se caia al de la jornada vieja, y comparar contra un
        dato equivocado es peor que no comparar: `compare_with_live`
        sabe tratar el None y vuelve a la memoria del ultimo XI
        escrito.

        El colector lo pide en cada ciclo, asi que esto se cura
        solo en media hora.
    """

    if not isinstance(snapshot, dict):
        return None

    alineacion = _current_lineup_block(snapshot)

    if alineacion is None:
        return None

    bruto = _raw_player_list(alineacion)

    # ============================================================
    # QUE NO VENGA LA LISTA NO ES QUE ESTE VACIA
    # ============================================================
    #
    # Medido contra Biwenger el 22/08/2026:
    #
    #   fields=*,lineup(*,players(*))  -> `players`: 11 fichas
    #   fields=*,lineup(*)             -> el bloque NO trae
    #                                     `players` en absoluto
    #
    # O sea que pedir mal el campo no devuelve una lista vacia:
    # devuelve un bloque SIN la clave. Y sin la clave no se sabe
    # nada del once, que es muy distinto de saber que no hay
    # ninguno.
    if bruto is None:
        return None

    ids = sorted({
        pid
        for pid in (_player_id(p) for p in bruto)
        if pid
    })

    # ============================================================
    # UN ONCE QUE NO SE SABE LEER NO ES UN ONCE VACIO
    # ============================================================
    #
    # El 22/08, con el arreglo ya subido, el cartel paso de decir
    # "falta Pablo Ibáñez" a decir "No hay ningun XI puesto en
    # Biwenger" y listar los once. El dueño tenia su XI puesto: lo
    # que pasaba es que la lista venia en un formato que este
    # lector no sabia deshacer y se quedaba en cero.
    #
    # Y cero jugadores no es un dato neutro: significa "hay que
    # poner el once entero", que es una escritura. Un fallo de
    # lectura no puede disparar una escritura.
    #
    # Asi que: lista vacia de verdad -> once vacio, y hay que
    # ponerlo. Lista con cosas dentro que no se saben leer ->
    # NO SE SABE, y manda la memoria del ultimo XI escrito.
    if bruto and not ids:
        return None

    return {
        "known": True,
        "source": "USER",
        "formation": alineacion.get("type"),
        "player_ids": ids,
        "date": alineacion.get("date"),
    }


def _raw_player_list(alineacion: dict) -> list | None:
    """
    La lista de jugadores, se llame como se llame.

    `playersID` es como se ESCRIBE. Al leer, Biwenger la devuelve
    como `players` y con fichas enteras dentro -medido el
    22/08/2026-.

    Devuelve None cuando NINGUNA de las claves existe, que es el
    caso de pedir `lineup(*)` sin los jugadores. Una lista vacia
    de verdad se devuelve como lista vacia: eso si es un once sin
    poner.
    """

    CLAVES = (
        "playersID",
        "players",
        "playersId",
        "playerIDs",
        "ids",
    )

    encontrada = None

    for clave in CLAVES:

        if clave not in alineacion:
            continue

        valor = alineacion.get(clave)

        if not isinstance(valor, list):
            continue

        if valor:
            return valor

        # Existe pero esta vacia. Se recuerda y se sigue mirando
        # por si otra clave si trae gente.
        encontrada = []

    return encontrada


def _player_id(item) -> int:
    """
    El id de un jugador, venga como venga: un numero, una ficha
    con `id`, o un hueco de la alineacion con el jugador dentro.
    """

    if isinstance(item, dict):

        for clave in ("id", "playerID", "player", "playerId"):

            valor = item.get(clave)

            # `player` puede ser a su vez una ficha.
            if isinstance(valor, dict):
                valor = valor.get("id")

            numero = _safe_int(valor)

            if numero:
                return numero

        return 0

    return _safe_int(item)


def _current_lineup_block(snapshot: dict) -> dict | None:
    """
    El bloque `lineup` de `GET /user`, que es donde Biwenger
    guarda la alineacion de la jornada que viene.

    Se aceptan varias formas porque la respuesta puede venir
    envuelta en `data` segun como se pida.
    """

    bruto = snapshot.get("user_lineup")

    for capa in (bruto, (bruto or {}).get("data")):

        if not isinstance(capa, dict):
            continue

        alineacion = capa.get("lineup")

        if isinstance(alineacion, dict):
            return alineacion

        # Ya viene desenvuelto.
        if capa.get("playersID") or capa.get("players"):
            return capa

    return None


def compare_with_live(
    live: dict | None,
    selected: list,
    formation_name: str | None,
) -> dict:
    """Lo recomendado contra lo que hay puesto de verdad.

    Se comparan las dos cosas que Biwenger guarda: quienes juegan
    y con que dibujo. Un mismo once declarado con otra formacion
    no es el mismo once.
    """

    recomendados = sorted(
        _safe_int(p.get("id"))
        for p in (selected or [])
        if _safe_int(p.get("id"))
    )

    nombres = {
        _safe_int(p.get("id")): p.get("name")
        for p in (selected or [])
    }

    if not live:
        return {
            "known": False,
            "matches": None,
            "reason": (
                "No se ha podido leer el XI que hay puesto en "
                "Biwenger. No se da por bueno: se sigue con la "
                "comparacion contra el ultimo XI escrito."
            ),
            "recommended_ids": recomendados,
        }

    # De donde salio el once con el que se compara. Si un dia
    # vuelve a leerse del sitio equivocado, se vera aqui antes que
    # en un cartel rojo que nadie sabe explicar.
    origen = live.get("source")

    puestos = live.get("player_ids") or []

    faltan = [
        {"id": pid, "name": nombres.get(pid)}
        for pid in recomendados
        if pid not in set(puestos)
    ]

    sobran = [
        {"id": pid}
        for pid in puestos
        if pid not in set(recomendados)
    ]

    dibujo_distinto = bool(
        live.get("formation")
        and formation_name
        and live["formation"] != formation_name
    )

    coincide = (
        not faltan
        and not sobran
        and not dibujo_distinto
    )

    if not puestos:
        motivo = "No hay ningun XI puesto en Biwenger."
    elif coincide:
        motivo = "El XI puesto en Biwenger ya es el recomendado."
    else:
        motivo = (
            f"El XI puesto en Biwenger no es el recomendado: "
            f"{len(faltan)} por entrar, {len(sobran)} por salir"
            + (
                f", dibujo {live.get('formation')} en vez de "
                f"{formation_name}"
                if dibujo_distinto
                else ""
            )
            + "."
        )

    return {
        "known": True,
        "matches": coincide,
        "source": origen,
        "live_formation": live.get("formation"),
        "live_player_ids": puestos,
        "recommended_formation": formation_name,
        "recommended_ids": recomendados,
        "missing_in_biwenger": faltan,
        "extra_in_biwenger": sobran,
        "formation_differs": dibujo_distinto,
        "reason": motivo,
    }


# ============================================================
# BUILD
# ============================================================


def _el_once_mira_el_calendario() -> bool:
    """
    Si el once QUE SE ESCRIBE mira el partido de la proxima ronda
    (`BORDALAS_EL_CALENDARIO_EN_EL_ONCE`). Nunca lanza: si no se puede
    saber, no.
    """

    try:
        from src.analysis.el_once_mira_el_calendario import activa

        return bool(activa())

    except Exception:                               # noqa: BLE001
        return False


def _el_once_sin_los_que_se_van() -> bool:
    """
    Si el once QUE SE ESCRIBE deja fuera a los que se estan vendiendo
    y desempata con Jornada Perfecta
    (`BORDALAS_EL_ONCE_SIN_LOS_QUE_SE_VAN`). Nunca lanza: si no se
    puede saber, no.
    """

    try:
        from src.analysis.el_once_sin_los_que_se_van import activa

        return bool(activa())

    except Exception:                               # noqa: BLE001
        return False


def _el_once_que_se_puede_escribir() -> bool:
    """
    Si el once QUE SE ESCRIBE es siempre uno que el ejecutor acepta
    (`BORDALAS_EL_ONCE_QUE_SE_PUEDE_ESCRIBIR`). El UNICO sitio donde se
    lee el interruptor: el motor recibe el argumento y el ejecutor solo
    mira la marca. Nunca lanza: si no se puede saber, no.
    """

    try:
        from src.analysis.el_once_que_se_puede_escribir import activa

        return bool(activa())

    except Exception:                               # noqa: BLE001
        return False


def _el_que_se_queda_sin_dato() -> bool:
    """
    Si el once QUE SE ESCRIBE le da vara 0 al suplente de la alineacion
    confirmada (EL QUE SE QUEDA SIN DATO, `el_que_se_queda_sin_dato`).
    Nunca lanza: si no se puede saber, no.
    """

    try:
        from src.analysis.el_que_se_queda_sin_dato import activa

        return bool(activa())

    except Exception:                               # noqa: BLE001
        return False


def _los_arreglos_del_once() -> dict:
    """
    Lo que el once QUE SE ESCRIBE pide de mas a `build_lineup` por EL ONCE
    CALIBRADO (`el_once_calibrado`: el 0 % de FF a 0,05 y sin factor de
    linea). Vacio con los interruptores apagados. Nunca lanza: si no se
    puede saber, vacio.
    """

    try:
        from src.analysis.el_once_calibrado import argumentos_del_once

        argumentos = argumentos_del_once()

        return dict(argumentos) if isinstance(argumentos, dict) else {}

    except Exception:                               # noqa: BLE001
        return {}


def _la_titularidad_del_once() -> dict:
    """
    Lo que el once QUE SE ESCRIBE pide de mas a `build_lineup` por EL ONCE
    PESA LA TITULARIDAD (`el_once_pesa_la_titularidad`: la participacion
    por raiz de P). Vacio con el interruptor apagado. Nunca lanza: si no se
    puede saber, vacio.
    """

    try:
        from src.analysis.el_once_pesa_la_titularidad import argumentos_del_once

        argumentos = argumentos_del_once()

        return dict(argumentos) if isinstance(argumentos, dict) else {}

    except Exception:                               # noqa: BLE001
        return {}


def _no_se_puede_escribir(lineup: dict) -> bool:
    """
    True solo si el once trae la marca del once que se puede escribir
    (interruptor puesto) y el ejecutor NO lo aceptaria
    (`el_once_que_se_puede_escribir.admite`). Sin la marca, False: el
    monitor de siempre. Nunca lanza.
    """

    try:
        from src.analysis import el_once_que_se_puede_escribir as escribible

        if not isinstance(lineup, dict) or escribible.CLAVE not in lineup:
            return False

        return not escribible.admite(lineup)

    except Exception:                               # noqa: BLE001
        return False


def build_lineup_monitor_state(
    snapshot: dict,
    persist: bool = False,
) -> dict:

    # EL CALENDARIO, SOLO AQUI (12/10/2026)
    #
    #     Este es el once que acaba en SAVE_LINEUP. Es el UNICO que
    #     pide el partido de la proxima ronda: los que valoran (venta,
    #     liquidez, deuda segura, fichajes) llaman a `build_lineup`
    #     sin el. Con el interruptor apagado, la llamada de siempre.
    #
    # LOS QUE SE VAN, TAMBIEN SOLO AQUI (27/10/2026)
    #
    #     El 26/10 se escribio a Jonny, que la orden vendia esa noche, en
    #     vez de a Cardona. De este once beben SAVE_LINEUP, `live_lineup`,
    #     el panel, el `once_escrito` del cierre y el `once` de la mejora:
    #     pedirlo aqui lo cambia para todos ellos, y para nadie mas.
    #
    # EL ONCE QUE SE PUEDE ESCRIBIR, TAMBIEN SOLO AQUI (31/10/2026)
    #
    #     Un 3-4-3 con Boyé en duda ganaba al 3-5-2 sano y el ejecutor lo
    #     bloqueaba (`playable_count` < 11): se quedaba el once viejo, con
    #     el lesionado dentro. Pedido aqui, el once que llega a
    #     SAVE_LINEUP es uno que el ejecutor acepta. Apagado, la llamada
    #     de siempre (`que_se_puede_escribir=False`).
    #
    # EL SUPLENTE DE LA CONFIRMADA, TAMBIEN SOLO AQUI (04/12/2026)
    #
    #     La vuelta de las 21:07 del 04/12 pedia volver a meter a Cabrera,
    #     suplente en la alineacion confirmada del Espanyol, porque su
    #     escalon le daba un 50 % de salir del banquillo. Con el
    #     interruptor, en el once que se escribe su vara es 0. Apagado, ni
    #     se pasa el argumento: la llamada de siempre.
    #
    # EL ONCE CALIBRADO, TAMBIEN SOLO AQUI (05/12/2026)
    #
    #     El 0 % de FF juega con 0,05 y la vara va sin factor de linea
    #     (`el_once_calibrado`). Apagados, ni se pasan los argumentos.
    #
    # EL ONCE PESA LA TITULARIDAD, TAMBIEN SOLO AQUI (16/12/2026)
    #
    #     El 15/12 el once de la J17 llevaba a Cabrera (FF 40 %) y dejaba
    #     en el banquillo a Javi (80 %): la tabla de banquillo le contaba
    #     a Cabrera un 50 % de entrar como si fuera un partido entero. Con
    #     el interruptor, la participacion va por raiz de P
    #     (`el_once_pesa_la_titularidad`). Apagado, ni se pasa el argumento.
    lineup = (
        build_lineup(
            snapshot,
            con_calendario=_el_once_mira_el_calendario(),
            sin_los_que_se_van=_el_once_sin_los_que_se_van(),
            que_se_puede_escribir=_el_once_que_se_puede_escribir(),
            **(
                {"con_la_confirmada": True}
                if _el_que_se_queda_sin_dato()
                else {}
            ),
            **_los_arreglos_del_once(),
            **_la_titularidad_del_once(),
        )
    )

    previous_state = (
        load_lineup_monitor_state()
    )

    comparison = (
        compare_lineups(
            previous_state=
                previous_state,

            current_lineup=
                lineup,
        )
    )

    complete = (
        len(
            lineup.get(
                "selected",
                []
            )
        )
        == 11
    )

    # ========================================================
    # LO QUE MANDA ES BIWENGER
    # ========================================================
    #
    # `comparison` sigue calculandose porque explica bien QUE ha
    # cambiado en la recomendacion -quien entra, quien sale-, y
    # eso es lo que se cuenta en pantalla.
    #
    # Pero ya no decide. Decide `live`: si el once que hay puesto
    # no es el recomendado, se escribe. Da igual que la
    # recomendacion lleve tres dias sin moverse.

    live = live_lineup(snapshot)

    live_comparison = compare_with_live(
        live,
        lineup.get("selected", []) or [],
        lineup.get("formation_name"),
    )

    if not complete:

        action = (
            "BLOCKED_INCOMPLETE_LINEUP"
        )

        should_save = False

    elif live_comparison["known"]:

        # El camino normal desde el 20/08: se lee lo que hay y se
        # ajusta si no coincide.
        if live_comparison["matches"]:

            action = (
                "KEEP_LINEUP"
            )

            should_save = False

        else:

            action = (
                "UPDATE_LINEUP"
            )

            should_save = True

    elif comparison[
        "baseline"
    ]:

        # Sin poder leer Biwenger no se inventa nada: se cae al
        # comportamiento de siempre y se deja dicho que se esta
        # decidiendo a ciegas.
        action = (
            "CREATE_BASELINE"
        )

        should_save = False

    elif comparison[
        "significant_change"
    ]:

        action = (
            "UPDATE_LINEUP"
        )

        should_save = True

    else:

        action = (
            "KEEP_LINEUP"
        )

        should_save = False

    # UN ONCE QUE NO SE PUEDE ESCRIBIR NO SE PIDE (31/10/2026)
    #
    #     Solo con la marca del once que se puede escribir (interruptor
    #     puesto): si el ejecutor no lo aceptaria, no se pide el
    #     SAVE_LINEUP. Un guardado bloqueado no apunta fallo y se quedaba
    #     el primero de la cola, vuelta tras vuelta, comiendose la unica
    #     escritura. Sin la marca, ni se mira.
    if should_save and _no_se_puede_escribir(lineup):

        action = (
            "BLOCKED_INVALID_LINEUP"
        )

        should_save = False

    result = {
        "lineup":
            lineup,

        "previous_state":
            previous_state,

        "comparison":
            comparison,

        # El XI real y en que se diferencia del recomendado. Esto
        # tiene que llegar a pantalla: el dueño se encontro un
        # 11/11 en verde con otro equipo puesto.
        "live":
            live_comparison,

        "complete":
            complete,

        "action":
            action,

        "should_save":
            should_save,

        "external_lineup_source":
            lineup.get(
                "external_source_state",
                "NOT_CONNECTED",
            ),

        "external_updated_at":
            lineup.get(
                "external_updated_at"
            ),

        "external_matched_players":
            lineup.get(
                "external_matched_players",
                0,
            ),
    }

    if persist:

        save_lineup_monitor_state(
            lineup
        )

        result[
            "state_persisted"
        ] = True

    else:

        result[
            "state_persisted"
        ] = False

    return result
