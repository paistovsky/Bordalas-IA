"""
EL ONCE CALIBRADO (05/12/2026). Guardias de `BORDALAS_EL_CERO_DE_FF` y
`BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA` (`src/analysis/el_once_calibrado.py`,
cableados en `lineup_engine.weekly_expected_value` / `prepare_players` /
`build_lineup` y `lineup_monitor.build_lineup_monitor_state`), y de las
piezas de `scripts/la_prueba_del_once.py`.

QUE SE COMPRUEBA

    1. Nacen apagados, se leen en un sitio al llamarse, nunca lanzan, tienen
       frase en el tablon, estan en la verja y NO en el YAML.
    2. Sin los argumentos nuevos, la vara es la de siempre (la cuenta de
       main, escrita aqui a mano) y la tabla de banquillo no se ha tocado.
    3. (a) solo toca el 0 % EXACTO (no None, no 1 %), con 0,05 de
       participacion; (b) solo quita el factor cuando hay posicion.
    4. El once de la J15 a las 21:07 (Cabrera al 0 % de la confirmada):
       apagado, el 5-3-2 con Cabrera de main; con (a), el 4-4-2 con Ramon,
       tambien con un 0 % de una POSIBLE. Un Dios al 0 % sin motivo sigue
       jugando (la regla del dueño no cambia).
    5. Con (b), la vara del once es la cruda (sin factor) jugador a jugador.
    6. Quien valora (`build_lineup` sin los argumentos) ve lo de siempre
       aunque los interruptores esten puestos.
    7. El monitor pide los argumentos solo con su interruptor, y con (a) a
       las 21:07 deja el 4-4-2 puesto (KEEP).
    8. La prueba hacia atras: el Spearman con empates y los puntos de la
       ronda con un aplazado, un adelantado y la foto del lunes.
       Y su selector (una aproximacion: no llama a `build_lineup`) da en el
       caso Cabrera el mismo dibujo, los mismos once y la misma vara que
       `build_lineup` en las cuatro variantes.
    9. Con basura no lanza.

Sin red, sin `data/`, con el tablero en carpetas temporales. Cada prueba pone
y quita sus interruptores (doctrina 104). Reutiliza la plantilla y el tablero
del caso Cabrera de `test_el_que_se_queda_sin_dato_v1`.
"""

from __future__ import annotations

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
import src.analysis.lineup_monitor as monitor                       # noqa: E402

from src.analysis import el_once_calibrado as M                     # noqa: E402
from src.analysis import test_el_que_se_queda_sin_dato_v1 as caso   # noqa: E402
from src.analysis.position_factor import factor_for                 # noqa: E402


ENV_CERO = "BORDALAS_EL_CERO_DE_FF"
ENV_SIN_FACTOR = "BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA"

# Los del once que podrian cambiar lo que se mide aqui y no son de esta
# guardia: se quitan mientras corre (doctrina 104).
AJENOS = {
    "BORDALAS_EL_CALENDARIO_EN_EL_ONCE": None,
    "BORDALAS_EL_ONCE_SIN_LOS_QUE_SE_VAN": None,
    "BORDALAS_EL_ONCE_QUE_SE_PUEDE_ESCRIBIR": None,
    "BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO": None,
    # La veda y el once en juego (08/12): bloquean el SAVE_LINEUP con el
    # calendario real; blindaje por si algun dia los mira el monitor.
    "BORDALAS_LA_VEDA_DEL_APLAZADO": None,
    "BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO": None,
    "BORDALAS_CALIDAD_ETIQUETA": None,
    "BORDALAS_VARA_PLANA": None,
    ENV_CERO: None,
    ENV_SIN_FACTOR: None,
    # El once pesa la titularidad (16/12/2026): cambia la vara del once
    # (`--con BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD`).
    "BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD": None,
    # Que se vea si FF falla (30/12/2026, V7): clasifica los estados con
    # apercibido y marca la firma de la cache del lookup
    # (`--con BORDALAS_FF_SE_VE_SI_FALLA`).
    "BORDALAS_FF_SE_VE_SI_FALLA": None,
}

