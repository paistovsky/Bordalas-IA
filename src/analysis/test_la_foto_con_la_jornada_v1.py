"""
LA FOTO CON LA JORNADA (09/12/2026, V3). Guardias de
`BORDALAS_LA_FOTO_CON_LA_JORNADA` (`src/intelligence/archivo_diario.py`) y
de la medida de EL CERO DE FF en puntos (`scripts/la_prueba_del_once.py
--paginas de_la_foto`).

SINTOMA

    `BORDALAS_EL_CERO_DE_FF` se encendio el 09/12 sin su efecto en puntos
    medido. El 0,05 solo va al 0 % de FF de una pagina de la jornada que se
    alinea, y la foto de FF de la mañana (`la_titularidad_del_dia.jsonl`)
    no guarda de que jornada era cada pagina: la prueba hacia atras tenia
    que suponerlo (`--paginas`), y en J10-J15 ningun once cambiaba en
    ninguna de las suposiciones.

LO QUE SE FIJA

    1. Nace apagado, se lee al llamarse, nunca lanza, tiene un solo lector,
       su frase, esta en la verja y el inventario lo ve.
    2. Apagado, la linea del dia es la de siempre: ni una clave mas, y lo
       escrito es eso mismo.
    3. Puesto, la linea trae ademas la jornada de cada pagina (por equipo,
       los ids de cada pagina y las fichas sueltas) y las claves de siempre
       no cambian. Una linea ya entera no se reescribe por tenerlo.
    4. Lo que no se sabe no se adivina: sin marcas en el tablero, vacio; la
       plantilla de la cache sin su pagina, sin terna; la ficha suelta, con
       su marca; el equipo viejo, fuera; tipos raros, normalizados; con
       basura, no lanza.
    5. Con el tablero de verdad del 24/10 (`refresh_board` con LA JORNADA DE
       CADA PAGINA): Cardona al 0 % de la confirmada de la J10, en un
       tablero de la J11, sale de otra jornada; Jonny, de la suya; y cada
       ficha del tablero dice lo mismo en la foto.
    6. Los lectores de antes leen lo mismo.
    7. La prueba del once mide EL CERO DE FF en puntos con la foto: con la
       pagina de la ronda el once cambia y la diferencia son los puntos
       reales; con la de otra jornada, no; sin la terna de un jugador, no
       se sabe; con una foto de antes, se estima con el calendario y lo
       dice; y las lecturas de antes no traen el bloque nuevo.

Todo con datos de mentira, en carpetas temporales, sin red y sin leer el
estado. Cada prueba quita mientras corre los `BORDALAS_*` que no son suyos
(doctrina 104): el de la jornada de cada pagina lo pone y lo quita la
guardia del 24/10 que se reutiliza.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile

from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import src.intelligence.archivo_diario as A                         # noqa: E402

from src.analysis import test_la_titularidad_del_dia_v1 as T        # noqa: E402


ENV = "BORDALAS_LA_FOTO_CON_LA_JORNADA"

CLAVES_DE_SIEMPRE = [
    "dia", "at", "reset_at", "foto_at", "ff_at", "ff_at_por_equipo", "ff_jornada",
    "ff_cache", "ff_errores", "ff_viejos", "ff_motivo", "campos_ff", "campos_ff_sin_id",
    "ff", "ff_sin_id", "n_ff_leidos", "biwenger",
]

NUEVAS = ["campos_ff_pagina", "ff_pagina_por_equipo", "ff_ids_por_equipo", "ff_pagina"]


@contextmanager
def _solo(**puestos):
    """Mientras corre, ningun `BORDALAS_*` salvo los `puestos` (con None,
    quitado). Al salir, el entorno de antes, tal cual (doctrina 104)."""
    antes = {k: v for k, v in os.environ.items() if k.startswith("BORDALAS_")}
    try:
        for clave in antes:
            os.environ.pop(clave, None)
        for clave, valor in puestos.items():
            if valor is not None:
                os.environ[clave] = valor
        yield
    finally:
        for clave in [k for k in os.environ if k.startswith("BORDALAS_")]:
            os.environ.pop(clave, None)
        os.environ.update(antes)


class _EntornoRoto:
    def get(self, *a, **k):
        raise RuntimeError("el entorno no se puede leer")

    def items(self):
        return []


def _tablero_con_paginas() -> dict:
    """El tablero de la titularidad del dia (jornada 9) con lo que apunta
    LA JORNADA DE CADA PAGINA: el Barça en su pagina de la J9 posible, el
    Betis en la confirmada de la J8 (otra jornada) y la ficha de Fulano con
    su marca."""
    tablero = T._tablero()
    tablero["teams"] = {
        "Barcelona": {"coach": "X", "page_matchday": 9, "page_lineup": "POSIBLE",
                      "page_matchday_source": "CABECERA"},
        "Betis": {"coach": "Y", "page_matchday": 8, "page_lineup": "CONFIRMADA",
                  "page_matchday_source": "CABECERA"},
    }
    tablero["players"][0].update(
        {"ff_page_matchday": 9, "ff_page_lineup": "POSIBLE", "ff_de_otra_jornada": False}
    )
    return tablero


def _escribir(tablero, ahora=None, libro=None):
    """`archivar_la_titularidad` en un libro temporal: (resultado, lineas)."""
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(libro) if libro else Path(carpeta) / "titularidad.jsonl"
        r = A.archivar_la_titularidad(T._snapshot(26271), tablero, ahora or T.AHORA, ruta)
        texto = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
    return r, texto


# ------------------------------------------------------------------
# 1. APAGADO, UN LECTOR, SU FRASE Y LA VERJA
# ------------------------------------------------------------------

def test_nace_apagado_se_lee_al_llamarse_y_tiene_su_frase():
    assert A.ENV_LA_FOTO_CON_LA_JORNADA == ENV
    with _solo():
        assert A.la_foto_con_la_jornada() is False
    for valor in ("", "0", "off", "no", "2", "  ", "false"):
        with _solo(**{ENV: valor}):
            assert A.la_foto_con_la_jornada() is False, valor
    for valor in ("1", "true", "si", "yes", " TRUE ", "Si"):
        with _solo(**{ENV: valor}):
            assert A.la_foto_con_la_jornada() is True, valor
            # Al llamarse, no al importarse.
            os.environ.pop(ENV, None)
            assert A.la_foto_con_la_jornada() is False, valor
    real = os.environ
    os.environ = _EntornoRoto()
    try:
        assert A.la_foto_con_la_jornada() is False
    finally:
        os.environ = real
    # Un solo lector (y su frase en el tablon).
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if ENV in camino.read_text(errors="ignore") and camino.name != "el_tablon.py":
            lectores.append(camino.name)
    assert lectores == ["archivo_diario.py"], lectores
    from src.telemetry.el_tablon import QUE_HACE
    assert len(QUE_HACE.get(ENV) or "") > 40, QUE_HACE.get(ENV)
    from scripts.run_validation_gate import TESTS
    assert "src.analysis.test_la_foto_con_la_jornada_v1" in TESTS
    from scripts.los_interruptores import lectores as cuando_se_lee
    assert cuando_se_lee(RAIZ / "src" / "intelligence" / "archivo_diario.py").get(ENV) \
        == "AL_LLAMARSE"


# ------------------------------------------------------------------
# 2. APAGADO, LA LINEA DE SIEMPRE
# ------------------------------------------------------------------

def test_apagado_la_linea_es_la_de_siempre():
    tablero = _tablero_con_paginas()
    with _solo():
        linea = A.la_titularidad_de_hoy(T._snapshot(26271), tablero, T.AHORA)
        assert list(linea) == CLAVES_DE_SIEMPRE, list(linea)
        assert A.la_titularidad_de_hoy(T._snapshot(26271), tablero, T.AHORA,
                                       con_la_jornada=False) == linea
        r, texto = _escribir(tablero)
    assert r["written"] and "Jornada de la pagina" not in r["reason"], r
    assert texto == json.dumps(linea, ensure_ascii=False, separators=(",", ":")) + "\n"
    assert A.la_foto_trae_la_jornada(json.loads(texto)) is False
    assert A.las_paginas_de_la_foto(json.loads(texto)) == {}


# ------------------------------------------------------------------
# 3. PUESTO, LA JORNADA DE CADA PAGINA
# ------------------------------------------------------------------

def test_puesto_guarda_la_jornada_de_cada_pagina():
    tablero = _tablero_con_paginas()
    with _solo():
        apagada = A.la_titularidad_de_hoy(T._snapshot(26271), tablero, T.AHORA)
    with _solo(**{ENV: "1"}):
        r, texto = _escribir(tablero)
    assert r["written"], r
    assert "Jornada de la pagina de FF de 3 de 3 (2 paginas)." in r["reason"], r["reason"]
    linea = json.loads(texto)
    assert list(linea) == CLAVES_DE_SIEMPRE + NUEVAS, list(linea)
    # Las de siempre, igual que apagado: ni un numero cambia.
    assert {k: linea[k] for k in CLAVES_DE_SIEMPRE} == json.loads(json.dumps(apagada))
    assert linea["campos_ff_pagina"] == ["jornada_de_la_pagina", "alineacion", "de_otra_jornada"]
    # El Betis, con la confirmada de la J8 en un tablero de la J9: de otra.
    assert linea["ff_pagina_por_equipo"] == {
        "Barcelona": [9, "POSIBLE", False],
        "Betis": [8, "CONFIRMADA", True],
    }, linea["ff_pagina_por_equipo"]
    # Los tres del Barça salieron de su pagina (Fulano tambien: su % es el
    # de la fila de la plantilla); el del Betis no empareja (va sin id).
    assert linea["ff_ids_por_equipo"] == {"Barcelona": [2, 3, 26271]}, linea["ff_ids_por_equipo"]
    assert linea["ff_pagina"] == {}, linea["ff_pagina"]
    paginas = A.las_paginas_de_la_foto(linea)
    assert sorted(paginas) == ["2", "26271", "3"], paginas
    assert paginas["2"] == {"jornada": 9, "alineacion": "POSIBLE", "de_otra_jornada": False,
                            "equipo": "Barcelona"}, paginas["2"]
    assert A.la_foto_trae_la_jornada(linea) and not A.la_foto_trae_la_jornada(apagada)
    # Por equipo: unos pocos bytes, no una terna por jugador.
    assert len(texto) - len(json.dumps(apagada, ensure_ascii=False, separators=(",", ":"))) < 400

    # Una linea del dia ya entera, escrita sin el interruptor, no se
    # reescribe por tenerlo (cada linea escrita es un commit).
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "titularidad.jsonl"
        with _solo():
            assert A.archivar_la_titularidad(T._snapshot(26271), tablero, T.AHORA, libro)["written"]
        antes = libro.read_bytes()
        with _solo(**{ENV: "1"}):
            r = A.archivar_la_titularidad(T._snapshot(26271), tablero,
                                          T.AHORA + timedelta(hours=1), libro)
        assert r["already"] and not r["written"], r
        assert libro.read_bytes() == antes


# ------------------------------------------------------------------
# 4. LO QUE NO SE SABE NO SE ADIVINA
# ------------------------------------------------------------------

def test_lo_que_no_se_sabe_no_se_adivina():
    snapshot = T._snapshot(26271)

    # (a) Un tablero sin marcas (la jornada de cada pagina apagada): las
    # claves, vacias.
    linea = A.la_titularidad_de_hoy(snapshot, T._tablero(), T.AHORA, con_la_jornada=True)
    assert [linea[k] for k in NUEVAS[1:]] == [{}, {}, {}], linea
    assert A.la_foto_trae_la_jornada(linea) and A.las_paginas_de_la_foto(linea) == {}

    # (b) Al completar: el Barça no se bajo en esta vuelta (su plantilla es
    # de la cache, sin pagina en `teams`) y la ficha de Fulano trae la marca
    # de su bajada; el Betis si se bajo, con Perengano.
    tablero = T._tablero()
    tablero["teams"] = {"Betis": {"page_matchday": 9, "page_lineup": "POSIBLE"}}
    tablero["players"][0].update(
        {"ff_page_matchday": 8, "ff_page_lineup": "CONFIRMADA", "ff_de_otra_jornada": True}
    )
    tablero["players"].append(
        {"player_id": 4, "player_name": "Perengano", "team": "Betis", "scope": "MARKET",
         "starter_probability": 80.0, "hierarchy": {"value": 40}, "availability": {"code": 0},
         "ff": {"slug": "perengano"}, "ff_page_matchday": 9, "ff_page_lineup": "POSIBLE",
         "ff_de_otra_jornada": False})
    tablero["plantillas"]["Betis"]["players"].append(
        {"ff_slug": "perengano", "ff_name": "Perengano", "probability": 80.0,
         "hierarchy_value": 40, "availability_code": 0, "sanctioned": False,
         "ff_biwenger_value": 800_000})
    linea = A.la_titularidad_de_hoy(snapshot, tablero, T.AHORA, con_la_jornada=True)
    assert sorted(linea["ff"]) == ["2", "26271", "3", "4"], linea["ff"]
    assert linea["ff_pagina_por_equipo"] == {"Betis": [9, "POSIBLE", False]}
    assert linea["ff_ids_por_equipo"] == {"Betis": [4]}, linea["ff_ids_por_equipo"]
    # Fulano: la marca de su ficha (la que vio el once). Mengano y Zutano: sin.
    assert linea["ff_pagina"] == {"26271": [8, "CONFIRMADA", True]}, linea["ff_pagina"]
    paginas = A.las_paginas_de_la_foto(linea)
    assert sorted(paginas) == ["26271", "4"], paginas
    assert paginas["26271"]["equipo"] is None and paginas["4"]["equipo"] == "Betis"

    # (c) El equipo viejo (plantilla de hace 30 h) no es de hoy: ni su
    # pagina ni sus ids.
    tablero = _tablero_con_paginas()
    tablero["plantillas"]["Betis"]["at"] = (T.AHORA - timedelta(hours=30)).isoformat()
    linea = A.la_titularidad_de_hoy(snapshot, tablero, T.AHORA, con_la_jornada=True)
    assert linea["ff_viejos"] == ["Betis"], linea["ff_viejos"]
    assert sorted(linea["ff_pagina_por_equipo"]) == ["Barcelona"], linea["ff_pagina_por_equipo"]

    # (d) Sin plantillas: solo las fichas, cada una con su marca, y tipos
    # raros normalizados (la jornada en texto, «de otra» que no es True).
    tablero = {k: v for k, v in _tablero_con_paginas().items() if k != "plantillas"}
    tablero["players"][0].update(
        {"ff_page_matchday": "10", "ff_page_lineup": 5, "ff_de_otra_jornada": "true"})
    tablero["teams"]["Betis"]["page_matchday"] = None
    linea = A.la_titularidad_de_hoy(snapshot, tablero, T.AHORA, con_la_jornada=True)
    assert linea["ff_motivo"].startswith("SIN_PLANTILLAS"), linea["ff_motivo"]
    assert linea["ff_pagina"] == {"26271": [10, "5", False]}, linea["ff_pagina"]
    assert linea["ff_pagina_por_equipo"]["Betis"] == [None, "CONFIRMADA", False]
    assert linea["ff_ids_por_equipo"] == {}
    json.dumps(linea)

    # (e) Con basura no lanza, y la forma es la de siempre mas las nuevas.
    for basura in (None, "x", 5, {"teams": [1, 2], "players": [None, 3, {"player_id": "x"}]},
                   {"updated_at": T.AHORA.isoformat(), "teams": {"A": "x"},
                    "players": [{"player_id": 1, "ff_page_matchday": object()}],
                    "plantillas": {"A": {"at": T.AHORA.isoformat(), "players": [None]}}}):
        linea = A.la_titularidad_de_hoy(snapshot, basura, T.AHORA, con_la_jornada=True)
        assert list(linea) == CLAVES_DE_SIEMPRE + NUEVAS, list(linea)
    for basura in (None, "x", 5, [], {"ff_pagina": "x"}, {"ff_pagina": {"1": "x", "y": [1, 2, 3]}},
                   {"ff_ids_por_equipo": {"A": "x", "B": [None, "z"]},
                    "ff_pagina_por_equipo": {"A": [1], "B": [9, None, False]}}):
        assert A.las_paginas_de_la_foto(basura) == {}, basura


# ------------------------------------------------------------------
# 5. CON EL TABLERO DE VERDAD DEL 24/10
# ------------------------------------------------------------------

def test_con_el_tablero_de_verdad_del_24_10():
    from src.analysis import test_la_jornada_de_cada_pagina_v1 as J

    with _solo():
        # Esa guardia pone y quita LA JORNADA DE CADA PAGINA ella misma.
        tablero, _, _ = J._el_tablero_del_24_10()
    assert tablero["matchday"] == 11
    foto = J._snapshot(J.CARDONA, J.GULACSI, J.JONNY)
    ahora = J.AHORA + timedelta(minutes=5)
    with _solo():
        apagada = A.la_titularidad_de_hoy(foto, tablero, ahora)
    linea = A.la_titularidad_de_hoy(foto, tablero, ahora, con_la_jornada=True)
    assert {k: linea[k] for k in CLAVES_DE_SIEMPRE} == apagada
    assert linea["ff_pagina_por_equipo"] == {
        "Villarreal": [10, "CONFIRMADA", True],
        "Alavés": [11, "POSIBLE", False],
    }, linea["ff_pagina_por_equipo"]
    paginas = A.las_paginas_de_la_foto(linea)
    # Cardona al 0 % de la confirmada de la J10: de otra jornada.
    assert linea["ff"][str(J.CARDONA)][0] == 0, linea["ff"]
    assert paginas[str(J.CARDONA)] == {"jornada": 10, "alineacion": "CONFIRMADA",
                                       "de_otra_jornada": True, "equipo": "Villarreal"}
    assert paginas[str(J.JONNY)]["jornada"] == 11 and not paginas[str(J.JONNY)]["de_otra_jornada"]
    # Cada ficha del tablero dice lo mismo en la foto que en el tablero.
    for ficha in tablero["players"]:
        suya = paginas[str(ficha["player_id"])]
        assert (suya["jornada"], suya["alineacion"], suya["de_otra_jornada"]) == (
            ficha["ff_page_matchday"], ficha["ff_page_lineup"], ficha["ff_de_otra_jornada"]), ficha
    # Y la prueba del once lo lee con la regla del lookup: a Cardona no le
    # toca el 0,05 (la marca del cero tampoco se la pone); a Jonny si
    # (si estuviera al 0 %).
    from scripts import la_prueba_del_once as P
    from src.analysis.el_once_calibrado import la_marca_del_cero

    de_la_ronda = P.las_paginas_de_la_ronda(linea)
    assert P.de_esta_jornada_por_la_foto(J.CARDONA, de_la_ronda, 11, {}, set()) is False
    assert P.de_esta_jornada_por_la_foto(J.JONNY, de_la_ronda, 11, {}, set()) is True
    cardona = next(f for f in tablero["players"] if f["player_id"] == J.CARDONA)
    assert la_marca_del_cero(cardona, 11) == {}


# ------------------------------------------------------------------
# 6. LOS LECTORES DE ANTES LEEN LO MISMO
# ------------------------------------------------------------------

def test_los_lectores_de_antes_leen_lo_mismo():
    from scripts import calibrar_xp as C
    from scripts import la_prueba_del_once as P

    tablero = _tablero_con_paginas()
    with _solo():
        _, sin = _escribir(tablero)
    with _solo(**{ENV: "1"}):
        _, con = _escribir(tablero)
    assert sin != con
    with tempfile.TemporaryDirectory() as carpeta:
        leidas = []
        for nombre, texto in (("sin.jsonl", sin), ("con.jsonl", con)):
            ruta = Path(carpeta) / nombre
            ruta.write_text(texto, encoding="utf-8")
            leidas.append((C.leer_titularidad(ruta), P._leer_jsonl(ruta)))
    (xp_sin, prueba_sin), (xp_con, prueba_con) = leidas
    assert xp_sin == xp_con, (xp_sin, xp_con)
    saque = T.AHORA + timedelta(hours=2)
    assert P.la_foto_de_ff(prueba_sin, saque, 9)["ff"] == P.la_foto_de_ff(prueba_con, saque, 9)["ff"]
    # `ff` sigue siendo [titular, jerarquia, parte]: tres, como siempre.
    assert all(len(v) == 3 for v in prueba_con[0]["ff"].values())


# ------------------------------------------------------------------
# 7. LA PRUEBA DEL ONCE MIDE EL CERO DE FF EN PUNTOS
# ------------------------------------------------------------------
#
#     Una ronda de mentira (la J20, sabado 12/12 a las 16:00 de Madrid):
#     doce de un mismo equipo en 3-5-2, con seis medios. Cerito es un Clave
#     al 0 % de FF: con la tabla de banquillo juega (0,50 de participacion)
#     y deja fuera a Suplente (30 %, Revulsivo: 0,356). Con el cero (0,05),
#     al reves. Cerito no jugo; Suplente hizo 6 puntos.

SAQUE = "2026-12-12T16:00:00"
DIA = "2026-12-12"
RONDA = 20
CERITO, SUPLENTE = 305, 306

PLANTILLA = [
    (101, "Portero", 1, [90, 50, 0], 5, 1),
    (201, "Defensa Uno", 2, [90, 50, 0], 4, 1),
    (202, "Defensa Dos", 2, [90, 50, 0], 4, 1),
    (203, "Defensa Tres", 2, [90, 50, 0], 4, 1),
    (301, "Medio Uno", 3, [90, 50, 0], 3, 1),
    (302, "Medio Dos", 3, [90, 50, 0], 3, 1),
    (303, "Medio Tres", 3, [90, 50, 0], 3, 1),
    (304, "Medio Cuatro", 3, [90, 50, 0], 3, 1),
    (CERITO, "Cerito", 3, [0, 50, 0], 0, 0),
    (SUPLENTE, "Suplente", 3, [30, 20, 0], 6, 1),
    (401, "Delantero Uno", 4, [90, 50, 0], 7, 1),
    (402, "Delantero Dos", 4, [90, 50, 0], 7, 1),
]

ONCE_CON_EL_CERO = [101, 201, 202, 203, 301, 302, 303, 304, SUPLENTE, 401, 402]


def _la_ronda(carpeta, foto_extra, once=ONCE_CON_EL_CERO):
    """Los libros y el calendario de la ronda en `carpeta`, y el status.json
    (en memoria: de el sale el equipo de cada uno, como de los artefactos).
    `foto_extra`: lo que la foto de la mañana trae ademas de lo de siempre.
    Devuelve (libros, calendario, estado)."""
    base = Path(carpeta)
    libros = base / "libros"
    libros.mkdir()
    calendario = base / "calendario.json"
    calendario.write_text(json.dumps({"matches": [
        {"kickoff": SAQUE, "matchday": RONDA, "home": "Equipo A", "away": "Equipo B"},
    ]}), encoding="utf-8")
    (libros / "marcador.json").write_text(json.dumps({"jornadas": {"9001": {
        # La hora de Madrid con «+00:00» pegado, como el marcador.
        "datos_de": "2026-12-12T12:00:00+00:00",
        "plantilla": [{"id": p, "name": n, "position": pos} for p, n, pos, _, _, _ in PLANTILLA],
        "totales": {str(p): 40 for p, *_ in PLANTILLA},
    }}}), encoding="utf-8")
    foto = {
        "dia": DIA, "at": "2026-12-12T06:21:00+00:00", "ff_at": "2026-12-12T06:20:00+00:00",
        "ff_jornada": RONDA, "ff_motivo": None,
        "campos_ff": ["titular", "jerarquia", "parte"],
        "ff": {str(p): ff for p, _, _, ff, _, _ in PLANTILLA},
        "ff_sin_id": [],
        "biwenger": {str(p): "ok" for p, *_ in PLANTILLA},
        **foto_extra,
    }
    (libros / "la_titularidad_del_dia.jsonl").write_text(json.dumps(foto) + "\n", encoding="utf-8")
    (libros / "onces_de_la_jornada.jsonl").write_text(json.dumps(
        {"matchday": RONDA, "formation": "3-5-2", "players": once}) + "\n", encoding="utf-8")
    (libros / "puntos_por_jornada.jsonl").write_text(
        json.dumps({"at": "2026-12-10T22:00:00+00:00", "jornada": RONDA - 1,
                    "players": {str(p): [40, 8] for p, *_ in PLANTILLA}}) + "\n"
        + json.dumps({"at": "2026-12-14T22:00:00+00:00", "jornada": RONDA,
                      "players": {str(p): [40 + pts, 8 + jugo] for p, _, _, _, pts, jugo in PLANTILLA}})
        + "\n", encoding="utf-8")
    estado = {
        "meta": {"generated_at": "2026-12-11T10:00:00+00:00"},
        "elCalendario": {"equipos": [{"team_id": 1, "team": "Equipo A"}]},
        "todaLaLiga": {"players": [{"id": p, "team_id": 1, "points": 40, "played": 8, "position": pos}
                                   for p, _, pos, _, _, _ in PLANTILLA]},
    }
    return libros, calendario, estado


def _medir(foto_extra, paginas="de_la_foto", once=ONCE_CON_EL_CERO):
    """La prueba del once de la ronda de mentira. El status.json se le da en
    memoria (`cargar_estados` sustituido mientras corre): sin abrir ninguna
    carpeta de estado, ni de mentira."""
    from datetime import datetime, timezone

    from scripts import la_prueba_del_once as P

    original = P.cargar_estados
    with tempfile.TemporaryDirectory() as carpeta, _solo():
        libros, calendario, estado = _la_ronda(carpeta, foto_extra, once)
        cuando = datetime(2026, 12, 11, 10, 0, tzinfo=timezone.utc)
        P.cargar_estados = lambda carpetas, repo: [(cuando, "memoria", estado)]
        try:
            return P.la_prueba(Path(carpeta), calendario, [], paginas,
                               datos=libros, rondas=(RONDA,))
        finally:
            P.cargar_estados = original


def _la_pagina_del_equipo(terna, ids=None):
    return {
        "campos_ff_pagina": list(A.CAMPOS_FF_PAGINA),
        "ff_pagina_por_equipo": {"Equipo A": terna},
        "ff_ids_por_equipo": {"Equipo A": ids if ids is not None else [p for p, *_ in PLANTILLA]},
        "ff_pagina": {},
    }


def test_la_prueba_mide_el_cero_en_puntos():
    # (a) La pagina es de la ronda: a Cerito le toca el 0,05, sale del
    # once y entra Suplente. Seis puntos reales mas.
    informe = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]))
    assert not informe["no_reconstruibles"], informe["no_reconstruibles"]
    fila = informe["rondas"][RONDA]
    assert CERITO in fila["variantes"]["hoy"]["once"] and SUPLENTE not in fila["variantes"]["hoy"]["once"]
    cero = fila["el_cero"]
    assert cero["paginas"] == "foto" and cero["cambia"], cero
    assert (cero["entran"], cero["salen"], cero["diferencia"]) == (["Suplente"], ["Cerito"], 6), cero
    assert (cero["puntos_sin"], cero["puntos_con"]) == (43, 49), cero
    assert cero["el_once_escrito"] == "con", cero
    (al_cero,) = cero["al_cero"]
    assert (al_cero["id"], al_cero["cuenta_el_cero"]) == (CERITO, True), al_cero
    assert al_cero["pagina"]["jornada"] == RONDA, al_cero
    total = informe["el_cero"]
    assert (total["rondas"], total["con_la_foto"], total["estimadas"]) == (1, [RONDA], []), total
    assert (total["onces_cambiados"], total["diferencia"], total["euros"]) == ([RONDA], 6, 180_000), total
    assert total["por_ronda"] == {RONDA: 6} and total["el_once_escrito"] == {"con": 1}, total

    # (b) La pagina es de OTRA jornada (la confirmada de la anterior): el
    # 0 % no cuenta y el once no cambia.
    cero = _medir(_la_pagina_del_equipo([RONDA - 1, "CONFIRMADA", True]))["rondas"][RONDA]["el_cero"]
    assert (cero["cambia"], cero["diferencia"], cero["al_cero"][0]["cuenta_el_cero"]) == (False, 0, False), cero
    assert cero["el_once_escrito"] == "ninguno", cero

    # (c) La foto trae la jornada, pero no la de Cerito: no se sabe, como el
    # lookup sin marca (la tabla de siempre).
    sin_cerito = [p for p, *_ in PLANTILLA if p != CERITO]
    cero = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False], sin_cerito))["rondas"][RONDA]["el_cero"]
    assert (cero["paginas"], cero["cambia"], cero["al_cero"][0]["cuenta_el_cero"]) == ("foto", False, None), cero

    # (d) Una foto de ANTES (sin la jornada de las paginas): se estima con
    # el calendario (el Equipo A juega la J20: de la ronda) y se dice.
    informe = _medir({})
    cero = informe["rondas"][RONDA]["el_cero"]
    assert (cero["paginas"], cero["cambia"], cero["diferencia"]) == ("calendario", True, 6), cero
    assert cero["al_cero"][0]["pagina"] is None, cero
    assert informe["el_cero"]["estimadas"] == [RONDA] and informe["el_cero"]["con_la_foto"] == []

    # (e) Las lecturas de antes no traen el bloque nuevo (salen como antes)
    # y la de la ronda da los mismos onces que (a).
    for paginas in ("de_la_ronda", "sin_saber", "calendario"):
        viejo = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]), paginas)
        assert "el_cero" not in viejo and "el_cero" not in viejo["rondas"][RONDA], paginas
        assert "rondas_pedidas" in viejo, paginas
    viejo = _medir({}, "de_la_ronda")
    assert viejo["rondas"][RONDA]["variantes"]["cero"]["once"] == \
        informe["rondas"][RONDA]["variantes"]["cero"]["once"]


TESTS = [
    test_nace_apagado_se_lee_al_llamarse_y_tiene_su_frase,
    test_apagado_la_linea_es_la_de_siempre,
    test_puesto_guarda_la_jornada_de_cada_pagina,
    test_lo_que_no_se_sabe_no_se_adivina,
    test_con_el_tablero_de_verdad_del_24_10,
    test_los_lectores_de_antes_leen_lo_mismo,
    test_la_prueba_mide_el_cero_en_puntos,
]


def main() -> None:
    fallos = 0
    for test in TESTS:
        try:
            test()
            print(f"OK   {test.__name__}")
        except AssertionError as error:
            fallos += 1
            print(f"FALLA {test.__name__}: {error}")
    print("=" * 60)
    print(f"{len(TESTS) - fallos}/{len(TESTS)} en verde")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
