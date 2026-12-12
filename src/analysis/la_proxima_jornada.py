"""
LA PROXIMA JORNADA: las rondas de Biwenger, no las jornadas de LaLiga
(12/10/2026).

POR QUE EXISTE

    Tres relojes de Pepe preguntaban lo mismo («¿cuánto falta para que
    se cierre el once?» y «¿hay jornada jugándose?») y los tres miraban
    la hora del PRIMER partido de cada jornada de LaLiga:

        `los_chollos.horas_a_la_jornada`        (chollos, ronda, mejora)
        `la_mejora_del_once.jornada_en_curso`   (mejora)

    Y el primer partido miente cuando se adelanta o se aplaza:

        J6  Real Sociedad-Celta      03/09 21:00   ADELANTADO
            los otros 8              15-17/09      el grueso
            Levante-Athletic         21/10 20:00   APLAZADO (cambio del
                                                   17/09, calendar_changes)

    Con `first_kickoff` = 03/09, la «jornada 6 en curso» duró de 03/09
    21:00 a 04/09 00:00 y el arranque del 15/09 no lo vio nadie: el
    16/09 se podía vender a un titular con el partido por jugar, y la
    ronda contaba las horas hasta la J7. Y el aplazado del 21/10 cae
    entre la J9 y la J10: Biwenger ya hizo del último aplazado de la J6
    una ronda aparte (round 5125, `src/analysis/marcador.py:258-266`),
    con su propio cierre. Si ese día estamos en rojo, los nuestros del
    Levante y del Athletic hacen 0.

LA REGLA

    1. Por jornada de LaLiga, la VENTANA PRINCIPAL son los partidos a
       `VENTANA` (3 días) o menos de la mediana de sus horas (la de
       abajo si son pares: siempre es la hora de un partido de verdad).
    2. Lo que cae fuera (adelantado o aplazado) es OTRA RONDA. Los de
       fuera que se juegan juntos (a `VENTANA` o menos del primero del
       grupo) van en la misma, como el round 5125.
    3. Cada ronda empieza en su primer partido (el cierre del once) y
       acaba en su último partido. Las rondas de jornadas distintas NO
       se juntan aunque se pisen: cada una trae su cierre.
    4. `horas_al_proximo_cierre`: horas hasta el inicio de la próxima
       ronda que no ha empezado. None si no se sabe.
    5. `jornada_en_curso`: True entre el inicio de una ronda y 3 h
       (`MARGEN_FINAL`) después de su último partido. Si algo falla, o
       el calendario no trae ninguna ronda, True: sin saberlo, no se
       vende.

LA FASE DE LA J23 (12/12/2026, `la_fase_de_la_jornada`, nace APAGADA)

    Con `rollingLockout` (desde el 01/12) Biwenger parte la jornada por
    orden de juego: la J23 son la «Jornada 23» del 02/12 (dos partidos,
    parte 1) y la «Jornada 23 (aplazada)» de febrero (ocho, parte 2), y la
    parte 2 se puntua con el once de la parte 1 (medido con la J8). Con
    el interruptor, si la primera parte de una jornada empieza el 01/12 o
    despues, no es la ventana de la mediana (un adelantado) y YA ha
    empezado (`las_rondas(..., ahora)`), esa ventana tambien va aparte
    (con `fase` True): es una fase. Antes del primer partido de la parte
    1, nada cambia: el once que se guarde aun vale para toda la jornada.
    La parte 1 queda como estaba. Las horas (4) y el «en curso» (5) no
    cambian.

QUE NO HACE

    No decide nada: da horas y un sí/no a quien vende o puja. No pide
    nada a Biwenger: lee `data/calendar/laliga_calendar.json` (el mismo
    que `los_chollos.CALENDARIO`), o el `ruta` o el dict que se le pase
    (los tests no tocan el de producción). Nunca lanza.
"""

from __future__ import annotations

import json

from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).parents[2]
CALENDARIO = RAIZ / "data" / "calendar" / "laliga_calendar.json"   # = los_chollos.CALENDARIO

# La ventana principal de una jornada: a 3 días o menos de su mediana.
# Una jornada normal va de viernes 21:00 a lunes 21:00 (J8: 09-12/10,
# J9: 16-19/10): de la mediana a cada punta hay menos de 2 días. El
# adelantado de la J6 estaba a 13 días del grueso y el aplazado a 35.
VENTANA = timedelta(days=3)

# La jornada sigue «en curso» hasta 3 h después del último partido (lo
# que ya usaba `la_mejora_del_once.jornada_en_curso`): 90 min, descanso
# y el añadido, con margen.
MARGEN_FINAL = timedelta(hours=3)


