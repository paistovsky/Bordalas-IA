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
    2. La hora de la foto: sin zona es la hora LOCAL del proceso (la del
       `TZ` del job; con `zona`, la que se diga: Madrid en invierno y en
       verano); con zona, tal cual; basura, None. Con `TZ=UTC` un sello UTC
       se lee UTC, no una hora atrasado (revision del 05/12).
    3. Con el reloj de siempre (apagado) se reproduce lo que paso.
    4. Con la hora buena, la vuelta de las 19:07 NO apunta (aun no se ha
       abierto la ventana) y la de las 20:07 apunta el 4-4-2.
    5. Con la linea vieja ya escrita (la del reloj adelantado), la vuelta de
       las 20:07 la REESCRIBE: una sola linea por jornada, con
       `primer_apunte`, y las otras jornadas byte a byte.
    6. Mismo once: no se toca el fichero. Despues del saque, tampoco. Un
       once a medias, tampoco.
    7. El panel (`dashboard_state._apuntar_el_once_de_la_jornada`), con
       espias: apagado llama a `anotar_el_once` con `_momento_de_la_foto`;
       encendido, a `anotar_el_once_despues` con `la_hora_de_la_foto`; y
       devuelve tal cual lo que le dan (`reanotado` incluido). Y la J15 de
       punta a punta por el panel, con `TZ=Europe/Madrid`.
    8. Con basura no lanza.
    9. LA JORNADA ES LA DE LALIGA (revision del 05/12): un round retrasado
       no pisa la linea de otra jornada (la J6 con la ventana de la J7);
       dos rounds en la ventana de la misma jornada dejan UNA linea; el
       round retrasado no se cuela en la linea de la jornada buena; el
       mismo numero de jornada de otra temporada no se toca; el primer
       apunte es el primero.

Sin red, con ficheros temporales y horas fijas (doctrina 50).
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time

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
    # La foto del runner, con `TZ: Europe/Madrid`: la zona se da a mano para
    # que la prueba no dependa del TZ de la maquina que corre la verja.
    return M.anotar_el_once_despues(RONDA, once, PRIMER_PARTIDO, M.la_hora_de_la_foto(foto, zona=M.MADRID),
                                    desde=VENTANA, ruta=libro, matchday=JORNADA)


# Cambiar la zona del proceso necesita `time.tzset` (no esta en Windows).
PUEDE_CAMBIAR_LA_ZONA = hasattr(time, "tzset")


