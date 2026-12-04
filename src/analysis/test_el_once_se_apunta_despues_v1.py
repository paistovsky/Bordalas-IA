"""
EL ONCE SE APUNTA DESPUES (05/12/2026). Guardias de
`BORDALAS_EL_ONCE_SE_APUNTA_DESPUES` (`el_once_que_jugo.se_apunta_despues`,
`la_hora_de_la_foto` y `anotar_el_once_despues`, cableado en
`dashboard_state.build_dashboard_state`).

EL CASO, CON LAS HORAS DE VERDAD (J15, vie 04/12, primer saque 21:00 Madrid)

    El colector sella la foto con `datetime.now()` sin zona en un runner con
    `TZ: Europe/Madrid`. El panel lo leia como UTC:

        vuelta de las 19:07  foto «2026-12-04T19:11:03.706305»  (18:11 UTC)
            -> el libro apunto el 5-3-2 con Cabrera, `anotado_en`
               19:11:03Z, «49 min de margen» (eran 109).
        vuelta de las 20:07  foto «2026-12-04T20:13:17.829700»  (19:13 UTC)
            -> guardo el 4-4-2 con Ramon (19:13:06Z) y el panel dijo «El
               primer partido ya empezo» a 47 minutos del saque.

QUE SE COMPRUEBA

    1. Nace apagado, un lector, frase en el tablon, en la verja y no en el
       YAML.
    2. La hora de la foto: sin zona es Madrid (invierno y verano); con zona,
       tal cual; basura, None.
    3. Con el reloj de siempre (apagado) se reproduce lo que paso.
    4. Con la hora buena, la vuelta de las 19:07 NO apunta (aun no se ha
       abierto la ventana) y la de las 20:07 apunta el 4-4-2.
    5. Con la linea vieja ya escrita (la del reloj adelantado), la vuelta de
       las 20:07 la REESCRIBE: una sola linea por jornada, con
       `primer_apunte`, y las otras jornadas byte a byte.
    6. Mismo once: no se toca el fichero. Despues del saque, tampoco. Un
       once a medias, tampoco.
    7. Apagado, el panel llama a `anotar_el_once` con su reloj de siempre y
       la linea es la de antes (sin claves nuevas).
    8. Con basura no lanza.

Sin red, con ficheros temporales y horas fijas (doctrina 50).
"""

from __future__ import annotations

import json
import os
import sys
import tempfile

from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.analysis import el_once_que_jugo as M                      # noqa: E402


ENV = "BORDALAS_EL_ONCE_SE_APUNTA_DESPUES"

RONDA = 4921
JORNADA = 15
PRIMER_PARTIDO = "2026-12-04T21:00:00+01:00"
VENTANA = "2026-12-04T19:30:00+01:00"

ONCE_532 = [7003, 28115, 11800, 23840, 33839, 42277, 29661, 12403, 41418, 35678, 12494]
ONCE_442 = [7003, 28115, 23840, 33839, 42277, 29661, 12403, 41418, 41411, 35678, 12494]

FOTO_19 = {"timestamp": "2026-12-04T19:11:03.706305"}
FOTO_20 = {"timestamp": "2026-12-04T20:13:17.829700"}
FOTO_22 = {"timestamp": "2026-12-04T22:10:19.000000"}

# La linea de la J14, que no se puede mover al reescribir la J15.
LINEA_J14 = {"round_id": 4911, "matchday": 14, "formation": "3-4-3",
             "players": [7003, 28115, 11800, 23840, 29661, 12403, 41418, 41411, 26271, 35678, 12494],
             "anotado_en": "2026-11-27T19:12:27.337172+00:00",
             "primer_partido": "2026-11-27T21:00:00+01:00", "minutos_de_margen": 48,
             "ventana_desde": "2026-11-27T19:30:00+01:00",
             "guardado_en": "2026-11-24T00:10:31+00:00", "origen": "BIWENGER_USER_LINEUP"}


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