CABRERA, RAMON, YAMAL = caso.CABRERA, caso.RAMON, caso.YAMAL

# La tabla de banquillo de main, tal cual (05/12/2026). No se toca.
TABLA_DE_MAIN = {60: 0.70, 50: 0.50, 40: 0.35, 30: 0.20, 25: 0.45, 20: 0.08, 10: 0.03}
CALIDAD_DE_MAIN = {60: 1.00, 50: 0.92, 40: 0.80, 30: 0.62, 25: 0.50, 20: 0.38, 10: 0.25}


_Entorno = caso._Entorno
_EntornoRoto = caso._EntornoRoto


def _vara_de_main(jer, prob, posicion=None, calidad=None):
    """La cuenta de `weekly_expected_value` de main, escrita a mano."""
    if prob is None:
        return 0.0
    escalon = int(jer) if jer else 30
    if escalon not in CALIDAD_DE_MAIN:
        escalon = 30
    titular = max(0.0, min(1.0, float(prob) / 100.0))
    participacion = titular + (1.0 - titular) * TABLA_DE_MAIN[escalon]
    vara = participacion * (calidad if calidad is not None else CALIDAD_DE_MAIN[escalon])
    return vara if posicion is None else vara * factor_for(posicion)


# ------------------------------------------------------------------
# 1. APAGADOS, UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_nacen_apagados_un_lector_y_su_frase():
    assert (M.ENV_EL_CERO_DE_FF, M.ENV_SIN_FACTOR_DE_LINEA) == (ENV_CERO, ENV_SIN_FACTOR)
    with _Entorno(**AJENOS):
        assert M.el_cero_de_ff() is False and M.sin_factor_de_linea() is False
        assert M.argumentos_del_once() == {}
    for valor in ("", "0", "off", "no", "2", "  ", "false"):
        with _Entorno(**{**AJENOS, ENV_CERO: valor, ENV_SIN_FACTOR: valor}):
            assert M.argumentos_del_once() == {}, valor
    for valor in ("1", "true", "si", "yes", " TRUE ", "Si"):
        with _Entorno(**{**AJENOS, ENV_CERO: valor}):
            assert M.argumentos_del_once() == {"el_cero_de_ff": True}, valor
        with _Entorno(**{**AJENOS, ENV_SIN_FACTOR: valor}):
            assert M.argumentos_del_once() == {"sin_factor_de_linea": True}, valor
    with _Entorno(**{**AJENOS, ENV_CERO: "1", ENV_SIN_FACTOR: "1"}):
        assert M.argumentos_del_once() == {"el_cero_de_ff": True, "sin_factor_de_linea": True}
        # Al llamarse, no al importarse.
        os.environ.pop(ENV_CERO, None)
        assert M.argumentos_del_once() == {"sin_factor_de_linea": True}
    # Nunca lanza.
    real = os.environ
    os.environ = _EntornoRoto()
    try:
        assert M.el_cero_de_ff() is False and M.sin_factor_de_linea() is False
        assert M.argumentos_del_once() == {}
        assert monitor._los_arreglos_del_once() == {}
    finally:
        os.environ = real
    # Un solo lector de cada uno.
    for env in (ENV_CERO, ENV_SIN_FACTOR):
        lectores = []
        for camino in (RAIZ / "src").rglob("*.py"):
            if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
                continue
            if env in camino.read_text(errors="ignore") and camino.name != "el_tablon.py":
                lectores.append(camino.name)
        assert lectores == ["el_once_calibrado.py"], (env, lectores)
        from src.telemetry.el_tablon import QUE_HACE
        assert env in QUE_HACE and len(QUE_HACE[env]) > 40
        # EL_CERO_DE_FF se encendio el 09/12/2026 (plan del gestor); SIN
        # FACTOR DE LINEA no se enciende (empeora 5 pts en J10-J14).
        yml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
        if env == ENV_SIN_FACTOR:
            assert env not in yml, env
    from scripts.run_validation_gate import TESTS
    assert "src.analysis.test_el_once_calibrado_v1" in TESTS