class _ZonaDelProceso:
    """Pone `TZ` y llama a `time.tzset()`; al salir, deja la de antes."""

    def __init__(self, zona):
        self.zona = zona

    def __enter__(self):
        self.antes = os.environ.get("TZ")
        os.environ["TZ"] = self.zona
        time.tzset()

    def __exit__(self, *a):
        if self.antes is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = self.antes
        time.tzset()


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
    madrid = M.MADRID
    assert M.la_hora_de_la_foto(FOTO_20, zona=madrid) == datetime(2026, 12, 4, 19, 13, 17, 829700, tzinfo=utc)
    # En verano son dos horas (J9: 18:09 de Madrid = 16:09 UTC).
    assert M.la_hora_de_la_foto({"timestamp": "2026-10-16T18:09:23"}, zona=madrid) == \
        datetime(2026, 10, 16, 16, 9, 23, tzinfo=utc)
    # Con zona, tal cual (y la `zona` de la llamada no cuenta).
    for z in (None, madrid, utc):
        assert M.la_hora_de_la_foto({"timestamp": "2026-12-04T19:11:03+00:00"}, zona=z) == \
            datetime(2026, 12, 4, 19, 11, 3, tzinfo=utc)
    assert M.la_hora_de_la_foto({"timestamp": datetime(2026, 12, 4, 20, 0)}, zona=madrid) == \
        datetime(2026, 12, 4, 19, 0, tzinfo=utc)
    for basura in (None, {}, {"timestamp": None}, {"timestamp": "x"}, "x", 3, {"timestamp": 7}):
        assert M.la_hora_de_la_foto(basura) is None, basura
        assert M.la_hora_de_la_foto(basura, zona=madrid) is None, basura
    # El reloj de siempre se adelanta una hora en el runner: esa es la causa.
    assert (_reloj_de_siempre(FOTO_20) - M.la_hora_de_la_foto(FOTO_20, zona=madrid)).total_seconds() == 3600

    # SIN `zona`, LA HORA LOCAL DEL PROCESO (revision del 05/12): la misma
    # cuenta que `astimezone()` en la maquina que corre esto.
    local = datetime.fromisoformat(FOTO_20["timestamp"]).astimezone(utc)
    assert M.la_hora_de_la_foto(FOTO_20) == local
    if PUEDE_CAMBIAR_LA_ZONA:
        # El job de hoy: `TZ: Europe/Madrid`.
        with _ZonaDelProceso("Europe/Madrid"):
            assert M.la_hora_de_la_foto(FOTO_20) == datetime(2026, 12, 4, 19, 13, 17, 829700, tzinfo=utc)
            assert M.la_hora_de_la_foto({"timestamp": "2026-10-16T18:09:23"}) == \
                datetime(2026, 10, 16, 16, 9, 23, tzinfo=utc)
        # Un job sin TZ: el colector sella en UTC y se lee UTC. Con Madrid
        # fija se leia una hora ATRASADO (19:13 UTC por 20:13 UTC) y el
        # libro podia apuntar hasta 60 min despues del saque.
        with _ZonaDelProceso("UTC"):
            assert M.la_hora_de_la_foto(FOTO_20) == datetime(2026, 12, 4, 20, 13, 17, 829700, tzinfo=utc)
            con_madrid_fija = M.la_hora_de_la_foto(FOTO_20, zona=madrid)
            assert (M.la_hora_de_la_foto(FOTO_20) - con_madrid_fija).total_seconds() == 3600
        # Se deja la zona como estaba.
        assert M.la_hora_de_la_foto(FOTO_20) == local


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
        assert fila["primer_apunte"]["round_id"] == RONDA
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


def _el_panel(foto, entorno, once=None):
    """`_apuntar_el_once_de_la_jornada` con los datos de la J15."""
    from src.telemetry import dashboard_state as D
    with _Entorno(**{ENV: entorno}):
        return D._apuntar_el_once_de_la_jornada(
            foto,
            round_id=RONDA,
            once=once or _once(ONCE_442, "4-4-2"),
            primer_partido=PRIMER_PARTIDO,
            desde=VENTANA,
            matchday=JORNADA,
        )


