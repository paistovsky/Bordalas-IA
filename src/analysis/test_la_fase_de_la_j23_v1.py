"""
LA FASE DE LA J23 (12/12/2026, V3.1, hito 13). Guardias de
`BORDALAS_LA_FASE_DE_LA_J23` (`src/analysis/la_fase_de_la_jornada.py`).

EL CALENDARIO DE MENTIRA (la forma del de produccion del 12/12)

    J8   9 partidos 09-12/10 + el aplazado (Equipo 19-Equipo 20) el
         mie 09/12 20:00                        (Biwenger: 4906 + 5202)
    J15  entera, 04-07/12          J16  entera, 11-14/12
    J22  entera, 29/01-01/02/2027
    J23  2 partidos el mie 02/12 (Equipo 1-2 y 3-4) + 8 del vie 05/02 al
         lun 08/02/2027 (Equipo 5..20)          (Biwenger: 4921 + 5203)
    J24  entera, 12-15/02/2027

QUE SE COMPRUEBA

    0. Nace apagada, un lector, su frase en el tablon, en la verja y fuera
       del YAML de produccion.
    1. Las piezas puras: `la_parte_que_fija_el_once` (la primera parte, si
       empieza desde el 01/12/2026), `la_parte_que_ya_fijo_el_once` (solo
       si ya empezo) y `ya_empezo_su_jornada`.
    2. Apagada, lo de siempre: la J23 de febrero es la ronda principal, el
       cierre elige su once para ella y la veda no la ve. Sin una jornada
       partida desde el 01/12, encendida y apagada dan lo mismo.
    3. (a) EL PLAZO DE LA CAJA, encendida y apagada, igual que con la J8:
       las horas al primer partido de la fase (`la_proxima_jornada`, los
       chollos), el cierre (su ventana y su plan de punta a punta: plazo =
       la fase), EL_RELOJ de la orden y el HORAS_SIN_COMPRAR de la ronda.
       El reloj de la solvencia (motor viejo) no ve ninguna de las dos
       fases (apunta a la J16 y a la J24): lo de siempre, dicho aqui.
    4. (b) EL ONCE. Encendida: veda del aplazado la semana antes de la fase
       (como la J8), el once del cierre, la mejora y el once que mira el
       calendario son los de la J24, y entre la fase y la J24 todo apunta a
       la J24. Un adelantado de verdad sigue sin vedar. Lo que cambia en la
       rotacion, el parte y la ronda (la fase es una ronda partida).
       Y la venta del cierre en rojo: apagada vende al que peor juega la
       fase; encendida, al que peor juega la J24.
    5. (c) EL CERO DE FF: con la fase por jugar, el tablero va con la J24
       (motor viejo, encendida o apagada); el 0 % de una pagina de la J23
       no se marca, el de la J24 si, y no salta ninguna alarma.
    6. Hacia atras: del 01/12 al 12/12 (cada hora) encendida y apagada dan
       lo mismo en todas las piezas. Solo cambia la J23.
    7. ANTES DE LA PARTE 1, COMO HOY (revision del 12/12): un adelantado
       de la proxima jornada (o de una jornada con otra en medio) que aun
       no se ha jugado no cambia nada encendida; desde su primer partido,
       el grueso es una fase. Un aplazado suelto de la jornada que acaba
       de jugarse no veda, encendida o apagada.
    8. Con basura no lanza.

    Cada prueba quita los `BORDALAS_*` que no mide (doctrina 104).
"""

from __future__ import annotations

import os
import sys
import tempfile
import types

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.analysis import la_fase_de_la_jornada as F                # noqa: E402
from src.analysis import la_proxima_jornada as P                   # noqa: E402
from src.analysis import el_calendario_de_puntos as C              # noqa: E402
from src.analysis import el_once_no_se_toca_en_juego as V          # noqa: E402


ENV = "BORDALAS_LA_FASE_DE_LA_J23"
ENV_VEDA = "BORDALAS_LA_VEDA_DEL_APLAZADO"
ENV_CIERRE = "BORDALAS_EL_CIERRE_DE_LA_JORNADA"
ENV_JUEGO = "BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO"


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


# ------------------------------------------------------------------
# EL CALENDARIO DE MENTIRA
# ------------------------------------------------------------------

_HORAS = ["21:00", "14:00", "16:15", "18:30", "21:00", "14:00", "16:15", "18:30", "21:00", "21:00"]


def _jornada(j, vie, sab, dom, lun, n=10, equipos=None, zona="+01:00"):
    """Una jornada de `n` partidos de viernes a lunes, a las horas de
    LaLiga (vie 21:00; sab y dom 14:00-21:00; lun 21:00)."""
    dias = [vie] + [sab] * 4 + [dom] * 4 + [lun]
    eq = equipos or list(range(1, 21))
    return [{"matchday": j, "home": f"Equipo {eq[2 * i]}", "away": f"Equipo {eq[2 * i + 1]}",
             "kickoff": f"{dias[i]}T{_HORAS[i]}:00{zona}"} for i in range(n)]


def _p(j, casa, fuera, cuando):
    return {"matchday": j, "home": f"Equipo {casa}", "away": f"Equipo {fuera}", "kickoff": cuando}


J8 = (_jornada(8, "2026-10-09", "2026-10-10", "2026-10-11", "2026-10-12", n=9, zona="+02:00")
      + [_p(8, 19, 20, "2026-12-09T20:00:00+01:00")])
J15 = _jornada(15, "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07")
J16 = _jornada(16, "2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14")
J22 = _jornada(22, "2027-01-29", "2027-01-30", "2027-01-31", "2027-02-01")
J23 = ([_p(23, 1, 2, "2026-12-02T19:00:00+01:00"), _p(23, 3, 4, "2026-12-02T21:30:00+01:00")]
       + _jornada(23, "2027-02-05", "2027-02-06", "2027-02-07", "2027-02-08", n=8,
                  equipos=list(range(5, 21))))
J24 = _jornada(24, "2027-02-12", "2027-02-13", "2027-02-14", "2027-02-15")

PARTIDOS = J8 + J15 + J16 + J22 + J23 + J24
CAL = {"matches": PARTIDOS}

