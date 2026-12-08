"""
EL ONCE CALIBRADO (05/12/2026). Hito 5, puntos 2 y 3. Dos interruptores,
los dos nacen APAGADOS:

    `BORDALAS_EL_CERO_DE_FF`
    `BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA`

Y SOLO EN EL ONCE QUE SE ESCRIBE

    Los lee `lineup_monitor.build_lineup_monitor_state`, que es el once que
    acaba en SAVE_LINEUP, y se los pasa a `build_lineup`. Nadie mas los
    pide: la valoracion, `calidad_medida` (:403), las ventas, el cierre,
    la mejora y el panel de plantilla ven la vara de siempre.

1. EL CERO DE FF (`BORDALAS_EL_CERO_DE_FF`)

    La vara suma a la probabilidad de titular de FF lo que «entra desde el
    banquillo» cada escalon (`lineup_engine.HIERARCHY_BENCH_APPEARANCE`,
    puesta a ojo el 18/08): a un Clave al 0 % le da un 50 % de jugar, a
    un Dios un 70 %. Medido en J10-J14 con la foto de FF de la mañana del
    primer saque: de 272 jugadores al 0 %, jugo el 5,1 % (sin parte, el
    4,9 %, n=102). Caso: Cabrera a las 21:07 del 04/12, suplente en la
    confirmada, con vara 0,34 contra 0,315 de Ramon.

    Con el interruptor, quien FF da EXACTAMENTE al 0 % (un None no es un
    0: ese sigue siendo «sin pronostico») juega con una participacion de
    `lineup_engine.PARTICIPACION_AL_CERO_DE_FF` (0,05) en vez de la de su
    escalon. La tabla NO se toca.

    No cambia la regla del Dios (decision del dueño, 18/08): un Dios al
    0 % sin motivo sigue jugando con su bono.

    SOLO EL CERO DE LA JORNADA QUE SE ALINEA (parche del 05/12/2026)

        Hasta el parche, el 0,05 iba a CUALQUIER 0,0 de FF, tambien al de
        una pagina de OTRA jornada (`ff_de_otra_jornada` True): la
        confirmada de la jornada anterior que FF sigue enseñando entre
        semana, un aplazado o la Copa. El tablero de las 07:20 del 05/12
        (jornada 16) lo dice: de 12 fichas al 0 %, 11 venian de paginas de
        la J15 (Yamal entre ellas). Y los de las 23:10 del 04/12 y la 01:12
        del 05/12 (jornada 16, las 20 paginas aun de la J15) traian a
        Cabrera al 0 % de la confirmada de la J15: con el (a) de antes, el
        once de la J16 lo sentaba (el 4-4-2 con Ramon) por un dato de otra
        jornada. Ese 0 % no dice nada de la jornada que se alinea, y EL QUE
        SE QUEDA SIN DATO ya lo ignora a proposito (`las_marcas` exige la
        misma jornada).

        Ahora, con el interruptor, el lookup marca
        (`CLAVE_DEL_CERO`, `la_marca_del_cero`) solo la ficha al 0 % EXACTO
        cuya pagina es de la jornada del tablero, que es la que se alinea
        (el lookup tira el tablero si no es la de
        `candidate_starter_lookup.expected_matchday`), y el motor solo pone
        el 0,05 con esa marca (`al_cero_en_esta_jornada`). La misma regla
        que `el_que_se_queda_sin_dato.las_marcas`: `ff_page_matchday`
        legible e igual a la del tablero y `ff_de_otra_jornada` que no sea
        True. Si la pagina es de otra jornada o no se sabe de cual, lo de
        hoy: la tabla de banquillo de su escalon.

        Apagado, el lookup no lleva la marca (ni una clave nueva) y el
        motor ni la mira.

2. SIN FACTOR DE LINEA (`BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA`)

    La vara del once multiplica por el factor de linea
    (`position_factor`, DEF 0,787 y MED 1,147, medido el 17/09 con tres
    jornadas) una calidad que ya son puntos por partido de esa misma
    linea: la cuenta dos veces. Medido J10-J14, puntos por aparicion
    entre puntos por partido previos: POR 0,95, DEF 1,05, MED 1,05, DEL
    0,97 (n=821). Con el interruptor, la vara del once va sin el factor.
    `BORDALAS_VARA_PLANA` (que ya existia) lo quita en TODOS los sitios
    que llaman a `build_lineup`; este solo en el once que se escribe.

LA PRUEBA HACIA ATRAS (05/12/2026, `scripts/la_prueba_del_once.py`)

    Solo lectura. J10-J14 con la plantilla del marcador, la foto de FF de
    la mañana del primer saque y los puntos reales (la J15 no tiene cierre):

                        puntos  huecos a 0  Spearman liga (n=1678)
        hoy               290        2          0,512
        (a) el cero       290        2          0,539
        (b) sin factor    285*       3          0,521
        (a)+(b)           285*       3          0,546
        (* y un titular de la J12 sin puntos: como mucho +3, sigue por debajo)

    (a) no cambia ningun once de J10-J14 (ninguno de los nuestros estaba al
    0 % en esas fotos), ordena mejor la liga en las cinco rondas y, con la
    foto de las 21:12 del 04/12, deja a Ramon y no mete a Cabrera. Cumple el
    criterio del hito. (b) cambia tres onces (3-4-3 -> 4-3-3) y pierde 5
    puntos: NO lo cumple. Por eso van SEPARADOS y no en un solo
    `BORDALAS_EL_ONCE_CALIBRADO`.

    LO QUE ESA TABLA NO DICE DE (a) (revision del 05/12)

        - La MEJORA EN PUNTOS de (a) NO esta medida: no cambio ningun once
          de J10-J14, asi que «la suma no empeora» se cumple sin mas (290 =
          290 con los mismos onces). El unico once que cambia es el de la
          foto de las 21:12 del 04/12, ya pasado el primer saque y sin
          puntos.
        - El criterio se cumple con el Spearman de TODA LA LIGA (0,512 ->
          0,539). Con nuestros jugadores el Spearman es 0,160 hoy y el
          mismo con (a) (con artefactos; solo con el repo, 0,105 y 0,105,
          n=53), lejos de 0,50.
        - El selector de la prueba es una APROXIMACION al de `build_lineup`
          (la vara de verdad, sin cobertura, calendario, confirmada ni
          local/visitante; ver el guion). Coincide con `build_lineup` en
          el caso Cabrera (`test_el_once_calibrado_v1`) y en J10-J14 «hoy»
          da los mismos onces que apunto el libro.

        Al proponer el encendido hay que decir las tres cosas, y repetir
        la prueba con la J15 (y las siguientes) cuando cierren.

    LA PRUEBA REPETIDA CON EL PARCHE (05/12/2026)

        Las fotos guardadas no dicen de que jornada era cada pagina de FF
        (`--paginas` del guion). J10-J14 con artefactos:

            paginas de la ronda   (a) 290 pts, 2 huecos, 0 onces
                                  cambiados, Spearman liga 0,540
            estimadas por el      lo mismo: solo Athletic y Levante en la
            calendario            J10 (el aplazado de la J6, el 21/10), y
                                  sus 0 % no entran en la liga
            sin saber             (a) = hoy: 290, 2, 0,512

        Ningun once de J10-J14 cambia en ninguna lectura. Lo que cambia es
        el caso de arriba (la J16 con las paginas de la J15), que ninguna
        de las rondas de la prueba tenia.

Apagados, el monitor llama a `build_lineup` como siempre (ni se pasan los
argumentos). Nunca lanza: si no se puede saber, apagado.
"""