class _EntornoRoto:
    def get(self, *a, **k):
        raise RuntimeError("el entorno no se puede leer")


def _once(ids, dibujo, guardado=1764829986):
    return {"type": dibujo, "date": guardado, "players": [{"id": p} for p in ids]}


def _reloj_de_siempre(foto):
    """`dashboard_state._momento_de_la_foto`: el sello sin zona, como UTC."""
    from src.telemetry.dashboard_state import _momento_de_la_foto
    return _momento_de_la_foto(foto)


def _apuntar_de_siempre(libro, foto, once):
    return M.anotar_el_once(RONDA, once, PRIMER_PARTIDO, _reloj_de_siempre(foto),
                            desde=VENTANA, ruta=libro, matchday=JORNADA)


def _apuntar_despues(libro, foto, once):
    return M.anotar_el_once_despues(RONDA, once, PRIMER_PARTIDO, M.la_hora_de_la_foto(foto),
                                    desde=VENTANA, ruta=libro, matchday=JORNADA)


def _lineas(libro):
    return [json.loads(x) for x in Path(libro).read_text(encoding="utf-8").splitlines() if x.strip()]


# ------------------------------------------------------------------
# 1. APAGADO, UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_nace_apagado_un_lector_y_su_frase():
    assert M.ENV_SE_APUNTA_DESPUES == ENV
    with _Entorno(**{ENV: None}):
        assert M.se_apunta_despues() is False
    for valor in ("", "0", "off", "no", "2", "  "):
        with _Entorno(**{ENV: valor}):
            assert M.se_apunta_despues() is False, valor
    for valor in ("1", "true", "si", "yes", " Yes "):
        with _Entorno(**{ENV: valor}):
            assert M.se_apunta_despues() is True, valor
    with _Entorno(**{ENV: "1"}):
        os.environ.pop(ENV, None)
        assert M.se_apunta_despues() is False
    real = os.environ
    os.environ = _EntornoRoto()
    try:
        assert M.se_apunta_despues() is False
    finally:
        os.environ = real
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if ENV in camino.read_text(errors="ignore") and camino.name != "el_tablon.py":
            lectores.append(camino.name)
    assert lectores == ["el_once_que_jugo.py"], lectores
    from src.telemetry.el_tablon import QUE_HACE
    assert ENV in QUE_HACE and len(QUE_HACE[ENV]) > 40
    yml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yml
    from scripts.run_validation_gate import TESTS
    assert "src.analysis.test_el_once_se_apunta_despues_v1" in TESTS


# ------------------------------------------------------------------
# 2. LA HORA DE LA FOTO
# ------------------------------------------------------------------

def test_la_hora_de_la_foto():
    utc = timezone.utc
    assert M.la_hora_de_la_foto(FOTO_20) == datetime(2026, 12, 4, 19, 13, 17, 829700, tzinfo=utc)
    # En verano son dos horas (J9: 18:09 de Madrid = 16:09 UTC).
    assert M.la_hora_de_la_foto({"timestamp": "2026-10-16T18:09:23"}) == \
        datetime(2026, 10, 16, 16, 9, 23, tzinfo=utc)
    # Con zona, tal cual.
    assert M.la_hora_de_la_foto({"timestamp": "2026-12-04T19:11:03+00:00"}) == \
        datetime(2026, 12, 4, 19, 11, 3, tzinfo=utc)
    assert M.la_hora_de_la_foto({"timestamp": datetime(2026, 12, 4, 20, 0)}) == \
        datetime(2026, 12, 4, 19, 0, tzinfo=utc)
    for basura in (None, {}, {"timestamp": None}, {"timestamp": "x"}, "x", 3, {"timestamp": 7}):
        assert M.la_hora_de_la_foto(basura) is None, basura
    # El reloj de siempre se adelanta una hora: esa es la causa.
    assert (_reloj_de_siempre(FOTO_20) - M.la_hora_de_la_foto(FOTO_20)).total_seconds() == 3600


