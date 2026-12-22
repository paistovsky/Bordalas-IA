from itertools import combinations

from src.analysis.player_availability import (
    analyze_player_availability,
)

from src.analysis.home_away_intelligence import (
    build_home_away_context,
)

from src.intelligence.penalty_intelligence import (
    get_penalty_context,
)

from src.analysis.position_policy import (
    POSITION_POLICY,
    assert_lineup_position_integrity,
    get_effective_positions,
)

from src.intelligence.lineup_intelligence import (
    build_lineup_intelligence,
)

from src.analysis.calendar_state import (
    build_calendar_state,
)

# El import de `multisource_starter_v1124` se retiro el
# 17/08/2026. Este modulo ya no scrapea nada: lee el lookup de
# FutbolFantasy que el ciclo refresca antes de valorar.


# ============================================================
# V11.3 STARTER INTELLIGENCE LIVE
# ============================================================

_MULTISOURCE_STARTER_CACHE = {}


def board_from_single_source() -> dict:
    """
    El tablero del once, hecho con la fuente unica.

    POR QUE EXISTE

        El 17/08/2026 se migro a FutbolFantasy todo: la compra, la
        valoracion, el veto, la venta y el dashboard. El once no.
        Seguia eligiendose con el sistema multifuente retirado, que
        ademas se reconstruia en cada ciclo scrapeando Jornada
        Perfecta y Analitica Fantasy.

        Lo vio el dueño en su propio dashboard:

            Jonny Castro  70 % IMPORTANTE  ->  al banquillo
            Hugo Rincon   41 % RESERVA     ->  al once

        En FF, Castro es Importante al 70 % y Rincon es Reserva y
        ni sale en el once del Athletic. El motor los alineaba al
        reves porque no miraba FF.

    QUE HACE

        Traduce el lookup de la fuente unica a la forma que ya
        espera el resto de este modulo. No se toca la logica de
        seleccion: solo de donde salen los numeros.

        Los votos se derivan del consenso porque con una sola
        fuente hay un solo voto. El desempate por calidad de voto
        sigue funcionando -un STARTER gana a un UNCERTAIN- pero ya
        no hay tres fuentes que puedan contradecirse.
    """

    from src.analysis.candidate_starter_lookup import (
        board_stamps,
        get_starter_lookup,
    )

    lookup = get_starter_lookup() or {}

    jugadores = []

    for player_id, senal in lookup.items():

        consenso = senal.get("consensus")

        jerarquia = senal.get("hierarchy") or {}

        jugadores.append(
            {
                "player_id": int(player_id),
                "player_name": senal.get("player_name"),

                "starter_probability": senal.get("probability"),
                "consensus": consenso,
                "source_coverage": int(senal.get("coverage") or 1),

                # Un voto, el de FF.
                "starter_votes": 1 if consenso == "STARTER" else 0,
                "bench_votes": 1 if consenso == "BENCH" else 0,
                "uncertain_votes": 1 if consenso == "UNCERTAIN" else 0,

                # De aqui salen la jerarquia y el parte de baja,
                # que hoy no los usa la seleccion pero viajan para
                # que pueda usarlos.
                "hierarchy": jerarquia,
                "absence": senal.get("absence"),
                "availability": senal.get("availability"),
                "team": senal.get("team"),

                "sources": {
                    "FUTBOLFANTASY": {
                        "source": "FUTBOLFANTASY",
                        "probability": senal.get("probability"),
                    },
                },

                # EL QUE SE QUEDA SIN DATO (04/12/2026): las marcas del
                # lookup, solo si las trae (interruptor puesto y le
                # toca). Si no, la ficha de siempre. Y la del CERO DE FF
                # de la jornada que se alinea (parche del 05/12/2026,
                # `el_once_calibrado.CLAVE_DEL_CERO`), igual.
                **{
                    clave: senal[clave]
                    for clave in (
                        "suplente_en_la_confirmada",
                        "ultimo_dato_bueno",
                        "al_cero_en_esta_jornada",
                    )
                    if clave in senal
                },
            }
        )

    # Los sellos viajan con el tablero. Sin ellos el dashboard no
    # puede decir de que jornada son los datos ni cuando se generaron,
    # y `matchday` es el guardarrail contra repetir el fallo del
    # 16/08/2026 (datos de la jornada 1 aplicados a la 2).
    sellos = board_stamps()

    return {
        "version": "V12.0_SINGLE_SOURCE",
        "source": "FUTBOLFANTASY",
        "cache": sellos["cache"],
        "matchday": sellos["matchday"],
        "updated_at": sellos["updated_at"],

        # Cuando el tablero es de otra jornada no se sirve ni un
        # pronostico, y eso tiene que poder decirse con una
        # bandera y no solo escondido en un texto de error.
        "rejected": sellos.get("rejected", False),
        "rejection_reason": sellos.get("rejection_reason"),
        "expected_matchday": sellos.get("expected_matchday"),

        # QUIEN SE QUEDO SIN PRONOSTICO Y POR QUE (18/09/2026)
        #
        #     Contar cabezas -"10 de 11"- no dice para quien
        #     falta. Estos tres vienen de `metadata` del tablero y
        #     viajan hasta la pantalla para que la pregunta
        #     "¿por que este no tiene pronostico?" se conteste
        #     mirando, y no cruzando equipos a mano.
        "unmatched": sellos.get("unmatched") or [],
        "targets": sellos.get("targets"),
        "matched": sellos.get("matched"),
        "low_confidence": sellos.get("low_confidence") or [],

        "players": jugadores,
    }


def build_starter_intelligence_for_snapshot(
    snapshot: dict,
) -> dict | None:

    cache_key = id(snapshot)

    cached = _MULTISOURCE_STARTER_CACHE.get(
        cache_key
    )

    if cached is not None:
        return cached

    # FUENTE UNICA (17/08/2026)
    #
    # Aqui se llamaba a `build_multisource_board`, que ademas de
    # decidir el once volvia a scrapear Jornada Perfecta y
    # Analitica Fantasy en CADA ciclo. Las dos estan retiradas.
    #
    # Ahora se lee el lookup de FutbolFantasy, que el ciclo ya ha
    # refrescado antes de valorar: ni una peticion mas, y el mismo
    # dato que usan la compra y la venta. Un solo sitio donde
    # equivocarse.
    try:
        board = board_from_single_source()

        if not board.get("players"):

            # DOS CAUSAS DISTINTAS, DOS MENSAJES DISTINTOS
            # (05/09/2026)
            #
            #     Aqui se tiraba el tablero entero y se ponia
            #     "esta vacio", pasase lo que pasase. Pero sin
            #     pronosticos se puede llegar por dos caminos que
            #     no tienen nada que ver:
            #
            #         el tablero es de OTRA JORNADA
            #             -> el guardarrail del 05/09 haciendo su
            #                trabajo. Se arregla refrescando.
            #
            #         el tablero esta VACIO de verdad
            #             -> la fuente no ha devuelto nada. Se
            #                arregla mirando por que.
            #
            #     El 10/09 costo un diagnostico falso: se leyo
            #     "esta vacio" y se concluyo que FutbolFantasy
            #     estaba caido, cuando lo que pasaba es que la
            #     foto local era de la jornada 2 y el calendario
            #     iba por la 5.
            #
            #     Los sellos ya viajaban dentro del tablero; lo
            #     que faltaba era no tirarlos a la basura.

            rechazado = bool(board.get("rejected"))

            board = {
                "version": (
                    "V12.0_REJECTED_MATCHDAY"
                    if rechazado
                    else "V12.0_EMPTY"
                ),

                "error": (
                    board.get("rejection_reason")
                    or (
                        f"El tablero es de la jornada "
                        f"{board.get('matchday')} y estamos en la "
                        f"{board.get('expected_matchday')}: sin "
                        f"pronosticos hasta que se refresque."
                    )
                    if rechazado
                    else (
                        "El tablero de FutbolFantasy esta vacio: "
                        "se alinea sin pronostico."
                    )
                ),

                # Los sellos siguen viajando. Sin ellos la
                # pantalla no puede decir de que jornada era el
                # tablero que se rechazo, que es justo el dato que
                # convierte el aviso en accionable.
                "cache": board.get("cache"),
                "matchday": board.get("matchday"),
                "updated_at": board.get("updated_at"),
                "rejected": rechazado,
                "rejection_reason": board.get("rejection_reason"),
                "expected_matchday": board.get("expected_matchday"),

                "players": [],
            }

    except Exception as error:
        board = {
            "version": "V12.0_FALLBACK",
            "error": (
                f"{type(error).__name__}: "
                f"{error}"
            ),
            "players": [],
        }

    _MULTISOURCE_STARTER_CACHE[
        cache_key
    ] = board

    return board


def starter_lookup_from_board(
    board: dict | None,
) -> dict[int, dict]:

    if not board:
        return {}

    return {
        int(item["player_id"]): item
        for item in board.get(
            "players",
            [],
        )
        if item.get("player_id") is not None
    }


# ============================================================
# FORMACIONES
# ============================================================


FORMATION = {
    1: 1,
    2: 4,
    3: 3,
    4: 3,
}


# Formaciones que Pepe evalua automaticamente.
# No existe bonus por formacion: gana el XI legal completo
# con mejor lineup_score.
FORMATIONS = {
    "3-4-3": {1: 1, 2: 3, 3: 4, 4: 3},
    "3-5-2": {1: 1, 2: 3, 3: 5, 4: 2},
    "4-3-3": {1: 1, 2: 4, 3: 3, 4: 3},
    "4-4-2": {1: 1, 2: 4, 3: 4, 4: 2},
    "4-5-1": {1: 1, 2: 4, 3: 5, 4: 1},
    "5-3-2": {1: 1, 2: 5, 3: 3, 4: 2},
    "5-4-1": {1: 1, 2: 5, 3: 4, 4: 1},
}


# ============================================================
# JORNADA
# ============================================================
#
# La pertenencia a la jornada la gobierna el calendario dinamico.
# No usamos team.nextGames para decidir si un jugador puede entrar
# en el XI. Un partido aplazado sigue perteneciendo a su jornada
# original y usa el XI fijado antes del primer kickoff.
# ============================================================


# ============================================================
# COMPATIBILIDAD CON MODULOS ANTIGUOS
# ============================================================


def player_has_current_round_game(
    snapshot: dict,
    player: dict,
) -> bool:
    """
    Shim de compatibilidad.

    Algunos motores antiguos (por ejemplo, el de impacto de
    reestructuración/Franchise) todavía importan esta función.

    En la arquitectura V3 ya NO consultamos team.nextGames para
    decidir si un jugador pertenece a la jornada. El calendario
    dinámico gobierna la jornada completa y un aplazamiento no
    elimina al jugador de ella.

    Por tanto, para esos consumidores antiguos, "tener partido
    en la jornada" significa simplemente "pertenecer a la
    plantilla/competición de la jornada objetivo".

    `snapshot` se conserva en la firma para no romper imports y
    llamadas existentes.
    """

    del snapshot

    return bool(
        player
        and
        player.get(
            "teamID"
        )
        is not None
    )


# ============================================================
# POSICIONES
# ============================================================