from __future__ import annotations

import os


ENV_EL_CERO_DE_FF = "BORDALAS_EL_CERO_DE_FF"                     # APAGADO
ENV_SIN_FACTOR_DE_LINEA = "BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA"  # APAGADO

ENCENDIDO = frozenset({"1", "true", "si", "yes"})

# La marca del lookup que lee el motor (parche del 05/12/2026): la ficha
# al 0 % exacto de una pagina de FF de la jornada que se alinea.
CLAVE_DEL_CERO = "al_cero_en_esta_jornada"


def _puesto(nombre) -> bool:
    try:
        return str(os.environ.get(nombre, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


def el_cero_de_ff() -> bool:
    """`BORDALAS_EL_CERO_DE_FF`, leido al llamarse. Nunca lanza."""
    return _puesto(ENV_EL_CERO_DE_FF)


def sin_factor_de_linea() -> bool:
    """`BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA`, leido al llamarse. Nunca
    lanza."""
    return _puesto(ENV_SIN_FACTOR_DE_LINEA)


def argumentos_del_once() -> dict:
    """
    Lo que el once que se escribe le pasa a `build_lineup`. Vacio con los
    dos apagados: la llamada de siempre. Nunca lanza.
    """

    try:
        salida = {}

        if el_cero_de_ff():
            salida["el_cero_de_ff"] = True

        if sin_factor_de_linea():
            salida["sin_factor_de_linea"] = True

        return salida

    except Exception:                               # noqa: BLE001
        return {}


# ------------------------------------------------------------------
# SOLO EL CERO DE LA JORNADA QUE SE ALINEA (parche del 05/12/2026)
# ------------------------------------------------------------------

def _jornada(valor):
    """Una jornada legible, o None. Un bool no es una jornada."""
    try:
        if valor is None or isinstance(valor, bool):
            return None
        return int(valor)
    except (TypeError, ValueError, OverflowError):
        return None


def misma_jornada(una, otra) -> bool:
    """Como `el_que_se_queda_sin_dato`: un None no es ninguna jornada."""
    a, b = _jornada(una), _jornada(otra)
    return a is not None and b is not None and a == b


def la_marca_del_cero(ficha, jornada_del_tablero) -> dict:
    """
    Lo que el lookup añade a una ficha del tablero con el interruptor
    puesto: `{CLAVE_DEL_CERO: True}` si FF la da al 0 % EXACTO en una
    pagina de la jornada del tablero; `{}` en todo lo demas.

        - `starter_probability` 0 exacto (un None no es un 0; un 1 % no
          es un 0);
        - `ff_de_otra_jornada` que no sea True;
        - `ff_page_matchday` legible e igual a `jornada_del_tablero`.

    No lee el interruptor (lo lee quien llama). Nunca lanza.
    """

    try:
        if not isinstance(ficha, dict):
            return {}

        probabilidad = ficha.get("starter_probability")

        if (
            probabilidad is not None
            and not isinstance(probabilidad, bool)
            and float(probabilidad) == 0.0
            and ficha.get("ff_de_otra_jornada") is not True
            and misma_jornada(ficha.get("ff_page_matchday"), jornada_del_tablero)
        ):
            return {CLAVE_DEL_CERO: True}

        return {}

    except Exception:                               # noqa: BLE001
        return {}


def al_cero_en_esta_jornada(senal) -> bool:
    """Para el motor: la ficha del once trae la marca del lookup. Sin ella
    (otra jornada, jornada ilegible o interruptor apagado), False y la
    tabla de siempre. Nunca lanza."""

    try:
        return bool(
            isinstance(senal, dict)
            and senal.get(CLAVE_DEL_CERO) is True
        )
    except Exception:                               # noqa: BLE001
        return False
