"""
QUE SE VEA SI FF FALLA (30/12/2026, V7, puntos 6 y 7 del plan del gestor).
Guardias de `src/intelligence/ff_se_ve_si_falla.py` y de su cableado en
`futbolfantasy_provider.refresh_board` / `build_player_entry`,
`candidate_starter_lookup`, `jornada_perfecta_provider.
calculate_refresh_seconds`, `autopilot` (log y registro de la vuelta), V10 y
status.json.

EL SINTOMA (22/12 - 27/12/2026)

    FF cambio el HTML de sus paginas de equipo: el lector sacaba 0 jugadores
    sin error, `refresh_board` caia al tablero viejo (STALE_FALLBACK) sin
    escribirlo y el fichero seguia diciendo REFRESHED. Cinco dias decidiendo
    con el pronostico del 22/12 y nadie lo vio.

QUE SE COMPRUEBA

    1. Nace apagado, se lee en un sitio con el patron de la casa, tiene frase
       en el tablon, esta en el inventario y en la verja, y NO va en el YAML.
    2. APAGADO = MAIN: la huella (sha256) de lo que devuelven
       `calculate_refresh_seconds` (3.035 segundos al cierre; tambien con
       `para_ff` y lo que se le pase), la clasificacion de estados
       (`build_player_entry` en 900 fichas con los codigos 0-200, 1, 31, 41
       y 51), el lookup (`build_starter_lookup` y `board_stamps` en 120
       tableros con edades de 0 a 9 dias) y `refresh_board` en 13 escenarios
       (sin cache, HIT, completar, paginas vacias, errores, otra jornada, sin
       objetivos...), con y sin LA JORNADA DE CADA PAGINA y EL QUE SE QUEDA
       SIN DATO, es la de origin/main (d0e4e940), sacada antes de tocar
       nada. En `refresh_board` la huella se toma sin la clave nueva
       `aviso_del_refresco` en lo devuelto (lo unico que cambia sin
       interruptor); el fichero, apagado, es el de main.
    3. SOLO INFORMA, SIN INTERRUPTOR: cuando se cae al tablero de antes, lo
       devuelto lleva el aviso con los errores de esta vuelta; con el
       interruptor tambien el fichero (y sus jugadores, `updated_at`,
       `cache` y sus permisos quedan tal cual; apagado, el fichero ni se
       toca); un refresco bueno lo quita; completar un tablero fresco con un objetivo que FF no
       lista NO es un aviso (ni en el fichero, ni en el parte, ni en el
       panel); un HIT cuyo tablero trae errores lo dice como errores del
       tablero, no de la vuelta; con STALE_WRONG_MATCHDAY se dice que no se
       usa ningun pronostico; el parte y sus lineas; el registro de la
       vuelta (`append_log`) con `starter_refresh` solo si se pasa;
       `run_cycle`, V10 y status.json lo llevan;
       `refresh_starter_intelligence` devuelve la hora del tablero y el
       aviso.
    4. CON EL INTERRUPTOR: la pagina sin filas es un error (el 22/12: tres
       paginas vacias, tres errores en el aviso), pero EL QUE SE QUEDA SIN
       DATO la sigue viendo (una confirmada vacia no da el ultimo dato); el
       tablero de 0 jugadores sale VACIO y no REFRESHED; el parte y el panel
       avisan a mas de 24 h (y no a 23,9) y los sellos del lookup no cambian;
       los estados 1, 31, 41 y 51 se clasifican (y los que no se saben siguen
       SIN_CLASIFICAR), tambien en un tablero escrito antes; el TTL de FF es
       de 55 min como poco salvo en las 2 h antes del primer partido de una
       ronda (por el cierre, por el saque o por el calendario: un aplazado),
       y nunca baja del de siempre.
    5. Con basura no lanza.
    6. NINGUNA PRUEBA DEPENDE DEL RELOJ NI DEL CALENDARIO DE PRODUCCION: con
       un calendario de produccion de mentira con una ronda a 1 h (y a
       100 min) de la hora real, las demas siguen en verde, y ninguna llama
       a `horas_al_proximo_cierre` sin calendario. La verja corre en cada
       vuelta de produccion: una prueba que mirase la hora real se pondria
       roja justo en las vueltas de las alineaciones confirmadas.

Todo con HTML y tableros de mentira, sin red, con el reloj parado y los
ficheros en carpetas temporales. La prueba pone y quita ella misma los
interruptores que toca (doctrina 104).

USO
    python -m src.analysis.test_ff_se_ve_si_falla_v1
"""

from __future__ import annotations

import contextlib
import hashlib
import inspect
import io
import json
import os
import random
import sys
import tempfile

from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import src.analysis.candidate_starter_lookup as L                    # noqa: E402
import src.analysis.la_proxima_jornada as P                          # noqa: E402
import src.intelligence.ff_se_ve_si_falla as F                       # noqa: E402
import src.intelligence.futbolfantasy_provider as ff                  # noqa: E402
from src.intelligence.jornada_perfecta_provider import (             # noqa: E402
    calculate_refresh_seconds,
)


ENV = "BORDALAS_FF_SE_VE_SI_FALLA"

AHORA = datetime(2026, 12, 27, 17, 7, tzinfo=timezone.utc)

# Los que cambian lo que hacen `refresh_board`, `build_player_entry` o el
# lookup: cada prueba los pone o los quita ella.
INTERRUPTORES_DEL_TABLERO = (
    "BORDALAS_LA_JORNADA_DE_CADA_PAGINA",
    "BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO",
    "BORDALAS_OBJETIVOS_EL_CATALOGO",
    "BORDALAS_EL_CERO_DE_FF",
)

LIMPIO = {k: None for k in INTERRUPTORES_DEL_TABLERO + (ENV,)}

# Sacadas de origin/main (d0e4e940) antes de tocar nada, con el generador de
# abajo tal cual (python 3.13, TZ Europe/Madrid y UTC).
HUELLA_DE_MAIN = {
    "ttl": "b655c1baef54c896",
    "clasificacion": "6556c7c40d0de983",
    "lookup": "e61de063753117e1",
    "refresco": "0fe3aa9c6076dcda",
    "refresco_con_pagina_y_sin_dato": "10232d8aa324a81b",
}


class _Entorno:
    def __init__(self, **valores):
        self.valores = valores

    def __enter__(self):
        self.antes = {k: os.environ.get(k) for k in self.valores}
        for k, v in self.valores.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def __exit__(self, *a):
        for k, v in self.antes.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def _encendido(**mas):
    return _Entorno(**{**LIMPIO, ENV: "1", **mas})


def _apagado(valor=None, **mas):
    return _Entorno(**{**LIMPIO, ENV: valor, **mas})


class _Reloj(datetime):
    @classmethod
    def now(cls, tz=None):
        return AHORA if tz is None else AHORA.astimezone(tz)


def _sha(cosa) -> str:
    return hashlib.sha256(
        json.dumps(cosa, sort_keys=True, default=str, ensure_ascii=False).encode()
    ).hexdigest()[:16]


# ------------------------------------------------------------------
# EL GENERADOR DE LAS HUELLAS (el mismo con el que se saco la de main)
# ------------------------------------------------------------------

def los_segundos():
    fijos = [None, -10**7, -86_400, -3_600, -901, -900, -1, 0, 1, 59, 60, 600,
             3_299, 3_300, 3_301, 3_599, 3_600, 6_300, 7_199, 7_200, 7_201, 8_100,
             10_800, 43_199, 43_200, 43_201, 86_400, 172_799, 172_800, 172_801,
             259_200, 604_799, 604_800, 604_801, 2_592_000]
    g = random.Random(7)
    return fijos + [g.randint(-3 * 86_400, 10 * 86_400) for _ in range(3_000)]


def huella_del_ttl(funcion=calculate_refresh_seconds, **extra):
    return _sha([funcion(s, **extra) for s in los_segundos()])


CODIGOS = list(range(0, 201)) + [None, -1, 999, 1, 31, 41, 51]


def las_fichas(n=900):
    """Emparejamientos de mentira: (match, meta, equipo)."""
    g = random.Random(31)
    salida = []
    for i in range(n):
        codigo = CODIGOS[i % len(CODIGOS)]
        precio = g.choice((None, 150_000, 1_140_000, 4_000_000))
        valor = g.choice((None, precio, 1_000_000))
        registro = {
            "ff_id": 10_000 + i, "ff_slug": f"jugador-{i}", "ff_name": f"Jugador {i}",
            "probability": g.choice((None, 0.0, 5.0, 40.0, 60.0, 70.0, 100.0)),
            "hierarchy_value": g.choice((None, 0, 10, 20, 25, 30, 40, 50, 60)),
            "hierarchy_label": g.choice((None, "Rotación", "Clave")),
            "availability_code": codigo,
            "sanctioned": g.random() < 0.1, "booked": g.random() < 0.2,
            "situation": g.choice((0, 2, 3)), "minutes": g.choice((None, 0, 900)),
            "form": "1.3", "ff_biwenger_value": valor, "ff_biwenger_diff": -10_000,
            "next_rival": "DEP", "next_difficulty": 3, "next_away": g.random() < 0.5,
        }
        objetivo = {"id": 9_000_000 + i, "name": f"Jugador {i}", "scope":
                    g.choice(("ROSTER", "MARKET")), "price": precio}
        match = {"record": registro, "target": objetivo,
                 "method": g.choice(("VALUE_AND_NAME", "NAME")),
                 "score": g.choice((0.83, 0.9, 1.0)), "margin": g.choice((None, 0.02, 0.1, 1.0))}
        meta = {"coach": "X", "predictability_percent": 70, "rotation_percent": 20}
        salida.append((match, meta, g.choice(("Celta", "Getafe"))))
    return salida


