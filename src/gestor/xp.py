"""
EL xP DEL GESTOR (05/12/2026, hito 7 en sombra).

QUE ES

    Una envoltura del xP calibrado de la primera parte del hito 7
    (`src/analysis/el_xp_calibrado.py`): el xP de un jugador en cada una
    de las proximas `RONDAS` rondas PRINCIPALES (un aplazado se puntua con
    el once de su jornada: no se planea), con su rival de cada ronda, y la
    suma. Lo que se compara entre dos jugadores es `por_ronda` (la suma
    entre las rondas que cuenta).

        xP(ronda) = tasa encogida (k=3) x P(juega | % de FF) x rival
                    (solo el top-4 por valor) x si su equipo juega esa
                    ronda (0 si no, la suma si dos) x nivel (1,036)

    Sin calendario o sin rondas por delante, `RONDAS` rondas neutras
    (rival 1,0): el xP base. Sin dato de FF, None (no 0): lo resuelve
    quien llama.

    Y LA FORMA: puntos por partido en los ultimos `FORMA` partidos
    jugados, reconstruida con las fotos de cierre de cada jornada
    (`puntos_por_jornada.jsonl`: puntos y partidos acumulados) y los de
    ahora. Es la vara del criterio unico del hito 2 («medido en sus
    ultimos 4 partidos jugados, no en la temporada»). Entre dos fotos, los
    puntos se reparten a partes iguales entre los partidos que sumo (con
    una foto por jornada, casi siempre uno).

LO QUE NO HACE

    No lee ficheros, ni red, ni reloj (`ahora` lo pasa quien llama). No
    decide nada. Nunca lanza: con basura, None o vacio. Del entorno solo
    mira LA FASE DE LA J23 (12/12/2026, `la_fase_de_la_jornada.argumentos`)
    para planear las mismas rondas que la mejora de verdad.
"""

from __future__ import annotations

import math

from src.analysis import el_xp_calibrado as _X


RONDAS = 3          # el horizonte del plan: xP a 3 rondas
FORMA = 4           # los ultimos 4 partidos jugados (criterio del hito 2)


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


# ============================================================
# 1. EL CONTEXTO DE UNA VUELTA (una vez)
# ============================================================

def contexto(jugadores, calendario=None, clasificacion=None, ahora=None,
             n=RONDAS) -> dict:
    """
    Lo que no depende del jugador, una vez por vuelta:

        medias          puntos por partido de la liga por posicion
        top4            los 4 equipos con mas valor de plantilla
        ids             {nombre del calendario: id de equipo de Biwenger}
        rondas          las `n` proximas rondas PRINCIPALES tras `ahora`
        con_calendario  si hay rondas y mapa de equipos
        motivo          por que no, si no

    `jugadores`: las fichas de toda la liga (`todaLaLiga.players`, o una
    foto de cierre pasada a fichas); `clasificacion`: la de LaLiga
    (`league_center.laliga.standings`). Nunca lanza.
    """

    salida = {"medias": dict(_X.MEDIA_DE_LA_POSICION), "top4": frozenset(), "ids": {},
              "rondas": [], "n": max(_int(n, RONDAS) or RONDAS, 1),
              "con_calendario": False, "motivo": None}
    try:
        base = _X.contexto(jugadores)
        salida["medias"], salida["top4"] = base["medias"], base["top4"]
    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"sin medias: {type(error).__name__}"
    try:
        from src.analysis.el_calendario_de_puntos import los_ids, proximas_rondas
        from src.analysis.la_fase_de_la_jornada import argumentos

        if not isinstance(calendario, dict) or not calendario:
            salida["motivo"] = salida["motivo"] or "sin calendario: rondas neutras"
            return salida
        if ahora is None:
            salida["motivo"] = "sin hora: rondas neutras"
            return salida
        salida["ids"] = los_ids(clasificacion or [], calendario)
        # LA FASE DE LA J23 (12/12/2026): encendida, las mismas rondas que
        # la mejora de verdad (la fase, una vez empezada su parte 1, no es
        # principal). Apagada, la llamada de siempre.
        salida["rondas"] = proximas_rondas(calendario, ahora, salida["n"],
                                           solo_principales=True, **argumentos())
        salida["con_calendario"] = bool(salida["ids"]) and bool(salida["rondas"])
        if not salida["con_calendario"]:
            salida["motivo"] = ("sin mapa de equipos: rondas neutras" if not salida["ids"]
                                else "sin rondas por delante: rondas neutras")
    except Exception as error:                      # noqa: BLE001
        salida["con_calendario"] = False
        salida["motivo"] = f"calendario roto ({type(error).__name__}): rondas neutras"
    return salida


# ============================================================
# 2. EL xP A N RONDAS
# ============================================================

