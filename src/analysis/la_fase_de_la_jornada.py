"""
LA FASE DE LA J23 (12/12/2026, V3.1, hito 13 del plan del gestor)

LO QUE PASA

    La J23 se jugo en parte el mie 02/12 (Real Sociedad-Real Madrid y
    Barça-Atletico, dos partidos adelantados) y los otros ocho se juegan
    en febrero (dom 07/02/2027, provisional). La liga juega con
    `rollingLockout` desde el 01/12 (Pollo17). La API publica de rondas
    de Biwenger (leida el 12/12) lo cuenta asi:

        4921  «Jornada 23»             parte 1  2 partidos  02/12  finished
        5203  «Jornada 23 (aplazada)»  parte 2  8 partidos  07/02  pending
        orden de las rondas: J22 (4920) -> 5203 -> J24 (4922)

    Igual que la J8:

        4906  «Jornada 8»              parte 1  9 partidos  09-12/10
        5202  «Jornada 8 (aplazada)»   parte 2  1 partido   09/12
        orden: J15 (4913) -> 5202 -> J16 (4914)

    Lo MEDIDO con la J8 (cerrada el jue 10/12 17:04): la parte 2 se
    puntuo con el once de la parte 1. Unai Lopez, vendido, seguia en el
    once de la J8 y sumo (44 -> 47); el once que se veia en Biwenger al
    empezar la fase (marcador 5202, el de la J15) no tenia a Unai. Ni -4
    ni 0: los vendidos puntuan y el once de la fase NO es el que haya
    guardado entonces. Y la fase tiene su control de caja al empezar
    (saldo - pujas >= 0 a su primer partido).

    Para la J23: nuestro once de la fase es el del 02/12
    (marcador['4921'].mi_once, 9 huecos sin jugar) y nada de lo que se
    guarde despues lo cambia. Lo que se guarde entre la J22 y la J24 es
    para la J24.

LO QUE HACIA MAL PEPE (calendario de produccion del 12/12)

    Las dos piezas que parten las jornadas en rondas
    (`la_proxima_jornada.las_rondas` y `el_calendario_de_puntos.las_rondas`)
    toman como PRINCIPAL la ventana de la mediana de cada jornada: en la
    J23, los ocho de febrero. Los dos del 02/12 quedan como «adelantada» y
    la parte 2 como una ronda entera. Con la J8 todo cuadraba (la mediana
    era la parte 1), pero con la J23 no:

        del final de la J22 al primer partido de la parte 2
                                  J8 (08/12)              J23 (05/02)
        plazo de la caja          J8 aplazada   bien      J23 07/02  bien
        once del cierre           J16           bien      J23        MAL
        veda del aplazado         veda          bien      nada       MAL
        ronda partida (la ronda)  si            bien      no         MAL
        motor viejo / tablero FF  J16           bien      J24        bien

    El cierre elegia su once y el xP de quedarse con los partidos del
    07/02, que no cambian por lo que se venda (se puntuan con el once del
    02/12), y la veda no frenaba el once en la semana antes de la fase.
    No a 0: `el_calendario_de_puntos` da a quien no juega una ronda su xP
    neutro (factor 1,0, nunca 0), asi que los del Barça, Madrid, Atletico
    y Real Sociedad no salian a 0 en la fase. El efecto es menor de lo que
    parece: el xP de cada uno cambia poco (con el status y el calendario
    de produccion del 12/12, el 03/02/2027, el defensa del Barça con mas
    puntos a una ronda y titularidad 100: 5,51 apagada, 5,39 encendida; el
    del Madrid, 5,78 y 5,51); lo que cambia de verdad es para que jornada
    se eligen el once y las ventas del cierre (la J24).

QUE HACE, ENCENDIDO (`BORDALAS_LA_FASE_DE_LA_J23`)

    1. LA PARTE QUE FIJA EL ONCE (`la_parte_que_ya_fijo_el_once`). En
       una jornada partida cuya PRIMERA parte empieza el 01/12/2026 o
       despues (`DESDE`, el `rollingLockout`), la primera parte fija el
       once de toda la jornada. Si esa primera parte es un adelantado (no
       es la ventana de la mediana) y YA HA EMPEZADO (su primer partido es
       `ahora` o antes), la ventana de la mediana deja de ser principal y
       va aparte: «Jornada N (aplazada)», una fase. Antes de ese primer
       partido, nada cambia: el once que se guarde entonces es el de toda
       la jornada y se elige como hoy (que once poner antes de un
       adelantado que fija la jornada entera es otra pieza). La regla vale
       para cualquier jornada partida asi desde el 01/12, no solo la J23;
       en el calendario de produccion del 12/12 solo la J23 lo esta. Si la
       primera parte es de antes (la J8, la J6 con `ignoreFirst`) o ya es
       la de la mediana, la regla de siempre. Lo aplican
       `la_proxima_jornada.las_rondas` (lee el interruptor aqui; mira a
       `ahora`, o al reloj) y `el_calendario_de_puntos.las_rondas` (con
       `fase=True` y su `ahora`, que le pasan el cierre, la mejora, el once
       que mira el calendario y el xP en sombra del gestor con
       `argumentos()`: ese modulo no lee el entorno).
    2. LA VEDA DE LA FASE (`ya_empezo_su_jornada`). La veda del aplazado
       tambien veda cuando la proxima ronda es una de esas fases (`fase`
       en `la_proxima_jornada.las_rondas`) y su parte 1 YA empezo (la J23
       del 02/12), aunque su numero sea mayor que el de la ultima jornada
       entera jugada (J23 > J22). Solo la fase: un aplazado suelto de la
       jornada que acaba de jugarse no veda (como apagada), ni un
       adelantado (su jornada aun no ha empezado).
    3. DE PASO, como con el aplazado de la J8: la fase es una ronda
       partida para todo el que lee `la_proxima_jornada`. La rotacion la
       toma por ronda parcial (no vende a un titular de sus 16 equipos
       hasta que acabe: es un coste aceptado, como con la J8, porque los
       vendidos puntuan igual en la fase y esa semana la rotacion pierde
       ocasiones) y su ventana se llama «J23-aparte» (si se enciende a
       mitad de esa ventana, su cupo empieza de nuevo; el tope de 2 por
       semana sigue), el parte no la cuenta como la primera ronda de un
       fichaje posterior (no puede estar en el once del 02/12) y la ronda,
       con «cualquier subida» encendida, solo compra con caja.

    El plazo de la caja no cambia: la proxima ronda de cualquier clase
    (`horas_al_proximo_cierre`) ya era el primer partido de la fase, y
    con el interruptor lo sigue siendo. El motor viejo y el tablero de FF
    siguen con el calendario de siempre (`matchday_calendar_engine`), que
    ya apuntaba a la J24.

QUE NO HACE

    No toca el reloj de la solvencia (`solvency_clock`, del motor viejo):
    no vio la fase de la J8 y tampoco ve la de la J23 (apunta a la J24).
    El plazo de la fase lo llevan el cierre, EL_RELOJ de la orden, la
    ronda y los chollos (y `la_caja_de_la_vuelta`, que ya la tenia por
    plazo). Tampoco decide que once poner ANTES de un adelantado que fija
    la jornada entera (el del 02/12 ya se jugo), ni cambia el once que el
    marcador apunta para la fase (el que se ve, no el del 02/12, como con
    la J8).

HACIA ATRAS (12/12/2026, repetido tras la revision)

    Con el calendario de produccion del 12/12, cada hora del 10/08/2026 al
    01/03/2027 (4.873 horas), encendida contra apagada, pieza a pieza
    (horas UTC):

        horizonte de 3 rondas de la mejora, del
        cierre y del xP en sombra (J21, J22, J23
        -> J21, J22, J24)                       17/01 16:00 - 07/02 15:00
        ronda objetivo del once que mira el
        calendario (J23 -> J24), el parte, la
        ronda partida y la rotacion (parcial,
        16 equipos, ventana «J23-aparte»)        31/01 16:00 - 07/02 15:00
        la veda                                  31/01 20:00 - 07/02 15:00
        plazo y once del cierre (su ventana)     05/02 00:00 - 07/02 15:00
        horas al cierre y «en curso»             nunca

    Lo del 17/01 es la J23 entrando en el horizonte de 3 rondas: con la
    fase ya fijada el 02/12, la J24 es la que cuenta (el cierre solo
    decide dentro de su ventana, asi que para el pesa desde el 05/02; la
    mejora, desde el 17/01). Hacia atras, ninguna: 0 puntos y 0 € de
    diferencia. Solo cambia la parte 2 de la J23 (la unica jornada partida
    desde el 01/12 con la primera parte fuera de la mediana). Nace
    APAGADO. Nunca lanza.
"""