def test_el_panel_con_espias():
    """La funcion del panel, ejecutada: que llama, con que reloj y que
    devuelve, apagado y encendido."""
    from src.telemetry import dashboard_state as D

    # Cada reloj devuelve una hora distinta, para saber cual llego.
    RELOJ_DE_SIEMPRE = datetime(2026, 12, 4, 20, 13, 17, tzinfo=timezone.utc)
    RELOJ_BUENO = datetime(2026, 12, 4, 19, 13, 17, tzinfo=timezone.utc)
    llamadas = []

    def espia(nombre, devuelve):
        def funcion(*args, **kwargs):
            llamadas.append((nombre, args, kwargs))
            return devuelve
        return funcion

    de_siempre = {"anotado": False, "reason": "de siempre"}
    reanotado = {"anotado": True, "reanotado": True, "round_id": RONDA, "reason": "REANOTADO"}
    relojes_vistos = []

    originales = (M.anotar_el_once, M.anotar_el_once_despues, M.la_hora_de_la_foto, D._momento_de_la_foto)
    M.anotar_el_once = espia("anotar_el_once", de_siempre)
    M.anotar_el_once_despues = espia("anotar_el_once_despues", reanotado)
    M.la_hora_de_la_foto = lambda foto, **kw: relojes_vistos.append(("bueno", foto)) or RELOJ_BUENO
    D._momento_de_la_foto = lambda foto: relojes_vistos.append(("de_siempre", foto)) or RELOJ_DE_SIEMPRE
    try:
        # APAGADO (ausente, vacio o «0»): la de siempre, con el reloj de siempre.
        for apagado in (None, "", "0"):
            llamadas.clear()
            relojes_vistos.clear()
            assert _el_panel(FOTO_20, apagado) is de_siempre
            ((nombre, args, kwargs),) = llamadas
            assert nombre == "anotar_el_once" and args == ()
            assert kwargs == {"round_id": RONDA, "once": _once(ONCE_442, "4-4-2"),
                              "primer_partido": PRIMER_PARTIDO, "desde": VENTANA,
                              "ahora": RELOJ_DE_SIEMPRE, "matchday": JORNADA}, kwargs
            assert relojes_vistos == [("de_siempre", FOTO_20)]

        # ENCENDIDO: la nueva, con la hora buena, y lo que devuelve tal cual.
        for encendido in ("1", "si", " yes "):
            llamadas.clear()
            relojes_vistos.clear()
            assert _el_panel(FOTO_20, encendido) is reanotado
            ((nombre, args, kwargs),) = llamadas
            assert nombre == "anotar_el_once_despues" and args == ()
            assert kwargs == {"round_id": RONDA, "once": _once(ONCE_442, "4-4-2"),
                              "primer_partido": PRIMER_PARTIDO, "desde": VENTANA,
                              "ahora": RELOJ_BUENO, "matchday": JORNADA}, kwargs
            assert relojes_vistos == [("bueno", FOTO_20)]
    finally:
        M.anotar_el_once, M.anotar_el_once_despues, M.la_hora_de_la_foto, D._momento_de_la_foto = originales

    # El panel llama a esta funcion y no a las del libro directamente.
    import inspect
    fuente = inspect.getsource(D.build_dashboard_state)
    assert "_apuntar_el_once_de_la_jornada(" in fuente
    assert "anotar_el_once(" not in fuente and "anotar_el_once_despues(" not in fuente


def test_la_j15_por_el_panel():
    """La J15 de punta a punta por la funcion del panel, con el libro de
    verdad en una carpeta temporal y el reloj del job (`TZ: Europe/Madrid`).
    Sin `time.tzset` (Windows), con sellos con zona."""
    original = M.LIBRO
    with tempfile.TemporaryDirectory() as carpeta:
        M.LIBRO = Path(carpeta) / "onces.jsonl"
        try:
            if PUEDE_CAMBIAR_LA_ZONA:
                with _ZonaDelProceso("Europe/Madrid"):
                    # APAGADO: lo que paso. A las 19:11 el 5-3-2 «a 49 min»;
                    # a las 20:13, «ya empezo».
                    r = _el_panel(FOTO_19, None, once=_once(ONCE_532, "5-3-2"))
                    assert r["anotado"] is True and r["minutos_de_margen"] == 49, r
                    r = _el_panel(FOTO_20, None)
                    assert r["anotado"] is False and "ya empezo" in r["reason"], r
                    assert _lineas(M.LIBRO)[0]["formation"] == "5-3-2"

                    # ENCENDIDO, sobre esa linea vieja: la vuelta de las
                    # 20:13 la reescribe con el 4-4-2.
                    r = _el_panel(FOTO_20, "1")
                    assert r["anotado"] is True and r["reanotado"] is True, r
                    (fila,) = _lineas(M.LIBRO)
                    assert fila["formation"] == "4-4-2" and fila["primer_apunte"]["formation"] == "5-3-2"
                    assert fila["reanotado_en"] == "2026-12-04T19:13:17.829700+00:00"
                M.LIBRO.unlink()

            # Con sellos con zona (cualquier maquina): encendido, la vuelta de
            # las 20:13 de Madrid apunta el 4-4-2; apagado, otra vez, nada.
            foto = {"timestamp": "2026-12-04T20:13:17.829700+01:00"}
            r = _el_panel(foto, "1")
            assert r["anotado"] is True and r["reanotado"] is False and r["minutos_de_margen"] == 47, r
            antes = M.LIBRO.read_bytes()
            r = _el_panel(foto, None)
            assert r["anotado"] is False and "ya esta anotada" in r["reason"], r
            assert M.LIBRO.read_bytes() == antes
        finally:
            M.LIBRO = original