# Sin ninguna jornada partida desde el 01/12 (la J23 entera en febrero).
CAL_SIN_J23_PARTIDA = {"matches": J8 + J15 + J16 + J22 + [
    dict(m, kickoff="2027-02-05T21:00:00+01:00") if m["kickoff"].startswith("2026-12-02") else m
    for m in J23] + J24}


def _utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


# Los momentos (UTC; Madrid es +1).
SEMANA_J8 = _utc(2026, 12, 8, 10, 0)        # mar 08/12: acabo la J15, falta el aplazado
SEMANA_J23 = _utc(2027, 2, 3, 10, 0)        # mie 03/02: acabo la J22, falta la fase
FASE_J23 = _utc(2027, 2, 5, 20, 0)          # vie 05/02 21:00 de Madrid: el primer partido
J23_JUGANDOSE = _utc(2027, 2, 6, 12, 0)
ENTRE_J23_Y_J24 = _utc(2027, 2, 11, 10, 0)  # jue 11/02: acabo la fase, la J24 en 34 h


def _motor_viejo(ahora):
    """La jornada del motor viejo (calendar_state) y del tablero de FF."""
    from src.analysis.matchday_calendar_engine import build_matchdays, determine_target_matchday

    objetivo = determine_target_matchday(build_matchdays(PARTIDOS), ahora).get("target")
    return objetivo and objetivo["matchday"]


def _plazo_y_once(ahora, **fase):
    """(etiqueta del plazo, etiqueta del once) del cierre: `decidir` con el
    contexto del calendario de mentira."""
    from src.actions.el_cierre_de_la_jornada import RONDAS_A_MIRAR, decidir

    ctx = C.contexto({}, CAL, ahora, RONDAS_A_MIRAR, **fase)
    d = decidir(plantilla=[], ctx=ctx, horas=P.horas_al_proximo_cierre(ahora, CAL),
                en_curso=False, puede_escribir=True, saldo=1_000_000)
    return (d.get("plazo") or {}).get("label"), (d.get("ronda") or {}).get("label")


# ------------------------------------------------------------------
# 0. APAGADA, UN LECTOR, SU FRASE, LA VERJA Y FUERA DEL YAML
# ------------------------------------------------------------------