def get_player_positions(
    player: dict,
) -> list[int]:
    """
    Compatibilidad publica con consumidores existentes.

    Position Policy V1:
    Pepe usa exclusivamente la posicion principal de Biwenger.
    altPositions se conserva como metadata, pero no permite ocupar
    otro slot del XI ni cubrir necesidades tacticas.
    """

    return get_effective_positions(
        player
    )


# ============================================================
# SCORE BASE
# ============================================================


def calculate_lineup_score(
    player: dict,
    availability: dict | None = None,
) -> float:
    """
    Score del XI de la JORNADA COMPLETA.

    NO se premia ni penaliza a un jugador porque su partido
    aparezca o no en team.nextGames.

    Esa lista puede omitir partidos aplazados de la jornada
    actual, por lo que usarla para +1000/-1000 distorsionaba
    gravemente el XI.

    Factores actuales:
    - puntos temporada anterior;
    - valor de mercado como proxy suave de calidad;
    - disponibilidad real;
    - status;
    - ajuste externo de Jornada Perfecta (se suma despues).

    Franchise/Strategic Score se integraran como capa adicional,
    pero no son necesarios para corregir el bug temporal.
    """

    score = 0.0

    if availability is None:

        availability = (
            analyze_player_availability(
                player
            )
        )

    if not availability[
        "available"
    ]:

        return -1_000_000.0

    last_points = (
        player.get(
            "pointsLastSeason"
        )
        or 0
    )

    score += float(
        last_points
    )

    price = (
        player.get(
            "price",
            0,
        )
        or 0
    )

    score += (
        float(
            price
        )
        / 1_000_000
    )

    # Automatic lineup representa si el motor de disponibilidad
    # considera seguro alinearlo. No lo bloqueamos aqui porque
    # search_best_lineup_for_formation ya tiene modo normal y
    # modo emergencia, pero sí penalizamos si entra como warning.
    if availability[
        "automatic_lineup"
    ]:

        score += 20.0

    else:

        score -= 500.0

    if (
        availability[
            "status"
        ]
        == "ok"
    ):

        score += 10.0

    return score


# ============================================================
# CUANTO ESPERO DE ESTE JUGADOR ESTE SABADO
# ============================================================
#
# EL CASO QUE LO DESTAPO (18/08/2026)
#
#     Yamal, Dios del Barcelona, 60 % de titular segun FF, se
#     cayo del once. Entraba en su lugar cualquier titular
#     confirmado, incluido un Revulsivo al 70 %.
#
#     No era un fallo de datos: la jerarquia ya llegaba hasta
#     aqui -se migro el 17/08- pero no puntuaba. El once se
#     ordenaba por la ETIQUETA del consenso:
#
#         starter_tier * 100.000
#
#     y esa etiqueta sale de un corte seco: STARTER a partir del
#     67 %, BENCH hasta el 40 %, UNCERTAIN en medio. Yamal al
#     60 % caia en UNCERTAIN -tier 3- y cualquier jugador al
#     70 % era STARTER -tier 5-. Doscientos mil puntos de
#     ventaja que el 60 % de Yamal, valorado a 100 por punto, no
#     podia recortar ni de lejos.
#
#     El dueño lo dijo en una linea: "hay que ponerlo en el XI
#     aunque vaya a jugar unos minutos solo".
#
# POR QUE NO BASTA CON ORDENAR POR PORCENTAJE
#
#     Porque el porcentaje de FF responde a "¿SALE DE INICIO?",
#     y esa no es la pregunta del fantasy. La pregunta es
#     "¿cuantos puntos me hace?". Y ahi hay dos cosas que el
#     porcentaje solo no dice:
#
#     1. Un Dios que no sale de inicio ENTRA. Un coach guarda a
#        Yamal media hora y lo mete; a un Reserva no lo mete
#        nunca. El 40 % que le falta a Yamal no es cero: es un
#        banquillo del que se sale casi siempre.
#
#     2. Cuando juegan, no rinden igual. Un Dios en media hora
#        puede hacer mas que un Rotacion en noventa minutos.
#
#     Asi que el valor de la semana son dos factores:
#
#         participacion  =  % titular  +  (lo que falta) * cuanto
#                                          entra desde el banquillo
#
#         valor          =  participacion * calidad del escalon
#
# ESTOS NUMEROS SON CRITERIO, NO MEDICION
#
#     A dia de hoy no hay minutos acumulados suficientes para
#     medir ninguna de las dos tablas: van dos jornadas. Estan
#     puestos a ojo, con una forma que se defiende sola -un Dios
#     entra casi siempre, un Reserva casi nunca, un Revulsivo
#     entra mas que un Importante porque para eso esta- y se
#     recalibran con minutos reales en la jornada 6-8, junto con
#     la escala de puntos que ya esta pendiente.
#
#     Lo que NO es criterio es la direccion: que la jerarquia
#     pese en el once es una de las cuatro decisiones del plan.
# ============================================================


# Cuanto entra desde el banquillo cada escalon, cuando FF no lo
# da de titular. El Revulsivo esta alto a proposito: entrar es
# literalmente su oficio.
HIERARCHY_BENCH_APPEARANCE = {
    60: 0.70,   # Dios
    50: 0.50,   # Clave
    40: 0.35,   # Importante
    30: 0.20,   # Rotacion
    25: 0.45,   # Revulsivo
    20: 0.08,   # Reserva
    10: 0.03,   # Descarte
}


# EL CERO DE FF (05/12/2026). La participacion de quien FF da
# EXACTAMENTE al 0 %, SOLO en el once que se escribe y con
# su interruptor (`el_once_calibrado`). Medido en J10-J14
# con la foto de FF de la mañana del primer saque: de 272 jugadores
# al 0 %, jugo el 5,1 % (sin parte, el 4,9 %, n=102). La tabla de
# arriba NO se toca: la usan tambien la calidad medida y las ventas.
PARTICIPACION_AL_CERO_DE_FF = 0.05


def _al_cero_en_esta_jornada(starter) -> bool:
    """
    Parche del 05/12/2026: el 0,05 solo va al 0 % de una pagina de FF de
    la jornada que se alinea, que es lo que marca el lookup con el
    interruptor del cero (`el_once_calibrado.la_marca_del_cero`). Sin
    la marca, False: la tabla de banquillo de siempre. Nunca lanza.
    """

    try:
        from src.analysis.el_once_calibrado import al_cero_en_esta_jornada

        return al_cero_en_esta_jornada(starter)

    except Exception:                               # noqa: BLE001
        return False


def _el_exponente_de_la_titularidad() -> float | None:
    """
    EL ONCE PESA LA TITULARIDAD (16/12/2026): el exponente de P
    (`el_once_pesa_la_titularidad.EXPONENTE`). Solo se llama con
    `pesa_la_titularidad`. Si no se puede leer, None: la vara de siempre.
    Nunca lanza.
    """

    try:
        from src.analysis.el_once_pesa_la_titularidad import EXPONENTE

        return float(EXPONENTE)

    except Exception:                               # noqa: BLE001
        return None


# Cuanto rinde cada escalon cuando juega.
HIERARCHY_MATCH_QUALITY = {
    60: 1.00,   # Dios
    50: 0.92,   # Clave
    40: 0.80,   # Importante
    30: 0.62,   # Rotacion
    25: 0.50,   # Revulsivo
    20: 0.38,   # Reserva
    10: 0.25,   # Descarte
}


# Sin jerarquia NO se asume la peor. Ausencia de dato no es dato:
# un jugador sin ficha en FF -un recien llegado, un portero
# suplente- se trata como un escalon medio y se ordena por su
# porcentaje, que es lo unico que si se sabe de el.
HIERARCHY_UNKNOWN_VALUE = 30


# ============================================================
# UN DIOS JUEGA SIEMPRE
# ============================================================
#
# LA REGLA (decision del dueño, 18/08/2026)
#
#     "Para elegir el XI, hay que hacer que los jerarquia DIOS
#     jueguen siempre salvo caso de titularidad 0 % asegurada
#     -lesion, sancion u otro motivo-."
#
# POR QUE NO BASTABA CON LO DE ESTA MISMA MAÑANA
#
#     Con `weekly_expected_value` a secas, un Dios al 60 % ya
#     ganaba a un Revulsivo al 70 % -ese era el caso Yamal- pero
#     seguia siendo una competicion: bastaba con que dos Claves
#     al 90 % ocupasen su linea para que el Dios volviese al
#     banquillo. Y un Dios al 20 % perdia contra medio equipo.
#
#     El dueño no quiere que compita. Quiere que juegue. Un Dios
#     con dudas y treinta minutos rinde mas que un Rotacion
#     confirmado noventa, y sobre todo: si marca, marca el.
#
# LO QUE SIGUE SIENDO CIERTO
#
#     Esto NO pasa por encima de la disponibilidad. Un Dios que
#     Biwenger da por no alineable sigue valiendo -1.000.000 y no
#     entra: el bono se suma DESPUES de comprobar que se le puede
#     alinear, no antes.
#
# EL 0 % TIENE QUE ESTAR MOTIVADO
#
#     "Asegurada" es la palabra del dueño y se toma en serio: un
#     0 % suelto no basta para sentar a un Dios. Hace falta un
#     motivo -lesionado, sancionado, no disponible, un parte de
#     baja con jornadas-.
#
#     Un Dios al 0 % que FF da como DISPONIBLE y sin parte es una
#     contradiccion, no una noticia. Ausencia de dato no es dato:
#     ese juega, y se avisa en el ciclo para poder mirarlo.
# ============================================================


MANDATORY_HIERARCHY_VALUE = 60


# Por encima de cualquier score posible de un no-Dios. El maximo
# alcanzable sin bono ronda 1.000.000 -valor semanal 1,0- mas
# unos cientos de base, asi que diez millones no deja duda.
MANDATORY_HIERARCHY_BONUS = 10_000_000.0


# ============================================================
# LOS PESOS DEL SCORE, CON NOMBRE
# ============================================================
#
#     Estaban escritos a pelo dentro de `prepare_players`. Se
#     sacan aqui porque el suelo del que no tiene pronostico se
#     DERIVA de ellos, y un suelo que se deriva de numeros
#     sueltos dentro de una funcion es exactamente el fallo del
#     18/09/2026 esperando a repetirse (doctrina 85).

# La vara va de 0 a 1 y manda sobre todo lo demas.
ESCALA_DE_LA_VARA = 1_000_000.0

# Un dato con fuente vale mas que uno sin ella. Desempate.
COBERTURA_POR_FUENTE = 3_000.0

# Y el porcentaje crudo debajo, para no empatar dentro del mismo
# escalon.
PESO_DE_LA_PROBABILIDAD = 100.0

# Lo que vale quien Biwenger no deja alinear. No es un score: es
# una marca.
NO_ALINEABLE = -1_000_000.0

# El aviso de `calculate_lineup_score` cuando el jugador entra en
# duda. Es la base mas baja que puede tener alguien alineable.
AVISO_NO_AUTOMATICO = -500.0


