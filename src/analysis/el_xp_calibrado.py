"""
EL xP CALIBRADO (05/12/2026, hito 7, primera parte). Interruptor
`BORDALAS_EL_XP_CALIBRADO`, nace APAGADO.

HOY NO LO USA NADIE

    Es la pieza pura del hito 7: el xP de un jugador en una ronda, con
    las constantes medidas con PUNTOS REALES. No esta cableado a nada:
    ni la mejora (`la_mejora_del_once.esperado` y `xp_por_jornada`), ni
    el once (`lineup_engine.weekly_expected_value`), ni el cierre lo
    llaman. `activa()` es el UNICO sitio donde se leera el interruptor
    cuando se cablee (segunda parte del hito); hasta entonces, con el
    interruptor puesto o sin poner, produccion es la de siempre.

    La prueba hacia atras con puntos reales esta en
    `scripts/calibrar_xp.py` (solo lectura) y de ahi salen las
    constantes de abajo.

POR QUE (la revision de arquitectura del 04/12)

    Hay cinco formulas de xP en produccion. La mejor medida es la de la
    mejora (tasa x titularidad), pero se queda corta de nivel: predice
    el 70 % de lo real (medido otra vez el 05/12 con partidos limpios:
    70,2 %). Con 30.000 €/punto infravalora cada mejora en torno a un
    30 % y GANANCIA_MINIMA frena cambios buenos.

    El fallo no esta en la tasa: esta en tomar el % de FF como la
    probabilidad de jugar. Medido (J10-J14, 1.665 jugador-ronda de
    equipos con UN partido limpio entre dos fotos de cierre; «juega» es
    que sus partidos suben, titular o desde el banquillo):

        FF 0 %       juega el  4,5 %   (no el 0 %)          n 288
        FF 1-20 %    juega el 28,7 %   (FF medio 12 %)      n 275
        FF 21-40 %   juega el 58,7 %   (FF medio 33 %)      n 269
        FF 41-60 %   juega el 82,6 %   (FF medio 52 %)      n 281
        FF 61-79 %   juega el 94,7 %                        n 209
        FF 80-89 %   juega el 96,1 %                        n 154
        FF 90-100 %  juega el 97,9 %   (FF medio 92 %)      n 189

    La revision dio 82 % en el tramo alto porque contaba tambien a los
    equipos cuyo partido aun no estaba puntuado en la foto (Biwenger
    puntua al dia siguiente): con partidos limpios es el 98 %.

    Y cuando juega, hace mas o menos lo que dice su tasa: puntos por
    aparicion / tasa previa encogida = 0,97 (POR), 1,06 (DEF), 1,05
    (MED) y 0,97 (DEL).

LA FORMULA (por jugador y por ronda, o parte de ronda)

    xP = TASA x P(JUEGA) x RIVAL x NIVEL

    TASA     puntos por partido de ESTA temporada, encogidos hacia la
             media de su posicion con K_PREVIO = 3 partidos:
                 (puntos + 3·media) / (partidos + 3)
             La media es la de la liga en su posicion (puntos / partidos
             de todos los que han jugado), sin tramo del equipo: la
             fuerza del equipo ya esta en la tasa de cada uno.

    P(JUEGA) la curva medida `CURVA_DE_JUEGA` sobre el % de FF
             (isotonica, la recta entre los puntos medidos).

    RIVAL    SOLO contra el top-4 por valor de plantilla (los 15 mas
             caros de cada equipo): RIVAL_TOP4; contra el resto,
             RIVAL_RESTO (la media pesada queda en 1). Por cada partido
             de su equipo en esa ronda o parte: si no juega, 0 (no hay
             puntos que esperar en esa parte); si juega dos, la suma.
             Sin saber contra quien, 1,0.

    NIVEL    UN numero: lo que hace que la suma de xP iguale la suma
             real (el 100 %) en las jornadas medidas. Uno solo, sin
             nivel por linea: no hay factor de linea.

    SIN SEDE (casa/fuera) y SIN FACTOR DE LINEA. La sede salio al reves
    fuera de muestra (casa 0,947, fuera 1,059) y no ordena ni una pareja
    mas; el factor de linea del once cuenta la posicion dos veces.

    LO QUE QUEDA POR LINEA (se dice, no se arregla aqui): con una sola
    curva, el xP se pasa con los porteros y los defensas y se queda
    corto con medios y delanteros (medido hacia delante, J11-J14: POR
    120 %, DEF 115 %, MED 96 %, DEL 91 %). No es la calidad: es que un
    medio o un delantero con poco FF sale del banquillo mucho mas que un
    defensa, y un portero suplente no sale nunca (FF 1-20 %: POR 3 %,
    DEF 22 %, MED 42 %, DEL 42 %; FF 21-40 %: DEF 40 %, MED 64 %, DEL
    85 %). `xp` acepta una curva por linea (`curva` = `{posicion:
    curva}`); medida asi, hacia delante, J11-J14: POR 111 %, DEF 104 %,
    MED 100 %, DEL 100 %, y 76,2 % de parejas. La de serie es una, como
    pide el encargo: decidirlo es de la segunda parte.

LO MEDIDO (`scripts/calibrar_xp.py`, 05/12/2026, J10-J14 con puntos reales)

    Hacia delante (cada ronda con lo anterior), en las 1.171 filas de
    J11-J14 que todos los modelos pueden puntuar:

                            nivel    MAE    parejas
        este xP            101,0 %   1,95   76,0 %
        la mejora de hoy    70,5 %   1,90   76,8 %
        la vara del once    90,0 %   2,01   74,1 %

    Cumple los tres objetivos (95-105 %, <= 2,3, >= 73,5 %). Con la J10
    dentro (1.486 filas) el nivel es 93,8 %: la J10 no tiene ronda
    anterior con FF y va con la curva FF/100 de hoy (68 %). Ordena 0,8
    puntos peor que la mejora: la curva se aplana por encima del 60 %
    (jugar no es ser titular) y la mejora encoge hacia el tramo de su
    equipo con la tabla de HOY (fuga que la favorece). El MAE sube un
    poco al subir el nivel: los puntos son asimetricos (muchos ceros) y
    un xP corto acierta mas ceros.

SIN DATO DE FF: LA REGLA DE EL_QUE_SE_QUEDA_SIN_DATO

    (`src/analysis/el_que_se_queda_sin_dato.py`, que hace la ficha en
    el tablero; aqui solo se respeta lo que deja, con `la_titularidad`.)

    - Con dato, el dato.
    - FUERA DE LA CONFIRMADA: la pagina de su equipo es la confirmada de
      la jornada y el no esta, pero tenia ficha: 0 %. Su P(juega) es la
      de la curva en 0 % (sale a veces del banquillo), salvo en el once
      que se escribe (`con_la_confirmada`), donde es 0: el suplente de
      la confirmada no sale del banquillo. Quien valora (fichajes,
      ventas) ve la curva: una jornada en el banco no hace vendible a
      nadie.
    - EL ULTIMO DATO DEL DIA: sin dato ahora, con un dato de hoy de la
      misma jornada y sin la confirmada de la jornada, ese dato. A quien
      le toca (un titular NUESTRO del once guardado, sano) lo decide
      quien llama, como en el tablero.
    - Si no, SIN DATO: el xP es None, NO 0. No se inventa un dato a
      quien nunca lo tuvo (un fallo de nombre no es un 0 %); lo
      resuelve quien llama. Medido: de 72 jugador-ronda sin dato, 5
      jugaron y sumaron 14 puntos.

LO QUE NO HACE

    No lee ficheros, ni red, ni reloj. El interruptor solo lo lee
    `activa()`. No decide nada. Nunca lanza: con basura, None (donde
    «no se sabe» no es lo mismo que cero) o el valor neutro.
"""

