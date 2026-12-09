"""
EL CERO DE LA MISMA JORNADA (parche de la V1, sab 05/12/2026). Guardias del
arreglo de `BORDALAS_EL_CERO_DE_FF` (`src/analysis/el_once_calibrado.py`):
con el interruptor, el 0,05 SOLO va al 0 % de una pagina de FF de la jornada
que se alinea, la misma regla de jornada que
`el_que_se_queda_sin_dato.las_marcas`.

EL FALLO

    En la V1 el 0,05 iba a CUALQUIER 0,0 de FF, tambien al de una pagina de
    OTRA jornada (`ff_de_otra_jornada` True): la confirmada de la jornada
    anterior que FF sigue enseñando, un aplazado o la Copa. Con los
    tableros reales de las 23:10 del 04/12 y la 01:12 del 05/12 (jornada
    16, las paginas aun de la J15), Cabrera, suplente en la confirmada de la
    J15, salia al 0 % y el (a) de antes lo sentaba para la J16 (el 4-4-2
    con Ramon) por un dato que no es de esa jornada.

QUE SE COMPRUEBA

    1. La marca es pura: solo el 0 % exacto, de una pagina legible de la
       jornada del tablero y sin `ff_de_otra_jornada`; coincide con
       `las_marcas` en la jornada; nunca lanza.
    2. El lookup la lleva solo con el interruptor, y solo a quien le toca;
       apagado, ni una clave nueva y la firma de la cache de siempre; la
       cache se suelta al encenderlo o apagarlo.
    3. El tablero del once (`board_from_single_source`) la deja pasar solo
       si la trae.
    4. El once de la J15 a las 21:07: 0 % de la misma jornada -> el 4-4-2
       con Ramon (0,05); 0 % de la jornada anterior, de jornada ilegible o
       de una pagina «de otra» aunque diga la misma -> como hoy (el 5-3-2
       con Cabrera, vara 0,340), igual que apagado, jugador a jugador.
       Apagado o sin el argumento (quien valora), identico.
    5. El caso real del 05/12 01:12 (tablero de la J16, paginas de la J15):
       el (a) de antes sentaba a Cabrera; con el parche, el once de hoy.
    6. El monitor: con el interruptor y el 0 % de otra jornada, hace lo
       mismo que apagado.
    7. La prueba hacia atras sabe de que jornada es la pagina: con una de
       otra jornada o sin saber, (a) es «hoy»; y su estimacion por el
       calendario.
    8. Nunca lanza; registrada en la verja y fuera del YAML.

Sin red, sin `data/`, con el tablero en carpetas temporales. Cada prueba pone
y quita sus interruptores (doctrina 104). Reutiliza la plantilla y el tablero
del caso Cabrera de `test_el_que_se_queda_sin_dato_v1` y los ayudantes de
`test_el_once_calibrado_v1`.
"""

from __future__ import annotations

import copy
import json
import os
import sys
import tempfile

from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import src.analysis.candidate_starter_lookup as lookup              # noqa: E402
import src.analysis.lineup_engine as motor                          # noqa: E402

from src.analysis import el_once_calibrado as M                     # noqa: E402
from src.analysis import el_que_se_queda_sin_dato as SIN_DATO       # noqa: E402
from src.analysis import test_el_once_calibrado_v1 as T             # noqa: E402
from src.analysis import test_el_que_se_queda_sin_dato_v1 as caso   # noqa: E402


ENV_CERO = "BORDALAS_EL_CERO_DE_FF"
CLAVE = "al_cero_en_esta_jornada"

AJENOS = T.AJENOS
_Entorno = caso._Entorno

CABRERA, RAMON, YAMAL = caso.CABRERA, caso.RAMON, caso.YAMAL


def _cabrera(**pagina):
    """La ficha de Cabrera al 0 % de las 21:07 (confirmada de la J15), con
    la jornada de su pagina cambiada a gusto."""
    return {**caso._entrada(CABRERA, pagina="CONFIRMADA", prob=0.0), **pagina}


DE_LA_MISMA = {}
DE_LA_ANTERIOR = {"ff_page_matchday": 14, "ff_de_otra_jornada": True}
ILEGIBLE = {"ff_page_matchday": None, "ff_de_otra_jornada": False}
DE_OTRA_AUNQUE_DIGA_LA_MISMA = {"ff_page_matchday": 15, "ff_de_otra_jornada": True}