def huella_de_la_clasificacion(build_player_entry=None):
    build_player_entry = build_player_entry or ff.build_player_entry
    return _sha([build_player_entry(m, meta, equipo) for m, meta, equipo in las_fichas()])


def los_tableros(n=60):
    """Tableros de mentira con edades de 0 a 9 dias (hora de `AHORA`)."""
    g = random.Random(53)
    fichas = las_fichas()
    salida = []
    for i in range(n):
        jornada = g.choice((None, 17, 18, "18"))
        edad = g.choice((None, 0, 3_600, 23 * 3_600, 24 * 3_600, 25 * 3_600,
                         5 * 86_400, 9 * 86_400))
        hecho = (None if edad is None else (AHORA - timedelta(seconds=edad)).isoformat())
        filas = []
        for j in range(g.randint(0, 12)):
            m, meta, equipo = fichas[(i * 13 + j) % len(fichas)]
            filas.append(ff.build_player_entry(m, meta, equipo))
        salida.append({
            "version": "V12.0", "updated_at": hecho, "matchday": jornada,
            "metadata": {"targets": len(filas) + 1, "matched": len(filas),
                         "unmatched": ["Nadie"], "low_confidence": [], "errors": []},
            "players": filas,
            "cache": {"status": g.choice(("REFRESHED", "TOPPED_UP", "HIT")),
                      "age_seconds": 0.0, "ttl_seconds": 1800, "error": None},
        })
    return salida


def huella_del_lookup(modulo=L):
    salida = []
    viejo = (modulo.BOARD_FILE, modulo._EXPECTED_MATCHDAY)
    try:
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "board.json"
            modulo.BOARD_FILE = ruta
            for esperada in (None, 18):
                modulo.set_expected_matchday(esperada)
                for tablero in los_tableros():
                    ruta.write_text(json.dumps(tablero), encoding="utf-8")
                    salida.append([
                        {str(k): v for k, v in modulo.build_starter_lookup(tablero).items()},
                        modulo.board_stamps(),
                    ])
                ruta.unlink()
                salida.append(modulo.board_stamps())
    finally:
        modulo.BOARD_FILE = viejo[0]
        modulo.set_expected_matchday(viejo[1])
    return _sha(salida)


EQUIPOS = {5: "Celta", 8: "Getafe", 11: "Sevilla"}
SLUG = {"Celta": "celta", "Getafe": "getafe", "Sevilla": "sevilla"}

JUGADORES = {
    # id: (nombre, equipo, valor, codigo de FF)
    33901: ("Javi Rueda", 5, 1_140_000, 1),
    33474: ("Yoel Lago", 5, 1_440_000, 0),
    40001: ("Mauro Arambarri", 8, 2_000_000, 31),
    40002: ("Borja Mayoral", 8, 3_000_000, 41),
    40003: ("Isaac Romero", 11, 4_000_000, 51),
    40004: ("Ruben Vargas", 11, 5_000_000, 40),
}


def _fila(pid) -> str:
    nombre, _equipo, valor, codigo = JUGADORES[pid]
    slug = nombre.lower().replace(" ", "-")
    return (f'<div class="jugador_{pid % 9973} jugador tipo_lista" '
            f'data-nombre="{slug}" data-probabilidad="70%" data-jerarquia="40" '
            f'data-estado="{codigo}" data-sancionado="0" data-apercibido="{int(codigo % 10 == 1)}" '
            f'data-situacion="0" data-totalminutosjugados="900" data-forma_value="1.3" '
            f'data-valor-biwenger="{valor}" data-valor-diff-biwenger="0" data-rival="DEP" '
            f'data-rival_dif_index="3" data-locvis="Casa">'
            f'<span class="nombre">{nombre}</span>'
            f'<span class="text-truncate ml-2">Importante</span></div>')


def la_pagina(equipo, vacia=False) -> str:
    filas = "" if vacia else "".join(
        _fila(pid) for pid, j in JUGADORES.items() if EQUIPOS[j[1]] == equipo)
    return ('<html><body><section class="mod alineacion_wrapper">'
            '<h2 class="lineup-title"><span class="posible">Posible alineación</span>'
            '<span class="jornada_label">J</span><span class="jornada">18</span></h2>'
            f'</section>{filas}</body></html>')


def la_confirmada_vacia(jornada=18) -> str:
    """La CONFIRMADA de la jornada (la seccion con `past`, su cabecera y su
    selector) sin ni una fila de jugador: un HTML nuevo solo en la
    confirmada."""
    return ('<html><body><section class="mod alineacion_wrapper past" data-equipo="22">'
            f'<h2 class="lineup-title"><span class="jornada">{jornada}</span></h2>'
            '<select class="past-alineaciones">'
            f'<option data-jornada="{jornada}" selected>J{jornada}</option></select>'
            '</section></body></html>')


def la_foto(ids=None, mercado=()) -> dict:
    ids = list(JUGADORES) if ids is None else list(ids)
    ficha = lambda p: {"id": p, "name": JUGADORES[p][0], "teamID": JUGADORES[p][1],   # noqa: E731
                       "price": JUGADORES[p][2], "status": "ok"}
    return {
        "my_team": [ficha(p) for p in ids if p not in mercado],
        "market": {"sales": [{"player": ficha(p), "price": JUGADORES[p][2]} for p in mercado]},
        "catalog": {"data": {
            "players": {str(p): ficha(p) for p in JUGADORES},
            "teams": {str(t): {"id": t, "name": n} for t, n in EQUIPOS.items()},
        }},
    }


def _tablero_viejo(jornada=18, horas=30.0, ids=(33901, 33474, 40001)) -> dict:
    hecho = (AHORA - timedelta(hours=horas)).isoformat()
    return {
        "version": "V12.0", "updated_at": hecho, "matchday": jornada,
        "metadata": {"targets": len(ids), "matched": len(ids), "errors": []},
        "teams": {"Celta": {"coach": "Claudio Giráldez"}},
        "players": [{"player_id": p, "player_name": JUGADORES[p][0],
                     "team": EQUIPOS[JUGADORES[p][1]], "scope": "ROSTER",
                     "starter_probability": 60.0, "ff": {"id": p, "slug": "x"},
                     "availability": {"code": 0, "label": "DISPONIBLE", "can_play": True}}
                    for p in ids],
        "plantillas": {"Celta": {"at": hecho, "players": []}},
        "cache": {"status": "REFRESHED", "age_seconds": 0.0, "ttl_seconds": 1800,
                  "error": None},
    }


def _completar():
    return la_foto([33901, 33474, 40001], mercado=(40003,)) | {
        "my_team": la_foto([33901, 33474, 40001])["my_team"]}


# (nombre, foto, tablero de antes, paginas {equipo: "ok"|"vacia"|"error"}, kwargs)
ESCENARIOS = [
    ("todo_bien_sin_cache", la_foto(), None, {}, {}),
    ("hit", la_foto([33901, 33474, 40001]), _tablero_viejo(horas=0.2), {}, {}),
    ("completa", _completar(), _tablero_viejo(horas=0.2), {}, {}),
    ("todas_vacias_con_cache", la_foto(), _tablero_viejo(horas=30),
     {"Celta": "vacia", "Getafe": "vacia", "Sevilla": "vacia"}, {}),
    ("una_vacia_y_un_error", la_foto(), _tablero_viejo(horas=30),
     {"Getafe": "vacia", "Sevilla": "error"}, {}),
    ("todas_vacias_sin_cache", la_foto(), None,
     {"Celta": "vacia", "Getafe": "vacia", "Sevilla": "vacia"}, {}),
    ("todas_vacias_otra_jornada", la_foto(), _tablero_viejo(jornada=17, horas=30),
     {"Celta": "vacia", "Getafe": "vacia", "Sevilla": "vacia"}, {}),
    ("todas_con_error_con_cache", la_foto(), _tablero_viejo(horas=30),
     {"Celta": "error", "Getafe": "error", "Sevilla": "error"}, {}),
    ("sin_objetivos_con_cache", {}, _tablero_viejo(horas=30), {}, {}),
    ("sin_objetivos_sin_cache", {}, None, {}, {}),
    ("completa_con_la_nueva_vacia", _completar(), _tablero_viejo(horas=0.2),
     {"Sevilla": "vacia"}, {}),
    ("tablero_de_cero_viejo", la_foto(), _tablero_viejo(horas=30, ids=()), {"Getafe": "vacia"}, {}),
    ("forzado", la_foto(), _tablero_viejo(horas=0.2), {}, {"force": True}),
]

POR_NOMBRE = {e[0]: e for e in ESCENARIOS}


def refrescar(modulo, foto, antes, paginas, **kwargs):
    """`refresh_board` sin red, con el reloj en `AHORA` y el tablero en una
    carpeta temporal. Devuelve (lo devuelto, lo que queda en el disco o
    None, las paginas pedidas)."""
    original = (modulo.BOARD_FILE, modulo.fetch, modulo.load_absences, modulo.datetime)
    pedidas = []

    def fetch(session, url):
        equipo = next((e for e, s in SLUG.items() if url.endswith("/" + s)), None)
        pedidas.append(equipo)
        modo = paginas.get(equipo, "ok")
        if modo == "error":
            raise RuntimeError(f"HTTP 503 en {equipo}")
        if modo == "confirmada_vacia":
            return la_confirmada_vacia()
        return la_pagina(equipo, vacia=(modo == "vacia"))

    with tempfile.TemporaryDirectory() as carpeta:
        modulo.BOARD_FILE = Path(carpeta) / "board.json"
        if antes is not None:
            modulo.BOARD_FILE.write_text(json.dumps(antes), encoding="utf-8")
        modulo.fetch = fetch
        modulo.load_absences = lambda session, matchday: ({}, {"injuries": 0})
        modulo.datetime = _Reloj
        try:
            kwargs.setdefault("ttl_seconds", 1800)
            devuelto = modulo.refresh_board(foto, 18, session=object(), **kwargs)
            en_disco = (json.loads(modulo.BOARD_FILE.read_text(encoding="utf-8"))
                        if modulo.BOARD_FILE.exists() else None)
            # Ni un temporal del aviso olvidado en la carpeta.
            sobras = [p.name for p in Path(carpeta).iterdir() if p.name != "board.json"]
            assert not sobras, sobras
            return devuelto, en_disco, pedidas
        finally:
            modulo.BOARD_FILE, modulo.fetch, modulo.load_absences, modulo.datetime = original