def peor_con_pronostico() -> float:
    """
    El score MAS BAJO que puede sacar alguien con pronostico.

    No es una estimacion: es la suma de los minimos de cada
    sumando, y cada minimo esta razonado.

        vara            >= 0     participacion y calidad son >= 0
        cobertura       >= 1     esa rama exige `coverage > 0`
        probabilidad    >= 0     un porcentaje no es negativo
        base            >= -500  el aviso de no automatico
        casa/penaltis   >= 0     los bonos no restan

    Si manana alguien cambia uno de esos pesos, este numero se
    mueve solo y el suelo de abajo con el.
    """

    return (
        0.0 * ESCALA_DE_LA_VARA
        + 1.0 * COBERTURA_POR_FUENTE
        + 0.0 * PESO_DE_LA_PROBABILIDAD
        + AVISO_NO_AUTOMATICO
    )


# ============================================================
# SIN PRONOSTICO NO SE ENTRA SI HAY CON PRONOSTICO
# ============================================================
#
# EL CASO QUE LO DESTAPO (18/09/2026, jornada 7)
#
#     El once salia con Esquivel de portero: 150.000 EUR, 0
#     puntos, 0 partidos, tercer portero del Atletico, y sin una
#     sola fuente que diga si juega. En el banquillo, Dituro:
#     2,18 M, 123 puntos la temporada pasada, Importante en el
#     Elche y con pronostico de FutbolFantasy.
#
#     Los numeros, medidos ese dia:
#
#         Esquivel   250.030,15   <- 250.000 de suelo + 30,15
#         Dituro     235.067,68   <- vara 0,2269 x 1.000.000
#         Iturbe     213.230,15   <- vara 0,2052 x 1.000.000
#
#     Ganaba por el suelo, no por merito.
#
# POR QUE SE ROMPIO EL SUELO DE 0,25
#
#     El suelo se calibro contra la ESCALERA DE ETIQUETAS
#     -`HIERARCHY_MATCH_QUALITY`, cuyo peldano mas bajo es 0,25
#     "Descarte"-. Con esa escalera, 0,25 era de verdad el ultimo
#     puesto, y el comentario de entonces era correcto.
#
#     Cuando `calidad_para_la_vara` sustituyo la etiqueta por los
#     puntos por partido REALES, la vara dejo de tener suelo:
#     Dituro, que es Importante, sale a 0,336 de calidad medida en
#     vez de 0,80 de etiqueta, y su vara cae de 0,54 a 0,227. Por
#     debajo del suelo. El suelo no se movio con la escalera que
#     lo sostenia, y desde ese momento "no saber" gana a "saber".
#
# LA DECISION DEL DUEÑO (18/09/2026)
#
#     "Hay que traerlo. Si es fallo de las fuentes, tenemos a
#     Dituro y ya esta."
#
#     O sea: un jugador sin pronostico NO entra en el XI si hay
#     uno con pronostico en su puesto. Sin dato no es cero -no se
#     le trata como un 0 % ni se le declara inalineable- pero
#     tampoco es una apuesta: es el ULTIMO RECURSO.
#
# POR QUE UN NUMERO Y NO UN FILTRO
#
#     Porque el ultimo recurso tiene que seguir existiendo. Si
#     faltan porteros con pronostico, el que no lo tiene juega:
#     `search_best_lineup_for_formation` maximiza primero cuantos
#     huecos llena y solo despues el score, asi que un score bajo
#     lo manda al banquillo cuando hay alternativa y lo alinea
#     cuando no la hay. Un filtro dejaria la porteria vacia.
#
# EL NUMERO, Y POR QUE ESE
#
#     La banda de los que SI tienen pronostico esta acotada por
#     abajo: `starter_coverage` es >= 1 en esa rama, asi que
#     suma al menos 3.000, y lo demas -vara, porcentaje, precio,
#     puntos, casa/fuera, penaltis- no resta mas de los 500 del
#     aviso de `automatic_lineup`. El peor con pronostico ronda
#     +2.500.
#
#     Y NO SE ESCRIBE A MANO (18/09/2026, doctrina 85)
#
#     Aqui hubo, durante un dia, un `-500_000.0` escrito a pelo.
#     Funcionaba, y era la misma clase de numero que el 0,25 que
#     acabamos de quitar: uno que vale mientras otra cosa no se
#     mueva, y que no se entera cuando se mueve.
#
#     Ahora sale del PUNTO MEDIO de la banda que tiene que
#     respetar:
#
#         arriba   `peor_con_pronostico()`   el peor con dato
#         abajo    `NO_ALINEABLE`            el que no puede jugar
#
#     El punto medio es el sitio con mas margen por los dos
#     lados, y se mueve solo si cualquiera de los dos extremos se
#     mueve. Con los pesos de hoy da -498.750, que es donde
#     estaba el numero escrito a mano: la diferencia no es el
#     valor, es que ya no hay que acordarse de el.
def suelo_sin_pronostico() -> float:
    """
    El score del que no tiene ni una fuente que hable de el.

    Derivado, nunca escrito. Ver el bloque de arriba.
    """

    return (peor_con_pronostico() + NO_ALINEABLE) / 2.0


def god_is_ruled_out(starter: dict) -> tuple[bool, str | None]:
    """
    Un Dios solo se sienta con el 0 % MOTIVADO.

    Devuelve (se_sienta, motivo). Sin motivo no se sienta, aunque
    el porcentaje sea 0: eso es un dato raro, no una baja.
    """

    probabilidad = starter.get("starter_probability")

    if probabilidad is None or float(probabilidad) > 0:
        return False, None

    disponibilidad = starter.get("availability") or {}

    if disponibilidad.get("can_play") is False:
        return True, str(
            disponibilidad.get("label") or "NO DISPONIBLE"
        )

    if disponibilidad.get("sanctioned"):
        return True, "SANCIONADO"

    etiqueta = str(disponibilidad.get("label") or "").upper()

    if etiqueta and etiqueta != "DISPONIBLE":
        return True, etiqueta

    baja = starter.get("absence") or {}

    if baja.get("matchdays_out") or baja.get("reason"):
        return True, str(
            baja.get("reason") or "BAJA"
        )

    # 0 % y nadie dice por que.
    return False, None


def weekly_expected_value(
    hierarchy_value: int | None,
    starter_probability: float | None,
    position: int | None = None,
    quality: float | None = None,
    *,
    participacion_al_cero: float | None = None,
    sin_factor_de_linea: bool = False,
    peso_de_la_titularidad: float | None = None,
    suelo_de_la_titularidad: float | None = None,
) -> float:
    """
    Lo que espero de este jugador ESTA jornada.

    No es una prediccion de puntos: es una vara para ordenar el
    once, la misma para un Dios con dudas y para un Rotacion
    confirmado.

    LOS DOS ARREGLOS DEL ONCE (05/12/2026, `el_once_calibrado`)

        Solo los pide el once QUE SE ESCRIBE (`lineup_monitor`, con
        su interruptor). Sin ellos, la cuenta de siempre, byte a byte.

        `participacion_al_cero`: a quien FF da EXACTAMENTE 0 % (un
        None no es un 0) se le pone esta participacion en vez de la
        entrada desde el banquillo de su escalon
        (`HIERARCHY_BENCH_APPEARANCE`, que NO se toca: la usan tambien
        la calidad medida y las ventas). Medido: 5,1 % (n=272).

        `sin_factor_de_linea`: la vara del once sin el factor de
        linea (`position_factor`), que contaba la linea dos veces.

    EL ONCE PESA LA TITULARIDAD (16/12/2026, `el_once_pesa_la_titularidad`)

        `peso_de_la_titularidad`: el exponente k. Con el, la participacion
        se multiplica por P^k (P entre 0 y 1): nunca sube, al 100 % es la
        misma y el orden por P se mantiene (con calidad >= 0). El 0 % con
        la marca del cero (`participacion_al_cero`) sigue con su 0,05; el
        0 % sin ella (pagina de otra jornada o sin jornada) va a 0, el
        valor de la vara en su P (sin el suelo; con el, abajo). Solo lo
        pide el once que se escribe, con su interruptor. Sin el, la cuenta
        de siempre, byte a byte.

        `suelo_de_la_titularidad` (segunda revision, 17/12/2026; tercera
        mirada, 18/12/2026): con la marca del cero en juego, el 0,05 que
        juega el 0 % de esta jornada. Con el, la vara de apagado se
        multiplica por max(P, 0,05)^k para TODOS los que tienen P: el 0 %
        con la marca (su 0,05 por 0,05^k), el 0 % sin ella (su tabla por
        0,05^k) y quien tenga P > 0. Hasta el 5 % (los dos 0 % incluidos)
        el peso es el mismo y el orden es el de apagado con cualquier
        escalon, linea y calidad. Con calidad > 0, nadie adelanta a quien
        apagado va delante con una P mayor o igual que la suya. Con
        calidad negativa no: acercar a 0 favorece al de menos P, como a
        cualquier P sin el cero (prueba 11). Sin el suelo, lo de antes.

    LA VARA MEDIA DISTINTO SEGUN LA LINEA (18/09/2026)

        Con la misma marca, un medio entregaba 8,51 puntos por
        jornada y un defensa 5,82. La vara los trataba como
        iguales y el motor alineaba defensas: el once salia
        5-4-1, y eso costo 8 puntos de banquillo en una jornada.

        Con `position` se corrige. SIN `position` la vara es
        exactamente la de siempre, que es lo que necesitan los
        sitios donde se publica el numero crudo -si alli se
        corrigiera, la proxima medicion del sesgo se estaria
        midiendo a si misma-.

    Devuelve None-seguro: si no hay porcentaje no se inventa, lo
    resuelve quien llama.
    """

    if starter_probability is None:
        return 0.0

    escalon = (
        int(hierarchy_value)
        if hierarchy_value
        else HIERARCHY_UNKNOWN_VALUE
    )

    if escalon not in HIERARCHY_MATCH_QUALITY:
        escalon = HIERARCHY_UNKNOWN_VALUE

    titular = max(
        0.0,
        min(
            1.0,
            float(starter_probability) / 100.0,
        ),
    )

    desde_el_banquillo = HIERARCHY_BENCH_APPEARANCE[escalon]

    participacion = (
        titular
        +
        (1.0 - titular) * desde_el_banquillo
    )

    # EL CERO DE FF (05/12/2026). Solo si se pide y solo con un 0 %
    # de verdad: la tabla de banquillo le daba a un Clave al 0 % un
    # 50 % de jugar, y medido juega el 5,1 %.
    if (
        participacion_al_cero is not None
        and float(starter_probability) == 0.0
    ):
        participacion = float(participacion_al_cero)

    # EL ONCE PESA LA TITULARIDAD (16/12/2026). Solo si se pide. Medido
    # J10-J16: el 40 % de un Clave no vale el 70 % de un partido suyo, y de
    # 55 % para arriba se cobra mas de lo esperado.
    #
    #     A TODO P, TAMBIEN AL 0 % SIN LA MARCA (revision del 16/12/2026).
    #     Si el 0 % se dejaba con la tabla de banquillo, un Clave al 0 % de
    #     una pagina de otra jornada (0,50) adelantaba a uno de esta al
    #     40 % (0,70 x 0,632 = 0,44): apagado va detras. Ahora el 0 % sin
    #     la marca del cero va con la vara en uso en su P, que es 0, como
    #     apagado va con la de siempre en su P (la tabla): detras de
    #     cualquiera de su escalon con P > 0 y por delante de quien no
    #     tiene pronostico. Solo el 0 % con la marca (EL CERO DE FF, pagina
    #     de esta jornada) sigue con su 0,05 medido.
    #
    #     EL SUELO DEL PESO (segunda revision, 17/12/2026). Con la marca
    #     del cero en juego (`suelo_de_la_titularidad`, el 0,05 que juega
    #     el 0 % de esta jornada), el 0 % con la marca pesa como ese 5 %
    #     (0,05 x raiz de 0,05) y nadie con P > 0 pesa menos: su P en el
    #     peso es max(P, 0,05). Antes, el 0 % con la marca se quedaba con
    #     0,05 entero y a los demas se les multiplicaba por raiz de P: un
    #     Reserva al 5 % (0,126 x 0,224 = 0,028) quedaba DETRAS de un 0 %
    #     de su escalon (0,05), y Cabrera (Clave, 0 % de esta jornada)
    #     adelantaba a Marc Santos (Reserva, 5 %) en el once; apagado, al
    #     reves. Asi, entre el 0 % con la marca y cualquiera hasta el 5 %
    #     el peso es el mismo y el orden es el de apagado; de ahi para
    #     arriba, raiz de P como antes. Sin `suelo_de_la_titularidad`, lo
    #     de antes.
    #
    #     EL 0 % SIN LA MARCA, CON EL SUELO (tercera mirada, 18/12/2026).
    #     Con el suelo, el 0 % sin la marca (pagina de otra jornada) iba a
    #     0 y el de esta jornada a 0,05 x raiz de 0,05: un Clave al 0 %
    #     viejo (apagado 0,50) quedaba DETRAS de un Clave al 0 % de esta
    #     jornada (apagado 0,05), y en el once del 15/12 con Marc lesionado
    #     Cabrera (0 % de esta) le quitaba el central a Kike Salas (0 % de
    #     la J16); apagado, al reves. Ahora, con el suelo, el 0 % sin la
    #     marca pesa tambien como el 5 % (su tabla x raiz de 0,05): todos
    #     los que tienen P van por max(P; 0,05)^k y hasta el 5 % el orden
    #     es el de apagado. El Clave al 0 % viejo (0,50 x 0,224 = 0,112)
    #     sigue detras de uno de su escalon al 1 % (0,113) y al 40 %
    #     (0,44). Sin el suelo (sin el cero en juego), a 0 como antes.
    if peso_de_la_titularidad is not None:
        exponente = max(0.0, float(peso_de_la_titularidad))
        suelo_del_peso = (
            max(0.0, min(1.0, float(suelo_de_la_titularidad)))
            if suelo_de_la_titularidad is not None
            else None
        )

        if suelo_del_peso is not None:
            participacion = participacion * (
                max(titular, suelo_del_peso) ** exponente
            )

        elif not (
            participacion_al_cero is not None
            and float(starter_probability) == 0.0
        ):
            participacion = participacion * (
                titular ** exponente
            )

    # LA CALIDAD, MEDIDA EN VEZ DE ETIQUETADA (22/09/2026)
    #
    #     `HIERARCHY_MATCH_QUALITY` es una escalera decretada a
    #     partir de una etiqueta: ni un punto real entraba en la
    #     vara. Con puntos por partido jugado, la varianza
    #     explicada pasa de 19,1 % a 23,5 % -medido sin
    #     circularidad-.
    #
    #     Sin `quality` la vara es EXACTAMENTE la de siempre, que
    #     es lo que necesitan los sitios donde solo se publica el
    #     numero. Y donde no hay partidos jugados, `quality` viene
    #     a None y manda la etiqueta: degradada a suplente, no
    #     tirada.
    calidad_escalon = (
        quality
        if quality is not None
        else HIERARCHY_MATCH_QUALITY[escalon]
    )

    vara = participacion * calidad_escalon

    if position is None:
        return vara

    # SIN FACTOR DE LINEA (05/12/2026): la calidad ya son puntos por
    # partido de su linea; el factor la contaba otra vez. Solo si se
    # pide (el once que se escribe, con su interruptor).
    if sin_factor_de_linea:
        return vara

    from src.analysis.position_factor import factor_for

    return vara * factor_for(position)


