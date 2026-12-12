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
       basura, no lanza. La terna de cada pagina marca «de otra jornada»
       con la misma regla que el proveedor marca cada ficha. Y la ficha del
       tablero que dice otra cosa que la foto (un tablero completado: la
       ficha de una bajada de antes, otro % y otra marca) queda apuntada,
       para que la prueba del once mida con lo que vio el once.
    5. Con el tablero de verdad del 24/10 (`refresh_board` con LA JORNADA DE
       CADA PAGINA): Cardona al 0 % de la confirmada de la J10, en un
       tablero de la J11, sale de otra jornada; Jonny, de la suya; y cada
       ficha del tablero dice lo mismo en la foto.
    6. Los lectores de antes leen lo mismo.
    7. La prueba del once mide EL CERO DE FF en puntos con la foto: con la
       pagina de la ronda el once cambia y la diferencia son los puntos
       reales; con la de otra jornada, no; sin la terna de un jugador, no
       se sabe; con una foto de antes, o escrita con el interruptor pero
       sin ninguna pagina, se estima con el calendario y lo dice; con la
       ficha distinta de la foto, manda la ficha; el once del libro solo se
       parece a uno si tambien es su dibujo; sin ninguna ronda que medir,
       dice «nada medido» y no +0; y las lecturas de antes no traen el
       bloque nuevo.
    8. V3.1 (revision del 12/12): con una ronda sin dato (a uno de los que
       cambian le faltan los puntos, o la foto no trae el FF de nadie) o
       sin ninguna ronda, el TOTAL dice «NADA MEDIDO» y el --json lleva
       null, nunca un +0 sin medir.