# ------------------------------------------------------------------
# 2-3. LA VARA
# ------------------------------------------------------------------

def test_la_vara_de_siempre_sin_los_argumentos():
    assert motor.HIERARCHY_BENCH_APPEARANCE == TABLA_DE_MAIN
    assert motor.HIERARCHY_MATCH_QUALITY == CALIDAD_DE_MAIN
    assert motor.PARTICIPACION_AL_CERO_DE_FF == 0.05
    with _Entorno(**AJENOS):
        for jer in (None, 0, 10, 20, 25, 30, 40, 50, 60, 99):
            for prob in (None, 0, 0.0, 1, 40, 99.5, 100, 130):
                for pos in (None, 1, 2, 3, 4):
                    for calidad in (None, 0.0, 0.5, 1.4):
                        esperado = _vara_de_main(jer, prob, pos, calidad)
                        assert motor.weekly_expected_value(jer, prob, pos, calidad) == esperado
                        # Y con los argumentos a su valor de «no»: lo mismo.
                        assert motor.weekly_expected_value(
                            jer, prob, pos, calidad,
                            participacion_al_cero=None, sin_factor_de_linea=False,
                        ) == esperado


def test_el_cero_solo_el_cero_exacto():
    with _Entorno(**AJENOS):
        for jer in (60, 50, 40, 30, 25, 20, 10, None):
            for pos in (None, 2, 3):
                for calidad in (None, 0.6):
                    nueva = motor.weekly_expected_value(jer, 0.0, pos, calidad, participacion_al_cero=0.05)
                    base = (calidad if calidad is not None else CALIDAD_DE_MAIN[jer or 30])
                    esperado = 0.05 * base * (1.0 if pos is None else factor_for(pos))
                    assert abs(nueva - esperado) < 1e-12, (jer, pos, calidad, nueva, esperado)
                    # Baja a todos menos al Descarte (0,03 en la tabla).
                    if TABLA_DE_MAIN[jer or 30] > 0.05:
                        assert nueva < _vara_de_main(jer, 0.0, pos, calidad)
                    # 0 entero, igual.
                    assert motor.weekly_expected_value(jer, 0, pos, calidad, participacion_al_cero=0.05) == nueva
                    # Un None no es un 0; un 1 % no es un 0.
                    assert motor.weekly_expected_value(jer, None, pos, calidad, participacion_al_cero=0.05) == 0.0
                    for prob in (1, 0.5, 40, 100):
                        assert motor.weekly_expected_value(jer, prob, pos, calidad, participacion_al_cero=0.05) == \
                            _vara_de_main(jer, prob, pos, calidad)
        # El caso: un Clave al 0 % ya no le gana a un Revulsivo al 40 %.
        cabrera = motor.weekly_expected_value(50, 0.0, 2, 0.8636, participacion_al_cero=0.05)
        ramon = motor.weekly_expected_value(25, 40.0, 3, 0.4103, participacion_al_cero=0.05)
        assert cabrera < ramon


def test_sin_factor_solo_con_posicion():
    with _Entorno(**AJENOS):
        for jer in (60, 50, 25):
            for prob in (0.0, 40, 90):
                for pos in (1, 2, 3, 4):
                    cruda = _vara_de_main(jer, prob, None, 0.7)
                    assert motor.weekly_expected_value(jer, prob, pos, 0.7, sin_factor_de_linea=True) == cruda
                assert motor.weekly_expected_value(jer, prob, None, 0.7, sin_factor_de_linea=True) == \
                    _vara_de_main(jer, prob, None, 0.7)
                # Los dos juntos.
                assert motor.weekly_expected_value(
                    jer, 0.0, 3, 0.7, participacion_al_cero=0.05, sin_factor_de_linea=True
                ) == 0.05 * 0.7