# ============================================================
# PREPARAR JUGADORES
# ============================================================


def prepare_players(
    snapshot: dict,
    lineup_intelligence: dict | None = None,
    starter_intelligence: dict | None = None,
    con_calendario: bool = False,
    ahora=None,
    calendario: dict | None = None,
    clasificacion=None,
    con_la_confirmada: bool = False,
    el_cero_de_ff: bool = False,
    sin_factor_de_linea: bool = False,
    pesa_la_titularidad: bool = False,
) -> list[dict]:
    """
    Una ficha por jugador de la plantilla, con el score que ordena el
    once.

    `el_cero_de_ff` y `sin_factor_de_linea` (05/12/2026,
    `el_once_calibrado`): SOLO el once que se escribe (`lineup_monitor`,
    con su interruptor). El primero le da a quien FF pone EXACTAMENTE
    al 0 % una participacion de `PARTICIPACION_AL_CERO_DE_FF` en vez de
    la de su escalon, y desde el parche del 05/12/2026 SOLO si su pagina
    de FF es de la jornada que se alinea (la marca del lookup,
    `al_cero_en_esta_jornada`); el segundo quita el factor de linea de
    la vara. Por defecto NO: quien valora ve la vara de siempre.

    `pesa_la_titularidad` (16/12/2026, `el_once_pesa_la_titularidad`):
    SOLO el once que se escribe, con su interruptor. La participacion se
    multiplica por P^`EXPONENTE` (raiz de P). Con `el_cero_de_ff` tambien
    (segunda revision, 17/12/2026), el suelo del peso: el 0 % con la marca
    del cero pesa como un 5 % (0,05 x raiz de 0,05) y nadie con P > 0 pesa
    menos (max(P, 0,05)), para que el orden entre ellos sea el de apagado.
    Por defecto NO: quien valora ve la vara de siempre.

    `con_la_confirmada` (04/12/2026, EL QUE SE QUEDA SIN DATO): SOLO el
    once que se escribe (`lineup_monitor`, con el interruptor puesto).
    Quien lleva en el lookup `suplente_en_la_confirmada` -0 % en la
    alineacion CONFIRMADA de la jornada- tiene vara 0: no se le cuenta
    la entrada desde el banquillo de su escalon como si fuera un
    pronostico. Por defecto NO: quien valora ve la vara de siempre.

    `con_calendario` pide el calendario del once
    (`el_once_mira_el_calendario`, interruptor
    `BORDALAS_EL_CALENDARIO_EN_EL_ONCE`). Por defecto NO: quien valora
    -venta, liquidez, deuda segura, fichajes- ve la vara cruda. Solo
    el once que se escribe (`lineup_monitor`) lo pide, y aun asi con
    el interruptor apagado no se mira nada.

    `ahora`, `calendario` y `clasificacion` son SOLO para ese
    calendario. En produccion no llega ninguno -la hora del reloj y
    los ficheros de la vuelta- y las guardias los pasan.
    """

    # EL CALENDARIO DEL ONCE (12/10/2026)
    #
    #     Una vez por llamada -y por dentro una vez por vuelta-: los
    #     partidos de cada equipo en la proxima ronda principal. None
    #     sin `con_calendario` o con el interruptor apagado, y entonces
    #     todo lo de abajo es lo de siempre, byte a byte
    #     (`test_el_once_mira_el_calendario_v1`). Si algo fallase aqui,
    #     tambien None: el once de siempre.
    calendario_del_once = None

    if con_calendario:

        try:
            from src.analysis.el_once_mira_el_calendario import (
                para_el_jugador,
                para_el_once,
                vara_del_once as _vara_del_once,
            )

            calendario_del_once = para_el_once(
                snapshot,
                ahora=ahora,
                calendario=calendario,
                clasificacion=clasificacion,
            )

        except Exception:                           # noqa: BLE001
            calendario_del_once = None

    if lineup_intelligence is None:

        lineup_intelligence = (
            build_lineup_intelligence(
                snapshot
            )
        )

    intelligence_lookup = (
        lineup_intelligence.get(
            "lookup",
            {},
        )
    )

    if starter_intelligence is None:
        starter_intelligence = (
            build_starter_intelligence_for_snapshot(
                snapshot
            )
        )

    starter_lookup = (
        starter_lookup_from_board(
            starter_intelligence
        )
    )

    players = []

    for player in snapshot[
        "my_team"
    ]:

        player_id = int(
            player[
                "id"
            ]
        )

        availability = (
            analyze_player_availability(
                player
            )
        )

        base_score = (
            calculate_lineup_score(
                player=
                    player,

                availability=
                    availability,
            )
        )

        external = (
            intelligence_lookup.get(
                player_id,
                {},
            )
            or {}
        )

        starter = (
            starter_lookup.get(
                player_id,
                {},
            )
            or {}
        )

        starter_coverage = int(
            starter.get(
                "source_coverage"
            )
            or 0
        )

        starter_probability = (
            float(
                starter.get(
                    "starter_probability"
                )
            )
            if (
                starter_coverage > 0
                and
                starter.get(
                    "starter_probability"
                )
                is not None
            )
            else None
        )

        external_block = bool(
            external.get(
                "external_block",
                False,
            )
        )

        lineup_eligible = bool(
            availability[
                "available"
            ]
            and
            not external_block
        )

        external_adjustment = float(
            external.get(
                "score_adjustment",
                0.0,
            )
            or 0.0
        )

        home_away_context = (
            build_home_away_context(
                snapshot,
                player,
            )
        )

        penalty_context = (
            get_penalty_context(
                snapshot,
                player,
            )
        )

        home_away_adjustment = float(
            home_away_context.get(
                "bonus",
                0.0,
            )
            or 0.0
        )

        penalty_adjustment = float(
            penalty_context.get(
                "bonus",
                0.0,
            )
            or 0.0
        )

        # EL PARTIDO DE LA PROXIMA RONDA (12/10/2026; 03/12/2026)
        #
        #     Con el interruptor puesto: el factor de su partido en la
        #     ronda, SOLO si el rival es top-3 y por linea (DEF 0,65,
        #     MED 0,85, DEL 0,75; el portero, el resto y si no juega,
        #     1,0; `el_once_mira_el_calendario`). Si el calendario lo
        #     sabe, el +5 de casa de arriba NO se suma: el partido ya
        #     lo decide el calendario y la sede, medida el 03/12 en
        #     toda la liga, no aporta.
        #     Si no sabe nada, el jugador se queda como hoy.
        partido_del_once = None

        if calendario_del_once is not None:

            partido_del_once = para_el_jugador(
                calendario_del_once,
                player.get("teamID", player.get("team_id")),
                player.get("position"),
            )

            if partido_del_once["con_calendario"]:
                home_away_adjustment = 0.0

        expected_value = 0.0

        # Lo que el calendario multiplico de verdad. Sin vara (sin
        # pronostico, no alineable) no hay nada que multiplicar: 1,0.
        multiplicador_aplicado = 1.0
        calendario_aplicado = False

        # Se enciende solo en la rama de abajo: eligible y sin una
        # sola fuente que diga si juega. Un no alineable NO es un
        # "sin pronostico" -su motivo es otro y ya se cuenta
        # aparte-, asi que arranca apagado y se queda apagado.
        sin_pronostico = False

        # UN DIOS JUEGA SIEMPRE.
        #
        # Se resuelve aqui, con el jugador delante, y no dentro
        # del score: son tres estados distintos -es Dios y juega,
        # es Dios y esta de baja motivada, no es Dios- y los tres
        # tienen que poder contarse luego.
        jerarquia = starter.get("hierarchy") or {}

        es_dios = (
            int(jerarquia.get("value") or 0)
            == MANDATORY_HIERARCHY_VALUE
        )

        dios_sentado = False
        dios_motivo = None
        dios_forzado = False
        dios_sin_motivo = False

        # EL SUPLENTE DE LA CONFIRMADA (04/12/2026): solo con
        # `con_la_confirmada` y la marca del lookup.
        suplente_confirmado = False

        if es_dios:

            dios_sentado, dios_motivo = god_is_ruled_out(
                starter
            )

            dios_forzado = not dios_sentado

            # Un Dios al 0 % que nadie explica. Juega -no se
            # sienta a un Dios por un dato suelto- pero se canta,
            # porque o FF sabe algo que no vemos o el dato esta
            # viejo.
            dios_sin_motivo = (
                dios_forzado
                and
                starter_probability is not None
                and
                starter_probability <= 0
            )

        if lineup_eligible:

            if starter_probability is not None:

                # ====================================================
                # JERARQUIA + PORCENTAJE  (18/08/2026)
                # ====================================================
                #
                # Aqui se ordenaba por la CLASE del consenso
                # -STARTER > UNCERTAIN > BENCH, 100.000 por
                # escalon- y el porcentaje solo desempataba dentro
                # de la clase.
                #
                # Ese corte seco saco a Yamal del once: 60 % es
                # UNCERTAIN, 70 % es STARTER, y diez puntos de
                # porcentaje valian doscientos mil de score. El
                # Dios del Barcelona perdia el sitio contra un
                # Revulsivo.
                #
                # Ahora ordena `weekly_expected_value`, que junta
                # las dos senales de FF -el escalon estructural y
                # el pronostico de la semana- en un solo numero.
                # El consenso se conserva para informar, no para
                # puntuar: la etiqueta no decide nada.
                #
                # La cobertura se queda como desempate porque un
                # dato con fuente vale mas que uno sin ella, y el
                # porcentaje crudo debajo, para que dos jugadores
                # del mismo escalon no queden empatados.
                # ====================================================

                # LA POSICION ENTRA EN LA VARA (18/09/2026)
                #
                #     Aqui si, porque este es el sitio donde se
                #     ELIGE el once. Donde solo se publica el
                #     numero -las fichas de plantilla- se sigue
                #     pasando sin posicion, para que la medicion
                #     del sesgo siga midiendo la vara cruda y no
                #     su propia correccion.
                from src.analysis.calidad_medida import (
                    calidad_para_la_vara,
                )

                expected_value = weekly_expected_value(
                    jerarquia.get("value"),
                    starter_probability,
                    position=player.get("position"),

                    # Puntos por partido jugado. None donde no
                    # hay medicion: entonces manda la etiqueta.
                    quality=calidad_para_la_vara({
                        **player,
                        "hierarchy_value": jerarquia.get("value"),
                    }),

                    # LOS ARREGLOS DEL ONCE (05/12/2026): solo si se
                    # piden. Sin ellos, la llamada de siempre.
                    #
                    # El 0,05 SOLO al 0 % de una pagina de FF de la
                    # jornada que se alinea (parche del 05/12/2026): la
                    # marca del lookup. Un 0 % de la confirmada de la
                    # jornada anterior, de un aplazado o de la Copa, o de
                    # una pagina sin jornada legible, sigue con la tabla
                    # de banquillo de su escalon, como hoy.
                    **(
                        {"participacion_al_cero": PARTICIPACION_AL_CERO_DE_FF}
                        if el_cero_de_ff
                        and _al_cero_en_esta_jornada(starter)
                        else {}
                    ),
                    **(
                        {"sin_factor_de_linea": True}
                        if sin_factor_de_linea
                        else {}
                    ),

                    # EL ONCE PESA LA TITULARIDAD (16/12/2026): solo si
                    # se pide. Sin el, la llamada de siempre.
                    **(
                        {"peso_de_la_titularidad": _el_exponente_de_la_titularidad()}
                        if pesa_la_titularidad
                        else {}
                    ),

                    # EL SUELO DEL PESO (segunda revision, 17/12/2026): con
                    # el cero en juego, a todos los que tienen P (lleven la
                    # marca o no, tercera mirada del 18/12), el 0,05 del cero.
                    **(
                        {"suelo_de_la_titularidad": PARTICIPACION_AL_CERO_DE_FF}
                        if pesa_la_titularidad and el_cero_de_ff
                        else {}
                    ),
                )

                # EL SUPLENTE DE LA CONFIRMADA NO SALE DEL BANQUILLO
                # (04/12/2026). La vuelta de las 21:07 del 04/12 queria
                # volver a meter a Cabrera, suplente confirmado (0 %),
                # porque su escalon (Clave) le daba un 50 % de entrar
                # desde el banquillo y eso le ganaba a Ramon al 40 %. Con
                # la alineacion ya publicada eso no es un pronostico:
                # participacion 0, vara 0. Solo en el once que se
                # escribe (`con_la_confirmada`); apagado, ni se mira.
                if con_la_confirmada:

                    from src.analysis.el_que_se_queda_sin_dato import (
                        sin_banquillo,
                    )

                    suplente_confirmado = sin_banquillo(
                        starter,
                        starter_probability,
                    )

                    if suplente_confirmado:
                        expected_value = 0.0

                # EL CALENDARIO ENTRA AQUI, Y SOLO AQUI (12/10/2026)
                #
                #     Sobre la vara que ELIGE, no dentro de
                #     `weekly_expected_value`: esa se publica y se
                #     mide cruda (docstring de arriba), y la ficha
                #     sigue llevandola cruda. Apagado, la vara del
                #     once ES `expected_value`: la misma cuenta de
                #     siempre.
                vara_del_once = expected_value

                if partido_del_once is not None:

                    multiplicador_aplicado = partido_del_once[
                        "multiplicador"
                    ]

                    calendario_aplicado = True

                    # Con vara negativa el partido no puede darle
                    # la vuelta: x0,65 (un defensa contra un top-3)
                    # no la acerca a cero.
                    vara_del_once = _vara_del_once(
                        expected_value,
                        multiplicador_aplicado,
                    )

                final_score = (
                    vara_del_once
                    * ESCALA_DE_LA_VARA

                    + starter_coverage
                    * COBERTURA_POR_FUENTE

                    + starter_probability
                    * PESO_DE_LA_PROBABILIDAD

                    + base_score

                    + home_away_adjustment

                    + penalty_adjustment
                )

            else:

                # SIN PRONOSTICO: EL ULTIMO RECURSO.
                #
                # Aqui habia un suelo de 250.000 que valia como
                # "0,25 en la misma escala". Dejo de valer cuando
                # la vara paso a medirse con puntos reales, y el
                # 18/09/2026 saco a Dituro del once para meter al
                # tercer portero del Atletico. El porque entero
                # esta en `SIN_PRONOSTICO_SCORE`.
                #
                # No se inventa nada: ni escalon, ni porcentaje,
                # ni vara. `weekly_expected_value` viaja a None
                # -"sin dato" es una respuesta- y el score lo
                # coloca por debajo de cualquiera que si tenga
                # pronostico en su puesto, sin declararlo
                # inalineable.
                sin_pronostico = True

                expected_value = None

                final_score = (
                    suelo_sin_pronostico()
                    + base_score
                    + external_adjustment
                    + home_away_adjustment
                    + penalty_adjustment
                )

        else:

            final_score = (
                -1_000_000.0
            )

            # Un Dios no alineable no es un Dios sentado por
            # criterio: no lo deja Biwenger. Se anota como tal
            # para que el informe no diga que se le ha dejado
            # fuera a proposito.
            if es_dios and not dios_sentado:

                dios_forzado = False
                dios_sin_motivo = False
                dios_sentado = True

                dios_motivo = (
                    availability.get("label")
                    or "NO ALINEABLE"
                )

        # EL BONO VA AQUI, NO DENTRO DEL SCORE.
        #
        # Despues de comprobar que se le puede alinear. Un Dios
        # lesionado sigue valiendo -1.000.000: la regla dice que
        # juega siempre, no que juegue roto.
        if dios_forzado and lineup_eligible:
            final_score += MANDATORY_HIERARCHY_BONUS

        external_status = (
            external.get(
                "status",
                "UNKNOWN",
            )
        )

        if external_block:

            effective_label = (
                "NO CONVOCADO - JORNADA PERFECTA"
            )

        else:

            effective_label = (
                availability[
                    "label"
                ]
            )

        players.append(
            {
                **player,

                "eligible_positions":
                    get_player_positions(
                        player
                    ),

                # ------------------------------------------------
                # JORNADA FANTASY
                # ------------------------------------------------
                # Todos los jugadores disponibles de la plantilla
                # pertenecen al target matchday. Un aplazamiento no
                # los saca de la jornada.

                "counts_for_round":
                    True,

                "round_scoring_eligible":
                    lineup_eligible,

                # ------------------------------------------------
                # DISPONIBILIDAD
                # ------------------------------------------------

                "availability":
                    availability,

                "availability_label":
                    effective_label,

                "automatic_lineup":
                    availability[
                        "automatic_lineup"
                    ],

                "is_available":
                    availability[
                        "available"
                    ],

                "lineup_eligible":
                    lineup_eligible,

                # ------------------------------------------------
                # SCORE
                # ------------------------------------------------

                "base_lineup_score":
                    base_score,

                "external_lineup":
                    external,

                "external_lineup_status":
                    external_status,

                "external_lineup_confidence":
                    external.get(
                        "effective_confidence",
                        0,
                    ),

                "external_lineup_adjustment":
                    external_adjustment,

                "external_lineup_block":
                    external_block,

                "starter_intelligence":
                    starter,

                "starter_probability":
                    starter_probability,

                "starter_expected_minutes":
                    starter.get(
                        "expected_minutes"
                    ),

                "starter_source_coverage":
                    starter_coverage,

                "starter_consensus":
                    starter.get(
                        "consensus"
                    ),

                # Solo a quien le toco la regla del suplente de la
                # confirmada: a los demas, ni la clave.
                **(
                    {"suplente_en_la_confirmada": True}
                    if suplente_confirmado
                    else {}
                ),

                # Lo que ordena el once. Viaja hasta el dashboard
                # para que se pueda ver POR QUE entra cada uno,
                # que es la cuarta decision del plan: todo lo que
                # entra tiene que verse. En el once que se escribe
                # con el calendario puesto, lo que ordena es esta
                # vara con `fixture_multiplier` dentro (va en la
                # ficha y en el banquillo); aqui sigue la cruda.
                "weekly_expected_value":
                    expected_value,

                # NI UNA FUENTE DICE SI JUEGA.
                #
                # Viaja como bandera propia y no deducida de
                # `weekly_expected_value is None`, porque ese
                # campo tambien es None por otros motivos -un no
                # alineable nunca llega a calcularlo- y mezclar
                # los dos casos en la pantalla diria "sin dato"
                # de un lesionado.
                "sin_pronostico":
                    sin_pronostico,

                "hierarchy":
                    starter.get("hierarchy"),

                # Los tres estados de la regla del Dios, para que
                # el informe pueda decir cual de ellos toco.
                "mandatory_hierarchy":
                    dios_forzado,

                "mandatory_hierarchy_ruled_out":
                    dios_sentado,

                "mandatory_hierarchy_reason":
                    dios_motivo,

                "mandatory_hierarchy_unexplained":
                    dios_sin_motivo,

                "starter_confidence":
                    starter.get(
                        "confidence"
                    ),

                "starter_sources":
                    starter.get(
                        "sources",
                        {},
                    ),

                "home_away_context":
                    home_away_context,

                "home_away_adjustment":
                    home_away_adjustment,

                "penalty_context":
                    penalty_context,

                "penalty_adjustment":
                    penalty_adjustment,

                "lineup_score_components":
                    {
                        "base":
                            base_score,

                        "jornada_perfecta_legacy":
                            external_adjustment,

                        "starter_probability":
                            starter_probability,

                        "starter_source_coverage":
                            starter_coverage,

                        "home_away":
                            home_away_adjustment,

                        "penalty":
                            penalty_adjustment,

                        # Solo con el interruptor puesto: apagado,
                        # los componentes son los de siempre.
                        **_lo_del_calendario(
                            partido_del_once,
                            multiplicador_aplicado,
                            calendario_aplicado,
                        ),
                    },

                "lineup_score":
                    final_score,

                # EL MISMO SCORE, SIN EL BONO DEL DIOS
                #
                # El bono existe para ELEGIR, no para VALORAR. Si
                # se colase en el valor deportivo del once, diez
                # millones de bono inflarian el total y todo lo
                # demas se volveria barato en comparacion: vender
                # un Clave pasaria de costar un 15 % del once a
                # costar un 8 %, y `safe_debt_portfolio_engine`
                # -que decide a quien se puede soltar mirando ese
                # porcentaje- se volveria mas permisivo justo por
                # tener un Dios en plantilla.
                #
                # Asi que el bono manda dentro de la busqueda y se
                # queda fuera de la cuenta.
                "lineup_score_sporting":
                    (
                        final_score
                        -
                        MANDATORY_HIERARCHY_BONUS
                    )
                    if (dios_forzado and lineup_eligible)
                    else final_score,

                # EL PARTIDO, PARA EL PANEL Y EL LOG (12/10/2026)
                #
                #     `fixture_multiplier` es lo que se multiplico de
                #     verdad (1,0 sin vara) y `fixture_reason` el por
                #     que, en una linea. Solo con el interruptor
                #     puesto: apagado, la ficha es la de siempre.
                **_lo_del_calendario(
                    partido_del_once,
                    multiplicador_aplicado,
                    calendario_aplicado,
                ),
            }
        )

    return players


