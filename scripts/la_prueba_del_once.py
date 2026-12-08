"""
LA PRUEBA DEL ONCE (05/12/2026). Hito 5 (d). SOLO LECTURA.

LA PREGUNTA

    ¿Mejora el once que se escribe con EL CERO DE FF (`BORDALAS_EL_CERO_DE_FF`:
    quien FF da al 0 % exacto juega con 0,05 y no con la entrada desde el
    banquillo de su escalon) y con SIN FACTOR DE LINEA
    (`BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA`)? Con PUNTOS REALES, J10-J14.

    Criterio del hito para proponer encenderlo: la suma de puntos del once
    elegido no empeora y el Spearman entre el valor esperado y los puntos
    pasa de 0,50.

LO QUE RECONSTRUYE, RONDA A RONDA

    - La plantilla al primer saque: la entrada de `marcador.json` mas cerca
      del primer partido de la ronda (ahi estan `plantilla` y `totales`).
    - Lo que sabia FF: la foto de `la_titularidad_del_dia.jsonl` de la
      mañana del dia del primer saque (titular %, escalon, parte) y el
      estado de Biwenger de esa foto. Es la misma foto de la medida del 0 %
      (5,1 %, n=272). NO es la de la ultima vuelta (no se guarda; solo hay
      artefactos desde el 23/11: con `--estados`, la J14 y la J15 se
      repiten ademas con la foto de la tarde del saque).
    - La calidad: `calidad_medida.calidad_para_la_vara` con los puntos y
      partidos de la ultima foto antes del saque y los puntos de la
      temporada pasada si alguna foto los trae (si no, solo esta).
    - La vara: `lineup_engine.weekly_expected_value` DE VERDAD, con y sin
      `participacion_al_cero` y `sin_factor_de_linea`, y la regla del Dios.
    - El once: en cada una de las 7 formaciones los mejores de cada puesto
      (cada jugador tiene un puesto: es lo que da la busqueda exhaustiva),
      primero sin los dudosos y, si no llena, con ellos; gana la que mas
      huecos llena y luego la que mas suma. Como `_todas_las_formaciones`.

EL SELECTOR ES UNA APROXIMACION (revision del 05/12)

    No elige con `lineup_engine.build_lineup`, sino con un selector propio
    (`ficha_del_jugador` y `elegir_el_once`). La VARA es la de verdad
    (`weekly_expected_value`), pero el score es vara x 1e6 + 3000 + FF% x
    100 - 500 si es dudoso, y la regla del Dios: SIN la cobertura por
    fuente, el calendario, la confirmada (`con_la_confirmada`), el ajuste
    de local o visitante, los penaltis ni la alineacion externa. Lo que lo
    apoya: en J10-J14 «hoy» da los mismos onces que apunto el libro, y
    `test_el_once_calibrado_v1` comprueba que en el caso Cabrera (21:07 del
    04/12) da el mismo dibujo, los mismos once y la misma vara que
    `build_lineup` en las cuatro variantes. Fuera de eso, es una
    aproximacion y se dice en el resumen.

LO QUE MIDE Y LO QUE NO

    Si una variante no cambia ningun once respecto a «hoy», «la suma no
    empeora» se cumple sin mas y NO es una prueba de que ayude: el resumen
    cuenta cuantos onces cambia cada variante. Y el Spearman que decide el
    criterio es el de la LIGA; el de la plantilla (pocos jugador-ronda) se
    imprime al lado.

LOS PUNTOS REALES

    Por jugador y ronda: la resta entre la ultima foto ANTES de su partido
    de esa ronda y la ULTIMA foto de despues (al menos 6 h despues y antes
    del siguiente partido de su equipo: aplazados y adelantados, como el J23
    del 02/12, quedan fuera). La ultima y no la primera: el cierre de la
    noche a veces aun no trae los partidos de ese dia (Chust en la J12: el
    cierre del domingo le da 0 y sin jugar; la foto del viernes siguiente,
    5 puntos y un partido, sin que el Elche jugase entre medias). Las
    fotos: los cierres de `puntos_por_jornada.jsonl` (puntos y partidos),
    los `totales` del marcador (solo puntos; sirven para el partido del
    lunes, que el cierre de las 23:10 aun no tiene puntuado) y, con
    `--estados`, `todaLaLiga` de cada status.json. Si en una ronda el
    equipo no juega, 0 y no jugo. Si no hay pareja de fotos, «sin dato» y
    se dice cuantos.

    «Hueco a 0» = titular del once que no jugo (partidos +0). Si solo hay
    puntos (sin partidos), un punto distinto de 0 es que jugo; un 0 queda
    «sin saber» y se cuenta aparte.

EL SPEARMAN, DOS

    - LIGA: todos los jugadores con dato de FF en la foto de la ronda y
      puntos fiables, con al menos 3 partidos previos (como la medida del
      04/12: vara×factor 0,445; FF%×ppm 0,503).
    - PLANTILLA: solo los nuestros (pocos: ~60 jugador-ronda).

COMO SE USA

    python3 scripts/la_prueba_del_once.py \\
        --calendario data/calendar/laliga_calendar.json \\
        [--estados CARPETA ...] [--json SALIDA.json] \\
        [--paginas de_la_ronda|sin_saber|calendario]

    `--paginas` (parche del 05/12/2026): (a) solo pone el 0,05 al 0 % de
    una pagina de FF de la jornada que se alinea, y las fotos no guardan de
    que jornada era cada pagina; ver `PAGINAS`. Por defecto, todas de la
    ronda (el (a) de antes del parche).

    El calendario NO esta en git: hay que darselo. Los status.json de los
    artefactos son datos no fiables: se leen como JSON y nada mas (correr
    con `python3 -I`). No escribe nada salvo `--json`, si se pide.
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import sys
import unicodedata

from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


RAIZ = Path(__file__).resolve().parent.parent

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


MADRID = ZoneInfo("Europe/Madrid")

# Cuanto despues del saque se da por puntuado un partido.
SEGURO = timedelta(hours=6)

RONDAS = (10, 11, 12, 13, 14, 15)

VARIANTES = ("hoy", "cero", "sin_factor", "los_dos")

NOMBRES_DE_VARIANTE = {
    "hoy": "hoy (tabla de banquillo y factor de linea)",
    "cero": "(a) el 0 % de FF a 0,05",
    "sin_factor": "(b) sin factor de linea",
    "los_dos": "(a)+(b)",
}

DUDOSOS = {"doubt", "doubtful", "questionable"}
BLOQUEADOS = {"injured", "suspended", "sanctioned", "out"}


# ------------------------------------------------------------------
# PIEZAS
# ------------------------------------------------------------------

def _norm(texto) -> str:
    return "".join(
        c
        for c in unicodedata.normalize("NFD", str(texto or "").lower())
        if unicodedata.category(c) != "Mn"
    ).strip()


def _instante(valor, sin_zona_es_madrid=True):
    """Un instante con zona (UTC), o None. Sin zona: Madrid (el sello del
    colector y del marcador)."""
    try:
        if isinstance(valor, datetime):
            cuando = valor
        else:
            cuando = datetime.fromisoformat(str(valor).replace(" ", "T").replace("Z", "+00:00"))
        if cuando.tzinfo is None:
            cuando = cuando.replace(tzinfo=MADRID if sin_zona_es_madrid else timezone.utc)
        return cuando.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def _madrid_mal_etiquetado(valor):
    """`datos_de` del marcador: hora de Madrid con «+00:00» pegado (el sello
    del colector, sin zona, leido como UTC). Se le quita la zona y se lee
    como Madrid."""
    try:
        cuando = datetime.fromisoformat(str(valor))
        return cuando.replace(tzinfo=MADRID).astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def _leer_jsonl(ruta):
    filas = []
    try:
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if not linea:
                continue
            try:
                filas.append(json.loads(linea))
            except json.JSONDecodeError:
                continue
    except OSError:
        pass
    return filas


def _rangos(valores):
    orden = sorted(range(len(valores)), key=lambda i: valores[i])
    rangos = [0.0] * len(valores)
    i = 0
    while i < len(orden):
        j = i
        while j + 1 < len(orden) and valores[orden[j + 1]] == valores[orden[i]]:
            j += 1
        medio = (i + j) / 2.0
        for k in range(i, j + 1):
            rangos[orden[k]] = medio
        i = j + 1
    return rangos


def _pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if not sx or not sy:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy)


def spearman(xs, ys):
    """Spearman con rangos medios en los empates. None con menos de 3."""
    if len(xs) < 3:
        return None
    return _pearson(_rangos(list(xs)), _rangos(list(ys)))


# ------------------------------------------------------------------
# LO QUE HAY GUARDADO
# ------------------------------------------------------------------

def cargar_calendario(ruta):
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    partidos = []
    for m in datos.get("matches") or []:
        k = _instante(m.get("kickoff"), sin_zona_es_madrid=True)
        if k is None:
            continue
        partidos.append((k, int(m.get("matchday") or 0), _norm(m.get("home")), _norm(m.get("away"))))
    primero = {}
    for k, md, _, _ in partidos:
        if md not in primero or k < primero[md]:
            primero[md] = k
    return {"partidos": partidos, "primer_saque": primero}


def cargar_estados(carpetas, repo):
    """Los status.json (y las fotos del panel del repo). Solo JSON."""
    rutas = sorted(glob.glob(str(repo / "data" / "fotos" / "*.json")))
    for carpeta in carpetas or []:
        rutas += sorted(glob.glob(str(Path(carpeta) / "**" / "dashboard" / "data" / "status.json"), recursive=True))
    estados = []
    vistos = set()
    for ruta in rutas:
        try:
            s = json.loads(Path(ruta).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(s, dict):
            continue
        meta = s.get("meta") or {}
        foto = str(meta.get("snapshot") or "")
        cuando = None
        if "snapshot_" in foto:
            try:
                sello = foto.split("snapshot_")[1].split(".")[0]
                cuando = datetime.strptime(sello, "%Y%m%d_%H%M%S").replace(tzinfo=MADRID).astimezone(timezone.utc)
            except (IndexError, ValueError):
                cuando = None
        if cuando is None:
            cuando = _instante(meta.get("generated_at"))
        if cuando is None or foto in vistos:
            continue
        vistos.add(foto)
        estados.append((cuando, ruta, s))
    estados.sort(key=lambda x: x[0])
    return estados


def equipos_de_los_jugadores(estados):
    """pid -> nombre de equipo normalizado (el del calendario)."""
    nombre_de = {}
    for _, _, s in estados:
        for e in ((s.get("elCalendario") or {}).get("equipos") or []):
            if e.get("team_id") is not None:
                nombre_de[e["team_id"]] = _norm(e.get("team"))
            for p in e.get("proximos") or []:
                if p.get("rival_id") is not None:
                    nombre_de.setdefault(p["rival_id"], _norm(p.get("rival")))
    equipo = {}
    for _, _, s in estados:
        for p in ((s.get("todaLaLiga") or {}).get("players") or []):
            try:
                pid = int(p["id"])
            except (KeyError, TypeError, ValueError):
                continue
            nombre = nombre_de.get(p.get("team_id"))
            if nombre:
                equipo[pid] = nombre
    return equipo


def puntos_de_la_temporada_pasada(estados):
    """pid -> puntos de la temporada pasada, de cualquier ficha que los
    traiga (`points_last_season`). Si dos fotos discrepan, la ultima."""
    salida = {}

    def recorrer(o):
        if isinstance(o, dict):
            if "id" in o and ("points_last_season" in o or "pointsLastSeason" in o):
                v = o.get("points_last_season", o.get("pointsLastSeason"))
                try:
                    if v is not None:
                        salida[int(o["id"])] = int(float(v))
                except (TypeError, ValueError):
                    pass
            for v in o.values():
                recorrer(v)
        elif isinstance(o, list):
            for v in o:
                recorrer(v)

    for _, _, s in estados:
        recorrer(s)
    return salida


def fotos_de_puntos(datos, estados, marcador):
    """[(instante, fuente, {pid: (puntos, partidos | None)})], en orden."""
    fotos = []
    for d in _leer_jsonl(datos / "puntos_por_jornada.jsonl"):
        cuando = _instante(d.get("at"))
        if cuando is None:
            continue
        jugadores = {}
        for k, v in (d.get("players") or {}).items():
            try:
                jugadores[int(k)] = (int(v[0]), int(v[1]))
            except (TypeError, ValueError, IndexError):
                continue
        fotos.append((cuando, f"cierre J{d.get('jornada')}", jugadores))
    for cuando, ruta, s in estados:
        jugadores = {}
        for p in ((s.get("todaLaLiga") or {}).get("players") or []):
            try:
                jugadores[int(p["id"])] = (int(p.get("points") or 0), int(p.get("played") or 0))
            except (KeyError, TypeError, ValueError):
                continue
        if jugadores:
            fotos.append((cuando, f"foto {cuando.astimezone(MADRID):%d/%m %H:%M}", jugadores))
    for rid, v in (marcador or {}).items():
        cuando = _madrid_mal_etiquetado(v.get("datos_de"))
        totales = v.get("totales") or {}
        if cuando is None or not totales:
            continue
        jugadores = {}
        for k, pts in totales.items():
            try:
                jugadores[int(k)] = (int(pts), None)
            except (TypeError, ValueError):
                continue
        fotos.append((cuando, f"marcador {rid}", jugadores))
    fotos.sort(key=lambda x: x[0])
    return fotos


def partidos_del_equipo(calendario, equipo):
    return sorted(
        (k, md)
        for k, md, local, visitante in calendario["partidos"]
        if equipo and equipo in (local, visitante)
    )


def puntos_de_la_ronda(pid, ronda, equipo, calendario, fotos):
    """{pts, jugo, como}. `pts` None si no hay pareja de fotos."""
    if not equipo:
        return {"pts": None, "jugo": None, "como": "SIN_EQUIPO"}
    todos = partidos_del_equipo(calendario, equipo)
    suyos = [k for k, md in todos if md == ronda]
    otros = [k for k, md in todos if md != ronda]
    if not suyos:
        return {"pts": 0, "jugo": 0, "como": "SU_EQUIPO_NO_JUEGA"}
    antes_de = min(suyos)
    despues_de = max(suyos) + SEGURO
    desde = max((o + SEGURO for o in otros if o < antes_de), default=None)
    hasta = min((o for o in otros if o > max(suyos)), default=None)

    def en_ventana_antes(f):
        return f[0] < antes_de and (desde is None or f[0] > desde) and pid in f[2]

    def en_ventana_despues(f):
        return f[0] > despues_de and (hasta is None or f[0] < hasta) and pid in f[2]

    antes = [f for f in fotos if en_ventana_antes(f)]
    despues = [f for f in fotos if en_ventana_despues(f)]
    if not antes or not despues:
        return {"pts": None, "jugo": None, "como": "SIN_PAREJA_DE_FOTOS"}
    # La ultima foto antes del partido y la ULTIMA antes del siguiente:
    # la mas tardia es la que tiene el partido ya puntuado (la del dia
    # siguiente a las 04:52 aun no lo tenia en la J10).
    a, b = antes[-1], despues[-1]
    pts = b[2][pid][0] - a[2][pid][0]
    # Los partidos, de la pareja que los traiga.
    antes_p = [f for f in antes if f[2][pid][1] is not None]
    despues_p = [f for f in despues if f[2][pid][1] is not None]
    jugo = None
    como = f"{a[1]} -> {b[1]}"
    if antes_p and despues_p:
        ap, bp = antes_p[-1], despues_p[-1]
        if bp[2][pid][0] - ap[2][pid][0] == pts:
            jugo = bp[2][pid][1] - ap[2][pid][1]
    if jugo is None and pts != 0:
        jugo = 1
        como += " (jugo: por los puntos)"
    return {"pts": pts, "jugo": jugo, "como": como}


def la_plantilla_de_la_ronda(marcador, primer_saque, once_anotado):
    """La entrada del marcador mas cerca del primer saque que contiene el
    once apuntado (si lo hay)."""
    candidatas = []
    for rid, v in (marcador or {}).items():
        cuando = _madrid_mal_etiquetado(v.get("datos_de"))
        plantilla = v.get("plantilla") or []
        if cuando is None or not plantilla:
            continue
        ids = {int(x["id"]) for x in plantilla if x.get("id") is not None}
        if once_anotado and not set(once_anotado) <= ids:
            continue
        candidatas.append((abs((cuando - primer_saque).total_seconds()), rid, v))
    if not candidatas:
        return None, None
    candidatas.sort(key=lambda x: x[0])
    _, rid, v = candidatas[0]
    return rid, v


def la_foto_de_ff(titularidad, primer_saque, ronda):
    """La foto de la mañana del dia del primer saque (de esa ronda)."""
    dia = primer_saque.astimezone(MADRID).strftime("%Y-%m-%d")
    for d in titularidad:
        if d.get("dia") == dia and int(d.get("ff_jornada") or 0) == ronda:
            return d
    return None


# ------------------------------------------------------------------
# DE QUE JORNADA ERA CADA PAGINA (parche del 05/12/2026)
# ------------------------------------------------------------------
#
#     Con el parche, (a) solo pone el 0,05 al 0 % de una pagina de FF de la
#     jornada que se alinea. Las fotos guardadas (la de la mañana en
#     `la_titularidad_del_dia.jsonl` y la plantilla de los status.json) NO
#     dicen de que jornada era cada pagina: solo la del tablero
#     (`ff_jornada`). Tres lecturas, con `--paginas`:
#
#         de_la_ronda  todas las paginas de la ronda (la foto es de la
#                      mañana del primer saque y su `ff_jornada` es la
#                      ronda): (a) es el de antes del parche.
#         sin_saber    ninguna se sabe: con el parche, (a) es «hoy».
#         calendario   estimada con el calendario de LaLiga: la pagina de
#                      un equipo puede ser de OTRA jornada si su proximo
#                      partido no es de la ronda o si jugo uno de otra
#                      jornada en las 48 h anteriores (FF sigue enseñando
#                      esa confirmada). La Copa no esta en el calendario:
#                      no se ve. Sin equipo conocido, «no se sabe».

PAGINAS = ("de_la_ronda", "sin_saber", "calendario")

LA_CONFIRMADA_SIGUE = timedelta(hours=48)


def equipos_de_otra_jornada(calendario, cuando, ronda):
    """Los equipos (nombre del calendario) cuya pagina de FF a la hora
    `cuando` puede ser de otra jornada que `ronda`. None sin hora."""
    if cuando is None:
        return None
    raros = set()
    equipos = {e for _, _, local, visitante in calendario["partidos"] for e in (local, visitante) if e}
    for equipo in equipos:
        todos = partidos_del_equipo(calendario, equipo)
        # Su partido de la ronda ya empezo (hace menos de 48 h): la pagina es
        # la de la ronda (la confirmada, en juego o recien jugada).
        if any(md == ronda and k <= cuando < k + LA_CONFIRMADA_SIGUE for k, md in todos):
            continue
        proximos = [md for k, md in todos if k > cuando]
        previos = [(k, md) for k, md in todos if k <= cuando]
        if proximos and proximos[0] != ronda:
            raros.add(equipo)
        if previos and previos[-1][1] != ronda and cuando - previos[-1][0] < LA_CONFIRMADA_SIGUE:
            raros.add(equipo)
    return raros


def de_esta_jornada(pid, equipo, paginas, raros):
    """True (pagina de la ronda), False (de otra) o None (no se sabe), segun
    la lectura `paginas`."""
    if paginas == "de_la_ronda":
        return True
    if paginas != "calendario" or raros is None:
        return None
    suyo = (equipo or {}).get(pid)
    if not suyo:
        return None
    return suyo not in raros


# ------------------------------------------------------------------
# LA VARA Y EL ONCE
# ------------------------------------------------------------------

def la_vara(jerarquia, titular, posicion, calidad, variante, de_esta_jornada=True):
    """La vara de verdad. `de_esta_jornada` (parche del 05/12/2026): el
    0,05 de (a) solo va al 0 % de una pagina de FF de la jornada que se
    alinea (True); con False (otra jornada) o None (no se sabe), la tabla de
    siempre, como en `build_lineup` con la marca del lookup."""
    from src.analysis.lineup_engine import (
        PARTICIPACION_AL_CERO_DE_FF,
        weekly_expected_value,
    )

    argumentos = {}
    if variante in ("cero", "los_dos") and de_esta_jornada is True:
        argumentos["participacion_al_cero"] = PARTICIPACION_AL_CERO_DE_FF
    if variante in ("sin_factor", "los_dos"):
        argumentos["sin_factor_de_linea"] = True
    return weekly_expected_value(jerarquia, titular, position=posicion, quality=calidad, **argumentos)


def la_calidad(pid, jerarquia, fotos, antes_de, pasada):
    from src.analysis.calidad_medida import calidad_para_la_vara

    previas = [f for f in fotos if f[0] < antes_de and pid in f[2] and f[2][pid][1] is not None]
    if not previas:
        return None, None, None
    puntos, partidos = previas[-1][2][pid]
    ficha = {
        "points": puntos,
        "playedHome": partidos,
        "playedAway": 0,
        "pointsLastSeason": pasada.get(pid),
        "hierarchy_value": jerarquia,
    }
    return calidad_para_la_vara(ficha), puntos, partidos


def ficha_del_jugador(pid, posicion, ff, estado, calidad, variante, de_esta_jornada=True):
    """Lo que el selector necesita de un jugador, con su score.
    `de_esta_jornada`: si su pagina de FF es de la jornada que se alinea
    (True), de otra (False) o no se sabe (None); ver `la_vara`."""
    from src.analysis.lineup_engine import (
        MANDATORY_HIERARCHY_BONUS,
        MANDATORY_HIERARCHY_VALUE,
        NO_ALINEABLE,
        suelo_sin_pronostico,
    )

    bloqueado = estado in BLOQUEADOS
    dudoso = estado in DUDOSOS
    titular = jerarquia = parte = None
    if ff is not None:
        titular, jerarquia, parte = ff[0], ff[1], ff[2]
    vara = None
    if bloqueado:
        score = NO_ALINEABLE
    elif titular is None:
        score = suelo_sin_pronostico()
    else:
        vara = la_vara(jerarquia, float(titular), posicion, calidad, variante, de_esta_jornada)
        score = vara * 1_000_000.0 + 3_000.0 + float(titular) * 100.0 + (-500.0 if dudoso else 0.0)
        # UN DIOS JUEGA SIEMPRE, salvo 0 % con motivo (aqui: el estado de
        # Biwenger o un parte de FF).
        if int(jerarquia or 0) == MANDATORY_HIERARCHY_VALUE:
            sentado = float(titular) <= 0 and (estado not in ("ok", "", None, "warned") or bool(parte))
            if not sentado:
                score += MANDATORY_HIERARCHY_BONUS
    return {
        "id": pid,
        "posicion": posicion,
        "elegible": not bloqueado,
        "dudoso": dudoso,
        "score": score,
        "vara": vara,
        "titular": titular,
    }


def elegir_el_once(fichas):
    from src.analysis.lineup_engine import FORMATIONS

    resultados = []
    for nombre, dibujo in FORMATIONS.items():
        mejor = None
        for con_dudosos in (False, True):
            elegidos = []
            huecos = 0
            for posicion, cuantos in dibujo.items():
                cand = sorted(
                    (f for f in fichas if f["elegible"] and f["posicion"] == posicion and (con_dudosos or not f["dudoso"])),
                    key=lambda f: f["score"],
                    reverse=True,
                )[:cuantos]
                elegidos += cand
                huecos += len(cand)
            prueba = (huecos, sum(f["score"] for f in elegidos), nombre, elegidos)
            if mejor is None or prueba[0] > mejor[0]:
                mejor = prueba
            if huecos == 11:
                break
        resultados.append(mejor)
    resultados.sort(key=lambda r: (r[0], r[1]), reverse=True)
    huecos, _, nombre, elegidos = resultados[0]
    return nombre, [f["id"] for f in elegidos]


def el_mejor_a_toro_pasado(plantilla, pos, puntos):
    from src.analysis.lineup_engine import FORMATIONS

    mejor = None
    for nombre, dibujo in FORMATIONS.items():
        total = 0
        ok = True
        for posicion, cuantos in dibujo.items():
            pts = sorted(
                (puntos[p]["pts"] for p in plantilla if pos.get(p) == posicion and puntos.get(p, {}).get("pts") is not None),
                reverse=True,
            )
            if len(pts) < cuantos:
                ok = False
                break
            total += sum(pts[:cuantos])
        if ok and (mejor is None or total > mejor[0]):
            mejor = (total, nombre)
    return mejor


# ------------------------------------------------------------------
# LA PRUEBA
# ------------------------------------------------------------------

def la_prueba(repo, calendario_ruta, carpetas, paginas="de_la_ronda"):
    datos = repo / "data" / "intelligence"
    marcador = json.loads((datos / "marcador.json").read_text(encoding="utf-8")).get("jornadas") or {}
    titularidad = _leer_jsonl(datos / "la_titularidad_del_dia.jsonl")
    onces = {int(d.get("matchday") or 0): d for d in _leer_jsonl(datos / "onces_de_la_jornada.jsonl")}
    calendario = cargar_calendario(calendario_ruta)
    estados = cargar_estados(carpetas, repo)
    equipo = equipos_de_los_jugadores(estados)
    pasada = puntos_de_la_temporada_pasada(estados)
    fotos = fotos_de_puntos(datos, estados, marcador)

    informe = {"rondas": {}, "no_reconstruibles": {}, "liga": {}, "plantilla": {}, "totales": {},
               "paginas": paginas}
    pares_plantilla = {v: [] for v in VARIANTES}
    pares_liga = {v: [] for v in VARIANTES + ("ff_x_ppm",)}
    por_ronda = {}
    al_cero = {"n": 0, "jugaron": 0}
    sin_pasada = set()

    for ronda in RONDAS:
        saque = calendario["primer_saque"].get(ronda)
        if saque is None:
            informe["no_reconstruibles"][ronda] = "el calendario no trae la ronda"
            continue
        foto_ff = la_foto_de_ff(titularidad, saque, ronda)
        once_real = [int(x) for x in (onces.get(ronda) or {}).get("players") or []]
        rid, entrada = la_plantilla_de_la_ronda(marcador, saque, once_real)
        if foto_ff is None or entrada is None:
            informe["no_reconstruibles"][ronda] = (
                "sin foto de FF de la mañana del saque" if foto_ff is None else "sin plantilla en el marcador"
            )
            continue
        plantilla = [int(x["id"]) for x in entrada.get("plantilla") or []]
        pos = {int(x["id"]): int(x.get("position") or 0) for x in entrada.get("plantilla") or []}
        nombres = {int(k): v for k, v in (entrada.get("nombres") or {}).items() if str(k).isdigit()}
        for x in entrada.get("plantilla") or []:
            nombres.setdefault(int(x["id"]), x.get("name"))
        ff = {int(k): v for k, v in (foto_ff.get("ff") or {}).items()}
        estado_bw = {int(k): v for k, v in (foto_ff.get("biwenger") or {}).items()}
        raros = equipos_de_otra_jornada(calendario, _instante(foto_ff.get("ff_at") or foto_ff.get("at")), ronda)

        puntos = {p: puntos_de_la_ronda(p, ronda, equipo.get(p), calendario, fotos) for p in plantilla}
        con_puntos = sum(1 for p in plantilla if puntos[p]["pts"] is not None)
        if con_puntos == 0:
            informe["no_reconstruibles"][ronda] = (
                f"sin puntos reales: ninguna pareja de fotos encierra la ronda (plantilla del marcador {rid})"
            )
            continue

        fila = {
            "marcador": rid,
            "foto_ff": foto_ff.get("at"),
            "plantilla": len(plantilla),
            "con_puntos": con_puntos,
            "jugadores": {},
            "variantes": {},
            "equipos_de_otra_jornada": sorted(raros or []),
            "al_cero": {"de_la_ronda": 0, "de_otra": 0, "sin_saber": 0},
        }
        for p in plantilla:
            fila["jugadores"][p] = {
                "nombre": nombres.get(p),
                "pos": pos.get(p),
                "ff": ff.get(p),
                "estado": estado_bw.get(p),
                **puntos[p],
            }
            if p not in pasada:
                sin_pasada.add(p)

        calidades = {}
        for p in plantilla:
            jer = (ff.get(p) or [None, None])[1]
            calidades[p] = la_calidad(p, jer, fotos, saque, pasada)[0]

        for variante in VARIANTES:
            fichas = [
                ficha_del_jugador(p, pos.get(p), ff.get(p), estado_bw.get(p), calidades[p], variante,
                                  de_esta_jornada(p, equipo, paginas, raros))
                for p in plantilla
            ]
            dibujo, once = elegir_el_once(fichas)
            pts = [puntos[p]["pts"] for p in once if puntos[p]["pts"] is not None]
            fila["variantes"][variante] = {
                "dibujo": dibujo,
                "once": once,
                "puntos": sum(pts),
                "sin_dato": sum(1 for p in once if puntos[p]["pts"] is None),
                "huecos_a_0": sum(1 for p in once if puntos[p]["jugo"] == 0),
                "a_0_sin_saber": sum(1 for p in once if puntos[p]["jugo"] is None and puntos[p]["pts"] == 0),
                "vara": {f["id"]: f["vara"] for f in fichas},
            }
            for f in fichas:
                if f["vara"] is not None and puntos[f["id"]]["pts"] is not None:
                    pares_plantilla[variante].append((f["vara"], puntos[f["id"]]["pts"]))

        if once_real:
            pts = [puntos.get(p, {}).get("pts") for p in once_real]
            fila["once_real"] = {
                "dibujo": (onces.get(ronda) or {}).get("formation"),
                "once": once_real,
                "puntos": sum(x for x in pts if x is not None),
                "sin_dato": sum(1 for x in pts if x is None),
                "huecos_a_0": sum(1 for p in once_real if puntos.get(p, {}).get("jugo") == 0),
            }
        fila["a_toro_pasado"] = el_mejor_a_toro_pasado(plantilla, pos, puntos)

        # LA LIGA ENTERA de esa foto.
        for pid, v in ff.items():
            titular, jer = v[0], v[1]
            if titular is None or pid not in equipo:
                continue
            r = puntos_de_la_ronda(pid, ronda, equipo.get(pid), calendario, fotos)
            if r["pts"] is None or r["como"] == "SU_EQUIPO_NO_JUEGA":
                continue
            calidad, ptsprev, partidos = la_calidad(pid, jer, fotos, saque, pasada)
            if partidos is None or partidos < 3:
                continue
            posicion = _posicion_de(pid, estados, pos)
            if posicion is None:
                continue
            suya = de_esta_jornada(pid, equipo, paginas, raros)
            if float(titular) == 0.0:
                fila["al_cero"][{True: "de_la_ronda", False: "de_otra"}.get(suya, "sin_saber")] += 1
            for variante in VARIANTES:
                par = (la_vara(jer, float(titular), posicion, calidad, variante, suya), r["pts"])
                pares_liga[variante].append(par)
                por_ronda.setdefault((ronda, variante), []).append(par)
            pares_liga["ff_x_ppm"].append((float(titular) / 100.0 * ptsprev / partidos, r["pts"]))
            if float(titular) == 0.0 and r["jugo"] is not None:
                al_cero["n"] += 1
                al_cero["jugaron"] += 1 if r["jugo"] > 0 else 0

        fila["spearman_liga"] = {
            variante: {
                "n": len(por_ronda.get((ronda, variante), [])),
                "spearman": spearman(
                    [a for a, _ in por_ronda.get((ronda, variante), [])],
                    [b for _, b in por_ronda.get((ronda, variante), [])],
                ),
            }
            for variante in VARIANTES
        }

        informe["rondas"][ronda] = fila

    for variante in VARIANTES:
        xs = [a for a, _ in pares_plantilla[variante]]
        ys = [b for _, b in pares_plantilla[variante]]
        informe["plantilla"][variante] = {"n": len(xs), "spearman": spearman(xs, ys)}
        rondas_ok = [f for f in informe["rondas"].values()]
        informe["totales"][variante] = {
            # Cuantos onces distintos de «hoy» (otro dibujo u otros once).
            # Con 0, «la suma no empeora» no prueba nada.
            "onces_cambiados": sum(
                1
                for f in rondas_ok
                if (f["variantes"][variante]["dibujo"], sorted(f["variantes"][variante]["once"]))
                != (f["variantes"]["hoy"]["dibujo"], sorted(f["variantes"]["hoy"]["once"]))
            ),
            "rondas": len(rondas_ok),
            "puntos": sum(f["variantes"][variante]["puntos"] for f in rondas_ok),
            "huecos_a_0": sum(f["variantes"][variante]["huecos_a_0"] for f in rondas_ok),
            "a_0_sin_saber": sum(f["variantes"][variante]["a_0_sin_saber"] for f in rondas_ok),
            "sin_dato": sum(f["variantes"][variante]["sin_dato"] for f in rondas_ok),
        }
    for clave, pares in pares_liga.items():
        xs = [a for a, _ in pares]
        ys = [b for _, b in pares]
        informe["liga"][clave] = {"n": len(xs), "spearman": spearman(xs, ys), "pearson": _pearson(xs, ys)}
    informe["al_cero_de_ff"] = al_cero
    informe["tarde"] = la_tarde(estados, calendario, fotos, equipo, paginas)
    informe["sin_temporada_pasada"] = sorted(sin_pasada)
    informe["fotos_de_puntos"] = len(fotos)
    informe["estados"] = len(estados)
    return informe


def la_tarde(estados, calendario, fotos, equipo, paginas="de_la_ronda"):
    """
    LA FOTO DE LA TARDE DEL SAQUE (solo con `--estados`). El panel guarda
    la plantilla con lo que FF decia EN ESA VUELTA (`roster.players`:
    `starter_probability`, `hierarchy_value`, puntos, partidos, temporada
    pasada y estado). Para cada foto entre 2 h antes del primer saque y
    30 min despues, el once de cada variante y, si la ronda esta cerrada,
    sus puntos. Es la J14 (20:11) y la J15 (20:13 y 21:13, el caso Cabrera).
    """
    from src.analysis.calidad_medida import calidad_para_la_vara

    salida = []
    for ronda in RONDAS:
        saque = calendario["primer_saque"].get(ronda)
        if saque is None:
            continue
        for cuando, ruta, s in estados:
            if not (saque - timedelta(hours=2) <= cuando <= saque + timedelta(minutes=30)):
                continue
            plantilla = ((s.get("roster") or {}).get("players")) or []
            if not plantilla:
                continue
            puntos = {}
            raros = equipos_de_otra_jornada(calendario, cuando, ronda)
            fichas_por_variante = {v: [] for v in VARIANTES}
            nombres = {}
            for j in plantilla:
                try:
                    pid = int(j["id"])
                except (KeyError, TypeError, ValueError):
                    continue
                nombres[pid] = j.get("name")
                prob = j.get("starter_probability")
                jer = j.get("hierarchy_value")
                ff = None if prob is None else [prob, jer, 1 if j.get("absence") else 0]
                calidad = calidad_para_la_vara({**j, "hierarchy_value": jer})
                for variante in VARIANTES:
                    fichas_por_variante[variante].append(
                        ficha_del_jugador(pid, j.get("position"), ff, j.get("status"), calidad, variante,
                                          de_esta_jornada(pid, equipo, paginas, raros))
                    )
                puntos[pid] = puntos_de_la_ronda(pid, ronda, equipo.get(pid), calendario, fotos)
            fila = {
                "ronda": ronda,
                "foto": cuando.astimezone(MADRID).strftime("%d/%m %H:%M"),
                "jugadores": {
                    pid: {
                        "nombre": nombres.get(pid),
                        "ff": next((f["titular"] for f in fichas_por_variante["hoy"] if f["id"] == pid), None),
                        **{v: next((f["vara"] for f in fichas_por_variante[v] if f["id"] == pid), None) for v in VARIANTES},
                    }
                    for pid in nombres
                },
                "variantes": {},
            }
            for variante in VARIANTES:
                dibujo, once = elegir_el_once(fichas_por_variante[variante])
                conocidos = [puntos[p]["pts"] for p in once if puntos.get(p, {}).get("pts") is not None]
                fila["variantes"][variante] = {
                    "dibujo": dibujo,
                    "once": once,
                    "banquillo": [nombres.get(p) for p in nombres if p not in once],
                    "puntos": sum(conocidos) if len(conocidos) == len(once) else None,
                }
            salida.append(fila)
    return salida


_POSICIONES = {}


def _posicion_de(pid, estados, pos):
    if pid in pos:
        return pos[pid]
    if not _POSICIONES:
        for _, _, s in estados:
            for p in ((s.get("todaLaLiga") or {}).get("players") or []):
                try:
                    _POSICIONES[int(p["id"])] = int(p.get("position") or 0) or None
                except (KeyError, TypeError, ValueError):
                    continue
    return _POSICIONES.get(pid)


def _f(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def imprimir(informe):
    print("LA PRUEBA DEL ONCE (hito 5 d) — puntos reales, J10-J15")
    print(f"fotos de puntos: {informe['fotos_de_puntos']}  estados leidos: {informe['estados']}")
    print(
        f"(a) con el parche del 05/12: el 0,05 solo al 0 % de una pagina de la ronda. "
        f"Paginas: {informe.get('paginas', 'de_la_ronda')} (las fotos no guardan la jornada de cada pagina)"
    )
    print()
    for ronda, motivo in sorted(informe["no_reconstruibles"].items()):
        print(f"J{ronda}: NO se puede reconstruir: {motivo}")
    for ronda, fila in sorted(informe["rondas"].items()):
        print()
        print(
            f"J{ronda}  plantilla {fila['plantilla']} (marcador {fila['marcador']}), "
            f"con puntos {fila['con_puntos']}, FF de {fila['foto_ff']}"
        )
        nombres = {p: (j["nombre"] or p) for p, j in fila["jugadores"].items()}
        for p, j in sorted(fila["jugadores"].items(), key=lambda kv: (kv[1]["pos"] or 9)):
            print(
                f"    {str(nombres[p])[:18]:18s} pos {j['pos']} FF {j['ff']} {j['estado'] or '-':9s} "
                f"pts {j['pts'] if j['pts'] is not None else '?':>3} jugo {j['jugo'] if j['jugo'] is not None else '?'}  "
                f"vara hoy {_f(fila['variantes']['hoy']['vara'].get(p))} (a) {_f(fila['variantes']['cero']['vara'].get(p))} "
                f"(b) {_f(fila['variantes']['sin_factor']['vara'].get(p))}  [{j['como']}]"
            )
        for variante in VARIANTES:
            v = fila["variantes"][variante]
            print(
                f"  {NOMBRES_DE_VARIANTE[variante]:44s} {v['dibujo']}  {v['puntos']:>3} pts  "
                f"huecos a 0: {v['huecos_a_0']}  (0 sin saber: {v['a_0_sin_saber']}, sin dato: {v['sin_dato']})"
            )
            fuera = [nombres[p] for p in fila["jugadores"] if p not in v["once"]]
            print(f"      banquillo: {', '.join(str(x) for x in fuera)}")
        if fila.get("al_cero"):
            c = fila["al_cero"]
            print(
                f"  liga al 0 %: de la ronda {c['de_la_ronda']}, de otra {c['de_otra']}, sin saber {c['sin_saber']}"
                f"  (equipos de otra jornada por el calendario: {', '.join(fila.get('equipos_de_otra_jornada') or []) or 'ninguno'})"
            )
        if fila.get("once_real"):
            r = fila["once_real"]
            print(f"  {'el once que apunto el libro':44s} {r['dibujo']}  {r['puntos']:>3} pts  huecos a 0: {r['huecos_a_0']}  (sin dato: {r['sin_dato']})")
        if fila.get("a_toro_pasado"):
            print(f"  {'a toro pasado (lo maximo)':44s} {fila['a_toro_pasado'][1]}  {fila['a_toro_pasado'][0]:>3} pts")
    print()
    print("TOTAL de las rondas reconstruidas")
    for variante in VARIANTES:
        t = informe["totales"][variante]
        p = informe["plantilla"][variante]
        l = informe["liga"][variante]
        print(
            f"  {NOMBRES_DE_VARIANTE[variante]:44s} puntos {t['puntos']:>4}  huecos a 0 {t['huecos_a_0']}"
            f"  (0 sin saber {t['a_0_sin_saber']}, sin dato {t['sin_dato']})"
            f"  Spearman plantilla {_f(p['spearman'])} (n={p['n']})  liga {_f(l['spearman'])} (n={l['n']})"
            f"  onces distintos de hoy {t.get('onces_cambiados', 0)} de {t.get('rondas', 0)}"
        )
    sin_cambios = [
        NOMBRES_DE_VARIANTE[v]
        for v in VARIANTES
        if v != "hoy" and not informe["totales"][v].get("onces_cambiados")
    ]
    if sin_cambios:
        print(
            "  OJO: " + "; ".join(sin_cambios) + " no cambia ningun once: «la suma no empeora» se "
            "cumple sin mas y su mejora en puntos NO esta medida."
        )
    print(
        "  OJO: el criterio (Spearman > 0,50) se mira en la LIGA; el de la plantilla es el de al lado."
    )
    print(
        "  OJO: el once sale de un selector APROXIMADO (la vara de verdad, sin cobertura, calendario, "
        "confirmada ni local/visitante); coincide con build_lineup en el caso Cabrera."
    )
    l = informe["liga"]["ff_x_ppm"]
    print(f"  {'referencia: FF% x puntos por partido':44s} Spearman liga {_f(l['spearman'])} (n={l['n']})")
    print("  Spearman liga por ronda: " + "  ".join(
        f"J{r} " + "/".join(_f(f["spearman_liga"][v]["spearman"], 2) for v in VARIANTES) + f" (n={f['spearman_liga']['hoy']['n']})"
        for r, f in sorted(informe["rondas"].items())
    ) + "   [hoy/(a)/(b)/(a)+(b)]")
    c = informe["al_cero_de_ff"]
    if c["n"]:
        print(f"  comprobacion: FF 0 % en la foto de la mañana, jugaron {c['jugaron']} de {c['n']} ({100 * c['jugaron'] / c['n']:.1f} %)")
    for fila in informe.get("tarde") or []:
        print()
        print(f"LA TARDE: J{fila['ronda']}, foto de las {fila['foto']}")
        for pid, j in fila["jugadores"].items():
            if j["ff"] is not None and j["ff"] <= 10:
                print(f"    {str(j['nombre'])[:18]:18s} FF {j['ff']}  vara hoy {_f(j['hoy'])} (a) {_f(j['cero'])} (b) {_f(j['sin_factor'])}")
        for variante in VARIANTES:
            v = fila["variantes"][variante]
            print(
                f"  {NOMBRES_DE_VARIANTE[variante]:44s} {v['dibujo']}  "
                f"{'?' if v['puntos'] is None else v['puntos']:>3} pts  banquillo: {', '.join(str(x) for x in v['banquillo'])}"
            )
    if informe["sin_temporada_pasada"]:
        print(f"  sin puntos de la temporada pasada (calidad solo con esta): {informe['sin_temporada_pasada']}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="La prueba hacia atras del once (solo lectura).")
    parser.add_argument("--repo", default=str(RAIZ))
    parser.add_argument("--calendario", default=None, help="laliga_calendar.json (no esta en git)")
    parser.add_argument("--estados", nargs="*", default=[], help="carpetas con artefactos (status.json)")
    parser.add_argument("--json", default=None, help="donde dejar el informe en JSON")
    parser.add_argument(
        "--paginas", choices=PAGINAS, default="de_la_ronda",
        help="de que jornada eran las paginas de FF de las fotos (no se guarda): ver PAGINAS",
    )
    args = parser.parse_args(argv)
    repo = Path(args.repo)
    calendario = Path(args.calendario) if args.calendario else repo / "data" / "calendar" / "laliga_calendar.json"
    if not calendario.exists():
        print(f"Falta el calendario ({calendario}): no esta en git, hay que darselo con --calendario.")
        return 2
    informe = la_prueba(repo, calendario, args.estados, args.paginas)
    imprimir(informe)
    if args.json:
        Path(args.json).write_text(json.dumps(informe, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