# ------------------------------------------------------------------
# 3-4. LA J15
# ------------------------------------------------------------------

def test_con_el_reloj_de_siempre_se_reproduce_la_j15():
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        a_las_19 = _apuntar_de_siempre(libro, FOTO_19, _once(ONCE_532, "5-3-2"))
        assert a_las_19["anotado"] is True and a_las_19["minutos_de_margen"] == 49
        a_las_20 = _apuntar_de_siempre(libro, FOTO_20, _once(ONCE_442, "4-4-2"))
        assert a_las_20["anotado"] is False and "ya empezo" in a_las_20["reason"]
        (fila,) = _lineas(libro)
        assert fila["formation"] == "5-3-2" and fila["anotado_en"].startswith("2026-12-04T19:11:03")


def test_con_la_hora_buena_se_apunta_el_de_la_ultima_vuelta():
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        a_las_19 = _apuntar_despues(libro, FOTO_19, _once(ONCE_532, "5-3-2"))
        assert a_las_19["anotado"] is False and "Todavia no toca" in a_las_19["reason"]
        assert not libro.exists()
        a_las_20 = _apuntar_despues(libro, FOTO_20, _once(ONCE_442, "4-4-2"))
        assert a_las_20["anotado"] is True and a_las_20["reanotado"] is False
        assert a_las_20["minutos_de_margen"] == 47
        (fila,) = _lineas(libro)
        assert fila["formation"] == "4-4-2" and sorted(fila["players"]) == sorted(ONCE_442)
        assert fila["anotado_en"] == "2026-12-04T19:13:17.829700+00:00"
        assert fila["se_apunta_despues"] is True and fila["matchday"] == JORNADA
        # Despues del saque, nada.
        antes = libro.read_bytes()
        tarde = _apuntar_despues(libro, FOTO_22, _once(ONCE_532, "5-3-2"))
        assert tarde["anotado"] is False and "ya empezo" in tarde["reason"]
        assert libro.read_bytes() == antes


# ------------------------------------------------------------------
# 5-6. LA REESCRITURA
# ------------------------------------------------------------------

def test_la_ultima_vuelta_reescribe_la_linea_vieja():
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        libro.write_text(json.dumps(LINEA_J14, ensure_ascii=False) + "\n", encoding="utf-8")
        # La linea vieja, con el reloj de siempre.
        assert _apuntar_de_siempre(libro, FOTO_19, _once(ONCE_532, "5-3-2"))["anotado"]
        j14_antes = libro.read_text(encoding="utf-8").splitlines()[0]

        hecho = _apuntar_despues(libro, FOTO_20, _once(ONCE_442, "4-4-2"))
        assert hecho["anotado"] is True and hecho["reanotado"] is True, hecho
        lineas = libro.read_text(encoding="utf-8").splitlines()
        assert len(lineas) == 2 and lineas[0] == j14_antes
        fila = json.loads(lineas[1])
        assert fila["round_id"] == RONDA and fila["formation"] == "4-4-2"
        assert sorted(fila["players"]) == sorted(ONCE_442)
        assert fila["reanotado_en"] == "2026-12-04T19:13:17.829700+00:00"
        assert fila["primer_apunte"]["formation"] == "5-3-2"
        assert fila["primer_apunte"]["anotado_en"].startswith("2026-12-04T19:11:03")
        assert sorted(fila["primer_apunte"]["players"]) == sorted(ONCE_532)
        # Lo que lee el marcador: una linea por jornada, la buena.
        assert M.onces_anotados(libro)[RONDA]["formation"] == "4-4-2"
        assert not (Path(carpeta) / "onces.jsonl.tmp").exists()

        # Mismo once otra vez: no se toca el fichero.
        antes = libro.read_bytes()
        igual = _apuntar_despues(libro, FOTO_20, _once(list(reversed(ONCE_442)), "4-4-2"))
        assert igual["anotado"] is False and "mismo once" in igual["reason"]
        assert libro.read_bytes() == antes

        # Un once a medias, tampoco.
        medias = _apuntar_despues(libro, FOTO_20, _once(ONCE_532[:10], "5-3-2"))
        assert medias["anotado"] is False and libro.read_bytes() == antes

        # Despues del saque, tampoco.
        tarde = _apuntar_despues(libro, FOTO_22, _once(ONCE_532, "5-3-2"))
        assert tarde["anotado"] is False and libro.read_bytes() == antes


