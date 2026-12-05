"""
CALIBRAR EL xP (05/12/2026, hito 7, primera parte). SOLO LECTURA.

Prueba hacia atras, con PUNTOS REALES, del xP calibrado
(`src/analysis/el_xp_calibrado.py`) frente a los dos que hay hoy en
produccion, y de donde salen las constantes del modulo:

    LA MEJORA   `la_mejora_del_once.xp_por_jornada` con el calendario
                encendido (como corre hoy): tasa encogida hacia el tramo
                de su equipo x FF/100 x sede x rival, en la ronda N. Y, de
                referencia, el `esperado` sin calendario (tasa x FF/100).
    EL ONCE     `lineup_engine.weekly_expected_value` (la vara, con su
                factor de linea), pasada a puntos con
                `calidad_medida.REFERENCIA_PUNTOS_PARTIDO`.

Y mide lo que pide el hito: NIVEL (suma xP / suma real, objetivo 95-105 %),
MAE (objetivo <= 2,3) y PAREJAS bien ordenadas dentro de la misma ronda y
posicion (objetivo >= 73,5 %), en total, por ronda y por posicion.

LOS DATOS (no escribe nada: lee y pinta)

    data/intelligence/puntos_por_jornada.jsonl      fotos de cierre (J7-...):
                                                    puntos, partidos, precio
    data/intelligence/la_titularidad_del_dia.jsonl  FF de cada mañana (desde
                                                    el 20/10: la J10 es la
                                                    primera ronda con FF)
    --status        un status.json (posicion y equipo de cada jugador; la
                    clasificacion para el calendario de la mejora)
    --calendario    data/calendar/laliga_calendar.json (no esta en git)

    El marcador (data/intelligence/marcador.json) solo trae los puntos de
    NUESTRA plantilla: no sirve para medir a toda la liga y no se usa.

LOS PUNTOS DE LA RONDA N

    La diferencia entre la foto de cierre de la N y la de la N-1, SOLO de
    los equipos con UN partido puntuado entre las dos fotos, y de la
    jornada N. Biwenger no puntua un partido hasta el dia siguiente
    (medido: a +9,5 h aun no; a +26 h si), asi que el partido del lunes
    de cada jornada (y el domingo entero de la J12, cuya foto se hizo el
    mismo domingo) cae en la foto de la siguiente, junto con el de esa
    jornada, y esos equipos no se pueden separar: fuera (el `--retraso`,
    12 h, decide cuando un partido ya esta puntuado). Y se comprueba con
    los partidos jugados: si ningun jugador del equipo suma un partido, o
    alguno suma dos, el equipo tambien fuera. Jugo = sumo un partido.

SIN FUGA DE FUTURO

    Para la ronda N solo se usa lo anterior a N: la tasa, las medias y el
    top-4 por valor de plantilla de la foto de la N-1; el FF de la ultima
    mañana antes del primer partido de la N (con `ff_jornada` = N); y, en
    el xP calibrado «hacia delante», la curva, el rival y el nivel medidos
    con las rondas anteriores a N. La primera ronda con FF (la J10) no
    tiene nada antes: usa el PREVIO (la curva FF/100 de hoy, el rival del
    laboratorio del 12/10 y nivel 1). Por eso se pinta tambien J11-J14.

    Dos fugas que favorecen a lo VIEJO (se dicen, no se arreglan): la
    mejora mira el tramo y los duros con la clasificacion del status (la de
    hoy), y la posicion y el equipo de cada jugador son los de hoy. El
    xP calibrado «congelado» usa las constantes del modulo, medidas con
    estas mismas jornadas: es dentro de muestra y se pinta para ver el
    modulo tal cual, no para juzgarlo.

    La vara del once va sin la temporada pasada (`pointsLastSeason` no esta
    en las fotos): esta temporada sola, como la midio la revision.

USO (el status y el calendario son artefactos: con `python3 -I`, desde una
carpeta vacia)

    python3 -I scripts/calibrar_xp.py --status RUTA/status.json \\
        --calendario RUTA/laliga_calendar.json [--desde 10] [--hasta 15] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys

from datetime import datetime, timedelta
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.analysis import el_xp_calibrado as X   # noqa: E402


FOTOS = RAIZ / "data" / "intelligence" / "puntos_por_jornada.jsonl"
TITULARIDAD = RAIZ / "data" / "intelligence" / "la_titularidad_del_dia.jsonl"
STATUS = RAIZ / "dashboard" / "data" / "status.json"
CALENDARIO = RAIZ / "data" / "calendar" / "laliga_calendar.json"

# Biwenger puntua un partido al dia siguiente: medido, a +9,5 h aun no,
# a +26 h si. Con 12 h se separan todos los de la temporada.
RETRASO_HORAS = 12

# Lo que se sabia antes de la J10 (la primera con FF): la curva de hoy
# (FF/100), el rival del laboratorio del 12/10 (J7-J8) y nivel 1.
PREVIO_CURVA = ((0.0, 0.0), (100.0, 1.0))
PREVIO_RIVAL = X.PREVIO_DEL_RIVAL
PREVIO_NIVEL = 1.0

OBJETIVO_NIVEL = (0.95, 1.05)
OBJETIVO_MAE = 2.3
OBJETIVO_PARES = 0.735

MODELOS = (
    ("calibrado", "xP calibrado, hacia delante (sin fuga)"),
    ("por_linea", "  alternativa: con una curva por linea"),
    ("congelado", "xP calibrado, constantes del modulo (en muestra)"),
    ("mejora", "mejora de hoy (con calendario)"),
    ("mejora_plana", "mejora sin calendario (tasa x FF/100)"),
    ("once", "vara del once (x6, a puntos)"),
)

NOMBRES_DE_LINEA = {"1": "POR", "2": "DEF", "3": "MED", "4": "DEL"}


# ============================================================
# LA LECTURA
# ============================================================

def _hora(texto):
    hora = datetime.fromisoformat(str(texto).replace("Z", "+00:00"))
    if hora.tzinfo is None:
        raise ValueError(f"hora sin zona: {texto}")
    return hora


def _jsonl(ruta):
    filas = []
    with open(ruta, encoding="utf-8") as fichero:
        for linea in fichero:
            if linea.strip():
                filas.append(json.loads(linea))
    return filas


def leer_fotos(ruta=FOTOS) -> dict:
    """`{jornada: {"at": hora, "players": {id: (puntos, partidos, precio)}}}`."""
    fotos = {}
    for fila in _jsonl(ruta):
        fotos[int(fila["jornada"])] = {
            "at": _hora(fila["at"]),
            "players": {int(k): tuple(v) for k, v in (fila.get("players") or {}).items()},
        }
    return fotos


def leer_titularidad(ruta=TITULARIDAD) -> list:
    return [
        {"at": _hora(f["at"]), "dia": f.get("dia"), "ff_jornada": f.get("ff_jornada"),
         "ff": f.get("ff") or {}}
        for f in _jsonl(ruta)
    ]


def el_ff_de_la_ronda(titularidad, jornada, primer_saque):
    """La ultima foto de FF de la jornada antes de su primer partido."""
    buenas = [t for t in titularidad
              if t["at"] < primer_saque
              and (t.get("ff_jornada") is None or int(t["ff_jornada"]) == jornada)]
    return max(buenas, key=lambda t: t["at"]) if buenas else None


# ============================================================
# LAS FILAS: jugador y ronda, con sus puntos reales
# ============================================================

def armar_filas(fotos, titularidad, status, calendario, desde, hasta,
                retraso_horas=RETRASO_HORAS):
    """Las filas limpias y lo que se descarta, por ronda."""
    from src.analysis.el_calendario_de_puntos import _id_de, las_rondas, los_ids

    clasificacion = (((status.get("league_center") or {}).get("laliga") or {})
                     .get("standings")) or []
    ids = los_ids(clasificacion, calendario)
    catalogo = {int(p["id"]): p for p in (status.get("todaLaLiga") or {}).get("players") or []
                if p.get("id") is not None}

    partidos = []
    for m in calendario.get("matches") or []:
        try:
            partidos.append({"saque": _hora(m["kickoff"]), "jornada": int(m["matchday"]),
                             "casa": _id_de(m.get("home"), ids),
                             "fuera": _id_de(m.get("away"), ids)})
        except (KeyError, TypeError, ValueError):
            continue
    principales = {r["matchday"]: r for r in las_rondas(calendario) if r.get("principal")}

    retraso = timedelta(hours=retraso_horas)
    filas, resumen = [], {}

    for n in range(desde, hasta + 1):
        if n not in fotos or n - 1 not in fotos or n not in principales:
            resumen[n] = {"motivo": "sin foto de cierre o sin ronda", "filas": 0}
            continue
        antes, despues = fotos[n - 1]["at"], fotos[n]["at"]
        # Lo que cae entre las dos fotos: puntuado en la N y no en la N-1.
        caen = [p for p in partidos if antes - p["saque"] < retraso <= despues - p["saque"]]
        por_equipo = {}
        for p in caen:
            for lado, otro in (("casa", "fuera"), ("fuera", "casa")):
                if p[lado] is not None:
                    por_equipo.setdefault(p[lado], []).append((p, p[otro]))
        limpios = {e: v[0] for e, v in por_equipo.items()
                   if len(v) == 1 and v[0][0]["jornada"] == n}

        previa, ahora = fotos[n - 1]["players"], fotos[n]["players"]

        # La comprobacion con los partidos jugados: el equipo limpio suma
        # exactamente un partido (alguno de los suyos +1 y ninguno +2).
        sube = {}
        for pid, (_p, jugados, _pr) in ahora.items():
            equipo = (catalogo.get(pid) or {}).get("team_id")
            if pid in previa and equipo in limpios:
                sube.setdefault(equipo, []).append(jugados - previa[pid][1])
        no_cuadran = sorted(e for e in limpios
                            if not sube.get(e) or max(sube[e]) != 1)
        for e in no_cuadran:
            limpios.pop(e, None)

        primer_saque = _hora(principales[n]["start"])
        ff = el_ff_de_la_ronda(titularidad, n, primer_saque)
        if ff is None:
            resumen[n] = {"motivo": "sin FF de la jornada", "filas": 0}
            continue

        cuenta = {"filas": 0, "sin_ff": 0, "sin_ff_jugaron": 0, "puntos_sin_ff": 0,
                  "equipos_limpios": len(limpios), "no_cuadran": no_cuadran,
                  "ff_del_dia": ff.get("dia")}
        for pid, (puntos, jugados, _precio) in ahora.items():
            ficha = catalogo.get(pid) or {}
            equipo = ficha.get("team_id")
            pos = X._pos(ficha.get("position"))
            if pid not in previa or pos is None or equipo not in limpios:
                continue
            p0, pl0, pr0 = previa[pid]
            dato = ff["ff"].get(str(pid))
            fila = {
                "ronda": n, "id": pid, "pos": pos, "equipo": equipo,
                "rival": limpios[equipo][1], "puntos0": p0, "jugados0": pl0, "precio0": pr0,
                "real": puntos - p0, "jugo": jugados > pl0,
                "ff": dato[0] if dato else None, "jerarquia": dato[1] if dato else None,
            }
            filas.append(fila)
            cuenta["filas"] += 1
            if dato is None:
                cuenta["sin_ff"] += 1
                cuenta["sin_ff_jugaron"] += int(fila["jugo"])
                cuenta["puntos_sin_ff"] += fila["real"]
        resumen[n] = cuenta

    return filas, resumen, catalogo


# ============================================================
# EL CONTEXTO DE CADA RONDA (solo con la foto de la N-1)
# ============================================================

def la_foto_como_catalogo(foto, catalogo):
    """Las fichas de la foto de la N-1, con la posicion y el equipo del
    catalogo: para las medias y el top-4 de esa ronda."""
    fichas = []
    for pid, (puntos, jugados, precio) in foto["players"].items():
        ficha = catalogo.get(pid) or {}
        fichas.append({"id": pid, "position": ficha.get("position"),
                       "team_id": ficha.get("team_id"), "points": puntos,
                       "played": jugados, "price": precio})
    return fichas


def contexto_de_la_mejora(status, calendario, fichas, primer_saque):
    """El contexto del calendario de la mejora para la ronda N: el de
    `el_calendario_de_puntos.contexto`, con UNA ronda (la N) y los precios
    de la foto de la N-1 (la clasificacion es la del status)."""
    from src.analysis.el_calendario_de_puntos import contexto

    estado = {**status, "todaLaLiga": {"players": fichas}}
    return contexto(estado, calendario, ahora=primer_saque - timedelta(minutes=1), n=1,
                    solo_principales=True)


# ============================================================
# LOS PARAMETROS, MEDIDOS CON LAS FILAS QUE SE LE DEN
# ============================================================

def parametros(previas, medias_de, top4_de, por_linea=False):
    """
    Curva, rival y nivel medidos con `previas` (filas con dato de FF de
    las rondas que se le dejen ver). Sin filas, el PREVIO. Con
    `por_linea`, una curva por posicion (la alternativa).
    """
    con_ff = [f for f in previas if f["ff"] is not None]
    if not con_ff:
        curva = {p: PREVIO_CURVA for p in X.POSICIONES} if por_linea else PREVIO_CURVA
        return {"curva": curva, "rival": PREVIO_RIVAL, "nivel": PREVIO_NIVEL, "previo": True}
    if por_linea:
        curva = {p: X.medir_curva([(f["ff"], f["jugo"]) for f in con_ff if f["pos"] == p])
                 or X.medir_curva([(f["ff"], f["jugo"]) for f in con_ff])
                 for p in X.POSICIONES}
    else:
        curva = X.medir_curva([(f["ff"], f["jugo"]) for f in con_ff])

    def _curva(pos):
        return curva[pos] if isinstance(curva, dict) else curva

    bases = []
    for f in con_ff:
        tasa = X.tasa_encogida(f["puntos0"], f["jugados0"], medias_de[f["ronda"]][f["pos"]])
        duro = f["rival"] in top4_de[f["ronda"]]
        bases.append((f, tasa * X.p_juega(f["ff"], _curva(f["pos"])), duro))
    rival = X.medir_rival(
        [(b, f["real"], duro, (f["ronda"], f["equipo"])) for f, b, duro in bases],
        previo=PREVIO_RIVAL, peso=X.PESO_DEL_PREVIO_DEL_RIVAL)
    nivel = X.medir_nivel([(b * (rival[0] if duro else rival[1]), f["real"])
                           for f, b, duro in bases])
    return {"curva": curva, "rival": rival, "nivel": nivel, "previo": False}


# ============================================================
# LOS MODELOS
# ============================================================

def contextos(filas, fotos, catalogo):
    """Medias y top-4 de cada ronda, con la foto de la N-1."""
    medias_de, top4_de = {}, {}
    for n in sorted({f["ronda"] for f in filas}):
        fichas = la_foto_como_catalogo(fotos[n - 1], catalogo)
        medias_de[n] = X.medias_por_posicion(fichas)
        top4_de[n] = X.los_top4(fichas)
    return medias_de, top4_de


def predecir(filas, fotos, status, calendario, catalogo):
    """Pone en cada fila el xP de cada modelo (None si no tiene). Devuelve
    los parametros hacia delante de cada ronda."""
    from src.actions.la_mejora_del_once import esperado, xp_por_jornada
    from src.analysis.calidad_medida import REFERENCIA_PUNTOS_PARTIDO, calidad_para_la_vara
    from src.analysis.el_calendario_de_puntos import las_rondas
    from src.analysis.lineup_engine import weekly_expected_value

    principales = {r["matchday"]: r for r in las_rondas(calendario) if r.get("principal")}
    rondas = sorted({f["ronda"] for f in filas})
    medias_de, top4_de = contextos(filas, fotos, catalogo)
    ctx_de, hacia_delante, por_linea = {}, {}, {}
    for n in rondas:
        fichas = la_foto_como_catalogo(fotos[n - 1], catalogo)
        ctx_de[n] = contexto_de_la_mejora(status, calendario, fichas,
                                          _hora(principales[n]["start"]))
        previas = [f for f in filas if f["ronda"] < n]
        hacia_delante[n] = parametros(previas, medias_de, top4_de)
        por_linea[n] = parametros(previas, medias_de, top4_de, por_linea=True)

    for f in filas:
        n, ff = f["ronda"], f["ff"]
        comun = dict(puntos=f["puntos0"], partidos=f["jugados0"], posicion=f["pos"], ff=ff,
                     rivales=[f["rival"]], top4=top4_de[n], medias=medias_de[n])
        for modelo, par in (("calibrado", hacia_delante[n]), ("por_linea", por_linea[n])):
            f[modelo] = X.xp(**comun, curva=par["curva"], nivel=par["nivel"],
                             rival_top4=par["rival"][0], rival_resto=par["rival"][1])["xp"]
        f["congelado"] = X.xp(**comun)["xp"]

        tasa = (f["puntos0"] / f["jugados0"]) if f["jugados0"] else None
        f["mejora_plana"] = esperado(tasa, ff) if tasa is not None else None
        ficha = {"team_id": f["equipo"], "position": f["pos"], "points": f["puntos0"],
                 "played": f["jugados0"]}
        r = xp_por_jornada(ctx_de[n], ficha, ff) if ff is not None else None
        f["mejora"] = None if r is None else r["xp"]

        if ff is None:
            f["once"] = None
        else:
            calidad = calidad_para_la_vara({"points": f["puntos0"], "playedHome": f["jugados0"],
                                            "playedAway": 0, "hierarchy_value": f["jerarquia"]})
            vara = weekly_expected_value(f["jerarquia"], ff, position=f["pos"], quality=calidad)
            f["once"] = vara * REFERENCIA_PUNTOS_PARTIDO
    return hacia_delante


# ============================================================
# EL INFORME
# ============================================================

def medir(filas, modelo):
    return X.metricas([f[modelo] for f in filas], [f["real"] for f in filas],
                      [(f["ronda"], f["pos"]) for f in filas])


def cumple(m):
    if not m or m.get("nivel") is None:
        return {"nivel": False, "mae": False, "pares": False}
    return {
        "nivel": OBJETIVO_NIVEL[0] <= m["nivel"] <= OBJETIVO_NIVEL[1],
        "mae": m["mae"] is not None and m["mae"] <= OBJETIVO_MAE,
        "pares": m["pares"] is not None and m["pares"] >= OBJETIVO_PARES,
    }


def _juega_por_linea(filas):
    """P(juega) por tramo de FF y linea, para ver de donde sale el sesgo."""
    salida = {}
    for p in X.POSICIONES:
        tramos = {}
        for indice, (bajo, techo) in enumerate(X.TRAMOS_DE_FF):
            xs = [f for f in filas if f["pos"] == p and f["ff"] is not None
                  and X._tramo(float(f["ff"]), X.TRAMOS_DE_FF) == indice]
            if xs:
                tramos[f"{bajo}-{techo}"] = {"n": len(xs),
                                             "juega": round(sum(f["jugo"] for f in xs) / len(xs), 3)}
        salida[str(p)] = tramos
    return salida


def informe(filas, resumen, hacia_delante, fotos, catalogo):
    """Todo lo medido, en un dict (lo que se pinta o se saca en JSON)."""
    comparables = [f for f in filas if all(f[m] is not None for m, _ in MODELOS)]
    rondas = sorted({f["ronda"] for f in comparables})
    con_pasado = [f for f in comparables if not hacia_delante[f["ronda"]]["previo"]]

    salida = {"rondas": rondas, "resumen": {str(k): v for k, v in resumen.items()},
              "n_filas": len(filas), "n_comparables": len(comparables),
              "n_con_pasado": len(con_pasado),
              "objetivos": {"nivel": OBJETIVO_NIVEL, "mae": OBJETIVO_MAE,
                            "pares": OBJETIVO_PARES},
              "modelos": {}, "parametros_hacia_delante": {}, "medido_con_todo": {}}

    for modelo, nombre in MODELOS:
        total = medir(comparables, modelo)
        pasado = medir(con_pasado, modelo)
        salida["modelos"][modelo] = {
            "nombre": nombre,
            "total": total,
            "cumple": cumple(total),
            "con_pasado": pasado,
            "cumple_con_pasado": cumple(pasado),
            "por_ronda": {str(n): medir([f for f in comparables if f["ronda"] == n], modelo)
                          for n in rondas},
            "por_posicion": {str(p): medir([f for f in comparables if f["pos"] == p], modelo)
                             for p in X.POSICIONES},
            "por_posicion_con_pasado": {
                str(p): medir([f for f in con_pasado if f["pos"] == p], modelo)
                for p in X.POSICIONES},
        }
    # El calibrado sobre TODAS sus filas (tambien las de 0 partidos).
    todas = [f for f in filas if f["calibrado"] is not None]
    salida["calibrado_todas_sus_filas"] = medir(todas, "calibrado")
    salida["calibrado_con_pasado_todas"] = medir(
        [f for f in todas if not hacia_delante[f["ronda"]]["previo"]], "calibrado")

    sin = [f for f in filas if f["ff"] is None]
    salida["sin_dato"] = {"n": len(sin), "jugaron": sum(int(f["jugo"]) for f in sin),
                          "puntos": sum(f["real"] for f in sin)}

    for n, par in hacia_delante.items():
        salida["parametros_hacia_delante"][str(n)] = {
            "previo": par["previo"], "curva": par["curva"], "rival": par["rival"],
            "nivel": par["nivel"]}

    # Las constantes, medidas con todas las filas (para el modulo).
    if filas:
        ultima = max(fotos)
        medias = X.medias_por_posicion(la_foto_como_catalogo(fotos[ultima], catalogo))
        medias_de, top4_de = contextos(filas, fotos, catalogo)
        par = parametros(filas, medias_de, top4_de)
        par_linea = parametros(filas, medias_de, top4_de, por_linea=True)
        con_ff = [f for f in filas if f["ff"] is not None]
        duros = [f for f in con_ff if f["rival"] in top4_de[f["ronda"]]]
        salida["medido_con_todo"] = {
            "foto_de_las_medias": ultima,
            "medias": {str(k): round(v, 3) for k, v in medias.items()},
            "curva": par["curva"], "rival": par["rival"], "nivel": par["nivel"],
            "rival_sin_encoger": X.medir_rival([
                (X.tasa_encogida(f["puntos0"], f["jugados0"], medias_de[f["ronda"]][f["pos"]])
                 * X.p_juega(f["ff"], par["curva"]), f["real"],
                 f["rival"] in top4_de[f["ronda"]]) for f in con_ff]),
            "n_casos_curva": len(con_ff),
            "contra_top4": {"filas": len(duros),
                            "partidos": len({(f["ronda"], f["equipo"]) for f in duros})},
            "top4_por_ronda": {str(n): sorted(t) for n, t in top4_de.items()},
            "juega_por_linea": _juega_por_linea(con_ff),
            "alternativa_por_linea": {
                "curva": {str(p): c for p, c in par_linea["curva"].items()},
                "rival": par_linea["rival"], "nivel": par_linea["nivel"]},
        }
    return salida


def _pct(x):
    return "   -  " if x is None else f"{100 * x:5.1f}%"


def _num(x, d=2):
    return "  -  " if x is None else f"{x:5.{d}f}"


def _linea_de_modelo(nombre, t, marca=""):
    return (f"  {nombre:50s} {t['n']:5d} {_pct(t['nivel'])} {_num(t['mae'])} "
            f"{_pct(t['pares'])} {_num(t['r'], 3)}  {marca}")


def pintar(datos):
    print("CALIBRAR EL xP: prueba hacia atras con puntos reales (solo lectura)")
    print("=" * 78)
    for n, r in datos["resumen"].items():
        if r.get("filas"):
            extra = f"; fuera por los partidos jugados: {r['no_cuadran']}" if r["no_cuadran"] else ""
            print(f"  J{n}: {r['filas']} jugadores de {r['equipos_limpios']} equipos limpios; "
                  f"FF del {r['ff_del_dia']}; sin dato de FF {r['sin_ff']} "
                  f"(jugaron {r['sin_ff_jugaron']}, {r['puntos_sin_ff']} puntos){extra}")
        else:
            print(f"  J{n}: fuera ({r.get('motivo')})")
    print(f"  Comparables (FF y 1+ partido, todos los modelos): {datos['n_comparables']} "
          f"de {datos['n_filas']} filas; rondas {datos['rondas']}")
    s = datos["sin_dato"]
    print(f"  Sin dato de FF (el xP calibrado da None, no 0): {s['n']} filas, jugaron "
          f"{s['jugaron']}, {s['puntos']} puntos")
    print()
    cab = f"  {'modelo':50s} {'n':>5s} {'nivel':>6s} {'MAE':>5s} {'pares':>6s} {'r':>5s}"
    print("J10-J14 (la J10 sin pasado: el calibrado va con el PREVIO)")
    print("  objetivo: nivel 95-105 %, MAE <= 2,30, pares >= 73,5 %; [nivel MAE pares]")
    print(cab)
    for modelo, m in datos["modelos"].items():
        marca = "[" + " ".join("si" if v else "no" for v in m["cumple"].values()) + "]"
        print(_linea_de_modelo(m["nombre"], m["total"], marca))
    print()
    print("J11-J14: SOLO LAS RONDAS CON PASADO PARA CALIBRAR")
    print(cab)
    for modelo, m in datos["modelos"].items():
        marca = "[" + " ".join("si" if v else "no" for v in m["cumple_con_pasado"].values()) + "]"
        print(_linea_de_modelo(m["nombre"], m["con_pasado"], marca))
    t = datos["calibrado_todas_sus_filas"]
    print(f"\n  xP calibrado en TODAS sus filas (tambien 0 partidos): n {t['n']} nivel "
          f"{_pct(t['nivel'])} MAE {_num(t['mae'])} pares {_pct(t['pares'])}")
    t = datos["calibrado_con_pasado_todas"]
    print(f"  ... y solo J11-J14: n {t['n']} nivel {_pct(t['nivel'])} MAE {_num(t['mae'])} "
          f"pares {_pct(t['pares'])}")
    print()
    print("POR RONDA (nivel / MAE / pares)")
    for modelo, m in datos["modelos"].items():
        trozos = [f"J{n} {_pct(v['nivel'])} {_num(v['mae'])} {_pct(v['pares'])}"
                  for n, v in m["por_ronda"].items()]
        print(f"  {modelo:12s} " + " | ".join(trozos))
    for clave, titulo in (("por_posicion", "POR POSICION, J10-J14 (nivel / MAE / pares)"),
                          ("por_posicion_con_pasado", "POR POSICION, J11-J14 (nivel / MAE / pares)")):
        print()
        print(titulo)
        for modelo, m in datos["modelos"].items():
            trozos = [f"{NOMBRES_DE_LINEA[p]} n{v['n']} {_pct(v['nivel'])} {_num(v['mae'])} "
                      f"{_pct(v['pares'])}" for p, v in m[clave].items()]
            print(f"  {modelo:12s} " + " | ".join(trozos))
    print()
    print("LOS PARAMETROS HACIA DELANTE (medidos con las rondas anteriores)")
    for n, p in datos["parametros_hacia_delante"].items():
        print(f"  J{n}: {'PREVIO' if p['previo'] else 'medido'}; rival {p['rival']}; "
              f"nivel {p['nivel']}")
        print(f"       curva {p['curva']}")
    print()
    t = datos.get("medido_con_todo") or {}
    if t:
        print("MEDIDO CON TODAS LAS RONDAS (las constantes del modulo; en muestra)")
        print(f"  medias (foto J{t['foto_de_las_medias']}): {t['medias']}")
        print(f"  curva ({t['n_casos_curva']} casos): {t['curva']}")
        print(f"  rival (top-4, resto): {t['rival']}  (sin encoger {t['rival_sin_encoger']}; "
              f"contra el top-4: {t['contra_top4']['filas']} filas, "
              f"{t['contra_top4']['partidos']} equipo-partido)")
        print(f"  nivel: {t['nivel']}")
        print(f"  top-4 por ronda: {t['top4_por_ronda']}")
        print("  P(juega) por tramo de FF y linea:")
        for p, tramos in t["juega_por_linea"].items():
            trozos = [f"{k}: {v['juega']:.2f} (n{v['n']})" for k, v in tramos.items()]
            print(f"    {NOMBRES_DE_LINEA[p]} " + " | ".join(trozos))
        alt = t["alternativa_por_linea"]
        print(f"  la alternativa (una curva por linea): rival {alt['rival']}; "
              f"nivel {alt['nivel']}")
        for p, curva in alt["curva"].items():
            print(f"    {NOMBRES_DE_LINEA[p]} {curva}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--status", default=str(STATUS))
    parser.add_argument("--calendario", default=str(CALENDARIO))
    parser.add_argument("--fotos", default=str(FOTOS))
    parser.add_argument("--titularidad", default=str(TITULARIDAD))
    parser.add_argument("--desde", type=int, default=10)
    parser.add_argument("--hasta", type=int, default=15)
    parser.add_argument("--retraso", type=float, default=RETRASO_HORAS,
                        help="horas tras el saque para dar un partido por puntuado")
    parser.add_argument("--json", action="store_true", help="sacar el informe en JSON")
    args = parser.parse_args(argv)

    with open(args.status, encoding="utf-8") as fichero:
        status = json.load(fichero)
    with open(args.calendario, encoding="utf-8") as fichero:
        calendario = json.load(fichero)
    fotos = leer_fotos(args.fotos)
    titularidad = leer_titularidad(args.titularidad)

    filas, resumen, catalogo = armar_filas(fotos, titularidad, status, calendario,
                                           args.desde, args.hasta, args.retraso)
    if not filas:
        print("Sin filas: no hay fotos de cierre con FF en esas jornadas.")
        return 1
    hacia_delante = predecir(filas, fotos, status, calendario, catalogo)
    datos = informe(filas, resumen, hacia_delante, fotos, catalogo)
    if args.json:
        print(json.dumps(datos, ensure_ascii=False, indent=1, default=list))
    else:
        pintar(datos)
    return 0


if __name__ == "__main__":
    sys.exit(main())