Todo con datos de mentira, en carpetas temporales, sin red y sin leer el
estado. Cada prueba quita mientras corre los `BORDALAS_*` que no son suyos
(doctrina 104): el de la jornada de cada pagina lo pone y lo quita la
guardia del 24/10 que se reutiliza.
"""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import types

from contextlib import contextmanager, redirect_stdout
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

NUEVAS = ["campos_ff_pagina", "ff_pagina_por_equipo", "ff_ids_por_equipo", "ff_pagina",
          "campos_ff_ficha", "ff_ficha_distinta"]

# Las claves nuevas que son mapas (vacias si no se sabe).
MAPAS = ["ff_pagina_por_equipo", "ff_ids_por_equipo", "ff_pagina", "ff_ficha_distinta"]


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
    # Un entorno que no se puede leer: se cambia solo el `os` que ve
    # archivo_diario, no el `os.environ` del proceso (revision del 09/12).
    real = A.os
    A.os = types.SimpleNamespace(environ=_EntornoRoto())
    try:
        assert A.la_foto_con_la_jornada() is False
    finally:
        A.os = real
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
    from scripts.los_interruptores import tocados
    assert cuando_se_lee(RAIZ / "src" / "intelligence" / "archivo_diario.py").get(ENV) \
        == "AL_LLAMARSE"
    # La guardia de la linea de siempre lo quita mientras mide (doctrina 104).
    assert ENV in tocados(RAIZ / "src" / "analysis" / "test_la_titularidad_del_dia_v1.py")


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
    assert linea["campos_ff_ficha"] == linea["campos_ff_pagina"] + ["titular"]
    # Cada ficha dice lo mismo que la foto: ninguna distinta.
    assert linea["ff_ficha_distinta"] == {} and A.las_fichas_de_la_foto(linea) == {}
    assert "Fichas del tablero distintas" not in r["reason"], r["reason"]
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
    assert [linea[k] for k in MAPAS] == [{}, {}, {}, {}], linea
    assert A.la_foto_trae_la_jornada(linea) and A.las_paginas_de_la_foto(linea) == {}
    # Y lo mismo si la linea sale antes de leer las fichas: sin tablero,
    # sin fecha o caducado. Escrita con el interruptor, pero vacia.
    for tablero, motivo in ((None, "SIN_TABLERO"),
                            ({k: v for k, v in _tablero_con_paginas().items()
                              if k != "updated_at"}, "SIN_FECHA"),
                            (T._tablero(horas=40), "CADUCADO")):
        linea = A.la_titularidad_de_hoy(snapshot, tablero, T.AHORA, con_la_jornada=True)
        assert linea["ff_motivo"].startswith(motivo), linea["ff_motivo"]
        assert list(linea) == CLAVES_DE_SIEMPRE + NUEVAS, list(linea)
        assert [linea[k] for k in MAPAS] == [{}, {}, {}, {}], (motivo, linea)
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
    for basura in (None, "x", 5, [], {"ff_ficha_distinta": "x"},
                   {"ff_ficha_distinta": {"1": "x", "y": [1, 2, 3, 4], "2": [1, 2, 3]}}):
        assert A.las_fichas_de_la_foto(basura) == {}, basura
    assert A.las_fichas_de_la_foto({"ff_ficha_distinta": {"7": ["8", 3, "si", True]}}) == {
        "7": {"jornada": 8, "alineacion": 3, "de_otra_jornada": False, "titular": None}}


# ------------------------------------------------------------------
# 4 bis. LA FICHA Y LA FOTO, Y LA REGLA DEL PROVEEDOR
# ------------------------------------------------------------------

def _tablero_completado() -> dict:
    """Un tablero completado (TOPPED_UP) de la J9: el Barça se volvio a
    bajar (pagina de la J9 posible, plantilla nueva), pero las fichas de
    Fulano y Mengano siguen siendo las de su bajada de antes, con la
    confirmada de la J8. Fulano: 0 % en las dos (el caso de Unai Santos del
    06/12). Mengano: 100 % en su ficha y 10 % en la plantilla (el de Ivan
    Martin). Zutano no tiene ficha."""
    tablero = _tablero_con_paginas()
    tablero["cache"] = {"status": "TOPPED_UP"}
    tablero["players"][0].update(
        {"starter_probability": 0.0, "ff_page_matchday": 8, "ff_page_lineup": "CONFIRMADA",
         "ff_de_otra_jornada": True})
    tablero["players"].append(
        {"player_id": 2, "player_name": "Mengano", "team": "Barcelona", "scope": "MARKET",
         "starter_probability": 100.0, "hierarchy": {"value": 25}, "availability": {"code": 2},
         "ff": {"slug": "mengano-de-tal"}, "ff_page_matchday": 8,
         "ff_page_lineup": "CONFIRMADA", "ff_de_otra_jornada": True})
    tablero["plantillas"]["Barcelona"]["players"][0]["probability"] = 0.0
    return tablero


def test_la_ficha_y_la_foto():
    from scripts import la_prueba_del_once as P
    from src.analysis.el_once_calibrado import la_marca_del_cero

    tablero = _tablero_completado()
    with _solo(**{ENV: "1"}):
        r, texto = _escribir(tablero)
    assert "Fichas del tablero distintas de la foto: 2." in r["reason"], r["reason"]
    linea = json.loads(texto)
    assert list(linea) == CLAVES_DE_SIEMPRE + NUEVAS, list(linea)
    # La foto: el % y la pagina nuevos (bien emparejados entre si).
    assert linea["ff"]["26271"][0] == 0 and linea["ff"]["2"][0] == 10, linea["ff"]
    assert linea["ff_ids_por_equipo"] == {"Barcelona": [2, 3, 26271]}
    # Y lo que vio el once, solo de las dos fichas que dicen otra cosa.
    assert linea["ff_ficha_distinta"] == {
        "26271": [8, "CONFIRMADA", True, 0],
        "2": [8, "CONFIRMADA", True, 100],
    }, linea["ff_ficha_distinta"]
    fichas = A.las_fichas_de_la_foto(linea)
    assert fichas["2"] == {"jornada": 8, "alineacion": "CONFIRMADA", "de_otra_jornada": True,
                           "titular": 100}, fichas
    # Con la foto y sus fichas, cada ficha del tablero se reconstruye tal cual.
    paginas = A.las_paginas_de_la_foto(linea)
    for ficha in tablero["players"]:
        pid = str(ficha["player_id"])
        if pid in fichas:
            vista = tuple(fichas[pid][k] for k in ("jornada", "alineacion", "de_otra_jornada", "titular"))
        else:
            p = paginas[pid]
            vista = (p["jornada"], p["alineacion"], p["de_otra_jornada"], linea["ff"][pid][0])
        assert vista == (ficha["ff_page_matchday"], ficha["ff_page_lineup"],
                         ficha["ff_de_otra_jornada"], ficha["starter_probability"]), (pid, vista)

    # La prueba del once mide con la ficha: a Fulano la foto le daria el
    # 0,05 (0 % de la pagina de la J9) y el once no (su ficha es de la J8).
    de_la_ronda = P.las_paginas_de_la_ronda(linea)
    assert P.de_esta_jornada_por_la_foto(26271, de_la_ronda, 9, {}, set()) is True
    ff = {int(k): list(v) for k, v in linea["ff"].items()}
    cambiados = P.con_las_fichas(ff, de_la_ronda, linea)
    assert sorted(cambiados) == [2, 26271], cambiados
    assert P.de_esta_jornada_por_la_foto(26271, de_la_ronda, 9, {}, set()) is False
    assert la_marca_del_cero(tablero["players"][0], 9) == {}
    assert ff[2] == [100, 25, 2] and ff[3] == linea["ff"]["3"], ff
    assert de_la_ronda[2]["de_la_ficha"] is True and "de_la_ficha" not in de_la_ronda[3]
    # Sin la jornada en la foto no se toca nada.
    assert P.con_las_fichas(ff, None, linea) == []

    # LA REGLA DEL PROVEEDOR. La terna de la pagina de un equipo marca «de
    # otra jornada» igual que `build_player_entry` marca la ficha de un
    # jugador de esa pagina, tambien con jornadas que no son un entero
    # limpio.
    from src.intelligence import futbolfantasy_provider as F

    cruce = {"record": {"probability": 50.0, "hierarchy_value": 3},
             "target": {"id": 26271, "name": "Fulano", "scope": "ROSTER"},
             "method": "NAME", "score": 1.0, "margin": 1.0}
    for de_la_pagina in (9, "9", " 9 ", 10, "10", 10.0, 9.0, "9.0", None, "x", True, 8):
        for del_tablero in (9, "9", 9.0):
            ficha = F.build_player_entry(cruce, {}, "Barcelona",
                                         pagina={"matchday": de_la_pagina, "lineup": "POSIBLE"},
                                         jornada=del_tablero)
            t = _tablero_con_paginas()
            t["matchday"] = del_tablero
            t["teams"]["Barcelona"]["page_matchday"] = de_la_pagina
            linea = A.la_titularidad_de_hoy(T._snapshot(26271), t, T.AHORA, con_la_jornada=True)
            assert linea["ff_pagina_por_equipo"]["Barcelona"][2] is ficha["ff_de_otra_jornada"], (
                de_la_pagina, del_tablero, linea["ff_pagina_por_equipo"], ficha)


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


def _la_ronda(carpeta, foto_extra, once=ONCE_CON_EL_CERO, dibujo="3-5-2", sin_equipo=()):
    """Los libros y el calendario de la ronda en `carpeta`, y el status.json
    (en memoria: de el sale el equipo de cada uno, como de los artefactos).
    `foto_extra`: lo que la foto de la mañana trae ademas de lo de siempre;
    `once` y `dibujo`: el once que apunto el libro; `sin_equipo`: los que
    faltan en `todaLaLiga` (un recien fichado: SIN_EQUIPO, sin puntos).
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
        {"matchday": RONDA, "formation": dibujo, "players": once}) + "\n", encoding="utf-8")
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
                                   for p, _, pos, _, _, _ in PLANTILLA if p not in sin_equipo]},
    }
    return libros, calendario, estado