# ------------------------------------------------------------------
# 1. LA MARCA, PURA
# ------------------------------------------------------------------

def test_la_marca_es_pura_y_es_la_regla_de_las_marcas():
    assert M.CLAVE_DEL_CERO == CLAVE
    base = _cabrera()
    assert M.la_marca_del_cero(base, 15) == {CLAVE: True}
    assert M.la_marca_del_cero({**base, "starter_probability": 0}, 15) == {CLAVE: True}
    # Sin la clave de «otra jornada» (fichas de antes de LA JORNADA DE CADA
    # PAGINA con la jornada puesta): manda la jornada de la pagina.
    sin_clave = {k: v for k, v in base.items() if k != "ff_de_otra_jornada"}
    assert M.la_marca_del_cero(sin_clave, 15) == {CLAVE: True}
    # La POSIBLE de la misma jornada, tambien: el 0 % de FF, no la confirmada.
    assert M.la_marca_del_cero({**base, "ff_page_lineup": "POSIBLE"}, 15) == {CLAVE: True}

    # Lo que NO se marca.
    for cambio, jornada in (
        (DE_LA_ANTERIOR, 15),
        (DE_OTRA_AUNQUE_DIGA_LA_MISMA, 15),
        (ILEGIBLE, 15),
        ({"ff_page_matchday": "x"}, 15),
        ({"ff_page_matchday": True}, 15),
        ({"ff_page_matchday": 16}, 15),
        ({}, None),
        ({}, 14),
        ({}, True),
        ({"starter_probability": None}, 15),
        ({"starter_probability": 1.0}, 15),
        ({"starter_probability": 0.5}, 15),
        ({"starter_probability": 100.0}, 15),
        ({"starter_probability": -1.0}, 15),
        ({"starter_probability": False}, 15),
        ({"starter_probability": "x"}, 15),
    ):
        assert M.la_marca_del_cero({**base, **cambio}, jornada) == {}, (cambio, jornada)

    # La misma regla de jornada que EL QUE SE QUEDA SIN DATO: con una
    # CONFIRMADA al 0 %, una marca va si y solo si va la otra.
    for pagina in (15, 14, 16, None, "15", "x", True):
        for otra in (True, False, None, "true"):
            for jornada in (15, 14, None):
                ficha = {**base, "ff_page_matchday": pagina, "ff_de_otra_jornada": otra}
                assert bool(M.la_marca_del_cero(ficha, jornada)) == \
                    bool(SIN_DATO.las_marcas(ficha, jornada).get(SIN_DATO.CLAVE)), (pagina, otra, jornada)

    # Para el motor: solo la marca exacta.
    assert M.al_cero_en_esta_jornada({CLAVE: True}) is True
    for senal in ({}, {CLAVE: False}, {CLAVE: "true"}, {CLAVE: 1}, None, "x", [CLAVE], {"otra": True}):
        assert M.al_cero_en_esta_jornada(senal) is False, senal

    # Nunca lanza.
    class Rara(dict):
        def get(self, *a, **k):
            raise RuntimeError("x")

    for basura in (None, "x", 3, [], Rara(), {"starter_probability": object()}):
        assert M.la_marca_del_cero(basura, 15) == {}
    assert M.al_cero_en_esta_jornada(Rara()) is False
    assert M.misma_jornada(15, "15") and not M.misma_jornada(None, None) and not M.misma_jornada(True, 1)


# ------------------------------------------------------------------
# 2-3. EL LOOKUP Y EL TABLERO DEL ONCE
# ------------------------------------------------------------------

def _tablero_de_cuatro():
    """Cuatro fichas de la jornada 15: al 0 % de la misma, al 0 % de la
    anterior, al 0 % sin jornada legible y al 40 % de la misma."""
    return {
        "version": "V12.0", "updated_at": caso.A_LAS_19.isoformat(), "matchday": 15, "metadata": {},
        "players": [
            {**caso._entrada(CABRERA, pagina="CONFIRMADA", prob=0.0)},
            {**caso._entrada(YAMAL, prob=0.0), **DE_LA_ANTERIOR},
            {**caso._entrada(caso.MARC, prob=0.0), **ILEGIBLE},
            {**caso._entrada(RAMON, prob=40.0)},
        ],
    }


