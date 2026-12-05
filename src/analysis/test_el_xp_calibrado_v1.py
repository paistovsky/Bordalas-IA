"""
EL xP CALIBRADO (05/12/2026, hito 7, primera parte). Guardias de
`src/analysis/el_xp_calibrado.py` (`BORDALAS_EL_XP_CALIBRADO`) y de la
prueba hacia atras `scripts/calibrar_xp.py`.

QUE SE COMPRUEBA

    1. Nace apagado, se lee en un solo sitio, tiene frase en el tablon y
       NADIE lo usa todavia: ni la mejora, ni el once, ni el cierre, ni el
       workflow. Con el interruptor puesto o sin poner, produccion es la
       de siempre.
    2. La formula: tasa encogida (k=3) x P(juega) x rival x nivel, con
       numeros hechos a mano. Sin sede y sin factor de linea.
    3. La curva de «juega»: la recta entre puntos, los extremos, la de
       serie con sus anclajes medidos (0 % -> ~0,05) y creciente.
    4. Si su equipo no juega la ronda, 0; dos partidos, la suma; sin
       saber, 1,0. Los rivales salen de una ronda del calendario.
    5. Sin dato de FF, la regla de EL_QUE_SE_QUEDA_SIN_DATO: None y no 0;
       el de fuera de la confirmada, 0 %; el ultimo del dia, nunca con la
       confirmada; el suplente de la confirmada no sale del banquillo solo
       en el once que se escribe.
    6. La medida: curva isotonica, rival normalizado y encogido, nivel
       unico, y las metricas (nivel, MAE, parejas, r) a mano.
    7. El guion: con un calendario y unas fotos de mentira, solo entran
       los equipos con UN partido limpio de la jornada (y que de verdad
       suman un partido), y el FF es el de antes del primer partido (sin
       fuga de futuro). De punta a punta, sin lanzar.
    8. Con basura, nada lanza.

No lee `data/`, ni la red, ni el reloj: todo con fichas escritas aqui.
"""

from __future__ import annotations

import inspect
import math
import os
import sys

from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.analysis import el_xp_calibrado as X   # noqa: E402

ENV = "BORDALAS_EL_XP_CALIBRADO"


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


def _cerca(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) <= tol


# ============================================================
# 1. APAGADO, UN LECTOR, SU FRASE, Y NADIE LO USA
# ============================================================

def test_nace_apagado_un_lector_y_su_frase():
    assert X.ENV == ENV
    with _Entorno(**{ENV: None}):
        assert X.activa() is False
    for valor in ("", "0", "no", "off", "2"):
        with _Entorno(**{ENV: valor}):
            assert X.activa() is False, valor
    for valor in ("1", "true", "si", "yes", " TRUE ", "Si"):
        with _Entorno(**{ENV: valor}):
            assert X.activa() is True, valor

    from src.telemetry.el_tablon import QUE_HACE
    assert ENV in QUE_HACE and len(QUE_HACE[ENV]) > 40

    nombran = []
    for camino in list((RAIZ / "src").rglob("*.py")) + list((RAIZ / "scripts").rglob("*.py")):
        if camino.name.startswith("test_"):
            continue
        if ENV in camino.read_text(encoding="utf-8", errors="ignore"):
            nombran.append(camino.name)
    assert sorted(nombran) == ["el_tablon.py", "el_xp_calibrado.py"], nombran