def _medir(foto_extra, paginas="de_la_foto", once=ONCE_CON_EL_CERO, dibujo="3-5-2",
           rondas=(RONDA,), sin_equipo=()):
    """La prueba del once de la ronda de mentira. El status.json se le da en
    memoria (`cargar_estados` sustituido mientras corre): sin abrir ninguna
    carpeta de estado, ni de mentira."""
    from datetime import datetime, timezone

    from scripts import la_prueba_del_once as P

    original = P.cargar_estados
    with tempfile.TemporaryDirectory() as carpeta, _solo():
        libros, calendario, estado = _la_ronda(carpeta, foto_extra, once, dibujo, sin_equipo)
        cuando = datetime(2026, 12, 11, 10, 0, tzinfo=timezone.utc)
        P.cargar_estados = lambda carpetas, repo: [(cuando, "memoria", estado)]
        try:
            return P.la_prueba(Path(carpeta), calendario, [], paginas,
                               datos=libros, rondas=rondas)
        finally:
            P.cargar_estados = original


def _la_pagina_del_equipo(terna, ids=None, distintas=None):
    return {
        "campos_ff_pagina": list(A.CAMPOS_FF_PAGINA),
        "ff_pagina_por_equipo": {"Equipo A": terna} if terna is not None else {},
        "ff_ids_por_equipo": (
            {"Equipo A": ids if ids is not None else [p for p, *_ in PLANTILLA]}
            if terna is not None else {}
        ),
        "ff_pagina": {},
        "campos_ff_ficha": list(A.CAMPOS_FF_FICHA),
        "ff_ficha_distinta": distintas or {},
    }