def _sin_el_aviso(tablero):
    if isinstance(tablero, dict):
        return {k: v for k, v in tablero.items() if k != "aviso_del_refresco"}
    return tablero


def huella_del_refresco(modulo=ff, puestos=()):
    salida = []
    entorno = {k: ("1" if k in puestos else None) for k in INTERRUPTORES_DEL_TABLERO}
    with _Entorno(**entorno):
        for nombre, foto, antes, paginas, kwargs in ESCENARIOS:
            devuelto, en_disco, pedidas = refrescar(modulo, foto, antes, paginas, **kwargs)
            salida.append([nombre, _sin_el_aviso(devuelto), _sin_el_aviso(en_disco), pedidas])
    return _sha(salida)


def _escenario(nombre):
    _n, foto, antes, paginas, kwargs = POR_NOMBRE[nombre]
    return refrescar(ff, foto, antes, paginas, **kwargs)


# ------------------------------------------------------------------
# 1. UN LECTOR, SU FRASE, EL INVENTARIO, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_un_lector_su_frase_y_la_verja():
    assert F.ENV == ENV
    with _Entorno(**{ENV: None}):
        assert F.activa() is False
    for v in ("", "0", "no", "false", "off", "2"):
        with _Entorno(**{ENV: v}):
            assert F.activa() is False, v
    for v in ("1", "true", "si", "yes", " TRUE ", "Si", "sí", "on", " On "):
        with _Entorno(**{ENV: v}):
            assert F.activa() is True, v
    # El patron de la casa, con el conjunto de `los_interruptores_de_produccion`.
    fuente = inspect.getsource(F.activa)
    assert 'str(os.environ.get(ENV, "")).strip().lower() in {' in fuente, fuente
    assert '"1", "true", "yes", "si", "sí", "on"' in fuente, fuente
    from src.telemetry.el_tablon import QUE_HACE
    frase = QUE_HACE.get(ENV) or ""
    assert len(frase) > 200, frase
    for trozo in ("sin ni una fila", "VACIO", "24 h", "55 minutos", "2 horas antes"):
        assert trozo in frase, (trozo, frase)
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if camino.name != "el_tablon.py" and ENV in camino.read_text(errors="ignore"):
            lectores.append(camino.name)
    assert lectores == ["ff_se_ve_si_falla.py"], lectores
    # En el inventario: `inventario()` pasa `lectores` por cada fichero de
    # `ficheros()`, asi que con el modulo dentro y su lectura, el
    # interruptor esta. Sin recorrer el repo entero (el inventario entero
    # son unos 14 s, y la verja corre en cada vuelta de produccion).
    from scripts.los_interruptores import ficheros, lectores as cuando_se_lee
    ruta = RAIZ / "src" / "intelligence" / "ff_se_ve_si_falla.py"
    assert cuando_se_lee(ruta).get(ENV) == "AL_LLAMARSE", cuando_se_lee(ruta)
    assert ruta.resolve() in {f.resolve() for f in ficheros()}
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_ff_se_ve_si_falla_v1"' in verja
    # La opcion nueva de `calculate_refresh_seconds` nace sin efecto.
    firma = inspect.signature(calculate_refresh_seconds).parameters
    assert firma["para_ff"].default is False
    assert firma["segundos_al_primer_partido"].default is None
    assert firma["horas_a_la_ronda"].default is None


def test_nace_apagado_no_va_en_el_yaml():
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: ni la linea env ni un comentario que lo nombre"


# ------------------------------------------------------------------
# 2. APAGADO = MAIN
# ------------------------------------------------------------------

def test_apagado_la_huella_de_main():
    for valor in (None, "", "0", "no", "off"):
        with _apagado(valor):
            assert huella_del_ttl() == HUELLA_DE_MAIN["ttl"], valor
            assert huella_de_la_clasificacion() == HUELLA_DE_MAIN["clasificacion"], valor
            assert huella_del_lookup() == HUELLA_DE_MAIN["lookup"], valor
    with _apagado():
        assert huella_del_refresco() == HUELLA_DE_MAIN["refresco"]
        assert huella_del_refresco(puestos=INTERRUPTORES_DEL_TABLERO[:2]) == \
            HUELLA_DE_MAIN["refresco_con_pagina_y_sin_dato"]


def test_apagado_el_ttl_para_ff_es_el_de_siempre():
    """Con `para_ff` y lo que se le pase, apagado sale lo de main (la misma
    huella), y no se mira el calendario."""
    g = random.Random(11)
    with _apagado():
        lista = [calculate_refresh_seconds(
            s, para_ff=True,
            segundos_al_primer_partido=g.choice((None, -60, 600, 5_000, 86_400)),
            horas_a_la_ronda=g.choice((None, 0.5, 1.9, 2.1, 30.0)))
            for s in los_segundos()]
        assert _sha(lista) == HUELLA_DE_MAIN["ttl"]
        mirado = []
        import src.analysis.la_proxima_jornada as P
        viejo = P.horas_al_proximo_cierre
        try:
            P.horas_al_proximo_cierre = lambda *a, **k: mirado.append(1) or 1.0
            assert calculate_refresh_seconds(20 * 3_600, para_ff=True) == 1_800
        finally:
            P.horas_al_proximo_cierre = viejo
        assert mirado == [], "apagado no mira el calendario"


# ------------------------------------------------------------------
# 3. SOLO INFORMA, SIN INTERRUPTOR
# ------------------------------------------------------------------

def test_el_respaldo_se_apunta_sin_tocar_los_jugadores():
    """El 22/12 (las paginas sin filas) y los otros respaldos: lo devuelto
    lleva el aviso, con el interruptor y sin el. El fichero lo lleva SOLO
    con el interruptor (y nada mas cambia); apagado, el fichero es el de
    main byte a byte (arreglo de la revision del 30/12)."""
    for entorno in (_apagado, _encendido):
        for nombre in ("todas_vacias_con_cache", "todas_con_error_con_cache",
                       "sin_objetivos_con_cache", "todas_vacias_otra_jornada",
                       "completa_con_la_nueva_vacia"):
            with entorno():
                devuelto, en_disco, _ = _escenario(nombre)
            antes = POR_NOMBRE[nombre][2]
            aviso = devuelto.get("aviso_del_refresco")
            assert aviso, (nombre, devuelto)
            if entorno is _apagado:
                # Apagado, el fichero ni se toca: el de antes, sin el aviso.
                assert en_disco == antes, (nombre, en_disco.get("aviso_del_refresco"))
            else:
                assert en_disco.get("aviso_del_refresco") == aviso, (nombre, en_disco)
            # Lo demas del fichero, tal cual: jugadores, hora, cache.
            assert _sin_el_aviso(en_disco) == antes, nombre
            assert en_disco["updated_at"] == antes["updated_at"]
            assert en_disco["players"] == antes["players"]
            assert en_disco["cache"] == antes["cache"]
            # Lo devuelto lleva el aviso, y su estado es el de main.
            assert aviso["estado"] == devuelto["cache"]["status"], (nombre, aviso)
            assert aviso["at"] == AHORA.isoformat()
            assert aviso["tablero_de"] == antes["updated_at"]
            assert aviso["jornada_pedida"] == 18
            assert aviso["jugadores_sin_tocar"] == len(antes["players"])
            assert aviso["motivo"] == devuelto["cache"]["error"].split(" El tablero anterior")[0]
    # Los errores de ESTA vuelta van en el aviso (el tablero viejo trae los suyos).
    with _apagado():
        devuelto, en_disco, _ = _escenario("todas_con_error_con_cache")
    assert devuelto["aviso_del_refresco"]["n_errores"] == 3
    assert devuelto["metadata"]["errors"] == []          # los del tablero viejo, como en main
    assert "HTTP 503 en Celta" in devuelto["aviso_del_refresco"]["errores"][0]
    assert "aviso_del_refresco" not in en_disco
    with _encendido():
        devuelto, en_disco, _ = _escenario("todas_con_error_con_cache")
    assert en_disco["aviso_del_refresco"]["n_errores"] == 3
    assert "HTTP 503 en Celta" in en_disco["aviso_del_refresco"]["errores"][0]


def test_un_refresco_bueno_quita_el_aviso():
    with _encendido():
        _d, en_disco, _ = _escenario("todas_vacias_con_cache")
    assert en_disco.get("aviso_del_refresco")
    # La vuelta siguiente FF vuelve: se reescribe entero y sin aviso (con
    # el interruptor y sin el: si se apago entre medias, tambien se quita).
    for entorno in (_encendido, _apagado):
        with entorno():
            devuelto, despues, _ = refrescar(ff, la_foto(), en_disco, {})
        assert devuelto["cache"]["status"] == "REFRESHED"
        assert "aviso_del_refresco" not in despues and "aviso_del_refresco" not in devuelto
        assert despues["updated_at"] == AHORA.isoformat()