def _con_el_tablero(tablero, entorno, jornada=15):
    """Pone el tablero en una carpeta temporal y la jornada esperada; corre
    lo que se le pida dentro y lo deja todo como estaba."""

    class _Contexto:
        def __enter__(self):
            self.original = lookup.BOARD_FILE
            self.antes = lookup.expected_matchday()
            self.carpeta = tempfile.TemporaryDirectory()
            self.entorno = _Entorno(**{**AJENOS, **entorno})
            self.entorno.__enter__()
            lookup.BOARD_FILE = Path(self.carpeta.name) / "board.json"
            lookup.BOARD_FILE.write_text(json.dumps(tablero), encoding="utf-8")
            lookup.set_expected_matchday(jornada)
            motor._MULTISOURCE_STARTER_CACHE.clear()
            return self

        def __exit__(self, *a):
            lookup.BOARD_FILE = self.original
            lookup.set_expected_matchday(self.antes)
            motor._MULTISOURCE_STARTER_CACHE.clear()
            self.entorno.__exit__(*a)
            self.carpeta.cleanup()

    return _Contexto()


def test_el_lookup_lleva_la_marca_solo_encendido_y_solo_a_quien_le_toca():
    tablero = _tablero_de_cuatro()

    with _Entorno(**{**AJENOS, ENV_CERO: "1"}):
        puesto = lookup.build_starter_lookup(copy.deepcopy(tablero))
    with _Entorno(**AJENOS):
        quitado = lookup.build_starter_lookup(copy.deepcopy(tablero))

    assert puesto[CABRERA][CLAVE] is True
    for pid in (YAMAL, caso.MARC, RAMON):
        assert CLAVE not in puesto[pid], pid
    # Apagado, ni una clave nueva; encendido, solo esa.
    for pid, senal in quitado.items():
        assert CLAVE not in senal, pid
        assert {k: v for k, v in puesto[pid].items() if k != CLAVE} == senal, pid

    # Un tablero de otra jornada que la esperada se sigue tirando entero.
    with _Entorno(**{**AJENOS, ENV_CERO: "1"}):
        antes = lookup.expected_matchday()
        lookup.set_expected_matchday(16)
        try:
            assert lookup.build_starter_lookup(copy.deepcopy(tablero)) == {}
        finally:
            lookup.set_expected_matchday(antes)

    # La cache: apagado, la firma de siempre (sin nada del cero); al
    # encenderlo o apagarlo en el mismo proceso, se suelta.
    with _con_el_tablero(tablero, {}):
        firma = lookup._files_key()
        assert not any(parte[0] == "el_cero_de_ff" for parte in firma), firma
        assert firma[-1][0] == "matchday", firma
        assert CLAVE not in lookup.get_starter_lookup()[CABRERA]
        os.environ[ENV_CERO] = "1"
        assert ("el_cero_de_ff", True, None) in lookup._files_key()
        assert lookup.get_starter_lookup()[CABRERA][CLAVE] is True
        os.environ.pop(ENV_CERO, None)
        assert CLAVE not in lookup.get_starter_lookup()[CABRERA]


def test_el_tablero_del_once_la_deja_pasar_solo_si_la_trae():
    tablero = _tablero_de_cuatro()
    with _con_el_tablero(tablero, {ENV_CERO: "1"}):
        puesto = {p["player_id"]: p for p in motor.board_from_single_source()["players"]}
    with _con_el_tablero(tablero, {}):
        quitado = {p["player_id"]: p for p in motor.board_from_single_source()["players"]}
    assert puesto[CABRERA][CLAVE] is True
    for pid in quitado:
        assert CLAVE not in quitado[pid]
        assert {k: v for k, v in puesto[pid].items() if k != CLAVE} == quitado[pid], pid


# ------------------------------------------------------------------
# 4. EL ONCE DE LA J15 A LAS 21:07
# ------------------------------------------------------------------

def _todo(once):
    """El once entero, para comparar: dibujo, ids y la vara de cada uno."""
    return (
        once["formation_name"],
        sorted(p["id"] for p in once["selected"]),
        {pid: caso._vara(once, pid) for pid in caso.SQUAD},
    )