def _impreso(informe):
    """Lo que `imprimir` saca por pantalla."""
    from scripts import la_prueba_del_once as P

    salida = io.StringIO()
    with redirect_stdout(salida):
        P.imprimir(informe)
    return salida.getvalue()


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
    assert cero["estimada"] == "foto_de_antes", cero
    assert informe["el_cero"]["estimadas"] == [RONDA] and informe["el_cero"]["con_la_foto"] == []
    assert informe["el_cero"]["fotos_sin_paginas"] == [], informe["el_cero"]
    assert "la foto es de antes de LA FOTO CON LA JORNADA" in _impreso(informe)
    de_antes = informe

    # (d bis) Una foto escrita CON el interruptor, pero sin la jornada de
    # ninguna pagina (tablero sin marcas, SIN_TABLERO, SIN_FECHA,
    # CADUCADO): no es «nadie al 0 % de esta jornada» medido, es no
    # saberlo. Se estima con el calendario, como la de antes, y se dice.
    informe = _medir(_la_pagina_del_equipo(None))
    cero = informe["rondas"][RONDA]["el_cero"]
    assert (cero["paginas"], cero["estimada"], cero["cambia"], cero["diferencia"]) == (
        "calendario", "foto_sin_paginas", True, 6), cero
    assert cero["al_cero"][0]["cuenta_el_cero"] is True, cero
    total = informe["el_cero"]
    assert (total["con_la_foto"], total["estimadas"], total["fotos_sin_paginas"]) == (
        [], [RONDA], [RONDA]), total
    texto = _impreso(informe)
    assert "no trae la jornada de ninguna pagina" in texto, texto
    assert "ninguna ronda tiene la jornada en la foto" in texto, texto

    # (d ter) La ficha del tablero dice otra cosa que la foto: la pagina de
    # Cerito es de la ronda, pero su ficha (lo que vio el once) es la
    # confirmada de la anterior. Manda la ficha: el 0 % no cuenta y el
    # once no cambia; y se dice.
    informe = _medir(_la_pagina_del_equipo(
        [RONDA, "POSIBLE", False],
        distintas={str(CERITO): [RONDA - 1, "CONFIRMADA", True, 0]}))
    cero = informe["rondas"][RONDA]["el_cero"]
    assert (cero["paginas"], cero["cambia"], cero["diferencia"]) == ("foto", False, 0), cero
    assert cero["de_la_ficha"] == ["Cerito"], cero
    (al_cero,) = cero["al_cero"]
    assert al_cero["cuenta_el_cero"] is False and al_cero["pagina"]["de_la_ficha"] is True, al_cero
    assert informe["el_cero"]["con_fichas"] == [RONDA], informe["el_cero"]
    assert "(de su ficha)" in _impreso(informe)
    # Y el % tambien es el de la ficha: la de Suplente lo da al 0 % de
    # esta jornada (la foto, al 30 %). La prueba lo ve al 0 %, como el once.
    informe = _medir(_la_pagina_del_equipo(
        [RONDA, "POSIBLE", False],
        distintas={str(SUPLENTE): [RONDA, "POSIBLE", False, 0]}))
    fila = informe["rondas"][RONDA]
    assert fila["jugadores"][SUPLENTE]["ff"][0] == 0, fila["jugadores"][SUPLENTE]
    assert fila["el_cero"]["de_la_ficha"] == ["Suplente"], fila["el_cero"]
    assert sorted(j["id"] for j in fila["el_cero"]["al_cero"]) == [CERITO, SUPLENTE]

    # (d quater) El once del libro con los mismos once pero OTRO dibujo no
    # es ninguno de los dos reconstruidos.
    cero = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]), dibujo="4-4-2")[
        "rondas"][RONDA]["el_cero"]
    assert (cero["cambia"], cero["el_once_escrito"]) == (True, "ninguno"), cero
    cero = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]), dibujo=None)[
        "rondas"][RONDA]["el_cero"]
    assert cero["el_once_escrito"] == "con", cero

    # (d quinquies) Ninguna de las rondas pedidas se puede reconstruir: el
    # resumen dice «nada medido», no un +0.
    informe = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]), rondas=(RONDA + 1,))
    assert informe["no_reconstruibles"] and informe["el_cero"]["rondas"] == 0, informe
    texto = _impreso(informe)
    assert "NADA MEDIDO" in texto and "TOTAL: +0" not in texto, texto

    # (e) Las lecturas de antes no traen el bloque nuevo (salen como antes)
    # y la de la ronda da los mismos onces que (a).
    for paginas in ("de_la_ronda", "sin_saber", "calendario"):
        viejo = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]), paginas)
        assert "el_cero" not in viejo and "el_cero" not in viejo["rondas"][RONDA], paginas
        assert "rondas_pedidas" in viejo, paginas
    viejo = _medir({}, "de_la_ronda")
    assert viejo["rondas"][RONDA]["variantes"]["cero"]["once"] == \
        de_antes["rondas"][RONDA]["variantes"]["cero"]["once"]