def _lo_del_calendario(
    partido_del_once: dict | None,
    multiplicador_aplicado: float,
    calendario_aplicado: bool,
) -> dict:
    """
    `{"fixture_multiplier", "fixture_reason"}` del calendario del
    once, o `{}` con el interruptor apagado (la ficha de siempre).

    Si el calendario dijo algo pero no habia vara que multiplicar
    -sin pronostico, no alineable- el motivo lo dice: el partido se
    ve, pero no entro en el score. Nunca lanza.
    """

    if partido_del_once is None:
        return {}

    try:
        motivo = str(partido_del_once.get("motivo") or "")

        if (
            partido_del_once.get("con_calendario")
            and not calendario_aplicado
        ):
            motivo = f"{motivo} (sin vara: no se aplica)"

        return {
            "fixture_multiplier": float(multiplicador_aplicado),
            "fixture_reason": motivo,
        }

    except Exception:                               # noqa: BLE001
        return {
            "fixture_multiplier": 1.0,
            "fixture_reason": "neutro",
        }


# ============================================================
# BUSQUEDA OPTIMIZADA
# ============================================================


def search_best_lineup_for_formation(
    players: list[dict],
    formation: dict[int, int],
    allow_warning_players: bool = False,
) -> dict:

    usable_players = []

    for player in players:

        if not player[
            "lineup_eligible"
        ]:

            continue

        if (
            not allow_warning_players
            and
            not player[
                "automatic_lineup"
            ]
        ):

            continue

        usable_players.append(
            player
        )

    position_candidates = {}

    for position in formation:

        candidates = [
            player

            for player in usable_players

            if position
            in player[
                "eligible_positions"
            ]
        ]

        candidates.sort(
            key=lambda player:
                player[
                    "lineup_score"
                ],
            reverse=True,
        )

        position_candidates[
            position
        ] = candidates

    position_order = sorted(
        formation.keys(),
        key=lambda position: (
            len(
                position_candidates[
                    position
                ]
            ),
            formation[
                position
            ],
        ),
    )

    best_lineup = []

    best_score = float(
        "-inf"
    )

    best_filled = -1

    def search_position(
        position_index: int,
        used_ids: set[int],
        selected: list[dict],
        score: float,
    ) -> None:

        nonlocal best_lineup
        nonlocal best_score
        nonlocal best_filled

        if (
            position_index
            >= len(
                position_order
            )
        ):

            filled = len(
                selected
            )

            if (
                filled > best_filled

                or (
                    filled
                    == best_filled

                    and
                    score
                    > best_score
                )
            ):

                best_filled = (
                    filled
                )

                best_score = (
                    score
                )

                best_lineup = list(
                    selected
                )

            return

        position = (
            position_order[
                position_index
            ]
        )

        required = (
            formation[
                position
            ]
        )

        candidates = [
            player

            for player in (
                position_candidates[
                    position
                ]
            )

            if player[
                "id"
            ]
            not in used_ids
        ]

        max_take = min(
            required,
            len(
                candidates
            ),
        )

        for take_count in range(
            max_take,
            -1,
            -1,
        ):

            for combo in combinations(
                candidates,
                take_count,
            ):

                combo_ids = {
                    player[
                        "id"
                    ]

                    for player in combo
                }

                combo_score = sum(
                    player[
                        "lineup_score"
                    ]

                    for player in combo
                )

                combo_selected = [
                    {
                        **player,

                        "lineup_position":
                            position,
                    }

                    for player in combo
                ]

                search_position(
                    position_index + 1,

                    used_ids
                    | combo_ids,

                    selected
                    + combo_selected,

                    score
                    + combo_score,
                )

    search_position(
        position_index=0,
        used_ids=set(),
        selected=[],
        score=0.0,
    )

    if best_filled < 0:

        best_filled = 0

        best_score = 0.0

        best_lineup = []

    return {
        "selected":
            best_lineup,

        "score":
            best_score,

        "filled":
            best_filled,

        "complete":
            best_filled == 11,
    }