# ------------------------------------------------------------------
# 8. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        for once in (None, "x", {"players": "x"}, {"players": [None, "y"]}):
            r = M.anotar_el_once_despues(RONDA, once, PRIMER_PARTIDO,
                                         M.la_hora_de_la_foto(FOTO_20, zona=M.MADRID),
                                         desde=VENTANA, ruta=libro, matchday=JORNADA)
            assert r["anotado"] is False and isinstance(r["reason"], str)
        for ahora in (None, "x", 3):
            r = M.anotar_el_once_despues(RONDA, _once(ONCE_442, "4-4-2"), PRIMER_PARTIDO, ahora,
                                         desde=VENTANA, ruta=libro)
            assert r["anotado"] is False
        r = M.anotar_el_once_despues(None, None, None, None)
        assert r["anotado"] is False and r["reanotado"] is False

        # Sin round, sin hora o fuera de la ventana no se abre el libro de
        # verdad (la verja vigila `data/`).
        class _LibroEspia:
            mirado = 0

            def exists(self):
                _LibroEspia.mirado += 1
                return False

        original = M.LIBRO
        M.LIBRO = _LibroEspia()
        try:
            M.anotar_el_once_despues(None, None, None, None)
            M.anotar_el_once_despues(None, _once(ONCE_442, "4-4-2"), PRIMER_PARTIDO,
                                     M.la_hora_de_la_foto(FOTO_20, zona=M.MADRID),
                                     desde=VENTANA, matchday=JORNADA)
            M.anotar_el_once_despues(RONDA, _once(ONCE_442, "4-4-2"), PRIMER_PARTIDO, None,
                                     desde=VENTANA, matchday=JORNADA)
            M.anotar_el_once_despues(RONDA, _once(ONCE_442, "4-4-2"), PRIMER_PARTIDO,
                                     M.la_hora_de_la_foto(FOTO_19, zona=M.MADRID),
                                     desde=VENTANA, matchday=JORNADA)
            assert _LibroEspia.mirado == 0, _LibroEspia.mirado
        finally:
            M.LIBRO = original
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
        assert M._reescribir_la_jornada(Path(carpeta), RONDA, {}, matchday=JORNADA) is False
        assert M._la_linea_de_esta_jornada(Path(carpeta) / "no_existe.jsonl", RONDA, JORNADA) is None
        assert M._la_linea_de_esta_jornada(Path(carpeta), RONDA, JORNADA) is None
        for basura in (None, "x", [1], 3, {"round_id": "x"}, {"matchday": "x", "primer_partido": 7}):
            assert M._de_esta_jornada(basura, RONDA, JORNADA, PRIMER_PARTIDO) is False, basura
        # Con zona basura no lanza.
        assert M.la_hora_de_la_foto(FOTO_20, zona="Madrid") is None


# ------------------------------------------------------------------
# 9. LA JORNADA ES LA DE LALIGA, NO EL ROUND DE BIWENGER
# ------------------------------------------------------------------

# El 17/09: la foto traia el round 5125 (la J6 aplazada, ya jugada) con la
# ventana de la J7 abierta.
J6 = {"primer": "2026-09-16T21:00:00+02:00", "ventana": "2026-09-16T19:30:00+02:00",
      "ahora": "2026-09-16T20:10:00+02:00"}
