"""
EL ONCE NO SE TOCA EN JUEGO (21/11/2026)

LO QUE PASO (laboratorio del sab 21/11)

    La vuelta de las 07:15 del sabado 21/11 (#3098), con la J13 en juego
    (vie 20/11 21:00 - lun 23/11 21:00), hizo SAVE_LINEUP «para la
    Jornada 14»: el Lineup Monitor vio a Remiro (recien ganado) mejor
    que Gulacsi y guardo el once. Biwenger lo aplico a la J13, la que se
    estaba jugando: Remiro entro por Gulacsi. Esta vez no costo puntos
    (ninguno de los dos habia jugado), pero la regla de la casa es «el
    once no se cambia empezada la ronda».

    Por que paso: el calendario (`calendar_state`) desbloquea el trabajo
    de la J+1 dos horas despues del primer partido, y desde ahi la fase
    es la de la J14 (NORMAL, nada bloqueado). Para el mercado eso esta
    bien; para el once no, porque el once que se guarda a mitad de ronda
    vale para los partidos que quedan de ESA ronda. El orquestador solo
    miraba `operations_locked` y el ejecutor, que haya 11 alineables.
    La rotacion, la mejora y el parte ya miraban `jornada_en_curso`; el
    monitor viejo no.

QUE HACE, ENCENDIDO

    1. EL PLAN (`decision_orchestrator`, CAMBIO RELEVANTE DEL XI): con
       una ronda en juego no se propone SAVE_LINEUP; la vuelta se la
       queda la siguiente accion.
    2. EL EJECUTOR (`autopilot_executor`, GUARDAR XI): defensa en
       profundidad. Si aun asi llega un SAVE_LINEUP con la ronda en
       juego, no se escribe: status ROUND_IN_PROGRESS, sin escritura
       (`write_performed: False`, nadie pierde su turno) y sin castigo.

    «En juego» es lo de siempre (`la_proxima_jornada.jornada_en_curso`):
    del primer partido de una ronda a 3 h despues del ultimo, rondas «a
    lo Biwenger» (los adelantados y aplazados son rondas aparte).
    Terminada la J13 (lun 23/11 ~24:00), el monitor guarda el once de la
    J14 como siempre.

QUE NO HACE

    Si el calendario no se puede leer o no tiene rondas, NO bloquea: el
    monitor sigue como antes (un once viejo antes de una jornada cuesta
    mas que el raro cambio a mitad de ronda). Es lo contrario de
    `jornada_en_curso`, que sin calendario dice «en curso» para no
    vender. No toca la rotacion, la mejora ni el parte (ya lo miraban),
    ni el mercado: solo el once del monitor viejo.

    Nace APAGADO: `ENV`.

LA VEDA DEL APLAZADO (03/12/2026, estudio de puntos perdidos J1-J14)

    La J8 sigue abierta hasta el Rayo-Athletic del mie 09/12 20:00, y
    nuestro once de la J8 lleva a Unai Lopez (Rayo, ya vendido): en las
    partes aplazadas de la J1 y la J6 los vendidos puntuaron con el once de
    la parte principal (Yeray 2, Manu Sanchez 3, Oriol Rey 3). Pero el
    21/11 un once guardado a mitad de la J13 se aplico a la J13, y la liga
    puso el 01/12 `rollingLockout`: si entre el final de la J15 y el
    aplazado Biwenger toma el aplazado como «la proxima ronda», un once
    guardado el martes podria cambiar el hueco de Unai por alguien que no
    juega ese partido.

    Con `ENV_VEDA`: el once NO se guarda si la proxima ronda que no ha
    empezado es un APLAZADO de una jornada anterior (una ronda partida
    -`aparte` o con menos de `PARTIDOS_DE_UNA_RONDA` partidos- cuya
    jornada es menor que la de la ultima ronda ENTERA ya terminada). Asi,
    del final de la J15 (lun ~24:00) al final del Rayo-Athletic (mie
    ~23:00) no se toca; despues, el once de la J16 se guarda como siempre
    (la J16 empieza el vie 11/12 21:00). Un ADELANTADO (la J23 del 02/12:
    jornada mayor que la ultima jugada) no veda: ahi si hay que poner el
    once. Sin calendario, no veda (como arriba). Nace APAGADA.

LA VEDA DE LA FASE (12/12/2026, LA FASE DE LA J23, `la_fase_de_la_jornada`)

    La J23 se jugo en parte el 02/12 y el resto es una fase aparte en
    febrero («Jornada 23 (aplazada)» en Biwenger, entre la J22 y la J24),
    puntuada con el once del 02/12. Su numero es MAYOR que el de la ultima
    jornada entera jugada (23 > 22), asi que la regla de arriba la tomaba
    por un adelantado y no vedaba. Con LA FASE DE LA J23 encendida
    (`la_fase_de_la_jornada.activa`), tambien veda si la proxima ronda es
    una FASE: la ventana de la mediana de una jornada cuya parte 1 (desde
    el 01/12, un adelantado) ya empezo (`fase` en
    `la_proxima_jornada.las_rondas`, y `ya_empezo_su_jornada`). Solo eso:
    un aplazado suelto de la jornada que acaba de jugarse (su parte 1 es
    la de la mediana) sigue como apagada, sin vedar, y un adelantado de
    verdad (su jornada aun no ha empezado) tampoco veda. La fase cuenta
    como jornada jugada igual que apagada. Lo que queda igual que con el
    aplazado de la J8: si la ronda siguiente empezase antes de acabar la
    fase (+3 h), el once de esa ronda no se podria guardar. Apagada, lo
    de siempre.
"""