def test_apuntar_el_aviso_no_rompe_nada():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "board.json"
        assert F.apuntar_el_aviso(ruta, {"x": 1}) is False           # sin fichero
        assert not ruta.exists()
        ruta.write_text("{roto", encoding="utf-8")
        assert F.apuntar_el_aviso(ruta, {"x": 1}) is False           # basura
        assert ruta.read_text(encoding="utf-8") == "{roto"
        ruta.write_text("[1, 2]", encoding="utf-8")
        assert F.apuntar_el_aviso(ruta, {"x": 1}) is False           # no es un tablero
        tablero = _tablero_viejo()
        ruta.write_text(json.dumps(tablero), encoding="utf-8")
        assert F.apuntar_el_aviso(ruta, {"x": 1}) is True
        leido = json.loads(ruta.read_text(encoding="utf-8"))
        assert leido == {**tablero, "aviso_del_refresco": {"x": 1}}
        assert sorted(p.name for p in Path(carpeta).iterdir()) == ["board.json"]
        assert F.apuntar_el_aviso(None, {}) is False
        assert F.apuntar_el_aviso(Path(carpeta), {}) is False        # una carpeta
        # Los permisos del fichero, los de antes (el temporal nace 0600).
        for modo in (0o644, 0o664, 0o600):
            os.chmod(ruta, modo)
            assert F.apuntar_el_aviso(ruta, {"modo": modo}) is True
            assert (ruta.stat().st_mode & 0o777) == modo, oct(ruta.stat().st_mode)
        assert sorted(p.name for p in Path(carpeta).iterdir()) == ["board.json"]


def _el_starter(devuelto):
    """Lo que `refresh_starter_intelligence` sacaria de `devuelto`."""
    meta = devuelto.get("metadata") or {}
    return {
        "status": (devuelto.get("cache") or {}).get("status"),
        "matchday": devuelto.get("matchday"),
        "matched": meta.get("matched"), "targets": meta.get("targets"),
        "errors": meta.get("errors") or [],
        "error": (devuelto.get("cache") or {}).get("error"),
        "updated_at": devuelto.get("updated_at"),
        "aviso": devuelto.get("aviso_del_refresco"),
    }


def test_el_parte_y_sus_lineas():
    with _apagado():
        bueno, _e, _p = _escenario("todo_bien_sin_cache")
        parte = F.el_parte(_el_starter(bueno), ahora=AHORA)
        assert parte["ok"] is True and parte["status"] == "REFRESHED", parte
        assert parte["edad_horas"] == 0.0 and parte["matched"] == 6
        lineas = F.las_lineas(parte)
        assert lineas[1].startswith("Pronostico de titularidad (FF): REFRESHED · jornada 18 · 6/6")
        assert len(lineas) == 2, lineas
        assert "aviso_de_edad" not in parte                         # apagado, ni la clave

        malo, _e, _p = _escenario("todas_con_error_con_cache")
        parte = F.el_parte(_el_starter(malo), ahora=AHORA)
        assert parte["ok"] is False and parte["status"] == "STALE_FALLBACK"
        assert parte["aviso"]["n_errores"] == 3 and parte["edad_horas"] == 30.0
        texto = "\n".join(F.las_lineas(parte))
        assert "AVISO: FF no se ha refrescado bien en esta vuelta (STALE_FALLBACK)" in texto
        assert "Se sigue con el tablero de 26/12 12:07" in texto, texto
        assert "Errores (3): Celta: RuntimeError: HTTP 503 en Celta" in texto, texto

        # Un HIT con el aviso de una vuelta de antes en el fichero: el aviso
        # no es de esta vuelta.
        viejo = {"status": "HIT", "matched": 3, "targets": 3, "errors": [], "error": None,
                 "updated_at": AHORA.isoformat(), "aviso": {"estado": "STALE_FALLBACK"}}
        parte = F.el_parte(viejo, ahora=AHORA)
        assert parte["ok"] is True and parte["aviso"] is None

        # Un HIT cuyo tablero trae errores (de su refresco, no de esta
        # vuelta): se dice asi, y no quita el ok de la vuelta.
        hit = F.el_parte({"status": "HIT", "matched": 3, "targets": 3, "error": None,
                          "errors": ["Celta: RuntimeError: HTTP 503 en Celta"],
                          "updated_at": (AHORA - timedelta(minutes=20)).isoformat()},
                         ahora=AHORA)
        assert hit["ok"] is True and hit["errores_del_tablero"] is True, hit
        texto = "\n".join(F.las_lineas(hit))
        assert "no se ha refrescado bien en esta vuelta" not in texto, texto
        assert ("AVISO: el tablero en uso (de 27/12 17:47) trae 1 errores de su refresco; "
                "en esta vuelta no se ha bajado FF. (1): Celta: RuntimeError") in texto, texto
        # TOPPED_UP con una pagina con error EN ESTA vuelta: si cuenta.
        topped = F.el_parte({"status": "TOPPED_UP", "error": None,
                             "errors": ["Sevilla: HTTP 503"],
                             "updated_at": AHORA.isoformat()}, ahora=AHORA)
        assert topped["ok"] is False and topped["errores_del_tablero"] is False
        texto = "\n".join(F.las_lineas(topped))
        assert "AVISO: el refresco de FF de esta vuelta (TOPPED_UP) tuvo 1 paginas con error." \
            in texto, texto
        assert "Errores (1): Sevilla: HTTP 503" in texto, texto
        assert "no se ha refrescado bien" not in texto, texto

        # STALE_WRONG_MATCHDAY: no se usa ningun pronostico (no «se sigue
        # con el tablero de...»).
        otra, _e, _p = _escenario("todas_vacias_otra_jornada")
        assert otra["players"] == [] and otra["cache"]["status"] == "STALE_WRONG_MATCHDAY"
        texto = "\n".join(F.las_lineas(F.el_parte(_el_starter(otra), ahora=AHORA)))
        assert "Se sigue con el tablero" not in texto, texto
        assert ("No se usa ningun pronostico: el tablero que hay es de la jornada 17 "
                "(de 26/12 12:07) y esta vuelta pide la 18.") in texto, texto
        assert "Paginas de FF sin ni una fila (3): Celta, Getafe, Sevilla" in texto, texto

        fallo = F.el_parte({"status": "FAILED", "matched": None, "targets": None,
                            "error": "ValueError: x"}, ahora=AHORA)
        assert fallo["ok"] is False
        assert "AVISO: FF no se ha refrescado bien en esta vuelta (FAILED): ValueError: x" in \
            "\n".join(F.las_lineas(fallo))
        assert F.el_parte(None) is None and F.las_lineas(None) == []
        # JSON de verdad: se guarda en el registro y en el estado de V10.
        json.dumps(F.el_parte(_el_starter(malo)))


def test_el_registro_de_la_vuelta():
    import src.autopilot as A
    viejo = (A.LOG_DIRECTORY, A.LOG_FILE)
    try:
        with tempfile.TemporaryDirectory() as carpeta:
            A.LOG_DIRECTORY, A.LOG_FILE = Path(carpeta), Path(carpeta) / "log.jsonl"
            resultado = {"decision": {"type": "HOLD"}, "state": {}}
            A.append_log("foto.json", resultado, None, "PRE_ACTION")
            parte = {"status": "STALE_FALLBACK", "ok": False, "error": "x"}
            A.append_log("foto.json", resultado, None, "PRE_ACTION", starter_refresh=parte)
            A.append_log("foto.json", resultado, None, "PRE_ACTION", starter_refresh=None)
            sin, con, otra = [json.loads(x) for x in A.LOG_FILE.read_text().splitlines()]
    finally:
        A.LOG_DIRECTORY, A.LOG_FILE = viejo
    assert "starter_refresh" not in sin and "starter_refresh" not in otra
    assert con["starter_refresh"] == parte
    quita = lambda r: {k: v for k, v in r.items() if k not in ("timestamp", "starter_refresh")}  # noqa: E731
    assert quita(sin) == quita(con) == quita(otra)
    # Con FF fallando en todas las paginas, el registro lleva los 5 primeros
    # errores (y los totales); el parte que se le pasa no se toca.
    errores = [f"Equipo {k}: HTTP 503 " + "x" * 200 for k in range(20)]
    grande = {"status": "STALE_FALLBACK", "ok": False, "errors": errores, "n_errors": 20,
              "aviso": {"estado": "STALE_FALLBACK", "errores": errores, "n_errores": 20,
                        "paginas_sin_filas": [f"Equipo {k}" for k in range(20)]}}
    copia = json.loads(json.dumps(grande))
    try:
        with tempfile.TemporaryDirectory() as carpeta:
            A.LOG_DIRECTORY, A.LOG_FILE = Path(carpeta), Path(carpeta) / "log.jsonl"
            A.append_log("foto.json", resultado, None, "PRE_ACTION", starter_refresh=grande)
            linea = A.LOG_FILE.read_text().splitlines()[0]
    finally:
        A.LOG_DIRECTORY, A.LOG_FILE = viejo
    registrado = json.loads(linea)["starter_refresh"]
    assert grande == copia, "el parte de la vuelta no se toca"
    assert registrado["errors"] == errores[:5] and registrado["n_errors"] == 20
    assert registrado["aviso"]["errores"] == errores[:5]
    assert registrado["aviso"]["n_errores"] == 20
    assert registrado["aviso"]["paginas_sin_filas"] == [f"Equipo {k}" for k in range(5)]
    assert F.para_el_registro(None) is None and F.para_el_registro("x") == "x"