def test_nadie_lo_usa_todavia():
    """Apagado = produccion de hoy: ningun modulo de la vuelta lo importa
    (solo el guion de medida y el xP del gestor, `src/gestor/xp.py`, que
    solo corre con la mejora nueva en sombra encendida y no escribe nada:
    que apagada ni se importe lo vigila `test_la_mejora_nueva_en_sombra_v1`),
    y el workflow no lo enciende."""
    import re

    # El nombre del modulo, no el de esta guardia (la verja la nombra).
    nombre = re.compile(r"(?<!test_)el_xp_calibrado")
    usan = []
    for camino in list((RAIZ / "src").rglob("*.py")) + list((RAIZ / "scripts").rglob("*.py")):
        if camino.name.startswith("test_") or camino.name == "el_xp_calibrado.py":
            continue
        if nombre.search(camino.read_text(encoding="utf-8", errors="ignore")):
            usan.append(camino.relative_to(RAIZ).as_posix())
    assert sorted(usan) == ["scripts/calibrar_xp.py", "src/gestor/xp.py"], usan

    for flujo in (RAIZ / ".github" / "workflows").glob("*.yml"):
        assert ENV not in flujo.read_text(encoding="utf-8", errors="ignore"), flujo.name

    # Puro: ni ficheros, ni red, ni reloj, y el entorno solo en `activa`.
    fuente = inspect.getsource(X)
    for prohibido in ("open(", "requests", "urllib", "datetime.now", "time.time",
                      "position_factor"):
        assert prohibido not in fuente, prohibido
    assert fuente.count("os.environ") == 1


# ============================================================
# 2. LA FORMULA
# ============================================================

def test_la_tasa_encogida():
    assert _cerca(X.tasa_encogida(30, 6, 4.0), 42 / 9)
    assert _cerca(X.tasa_encogida(30, 6, 4.0, k=0), 5.0)
    assert X.K_PREVIO == 3
    # Sin partidos, la media; sin media, la cruda; sin nada, None.
    assert _cerca(X.tasa_encogida(0, 0, 4.0), 4.0)
    assert _cerca(X.tasa_encogida(10, 2, None), 5.0)
    assert X.tasa_encogida(10, 0, None) is None
    assert _cerca(X.tasa_encogida(None, None, 3.5), 3.5)


def test_las_medias_por_posicion():
    fichas = [
        {"position": 1, "points": 40, "played": 8},
        {"position": 1, "points": 10, "played": 2},
        {"position": 2, "points": 30, "played": 10},
        {"position": 2, "points": 99, "played": 0},     # no ha jugado: no cuenta
        {"position": 5, "points": 50, "played": 5},     # entrenador: no cuenta
        "basura", None, {"position": 3},
    ]
    medias = X.medias_por_posicion(fichas)
    assert _cerca(medias[1], 50 / 10) and _cerca(medias[2], 3.0)
    # Sin nadie en la posicion, la de respaldo.
    assert medias[3] == X.MEDIA_DE_LA_POSICION[3]
    assert medias[4] == X.MEDIA_DE_LA_POSICION[4]
    assert X.medias_por_posicion({"a": fichas[0]})[1] == 5.0
    assert X.medias_por_posicion(None) == X.MEDIA_DE_LA_POSICION


def test_el_xp_a_mano():
    top4 = {99, 1, 2, 3}
    r = X.xp(puntos=40, partidos=8, posicion=3, ff=100, rivales=[99], top4=top4,
             medias={3: 4.0})
    tasa = (40 + 3 * 4.0) / (8 + 3)
    p = X.CURVA_DE_JUEGA[-1][1]
    assert r["motivo"] == "OK"
    assert _cerca(r["tasa"], tasa) and _cerca(r["p_juega"], p)
    assert _cerca(r["factor"], X.RIVAL_TOP4) and _cerca(r["nivel"], X.NIVEL)
    assert _cerca(r["xp"], tasa * p * X.RIVAL_TOP4 * X.NIVEL)

    # Contra el resto, el otro factor; con nivel y curva propios, los suyos.
    r = X.xp(puntos=40, partidos=8, posicion=3, ff=50, rivales=[7], top4=top4,
             medias={3: 4.0}, nivel=2.0, curva=((0, 0.0), (100, 1.0)))
    assert _cerca(r["xp"], tasa * 0.5 * X.RIVAL_RESTO * 2.0)

    # Una curva por linea: la de su linea.
    curvas = {3: ((0, 0.0), (100, 1.0)), 2: ((0, 1.0), (100, 1.0))}
    r = X.xp(puntos=40, partidos=8, posicion=3, ff=50, medias={3: 4.0}, nivel=1.0,
             curva=curvas)
    assert _cerca(r["xp"], tasa * 0.5)
    # Un nivel por linea no vale: sin factor de linea, el de serie.
    r = X.xp(puntos=40, partidos=8, posicion=3, ff=50, medias={3: 4.0},
             nivel={3: 5.0}, curva=((0, 0.0), (100, 1.0)))
    assert _cerca(r["nivel"], X.NIVEL)