# ------------------------------------------------------------------
# 4-6. EL ONCE DE LA J15 A LAS 21:07
# ------------------------------------------------------------------

def _once(tablero, entorno=None, **argumentos):
    """`build_lineup` con ese tablero (sin red ni `data/`), con los
    `argumentos` del once. Devuelve (ids, formacion, once).

    Con `el_cero_de_ff` el interruptor del cero se pone, como en
    produccion (el monitor solo pide el argumento con el interruptor): desde
    el parche del 05/12/2026 el 0,05 necesita ademas la marca del lookup
    (`al_cero_en_esta_jornada`), que solo pone el interruptor. Lo que se
    pase en `entorno` manda."""
    original = lookup.BOARD_FILE
    antes = lookup.expected_matchday()
    del_cero = {ENV_CERO: "1"} if argumentos.get("el_cero_de_ff") else {}
    with tempfile.TemporaryDirectory() as carpeta, \
            _Entorno(**{**AJENOS, **del_cero, **(entorno or {})}):
        lookup.BOARD_FILE = Path(carpeta) / "board.json"
        lookup.BOARD_FILE.write_text(json.dumps(tablero), encoding="utf-8")
        lookup.set_expected_matchday(15)
        motor._MULTISOURCE_STARTER_CACHE.clear()
        try:
            foto = caso._foto(plantilla=list(caso.SQUAD), once=None, mercado=())
            once = motor.build_lineup(foto, {"lookup": {}}, **argumentos)
        finally:
            lookup.BOARD_FILE = original
            lookup.set_expected_matchday(antes)
            motor._MULTISOURCE_STARTER_CACHE.clear()
    return sorted(p["id"] for p in once["selected"]), once["formation_name"], once


def _al_cero(pagina="CONFIRMADA"):
    return caso._entrada(CABRERA, pagina=pagina, prob=0.0)


def test_el_once_de_las_21_07():
    tablero = caso._tablero_del_once(_al_cero())

    # Apagado (sin argumentos): lo de main, el 5-3-2 con Cabrera.
    ids, dibujo, once = _once(tablero)
    assert (ids, dibujo) == (sorted(caso.ONCE_532), "5-3-2"), (ids, dibujo)
    assert round(caso._vara(once, CABRERA), 3) == 0.340 and round(caso._vara(once, RAMON), 3) == 0.315

    # (a): el 4-4-2 con Ramon. Cabrera, con 0,05 de participacion.
    ids, dibujo, once = _once(tablero, el_cero_de_ff=True)
    assert (ids, dibujo) == (sorted(caso.ONCE_442), "4-4-2"), (ids, dibujo)
    assert round(caso._vara(once, CABRERA), 3) == 0.034 < caso._vara(once, RAMON)

    # (a) mira el 0 % de FF, sea de la confirmada o de una POSIBLE.
    ids, dibujo, _ = _once(caso._tablero_del_once(_al_cero("POSIBLE")), el_cero_de_ff=True)
    assert (ids, dibujo) == (sorted(caso.ONCE_442), "4-4-2"), (ids, dibujo)

    # La regla del Dios no cambia: Yamal (Dios) al 0 % sin motivo y sano
    # juega, con (a) y sin el.
    assert caso.SQUAD[YAMAL][5] == motor.MANDATORY_HIERARCHY_VALUE
    tablero_y = caso._tablero_del_once(_al_cero())
    tablero_y["players"] = [p for p in tablero_y["players"] if p["player_id"] != YAMAL] + \
        [caso._entrada(YAMAL, prob=0.0)]
    original = caso._foto

    def foto_con_yamal_sano(**kw):
        f = original(**kw)
        for j in f["my_team"]:
            if j["id"] == YAMAL:
                j["status"] = "ok"
        return f

    caso._foto = foto_con_yamal_sano
    try:
        assert YAMAL in _once(tablero_y, el_cero_de_ff=True)[0]
        assert YAMAL in _once(tablero_y)[0]
    finally:
        caso._foto = original