def test_la_prueba_no_da_un_total_sin_medir():
    """REVISION DEL 12/12 (V3.1). El TOTAL de EL CERO DE FF decide si se
    queda (>= 0): un «+0» sin medir lo aprobaria. Antes salia «TOTAL: +0»
    (y en el --json `diferencia` 0, `euros` 0) en tres casos:

        1. el cero cambia el once y a uno de los que entran le faltan los
           puntos (un recien fichado que no esta en `todaLaLiga`:
           SIN_EQUIPO): la ronda se quitaba de la suma y la suma de nada
           era 0;
        2. la foto de la mañana es la linea de CADUCADO (o SIN_FECHA): sin
           el FF de nadie los dos onces salen iguales, y se contaba «J20
           +0» como medido;
        3. no se reconstruye ninguna ronda (el texto ya decia «NADA
           MEDIDO», el --json no).

    Ahora el TOTAL dice «NADA MEDIDO» y el --json lleva null en los tres;
    con todas las rondas medidas, el total de siempre."""
    from scripts import la_prueba_del_once as P

    def sin_total(informe):
        e = informe["el_cero"]
        assert e["diferencia"] is None and e["euros"] is None, e
        en_json = json.loads(json.dumps(informe, default=str))["el_cero"]
        assert en_json["diferencia"] is None and en_json["euros"] is None, en_json
        texto = _impreso(informe)
        assert "NADA MEDIDO" in texto and "TOTAL: +0" not in texto, texto
        assert "TOTAL: +" not in texto and "TOTAL: -" not in texto, texto
        return e, texto

    # 1. Suplente entra con el cero y no tiene puntos (SIN_EQUIPO).
    informe = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]), sin_equipo=(SUPLENTE,))
    cero = informe["rondas"][RONDA]["el_cero"]
    assert (cero["cambia"], cero["entran"], cero["diferencia"], cero["sin_dato"]) == (
        True, ["Suplente"], None, ["Suplente"]), cero
    e, texto = sin_total(informe)
    assert (e["rondas"], e["sin_dato"], e["por_ronda"]) == (1, [RONDA], {}), e
    assert f"TOTAL: NADA MEDIDO: sin dato en J{RONDA} (no es un +0 medido)" in texto, texto
    # Sin otra ronda medida no se habla de «lo de las demas rondas».
    assert "demas rondas" not in texto, texto

    # 2. La linea de CADUCADO: escrita con el interruptor, sin FF de nadie.
    caducada = _la_pagina_del_equipo(None)
    caducada.update({"ff": {}, "ff_motivo": "CADUCADO: el tablero de FF es de hace 40 h."})
    informe = _medir(caducada)
    assert not informe["no_reconstruibles"], informe["no_reconstruibles"]
    cero = informe["rondas"][RONDA]["el_cero"]
    assert (cero["sin_ff"], cero["cambia"], cero["diferencia"]) == (True, False, None), cero
    e, texto = sin_total(informe)
    assert e["sin_dato"] == [RONDA] and e["por_ronda"] == {}, e
    assert f"J{RONDA} +0" not in texto and "no cambia el once: 0 pts" not in texto, texto
    assert "no trae el FF de nadie de la plantilla" in texto, texto
    assert "no cambia el once porque no se sabe: sin dato" in texto, texto
    # Si sin el FF de nadie el once cambiara (hoy no pasa: los dos onces
    # salen iguales), se diria que cambia, sin medirlo, y no «no cambia».
    salida = io.StringIO()
    with redirect_stdout(salida):
        P._imprimir_el_cero({**cero, "cambia": True})
    raro = salida.getvalue()
    assert "cambia el once:" in raro and "no cambia el once" not in raro, raro
    assert "sin dato (la foto no trae el FF de nadie)" in raro, raro

    # 3. Ninguna ronda reconstruida: tambien null en el --json.
    informe = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]), rondas=(RONDA + 1,))
    assert informe["el_cero"]["rondas"] == 0
    sin_total(informe)

    # Una ronda medida y otra sin dato: tampoco hay total (lo de la medida
    # no es el total); todas medidas, la suma de siempre.
    medida = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]))["rondas"][RONDA]
    assert medida["el_cero"]["diferencia"] == 6 and medida["el_cero"]["sin_ff"] is False
    sin_dato = {**medida, "el_cero": {**medida["el_cero"], "diferencia": None}}
    e = P.el_cero_en_puntos({RONDA: medida, RONDA + 1: sin_dato})
    assert (e["diferencia"], e["euros"], e["por_ronda"], e["sin_dato"]) == (
        None, None, {RONDA: 6}, [RONDA + 1]), e
    informe = _medir(_la_pagina_del_equipo([RONDA, "POSIBLE", False]))
    texto = _impreso({**informe, "el_cero": e})
    assert (f"TOTAL: NADA MEDIDO: sin dato en J{RONDA + 1} (no es un +0 medido, y lo de las "
            f"demas rondas no es el total)") in texto, texto
    e = P.el_cero_en_puntos({RONDA: medida, RONDA + 1: medida})
    assert (e["diferencia"], e["euros"], e["sin_dato"]) == (12, 12 * P.EUROS_POR_PUNTO, []), e


TESTS = [
    test_nace_apagado_se_lee_al_llamarse_y_tiene_su_frase,
    test_apagado_la_linea_es_la_de_siempre,
    test_puesto_guarda_la_jornada_de_cada_pagina,
    test_lo_que_no_se_sabe_no_se_adivina,
    test_la_ficha_y_la_foto,
    test_con_el_tablero_de_verdad_del_24_10,
    test_los_lectores_de_antes_leen_lo_mismo,
    test_la_prueba_mide_el_cero_en_puntos,
    test_la_prueba_no_da_un_total_sin_medir,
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