def test_sin_sede_ni_factor_de_linea():
    nombres = set(inspect.signature(X.xp).parameters)
    assert not nombres & {"en_casa", "casa", "sede", "venue", "home"}, nombres
    medias = {p: 4.0 for p in X.POSICIONES}
    valores = {
        pos: X.xp(puntos=20, partidos=5, posicion=pos, ff=70, rivales=[8], top4={8},
                  medias=medias)["xp"]
        for pos in X.POSICIONES
    }
    # Misma tasa, mismo FF, mismo rival: el mismo xP en las cuatro lineas.
    assert len({round(v, 12) for v in valores.values()}) == 1, valores


# ============================================================
# 3. LA CURVA DE «JUEGA»
# ============================================================

def test_la_curva_de_juega():
    curva = ((0, 0.1), (50, 0.6), (100, 0.9))
    assert _cerca(X.p_juega(25, curva), 0.35)
    assert _cerca(X.p_juega(75, curva), 0.75)
    assert _cerca(X.p_juega(-10, curva), 0.1) and _cerca(X.p_juega(150, curva), 0.9)
    # Desordenada y con un punto roto: se limpia.
    assert _cerca(X.p_juega(25, [(100, 0.9), ("x", 3), (0, 0.1), (50, 0.6)]), 0.35)
    # Sin dato, None: no se inventa.
    assert X.p_juega(None) is None and X.p_juega("abc") is None
    # La de serie, con los anclajes medidos.
    assert abs(X.p_juega(0) - 0.05) <= 0.01
    assert X.p_juega(95) >= 0.9 and X.p_juega(100) == X.CURVA_DE_JUEGA[-1][1]
    anterior = -1.0
    for ff in range(0, 101):
        p = X.p_juega(ff)
        assert 0.0 <= p <= 1.0 and p >= anterior, (ff, p)
        anterior = p
    xs = [x for x, _ in X.CURVA_DE_JUEGA]
    assert xs == sorted(xs) and len(set(xs)) == len(xs)
    # Una curva rota entera: la de serie.
    assert X.p_juega(0, curva=[("x", "y")]) == X.CURVA_DE_JUEGA[0][1]


# ============================================================
# 4. SI SU EQUIPO JUEGA, Y CONTRA QUIEN
# ============================================================

def test_si_no_juega_la_ronda_cero():
    top4 = {5}
    base = dict(puntos=20, partidos=5, posicion=4, ff=80, top4=top4, medias={4: 4.0})
    uno = X.xp(**base, rivales=[6])
    assert uno["motivo"] == "OK" and _cerca(uno["factor"], X.RIVAL_RESTO)
    nada = X.xp(**base, rivales=[])
    assert nada["xp"] == 0.0 and nada["motivo"] == "NO_JUEGA_LA_RONDA"
    dos = X.xp(**base, rivales=[5, 6])
    assert _cerca(dos["factor"], X.RIVAL_TOP4 + X.RIVAL_RESTO)
    assert _cerca(dos["xp"], uno["xp"] * (X.RIVAL_TOP4 + X.RIVAL_RESTO) / X.RIVAL_RESTO)
    # Sin saber si juega, ni contra quien: neutro.
    assert X.xp(**base, rivales=None)["factor"] == 1.0
    assert X.factor_de_la_ronda([None], top4) == 1.0
    assert X.factor_de_la_ronda("5", top4) == 1.0