def test_la_vuelta_lo_imprime_lo_apunta_y_lo_pasa():
    import src.autopilot as A
    fuente = inspect.getsource(A.run_cycle)
    assert "starter_refresh = el_refresco_de_ff(acquisition_board)" in fuente
    assert "print_starter_refresh(starter_refresh)" in fuente
    assert fuente.count("starter_refresh=\n                starter_refresh") + \
        fuente.count("starter_refresh=\n            starter_refresh") == 2, "las dos lineas del registro"
    assert '"starter_refresh":\n            starter_refresh' in fuente
    # `el_refresco_de_ff` con lo que cuelga del tablero de adquisicion.
    assert A.el_refresco_de_ff(None) is None
    assert A.el_refresco_de_ff({"available": False}) is None
    parte = A.el_refresco_de_ff({"starter_refresh": {"status": "HIT", "errors": []}})
    assert parte["status"] == "HIT" and parte["ok"] is True
    # Lo imprime sin lanzar, tambien con basura.
    with contextlib.redirect_stdout(io.StringIO()) as salida:
        A.print_starter_refresh(None)
        A.print_starter_refresh({"status": object()})
        A.print_starter_refresh(parte)
    assert "Pronostico de titularidad (FF): HIT" in salida.getvalue()
    # V10 lo guarda en su estado.
    import src.v10_full_autonomous_live as V
    assert "**_el_refresco_de_ff_de_la_vuelta(cycle)" in \
        inspect.getsource(V.run_full_autonomous_cycle)
    assert V._el_refresco_de_ff_de_la_vuelta({"starter_refresh": parte}) == \
        {"starter_refresh": parte}
    # Sin dato, ni la clave (el estado de V10 de siempre).
    assert V._el_refresco_de_ff_de_la_vuelta({"starter_refresh": "x"}) == {}
    assert V._el_refresco_de_ff_de_la_vuelta({}) == {}
    assert V._el_refresco_de_ff_de_la_vuelta(None) == {}


def test_refresh_starter_intelligence_pasa_la_hora_el_aviso_y_el_ttl():
    import src.autopilot as A
    import src.analysis.calendar_state as C
    llamadas = []
    tablero = _tablero_viejo()
    tablero["aviso_del_refresco"] = {"estado": "STALE_FALLBACK"}
    tablero["cache"] = {"status": "STALE_FALLBACK", "error": "x"}

    def espia(snapshot, jornada, **kwargs):
        llamadas.append(kwargs)
        return tablero

    # Ni el reloj ni el calendario de produccion: la proxima ronda, a la
    # hora que diga la prueba (`horas_al_proximo_cierre` es lo unico que
    # mira el TTL de FF fuera de lo que se le pasa).
    horas = []
    viejo = (C.build_calendar_state, ff.refresh_board, L._EXPECTED_MATCHDAY,
             P.horas_al_proximo_cierre)
    try:
        C.build_calendar_state = lambda snapshot: {
            "target_matchday": 18, "seconds_to_deadline": 20 * 3_600,
            "seconds_to_first_kickoff": 20 * 3_600 + 900}
        ff.refresh_board = espia
        P.horas_al_proximo_cierre = lambda *a, **k: horas[-1]
        horas.append(50.0)
        with _apagado():
            apagado = A.refresh_starter_intelligence({})
        with _encendido():
            encendido = A.refresh_starter_intelligence({})
        # Un aplazado a 1 h: las 2 h antes de una ronda, el de siempre.
        horas.append(1.0)
        with _encendido():
            A.refresh_starter_intelligence({})
    finally:
        C.build_calendar_state, ff.refresh_board = viejo[0], viejo[1]
        L.set_expected_matchday(viejo[2])
        P.horas_al_proximo_cierre = viejo[3]
    assert [x["ttl_seconds"] for x in llamadas] == \
        [1_800, F.TTL_MINIMO_SEGUNDOS, 1_800], llamadas
    for salida in (apagado, encendido):
        assert salida["status"] == "STALE_FALLBACK"
        assert salida["updated_at"] == tablero["updated_at"]
        assert salida["aviso"] == {"estado": "STALE_FALLBACK"}


def test_status_json_lleva_el_bloque():
    import src.telemetry.dashboard_state as D
    viejo = (D.FULL_AUTONOMOUS_STATUS, ff.BOARD_FILE)
    try:
        with tempfile.TemporaryDirectory() as carpeta:
            D.FULL_AUTONOMOUS_STATUS = Path(carpeta) / "v10.json"
            ff.BOARD_FILE = Path(carpeta) / "board.json"
            # Sin nada: AVISO (no hay tablero), sin lanzar.
            with _apagado():
                vacio = D._publicar_el_pronostico_de_ff({})["pronostico_de_ff"]
            assert vacio["nivel"] == "AVISO" and "no hay tablero" in vacio["texto"], vacio
            # El 22/12: la vuelta cayo al tablero de antes.
            tablero = _tablero_viejo(horas=120)
            tablero["aviso_del_refresco"] = F.el_aviso(
                "STALE_FALLBACK", "FutbolFantasy no devolvio ni un jugador emparejado.",
                ahora=AHORA, jornada=18, tablero=tablero, errores=["Celta: x"] * 20, paginas=0)
            ff.BOARD_FILE.write_text(json.dumps(tablero), encoding="utf-8")
            parte = F.el_parte({"status": "STALE_FALLBACK", "error": "FutbolFantasy no "
                                "devolvio ni un jugador emparejado.", "errors": [],
                                "updated_at": tablero["updated_at"],
                                "aviso": tablero["aviso_del_refresco"]}, ahora=AHORA)
            D.FULL_AUTONOMOUS_STATUS.write_text(json.dumps(
                {"timestamp": AHORA.isoformat(), "starter_refresh": parte}), encoding="utf-8")
            with _apagado():
                bloque = D._publicar_el_pronostico_de_ff({})["pronostico_de_ff"]
            assert bloque["nivel"] == "AVISO", bloque
            assert "dejo el pronostico en STALE_FALLBACK" in bloque["texto"], bloque["texto"]
            assert "20 paginas con error" in bloque["texto"], bloque["texto"]
            assert bloque["tablero"]["jugadores"] == 3
            assert bloque["tablero"]["cache_status"] == "REFRESHED"   # el fichero, tal cual
            assert bloque["tablero"]["aviso_del_refresco"]["n_errores"] == 20
            assert "aviso_de_edad" not in bloque["tablero"]          # apagado
            json.dumps(bloque)
            # FF bien: OK.
            bueno = _tablero_viejo(horas=0.5)
            ff.BOARD_FILE.write_text(json.dumps(bueno), encoding="utf-8")
            D.FULL_AUTONOMOUS_STATUS.write_text(json.dumps({"starter_refresh": {
                "status": "REFRESHED", "ok": True}}), encoding="utf-8")
            with _apagado():
                ok = D._publicar_el_pronostico_de_ff({})["pronostico_de_ff"]
            assert ok["nivel"] == "OK" and ok["texto"] is None, ok
    finally:
        D.FULL_AUTONOMOUS_STATUS, ff.BOARD_FILE = viejo
    assert "_publicar_el_pronostico_de_ff(dashboard)" in inspect.getsource(D.build_dashboard_state)


def _con_un_canterano(foto, equipo=11, pid=40099):
    """`foto` con un objetivo de mercado de `equipo` que FF no lista."""
    foto = json.loads(json.dumps(foto))
    canterano = {"id": pid, "name": "Canterano Sevillista", "teamID": equipo,
                 "price": 150_000, "status": "ok"}
    foto["market"] = {"sales": [{"player": canterano, "price": 150_000}]}
    foto["catalog"]["data"]["players"][str(pid)] = canterano
    return foto


def test_completar_sin_nuevos_no_es_un_aviso():
    """El tablero esta fresco (12 min) y hay en el mercado un canterano que
    FF no lista: `refresh_board` completa, no empareja a nadie y cae a
    STALE_FALLBACK como siempre. No ha fallado nada: ni aviso en el fichero,
    ni AVISO en el parte, ni en el panel. Con un error o una pagina sin
    filas al completar, si."""
    foto = _con_un_canterano(la_foto([33901, 33474, 40001]))
    fresco = _tablero_viejo(horas=0.2)
    for entorno in (_apagado, _encendido):
        with entorno():
            devuelto, en_disco, pedidas = refrescar(ff, foto, fresco, {})
            parte = F.el_parte(_el_starter(devuelto), ahora=AHORA)
            panel = F.el_bloque_del_panel({"starter_refresh": parte}, en_disco, ahora=AHORA)
        assert pedidas == ["Sevilla"], pedidas
        # Lo de main: STALE_FALLBACK con el tablero de la cache, y el fichero
        # tal cual (sin la clave del aviso).
        assert devuelto["cache"]["status"] == "STALE_FALLBACK", devuelto["cache"]
        assert _sin_el_aviso(devuelto)["players"] == fresco["players"]
        assert en_disco == fresco, en_disco.get("aviso_del_refresco")
        aviso = devuelto["aviso_del_refresco"]
        assert aviso["estado"] == F.ESTADO_COMPLETAR_SIN_NUEVOS and aviso["pendientes"] == 1
        assert parte["ok"] is True and parte["completar_sin_nuevos"] is True, parte
        assert parte["aviso"] is None
        texto = "\n".join(F.las_lineas(parte))
        assert "AVISO" not in texto, texto
        assert ("Al completar: 1 objetivos nuevos que FF no lista. Se sigue con el tablero "
                "de 27/12 17:55") in texto, texto
        assert panel["nivel"] == "OK" and panel["texto"] is None, panel
    # Con la pagina de Sevilla con error, o sin filas, si es un aviso (en lo
    # devuelto siempre; en el fichero, con el interruptor).
    for modo, campo in (("error", "n_errores"), ("vacia", "paginas_sin_filas")):
        with _encendido():
            _d, en_disco, _p = refrescar(ff, foto, fresco, {"Sevilla": modo})
        aviso = en_disco["aviso_del_refresco"]
        assert aviso["estado"] == "STALE_FALLBACK", (modo, aviso)
        assert _sin_el_aviso(en_disco) == fresco
        with _apagado():
            devuelto, en_disco, _p = refrescar(ff, foto, fresco, {"Sevilla": modo})
            parte = F.el_parte(_el_starter(devuelto), ahora=AHORA)
        assert devuelto["cache"]["status"] == "STALE_FALLBACK"
        aviso = devuelto["aviso_del_refresco"]
        assert aviso["estado"] == "STALE_FALLBACK" and aviso[campo], (modo, aviso)
        assert en_disco == fresco
        assert parte["ok"] is False and parte["completar_sin_nuevos"] is False
        assert "AVISO: FF no se ha refrescado bien en esta vuelta (STALE_FALLBACK)" in \
            "\n".join(F.las_lineas(parte))