from __future__ import annotations

import math
import os


ENV = "BORDALAS_EL_XP_CALIBRADO"          # nace APAGADO

ENCENDIDO = frozenset({"1", "true", "si", "yes"})

PORTERO, DEFENSA, MEDIO, DELANTERO = 1, 2, 3, 4
POSICIONES = (PORTERO, DEFENSA, MEDIO, DELANTERO)


# ============================================================
# LAS CONSTANTES MEDIDAS
# ============================================================
#
#     Medidas el 05/12/2026 con `scripts/calibrar_xp.py` sobre los
#     partidos LIMPIOS de la J10 a la J14 (un solo partido del equipo
#     entre dos fotos de cierre, ya puntuado, de esa jornada): 1.665
#     jugador-ronda con dato de FF. Son DENTRO DE MUESTRA: la prueba
#     que vale es la del guion hacia delante, que las vuelve a medir en
#     cada ronda solo con las anteriores. Se recalibran con el mismo
#     guion (`--json`, clave `medido_con_todo`).

# Partidos de previo hacia la media de su posicion (el encargo; con 1 o
# 5 el orden casi no cambia: 75,3 % y 75,8 % de parejas frente a 75,6 %).
K_PREVIO = 3

# La media de la liga por posicion, puntos por partido de los que han
# jugado (foto de cierre de la J14). Solo de respaldo: quien llama debe
# pasar la de su foto (`medias_por_posicion`).
MEDIA_DE_LA_POSICION = {
    PORTERO: 4.63,
    DEFENSA: 3.71,
    MEDIO: 4.14,
    DELANTERO: 4.46,
}