def test_el_rival_solo_el_top4():
    assert X.factor_del_rival(5, {5}) == X.RIVAL_TOP4
    assert X.factor_del_rival("5", {5}) == X.RIVAL_TOP4
    assert X.factor_del_rival(6, {5}) == X.RIVAL_RESTO
    assert X.factor_del_rival(None, {5}) == 1.0
    assert X.factor_del_rival(5, set()) == 1.0
    assert X.RIVAL_TOP4 < 1.0 < X.RIVAL_RESTO

    # El top-4 por valor de plantilla: los 15 mas caros; a igual valor,
    # el id menor.
    fichas = (
        [{"team_id": 10, "price": 1_000_000} for _ in range(16)]       # 15 M
        + [{"team_id": 20, "price": 6_000_000} for _ in range(3)]      # 18 M
        + [{"team_id": 30, "price": 14_000_000}]                       # 14 M
        + [{"team_id": 40, "price": 15_000_000}]                       # 15 M
        + [{"team_id": 50, "price": 1_000_000}, {"team_id": 60, "price": 0}]
    )
    assert X.los_top4(fichas) == frozenset({20, 10, 40, 30})
    assert X.los_top4(fichas, top=2) == frozenset({20, 10})
    ctx = X.contexto(fichas)
    assert ctx["top4"] == frozenset({20, 10, 40, 30}) and set(ctx["medias"]) == set(X.POSICIONES)


def test_los_rivales_de_una_ronda():
    ids = {"Equipo A": 1, "Equipo B": 2, "Equipo C": 3}
    ronda = {"matches": [{"home": "Equipo A", "away": "Equipo B"},
                         {"home": "Equipo C", "away": "Equipo A"}, "basura"]}
    assert X.los_rivales(1, ronda, ids) == [2, 3]
    assert X.los_rivales(2, ronda, ids) == [1]
    assert X.los_rivales(4, ronda, ids) == []
    assert X.los_rivales(1, ronda, {}) is None
    assert X.los_rivales(None, ronda, ids) is None
    assert X.los_rivales(1, "x", ids) is None
    # De punta a punta: dos partidos, la suma; no juega, cero.
    ficha = {"points": 20, "played": 5, "position": 3}
    ctx = {"medias": {3: 4.0}, "top4": frozenset({3})}
    dos = X.xp_jugador(ctx, ficha, 80, X.los_rivales(1, ronda, ids))
    uno = X.xp_jugador(ctx, ficha, 80, X.los_rivales(2, ronda, ids))
    assert _cerca(dos, uno * (X.RIVAL_RESTO + X.RIVAL_TOP4) / X.RIVAL_RESTO)
    assert X.xp_jugador(ctx, ficha, 80, X.los_rivales(4, ronda, ids)) == 0.0


# ============================================================
# 5. SIN DATO DE FF
# ============================================================

def test_sin_dato_la_regla_de_el_que_se_queda_sin_dato():
    from src.analysis.el_que_se_queda_sin_dato import METODO_FUERA, METODO_ULTIMO

    assert X.la_titularidad(70) == (70.0, "FF")
    assert X.la_titularidad("0") == (0.0, "FF")
    assert X.la_titularidad(None, confirmada_de_la_jornada=True, tenia_ficha=True) == \
        (0.0, METODO_FUERA)
    # Con la confirmada, NUNCA el ultimo del dia (Cabrera, 04/12).
    assert X.la_titularidad(None, ultimo_del_dia=90, confirmada_de_la_jornada=True) == \
        (None, "SIN_DATO")
    assert X.la_titularidad(None, ultimo_del_dia=90, confirmada_de_la_jornada=True,
                            tenia_ficha=True) == (0.0, METODO_FUERA)
    assert X.la_titularidad(None, ultimo_del_dia=90) == (90.0, METODO_ULTIMO)
    assert X.la_titularidad(None) == (None, "SIN_DATO")
    assert X.la_titularidad("basura", ultimo_del_dia="x") == (None, "SIN_DATO")

    # Sin dato, None: no 0.
    r = X.xp(puntos=50, partidos=10, posicion=2, ff=None, rivales=[1], top4={1})
    assert r["xp"] is None and r["motivo"] == "SIN_DATO"
    assert X.xp_jugador({}, {"points": 50, "played": 10, "position": 2}, None) is None