def test_el_once_solo_con_el_cero_de_la_misma_jornada():
    hoy = None
    for nombre, cambio in (
        ("misma", DE_LA_MISMA),
        ("anterior", DE_LA_ANTERIOR),
        ("ilegible", ILEGIBLE),
        ("otra_aunque_diga_la_misma", DE_OTRA_AUNQUE_DIGA_LA_MISMA),
    ):
        tablero = caso._tablero_del_once(_cabrera(**cambio))

        # Apagado (sin argumentos ni interruptor): lo de siempre, el 5-3-2.
        ids, dibujo, apagado = T._once(tablero)
        assert (ids, dibujo) == (sorted(caso.ONCE_532), "5-3-2"), (nombre, ids, dibujo)
        assert round(caso._vara(apagado, CABRERA), 3) == 0.340, nombre
        if hoy is None:
            hoy = _todo(apagado)
        # La jornada de la pagina no cambia nada apagado.
        assert _todo(apagado) == hoy, nombre

        # Quien valora (interruptor puesto, sin el argumento): identico.
        assert _todo(T._once(tablero, entorno={ENV_CERO: "1"})[2]) == hoy, nombre

        # El argumento sin el interruptor (sin la marca): identico.
        sin_marca = T._once(tablero, entorno={ENV_CERO: None}, el_cero_de_ff=True)[2]
        assert _todo(sin_marca) == hoy, nombre

        # Encendido de verdad (el interruptor y el argumento, como el monitor).
        ids, dibujo, puesto = T._once(tablero, el_cero_de_ff=True)
        if nombre == "misma":
            assert (ids, dibujo) == (sorted(caso.ONCE_442), "4-4-2"), (ids, dibujo)
            assert round(caso._vara(puesto, CABRERA), 3) == 0.034 < caso._vara(puesto, RAMON)
        else:
            # Como hoy: la tabla de banquillo de su escalon, jugador a jugador.
            assert _todo(puesto) == hoy, (nombre, _todo(puesto))


def test_el_caso_real_del_05_12_a_la_01_12():
    """El tablero de la J16 de la 01:12 del 05/12: todas las paginas aun de
    la J15 (`ff_de_otra_jornada`), Cabrera al 0 % de la confirmada de la
    J15. El (a) de antes lo sentaba para la J16; con el parche, el de hoy."""
    tablero = caso._tablero_del_once(_cabrera())
    tablero["matchday"] = 16
    for ficha in tablero["players"]:
        ficha["ff_page_matchday"] = 15
        ficha["ff_de_otra_jornada"] = True

    def once(entorno, **argumentos):
        with _con_el_tablero(tablero, entorno, jornada=16):
            foto = caso._foto(plantilla=list(caso.SQUAD), once=None, mercado=())
            return motor.build_lineup(foto, {"lookup": {}}, **argumentos)

    apagado = once({})
    parche = once({ENV_CERO: "1"}, el_cero_de_ff=True)
    assert _todo(parche) == _todo(apagado), _todo(parche)
    assert apagado["formation_name"] == "5-3-2" and CABRERA in _todo(apagado)[1]

    # El (a) de antes: cualquier 0 % -> 0,05. Sentaba a Cabrera.
    real = motor._al_cero_en_esta_jornada
    motor._al_cero_en_esta_jornada = lambda senal: True
    try:
        antes = once({ENV_CERO: "1"}, el_cero_de_ff=True)
    finally:
        motor._al_cero_en_esta_jornada = real
    assert antes["formation_name"] == "4-4-2" and CABRERA not in _todo(antes)[1], _todo(antes)
    # Yamal (Dios, lesionado) no se mueve en ninguno de los tres.
    assert all(YAMAL not in _todo(o)[1] for o in (apagado, parche, antes))


# ------------------------------------------------------------------
# 6. EL MONITOR
# ------------------------------------------------------------------

def test_el_monitor_con_el_cero_de_otra_jornada_hace_lo_de_apagado():
    for cambio in (DE_LA_ANTERIOR, ILEGIBLE):
        tablero = caso._tablero_del_once(_cabrera(**cambio))
        apagado, pedidos = T._monitor(tablero, {}, caso.ONCE_442, "4-4-2")
        assert pedidos == [{}]
        puesto, pedidos = T._monitor(tablero, {ENV_CERO: "1"}, caso.ONCE_442, "4-4-2")
        assert pedidos == [{"el_cero_de_ff": True}], pedidos
        assert puesto["action"] == apagado["action"] == "UPDATE_LINEUP", (puesto["action"], apagado["action"])
        assert sorted(p["id"] for p in puesto["lineup"]["selected"]) == \
            sorted(p["id"] for p in apagado["lineup"]["selected"]) == sorted(caso.ONCE_532)
    # Con el de la misma jornada, el monitor deja el 4-4-2 (KEEP).
    puesto, _ = T._monitor(caso._tablero_del_once(_cabrera()), {ENV_CERO: "1"}, caso.ONCE_442, "4-4-2")
    assert puesto["action"] == "KEEP_LINEUP", puesto["action"]