def test_otra_jornada_dice_que_no_hay_pronostico():
    """STALE_WRONG_MATCHDAY: el panel dice que no se usa ningun pronostico,
    no que se sigue con el tablero de antes. (Lo que el panel lee del aviso
    del fichero va con el interruptor, que es quien lo apunta; apagado, el
    panel lo dice por el parte de la vuelta.)"""
    with _apagado():
        devuelto, en_disco, _p = _escenario("todas_vacias_otra_jornada")
        parte = F.el_parte(_el_starter(devuelto), ahora=AHORA)
        panel = F.el_bloque_del_panel(
            {"timestamp": AHORA.isoformat(), "starter_refresh": parte}, en_disco, ahora=AHORA)
    assert devuelto["players"] == []
    assert panel["nivel"] == "AVISO" and "STALE_WRONG_MATCHDAY" in panel["texto"], panel
    assert "se sigue con el tablero" not in panel["texto"], panel["texto"]
    with _encendido():
        devuelto, en_disco, _p = _escenario("todas_vacias_otra_jornada")
        parte = F.el_parte(_el_starter(devuelto), ahora=AHORA)
        panel = F.el_bloque_del_panel(
            {"timestamp": AHORA.isoformat(), "starter_refresh": parte}, en_disco, ahora=AHORA)
    assert "se sigue con el tablero" not in panel["texto"], panel["texto"]
    # (Encendido las tres vacias ya van como errores.)
    assert ("FF no se pudo refrescar (STALE_WRONG_MATCHDAY, 3 paginas con error) y no se "
            "usa ningun pronostico: el tablero que hay es de la jornada 17 (de 26/12 12:07) "
            "y se pedia la 18") in panel["texto"], panel["texto"]
    # Encendido, la edad de un tablero que no se usa no cuenta.
    with _encendido():
        devuelto, en_disco, _p = _escenario("todas_vacias_otra_jornada")
        parte = F.el_parte(_el_starter(devuelto), ahora=AHORA)
        panel = F.el_bloque_del_panel({"starter_refresh": parte}, en_disco, ahora=AHORA)
        texto = "\n".join(F.las_lineas(parte))
    assert parte["aviso_de_edad"] is None and "puede ser viejo" not in texto, texto
    assert panel["tablero"]["aviso_de_edad"] is None and "puede ser viejo" not in panel["texto"]
    assert "no se usa ningun pronostico" in panel["texto"], panel["texto"]
    # Con la misma jornada, el de siempre (el aviso del fichero, encendido:
    # las tres vacias ya van como errores).
    with _encendido():
        devuelto, en_disco, _p = _escenario("todas_vacias_con_cache")
        panel = F.el_bloque_del_panel({}, en_disco, ahora=AHORA)
    assert "(STALE_FALLBACK, 3 paginas con error) y se sigue con el tablero de 26/12 12:07" \
        in panel["texto"], panel["texto"]
    # Una vuelta que refresco salvo una pagina: el panel lo dice una vez.
    with _apagado():
        devuelto, en_disco, _p = _escenario("una_vacia_y_un_error")
        parte = F.el_parte(_el_starter(devuelto), ahora=AHORA)
        panel = F.el_bloque_del_panel({"starter_refresh": parte}, en_disco, ahora=AHORA)
    assert panel["texto"] == "Pronostico de FF: 1 paginas con error en el ultimo refresco.", \
        panel["texto"]


# ------------------------------------------------------------------
# 4. CON EL INTERRUPTOR
# ------------------------------------------------------------------

def test_la_pagina_sin_filas_es_un_error():
    with _apagado():
        a, a_disco, _ = _escenario("una_vacia_y_un_error")
    with _encendido():
        e, e_disco, _ = _escenario("una_vacia_y_un_error")
    # Apagado: Getafe vacia no dice nada; solo el error de Sevilla.
    assert len(a["metadata"]["errors"]) == 1 and a["metadata"]["team_pages"] == 2
    assert "Getafe" in a["plantillas"]
    # Encendido: Getafe es un error, no cuenta como pagina y no deja plantilla.
    errores = e["metadata"]["errors"]
    assert len(errores) == 2, errores
    assert any(x.startswith("Getafe: la pagina de FF llego sin ni una fila") for x in errores)
    assert e["metadata"]["team_pages"] == 1 and "Getafe" not in e["plantillas"]
    assert e["cache"]["status"] == "REFRESHED"
    # Los jugadores de Celta, los mismos.
    assert [p["player_id"] for p in e["players"]] == [p["player_id"] for p in a["players"]]
    assert e_disco["metadata"]["errors"] == errores
    # El 22/12: las tres vacias, tres errores en el aviso del fichero.
    with _encendido():
        d, disco, _ = _escenario("todas_vacias_con_cache")
    assert d["cache"]["status"] == "STALE_FALLBACK"
    assert disco["aviso_del_refresco"]["n_errores"] == 3
    assert disco["aviso_del_refresco"]["paginas_leidas"] == 0
    assert all("sin ni una fila" in x for x in disco["aviso_del_refresco"]["errores"])
    assert disco["players"] == POR_NOMBRE["todas_vacias_con_cache"][2]["players"]


def test_la_confirmada_vacia_no_da_el_ultimo_dato():
    """Con EL QUE SE QUEDA SIN DATO (encendido en produccion): si FF sirve la
    CONFIRMADA de la jornada sin filas (un HTML nuevo solo en la
    confirmada), la pagina es un error con el interruptor, pero la regla
    «nunca el ultimo dato con la confirmada de esta jornada» la sigue
    viendo: al jugador de nuestro once no se le copia la ficha de la
    manana (el fallo de Cabrera del 04/12). Igual que apagado."""
    foto = la_foto([33901, 33474, 40001])
    foto["user_lineup"] = {"lineup": {"type": "4-4-2", "players": [
        {"id": p} for p in (33901, 33474, 40001)]}}
    # El tablero de esta manana (mismo dia de Madrid), con 40001 al 60 %.
    manana = _tablero_viejo(horas=2)
    salidas = {}
    for nombre, entorno in (("apagado", _apagado), ("encendido", _encendido)):
        for cada_pagina in (None, "1"):
            with entorno(BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO="1",
                         BORDALAS_LA_JORNADA_DE_CADA_PAGINA=cada_pagina):
                devuelto, _d, _p = refrescar(ff, foto, manana, {"Getafe": "confirmada_vacia"})
            salidas[(nombre, cada_pagina)] = devuelto
    for (nombre, cada_pagina), devuelto in salidas.items():
        ids = {x["player_id"] for x in devuelto["players"]}
        assert 40001 not in ids, (nombre, cada_pagina, ids)
        sin_dato = devuelto["metadata"]["sin_dato"]
        assert sin_dato["sin_resolver"] == ["Mauro Arambarri"], (nombre, cada_pagina, sin_dato)
        assert sin_dato["el_ultimo_dato_del_dia"] == [], (nombre, cada_pagina, sin_dato)
        assert devuelto["cache"]["status"] == "REFRESHED"
    # Encendido, ademas, la confirmada vacia es un error y no cuenta.
    for cada_pagina in (None, "1"):
        e = salidas[("encendido", cada_pagina)]
        assert any(x.startswith("Getafe: la pagina de FF llego sin ni una fila")
                   for x in e["metadata"]["errors"]), e["metadata"]["errors"]
        assert "Getafe" not in e["plantillas"] and e["metadata"]["team_pages"] == 1
        a = salidas[("apagado", cada_pagina)]
        assert a["metadata"]["errors"] == [] and a["metadata"]["team_pages"] == 2


def test_el_tablero_vacio_no_sale_refreshed():
    with _apagado():
        a, a_disco, _ = _escenario("todas_vacias_sin_cache")
    with _encendido():
        e, e_disco, _ = _escenario("todas_vacias_sin_cache")
    assert a["cache"]["status"] == "REFRESHED" and a_disco["players"] == []   # el fallo
    assert e["cache"]["status"] == F.ESTADO_VACIO == e_disco["cache"]["status"]
    assert "no REFRESHED" in e["cache"]["error"] and "3 paginas con error" in e["cache"]["error"]
    assert e["players"] == e_disco["players"] == []
    # Nadie decide distinto: el lookup de los dos esta vacio.
    with _encendido():
        assert L.build_starter_lookup(e_disco) == {}
    with _apagado():
        assert L.build_starter_lookup(a_disco) == {}
    # Con jugadores, el estado de siempre.
    with _encendido():
        bien, _d, _p = _escenario("todo_bien_sin_cache")
    assert bien["cache"]["status"] == "REFRESHED"