def test_el_suplente_de_la_confirmada():
    base = dict(puntos=30, partidos=6, posicion=2, rivales=[1], top4={9}, medias={2: 3.5})
    # En el once que se escribe, el suplente de la confirmada no sale.
    r = X.xp(**base, ff=0, suplente_en_la_confirmada=True, con_la_confirmada=True)
    assert r["p_juega"] == 0.0 and r["xp"] == 0.0
    # Quien valora ve la curva: sale a veces del banquillo.
    r = X.xp(**base, ff=0, suplente_en_la_confirmada=True)
    assert r["p_juega"] == X.CURVA_DE_JUEGA[0][1] and r["xp"] > 0
    # Con un % mayor que 0, la marca no manda.
    r = X.xp(**base, ff=40, suplente_en_la_confirmada=True, con_la_confirmada=True)
    assert _cerca(r["p_juega"], X.p_juega(40))
    # Sin posicion, no se sabe.
    assert X.xp(puntos=30, partidos=6, posicion=5, ff=90)["motivo"] == "SIN_POSICION"


# ============================================================
# 6. LA MEDIDA
# ============================================================

def test_medir_la_curva():
    casos = ([(0, i < 1) for i in range(10)]          # 0 %: 1 de 10
             + [(10, i < 5) for i in range(10)]       # 10 %: 5 de 10
             + [(30, i < 3) for i in range(10)]       # 30 %: 3 de 10 (baja: se junta)
             + [(95, True) for _ in range(10)]        # 95 %: todos
             + [("x", 1), (None, 0), (150, 1), (-3, 1)])
    assert X.medir_curva(casos) == ((0.0, 0.1), (20.0, 0.4), (95.0, 1.0))
    assert X.medir_curva([]) == () and X.medir_curva(None) == ()
    # Un 20,5 % va al tramo de 21-40, no se pierde.
    assert X.medir_curva([(20.5, 1)]) == ((20.5, 1.0),)
    # Con un minimo, los tramos cortos no cuentan.
    assert X.medir_curva(casos, minimo=11) == ()


def test_medir_el_rival_y_el_nivel():
    casos = [(10, 8, True), (10, 12, False)]
    duro, resto = X.medir_rival(casos)
    assert _cerca(duro, 0.8) and _cerca(resto, 1.2)
    # La media pesada por lo esperado queda en 1.
    assert _cerca((10 * duro + 10 * resto) / 20, 1.0)
    # Encogido hacia el previo: un partido medido y uno de previo, mitad y mitad.
    casos = [(10, 8, True, "p1"), (10, 12, False, "p2")]
    duro, resto = X.medir_rival(casos, previo=(0.9, 1.04), peso=1)
    assert _cerca(duro, 0.85) and _cerca(resto, 1.12)
    # Sin casos de un lado, el previo (o el neutro).
    assert X.medir_rival([(10, 8, False)], previo=(0.9, 1.04)) == (0.9, 1.04)
    assert X.medir_rival([]) == (1.0, 1.0)

    assert X.medir_nivel([(2, 3), (2, 1)]) == 1.0
    assert X.medir_nivel([(1, 3)]) == 3.0
    assert X.medir_nivel([]) == 1.0 and X.medir_nivel([(0, 5)]) == 1.0
    assert X.medir_nivel([(None, 3), ("x", 1), (2, 1)]) == 0.5