import os
from datetime import datetime, timezone


ENV = "BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO"
ENCENDIDO = frozenset({"1", "true", "si", "sí", "yes", "on"})   # = el_paso_0.ENCENDIDO


def activo() -> bool:
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


ENV_VEDA = "BORDALAS_LA_VEDA_DEL_APLAZADO"
PARTIDOS_DE_UNA_RONDA = 5       # menos, o aparte: una ronda partida (como en la rotacion)


def la_veda_activa() -> bool:
    try:
        return str(os.environ.get(ENV_VEDA, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


def _es_fase(proxima, rondas, ahora) -> bool:
    """LA VEDA DE LA FASE (12/12/2026): con LA FASE DE LA J23 encendida,
    True si `proxima` es una fase (`fase` True en
    `la_proxima_jornada.las_rondas`: la ventana de la mediana de una
    jornada cuya parte 1, un adelantado desde el 01/12, ya empezo) y una
    ronda anterior de su jornada ya empezo
    (`la_fase_de_la_jornada.ya_empezo_su_jornada`). Un aplazado suelto no
    es una fase. Apagada o sin saberlo, False (lo de siempre). Nunca
    lanza."""
    try:
        from src.analysis.la_fase_de_la_jornada import activa, ya_empezo_su_jornada

        return bool(activa() and isinstance(proxima, dict) and proxima.get("fase") is True
                    and ya_empezo_su_jornada(proxima, rondas, ahora))
    except Exception:                               # noqa: BLE001
        return False


def en_veda(ahora=None, calendario=None):
    """
    El aplazado que veda el once ahora, como «J8 aplazada (09/12 20:00)»,
    o None si no hay veda o no se sabe. Veda: no hay ronda en juego y la
    proxima ronda que no ha empezado es partida y de una jornada MENOR que
    la de la ultima ronda entera ya terminada. No lee el interruptor (el
    de la veda). Con LA FASE DE LA J23 encendida, tambien la fase de una
    jornada ya empezada (`_es_fase`), y las rondas se miran a `ahora`.
    Nunca lanza.
    """

    try:
        from src.analysis.la_proxima_jornada import MARGEN_FINAL, las_rondas, _ahora

        ahora = _ahora(datetime.now(timezone.utc) if ahora is None else ahora)
        rondas = las_rondas(calendario, ahora)
        if not rondas:
            return None
        if any(r["inicio"] <= ahora <= r["fin"] + MARGEN_FINAL for r in rondas):
            return None

        def partida(r):
            return bool(r.get("aparte") or (int(r.get("partidos") or 0) < PARTIDOS_DE_UNA_RONDA))

        def entera(r):
            # LA FASE DE LA J23: el `aparte` de una fase lo pone su
            # interruptor; como jornada jugada cuenta igual que apagada.
            if r.get("fase") is True:
                return int(r.get("partidos") or 0) >= PARTIDOS_DE_UNA_RONDA
            return not partida(r)

        jugadas = [int(r["jornada"]) for r in rondas
                   if r["fin"] + MARGEN_FINAL < ahora and entera(r)
                   and r.get("jornada") is not None]
        futuras = sorted((r for r in rondas if r["inicio"] > ahora), key=lambda r: r["inicio"])
        if not jugadas or not futuras:
            return None
        proxima = futuras[0]
        if proxima.get("jornada") is None or not partida(proxima):
            return None
        if int(proxima["jornada"]) >= max(jugadas) and not _es_fase(proxima, rondas, ahora):
            return None
        return f"J{proxima['jornada']} aplazada ({proxima['inicio']:%d/%m %H:%M})"
    except Exception:                               # noqa: BLE001
        return None


def en_juego(ahora=None, calendario=None):
    """
    La ronda en juego ahora, como «J13 (20/11 21:00 - 23/11 21:00)», o
    None si no hay ninguna o no se sabe (calendario ilegible o sin
    rondas). No lee el interruptor. Nunca lanza.
    """

    try:
        from src.analysis.la_proxima_jornada import MARGEN_FINAL, las_rondas, _ahora

        ahora = _ahora(datetime.now(timezone.utc) if ahora is None else ahora)
        for r in las_rondas(calendario):
            if r["inicio"] <= ahora <= r["fin"] + MARGEN_FINAL:
                return (f"J{r['jornada']} ({r['inicio']:%d/%m %H:%M} - "
                        f"{r['fin']:%d/%m %H:%M})")
        return None
    except Exception:                               # noqa: BLE001
        return None


def por_que_no_se_guarda(ahora=None, calendario=None):
    """
    None si el once se puede guardar. Si no (interruptor encendido y una
    ronda en juego, o la veda del aplazado encendida y en veda), el
    motivo. Nunca lanza.
    """

    try:
        if activo():
            ronda = en_juego(ahora, calendario)
            if ronda:
                return (f"EL_ONCE_NO_SE_TOCA_EN_JUEGO: la {ronda} se esta jugando; "
                        "el once guardado ahora valdria para los partidos que quedan "
                        "de esa ronda. Se guarda al terminar.")
        # LA VEDA DEL APLAZADO (03/12/2026): con su interruptor.
        if la_veda_activa():
            aplazado = en_veda(ahora, calendario)
            if aplazado:
                return (f"LA_VEDA_DEL_APLAZADO: la proxima ronda es la {aplazado}, de "
                        "una jornada ya empezada; un once guardado ahora podria "
                        "cambiar los huecos que quedan por jugar en ella. Se guarda "
                        "cuando acabe.")
        return None
    except Exception:                               # noqa: BLE001
        return None