# ============================================================
# FORMACION
# ============================================================


def evaluate_formation(
    players: list[dict],
    formation_name: str,
    formation: dict[int, int],
) -> dict:

    # EL ONCE SE BUSCA UNA VEZ (24/09/2026). Apagado de fabrica:
    # sin `BORDALAS_EL_ONCE_UNA_VEZ` es la llamada de siempre. Ver
    # `el_once_se_busca_una_vez`.
    from src.analysis.el_once_se_busca_una_vez import buscar

    normal = (
        buscar(
            players,
            formation,
            False,
            search_best_lineup_for_formation,
        )
    )

    if normal[
        "complete"
    ]:

        return {
            **normal,

            "formation_name":
                formation_name,

            "formation":
                formation,

            "used_warning_players":
                False,
        }

    emergency = (
        buscar(
            players,
            formation,
            True,
            search_best_lineup_for_formation,
        )
    )

    return {
        **emergency,

        "formation_name":
            formation_name,

        "formation":
            formation,

        "used_warning_players":
            True,
    }


# ============================================================
# BUILD
# ============================================================


# ============================================================
# EL BANQUILLO, CON EL MOTIVO DEL MOTOR
# ============================================================


def safe_player_id(player) -> int:
    """El id de un jugador, o 0. Nunca lanza."""

    try:
        return int((player or {}).get("id") or 0)

    except (TypeError, ValueError, AttributeError):
        return 0