def test_las_metricas_a_mano():
    m = X.metricas([1, 2, 3], [1, 3, 2], ["g", "g", "g"])
    assert m["n"] == 3 and _cerca(m["nivel"], 1.0)
    assert _cerca(m["mae"], 2 / 3) and _cerca(m["pares"], 2 / 3) and _cerca(m["r"], 0.5)
    # Las parejas solo dentro de su grupo (ronda y posicion).
    m = X.metricas([1, 2, 3], [1, 3, 2], ["a", "a", "b"])
    assert m["pares"] == 1.0
    # Las que empatan no cuentan; los None se saltan.
    m = X.metricas([1, 1, None, 2], [0, 5, 7, 5], None)
    assert m["n"] == 3 and _cerca(m["pares"], 1.0) and _cerca(m["nivel"], 4 / 10)
    vacio = X.metricas([], [])
    assert vacio["n"] == 0 and vacio["nivel"] is None and vacio["pares"] is None


def test_las_constantes_tienen_sentido():
    assert set(X.MEDIA_DE_LA_POSICION) == set(X.POSICIONES)
    assert all(2.0 < v < 7.0 for v in X.MEDIA_DE_LA_POSICION.values())
    ys = [y for _, y in X.CURVA_DE_JUEGA]
    assert ys == sorted(ys) and 0.0 <= ys[0] and ys[-1] <= 1.0
    assert isinstance(X.NIVEL, float) and 0.8 <= X.NIVEL <= 1.25
    assert X.TOP == 4 and X.PREVIO_DEL_RIVAL == (0.90, 1.04)
    # El rival encogido queda entre lo medido (0,824) y el previo (0,90).
    assert 0.824 <= X.RIVAL_TOP4 <= 0.90 and 1.04 <= X.RIVAL_RESTO <= 1.044


# ============================================================
# 7. EL GUION, CON UN CALENDARIO Y UNAS FOTOS DE MENTIRA
# ============================================================

def _h(texto):
    return datetime.fromisoformat(texto)


EQUIPOS = {1: "Equipo A", 2: "Equipo B", 3: "Equipo C", 4: "Equipo D",
           5: "Equipo E", 6: "Equipo F", 7: "Equipo G", 8: "Equipo H"}


def _partido(jornada, casa, fuera, saque):
    return {"matchday": jornada, "home": EQUIPOS[casa], "away": EQUIPOS[fuera], "kickoff": saque}