def test_nace_apagada_un_lector_su_frase_y_la_verja():
    assert F.ENV == ENV
    with _solo():
        assert F.activa() is False and F.argumentos() == {}
    for valor in ("", "0", "off", "no", "2", "  ", "false"):
        with _solo(**{ENV: valor}):
            assert F.activa() is False and F.argumentos() == {}, valor
    for valor in ("1", "true", "si", "yes", " TRUE ", "Si", "on"):
        with _solo(**{ENV: valor}):
            assert F.activa() is True and F.argumentos() == {"fase": True}, valor
            # Al llamarse, no al importarse.
            os.environ.pop(ENV, None)
            assert F.activa() is False, valor
    # Un entorno que no se puede leer: solo el `os` que ve el modulo.
    real = F.os
    F.os = types.SimpleNamespace(environ=_EntornoRoto())
    try:
        assert F.activa() is False and F.argumentos() == {}
    finally:
        F.os = real
    # Un solo lector (y su frase en el tablon).
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if ENV in camino.read_text(errors="ignore") and camino.name != "el_tablon.py":
            lectores.append(camino.name)
    assert lectores == ["la_fase_de_la_jornada.py"], lectores
    from src.telemetry.el_tablon import QUE_HACE
    assert len(QUE_HACE.get(ENV) or "") > 40, QUE_HACE.get(ENV)
    from scripts.run_validation_gate import TESTS
    assert "src.analysis.test_la_fase_de_la_j23_v1" in TESTS
    from scripts.los_interruptores import inventario, lectores as cuando_se_lee
    assert cuando_se_lee(RAIZ / "src" / "analysis" / "la_fase_de_la_jornada.py").get(ENV) \
        == "AL_LLAMARSE"
    assert ENV in inventario()
    # Nace fuera de produccion.
    assert ENV not in (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text()


# ------------------------------------------------------------------
# 1. LAS PIEZAS PURAS
# ------------------------------------------------------------------

def test_la_parte_que_fija_el_once():
    f = F.la_parte_que_fija_el_once
    p1 = datetime.fromisoformat("2026-12-02T19:00:00+01:00")
    p2 = datetime.fromisoformat("2027-02-05T21:00:00+01:00")
    # La J23: la primera parte (02/12), en el orden que venga.
    assert f([p2, p1]) == 1 and f([p1, p2]) == 0
    # Una sola parte desde el 01/12: ella misma.
    assert f([p2]) == 0
    # La J8 (primera parte en octubre) y la J6 (septiembre, `ignoreFirst`):
    # la regla de siempre.
    assert f([datetime.fromisoformat("2026-10-09T21:00:00+02:00"),
              datetime.fromisoformat("2026-12-09T20:00:00+01:00")]) is None
    assert f([datetime.fromisoformat("2026-09-03T21:00:00+02:00"),
              datetime.fromisoformat("2026-09-15T21:00:00+02:00")]) is None
    # El borde: el 01/12 a las 00:00 de Madrid cuenta; un minuto antes, no.
    assert f([F.DESDE]) == 0
    assert f([F.DESDE - timedelta(minutes=1), p2]) is None
    # Sin zona, UTC.
    assert f([datetime(2026, 12, 2, 18, 0), datetime(2027, 2, 5, 20, 0)]) == 0
    # Basura.
    for basura in (None, [], "x", [None], [p1, "x"], 5):
        assert f(basura) is None, basura


def test_la_parte_que_ya_fijo_el_once():
    f = F.la_parte_que_ya_fijo_el_once
    p1 = datetime.fromisoformat("2026-12-02T19:00:00+01:00")
    p2 = datetime.fromisoformat("2027-02-05T21:00:00+01:00")
    # Desde el primer partido de la parte 1 (incluido), la parte 1.
    assert f([p2, p1], p1) == 1 and f([p1, p2], SEMANA_J23) == 0
    # Un minuto antes, nada: el once que se guarde aun es el de la jornada.
    assert f([p2, p1], p1 - timedelta(minutes=1)) is None
    # Sin zona, UTC (la parte 1 es a las 18:00 UTC).
    assert f([p1, p2], datetime(2026, 12, 2, 18, 0)) == 0
    assert f([p1, p2], datetime(2026, 12, 2, 17, 59)) is None
    # Lo que no fija el once con `rollingLockout` (la J8), tampoco despues.
    j8 = [datetime.fromisoformat("2026-10-09T21:00:00+02:00"),
          datetime.fromisoformat("2026-12-09T20:00:00+01:00")]
    assert f(j8, SEMANA_J23) is None
    # Basura.
    for inicios, ahora in ((None, SEMANA_J23), ([p1, "x"], SEMANA_J23), (5, SEMANA_J23),
                           ([p1, p2], None), ([p1, p2], "x"), ([p1, p2], 5)):
        assert f(inicios, ahora) is None, (inicios, ahora)


def test_ya_empezo_su_jornada():
    f = F.ya_empezo_su_jornada
    p1 = {"jornada": 23, "inicio": datetime.fromisoformat("2026-12-02T19:00:00+01:00")}
    p2 = {"jornada": 23, "inicio": datetime.fromisoformat("2027-02-05T21:00:00+01:00")}
    j22 = {"jornada": 22, "inicio": datetime.fromisoformat("2027-01-29T21:00:00+01:00")}
    assert f(p2, [j22, p1, p2], SEMANA_J23) is True
    # Antes del 02/12, la parte 1 aun no ha empezado: un adelantado.
    assert f(p2, [p1, p2], _utc(2026, 11, 30, 10)) is False
    # La parte 1 no es fase de nadie; otra jornada no cuenta.
    assert f(p1, [p1, p2], SEMANA_J23) is False
    assert f(p2, [j22, p2], SEMANA_J23) is False
    # Basura.
    for proxima, rondas, ahora in ((None, [p1], SEMANA_J23), (p2, None, SEMANA_J23),
                                   (p2, [p1], None), ({"jornada": None}, [p1], SEMANA_J23),
                                   (p2, ["x", 5, {"jornada": 23}], SEMANA_J23)):
        assert f(proxima, rondas, ahora) is False


# ------------------------------------------------------------------
# 2. APAGADA, LO DE SIEMPRE
# ------------------------------------------------------------------

def _resumen_p(cal, ahora=SEMANA_J23):
    return [(r["jornada"], r["inicio"].isoformat(), r["partidos"], r["aparte"])
            for r in P.las_rondas(cal, ahora)]


def _resumen_c(cal, ahora=SEMANA_J23, **fase):
    return [(r["label"], r["principal"], r["start"], len(r["matches"]))
            for r in C.las_rondas(cal, ahora=ahora, **fase)]


def test_apagada_lo_de_siempre():
    with _solo(**{ENV_VEDA: "1"}):
        de_la_j23 = [r for r in P.las_rondas(CAL, SEMANA_J23) if r["jornada"] == 23]
        assert [(r["partidos"], r["aparte"]) for r in de_la_j23] == [(2, True), (8, False)]
        assert [(r["label"], r["principal"]) for r in C.las_rondas(CAL)
                if r["matchday"] == 23] == [("Jornada 23 (adelantada)", False), ("Jornada 23", True)]
        # La semana antes de la fase: plazo bien, pero el once del cierre es
        # el de la fase y la veda no la ve (lo que arregla el interruptor).
        assert _plazo_y_once(SEMANA_J23) == ("Jornada 23", "Jornada 23")
        assert V.en_veda(SEMANA_J23, CAL) is None
        assert V.por_que_no_se_guarda(SEMANA_J23, CAL) is None
        # La J8, como siempre.
        assert _plazo_y_once(SEMANA_J8) == ("Jornada 8 (aplazada)", "Jornada 16")
        assert V.en_veda(SEMANA_J8, CAL) == "J8 aplazada (09/12 20:00)"
    # Sin `fase`, `el_calendario_de_puntos` no cambia (no lee el entorno).
    with _solo(**{ENV: "1"}):
        assert _resumen_c(CAL) == _resumen_c(CAL, fase=False)
    # Sin una jornada partida desde el 01/12, encendida = apagada.
    with _solo():
        p_apagada, c_apagada = _resumen_p(CAL_SIN_J23_PARTIDA), _resumen_c(CAL_SIN_J23_PARTIDA)
    with _solo(**{ENV: "1"}):
        assert _resumen_p(CAL_SIN_J23_PARTIDA) == p_apagada
        assert _resumen_c(CAL_SIN_J23_PARTIDA, **F.argumentos()) == c_apagada


# ------------------------------------------------------------------
# 3. (a) EL PLAZO DE LA CAJA
# ------------------------------------------------------------------

def test_a_el_primer_partido_de_la_fase_es_plazo_de_caja():
    from src.actions import el_cierre_de_la_jornada as cierre
    from src.actions import la_orden_del_gestor as orden_mod
    from src.actions import la_ronda_de_la_manana as ronda
    from src.actions.los_chollos import horas_a_la_jornada

    for puesto in (None, "1"):
        with _solo(**{ENV: puesto}):
            # Las horas: al primer partido de la fase, como a las del aplazado
            # de la J8 (mar 08/12 11:00 -> mie 20:00 = 33 h).
            assert P.horas_al_proximo_cierre(SEMANA_J8, CAL) == 33.0
            assert P.horas_al_proximo_cierre(SEMANA_J23, CAL) == 58.0
            assert horas_a_la_jornada(SEMANA_J23, CAL) == 58.0
            # EL CIERRE: dentro de su ventana (64 h) y sin ronda jugandose.
            v = cierre.la_ventana(SEMANA_J23, CAL)
            assert v["horas"] == 58.0 and v["en_curso"] is False
            assert cierre.por_que_no(v["horas"], v["en_curso"], True) is None
            # EL_RELOJ de la orden: a menos de 40 h del primer partido de la
            # fase no se puja por un `fichar` que no paga la caja.
            fichar = {"fichar": [{"player_id": 777, "nombre": "Fulano", "puja": 1_000_000}]}
            for antes, guardia in ((50, None), (30, "EL_RELOJ")):
                ahora = FASE_J23 - timedelta(hours=antes)
                reloj = orden_mod.el_reloj(ahora, CAL)
                assert reloj == {"horas_jornada": float(antes), "en_curso": False}, reloj
                a = orden_mod.decidir(
                    fichar, mercado={777: 900_000}, nuestras_pujas={}, plantilla={1, 2},
                    ofertas_del_computer={}, en_venta=set(), precios={},
                    maximo_de_puja=10 ** 8, ahora=ahora, horas_jornada=reloj["horas_jornada"])
                assert [(x["accion"], x.get("guardia")) for x in a] == [
                    ("PUJAR" if guardia is None else "NADA", guardia)], a
                # HORAS_SIN_COMPRAR de la ronda: lo mismo.
                traza = {}
                ronda.decidir(mercado={}, fichas={}, nuestras_pujas={}, plantilla=set(),
                              ofertas_del_computer={}, en_venta=set(), maximo_de_puja=10 ** 7,
                              minutos_al_reset=100, horas_jornada=reloj["horas_jornada"],
                              libro={}, traza=traza)
                assert (traza.get("corte") == "CERCA_DE_LA_JORNADA") is (guardia is not None), traza
            # Durante la fase: jornada en curso (no se cobra ni se vende).
            assert P.jornada_en_curso(J23_JUGANDOSE, CAL) is True
            assert orden_mod.el_reloj(J23_JUGANDOSE, CAL)["en_curso"] is True
            # EL RELOJ DE LA SOLVENCIA (motor viejo) no ve ninguna de las dos
            # fases: apunta a la J16 y a la J24, igual encendida que apagada.
            assert _motor_viejo(SEMANA_J8) == 16
            assert _motor_viejo(SEMANA_J23) == 24


def test_a_el_cierre_de_punta_a_punta():
    """`correr` del cierre con el calendario de mentira, la semana antes de
    la fase: el plazo es siempre la fase; el once, el de la J24 solo con el
    interruptor (como la J8: plazo, la J8 aplazada; once, la J16)."""
    from src.actions import el_cierre_de_la_jornada as cierre

    status = {"roster": {"players": []}, "libro_del_escaparate": {"players": []}}
    foto = {"league": {"user": {"id": 99}},
            "market": {"status": {"balance": 1_000_000, "maximumBid": 2_000_000},
                       "sales": [], "offers": []},
            "my_team": [], "catalog": {"data": {"players": {}}}}
    esperado = {
        (None, SEMANA_J23): ("Jornada 23", "Jornada 23"),
        ("1", SEMANA_J23): ("Jornada 23 (aplazada)", "Jornada 24"),
        (None, SEMANA_J8): ("Jornada 8 (aplazada)", "Jornada 16"),
        ("1", SEMANA_J8): ("Jornada 8 (aplazada)", "Jornada 16"),
    }
    for (puesto, ahora), (plazo, once) in esperado.items():
        with _solo(**{ENV: puesto, ENV_CIERRE: "1"}):
            with tempfile.TemporaryDirectory() as carpeta:
                r = cierre.correr(status=status, snapshot=foto, v10={}, libros={},
                                  calendario=CAL, orden_ruta=Path(carpeta) / "no_hay.json",
                                  escritor_factory=None, ahora=ahora,
                                  plan_ruta=Path(carpeta) / "plan.json")
                assert sorted(p.name for p in Path(carpeta).iterdir()) == ["plan.json"]
            assert r["motivo"] == "EN_POSITIVO" and r["acciones"] == [], r
            assert (r["plan"]["plazo"]["label"], r["plan"]["ronda"]["label"]) == (plazo, once), \
                (puesto, ahora, r["plan"])
            # El plazo es el primer partido de la fase / del aplazado.
            assert r["plan"]["plazo"]["start"] in ("2027-02-05T21:00:00+01:00",
                                                   "2026-12-09T20:00:00+01:00")
    # El cierre le pasa la fase al contexto solo encendida.
    with _solo():
        assert cierre._la_fase() == {}
    with _solo(**{ENV: "1"}):
        assert cierre._la_fase() == {"fase": True}


# ------------------------------------------------------------------
# 4. (b) EL ONCE: LA VEDA Y LA JORNADA OBJETIVO
# ------------------------------------------------------------------

def test_b_la_veda_de_la_fase_como_la_de_la_j8():
    with _solo(**{ENV: "1", ENV_VEDA: "1"}):
        # La semana antes de la fase: veda (sin el interruptor, nada).
        assert V.en_veda(SEMANA_J23, CAL) == "J23 aplazada (05/02 21:00)"
        motivo = V.por_que_no_se_guarda(SEMANA_J23, CAL)
        assert motivo and motivo.startswith("LA_VEDA_DEL_APLAZADO"), motivo
        # Justo al acabar la J22 (+3 h) empieza; el lunes a las 22:00 de
        # Madrid aun es la J22 en juego.
        assert V.en_veda(_utc(2027, 2, 1, 21, 0), CAL) is None
        assert V.en_veda(_utc(2027, 2, 1, 23, 30), CAL) == "J23 aplazada (05/02 21:00)"
        # Con la fase jugandose, en juego (no veda); entre la fase y la J24,
        # nada: el once de la J24 se guarda como siempre.
        assert V.en_veda(J23_JUGANDOSE, CAL) is None and V.en_juego(J23_JUGANDOSE, CAL)
        assert V.en_veda(ENTRE_J23_Y_J24, CAL) is None
        assert V.por_que_no_se_guarda(ENTRE_J23_Y_J24, CAL) is None
        # La J8, igual que siempre.
        assert V.en_veda(SEMANA_J8, CAL) == "J8 aplazada (09/12 20:00)"
    # Con la fase jugandose, el once no se toca (como siempre, encendida o
    # apagada): la ronda en juego.
    for puesto in (None, "1"):
        with _solo(**{ENV: puesto, ENV_JUEGO: "1"}):
            motivo = V.por_que_no_se_guarda(J23_JUGANDOSE, CAL)
            assert motivo and motivo.startswith("EL_ONCE_NO_SE_TOCA_EN_JUEGO"), motivo
            assert V.por_que_no_se_guarda(ENTRE_J23_Y_J24, CAL) is None
    # La fase sola no veda: manda el interruptor de la veda.
    with _solo(**{ENV: "1"}):
        assert V.por_que_no_se_guarda(SEMANA_J23, CAL) is None
    # Sin la fase, la veda no la ve.
    with _solo(**{ENV_VEDA: "1"}):
        assert V.por_que_no_se_guarda(SEMANA_J23, CAL) is None


def test_b_un_adelantado_de_verdad_no_veda():
    """Con `rollingLockout`, un adelantado (J19, dos partidos el 23/12) es la
    parte 1 de su jornada: antes de el no hay veda (hay que poner el once);
    despues, su parte 2 (el grueso, 08-11/01) si veda."""
    cal = {"matches": (
        _jornada(17, "2026-12-18", "2026-12-19", "2026-12-20", "2026-12-21")
        + [_p(19, 1, 2, "2026-12-23T19:00:00+01:00"), _p(19, 3, 4, "2026-12-23T21:30:00+01:00")]
        + _jornada(18, "2027-01-01", "2027-01-02", "2027-01-03", "2027-01-04")
        + _jornada(19, "2027-01-08", "2027-01-09", "2027-01-10", "2027-01-11", n=8,
                   equipos=list(range(5, 21)))
        + _jornada(20, "2027-01-15", "2027-01-16", "2027-01-17", "2027-01-18"))}
    with _solo(**{ENV: "1", ENV_VEDA: "1"}):
        assert V.en_veda(_utc(2026, 12, 22, 10), cal) is None
        assert V.en_veda(_utc(2027, 1, 5, 10), cal) == "J19 aplazada (08/01 21:00)"
        assert [(r["label"], r["principal"])
                for r in C.las_rondas(cal, fase=True, ahora=_utc(2027, 1, 5, 10))
                if r["matchday"] == 19] == [("Jornada 19 (adelantada)", False),
                                            ("Jornada 19 (aplazada)", False)]
        # Antes de su primer partido, el grueso de la J19 sigue principal.
        assert [(r["label"], r["principal"])
                for r in C.las_rondas(cal, fase=True, ahora=_utc(2026, 12, 22, 10))
                if r["matchday"] == 19] == [("Jornada 19 (adelantada)", False),
                                            ("Jornada 19", True)]
    with _solo(**{ENV_VEDA: "1"}):
        assert V.en_veda(_utc(2027, 1, 5, 10), cal) is None


def test_b_la_jornada_objetivo_del_once():
    from src.actions import la_mejora_del_once as mejora
    from src.analysis import el_once_mira_el_calendario as mira

    for ahora, con, sin in ((SEMANA_J23, "Jornada 24", "Jornada 23"),
                            (ENTRE_J23_Y_J24, "Jornada 24", "Jornada 24"),
                            (SEMANA_J8, "Jornada 16", "Jornada 16")):
        for puesto, esperada in ((None, sin), ("1", con)):
            with _solo(**{ENV: puesto}):
                fase = F.argumentos()
                # El cierre y la proxima principal de `el_calendario_de_puntos`.
                assert _plazo_y_once(ahora, **fase)[1] == esperada, (ahora, puesto)
                assert C.proximas_rondas(CAL, ahora, 1, solo_principales=True,
                                         **fase)[0]["label"] == esperada
                # La mejora (su contexto: las rondas que planea).
                ctx = mejora.el_contexto({}, CAL, ahora)
                assert mejora.las_rondas_que_cuentan(ctx)[0]["label"] == esperada, ctx
                # El once que mira el calendario: su ronda objetivo.
                mira.olvidar()
                assert mira._la_ronda_objetivo(CAL, "h", ahora, mira._la_fase())[1] == esperada
                assert mira._la_proxima_principal(CAL, ahora, mira._la_fase())["label"] == esperada
            # El motor viejo (SAVE_LINEUP) y el tablero de FF: la J24 (o la
            # J16) siempre, encendida o apagada.
            assert _motor_viejo(ahora) == (16 if ahora == SEMANA_J8 else 24)
    mira.olvidar()


def test_b_lo_que_cambia_en_la_rotacion_el_parte_y_la_ronda():
    """Encendida, la fase es una ronda partida para todos los que leen
    `la_proxima_jornada`, como el aplazado de la J8."""
    from src.actions import el_parte_vende as parte
    from src.actions import la_rotacion as rotacion
    from src.actions import la_ronda_de_la_manana as ronda

    for puesto, partida in ((None, False), ("1", True)):
        with _solo(**{ENV: puesto}):
            # La ronda (con CUALQUIER_SUBIDA): la proxima es partida.
            assert ronda.la_proxima_ronda_es_partida(SEMANA_J23, CAL) is partida
            assert ronda.la_proxima_ronda_es_partida(SEMANA_J8, CAL) is True
            # La rotacion: ronda parcial (no vende a un titular de los
            # equipos de la fase hasta que acabe) y la ventana se llama asi.
            reloj = rotacion.el_reloj(SEMANA_J23, CAL)
            assert reloj["ronda_parcial"] is partida, reloj
            assert reloj["ventana"] == ("J23-aparte" if partida else "J23"), reloj
            if partida:
                assert len(reloj["equipos_parcial"] or []) == 16, reloj
            # El parte: un fichaje del 03/02 no cuenta la fase como su primera
            # ronda (no esta en el once del 02/12): espera a que acabe la J24
            # (apagada, a los 7 dias, que pasan despues de la fase).
            hasta = parte.hasta_cuando_no_se_toca(SEMANA_J23, P.las_rondas(CAL, SEMANA_J23))
            fin = (datetime.fromisoformat("2027-02-15T21:00:00+01:00") if partida
                   else datetime.fromisoformat("2027-02-08T21:00:00+01:00")) + P.MARGEN_FINAL
            assert hasta == max(fin, SEMANA_J23 + timedelta(days=parte.DIAS_DE_FICHAJE)), \
                (puesto, hasta)
            assert (hasta > _utc(2027, 2, 15)) is partida, (puesto, hasta)


# ------------------------------------------------------------------
# 5. (c) EL CERO DE FF
# ------------------------------------------------------------------

def test_c_el_cero_de_ff_con_las_paginas_de_la_fase():
    from src.analysis.el_once_calibrado import CLAVE_DEL_CERO, la_marca_del_cero
    from src.intelligence.futbolfantasy_provider import las_alarmas_de_la_jornada

    def ficha(pagina):
        return {"starter_probability": 0.0, "ff_page_matchday": pagina,
                "ff_de_otra_jornada": pagina != tablero}

    for puesto in (None, "1"):
        with _solo(**{ENV: puesto}):
            # La semana antes de la fase: el tablero va con la J24; los 16
            # equipos de la fase enseñan su pagina de la J23 y los 4 del 02/12
            # la de la J24.
            tablero = _motor_viejo(SEMANA_J23)
            assert tablero == 24
            assert la_marca_del_cero(ficha(23), tablero) == {}
            assert la_marca_del_cero(ficha(24), tablero) == {CLAVE_DEL_CERO: True}
            equipos = {f"Equipo {i}": {"page_matchday": 23 if i > 4 else 24}
                       for i in range(1, 21)}
            assert las_alarmas_de_la_jornada(equipos, tablero) == []
            # Igual que la J8: Rayo y Athletic con la pagina de la J8 y el
            # tablero en la J16.
            tablero = _motor_viejo(SEMANA_J8)
            assert tablero == 16
            assert la_marca_del_cero(ficha(8), tablero) == {}
            assert la_marca_del_cero(ficha(16), tablero) == {CLAVE_DEL_CERO: True}
            # Entre la fase y la J24: todo J24.
            tablero = _motor_viejo(ENTRE_J23_Y_J24)
            assert tablero == 24 and la_marca_del_cero(ficha(24), tablero)


# ------------------------------------------------------------------
# 6. HACIA ATRAS: SOLO CAMBIA LA J23
# ------------------------------------------------------------------

def _foto_de(ahora):
    from src.actions import la_rotacion as rotacion
    from src.actions import la_ronda_de_la_manana as ronda

    fase = F.argumentos()
    reloj = rotacion.el_reloj(ahora, CAL)
    return (V.en_veda(ahora, CAL), P.horas_al_proximo_cierre(ahora, CAL),
            P.jornada_en_curso(ahora, CAL), _plazo_y_once(ahora, **fase),
            ronda.la_proxima_ronda_es_partida(ahora, CAL),
            reloj["ronda_parcial"], reloj["ventana"])


def test_hacia_atras_solo_cambia_la_j23():
    with _solo():
        p_apagada, c_apagada = _resumen_p(CAL), _resumen_c(CAL)
    with _solo(**{ENV: "1"}):
        p_puesta, c_puesta = _resumen_p(CAL), _resumen_c(CAL, **F.argumentos())
    distintas_p = [(a, b) for a, b in zip(p_apagada, p_puesta) if a != b]
    distintas_c = [(a, b) for a, b in zip(c_apagada, c_puesta) if a != b]
    assert len(p_apagada) == len(p_puesta) and len(c_apagada) == len(c_puesta)
    # Solo la parte 2 de la J23: de principal a aparte. La parte 1, igual.
    assert distintas_p == [((23, "2027-02-05T21:00:00+01:00", 8, False),
                            (23, "2027-02-05T21:00:00+01:00", 8, True))], distintas_p
    assert distintas_c == [(("Jornada 23", True, "2027-02-05T21:00:00+01:00", 8),
                            ("Jornada 23 (aplazada)", False, "2027-02-05T21:00:00+01:00", 8))], \
        distintas_c
    # Antes del 02/12 (la parte 1 de la J23 sin jugar), ni eso.
    antes = _utc(2026, 12, 2, 17, 59)
    with _solo():
        p_antes, c_antes = _resumen_p(CAL, antes), _resumen_c(CAL, antes)
    with _solo(**{ENV: "1"}):
        assert _resumen_p(CAL, antes) == p_antes
        assert _resumen_c(CAL, antes, **F.argumentos()) == c_antes
        assert _resumen_p(CAL, antes + timedelta(minutes=1)) == p_puesta
    # Cada hora del 01/12 al 12/12 (lo jugado con `rollingLockout`, el
    # aplazado de la J8 incluido): las mismas decisiones.
    momento = _utc(2026, 12, 1, 0, 0)
    while momento <= _utc(2026, 12, 12, 23, 0):
        with _solo(**{ENV_VEDA: "1"}):
            apagada = _foto_de(momento)
        with _solo(**{ENV_VEDA: "1", ENV: "1"}):
            puesta = _foto_de(momento)
        assert apagada == puesta, (momento, apagada, puesta)
        momento += timedelta(hours=1)


# ------------------------------------------------------------------
# 4 bis. LA VENTA DEL CIERRE EN ROJO
# ------------------------------------------------------------------

def test_b_la_venta_del_cierre_en_rojo_mira_la_j24():
    """La semana antes de la fase, en rojo y con dos suplentes iguales por
    vender (lesionados, mismo precio, tasa y tramo): el Equipo 6 juega la
    fase fuera contra un duro y la J24 fuera contra uno que no lo es; el
    Equipo 1 jugo el 02/12 (en la fase no juega: factor neutro, 1,0) y la
    J24 juega fuera contra un duro. Apagada, el xP de quedarse cuenta la
    fase y se vende al del Equipo 6; encendida, solo la J24 (la fase se
    puntua con el once del 02/12, venda a quien venda) y se vende al del
    Equipo 1."""
    from src.actions.el_cierre_de_la_jornada import RONDAS_A_MIRAR, decidir

    j23 = (J23[:2] + _jornada(23, "2027-02-05", "2027-02-06", "2027-02-07", "2027-02-08", n=8,
                              equipos=[11, 6, 5, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20]))
    j24 = _jornada(24, "2027-02-12", "2027-02-13", "2027-02-14", "2027-02-15",
                   equipos=[5, 6, 12, 1, 2, 3, 4, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20])
    cal = {"matches": J22 + j23 + j24}
    # Duros, los seis primeros (Equipo 11 a 16); el 1 y el 6, en el mismo
    # tramo (11-20).
    orden = list(range(11, 21)) + list(range(1, 11))
    status = {"league_center": {"laliga": {"standings": [
        {"team": f"Equipo {e}", "biwenger_team_id": e, "rank": i + 1}
        for i, e in enumerate(orden)]}}}

    def ficha(equipo):
        return {"id": equipo, "name": f"Suplente {equipo}", "position": 3, "team_id": equipo,
                "points": 30, "played": 10, "price": 1_000_000, "status": "injured",
                "starter_probability": 60}

    vendido = {}
    for puesto in (None, "1"):
        with _solo(**{ENV: puesto}):
            ctx = C.contexto(status, cal, SEMANA_J23, RONDAS_A_MIRAR, **F.argumentos())
            assert ctx["available"] and not ctx["sin_casar"], ctx["reason"]
            d = decidir(plantilla=[ficha(6), ficha(1)], ctx=ctx,
                        horas=P.horas_al_proximo_cierre(SEMANA_J23, cal), en_curso=False,
                        puede_escribir=True, saldo=-500_000)
            assert d["motivo"] == "EN_ROJO_SE_VENDE" and d["deficit"] == 500_000, d
            # El plazo, la fase siempre.
            assert d["plazo"]["start"] == "2027-02-05T21:00:00+01:00", d["plazo"]
            vendido[puesto] = (d["ronda"]["label"], d["vender"])
    assert vendido == {None: ("Jornada 23", [6]), "1": ("Jornada 24", [1])}, vendido


# ------------------------------------------------------------------
# 7. ANTES DE LA PARTE 1, COMO HOY
# ------------------------------------------------------------------

# La J25 con un partido adelantado al martes 16/02 21:00 (Equipo 1-2) y el
# resto del 19 al 22/02: con `rollingLockout`, ese martes fija el once de
# toda la J25.
J25_ADELANTADA = ([_p(25, 1, 2, "2027-02-16T21:00:00+01:00")]
                  + _jornada(25, "2027-02-19", "2027-02-20", "2027-02-21", "2027-02-22", n=9,
                             equipos=list(range(3, 21))))
CAL_J25 = {"matches": (J24 + J25_ADELANTADA
                       + _jornada(26, "2027-02-26", "2027-02-27", "2027-02-28", "2027-03-01")
                       + _jornada(27, "2027-03-05", "2027-03-06", "2027-03-07", "2027-03-08")
                       + _jornada(28, "2027-03-12", "2027-03-13", "2027-03-14", "2027-03-15"))}


def _lo_que_ve_el_once(cal, ahora):
    """Todo lo que elige un once o una venta a `ahora`, con la fase que
    diga el entorno."""
    from src.actions import el_parte_vende as parte
    from src.actions import la_mejora_del_once as mejora
    from src.actions import la_ronda_de_la_manana as ronda
    from src.actions import la_rotacion as rotacion
    from src.actions.el_cierre_de_la_jornada import RONDAS_A_MIRAR, decidir
    from src.analysis import el_once_mira_el_calendario as mira

    fase = F.argumentos()
    ctx = C.contexto({}, cal, ahora, RONDAS_A_MIRAR, **fase)
    d = decidir(plantilla=[], ctx=ctx, horas=P.horas_al_proximo_cierre(ahora, cal),
                en_curso=False, puede_escribir=True, saldo=1)
    reloj = rotacion.el_reloj(ahora, cal)
    mira.olvidar()
    objetivo = mira._la_ronda_objetivo(cal, "h", ahora, mira._la_fase())
    mira.olvidar()
    return {
        "plazo": (d.get("plazo") or {}).get("label"),
        "once_del_cierre": (d.get("ronda") or {}).get("label"),
        "xp_del_cierre": [r["label"] for r in ctx["rondas"] if r.get("principal")][:3],
        "mejora": [r["label"] for r in
                   mejora.las_rondas_que_cuentan(mejora.el_contexto({}, cal, ahora))],
        "mira": objetivo and objetivo[1],
        "veda": V.en_veda(ahora, cal),
        "partida": ronda.la_proxima_ronda_es_partida(ahora, cal),
        "rotacion": (reloj["ronda_parcial"], reloj["equipos_parcial"], reloj["ventana"]),
        "parte": parte.hasta_cuando_no_se_toca(ahora, P.las_rondas(cal, ahora)),
    }


def test_un_adelantado_de_la_proxima_jornada_antes_de_jugarse():
    """El fallo de la revision: encendida, el grueso de la J25 dejaba de ser
    principal ANTES de jugarse el adelantado, y el once que fija la J25
    entera se elegia para la J26. Ahora, antes del martes 16/02 21:00,
    encendida = apagada en todo; desde ese partido, el grueso es una fase
    (once, xP y mejora para la J26; veda hasta la fase)."""
    antes = (_utc(2027, 2, 16, 8), _utc(2027, 2, 16, 19, 59))
    for ahora in antes:
        with _solo(**{ENV_VEDA: "1"}):
            apagada = _lo_que_ve_el_once(CAL_J25, ahora)
        with _solo(**{ENV_VEDA: "1", ENV: "1"}):
            puesta = _lo_que_ve_el_once(CAL_J25, ahora)
        assert puesta == apagada, (ahora, apagada, puesta)
        assert puesta["once_del_cierre"] == "Jornada 25" and puesta["mira"] == "Jornada 25"
        assert puesta["xp_del_cierre"] == ["Jornada 25", "Jornada 26", "Jornada 27"]
        assert puesta["mejora"][0] == "Jornada 25" and puesta["veda"] is None
        assert len(puesta["rotacion"][1] or []) == 2, puesta
    # Desde el primer partido del adelantado, la fase.
    despues = _utc(2027, 2, 17, 10)
    with _solo(**{ENV_VEDA: "1"}):
        apagada = _lo_que_ve_el_once(CAL_J25, despues)
    with _solo(**{ENV_VEDA: "1", ENV: "1"}):
        puesta = _lo_que_ve_el_once(CAL_J25, despues)
    assert apagada["once_del_cierre"] == "Jornada 25" and apagada["veda"] is None
    assert puesta["once_del_cierre"] == "Jornada 26" and puesta["mira"] == "Jornada 26"
    assert puesta["xp_del_cierre"] == ["Jornada 26", "Jornada 27", "Jornada 28"]
    assert puesta["mejora"][0] == "Jornada 26"
    assert puesta["veda"] == "J25 aplazada (19/02 21:00)"
    # El plazo de la caja, el mismo partido (el del viernes 19/02).
    assert (apagada["plazo"], puesta["plazo"]) == ("Jornada 25", "Jornada 25 (aplazada)")


def test_un_adelantado_con_otra_jornada_en_medio_antes_de_jugarse():
    """La J18 con un partido adelantado al 16/12 y la J17 entera del 18 al
    21/12: el 15/12, encendida = apagada (la J18 sigue principal); el 17/12
    (jugado el adelantado), el grueso de la J18 ya es una fase."""
    cal = {"matches": (
        [_p(18, 1, 2, "2026-12-16T21:00:00+01:00")]
        + _jornada(17, "2026-12-18", "2026-12-19", "2026-12-20", "2026-12-21")
        + _jornada(18, "2027-01-02", "2027-01-03", "2027-01-04", "2027-01-05", n=9,
                   equipos=list(range(3, 21)))
        + _jornada(19, "2027-01-08", "2027-01-09", "2027-01-10", "2027-01-11"))}

    def principales(ahora):
        return [r["label"] for r in C.proximas_rondas(cal, ahora, 2, solo_principales=True,
                                                     **F.argumentos())]

    with _solo(**{ENV_VEDA: "1"}):
        apagada = _lo_que_ve_el_once(cal, _utc(2026, 12, 15, 10))
        assert principales(_utc(2026, 12, 15, 10)) == ["Jornada 17", "Jornada 18"]
        assert principales(_utc(2026, 12, 17, 10)) == ["Jornada 17", "Jornada 18"]
    with _solo(**{ENV_VEDA: "1", ENV: "1"}):
        assert _lo_que_ve_el_once(cal, _utc(2026, 12, 15, 10)) == apagada
        assert principales(_utc(2026, 12, 15, 10)) == ["Jornada 17", "Jornada 18"]
        assert principales(_utc(2026, 12, 17, 10)) == ["Jornada 17", "Jornada 19"]


def test_un_aplazado_de_la_jornada_recien_jugada_no_veda():
    """La veda de la fase es solo para la fase. Un partido suelto de la J16
    aplazado al 17/12 (su parte 1 es la de la mediana) no veda el 15/12,
    encendida o apagada. Y con un aplazado de la J25 justo antes de la J26
    (jueves 25/02 21:00 o viernes 26/02 18:30), las horas para guardar el
    once de la J26 son las mismas encendida que apagada."""
    cal = {"matches": J15 + _jornada(16, "2026-12-11", "2026-12-12", "2026-12-13",
                                     "2026-12-14", n=9)
           + [_p(16, 19, 20, "2026-12-17T21:00:00+01:00")]
           + _jornada(17, "2026-12-18", "2026-12-19", "2026-12-20", "2026-12-21")}
    for puesto in (None, "1"):
        with _solo(**{ENV_VEDA: "1", ENV: puesto}):
            assert V.en_veda(_utc(2026, 12, 15, 10), cal) is None, puesto
            assert V.por_que_no_se_guarda(_utc(2026, 12, 15, 10), cal) is None, puesto
            assert not any(r.get("fase") for r in P.las_rondas(cal, _utc(2026, 12, 15, 10)))
    for hora in ("2027-02-25T21:00:00+01:00", "2027-02-26T18:30:00+01:00"):
        cal = {"matches": (J24 + _jornada(25, "2027-02-19", "2027-02-20", "2027-02-21",
                                          "2027-02-22", n=9, equipos=list(range(3, 21)))
                           + [_p(25, 1, 2, hora)]
                           + _jornada(26, "2027-02-26", "2027-02-27", "2027-02-28",
                                      "2027-03-01"))}
        libres = {}
        for puesto in (None, "1"):
            with _solo(**{ENV_VEDA: "1", ENV_JUEGO: "1", ENV: puesto}):
                momento, horas = _utc(2027, 2, 23), []
                while momento < _utc(2027, 2, 26, 20):
                    if V.por_que_no_se_guarda(momento, cal) is None:
                        horas.append(momento)
                    momento += timedelta(hours=1)
                libres[puesto] = horas
        assert libres[None] == libres["1"] and len(libres["1"]) >= 88, (hora, len(libres["1"]))


# ------------------------------------------------------------------
# 8. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    with _solo(**{ENV: "1", ENV_VEDA: "1"}), tempfile.TemporaryDirectory() as carpeta:
        # Sin None: con None se leeria el calendario de produccion.
        no_hay = Path(carpeta) / "no_hay.json"
        for cal in (no_hay, "x", {}, {"matches": "x"}, {"matchdays": [{"matchday": None}]},
                    {"matches": [{"matchday": 23, "kickoff": "x"}]}):
            for ahora in (SEMANA_J23, None, "x"):
                P.las_rondas(cal, ahora)
                C.las_rondas(cal, fase=True, ahora=ahora)
            C.proximas_rondas(cal, SEMANA_J23, fase=True)
            V.en_veda(SEMANA_J23, cal)
            V.por_que_no_se_guarda(SEMANA_J23, cal)
        # Una hora que no se lee: ninguna fase (la regla de siempre).
        assert _resumen_p(CAL, "x") == _resumen_p(CAL, _utc(2026, 11, 30))
        assert P._con_la_fase([{"inicio": "x"}], SEMANA_J23) == [{"inicio": "x"}]
        assert C._con_la_fase([{"start": None}], "Jornada ?", SEMANA_J23) == [{"start": None}]
        assert V._es_fase(None, None, None) is False
        # Una ronda con `fase` pero sin su parte 1 empezada: no veda.
        assert V._es_fase({"jornada": 23, "inicio": _utc(2027, 2, 5), "fase": True}, [],
                          SEMANA_J23) is False


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