# P(juega) segun el % de FF: puntos (FF medio del tramo, P), crecientes;
# entre dos puntos, la recta; fuera, el extremo.
CURVA_DE_JUEGA = (
    (0.0, 0.0451),
    (12.32, 0.2873),
    (32.96, 0.5874),
    (51.81, 0.8256),
    (70.0, 0.9474),
    (80.0, 0.961),
    (92.07, 0.9788),
)

# Rival: solo el top-4 por valor de plantilla (Barça, Madrid, Atletico
# y Betis en las cinco rondas). Medido con 13 equipo-partido contra el
# top-4 (336 jugador-ronda con FF): 0,824 / 1,043; encogido hacia el del
# laboratorio del 12/10 (0,90 / 1,04) con el peso de
# PESO_DEL_PREVIO_DEL_RIVAL equipo-partido: con tan pocos partidos, la
# medida sola baila de 0,70 a 0,89 de una ronda a otra.
TOP = 4
PREVIO_DEL_RIVAL = (0.90, 1.04)
PESO_DEL_PREVIO_DEL_RIVAL = 10
RIVAL_TOP4 = 0.857
RIVAL_RESTO = 1.042

# El nivel: uno solo (sin factor de linea). Suma real / suma de
# tasa x P(juega) x rival en las 1.665 filas: 1,036.
NIVEL = 1.036


# ============================================================
# EL INTERRUPTOR
# ============================================================