def _el_mundo():
    """Foto de la J9 el lun 19/10 21:10 UTC y de la J10 el lun 26/10 22:10.

    J9:  G-H sab 18/10 19:00 (puntuado en la foto de la J9);
         E-F lun 19/10 19:00 (a 2 h de la foto: cae en la de la J10).
    J10: G-H vie 23/10 19:00 (el primero), A-B sab 24/10 14:00,
         E-F dom 25/10 14:00 (E y F suman dos partidos: fuera),
         C-D lun 26/10 20:00 (a 2 h de la foto: aun sin puntuar).
    H no suma ningun partido en las fotos: fuera por los partidos.
    """
    calendario = {"matches": [
        _partido(9, 7, 8, "2026-10-18T19:00:00+00:00"),
        _partido(9, 5, 6, "2026-10-19T19:00:00+00:00"),
        _partido(10, 7, 8, "2026-10-23T19:00:00+00:00"),
        _partido(10, 1, 2, "2026-10-24T14:00:00+00:00"),
        _partido(10, 5, 6, "2026-10-25T14:00:00+00:00"),
        _partido(10, 3, 4, "2026-10-26T20:00:00+00:00"),
    ]}
    status = {
        "league_center": {"laliga": {"standings": [
            {"rank": i, "team": nombre, "biwenger_team_id": equipo, "points": 0, "played": 0}
            for i, (equipo, nombre) in enumerate(sorted(EQUIPOS.items()), start=1)]}},
        "todaLaLiga": {"players": [
            {"id": 101, "team_id": 1, "position": 3}, {"id": 102, "team_id": 1, "position": 2},
            {"id": 201, "team_id": 2, "position": 4}, {"id": 301, "team_id": 3, "position": 3},
            {"id": 501, "team_id": 5, "position": 3}, {"id": 701, "team_id": 7, "position": 1},
            {"id": 801, "team_id": 8, "position": 2},
        ]},
    }
    fotos = {
        9: {"at": _h("2026-10-19T21:10:00+00:00"), "players": {
            101: (20, 5, 1_000_000), 102: (10, 5, 500_000), 201: (30, 6, 2_000_000),
            301: (15, 5, 800_000), 501: (12, 4, 600_000), 701: (25, 6, 900_000),
            801: (8, 4, 400_000), 999: (1, 1, 100_000)}},
        10: {"at": _h("2026-10-26T22:10:00+00:00"), "players": {
            101: (27, 6, 1_000_000), 102: (10, 5, 500_000), 201: (32, 7, 2_000_000),
            301: (15, 5, 800_000), 501: (20, 6, 600_000), 701: (29, 7, 900_000),
            801: (8, 4, 400_000), 999: (1, 1, 100_000)}},
    }
    titularidad = [
        # La de la mañana del primer partido: la buena.
        {"at": _h("2026-10-23T05:20:00+00:00"), "dia": "2026-10-23", "ff_jornada": 10,
         "ff": {"101": [90, 50, 0], "201": [60, 40, 0], "701": [95, 50, 0]}},
        # Una anterior de la misma jornada: vieja.
        {"at": _h("2026-10-22T05:20:00+00:00"), "dia": "2026-10-22", "ff_jornada": 10,
         "ff": {"101": [50, 50, 0]}},
        # Despues del primer partido: futuro, no se usa.
        {"at": _h("2026-10-24T05:20:00+00:00"), "dia": "2026-10-24", "ff_jornada": 10,
         "ff": {"101": [10, 50, 0], "102": [80, 30, 0]}},
        # Antes del partido pero de otra jornada: no es la suya.
        {"at": _h("2026-10-23T06:00:00+00:00"), "dia": "2026-10-23", "ff_jornada": 11,
         "ff": {"101": [5, 50, 0]}},
    ]
    return calendario, status, fotos, titularidad


def test_el_guion_solo_partidos_limpios_y_sin_fuga():
    from scripts import calibrar_xp as C

    calendario, status, fotos, titularidad = _el_mundo()
    filas, resumen, catalogo = C.armar_filas(fotos, titularidad, status, calendario, 10, 11)

    por_id = {f["id"]: f for f in filas}
    # Solo A, B y G: E y F con dos partidos, C y D sin puntuar, H sin
    # sumar un partido; el 999 no esta en el catalogo.
    assert sorted(por_id) == [101, 102, 201, 701], sorted(por_id)
    assert resumen[10]["no_cuadran"] == [8] and resumen[10]["equipos_limpios"] == 3
    assert resumen[10]["ff_del_dia"] == "2026-10-23"
    assert resumen[10]["sin_ff"] == 1 and resumen[10]["sin_ff_jugaron"] == 0
    assert resumen[11]["filas"] == 0

    # Los puntos de la ronda y si jugo.
    assert por_id[101]["real"] == 7 and por_id[101]["jugo"] is True
    assert por_id[102]["real"] == 0 and por_id[102]["jugo"] is False
    assert por_id[201]["rival"] == 1 and por_id[701]["rival"] == 8
    # El FF de antes del primer partido (ni el viejo, ni el del futuro, ni
    # el de otra jornada).
    assert por_id[101]["ff"] == 90 and por_id[102]["ff"] is None
    # La tasa de antes: la foto de la N-1.
    assert (por_id[101]["puntos0"], por_id[101]["jugados0"]) == (20, 5)