# ------------------------------------------------------------------
# 7. LA PRUEBA HACIA ATRAS
# ------------------------------------------------------------------

def _las_varas_de_la_prueba(P):
    """La vara de la prueba: con la pagina de la jornada (True), la de (a);
    de otra (False) o sin saber (None), la de «hoy»."""
    for jer in (60, 50, 25, 10):
        for pos in (1, 2, 3, 4):
            hoy = P.la_vara(jer, 0.0, pos, 0.7, "hoy")
            assert P.la_vara(jer, 0.0, pos, 0.7, "cero") == P.la_vara(jer, 0.0, pos, 0.7, "cero", True)
            assert P.la_vara(jer, 0.0, pos, 0.7, "cero", True) == \
                motor.weekly_expected_value(jer, 0.0, pos, 0.7, participacion_al_cero=0.05) != hoy
            for suya in (False, None):
                assert P.la_vara(jer, 0.0, pos, 0.7, "cero", suya) == hoy
                assert P.la_vara(jer, 0.0, pos, 0.7, "los_dos", suya) == P.la_vara(jer, 0.0, pos, 0.7, "sin_factor")
                assert P.ficha_del_jugador(1, pos, (0.0, jer, 0), "ok", 0.7, "cero", suya)["vara"] == hoy
            # Con un % que no es 0, la pagina no importa.
            for suya in (True, False, None):
                assert P.la_vara(jer, 40.0, pos, 0.7, "cero", suya) == P.la_vara(jer, 40.0, pos, 0.7, "hoy")


def test_la_prueba_del_once_sabe_de_que_jornada_es_la_pagina():
    from scripts import la_prueba_del_once as P

    with _Entorno(**AJENOS):
        _las_varas_de_la_prueba(P)

    # El selector, con Cabrera de la jornada anterior, da el once de
    # `build_lineup` con el parche: el de hoy.
    from src.analysis.calidad_medida import calidad_para_la_vara

    tablero = caso._tablero_del_once(_cabrera(**DE_LA_ANTERIOR))
    ids, dibujo, once = T._once(tablero, el_cero_de_ff=True)
    foto = caso._foto(plantilla=list(caso.SQUAD), once=None, mercado=())
    de_la_foto = {j["id"]: j for j in foto["my_team"]}
    del_tablero = {e["player_id"]: e for e in tablero["players"]}
    with _Entorno(**AJENOS):
        fichas = []
        for pid, (_, _, _, posicion, _, jerarquia) in caso.SQUAD.items():
            e = del_tablero[pid]
            calidad = calidad_para_la_vara({**de_la_foto[pid], "hierarchy_value": jerarquia})
            fichas.append(P.ficha_del_jugador(
                pid, posicion, (e["starter_probability"], e["hierarchy"]["value"], 0),
                de_la_foto[pid]["status"], calidad, "cero",
                bool(M.la_marca_del_cero(e, tablero["matchday"])),
            ))
        assert P.elegir_el_once(fichas)[0] == dibujo == "5-3-2"
        assert sorted(P.elegir_el_once(fichas)[1]) == ids == sorted(caso.ONCE_532)

    # Las tres lecturas de las paginas, y la del calendario.
    utc = timezone.utc
    k = lambda d, h: datetime(2026, 12, d, h, 0, tzinfo=utc)          # noqa: E731
    calendario = {"partidos": [
        (k(2, 20), 23, "barca", "x"),       # adelantado de la J23, el miercoles
        (k(4, 20), 15, "alaves", "espanyol"),
        (k(6, 15), 15, "barca", "y"),
        (k(9, 19), 8, "rayo", "athletic"),  # el aplazado de la J8, el miercoles siguiente
        (k(5, 15), 15, "rayo", "z"),
        (k(7, 15), 15, "athletic", "w"),
        (k(1, 15), 14, "sevilla", "v"),
        (k(5, 18), 15, "sevilla", "u"),
    ], "primer_saque": {}}
    temprano = k(4, 6)
    raros = P.equipos_de_otra_jornada(calendario, temprano, 15)
    # El Barça jugo la J23 hace 34 h: su pagina puede ser esa confirmada.
    assert "barca" in raros
    # Los demas tienen su proximo partido de la J15 y nada raro reciente.
    for equipo in ("alaves", "espanyol", "rayo", "athletic", "sevilla"):
        assert equipo not in raros, equipo
    # Con la J15 jugada por el Rayo (el 05 a las 15:00) su proximo es la J8.
    assert "rayo" in P.equipos_de_otra_jornada(calendario, k(8, 12), 15)
    # El partido de la ronda ya empezado: la pagina es la de la ronda.
    assert "espanyol" not in P.equipos_de_otra_jornada(calendario, k(4, 20) + timedelta(minutes=12), 15)
    assert P.equipos_de_otra_jornada(calendario, None, 15) is None
    equipo = {1: "barca", 2: "alaves"}
    assert [P.de_esta_jornada(p, equipo, "de_la_ronda", raros) for p in (1, 2, 3)] == [True, True, True]
    assert [P.de_esta_jornada(p, equipo, "sin_saber", raros) for p in (1, 2, 3)] == [None, None, None]
    assert [P.de_esta_jornada(p, equipo, "calendario", raros) for p in (1, 2, 3)] == [False, True, None]
    assert P.de_esta_jornada(1, equipo, "calendario", None) is None
    # `de_la_foto` (LA FOTO CON LA JORNADA, 09/12/2026) la lee de la foto;
    # sin ella (una foto de antes, la tarde), la del calendario. Lo demas lo
    # vigila `test_la_foto_con_la_jornada_v1`.
    assert [P.de_esta_jornada(p, equipo, "de_la_foto", raros) for p in (1, 2, 3)] == [False, True, None]
    assert set(P.PAGINAS) == {"de_la_ronda", "sin_saber", "calendario", "de_la_foto"}