def activa() -> bool:
    """`BORDALAS_EL_XP_CALIBRADO`, leido al llamarse. El UNICO sitio
    donde se lee. Hoy no lo llama nadie. Nunca lanza."""

    try:
        return str(os.environ.get(ENV, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# AYUDAS QUE NUNCA LANZAN
# ============================================================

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
        return int(valor)
    except (TypeError, ValueError, OverflowError):
        return defecto


def _pos(valor):
    """1 POR, 2 DEF, 3 MED, 4 DEL; si no, None."""
    numero = _int(valor)
    return numero if numero in POSICIONES else None


# ============================================================
# 1. LA TASA ENCOGIDA
# ============================================================

def medias_por_posicion(jugadores) -> dict:
    """
    `{posicion: puntos / partidos}` de los que han jugado al menos un
    partido, con `jugadores` una lista (o dict) de fichas con
    `position`, `points` y `played`. La posicion sin nadie, la de
    respaldo (`MEDIA_DE_LA_POSICION`). Nunca lanza.
    """

    sumas = {p: [0.0, 0.0] for p in POSICIONES}

    try:
        if isinstance(jugadores, dict):
            jugadores = list(jugadores.values())
        for ficha in jugadores or []:
            if not isinstance(ficha, dict):
                continue
            pos = _pos(ficha.get("position"))
            puntos = _num(ficha.get("points"))
            partidos = _num(ficha.get("played"))
            if pos is None or puntos is None or partidos is None or partidos < 1:
                continue
            sumas[pos][0] += puntos
            sumas[pos][1] += partidos
    except Exception:                               # noqa: BLE001
        pass

    return {
        p: (s[0] / s[1] if s[1] > 0 else MEDIA_DE_LA_POSICION[p])
        for p, s in sumas.items()
    }


def tasa_encogida(puntos, partidos, media, k=K_PREVIO):
    """
    (puntos + k·media) / (partidos + k). Con 0 partidos, la media. Sin
    media, la tasa cruda (None sin partidos). Nunca lanza.
    """

    try:
        p = _num(puntos, 0.0) or 0.0
        n = max(_num(partidos, 0.0) or 0.0, 0.0)
        peso = max(_num(k, float(K_PREVIO)), 0.0)
        m = _num(media)
        if m is None:
            return p / n if n > 0 else None
        if n + peso <= 0:
            return m
        return (p + peso * m) / (n + peso)
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 2. LA CURVA DE «JUEGA»
# ============================================================

def p_juega(ff, curva=None):
    """
    La probabilidad de jugar con un `ff` % de titularidad, por la curva
    (`CURVA_DE_JUEGA` si no llega otra): la recta entre los dos puntos
    que lo abrazan; por debajo del primero, el primero; por encima del
    ultimo, el ultimo. El % se lleva a 0-100. Sin dato (None o basura),
    None: no se inventa.
    """

    try:
        valor = _num(ff)
        if valor is None:
            return None
        puntos = _la_curva(curva)
        if not puntos:
            return None
        valor = min(max(valor, 0.0), 100.0)
        if valor <= puntos[0][0]:
            return puntos[0][1]
        for (x0, y0), (x1, y1) in zip(puntos, puntos[1:]):
            if x0 <= valor <= x1:
                if x1 == x0:
                    return y1
                return y0 + (y1 - y0) * (valor - x0) / (x1 - x0)
        return puntos[-1][1]
    except Exception:                               # noqa: BLE001
        return None


def _la_curva(curva):
    """La curva limpia: puntos (x, y) con numeros, ordenados por x, con
    y entre 0 y 1. La de serie si no llega otra; si llega rota (sin un
    solo punto valido), la de serie tambien."""

    fuente = CURVA_DE_JUEGA if curva is None else curva
    try:
        puntos = []
        for par in fuente or ():
            try:
                x, y = _num(par[0]), _num(par[1])
            except (TypeError, IndexError, KeyError):
                continue
            if x is None or y is None:
                continue
            puntos.append((x, min(max(y, 0.0), 1.0)))
        puntos.sort()
        if puntos:
            return puntos
    except Exception:                               # noqa: BLE001
        pass
    return list(CURVA_DE_JUEGA)


# ============================================================
# 3. SIN DATO DE FF (la regla de EL_QUE_SE_QUEDA_SIN_DATO)
# ============================================================

def la_titularidad(ff, *, ultimo_del_dia=None, confirmada_de_la_jornada=False,
                   tenia_ficha=False) -> tuple:
    """
    `(% de FF que vale, de donde sale)`:

        (ff, "FF")                          con dato
        (0.0, "FUERA_DE_LA_CONFIRMADA")     sin dato, la pagina de su
                                            equipo es la confirmada de
                                            la jornada y tenia ficha
        (None, "SIN_DATO")                  sin dato con la confirmada
                                            y sin ficha anterior
        (ultimo, "EL_ULTIMO_DATO_DEL_DIA")  sin dato, sin la confirmada
                                            y con un dato de hoy
        (None, "SIN_DATO")                  nada de lo anterior

    Los nombres son los de `el_que_se_queda_sin_dato`. Nunca lanza.
    """

    try:
        from src.analysis.el_que_se_queda_sin_dato import (
            METODO_FUERA,
            METODO_ULTIMO,
        )
    except Exception:                               # noqa: BLE001
        METODO_FUERA, METODO_ULTIMO = "FUERA_DE_LA_CONFIRMADA", "EL_ULTIMO_DATO_DEL_DIA"

    try:
        valor = _num(ff)
        if valor is not None:
            return valor, "FF"
        if confirmada_de_la_jornada:
            # Con la confirmada, no estar es un dato; nunca el ultimo.
            if tenia_ficha:
                return 0.0, METODO_FUERA
            return None, "SIN_DATO"
        ultimo = _num(ultimo_del_dia)
        if ultimo is not None:
            return ultimo, METODO_ULTIMO
    except Exception:                               # noqa: BLE001
        pass
    return None, "SIN_DATO"


# ============================================================
# 4. EL RIVAL Y SI JUEGA
# ============================================================

def los_top4(jugadores, top=TOP) -> frozenset:
    """
    Los `top` equipos con mas valor de plantilla (la suma de los 15
    precios mas altos, `el_calendario_de_puntos.valor_de_plantilla`).
    A igual valor, el id menor. Nunca lanza: con basura, vacio.
    """

    try:
        from src.analysis.el_calendario_de_puntos import valor_de_plantilla

        cuantos = max(_int(top, TOP) or 0, 0)
        valores = valor_de_plantilla(jugadores)
        orden = sorted(valores.items(), key=lambda kv: (-kv[1], kv[0]))
        return frozenset(equipo for equipo, _ in orden[:cuantos])
    except Exception:                               # noqa: BLE001
        return frozenset()


def factor_del_rival(rival, top4, rival_top4=RIVAL_TOP4, rival_resto=RIVAL_RESTO) -> float:
    """RIVAL_TOP4 contra uno del top-4, RIVAL_RESTO contra el resto;
    1,0 si no se sabe el rival o quien es top-4. Nunca lanza."""

    try:
        equipo = _int(rival)
        if equipo is None or not top4:
            return 1.0
        duros = {_int(t) for t in top4}
        duro, resto = _num(rival_top4, RIVAL_TOP4), _num(rival_resto, RIVAL_RESTO)
        return duro if equipo in duros else resto
    except Exception:                               # noqa: BLE001
        return 1.0


def factor_de_la_ronda(rivales, top4, rival_top4=RIVAL_TOP4, rival_resto=RIVAL_RESTO) -> float:
    """
    Lo que pesa la ronda (o la parte) para su equipo:

        None        no se sabe si juega ni contra quien: 1,0
        []          su equipo NO juega en esa ronda o parte: 0,0
        [r]         un partido: el factor de su rival
        [r1, r2]    dos partidos: la suma

    Un rival None dentro de la lista es un partido contra no se sabe
    quien: 1,0. Nunca lanza: con basura, 1,0.
    """

    try:
        if rivales is None or isinstance(rivales, (str, bytes, dict)):
            return 1.0
        lista = list(rivales)
        return sum(factor_del_rival(r, top4, rival_top4, rival_resto) for r in lista)
    except Exception:                               # noqa: BLE001
        return 1.0


def los_rivales(equipo, ronda, ids):
    """
    Los rivales de `equipo` en `ronda` (una ronda de
    `el_calendario_de_puntos.las_rondas`, con sus `matches`), con el
    mapa de nombres a ids `ids` (`el_calendario_de_puntos.los_ids`):

        [rival, ...]    los partidos de su equipo en esa ronda (un
                        rival que no casa va como None: partido contra
                        no se sabe quien)
        []              su equipo no juega en esa ronda
        None            no se sabe (sin equipo, sin ronda o sin mapa)

    Lo que `factor_de_la_ronda` espera. Pura, nunca lanza.
    """

    try:
        suyo = _int(equipo)
        if suyo is None or not isinstance(ronda, dict) or not isinstance(ids, dict) or not ids:
            return None
        from src.analysis.el_calendario_de_puntos import _id_de

        rivales = []
        for partido in ronda.get("matches") or []:
            if not isinstance(partido, dict):
                continue
            casa = _id_de(partido.get("home"), ids)
            fuera = _id_de(partido.get("away"), ids)
            if casa is not None and casa == suyo:
                rivales.append(fuera)
            elif fuera is not None and fuera == suyo:
                rivales.append(casa)
        return rivales
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 5. EL xP
# ============================================================

def _de_su_linea(valor, pos):
    """Si `valor` es un `{posicion: x}`, el de su linea; si no, el mismo."""
    if isinstance(valor, dict):
        return valor.get(pos)
    return valor


def xp(*, puntos, partidos, posicion, ff, rivales=None, top4=None, medias=None,
       nivel=None, curva=None, rival_top4=RIVAL_TOP4, rival_resto=RIVAL_RESTO,
       suplente_en_la_confirmada=False, con_la_confirmada=False) -> dict:
    """
    El xP de un jugador en UNA ronda (o parte), con su desglose:

        {"xp", "tasa", "p_juega", "factor", "nivel", "motivo"}

    `xp` es None cuando no se sabe (sin dato de FF o sin posicion); 0
    cuando su equipo no juega esa ronda (`rivales` = []). `ff` es el %
    de FF ya resuelto (`la_titularidad`). `medias` las de su foto
    (`medias_por_posicion`); `nivel` un numero (`NIVEL` si no llega o
    no es un numero); `curva` una curva o un `{posicion: curva}`.

    `con_la_confirmada` es SOLO para el once que se escribe: con la
    marca `suplente_en_la_confirmada` y un 0 %, P(juega) = 0.

    Pura, nunca lanza.
    """

    salida = {"xp": None, "tasa": None, "p_juega": None, "factor": None,
              "nivel": None, "motivo": None}

    try:
        pos = _pos(posicion)
        if pos is None:
            return {**salida, "motivo": "SIN_POSICION"}

        valor_ff = _num(ff)
        if valor_ff is None:
            return {**salida, "motivo": "SIN_DATO"}

        medias = medias if isinstance(medias, dict) else MEDIA_DE_LA_POSICION
        media = _num(medias.get(pos), MEDIA_DE_LA_POSICION.get(pos))
        tasa = tasa_encogida(puntos, partidos, media)
        if tasa is None:
            return {**salida, "motivo": "SIN_TASA"}

        if con_la_confirmada and suplente_en_la_confirmada and valor_ff <= 0:
            prob = 0.0
        else:
            prob = p_juega(valor_ff, _de_su_linea(curva, pos))
        if prob is None:
            return {**salida, "tasa": tasa, "motivo": "SIN_CURVA"}

        factor = factor_de_la_ronda(rivales, top4, rival_top4, rival_resto)

        # Un numero: sin nivel por linea (un `{posicion: x}` no vale).
        el_nivel = _num(nivel, NIVEL)

        valor = tasa * prob * factor * el_nivel
        motivo = "NO_JUEGA_LA_RONDA" if factor == 0 else "OK"

        return {"xp": valor, "tasa": tasa, "p_juega": prob, "factor": factor,
                "nivel": el_nivel, "motivo": motivo}

    except Exception:                               # noqa: BLE001
        return {**salida, "motivo": "ERROR"}


def contexto(jugadores, top=TOP) -> dict:
    """Lo que no depende del jugador, una vez por vuelta: las medias por
    posicion y el top-4 de la foto (`todaLaLiga.players`). Nunca lanza."""

    return {"medias": medias_por_posicion(jugadores), "top4": los_top4(jugadores, top)}


def xp_jugador(ctx, ficha, ff, rivales=None, **opciones):
    """
    El numero solo (o None), para una `ficha` con `points`, `played` y
    `position` y el contexto de `contexto`. Nunca lanza.
    """

    try:
        ctx = ctx if isinstance(ctx, dict) else {}
        ficha = ficha if isinstance(ficha, dict) else {}
        return xp(
            puntos=ficha.get("points"), partidos=ficha.get("played"),
            posicion=ficha.get("position"), ff=ff, rivales=rivales,
            top4=ctx.get("top4"), medias=ctx.get("medias"), **opciones,
        )["xp"]
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 6. LA MEDIDA (la usa `scripts/calibrar_xp.py`; puras)
# ============================================================

# Los tramos de FF con los que se mide la curva, por su techo. El 0 va
# solo: es un dato distinto (no convocado, lesionado, suplente seguro).
TRAMOS_DE_FF = ((0, 0), (1, 20), (21, 40), (41, 60), (61, 79), (80, 89), (90, 100))


def _tramo(valor, tramos):
    """El indice del tramo de `valor` (0-100): el primero cuyo techo lo
    cubre; 0 solo va al tramo del 0. None fuera de 0-100."""
    if valor is None or valor < 0 or valor > 100:
        return None
    for indice, (_bajo, techo) in enumerate(tramos):
        if valor <= techo and (valor > 0 or techo <= 0):
            return indice
    return None


def medir_curva(casos, tramos=TRAMOS_DE_FF, minimo=1) -> tuple:
    """
    La curva de «juega» con `casos` = `[(ff, jugo)]` (jugo 0/1 o
    True/False): por tramo, la proporcion que jugo; monotona creciente
    con la regresion isotonica (se juntan los tramos que se cruzan,
    pesados por su n); cada punto en el % medio de FF del tramo. Un
    tramo con menos de `minimo` casos no cuenta. Sin casos, ().
    Nunca lanza.
    """

    try:
        por_tramo = {}
        for ff, jugo in casos or []:
            valor = _num(ff)
            indice = _tramo(valor, tramos)
            if indice is None:
                continue
            bloque = por_tramo.setdefault(indice, [0.0, 0.0, 0])
            bloque[0] += valor
            bloque[1] += 1.0 if jugo else 0.0
            bloque[2] += 1
        minimo = max(_int(minimo, 1) or 1, 1)
        bloques = [list(por_tramo[i]) for i in sorted(por_tramo) if por_tramo[i][2] >= minimo]
        # Isotonica: juntar el bloque con el anterior mientras baje.
        pila = []
        for bloque in bloques:
            pila.append(bloque)
            while len(pila) > 1 and pila[-2][1] / pila[-2][2] > pila[-1][1] / pila[-1][2]:
                ultimo = pila.pop()
                for i in range(3):
                    pila[-1][i] += ultimo[i]
        return tuple((round(s / n, 2), round(j / n, 4)) for s, j, n in pila)
    except Exception:                               # noqa: BLE001
        return ()


def medir_rival(casos, previo=None, peso=0) -> tuple:
    """
    `(RIVAL_TOP4, RIVAL_RESTO)` con `casos` = `[(xp_sin_rival, real,
    contra_top4)]` o `[(xp_sin_rival, real, contra_top4, partido)]`: el
    cociente real / esperado contra el top-4 y contra el resto, cada uno
    dividido por el de todos (la media pesada queda en 1).

    Con `previo` = (top4, resto) y `peso` > 0, se encoge hacia el previo
    con el peso de `peso` partidos: w = m / (m + peso), con m los
    partidos distintos contra el top-4 (el cuarto campo; sin el, los
    casos). Sin casos de un lado, el previo (o (1,0, 1,0)). Nunca lanza.
    """

    neutro = (1.0, 1.0)
    try:
        if previo is not None:
            neutro = (float(previo[0]), float(previo[1]))
    except Exception:                               # noqa: BLE001
        neutro = (1.0, 1.0)

    try:
        suma = {True: [0.0, 0.0], False: [0.0, 0.0]}
        partidos_duros, casos_duros = set(), 0
        for caso in casos or []:
            esperado, real, duro = caso[0], caso[1], bool(caso[2])
            e, r = _num(esperado), _num(real)
            if e is None or r is None:
                continue
            suma[duro][0] += r
            suma[duro][1] += e
            if duro:
                casos_duros += 1
                if len(caso) > 3:
                    partidos_duros.add(caso[3])
        total_r = suma[True][0] + suma[False][0]
        total_e = suma[True][1] + suma[False][1]
        if suma[True][1] <= 0 or suma[False][1] <= 0 or total_e <= 0 or total_r <= 0:
            return neutro
        global_ = total_r / total_e
        duro = (suma[True][0] / suma[True][1]) / global_
        resto = (suma[False][0] / suma[False][1]) / global_
        peso = max(_num(peso, 0.0) or 0.0, 0.0)
        if previo is not None and peso > 0:
            m = len(partidos_duros) if partidos_duros else casos_duros
            w = m / (m + peso)
            duro = w * duro + (1 - w) * neutro[0]
            resto = w * resto + (1 - w) * neutro[1]
        return round(duro, 4), round(resto, 4)
    except Exception:                               # noqa: BLE001
        return neutro


def medir_nivel(casos) -> float:
    """
    El NIVEL: suma real / suma xP sin nivel, con `casos` =
    `[(xp_sin_nivel, real)]`. Sin casos (o con sumas no positivas), 1,0.
    Nunca lanza.
    """

    try:
        suma_r = suma_e = 0.0
        for caso in casos or []:
            e, r = _num(caso[0]), _num(caso[1])
            if e is None or r is None:
                continue
            suma_e += e
            suma_r += r
        if suma_e <= 0 or suma_r <= 0:
            return 1.0
        return round(suma_r / suma_e, 4)
    except Exception:                               # noqa: BLE001
        return 1.0


def metricas(pred, real, grupos=None) -> dict:
    """
    Lo que se le pide a un xP, con `pred` y `real` alineados y `grupos`
    (la clave dentro de la que se comparan parejas: ronda y posicion):

        n       casos (con prediccion y real)
        nivel   suma pred / suma real (1,0 = el 100 %)
        mae     error absoluto medio, en puntos
        pares   parejas del mismo grupo bien ordenadas (sin contar las
                que empatan en lo real o en lo predicho)
        r       Pearson

    None donde no se puede. Nunca lanza.
    """

    salida = {"n": 0, "nivel": None, "mae": None, "pares": None, "r": None}

    try:
        filas = []
        pred = list(pred or [])
        real = list(real or [])
        grupos = list(grupos) if grupos is not None else [None] * len(pred)
        for p, y, g in zip(pred, real, grupos):
            p, y = _num(p), _num(y)
            if p is None or y is None:
                continue
            filas.append((p, y, g))
        n = len(filas)
        if not n:
            return salida
        suma_p = sum(f[0] for f in filas)
        suma_y = sum(f[1] for f in filas)
        mae = sum(abs(f[0] - f[1]) for f in filas) / n

        por_grupo = {}
        for p, y, g in filas:
            por_grupo.setdefault(g, []).append((p, y))
        bien = total = 0
        for xs in por_grupo.values():
            for i in range(len(xs)):
                for j in range(i + 1, len(xs)):
                    (p1, y1), (p2, y2) = xs[i], xs[j]
                    if y1 == y2 or p1 == p2:
                        continue
                    total += 1
                    bien += (p1 > p2) == (y1 > y2)

        mp, my = suma_p / n, suma_y / n
        sp = math.sqrt(sum((f[0] - mp) ** 2 for f in filas))
        sy = math.sqrt(sum((f[1] - my) ** 2 for f in filas))
        r = (sum((f[0] - mp) * (f[1] - my) for f in filas) / (sp * sy)) if sp and sy else None

        return {
            "n": n,
            "nivel": (suma_p / suma_y) if suma_y else None,
            "mae": mae,
            "pares": (bien / total) if total else None,
            "r": r,
        }
    except Exception:                               # noqa: BLE001
        return salida