def _sellos(tablero):
    viejo = L.BOARD_FILE
    try:
        with tempfile.TemporaryDirectory() as carpeta:
            L.BOARD_FILE = Path(carpeta) / "board.json"
            L.BOARD_FILE.write_text(json.dumps(tablero), encoding="utf-8")
            return L.board_stamps()
    finally:
        L.BOARD_FILE = viejo


def test_el_aviso_de_mas_de_24_h():
    """Lo dicen el parte de la vuelta (log y registro) y el panel. Solo
    avisa: el lookup y sus sellos son los de apagado."""
    tablero = _tablero_viejo(horas=24.1)
    with _apagado():
        sellos_off = _sellos(tablero)
        lookup_off = L.build_starter_lookup(tablero)
        parte_off = F.el_parte({"status": "HIT", "errors": [],
                                "updated_at": tablero["updated_at"]}, ahora=AHORA)
        panel_off = F.el_bloque_del_panel({"starter_refresh": parte_off}, tablero, ahora=AHORA)
    with _encendido():
        sellos_on = _sellos(tablero)
        lookup_on = L.build_starter_lookup(tablero)
        assert F.el_aviso_de_edad(tablero, AHORA)[0] == 24.1
        assert "tiene 24,1 h" in F.el_aviso_de_edad(tablero, AHORA)[1]
        assert F.el_aviso_de_edad(_tablero_viejo(horas=23.9), AHORA) == (23.9, None)
        assert F.el_aviso_de_edad({**tablero, "updated_at": None}, AHORA) == (None, None)
        assert "no dice cuando se bajo" in F.el_aviso_de_edad(
            {**tablero, "updated_at": "ayer"}, AHORA)[1]
        cinco = F.el_aviso_de_edad(_tablero_viejo(horas=5 * 24 + 4), AHORA)[1]
        parte = F.el_parte({"status": "HIT", "errors": [],
                            "updated_at": tablero["updated_at"]}, ahora=AHORA)
        panel = F.el_bloque_del_panel({"starter_refresh": parte}, tablero, ahora=AHORA)
        joven = F.el_parte({"status": "HIT", "errors": [], "updated_at":
                            _tablero_viejo(horas=23.9)["updated_at"]}, ahora=AHORA)
    # Los sellos y el lookup, los de siempre (nadie llevaba los sellos de
    # la edad a la pantalla: el aviso va por el parte y el panel).
    assert sellos_on == sellos_off and "aviso_de_edad" not in sellos_on
    assert lookup_on == lookup_off and len(lookup_on) == 3
    # El 22/12 a los 5 dias.
    assert "124,0 h" in cinco and "26/12" not in cinco
    # El parte de la vuelta.
    assert "aviso_de_edad" not in parte_off and parte_off["ok"] is True
    assert parte["ok"] is False and "24,1 h" in parte["aviso_de_edad"]
    assert any("AVISO: el tablero de FF tiene 24,1 h" in x for x in F.las_lineas(parte))
    assert joven["ok"] is True and joven["aviso_de_edad"] is None
    # El panel.
    assert panel_off["nivel"] == "OK" and "aviso_de_edad" not in panel_off["tablero"]
    assert panel["nivel"] == "AVISO" and "tiene 24,1 h" in panel["texto"], panel
    assert "tiene 24,1 h" in panel["tablero"]["aviso_de_edad"]
    # La cache del lookup se suelta al encenderlo o apagarlo.
    with _apagado():
        assert not any(x[0] == "ff_se_ve_si_falla" for x in L._files_key())
    with _encendido():
        assert any(x[0] == "ff_se_ve_si_falla" for x in L._files_key())


def test_los_estados_con_apercibido():
    with _apagado():
        a, _d, _p = _escenario("todo_bien_sin_cache")
    with _encendido():
        e, e_disco, _p = _escenario("todo_bien_sin_cache")
    por_id = lambda t: {p["player_id"]: p["availability"] for p in t["players"]}  # noqa: E731
    apagado, encendido = por_id(a), por_id(e)
    esperado = {33901: ("DISPONIBLE", True), 33474: ("DISPONIBLE", True),
                40001: ("TOCADO", True), 40002: ("DUDA", False),
                40003: ("LESIONADO", False), 40004: ("DUDA", False)}
    for pid, (etiqueta, puede) in esperado.items():
        assert (encendido[pid]["label"], encendido[pid]["can_play"]) == (etiqueta, puede), pid
    for pid in (33901, 40001, 40002, 40003):
        assert apagado[pid]["label"] == "SIN_CLASIFICAR" and apagado[pid]["can_play"] is False
        assert encendido[pid]["booked"] is True
    assert a["metadata"]["unknown_availability_codes"] == [1, 31, 41, 51]
    assert e["metadata"]["unknown_availability_codes"] == []
    # Los que no se saben siguen sin clasificar.
    with _encendido():
        for codigo in (2, 11, 21, 61, 101, 131, 151, 999):
            m, meta, equipo = las_fichas()[0]
            m = {**m, "record": {**m["record"], "availability_code": codigo}}
            disp = ff.build_player_entry(m, meta, equipo)["availability"]
            assert disp["label"] == "SIN_CLASIFICAR" and disp["can_play"] is False, codigo
    # Un tablero escrito antes de encenderlo: el lookup lo lee clasificado.
    with _encendido():
        lookup = L.build_starter_lookup(a)
    assert lookup[33901]["status"] == "DISPONIBLE" and lookup[33901]["can_play"] is True
    assert lookup[40002]["status"] == "DUDA" and lookup[40002]["can_play"] is False
    with _apagado():
        lookup = L.build_starter_lookup(a)
    assert lookup[33901]["status"] == "SIN_CLASIFICAR" and lookup[33901]["can_play"] is False
    # Lo que cambia en una decision: un Dios al 0 % con codigo 1 ya no se
    # sienta por «SIN_CLASIFICAR».
    from src.analysis.lineup_engine import god_is_ruled_out
    dios = {"starter_probability": 0.0, "availability": apagado[33901]}
    assert god_is_ruled_out(dios) == (True, "SIN_CLASIFICAR")
    with _encendido():
        assert god_is_ruled_out({**dios, "availability": F.la_disponibilidad(
            apagado[33901])}) == (False, None)
    # Nunca toca la de entrada.
    entrada = {"code": 1, "label": "SIN_CLASIFICAR", "can_play": False}
    with _encendido():
        F.la_disponibilidad(entrada)
    assert entrada == {"code": 1, "label": "SIN_CLASIFICAR", "can_play": False}


def _calendario(*rondas):
    """Un calendario de mentira: una jornada por (numero, [saques ISO])."""
    return {"matchdays": [
        {"matchday": j, "first_kickoff": saques[0],
         "matches": [{"kickoff": k, "home": f"L{j}{i}", "away": f"V{j}{i}"}
                     for i, k in enumerate(saques)]}
        for j, saques in rondas]}


def test_el_ttl_de_ff():
    h = 3_600
    with _encendido():
        ttl = lambda s, **k: calculate_refresh_seconds(s, para_ff=True, horas_a_la_ronda=k.pop("r", 50.0), **k)  # noqa: E731
        assert ttl(20 * h) == 55 * 60                    # 12-48 h: de 30 a 55 min
        assert ttl(5 * h) == 55 * 60                     # 2-12 h: de 20 a 55 min
        assert ttl(-3 * h) == 55 * 60                    # jornada en juego: de 20 a 55
        assert ttl(int(1.5 * h)) == 10 * 60              # las 2 h antes del cierre
        assert ttl(2 * h) == 10 * 60
        assert ttl(100 * h) == 2 * h and ttl(30 * 24 * h) == 6 * h and ttl(None) == 2 * h
        # Del cierre (saque - 15 min) al saque: por el saque.
        assert ttl(-5 * 60, segundos_al_primer_partido=10 * 60) == 20 * 60
        assert ttl(-5 * 60, segundos_al_primer_partido=2 * h + 1) == 55 * 60
        # Un aplazado o una fase a 1,5 h, aunque la jornada objetivo este lejos.
        assert ttl(20 * h, r=1.5) == 30 * 60
        assert ttl(20 * h, r=2.01) == 55 * 60
        # Sin `para_ff`, Jornada Perfecta y el multifuente: lo de siempre.
        assert calculate_refresh_seconds(20 * h) == 30 * 60
        # Con el calendario: la proxima ronda (un aplazado) a 1 h.
        cal = _calendario((18, ["2027-01-02T14:00:00+01:00"]),
                          (6, ["2026-12-27T19:07:00+01:00"]))
        assert F.el_ttl_de_ff(1_800, 20 * h, None, None, ahora=AHORA, calendario=cal) == 1_800
        cal = _calendario((18, ["2027-01-02T14:00:00+01:00"]))
        assert F.el_ttl_de_ff(1_800, 20 * h, None, None, ahora=AHORA, calendario=cal) == 3_300
        # Sin calendario legible: lo que se sepa del cierre y del saque.
        assert F.el_ttl_de_ff(1_800, 20 * h, None, None, ahora=AHORA, calendario={}) == 3_300
        assert F.el_ttl_de_ff(600, 3_000, None, None, ahora=AHORA, calendario={}) == 600
    # Propiedad: nunca por debajo del de siempre; dentro de la ventana, el de
    # siempre; fuera, 55 min como poco.
    g = random.Random(5)
    with _encendido():
        for s in los_segundos():
            k = g.choice((None, -60, 600, 5_000, 86_400))
            r = g.choice((0.5, 1.9, 2.1, 30.0, 200.0))
            antes = calculate_refresh_seconds(s)
            ahora = calculate_refresh_seconds(s, para_ff=True, segundos_al_primer_partido=k,
                                              horas_a_la_ronda=r)
            assert ahora >= antes, (s, k, r)
            if F.la_ventana_de_las_confirmadas(s, k, r):
                assert ahora == antes, (s, k, r)
            else:
                assert ahora == max(antes, 3_300), (s, k, r)