def xp_rondas(ctx, ficha, ff) -> dict:
    """
    El xP de `ficha` (con `points`, `played`, `position` y `team_id`) en
    las rondas del contexto, con el % de FF `ff` ya resuelto:

        {"rondas": [xP de cada ronda], "total": suma, "por_ronda": suma /
         rondas que cuenta, "p_juega", "tasa", "motivo"}

    `total` y `por_ronda` son None si no se sabe (sin FF, sin posicion).
    Sin calendario, `n` rondas neutras. Nunca lanza.
    """

    vacio = {"rondas": [], "total": None, "por_ronda": None, "p_juega": None,
             "tasa": None, "motivo": None}
    try:
        ctx = ctx if isinstance(ctx, dict) else {}
        ficha = ficha if isinstance(ficha, dict) else {}
        n = max(_int(ctx.get("n"), RONDAS) or RONDAS, 1)
        comunes = {"puntos": ficha.get("points"), "partidos": ficha.get("played"),
                   "posicion": ficha.get("position"), "ff": ff,
                   "top4": ctx.get("top4"), "medias": ctx.get("medias")}
        rondas = list(ctx.get("rondas") or []) if ctx.get("con_calendario") else []
        valores, ultimo = [], None
        if rondas:
            for ronda in rondas[:n]:
                rivales = _X.los_rivales(ficha.get("team_id"), ronda, ctx.get("ids") or {})
                ultimo = _X.xp(rivales=rivales, **comunes)
                if ultimo["xp"] is None:
                    return {**vacio, "motivo": ultimo["motivo"], "tasa": ultimo["tasa"]}
                valores.append(ultimo["xp"])
            cuentan = len(valores)
        else:
            ultimo = _X.xp(rivales=None, **comunes)
            if ultimo["xp"] is None:
                return {**vacio, "motivo": ultimo["motivo"], "tasa": ultimo["tasa"]}
            valores = [ultimo["xp"]] * n
            cuentan = n
        total = sum(valores)
        return {"rondas": [round(v, 4) for v in valores], "total": total,
                "por_ronda": total / cuentan if cuentan else None,
                "p_juega": ultimo["p_juega"], "tasa": ultimo["tasa"],
                "motivo": "OK" if rondas else "RONDAS_NEUTRAS"}
    except Exception as error:                      # noqa: BLE001
        return {**vacio, "motivo": f"ERROR: {type(error).__name__}"}


# ============================================================
# 3. LA FORMA: LOS ULTIMOS 4 PARTIDOS
# ============================================================

def los_partidos(serie) -> list:
    """
    Los puntos por partido, del MAS RECIENTE al mas antiguo, con `serie`
    = `[(puntos acumulados, partidos acumulados)]` en orden de tiempo
    (el primero, lo mas viejo; el ultimo, ahora). Se empieza en (0, 0):
    el inicio de la temporada. Entre dos fotos, lo sumado se reparte a
    partes iguales entre los partidos que sumo; si baja el numero de
    partidos (una foto rota), ese tramo no cuenta. Nunca lanza.
    """

    try:
        puntos = [(0.0, 0.0)]
        for par in serie or []:
            try:
                p, n = _num(par[0]), _num(par[1])
            except (TypeError, IndexError, KeyError):
                continue
            if p is None or n is None:
                continue
            puntos.append((p, n))
        salida = []
        for (p0, n0), (p1, n1) in zip(puntos, puntos[1:]):
            dn = int(round(n1 - n0))
            if dn <= 0:
                continue
            salida = [(p1 - p0) / dn] * dn + salida
        return salida
    except Exception:                               # noqa: BLE001
        return []


def forma(serie, n=FORMA):
    """La media de los ultimos `n` partidos jugados (`los_partidos`), o
    None si no jugo ninguno. Con menos de `n`, la de los que haya.
    Nunca lanza."""
    try:
        ultimos = los_partidos(serie)[:max(_int(n, FORMA) or FORMA, 1)]
        return sum(ultimos) / len(ultimos) if ultimos else None
    except Exception:                               # noqa: BLE001
        return None


def de_temporada(puntos, partidos):
    """Puntos por partido de la temporada; None sin partidos."""
    p, n = _num(puntos), _num(partidos)
    if p is None or n is None or n <= 0:
        return None
    return p / n


def la_serie(pid, cierres, puntos_ahora=None, partidos_ahora=None) -> list:
    """
    La serie de `forma` de un jugador: sus (puntos, partidos) en cada
    foto de cierre de `cierres` (una lista de `{id: [puntos, partidos,
    ...]}` en orden de tiempo, solo las de ANTES de ahora: eso lo decide
    quien llama) y, al final, los de ahora si llegan. Nunca lanza.
    """
    salida = []
    try:
        clave = str(_int(pid))
        for foto in cierres or []:
            fila = foto.get(clave) if isinstance(foto, dict) else None
            if fila is None and isinstance(foto, dict):
                fila = foto.get(_int(pid))
            if isinstance(fila, (list, tuple)) and len(fila) >= 2:
                salida.append((fila[0], fila[1]))
        if _num(puntos_ahora) is not None and _num(partidos_ahora) is not None:
            salida.append((puntos_ahora, partidos_ahora))
    except Exception:                               # noqa: BLE001
        pass
    return salida