def test_el_guion_de_punta_a_punta():
    from scripts import calibrar_xp as C

    calendario, status, fotos, titularidad = _el_mundo()
    filas, resumen, catalogo = C.armar_filas(fotos, titularidad, status, calendario, 10, 10)
    hacia_delante = C.predecir(filas, fotos, status, calendario, catalogo)
    # La primera ronda no tiene pasado: el PREVIO.
    assert hacia_delante[10]["previo"] is True
    assert hacia_delante[10]["curva"] == C.PREVIO_CURVA
    for f in filas:
        for modelo, _ in C.MODELOS:
            assert modelo in f
        if f["ff"] is None:
            assert f["calibrado"] is None and f["congelado"] is None
    # Con el PREVIO, el 101 (90 % de FF, contra B, que es top-4 por valor
    # en la foto de la J9): tasa encogida x 0,90 x el rival duro del previo.
    f = next(f for f in filas if f["id"] == 101)
    foto = C.la_foto_como_catalogo(fotos[9], catalogo)
    assert 2 in X.los_top4(foto)
    medias = X.medias_por_posicion(foto)
    assert _cerca(medias[3], 47 / 14)
    tasa = X.tasa_encogida(20, 5, medias[3])
    assert _cerca(f["calibrado"], tasa * 0.90 * C.PREVIO_RIVAL[0])
    # El congelado, con las constantes del modulo.
    assert _cerca(f["congelado"], tasa * X.p_juega(90) * X.RIVAL_TOP4 * X.NIVEL)
    # La mejora plana: puntos por partido x FF/100.
    assert _cerca(f["mejora_plana"], 20 / 5 * 0.90)

    datos = C.informe(filas, resumen, hacia_delante, fotos, catalogo)
    assert datos["n_filas"] == len(filas) and datos["sin_dato"]["n"] == 1
    assert set(datos["modelos"]) == {m for m, _ in C.MODELOS}

    # Con las filas como pasado, los parametros se miden.
    medias_de, top4_de = C.contextos(filas, fotos, catalogo)
    par = C.parametros(filas, medias_de, top4_de)
    assert par["previo"] is False and isinstance(par["nivel"], float) and par["curva"]
    assert C.parametros([], medias_de, top4_de)["previo"] is True


# ============================================================
# 8. CON BASURA, NADA LANZA
# ============================================================

def test_con_basura_nada_lanza():
    basura = (None, "x", [], {}, -1, float("nan"), float("inf"), object(), True)
    for b in basura:
        X.tasa_encogida(b, b, b, b)
        X.p_juega(b, b)
        X.la_titularidad(b, ultimo_del_dia=b, confirmada_de_la_jornada=b, tenia_ficha=b)
        X.los_top4(b, b)
        X.factor_del_rival(b, b, b, b)
        X.factor_de_la_ronda(b, b, b, b)
        X.los_rivales(b, b, b)
        X.medias_por_posicion(b)
        X.contexto(b)
        X.xp_jugador(b, b, b, b)
        X.medir_curva(b)
        X.medir_rival(b, b, b)
        X.medir_nivel(b)
        X.metricas(b, b, b)
        r = X.xp(puntos=b, partidos=b, posicion=b, ff=b, rivales=b, top4=b, medias=b,
                 nivel=b, curva=b, rival_top4=b, rival_resto=b)
        assert set(r) == {"xp", "tasa", "p_juega", "factor", "nivel", "motivo"}
        assert r["xp"] is None or (isinstance(r["xp"], float) and math.isfinite(r["xp"]))
    # Un xP con todo bien y un trozo roto sigue dando un numero.
    r = X.xp(puntos=20, partidos=5, posicion=2, ff=70, rivales=[object()], top4={1},
             medias={2: "x"}, nivel="x", curva="x")
    assert isinstance(r["xp"], float), r


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