J7 = {"primer": "2026-09-19T14:00:00+02:00", "ventana": "2026-09-19T12:30:00+02:00",
      "ahora": "2026-09-19T13:10:00+02:00"}
J16 = {"primer": "2026-12-12T16:15:00+01:00", "ventana": "2026-12-12T14:45:00+01:00"}
ONCE_J6 = list(range(1, 12))
ONCE_J7 = list(range(5, 16))


def test_de_esta_jornada():
    f = M._de_esta_jornada
    pp = PRIMER_PARTIDO
    # Otro round, misma jornada de LaLiga y mismo primer partido: es esta.
    assert f({"round_id": 4912, "matchday": 15, "primer_partido": pp}, 4921, 15, pp) is True
    # Mismo instante escrito en otra zona: es esta.
    assert f({"round_id": 4912, "matchday": 15, "primer_partido": "2026-12-04T20:00:00+00:00"},
             4921, 15, pp) is True
    # Mismo round, otra jornada de LaLiga: NO.
    assert f({"round_id": 4921, "matchday": 14, "primer_partido": pp}, 4921, 15, pp) is False
    assert f({"round_id": 4921, "matchday": 14}, 4921, 15, None) is False
    # Mismo numero, otro primer partido (otra temporada): NO.
    assert f({"round_id": 4921, "matchday": 15, "primer_partido": "2025-12-05T21:00:00+01:00"},
             4921, 15, pp) is False
    # Sin jornada de LaLiga en la linea (antes del 18/09): por el round,
    # y el primer partido manda si lo trae.
    assert f({"round_id": 4921}, 4921, 15, pp) is True
    assert f({"round_id": 4921, "primer_partido": pp}, 4921, 15, pp) is True
    assert f({"round_id": 4921, "primer_partido": J6["primer"]}, 4921, 15, pp) is False
    assert f({"round_id": 4912}, 4921, 15, pp) is False
    # Sin jornada en la llamada: por el round, como siempre.
    assert f({"round_id": 4921, "matchday": 15}, 4921, None, None) is True
    assert f({"round_id": 4921, "matchday": 15}, 4921, 0, None) is True
    assert f({"round_id": 4912, "matchday": 15}, 4921, None, None) is False
    assert f({"round_id": 0}, 0, None, None) is False


def test_un_round_retrasado_no_pisa_otra_jornada():
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        # La J6 (round 5125) se apunto en su ventana.
        assert M.anotar_el_once(5125, _once(ONCE_J6, "4-4-2"), J6["primer"], J6["ahora"],
                                desde=J6["ventana"], ruta=libro, matchday=6)["anotado"]
        antes = libro.read_bytes()

        # Ventana de la J7 y la foto aun dice 5125: con el interruptor no se
        # toca la J6 (antes se reescribia con el once y la jornada de la J7).
        r = M.anotar_el_once_despues(5125, _once(ONCE_J7, "3-4-3"), J7["primer"], J7["ahora"],
                                     desde=J7["ventana"], ruta=libro, matchday=7)
        assert r["anotado"] is False and r["reanotado"] is False, r
        assert "jornada 6" in r["reason"] and "retrasado" in r["reason"], r["reason"]
        assert libro.read_bytes() == antes
        assert M.onces_anotados(libro)[5125]["matchday"] == 6

        # Lo mismo que sin el interruptor.
        r = M.anotar_el_once(5125, _once(ONCE_J7, "3-4-3"), J7["primer"], J7["ahora"],
                             desde=J7["ventana"], ruta=libro, matchday=7)
        assert r["anotado"] is False and libro.read_bytes() == antes

        # La linea de la revision: la J6 sin primer partido. Tampoco.
        libro.write_text(json.dumps({"round_id": 5125, "matchday": 6, "formation": "4-4-2",
                                     "players": ONCE_J6,
                                     "anotado_en": "2026-09-13T17:00:00+00:00"}) + "\n",
                         encoding="utf-8")
        antes = libro.read_bytes()
        r = M.anotar_el_once_despues(5125, _once(ONCE_J7, "3-5-2"), J7["primer"], J7["ahora"],
                                     desde=J7["ventana"], ruta=libro, matchday=7)
        assert r["anotado"] is False and libro.read_bytes() == antes, r

        # Una linea de antes del 18/09 (sin jornada de LaLiga) con su
        # primer partido: el primer partido dice que es otra. Tampoco.
        libro.write_text(json.dumps({"round_id": 5125, "formation": "4-4-2", "players": ONCE_J6,
                                     "anotado_en": "2026-09-16T18:10:00+00:00",
                                     "primer_partido": J6["primer"]}) + "\n", encoding="utf-8")
        antes = libro.read_bytes()
        r = M.anotar_el_once_despues(5125, _once(ONCE_J7, "3-5-2"), J7["primer"], J7["ahora"],
                                     desde=J7["ventana"], ruta=libro, matchday=7)
        assert r["anotado"] is False and libro.read_bytes() == antes, r