def banquillo_con_motivo(
    players: list[dict],
    selected: list[dict],
) -> list[dict]:
    """
    Por que cada suplente se queda fuera, dicho por el motor.

    SINTOMA

        El dashboard ensena once nombres y un banquillo mudo. El
        dueno ve que Cepeda no juega y no sabe si es que esta
        lesionado, si su posicion esta llena o si simplemente
        puntua menos que el que esta.

    CAUSA

        `search_best_lineup_for_formation` ya compara a TODOS:
        descarta por `lineup_eligible`, luego por
        `automatic_lineup`, y de los que quedan ordena por
        `lineup_score` y se queda con los mejores de cada
        posicion. Pero de todo ese trabajo solo publicaba el
        resultado -los once- y tiraba el porque.

    CONSECUENCIA

        Esta funcion NO calcula nada. Lee los tres valores que el
        motor ya dejo puestos en cada jugador y dice en cual de
        los tres cortes se quedo. El "cuanto costaria" es la
        distancia contra el peor titular de su misma posicion,
        que es exactamente la comparacion que hizo el motor para
        preferir a uno sobre otro.

        Si algun dia el motor cambia de criterio, esto cambia
        solo: no hay una segunda opinion que mantener al dia.
    """

    elegidos = {
        safe_player_id(player)
        for player in (selected or [])
    }

    # El listón de cada posición: el PEOR titular que hay puesto
    # ahí. Es contra quien tendría que ganar el suplente para
    # entrar, y es el mismo que el motor comparó al ordenar.
    peor_de_la_posicion: dict[int, dict] = {}

    for titular in selected or []:

        posicion = titular.get("lineup_position")

        if posicion is None:
            posicion = titular.get("position")

        actual = peor_de_la_posicion.get(posicion)

        if (
            actual is None
            or float(titular.get("lineup_score") or 0.0)
            < float(actual.get("lineup_score") or 0.0)
        ):
            peor_de_la_posicion[posicion] = titular

    banquillo = []

    for player in players or []:

        if safe_player_id(player) in elegidos:
            continue

        posicion = player.get("position")

        rival = peor_de_la_posicion.get(posicion)

        # ----------------------------------------------------
        # EL MOTIVO: el primer corte que no pasó, en ese orden
        # ----------------------------------------------------
        if not player.get("lineup_eligible"):

            if player.get("external_lineup_block"):
                motivo = "NO_JUEGA_SU_EQUIPO"
                frase = "su club no lo alinea esta jornada"

            else:
                motivo = "NO_DISPONIBLE"
                frase = (
                    str(
                        player.get("availability_label")
                        or "no está disponible"
                    ).lower()
                )

        elif not player.get("automatic_lineup"):
            motivo = "EN_DUDA"
            frase = "hay dudas de que vaya a jugar"

        elif rival is None:
            motivo = "POSICION_CUBIERTA"
            frase = "su posición ya está cubierta"

        # SIN DATO, Y EL QUE ESTÁ SÍ LO TIENE.
        #
        # No es que puntúe menos: es que de él no se sabe nada, y
        # el titular de su puesto sí tiene pronóstico. Decir
        # "puntúa menos" aquí sería mentir sobre el motivo, y el
        # dueño se quedaría buscando unos puntos que nadie ha
        # comparado.
        elif (
            player.get("sin_pronostico")
            and rival.get("starter_probability") is not None
        ):
            motivo = "SIN_PRONOSTICO"
            frase = (
                "no hay pronóstico de titularidad suyo, y "
                f"{rival.get('name') or 'el que está'} sí lo tiene"
            )

        else:
            motivo = "PUNTUA_MENOS"
            frase = (
                f"puntúa menos que {rival.get('name') or 'el que está'}"
            )

        # ----------------------------------------------------
        # LO QUE COSTARÍA O GANARÍA EL ONCE
        # ----------------------------------------------------
        # La resta contra ese mismo peor titular. Positiva
        # significa que el once ganaría con el dentro, y eso solo
        # puede pasar cuando el motivo NO es puntuar menos: es
        # decir, cuando lo que le falta es poder jugar.
        def _resta(campo: str):

            if rival is None:
                return None

            mio = player.get(campo)

            suyo = rival.get(campo)

            if mio is None or suyo is None:
                return None

            try:
                return round(float(mio) - float(suyo), 4)

            except (TypeError, ValueError):
                return None

        banquillo.append(
            {
                "id": safe_player_id(player),
                "name": player.get("name"),
                "position": posicion,
                "price": player.get("price"),
                "points": player.get("points"),

                # SU EQUIPO. La probabilidad de ser titular es
                # en SU club, no en el nuestro, y sin saber cual
                # es el numero no significa nada.
                "team_id": player.get("team_id"),
                "team_name": player.get("team_name"),

                # LA MISMA CADENA QUE LAS TARJETAS DEL ONCE.
                #
                # `starter_probability ?? jp_confidence`, y sin
                # dato NO es cero: pintar "tit. 0 %" hace creer
                # que no juega, que es lo contrario de "no se
                # sabe". Por eso viajan los dos campos y decide
                # la pantalla, igual que en `PitchXI`.
                "jp_confidence": player.get("jp_confidence"),
                "starter_consensus": player.get(
                    "starter_consensus"
                ),
                "starter_source_coverage": player.get(
                    "starter_source_coverage"
                ),
                "reason": motivo,
                "reason_text": frase,
                "lineup_score": player.get("lineup_score"),
                "weekly_expected_value": player.get(
                    "weekly_expected_value"
                ),
                "starter_probability": player.get(
                    "starter_probability"
                ),
                "compared_to": (
                    rival.get("name") if rival else None
                ),
                "compared_to_id": (
                    safe_player_id(rival) if rival else None
                ),
                "compared_to_team_id": (
                    rival.get("team_id") if rival else None
                ),
                "compared_to_probability": (
                    (
                        rival.get("starter_probability")
                        if rival.get("starter_probability")
                        is not None
                        else rival.get("jp_confidence")
                    )
                    if rival
                    else None
                ),
                "compared_to_points": (
                    rival.get("points") if rival else None
                ),
                "lineup_score_delta": _resta("lineup_score"),
                "weekly_value_delta": _resta(
                    "weekly_expected_value"
                ),

                # EL PARTIDO, CUANDO LO HAY (12/10/2026). Con el
                # calendario del once, un PUNTUA_MENOS puede venir
                # con `weekly_value_delta` positivo: lo que lo
                # explica es su partido y el del titular. Sin
                # calendario, la fila es la de siempre.
                **(
                    {
                        "fixture_multiplier": player.get(
                            "fixture_multiplier"
                        ),
                        "fixture_reason": player.get(
                            "fixture_reason"
                        ),
                        "compared_to_fixture_multiplier": (
                            rival.get("fixture_multiplier")
                            if rival
                            else None
                        ),
                    }
                    if "fixture_multiplier" in player
                    else {}
                ),
            }
        )

    # Primero los que más cerca están de entrar.
    banquillo.sort(
        key=lambda fila: (
            fila["lineup_score_delta"] is None,
            -(fila["lineup_score_delta"] or 0.0),
        )
    )

    return banquillo


def _todas_las_formaciones(
    players: list[dict],
) -> list[dict]:
    """
    Las siete formaciones sobre `players`, de mejor a peor: primero las
    que llenan mas huecos y luego el score. La primera es el once. La
    misma busqueda para el once de siempre y para la que repite el once
    sin los que se van (`el_once_sin_los_que_se_van.elegir`).
    """

    formation_results = []

    for (
        formation_name,
        formation,
    ) in FORMATIONS.items():

        result = (
            evaluate_formation(
                players,
                formation_name,
                formation,
            )
        )

        formation_results.append(
            result
        )

    formation_results.sort(
        key=lambda result: (
            result[
                "filled"
            ],
            result[
                "score"
            ],
        ),
        reverse=True,
    )

    return formation_results


def _buscar_en_un_dibujo(
    players: list[dict],
    formation: dict[int, int],
    allow_warning_players: bool,
) -> dict:
    """
    La busqueda de un dibujo, con la memoria del once
    (`el_once_se_busca_una_vez`): la misma que `evaluate_formation`.
    Para el once que se puede escribir
    (`el_once_que_se_puede_escribir.ordenar`).
    """

    from src.analysis.el_once_se_busca_una_vez import buscar

    return buscar(
        players,
        formation,
        allow_warning_players,
        search_best_lineup_for_formation,
    )