def test_sin_factor_la_vara_del_once_es_la_cruda():
    tablero = caso._tablero_del_once(caso._entrada(CABRERA, prob=90.0))
    _, _, con = _once(tablero, sin_factor_de_linea=True)
    _, _, sin = _once(tablero)
    vistos = 0
    # El factor con el que se compara, con los ajenos quitados como en
    # `_once` (doctrina 104; integracion del sprint 1, 05/12/2026): con el
    # paso 0 (todos puestos) `BORDALAS_VARA_PLANA` dejaba `factor_for` en 1,0
    # fuera de `_once` y la cuenta no cuadraba (Kike: 0,897 frente a 0,706).
    with _Entorno(**AJENOS):
        for p in caso.SQUAD:
            a, b = caso._vara(con, p), caso._vara(sin, p)
            if a is None or b is None:
                continue
            posicion = caso.SQUAD[p][3]
            assert abs(b - a * factor_for(posicion)) < 1e-9, (p, a, b)
            vistos += 1
    assert vistos >= 10, vistos


def test_quien_valora_ve_lo_de_siempre():
    tablero = caso._tablero_del_once(_al_cero())
    quitado = _once(tablero)
    puesto = _once(tablero, entorno={ENV_CERO: "1", ENV_SIN_FACTOR: "1"})
    assert quitado[:2] == puesto[:2] == (sorted(caso.ONCE_532), "5-3-2")
    for p in caso.SQUAD:
        assert caso._vara(quitado[2], p) == caso._vara(puesto[2], p), p


# ------------------------------------------------------------------
# 7. EL MONITOR
# ------------------------------------------------------------------

def _monitor(tablero, entorno, once_puesto, formacion):
    pedidos = []
    original = (monitor.build_lineup, monitor.load_lineup_monitor_state, lookup.BOARD_FILE)
    antes = lookup.expected_matchday()

    def espia(snapshot, *args, **kwargs):
        pedidos.append({k: v for k, v in kwargs.items() if k in ("el_cero_de_ff", "sin_factor_de_linea")})
        return motor.build_lineup(snapshot, {"lookup": {}}, *args, **kwargs)

    with tempfile.TemporaryDirectory() as carpeta, _Entorno(**{**AJENOS, **entorno}):
        lookup.BOARD_FILE = Path(carpeta) / "board.json"
        lookup.BOARD_FILE.write_text(json.dumps(tablero), encoding="utf-8")
        lookup.set_expected_matchday(15)
        motor._MULTISOURCE_STARTER_CACHE.clear()
        monitor.build_lineup = espia
        monitor.load_lineup_monitor_state = lambda: None
        try:
            foto = caso._foto(plantilla=list(caso.SQUAD), once=once_puesto, formacion=formacion)
            estado = monitor.build_lineup_monitor_state(foto, persist=False)
        finally:
            monitor.build_lineup, monitor.load_lineup_monitor_state, lookup.BOARD_FILE = original
            lookup.set_expected_matchday(antes)
            motor._MULTISOURCE_STARTER_CACHE.clear()
    return estado, pedidos


def test_el_monitor_pide_solo_con_el_interruptor():
    tablero = caso._tablero_del_once(_al_cero())

    apagado, pedidos = _monitor(tablero, {}, caso.ONCE_442, "4-4-2")
    assert pedidos == [{}], pedidos
    assert apagado["action"] == "UPDATE_LINEUP" and CABRERA in [p["id"] for p in apagado["lineup"]["selected"]]

    puesto, pedidos = _monitor(tablero, {ENV_CERO: "1"}, caso.ONCE_442, "4-4-2")
    assert pedidos == [{"el_cero_de_ff": True}], pedidos
    assert puesto["action"] == "KEEP_LINEUP" and puesto["should_save"] is False, puesto["action"]

    _, pedidos = _monitor(tablero, {ENV_SIN_FACTOR: "si"}, caso.ONCE_442, "4-4-2")
    assert pedidos == [{"sin_factor_de_linea": True}], pedidos

    _, pedidos = _monitor(tablero, {ENV_CERO: "yes", ENV_SIN_FACTOR: "true"}, caso.ONCE_442, "4-4-2")
    assert pedidos == [{"el_cero_de_ff": True, "sin_factor_de_linea": True}], pedidos