def _hora(valor) -> datetime | None:
    """ISO a datetime con zona. Sin zona, la de Madrid (las del calendario
    son de LaLiga); si no hay tabla de zonas, UTC."""
    if not valor:
        return None
    try:
        t = datetime.fromisoformat(str(valor))
    except (TypeError, ValueError):
        return None
    if t.tzinfo is None:
        try:
            from zoneinfo import ZoneInfo

            t = t.replace(tzinfo=ZoneInfo("Europe/Madrid"))
        except Exception:                           # noqa: BLE001
            t = t.replace(tzinfo=timezone.utc)
    return t


def _ahora(ahora: datetime) -> datetime:
    """`ahora` sin zona se toma como UTC (los `correr` usan UTC)."""
    if ahora.tzinfo is None:
        return ahora.replace(tzinfo=timezone.utc)
    return ahora


def _leer(calendario) -> dict:
    """El calendario: un dict ya leído, o la ruta del fichero (por
    defecto `CALENDARIO`). Lanza si no se puede leer."""
    if isinstance(calendario, dict):
        return calendario
    return json.loads(Path(CALENDARIO if calendario is None else calendario).read_text())


def _horas_por_jornada(d: dict) -> dict:
    """{jornada: [hora de cada partido]}. Sin partidos, el `first_kickoff`."""
    por_jornada: dict = {}
    for j in d.get("matchdays") or []:
        if not isinstance(j, dict):
            continue
        horas = [_hora(m.get("kickoff")) for m in j.get("matches") or []
                 if isinstance(m, dict)]
        horas = [h for h in horas if h is not None]
        if not horas and _hora(j.get("first_kickoff")):
            horas = [_hora(j.get("first_kickoff"))]
        if horas:
            por_jornada.setdefault(j.get("matchday"), []).extend(horas)
    if not por_jornada:
        # Sin `matchdays`, la lista suelta de partidos.
        for m in d.get("matches") or []:
            if isinstance(m, dict) and _hora(m.get("kickoff")):
                por_jornada.setdefault(m.get("matchday"), []).append(_hora(m.get("kickoff")))
    return por_jornada


def _ronda(jornada, horas: list, aparte: bool) -> dict:
    return {"jornada": jornada, "inicio": horas[0], "fin": horas[-1],
            "partidos": len(horas), "aparte": aparte}


def _la_fase() -> bool:
    """LA FASE DE LA J23 (12/12/2026, `la_fase_de_la_jornada`): si esta
    encendida. Sin poder saberlo, apagada (lo de siempre). Nunca lanza."""
    try:
        from src.analysis.la_fase_de_la_jornada import activa

        return bool(activa())
    except Exception:                               # noqa: BLE001
        return False


def _con_la_fase(suyas: list, ahora) -> list:
    """
    LA FASE DE LA J23 (12/12/2026). Las rondas de UNA jornada con
    `rollingLockout`: si la parte que fija el once (la primera) YA empezo
    a `ahora` (`la_fase_de_la_jornada.la_parte_que_ya_fijo_el_once`) y no
    es la ventana de la mediana, esa ventana tambien va aparte y lleva
    `fase` True: es una fase que se puntua con el once de la parte 1.
    Antes de que empiece la parte 1, tal cual: el once que se guarde aun
    es el de toda la jornada. La parte 1 se queda como estaba. Si no
    aplica, tal cual. Nunca lanza.
    """
    try:
        from src.analysis.la_fase_de_la_jornada import la_parte_que_ya_fijo_el_once

        primera = la_parte_que_ya_fijo_el_once([r["inicio"] for r in suyas], ahora)
        if primera is None or not suyas[primera].get("aparte"):
            return suyas
        return [r if r.get("aparte") else {**r, "aparte": True, "fase": True} for r in suyas]
    except Exception:                               # noqa: BLE001
        return suyas