# ------------------------------------------------------------------
# 7. APAGADO, LO DE SIEMPRE
# ------------------------------------------------------------------

def test_apagado_el_panel_llama_como_siempre():
    # La linea de `anotar_el_once` sin `extra` no trae claves nuevas.
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        _apuntar_de_siempre(libro, FOTO_19, _once(ONCE_532, "5-3-2"))
        (fila,) = _lineas(libro)
        assert set(fila) == {"round_id", "matchday", "formation", "players", "anotado_en",
                             "primer_partido", "minutos_de_margen", "ventana_desde",
                             "guardado_en", "origen"}, sorted(fila)
    # El panel: con el interruptor quitado, la llamada de siempre con el
    # reloj de siempre; la nueva, solo detras de `se_apunta_despues()`.
    fuente = (RAIZ / "src" / "telemetry" / "dashboard_state.py").read_text(encoding="utf-8")
    trozo = fuente[fuente.index("if se_apunta_despues():"):fuente.index("market_status = (")]
    rama_nueva, rama_vieja = trozo.split("        else:\n", 1)
    assert "anotar_el_once_despues(" in rama_nueva and "la_hora_de_la_foto(snapshot)" in rama_nueva
    assert "anotar_el_once(" in rama_vieja and "ahora=_momento_de_la_foto(snapshot)" in rama_vieja
    assert "anotar_el_once_despues" not in rama_vieja


# ------------------------------------------------------------------
# 8. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        for once in (None, "x", {"players": "x"}, {"players": [None, "y"]}):
            r = M.anotar_el_once_despues(RONDA, once, PRIMER_PARTIDO, M.la_hora_de_la_foto(FOTO_20),
                                         desde=VENTANA, ruta=libro, matchday=JORNADA)
            assert r["anotado"] is False and isinstance(r["reason"], str)
        for ahora in (None, "x", 3):
            r = M.anotar_el_once_despues(RONDA, _once(ONCE_442, "4-4-2"), PRIMER_PARTIDO, ahora,
                                         desde=VENTANA, ruta=libro)
            assert r["anotado"] is False
        r = M.anotar_el_once_despues(None, None, None, None)
        assert r["anotado"] is False and r["reanotado"] is False
        # Un libro con lineas rotas: se reescribe la de la jornada y lo
        # demas se queda.
        libro.write_text("no es json\n" + json.dumps({"round_id": RONDA, "formation": "5-3-2",
                                                      "players": ONCE_532}) + "\n[1]\n",
                         encoding="utf-8")
        hecho = _apuntar_despues(libro, FOTO_20, _once(ONCE_442, "4-4-2"))
        assert hecho["reanotado"] is True, hecho
        lineas = libro.read_text(encoding="utf-8").splitlines()
        assert lineas[0] == "no es json" and lineas[2] == "[1]"
        assert M._mismo_once(None, None) is False
        assert M._reescribir_la_jornada(Path(carpeta) / "no_existe.jsonl", RONDA, {}) is False


TESTS = [
    test_nace_apagado_un_lector_y_su_frase,
    test_la_hora_de_la_foto,
    test_con_el_reloj_de_siempre_se_reproduce_la_j15,
    test_con_la_hora_buena_se_apunta_el_de_la_ultima_vuelta,
    test_la_ultima_vuelta_reescribe_la_linea_vieja,
    test_apagado_el_panel_llama_como_siempre,
    test_con_basura_no_lanza,
]


if __name__ == "__main__":
    for prueba in TESTS:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(TESTS)} pruebas en verde")