def test_dos_rounds_en_la_misma_jornada_una_linea():
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        libro.write_text(json.dumps(LINEA_J14, ensure_ascii=False) + "\n", encoding="utf-8")
        j14 = libro.read_text(encoding="utf-8").splitlines()[0]

        def vuelta(ronda, ids, dibujo, hora):
            return M.anotar_el_once_despues(ronda, _once(ids, dibujo), J16["primer"],
                                            f"2026-12-12T{hora}:00+01:00", desde=J16["ventana"],
                                            ruta=libro, matchday=16)

        a = vuelta(4912, ONCE_442, "4-4-2", "15:10")
        assert a["anotado"] is True and a["reanotado"] is False, a
        # Una hora despues Biwenger dice otro round y hay otro once: se
        # reescribe la linea de la J16, no se añade otra.
        b = vuelta(4922, ONCE_532, "5-3-2", "16:10")
        assert b["anotado"] is True and b["reanotado"] is True and b["round_id"] == 4922, b
        assert "4912 -> 4922" in b["reason"], b["reason"]
        lineas = libro.read_text(encoding="utf-8").splitlines()
        assert len(lineas) == 2 and lineas[0] == j14
        fila = json.loads(lineas[1])
        assert (fila["round_id"], fila["matchday"], fila["formation"]) == (4922, 16, "5-3-2")
        assert fila["primer_apunte"]["round_id"] == 4912 and fila["primer_apunte"]["formation"] == "4-4-2"
        # Los lectores ya no pueden discrepar: el cuaderno se queda con la
        # primera de la jornada y la prueba del once con la ultima.
        from src.analysis.el_cuaderno import _por_jornada
        filas = _lineas(libro)
        assert _por_jornada(filas, "matchday")[16]["formation"] == "5-3-2"
        assert {int(d.get("matchday") or 0): d for d in filas}[16]["formation"] == "5-3-2"

        # Vuelve el round de antes con el mismo once: nada.
        antes = libro.read_bytes()
        c = vuelta(4912, list(reversed(ONCE_532)), "5-3-2", "16:12")
        assert c["anotado"] is False and "mismo once" in c["reason"], c
        assert libro.read_bytes() == antes

        # Otra vuelta con otro once: el primer apunte sigue siendo el primero.
        d = vuelta(4922, ONCE_442, "4-4-2", "16:14")
        assert d["reanotado"] is True, d
        (fila,) = [x for x in _lineas(libro) if x.get("matchday") == 16]
        assert fila["formation"] == "4-4-2" and fila["round_id"] == 4922
        assert fila["primer_apunte"]["round_id"] == 4912 and fila["primer_apunte"]["formation"] == "4-4-2"
        assert fila["primer_apunte"]["anotado_en"] == "2026-12-12T15:10:00+01:00"
        assert len(_lineas(libro)) == 2

        # Despues del saque, nada, sea cual sea el round.
        antes = libro.read_bytes()
        for ronda in (4912, 4922, 4930):
            tarde = vuelta(ronda, ONCE_532, "5-3-2", "16:20")
            assert tarde["anotado"] is False and libro.read_bytes() == antes, tarde