# ------------------------------------------------------------------
# 8. LA PRUEBA HACIA ATRAS
# ------------------------------------------------------------------

def test_la_prueba_del_once_spearman_y_puntos_de_la_ronda():
    from scripts import la_prueba_del_once as P

    assert abs(P.spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1.0) < 1e-12
    assert abs(P.spearman([1, 2, 3, 4], [4, 3, 2, 1]) + 1.0) < 1e-12
    # Empates con rango medio.
    assert abs(P.spearman([1, 1, 2, 3], [1, 2, 3, 4]) - P._pearson([0.5, 0.5, 2, 3], [0, 1, 2, 3])) < 1e-12
    assert P.spearman([1, 2], [1, 2]) is None

    utc = timezone.utc
    k = lambda d, h: datetime(2026, 11, d, h, 0, tzinfo=utc)           # noqa: E731
    calendario = {"partidos": [
        (k(21, 20), 13, "a", "b"),       # J13 del equipo a, sabado
        (k(23, 20), 13, "c", "d"),       # J13 del lunes
        (k(28, 15), 14, "a", "c"),       # J14
        (k(26, 18), 23, "d", "x"),       # adelantado de la J23 entre medias
    ], "primer_saque": {}}
    fotos = [
        (k(20, 19), "viernes", {1: (10, 5), 2: (20, 5), 3: (30, 5)}),
        (k(23, 22), "cierre lunes", {1: (16, 6), 2: (20, 5), 3: (30, 5)}),   # el lunes, sin puntuar
        (k(24, 7), "martes", {1: (16, 6), 2: (27, 6), 3: (30, 5)}),
        (k(27, 19), "viernes sig.", {1: (16, 6), 2: (27, 6), 3: (35, 7)}),
    ]
    r = P.puntos_de_la_ronda(1, 13, "a", calendario, fotos)
    assert (r["pts"], r["jugo"]) == (6, 1), r
    # El del lunes: la foto de las 22:00 no lo tiene; la del martes si.
    r = P.puntos_de_la_ronda(2, 13, "c", calendario, fotos)
    assert (r["pts"], r["jugo"]) == (7, 1), r
    # El del adelantado: su partido de la J13 y el de la J23 caen entre las
    # mismas fotos; la de despues tiene que ser anterior al adelantado.
    r = P.puntos_de_la_ronda(3, 13, "d", calendario, fotos)
    assert (r["pts"], r["jugo"]) == (0, 0), r
    # Sin partido en la ronda: 0 y no jugo. Sin equipo: sin dato.
    assert P.puntos_de_la_ronda(1, 12, "a", calendario, fotos)["como"] == "SU_EQUIPO_NO_JUEGA"
    assert P.puntos_de_la_ronda(1, 13, None, calendario, fotos)["pts"] is None