def _las_rondas(calendario, ahora=None) -> list:
    """Como `las_rondas`, pero lanza si el calendario no se puede leer."""
    fase = _la_fase()
    if fase:
        # LA FASE DE LA J23: la fase va aparte solo si la parte 1 de su
        # jornada ya empezo a esta hora (sin ella, la del reloj).
        momento = datetime.now(timezone.utc) if ahora is None else ahora
    rondas = []
    for jornada, horas in _horas_por_jornada(_leer(calendario)).items():
        desde = len(rondas)
        horas = sorted(horas)
        mediana = horas[(len(horas) - 1) // 2]
        dentro = [h for h in horas if abs(h - mediana) <= VENTANA]
        fuera = [h for h in horas if abs(h - mediana) > VENTANA]
        rondas.append(_ronda(jornada, dentro, False))
        grupo: list = []
        for h in fuera:
            if grupo and h - grupo[0] > VENTANA:
                rondas.append(_ronda(jornada, grupo, True))
                grupo = []
            grupo.append(h)
        if grupo:
            rondas.append(_ronda(jornada, grupo, True))
        if fase:
            # LA FASE DE LA J23: con `rollingLockout`, la primera parte de
            # la jornada fija el once y lo que viene despues es fase aparte.
            rondas[desde:] = _con_la_fase(rondas[desde:], momento)
    return sorted(rondas, key=lambda r: (r["inicio"], r["fin"]))


def las_rondas(calendario=None, ahora=None) -> list:
    """
    Las rondas «a lo Biwenger» del calendario, por hora de inicio:

        [{jornada, inicio, fin, partidos, aparte}]

    `inicio` es el primer partido (el cierre del once), `fin` el último;
    `aparte` dice que son partidos fuera de la ventana de su jornada
    (adelantados o aplazados). `calendario` es un dict ya leído o una
    ruta (por defecto la de producción). [] si no se puede leer.

    `ahora` solo cuenta con LA FASE DE LA J23 encendida: la hora a la que
    se mira si la parte 1 de una jornada ya empezo (sin ella, la del
    reloj). Entonces la fase lleva ademas `fase` True. Apagada, se
    ignora: lo de siempre.
    """
    try:
        return _las_rondas(calendario, ahora)
    except Exception:                               # noqa: BLE001
        return []


def los_equipos_de(ronda, calendario=None) -> list | None:
    """
    Los equipos que juegan una ronda (una de `las_rondas`): local y
    visitante de cada partido de su jornada que cae entre su `inicio`
    y su `fin`, con el nombre que trae el calendario («Levante UD»,
    «Athletic Club»). Ordenados y sin repetir.

    None si no se sabe: calendario ilegible, ningun partido en la
    ronda (la jornada sin partidos, solo con `first_kickoff`) o algun
    partido de la ronda sin los dos nombres. Quien pregunta para
    frenar algo tiene que frenarlo entero con None: una lista a
    medias diria que no juega quien si juega. Nunca lanza.
    """
    try:
        ronda = ronda if isinstance(ronda, dict) else {}
        inicio, fin = ronda.get("inicio"), ronda.get("fin")
        if inicio is None or fin is None:
            return None
        d = _leer(calendario)
        partidos = []
        for j in d.get("matchdays") or []:
            if isinstance(j, dict) and j.get("matchday") == ronda.get("jornada"):
                partidos += [m for m in j.get("matches") or [] if isinstance(m, dict)]
        if not partidos:
            # Sin `matchdays`, la lista suelta (como `_horas_por_jornada`).
            partidos = [m for m in d.get("matches") or []
                        if isinstance(m, dict) and m.get("matchday") == ronda.get("jornada")]
        equipos, vistos = set(), 0
        for m in partidos:
            hora = _hora(m.get("kickoff"))
            if hora is None or not inicio <= hora <= fin:
                continue
            vistos += 1
            casa, fuera = str(m.get("home") or "").strip(), str(m.get("away") or "").strip()
            if not casa or not fuera:
                return None
            equipos |= {casa, fuera}
        # Uno por partido de la ronda, o no se sabe.
        if not vistos or vistos != ronda.get("partidos"):
            return None
        return sorted(equipos)
    except Exception:                               # noqa: BLE001
        return None


def horas_al_proximo_cierre(ahora: datetime, ruta=None):
    """Horas desde `ahora` hasta el inicio de la próxima ronda que no ha
    empezado (aplazados y adelantados incluidos). None si no se sabe."""
    try:
        ahora = _ahora(ahora)
        futuros = [r["inicio"] for r in _las_rondas(ruta) if r["inicio"] > ahora]
        if not futuros:
            return None
        return (min(futuros) - ahora).total_seconds() / 3600
    except Exception:                               # noqa: BLE001
        return None


def jornada_en_curso(ahora: datetime, ruta=None) -> bool:
    """True entre el inicio de una ronda y 3 h después de su último
    partido. Si algo falla o no hay ninguna ronda, True: no se vende."""
    try:
        ahora = _ahora(ahora)
        rondas = _las_rondas(ruta)
        if not rondas:
            return True
        return any(r["inicio"] <= ahora <= r["fin"] + MARGEN_FINAL for r in rondas)
    except Exception:                               # noqa: BLE001
        return True