def test_vueltas_cada_hora_alrededor_de_una_jornada():
    """La J18 (sab 02/01 14:00 de Madrid) con las vueltas de `config/
    disparos.json` (las :07, mas las 04:45, 04:50 y 07:15) desde 48 h antes
    del cierre, y el tablero escrito 15 s despues de mirarlo. Con el TTL de
    siempre se baja FF en todas menos la de las 04:50. Con el de 55 min,
    tampoco en la de las 08:07 (52 min despues de la de las 07:15); las de
    las 2 h antes del saque (12:07 y 13:07) bajan igual que hoy, y el
    tablero con el que se decide nunca pasa de 55 min."""
    from src.analysis.la_proxima_jornada import horas_al_proximo_cierre

    madrid = F.MADRID
    saque = datetime(2027, 1, 2, 14, 0, tzinfo=madrid)
    cal = _calendario((18, [saque.isoformat(), "2027-01-04T21:00:00+01:00"]),
                      (19, ["2027-01-08T21:00:00+01:00"]))
    vueltas = []
    dia = datetime(2026, 12, 31, tzinfo=madrid)
    while dia < saque:
        for hora, minuto in ([(x, 7) for x in (0, 1, 2, 3)] + [(4, 45), (4, 50), (7, 15)]
                             + [(x, 7) for x in range(8, 24)]):
            t = dia.replace(hour=hora, minute=minuto)
            if saque - timedelta(hours=48) <= t < saque:
                vueltas.append(t)
        dia += timedelta(days=1)

    def simular(encendido):
        bajadas, escrito, edades = [], None, []
        with (_encendido() if encendido else _apagado()):
            for t in vueltas:
                ttl = calculate_refresh_seconds(
                    (saque - timedelta(minutes=15) - t).total_seconds(),
                    para_ff=True,
                    segundos_al_primer_partido=(saque - t).total_seconds(),
                    horas_a_la_ronda=horas_al_proximo_cierre(t, cal))
                if escrito is None or (t - escrito).total_seconds() >= ttl:
                    bajadas.append(t)
                    escrito = t + timedelta(seconds=15)
                    edades.append(0)
                else:
                    edades.append((t - escrito).total_seconds())
        return bajadas, edades

    (hoy, _), (nuevo, edades) = simular(False), simular(True)
    hhmm = lambda lista: [x.astimezone(madrid).strftime("%d %H:%M") for x in lista]  # noqa: E731
    assert hhmm(sorted(set(vueltas) - set(hoy))) == ["01 04:50", "02 04:50"], hhmm(hoy)
    assert hhmm(sorted(set(hoy) - set(nuevo))) == ["01 08:07", "02 08:07"], hhmm(nuevo)
    assert set(nuevo) <= set(hoy)
    for t in (datetime(2027, 1, 2, 12, 7, tzinfo=madrid), datetime(2027, 1, 2, 13, 7, tzinfo=madrid)):
        assert t in nuevo and t in hoy, t
    assert max(edades) < 55 * 60, max(edades)


# ------------------------------------------------------------------
# 5. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    basura = (None, 0, "x", [], {}, {"status": []}, {"errors": "x", "aviso": 3},
              {"updated_at": "nunca"}, object())
    for entorno in (_apagado, _encendido):
        with entorno():
            for b in basura:
                F.el_parte(b)
                F.las_lineas(b)
                F.las_lineas(F.el_parte(b))
                bloque = F.el_bloque_del_panel(b, b)
                assert bloque["nivel"] in ("OK", "AVISO")
                F.el_bloque_del_panel({"starter_refresh": b}, {"players": b, "metadata": b,
                                                               "cache": b, "aviso_del_refresco": b})
                assert F.la_disponibilidad(b) is b
                F.el_aviso_de_edad(b)
                F.el_aviso(b, b, tablero=b, errores=b)
                # Sin calendario de produccion (None lo es): ninguna prueba
                # mira la hora real.
                F.la_ventana_de_las_confirmadas(
                    b, b, b, calendario={} if b is None else b)
                F.la_edad_en_horas(b)
            assert F.el_ttl_de_ff("x", 20 * 3_600, horas_a_la_ronda=50) in ("x", 3_300)
            assert F.el_ttl_de_ff(None) is None
            assert calculate_refresh_seconds(20 * 3_600, para_ff=True,
                                             segundos_al_primer_partido="x",
                                             horas_a_la_ronda="y") in (1_800, 3_300)


# ------------------------------------------------------------------
# 6. NINGUNA PRUEBA DEPENDE DEL RELOJ NI DEL CALENDARIO DE PRODUCCION
# ------------------------------------------------------------------

def _calendario_a(minutos) -> dict:
    """Un calendario con una ronda que empieza `minutos` despues de `AHORA`
    (y otra a una semana)."""
    saque = AHORA + timedelta(minutes=minutos)
    return _calendario((18, [saque.isoformat(), (saque + timedelta(hours=26)).isoformat()]),
                       (19, [(saque + timedelta(days=7)).isoformat()]))


def test_ninguna_prueba_depende_del_reloj_ni_del_calendario():
    """La verja corre en cada vuelta de produccion despues de traer el
    calendario de verdad. Se pone la produccion en la peor hora: el reloj
    de `ff_se_ve_si_falla` (lo unico que mira la hora para el TTL de FF) en
    `AHORA` y un calendario de produccion de mentira con una ronda a 1 h y a
    100 min (las vueltas de las alineaciones confirmadas). Las demas pruebas
    siguen en verde y ninguna llama a `horas_al_proximo_cierre` sin
    calendario (es decir, con el de produccion), sea la hora que sea."""
    otras = [t for t in TESTS if t is not test_ninguna_prueba_depende_del_reloj_ni_del_calendario]
    assert len(otras) == len(TESTS) - 1
    viejo = (P.CALENDARIO, P.horas_al_proximo_cierre, F._ahora)
    sin_calendario = []

    def espia(ahora, ruta=None):
        if ruta is None:
            sin_calendario.append(ahora)
        return viejo[1](ahora, ruta)

    try:
        with tempfile.TemporaryDirectory() as carpeta:
            F._ahora = lambda ahora=None: viejo[2](AHORA if ahora is None else ahora)
            P.horas_al_proximo_cierre = espia
            for minutos in (60, 100):
                ruta = Path(carpeta) / f"laliga_calendar_{minutos}.json"
                ruta.write_text(json.dumps(_calendario_a(minutos)), encoding="utf-8")
                P.CALENDARIO = ruta
                # La trampa esta puesta: a esta hora, quien mire el calendario
                # de produccion ve una ronda a 2 h o menos y el TTL de FF se
                # queda en el de siempre.
                with _encendido():
                    assert 0 < P.horas_al_proximo_cierre(AHORA) <= 2
                    assert calculate_refresh_seconds(20 * 3_600, para_ff=True) == 1_800
                sin_calendario.clear()
                fallos = []
                for test in otras:
                    with _Entorno(**LIMPIO):
                        try:
                            test()
                        except Exception as error:      # noqa: BLE001
                            fallos.append(f"{test.__name__}: {type(error).__name__}: {error}")
                assert fallos == [], (minutos, fallos)
                assert sin_calendario == [], (minutos, len(sin_calendario))
    finally:
        P.CALENDARIO, P.horas_al_proximo_cierre, F._ahora = viejo


TESTS = [
    test_un_lector_su_frase_y_la_verja,
    test_nace_apagado_no_va_en_el_yaml,
    test_apagado_la_huella_de_main,
    test_apagado_el_ttl_para_ff_es_el_de_siempre,
    test_el_respaldo_se_apunta_sin_tocar_los_jugadores,
    test_un_refresco_bueno_quita_el_aviso,
    test_apuntar_el_aviso_no_rompe_nada,
    test_el_parte_y_sus_lineas,
    test_completar_sin_nuevos_no_es_un_aviso,
    test_otra_jornada_dice_que_no_hay_pronostico,
    test_el_registro_de_la_vuelta,
    test_la_vuelta_lo_imprime_lo_apunta_y_lo_pasa,
    test_refresh_starter_intelligence_pasa_la_hora_el_aviso_y_el_ttl,
    test_status_json_lleva_el_bloque,
    test_la_pagina_sin_filas_es_un_error,
    test_la_confirmada_vacia_no_da_el_ultimo_dato,
    test_el_tablero_vacio_no_sale_refreshed,
    test_el_aviso_de_mas_de_24_h,
    test_los_estados_con_apercibido,
    test_el_ttl_de_ff,
    test_vueltas_cada_hora_alrededor_de_una_jornada,
    test_con_basura_no_lanza,
    test_ninguna_prueba_depende_del_reloj_ni_del_calendario,
]


def main() -> None:
    fallos = 0
    with _Entorno(**LIMPIO):
        for test in TESTS:
            try:
                test()
                print(f"OK   {test.__name__}")
            except AssertionError as error:
                fallos += 1
                print(f"FALLA {test.__name__}: {error}")
            except Exception as error:              # noqa: BLE001
                fallos += 1
                print(f"FALLA {test.__name__}: {type(error).__name__}: {error}")
    print("=" * 60)
    print(f"{len(TESTS) - fallos}/{len(TESTS)} en verde")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