def test_el_selector_de_la_prueba_es_el_de_build_lineup_en_el_caso_cabrera():
    """
    LA PRUEBA ELIGE CON UNA APROXIMACION (revision del 05/12). El guion no
    llama a `build_lineup`: elige con `ficha_del_jugador` y
    `elegir_el_once` (la vara de verdad, sin cobertura, calendario,
    confirmada ni local/visitante). Aqui se comprueba que, con las mismas
    entradas (el tablero de las 21:07, la foto y la calidad que mide el
    motor), da el MISMO dibujo, los MISMOS once y la MISMA vara que
    `build_lineup` en las cuatro variantes.
    """
    from scripts import la_prueba_del_once as P
    from src.analysis.calidad_medida import calidad_para_la_vara

    argumentos = {
        "hoy": {},
        "cero": {"el_cero_de_ff": True},
        "sin_factor": {"sin_factor_de_linea": True},
        "los_dos": {"el_cero_de_ff": True, "sin_factor_de_linea": True},
    }
    assert set(argumentos) == set(P.VARIANTES)
    esperado = {"hoy": "5-3-2", "cero": "4-4-2", "sin_factor": "5-3-2", "los_dos": "4-4-2"}

    tablero = caso._tablero_del_once(_al_cero())
    foto = caso._foto(plantilla=list(caso.SQUAD), once=None, mercado=())
    de_la_foto = {j["id"]: j for j in foto["my_team"]}
    del_tablero = {e["player_id"]: e for e in tablero["players"]}

    # La ficha de la prueba se hace con los ajenos quitados, como `_once`
    # (doctrina 104; integracion del sprint 1, 05/12/2026): con el paso 0
    # (todos puestos) `BORDALAS_VARA_PLANA` quitaba el factor de linea a la
    # ficha y no al once, y la vara no cuadraba (Kike en «hoy»).
    with _Entorno(**AJENOS):
        for variante in P.VARIANTES:
            ids, dibujo, once = _once(tablero, **argumentos[variante])
            fichas = []
            for pid, (_, _, _, posicion, _, jerarquia) in caso.SQUAD.items():
                entrada = del_tablero.get(pid)
                ff = None if entrada is None else (entrada["starter_probability"], entrada["hierarchy"]["value"], 0)
                calidad = calidad_para_la_vara({**de_la_foto[pid], "hierarchy_value": jerarquia})
                fichas.append(P.ficha_del_jugador(pid, posicion, ff, de_la_foto[pid]["status"], calidad, variante))
            dibujo_prueba, once_prueba = P.elegir_el_once(fichas)
            assert (dibujo_prueba, sorted(once_prueba)) == (dibujo, ids) == (esperado[variante], ids), \
                (variante, dibujo_prueba, dibujo)
            # La misma vara, jugador a jugador (Yamal, lesionado, no tiene).
            vistos = 0
            for ficha in fichas:
                if ficha["vara"] is None:
                    continue
                assert abs(ficha["vara"] - caso._vara(once, ficha["id"])) < 1e-12, (variante, ficha["id"])
                vistos += 1
            assert vistos == len(caso.SQUAD) - 1, (variante, vistos)
    # Con (a), el 4-4-2 es el de Ramon y sin Cabrera; sin el, al reves.
    con, sin = _once(tablero, el_cero_de_ff=True)[0], _once(tablero)[0]
    assert RAMON in con and CABRERA not in con and CABRERA in sin and RAMON not in sin


# ------------------------------------------------------------------
# 9. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    original = M.argumentos_del_once
    M.argumentos_del_once = lambda: "basura"
    try:
        assert monitor._los_arreglos_del_once() == {}
    finally:
        M.argumentos_del_once = original

    def revienta():
        raise RuntimeError("x")

    M.argumentos_del_once = revienta
    try:
        assert monitor._los_arreglos_del_once() == {}
    finally:
        M.argumentos_del_once = original


TESTS = [
    test_nacen_apagados_un_lector_y_su_frase,
    test_la_vara_de_siempre_sin_los_argumentos,
    test_el_cero_solo_el_cero_exacto,
    test_sin_factor_solo_con_posicion,
    test_el_once_de_las_21_07,
    test_sin_factor_la_vara_del_once_es_la_cruda,
    test_quien_valora_ve_lo_de_siempre,
    test_el_monitor_pide_solo_con_el_interruptor,
    test_la_prueba_del_once_spearman_y_puntos_de_la_ronda,
    test_el_selector_de_la_prueba_es_el_de_build_lineup_en_el_caso_cabrera,
    test_con_basura_no_lanza,
]


if __name__ == "__main__":
    for prueba in TESTS:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(TESTS)} pruebas en verde")