# ------------------------------------------------------------------
# 8. NUNCA LANZA, LA VERJA Y EL YAML
# ------------------------------------------------------------------

def test_nunca_lanza_y_esta_en_la_verja():
    # El motor: si el modulo revienta, sin marca (lo de siempre).
    real = M.al_cero_en_esta_jornada

    def revienta(*a, **k):
        raise RuntimeError("x")

    M.al_cero_en_esta_jornada = revienta
    try:
        assert motor._al_cero_en_esta_jornada({CLAVE: True}) is False
    finally:
        M.al_cero_en_esta_jornada = real

    # La firma de la cache y el lookup con el interruptor ilegible.
    entorno = os.environ
    os.environ = caso._EntornoRoto()
    try:
        assert M.el_cero_de_ff() is False
        assert not any(parte[0] == "el_cero_de_ff" for parte in lookup._files_key())
        senal = lookup.build_starter_lookup(caso._tablero_del_once(_cabrera()))
    finally:
        os.environ = entorno
    assert CLAVE not in senal[CABRERA]

    # El lookup con basura en las fichas, encendido.
    tablero = caso._tablero_del_once(_cabrera(ff_page_matchday={"x": 1}, ff_de_otra_jornada=[1]))
    with _Entorno(**{**AJENOS, ENV_CERO: "1"}):
        senal = lookup.build_starter_lookup(tablero)
    assert CLAVE not in senal[CABRERA]

    from scripts.run_validation_gate import TESTS
    assert "src.analysis.test_el_cero_de_la_misma_jornada_v1" in TESTS
    # Encendido en produccion el 09/12/2026 (plan del gestor): ya no se
    # exige que falte del YAML.
    from src.telemetry.el_tablon import QUE_HACE
    assert "jornada que se alinea" in QUE_HACE[ENV_CERO]


TESTS = [
    test_la_marca_es_pura_y_es_la_regla_de_las_marcas,
    test_el_lookup_lleva_la_marca_solo_encendido_y_solo_a_quien_le_toca,
    test_el_tablero_del_once_la_deja_pasar_solo_si_la_trae,
    test_el_once_solo_con_el_cero_de_la_misma_jornada,
    test_el_caso_real_del_05_12_a_la_01_12,
    test_el_monitor_con_el_cero_de_otra_jornada_hace_lo_de_apagado,
    test_la_prueba_del_once_sabe_de_que_jornada_es_la_pagina,
    test_nunca_lanza_y_esta_en_la_verja,
]


if __name__ == "__main__":
    for prueba in TESTS:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(TESTS)} pruebas en verde")