from __future__ import annotations

import os

from datetime import datetime, timezone
from zoneinfo import ZoneInfo


ENV = "BORDALAS_LA_FASE_DE_LA_J23"                       # nace APAGADO
ENCENDIDO = frozenset({"1", "true", "si", "sí", "yes", "on"})   # = el_paso_0.ENCENDIDO

# El `rollingLockout` de la liga (Pollo17, 01/12/2026). Desde aqui, la
# primera parte de una jornada partida fija el once de toda la jornada.
DESDE = datetime(2026, 12, 1, tzinfo=ZoneInfo("Europe/Madrid"))


def activa() -> bool:
    """`BORDALAS_LA_FASE_DE_LA_J23`, leido al llamarse. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


def argumentos() -> dict:
    """Lo que se le pasa a `el_calendario_de_puntos` (`las_rondas`,
    `proximas_rondas`, `contexto`): `{"fase": True}` encendido, `{}`
    apagado (la llamada de siempre). Nunca lanza."""
    try:
        return {"fase": True} if activa() else {}
    except Exception:                               # noqa: BLE001
        return {}


def _con_zona(valor):
    """Una hora con zona, o None. Sin zona se toma UTC."""
    if not isinstance(valor, datetime):
        return None
    return valor if valor.tzinfo is not None else valor.replace(tzinfo=timezone.utc)


def la_parte_que_fija_el_once(inicios) -> int | None:
    """
    De las partes de UNA jornada (`inicios`: la hora del primer partido de
    cada una, en el orden que sea), el indice de la que fija el once con
    `rollingLockout`: la primera en jugarse, si empieza en `DESDE` o
    despues. None si no aplica (la primera es de antes, o solo hay una
    hora que no se lee) o con basura: entonces, la regla de siempre. No
    lee el interruptor. Pura, nunca lanza.
    """
    try:
        horas = [_con_zona(h) for h in (inicios or [])]
        if not horas or any(h is None for h in horas):
            return None
        primera = min(range(len(horas)), key=lambda i: horas[i])
        if horas[primera] < DESDE:
            return None
        return primera
    except Exception:                               # noqa: BLE001
        return None


def la_parte_que_ya_fijo_el_once(inicios, ahora) -> int | None:
    """
    Como `la_parte_que_fija_el_once`, pero solo si esa parte YA empezo a
    `ahora` (su primer partido es `ahora` o antes): desde ese momento el
    once de toda la jornada esta fijado y lo que queda de ella es una
    fase. Antes, None: el once que se guarde aun vale para la jornada
    entera y se elige como hoy (que once poner antes de un adelantado que
    fija la jornada es otra pieza). Sin `ahora` legible, None. No lee el
    interruptor. Pura, nunca lanza.
    """
    try:
        ahora = _con_zona(ahora)
        if ahora is None:
            return None
        inicios = list(inicios or [])
        primera = la_parte_que_fija_el_once(inicios)
        if primera is None or _con_zona(inicios[primera]) > ahora:
            return None
        return primera
    except Exception:                               # noqa: BLE001
        return None


def ya_empezo_su_jornada(proxima, rondas, ahora) -> bool:
    """
    True si alguna OTRA ronda de la misma jornada que `proxima` (rondas de
    `la_proxima_jornada.las_rondas`: `{jornada, inicio, ...}`) empezo
    antes que ella y ya ha empezado a `ahora`: `proxima` es una fase de una
    jornada en marcha (la J8 del 09/12, la J23 del 07/02), no un
    adelantado. False si no, o si no se sabe. No lee el interruptor. Pura,
    nunca lanza.
    """
    try:
        if not isinstance(proxima, dict) or proxima.get("jornada") is None:
            return False
        inicio, ahora = _con_zona(proxima.get("inicio")), _con_zona(ahora)
        if inicio is None or ahora is None:
            return False
        for r in rondas or []:
            if not isinstance(r, dict) or r is proxima:
                continue
            suya = _con_zona(r.get("inicio"))
            if (r.get("jornada") == proxima.get("jornada") and suya is not None
                    and suya < inicio and suya <= ahora):
                return True
        return False
    except Exception:                               # noqa: BLE001
        return False