def build_lineup(
    snapshot: dict,
    lineup_intelligence: dict | None = None,
    con_calendario: bool = False,
    sin_los_que_se_van: bool = False,
    que_se_puede_escribir: bool = False,
    con_la_confirmada: bool = False,
    el_cero_de_ff: bool = False,
    sin_factor_de_linea: bool = False,
    pesa_la_titularidad: bool = False,
) -> dict:
    """
    El mejor once de la plantilla.

    `con_calendario=True` SOLO para el once que se escribe en Biwenger
    (`lineup_monitor.build_lineup_monitor_state`, con el interruptor
    `BORDALAS_EL_CALENDARIO_EN_EL_ONCE` puesto): el partido de la
    proxima ronda desempata. Todos los demas -venta, liquidez, deuda
    segura, fichajes, orden de venta- llaman sin el y ven el once y el
    `lineup_score` de siempre, interruptor puesto o no.

    `sin_los_que_se_van=True`, igual: SOLO el once que se escribe, con
    `BORDALAS_EL_ONCE_SIN_LOS_QUE_SE_VAN` puesto. El que se vende antes
    del cierre no se alinea si hay otro de fiar que pueda jugar, y
    Jornada Perfecta desempata entre dos que FF deja a 10 puntos o menos
    (`el_once_sin_los_que_se_van`). Sin el, ni una linea nueva corre.

    `que_se_puede_escribir=True`, igual: SOLO el once que se escribe,
    con `BORDALAS_EL_ONCE_QUE_SE_PUEDE_ESCRIBIR` puesto. El once es
    siempre uno que el ejecutor acepta: con alguien en duda, el mejor
    once completo sin dudosos (un Dios en duda juega); si no lo hay, el
    que lleva menos; y la salida trae la marca que lee el ejecutor
    (`el_once_que_se_puede_escribir`). Sin el, ni una linea nueva corre.

    `con_la_confirmada=True`, igual: SOLO el once que se escribe, con
    EL QUE SE QUEDA SIN DATO puesto (`el_que_se_queda_sin_dato`). El
    suplente de la alineacion CONFIRMADA de la jornada (0 %) tiene vara
    0 (`prepare_players`). Sin el, `prepare_players` se llama como
    siempre.

    `el_cero_de_ff=True` y `sin_factor_de_linea=True` (05/12/2026),
    igual: SOLO el once que se escribe, con su interruptor
    (`el_once_calibrado`). Quien FF da al 0 % exacto en una pagina de la
    jornada que se alinea juega con una participacion de 0,05 (un 0 % de
    otra jornada o sin jornada legible, con la tabla de siempre), y la
    vara del once va sin factor de linea.
    Sin ellos, `prepare_players` se llama como siempre.

    `pesa_la_titularidad=True` (16/12/2026), igual: SOLO el once que se
    escribe, con su interruptor (`el_once_pesa_la_titularidad`). La
    participacion va por raiz de P (con `el_cero_de_ff`, el 0 % con la
    marca del cero pesa como un 5 % y nadie con P > 0 pesa menos). Sin el,
    `prepare_players` se llama como siempre.
    """

    if lineup_intelligence is None:

        lineup_intelligence = (
            build_lineup_intelligence(
                snapshot
            )
        )

    starter_intelligence = (
        build_starter_intelligence_for_snapshot(
            snapshot
        )
    )

    players = (
        prepare_players(
            snapshot=
                snapshot,

            lineup_intelligence=
                lineup_intelligence,

            starter_intelligence=
                starter_intelligence,

            con_calendario=
                con_calendario,

            # Solo si se pide: sin el, la llamada de siempre.
            **(
                {"con_la_confirmada": True}
                if con_la_confirmada
                else {}
            ),

            # Los arreglos del once, igual: solo si se piden.
            **(
                {"el_cero_de_ff": True}
                if el_cero_de_ff
                else {}
            ),
            **(
                {"sin_factor_de_linea": True}
                if sin_factor_de_linea
                else {}
            ),

            # Y el peso de la titularidad, igual: solo si se pide.
            **(
                {"pesa_la_titularidad": True}
                if pesa_la_titularidad
                else {}
            ),
        )
    )

    # EL ONCE SIN LOS QUE SE VAN (27/10/2026)
    #
    #     Solo con `sin_los_que_se_van` y el interruptor puesto. Si no
    #     (o si algo falla), `preparado` es None y nada de lo de abajo
    #     corre: el once de hoy, byte a byte
    #     (`test_el_once_sin_los_que_se_van_v1`).
    preparado = None

    if sin_los_que_se_van:

        try:
            from src.analysis import (
                el_once_sin_los_que_se_van as _sin_los_que_se_van,
            )

            preparado = _sin_los_que_se_van.preparar(
                snapshot,
                players,
                lineup_intelligence,
            )

        except Exception:                           # noqa: BLE001
            preparado = None

    # EL ONCE QUE SE PUEDE ESCRIBIR (31/10/2026)
    #
    #     Solo con `que_se_puede_escribir` (el monitor, con el
    #     interruptor puesto). Si no (o si no se puede importar),
    #     `_escribible` es None, la busqueda es `_todas_las_formaciones`
    #     y nada de lo de abajo corre: el once de hoy, byte a byte
    #     (`test_el_once_que_se_puede_escribir_v1`). Con el, la misma
    #     busqueda y despues las que se pueden escribir primero; la
    #     busqueda sin los que se van usa la misma.
    _escribible = None

    if que_se_puede_escribir:

        try:
            from src.analysis import (
                el_once_que_se_puede_escribir as _escribible,
            )

        except Exception:                           # noqa: BLE001
            _escribible = None

    buscar_formaciones = _todas_las_formaciones

    if _escribible is not None:

        def buscar_formaciones(lista):

            return _escribible.ordenar(
                lista,
                _todas_las_formaciones(
                    lista
                ),
                FORMATIONS,
                _buscar_en_un_dibujo,
            )

    formation_results = (
        buscar_formaciones(
            players
        )
    )

    # Si alguien que se va esta en el once de siempre, se busca otra vez
    # sin el y solo vale si los que entran son de fiar; si no, el de
    # siempre (`el_once_sin_los_que_se_van.elegir`).
    notas_de_los_que_se_van = None

    if preparado is not None:

        (
            formation_results,
            notas_de_los_que_se_van,
        ) = _sin_los_que_se_van.elegir(
            preparado,
            players,
            formation_results,
            buscar_formaciones,
        )

    best = (
        formation_results[
            0
        ]

        if formation_results

        else {
            "selected": [],
            "score": 0.0,
            "filled": 0,
            "complete": False,
            "formation_name": "4-3-3",
            "formation": FORMATION,
            "used_warning_players": False,
        }
    )

    best_lineup = (
        best[
            "selected"
        ]
    )

    # Las fichas vuelven a sus numeros de verdad (ningun `SE_VA` sale
    # del motor) y, si Jornada Perfecta vale, desempata. Mismo puesto
    # para cada uno: la integridad de abajo sigue valiendo.
    informe_de_los_que_se_van = None

    if preparado is not None:

        (
            best_lineup,
            informe_de_los_que_se_van,
        ) = _sin_los_que_se_van.rematar(
            preparado,
            players,
            best_lineup,
            notas_de_los_que_se_van,
        )

    selected_formation = (
        best[
            "formation"
        ]
    )

    best_lineup.sort(
        key=lambda player: (
            player.get(
                "lineup_position",
                99,
            ),

            -player.get(
                "lineup_score",
                0,
            ),
        )
    )

    # Hard Safety: ningun jugador puede salir de su posicion.
    assert_lineup_position_integrity(
        best_lineup
    )

    blocked_players = [
        player

        for player in players

        if (
            not player[
                "is_available"
            ]

            or
            player[
                "external_lineup_block"
            ]
        )
    ]

    unavailable_selected = [
        player

        for player in best_lineup

        if (
            not player[
                "automatic_lineup"
            ]
        )
    ]

    # ========================================================
    # PLAYABLE COUNT
    # ========================================================
    #
    # Ahora "playable" significa:
    # - pertenece al XI;
    # - esta disponible;
    # - el motor considera seguro alinearlo.
    #
    # NO depende de que team.nextGames contenga el partido.
    # ========================================================

    playable_count = sum(
        1

        for player in best_lineup

        if (
            player[
                "lineup_eligible"
            ]

            and
            player[
                "automatic_lineup"
            ]
        )
    )

    matchday_shortages = {
        1: 0,
        2: 0,
        3: 0,
        4: 0,
    }

    for (
        position_id,
        required,
    ) in selected_formation.items():

        playable_in_position = sum(
            1

            for player in best_lineup

            if (
                player[
                    "lineup_position"
                ]
                == position_id

                and
                player[
                    "lineup_eligible"
                ]

                and
                player[
                    "automatic_lineup"
                ]
            )
        )

        matchday_shortages[
            position_id
        ] = max(
            required
            - playable_in_position,
            0,
        )

    external_risk_selected = [
        player

        for player in best_lineup

        if (
            (
                player.get(
                    "starter_probability"
                )
                is not None
                and
                str(
                    player.get(
                        "starter_consensus"
                    )
                    or ""
                ).upper()
                in {
                    "UNCERTAIN",
                    "BENCH_LEAN",
                    "BENCH",
                }
            )
            or
            (
                player.get(
                    "starter_probability"
                )
                is None
                and
                player.get(
                    "external_lineup_status"
                )
                in {
                    "DUDA",
                    "SUPLENTE",
                }
            )
        )
    ]

    probable_starters = sum(
        1

        for player in best_lineup

        if (
            (
                player.get(
                    "starter_probability"
                )
                is not None
                and
                str(
                    player.get(
                        "starter_consensus"
                    )
                    or ""
                ).upper()
                in {
                    "STARTER",
                    "STARTER_LEAN",
                }
            )
            or
            (
                player.get(
                    "starter_probability"
                )
                is None
                and
                player.get(
                    "external_lineup_status"
                )
                in {
                    "TITULAR",
                    "PROBABLE",
                }
            )
        )
    )


    salida = {
        "position_policy":
            POSITION_POLICY,

        "formation":
            selected_formation,

        "formation_name":
            best[
                "formation_name"
            ],

        "selected":
            best_lineup,

        "total_selected":
            len(
                best_lineup
            ),

        "complete":
            len(
                best_lineup
            )
            == 11,

        "playable_count":
            playable_count,

        "unavailable_count":
            len(
                unavailable_selected
            ),

        "unavailable_selected":
            unavailable_selected,

        # EL BANQUILLO CON SU MOTIVO. Sale de los mismos

        # `players` que el motor acaba de comparar: no se

        # vuelve a puntuar a nadie.

        "bench":

            banquillo_con_motivo(

                players,

                best_lineup,

            ),


        "blocked_players":
            blocked_players,

        "matchday_shortages":
            matchday_shortages,

        # EL VALOR DEPORTIVO DEL ONCE, SIN EL BONO DEL DIOS.
        #
        # Lo leen `safe_debt_portfolio_engine` y el motor de
        # ofertas para medir cuanto se rompe el equipo con cada
        # venta, y esa medida tiene que seguir significando lo
        # mismo que ayer.
        "lineup_score":
            round(
                sum(
                    float(
                        p.get("lineup_score_sporting")
                        if p.get("lineup_score_sporting")
                        is not None
                        else p.get("lineup_score", 0.0)
                    )
                    for p in best_lineup
                ),
                2,
            ),

        # El que uso para elegir, con el bono dentro. Para poder
        # auditar la busqueda sin rehacerla.
        "lineup_score_with_mandatory":
            best[
                "score"
            ],

        "used_warning_players":
            best[
                "used_warning_players"
            ],

        "formation_candidates":
            formation_results,

        "lineup_intelligence":
            lineup_intelligence,

        "starter_intelligence":
            starter_intelligence,

        "starter_intelligence_version":
            starter_intelligence.get(
                "version"
            )
            if starter_intelligence
            else None,

        "external_source_state":
            lineup_intelligence.get(
                "source_state",
                "NOT_CONNECTED",
            ),

        "external_updated_at":
            lineup_intelligence.get(
                "updated_at"
            ),

        "external_matched_players":
            lineup_intelligence.get(
                "matched_players",
                0,
            ),

        "external_risk_selected":
            external_risk_selected,

        "probable_starter_count":
            probable_starters,

        # LA REGLA DEL DIOS, EN EL INFORME
        #
        # Un Dios que no aparece en el once tiene que tener una
        # linea que lo explique. Sin esto, la unica forma de
        # saber por que falta es reconstruir el score a mano,
        # que es exactamente lo que hubo que hacer con Yamal.
        "mandatory_hierarchy": {

            "in_lineup": [
                {
                    "id": p["id"],
                    "name": p.get("name"),
                }
                for p in best_lineup
                if p.get("mandatory_hierarchy")
            ],

            "ruled_out": [
                {
                    "id": p["id"],
                    "name": p.get("name"),
                    "reason": p.get(
                        "mandatory_hierarchy_reason"
                    ),
                }
                for p in players
                if p.get("mandatory_hierarchy_ruled_out")
            ],

            # Un Dios al 0 % que nadie explica: juega, pero se
            # canta.
            "unexplained": [
                {
                    "id": p["id"],
                    "name": p.get("name"),
                }
                for p in players
                if p.get("mandatory_hierarchy_unexplained")
            ],
        },
    }

    # EL PARTIDO DE CADA UNO, EN EL ONCE QUE SE ESCRIBE (12/10/2026)
    #
    #     Solo con `con_calendario` y el interruptor puesto (si no,
    #     ninguna ficha trae `fixture_multiplier` y la salida es la de
    #     siempre). Para leer en el log y en el estado de la vuelta
    #     por que entra uno y no otro.
    if con_calendario:

        partidos = _el_partido_de_cada_uno(
            players,
            best_lineup,
        )

        if partidos:
            salida["fixture_multipliers"] = partidos

    # EL ONCE SIN LOS QUE SE VAN, EN EL INFORME (27/10/2026)
    #
    #     Solo con `preparado` (si no, la salida es la de siempre). El
    #     banquillo dice SE_VA o DESEMPATE_JP donde toca -no «puntua
    #     menos que Cardona», que seria falso-, las candidatas de la
    #     busqueda y el total con el bono salen con los numeros de
    #     verdad, y el informe dice quien se va, por que y que desempato
    #     Jornada Perfecta.
    if preparado is not None:

        salida["bench"] = _sin_los_que_se_van.con_motivo(
            salida["bench"],
            informe_de_los_que_se_van,
        )

        salida["formation_candidates"] = (
            _sin_los_que_se_van.sin_castigo(
                formation_results,
                players,
            )
        )

        salida["lineup_score_with_mandatory"] = sum(
            float(
                player.get(
                    "lineup_score"
                )
                or 0.0
            )
            for player in best_lineup
        )

        salida["el_once_sin_los_que_se_van"] = (
            informe_de_los_que_se_van
        )

    # LA MARCA DEL ONCE QUE SE PUEDE ESCRIBIR (31/10/2026)
    #
    #     Solo con `_escribible` (si no, la salida es la de siempre).
    #     Sobre el once ya rematado: dice si se puede escribir, por que,
    #     y que dudosos van autorizados. Es lo unico que lee el ejecutor
    #     para dejar pasar un once con `playable_count` < 11
    #     (`el_once_que_se_puede_escribir.admite`).
    if _escribible is not None:

        salida[_escribible.CLAVE] = _escribible.marca(
            players,
            best_lineup,
            formation_results,
        )

    return salida


def _el_partido_de_cada_uno(
    players: list[dict],
    selected: list[dict],
) -> list[dict]:
    """
    `[{id, name, position, in_lineup, fixture_multiplier,
    fixture_reason}]` de las fichas que traen el calendario del once,
    en el orden de la plantilla. Vacio si ninguna lo trae. Nunca
    lanza.
    """

    try:
        elegidos = {
            safe_player_id(player)
            for player in (selected or [])
        }

        return [
            {
                "id": safe_player_id(player),
                "name": player.get("name"),
                "position": player.get("position"),
                "in_lineup": safe_player_id(player) in elegidos,
                "fixture_multiplier": player.get("fixture_multiplier"),
                "fixture_reason": player.get("fixture_reason"),
            }
            for player in (players or [])
            if isinstance(player, dict)
            and "fixture_multiplier" in player
        ]

    except Exception:                               # noqa: BLE001
        return []