def test_el_round_retrasado_no_se_cuela_en_la_linea_buena():
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        # La J6 con 5125, y la J7 ya apuntada con su round (5130) a las 12:40.
        M.anotar_el_once(5125, _once(ONCE_J6, "4-4-2"), J6["primer"], J6["ahora"],
                         desde=J6["ventana"], ruta=libro, matchday=6)
        assert M.anotar_el_once_despues(5130, _once(ONCE_J6, "4-4-2"), J7["primer"],
                                        "2026-09-19T12:40:00+02:00", desde=J7["ventana"],
                                        ruta=libro, matchday=7)["anotado"]
        j6 = libro.read_text(encoding="utf-8").splitlines()[0]
        # A las 13:10 la foto dice 5125 (retrasado) y otro once: se reescribe
        # la linea de la J7, que sigue con el 5130; la J6, intacta.
        r = M.anotar_el_once_despues(5125, _once(ONCE_J7, "3-4-3"), J7["primer"], J7["ahora"],
                                     desde=J7["ventana"], ruta=libro, matchday=7)
        assert r["reanotado"] is True and r["round_id"] == 5130, r
        lineas = libro.read_text(encoding="utf-8").splitlines()
        assert len(lineas) == 2 and lineas[0] == j6
        fila = json.loads(lineas[1])
        assert (fila["round_id"], fila["matchday"], fila["formation"]) == (5130, 7, "3-4-3")
        assert M.onces_anotados(libro)[5125]["matchday"] == 6
        assert M.onces_anotados(libro)[5130]["formation"] == "3-4-3"


def test_otra_temporada_con_el_mismo_numero_no_se_toca():
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "onces.jsonl"
        libro.write_text(json.dumps(LINEA_J14, ensure_ascii=False) + "\n", encoding="utf-8")
        antes = libro.read_text(encoding="utf-8")
        # La J14 del año que viene: otro primer partido. Se añade, no se pisa.
        r = M.anotar_el_once_despues(6014, _once(ONCE_442, "4-4-2"), "2027-11-26T21:00:00+01:00",
                                     "2027-11-26T20:10:00+01:00", desde="2027-11-26T19:30:00+01:00",
                                     ruta=libro, matchday=14)
        assert r["anotado"] is True and r["reanotado"] is False, r
        lineas = libro.read_text(encoding="utf-8").splitlines()
        assert len(lineas) == 2 and lineas[0] + "\n" == antes
        assert json.loads(lineas[1])["round_id"] == 6014


TESTS = [
    test_nace_apagado_un_lector_y_su_frase,
    test_la_hora_de_la_foto,
    test_con_el_reloj_de_siempre_se_reproduce_la_j15,
    test_con_la_hora_buena_se_apunta_el_de_la_ultima_vuelta,
    test_la_ultima_vuelta_reescribe_la_linea_vieja,
    test_apagado_el_panel_llama_como_siempre,
    test_el_panel_con_espias,
    test_la_j15_por_el_panel,
    test_con_basura_no_lanza,
    test_de_esta_jornada,
    test_un_round_retrasado_no_pisa_otra_jornada,
    test_dos_rounds_en_la_misma_jornada_una_linea,
    test_el_round_retrasado_no_se_cuela_en_la_linea_buena,
    test_otra_temporada_con_el_mismo_numero_no_se_toca,
]


if __name__ == "__main__":
    for prueba in TESTS:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(TESTS)} pruebas en verde")
