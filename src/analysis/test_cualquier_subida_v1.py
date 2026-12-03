"""
CUALQUIER SUBIDA y EL LIBRO DE LA RONDA (02/12/2026). Guardias de
`BORDALAS_CUALQUIER_SUBIDA` y `BORDALAS_EL_LIBRO_DE_LA_RONDA`
(`src/actions/la_ronda_de_la_manana.py`: `el_freno`, `decidir`,
`el_reset_cae_en_ronda`, `apuntar_la_ronda`, `correr`).

QUE SE COMPRUEBA

    1. Nacen apagados, se leen en un sitio, tienen frase en el tablon.
    2. Apagado, `decidir` es la de siempre: el de 1,5 M que sube 10.000
       (minimo de su tramo: 20.000) no se puja; con la traza, las mismas
       acciones.
    3. Encendido y con el reset fuera de ronda: ese se puja. De 3 M para
       arriba, la subida minima de siempre. Lo que no sube, no esta ok o
       no juega, fuera igual.
    4. Encendido y con el reset dentro de una ronda partida (o sin
       saberlo): no se puja nada; vender, igual.
    5. `el_reset_cae_en_ronda` con un calendario de mentira: dentro de una
       ronda ENTERA (la J9 del viernes al lunes) se puja; dentro de una
       PARTIDA (la J11 de dos partidos) no; un aplazado que acaba antes
       del reset, tampoco frena.
    6. La traza: el corte y el freno de cada jugador; `apuntar_la_ronda`
       escribe la primera vuelta del dia de mercado y las que pujan.
    7. `correr` con los dos encendidos escribe el libro al lado del de la
       ronda; apagados, no. La verja no escribe en el libro de verdad.
    8. SOLO CON CAJA: con la proxima ronda partida o a menos de 64 h, cada
       puja cabe en saldo - pujas vivas; `la_proxima_ronda_es_partida`.
    8. Con basura no lanza.
"""

import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from src.actions import la_ronda_de_la_manana as R   # noqa: E402

ENV_SUBIDA = "BORDALAS_CUALQUIER_SUBIDA"
ENV_LIBRO = "BORDALAS_EL_LIBRO_DE_LA_RONDA"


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


def _ficha(precio, sube, status="ok", puntos=40, partidos=10):
    return {"price": precio, "priceIncrement": sube, "status": status,
            "points": puntos, "playedHome": partidos // 2, "playedAway": partidos - partidos // 2}


# El mercado de mentira: lejos de la jornada, con caja y hueco.
#   1 de 1,5 M que sube 10.000 (minimo del tramo 1-3 M: 20.000)
#   2 de 600.000 que sube 5.000 (minimo <1 M: 3,1 % = 18.600)
#   3 de 4,5 M que sube 10.000 (minimo de 3-6 M: 22.500)
#   4 de 1,2 M que no sube
#   5 de 1,4 M que sube 30.000 pero lesionado
#   6 de 2,0 M que sube 25.000 (pasa el minimo: se puja siempre)
#   7 de 900.000 que sube 9.000 pero no juega (1 punto por partido)
FICHAS = {
    1: _ficha(1_500_000, 10_000),
    2: _ficha(600_000, 5_000),
    3: _ficha(4_500_000, 10_000),
    4: _ficha(1_200_000, 0),
    5: _ficha(1_400_000, 30_000, status="injured"),
    6: _ficha(2_000_000, 25_000),
    7: _ficha(900_000, 9_000, puntos=10),
    50: _ficha(3_000_000, 0),
}
MERCADO = {pid: FICHAS[pid]["price"] for pid in (1, 2, 3, 4, 5, 6, 7)}
PLANTILLA = {50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60}


def _decidir(**cambios):
    base = dict(mercado=MERCADO, fichas=FICHAS, nuestras_pujas={}, plantilla=PLANTILLA,
                ofertas_del_computer={50: {"offer_id": 9, "amount": 3_100_000}},
                en_venta=set(), maximo_de_puja=20_000_000, minutos_al_reset=600,
                horas_jornada=100, libro={"50": 2_900_000}, protegidos=set(),
                puede_escribir=True, en_curso=False, cartera=True, saldo=5_000_000)
    base.update(cambios)
    return R.decidir(**base)


def _pujados(acciones):
    return sorted(a["player_id"] for a in acciones if a.get("accion") == "PUJAR")


def test_nacen_apagados_un_lector_y_su_frase():
    assert R.ENV_CUALQUIER_SUBIDA == ENV_SUBIDA and R.ENV_LIBRO_DE_LA_RONDA == ENV_LIBRO
    with _Entorno(**{ENV_SUBIDA: None, ENV_LIBRO: None}):
        assert R.cualquier_subida_activa() is False
        assert R.el_libro_de_la_ronda_activo() is False
    for v in ("", "0", "off", "no", "2"):
        with _Entorno(**{ENV_SUBIDA: v, ENV_LIBRO: v}):
            assert R.cualquier_subida_activa() is False, v
            assert R.el_libro_de_la_ronda_activo() is False, v
    from src.analysis.el_paso_0 import ENCENDIDO
    for v in ENCENDIDO:
        with _Entorno(**{ENV_SUBIDA: v, ENV_LIBRO: v}):
            assert R.cualquier_subida_activa() is True, v
            assert R.el_libro_de_la_ronda_activo() is True, v
    from src.telemetry.el_tablon import QUE_HACE
    for env in (ENV_SUBIDA, ENV_LIBRO):
        lectores = []
        for camino in (RAIZ / "src").rglob("*.py"):
            if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
                continue
            if env in camino.read_text(errors="ignore") and camino.name != "el_tablon.py":
                lectores.append(camino.name)
        assert lectores == ["la_ronda_de_la_manana.py"], (env, lectores)
        assert env in QUE_HACE and len(QUE_HACE[env]) > 40


def test_apagado_lo_de_siempre():
    a = _decidir()
    assert _pujados(a) == [6], a
    # La venta de lo de la ronda, igual (3.100.000 sobre 2.900.000 pagado).
    assert [x["player_id"] for x in a if x["accion"] == "ACEPTAR_OFERTA_DEL_COMPUTER"] == [50]
    # Con la traza, las mismas acciones.
    t = {}
    assert _decidir(traza=t) == a
    # Con el reset dentro de una ronda pero el interruptor apagado: igual.
    assert _decidir(reset_en_ronda=True) == a


def test_encendido_cualquier_subida_por_debajo_de_tres_millones():
    a = _decidir(cualquier_subida=True, reset_en_ronda=False)
    # 1 (1,5 M +10.000) y 2 (600.000 +5.000) entran; 3 (4,5 M) no: de 3 M
    # para arriba manda la subida minima. 4 no sube, 5 lesionado, 7 no juega.
    assert _pujados(a) == [1, 2, 6], a
    assert R.el_freno(3, 4_500_000, FICHAS[3], PLANTILLA, {}, set(), True) == "SUBIDA_MINIMA"
    assert R.el_freno(1, 1_500_000, FICHAS[1], PLANTILLA, {}, set(), False) == "SUBIDA_MINIMA"
    assert R.el_freno(1, 1_500_000, FICHAS[1], PLANTILLA, {}, set(), True) is None
    assert R.el_freno(4, 1_200_000, FICHAS[4], PLANTILLA, {}, set(), True) == "NO_SUBE"
    assert R.el_freno(5, 1_400_000, FICHAS[5], PLANTILLA, {}, set(), True) == "ESTADO"
    assert R.el_freno(7, 900_000, FICHAS[7], PLANTILLA, {}, set(), True) == "NO_JUEGA"
    assert R.el_freno(50, 3_000_000, FICHAS[50], PLANTILLA, {}, set(), True) == "PLANTILLA"
    assert R.el_freno(1, 1_500_000, FICHAS[1], PLANTILLA, {1: {}}, set(), True) == "PUJA_VIVA"
    assert R.el_freno(1, 1_500_000, FICHAS[1], PLANTILLA, {}, {1}, True) == "PROTEGIDO"
    assert R.el_freno(1, 0, FICHAS[1], PLANTILLA, {}, set(), True) == "SIN_PRECIO"
    # El tope por viaje va por el VALOR de hoy: uno que pide 2,9 M pero vale
    # 3,2 M no entra por cualquier subida.
    caro = _ficha(3_200_000, 10_000)
    assert R.el_freno(8, 2_900_000, caro, PLANTILLA, {}, set(), True) == "SUBIDA_MINIMA"
    # Las demas reglas, igual: cerca de la jornada no se compra.
    assert _pujados(_decidir(cualquier_subida=True, reset_en_ronda=False, horas_jornada=39)) == []


def test_encendido_con_el_reset_en_ronda_no_compra():
    for reset in (True, None, "x"):
        a = _decidir(cualquier_subida=True, reset_en_ronda=reset)
        assert _pujados(a) == [], (reset, a)
        assert [x["player_id"] for x in a if x["accion"] == "ACEPTAR_OFERTA_DEL_COMPUTER"] == [50]


def _p(j, casa, fuera, cuando):
    return {"matchday": j, "home": f"Equipo {casa}", "away": f"Equipo {fuera}", "kickoff": cuando}


# La J9 (entera, 5 partidos) del viernes 16/10 21:00 al lunes 19/10 21:00;
# el aplazado de la J6 el miercoles 21/10 a las 20:00; la J10 (entera) del
# 23/10 al 26/10; y una ronda PARTIDA de la J11 (2 partidos) del sabado
# 31/10 20:00 al domingo 01/11 12:00.
CAL = {"matchdays": [
    {"matchday": 9, "matches": [
        _p(9, 7, 1, "2026-10-16T21:00:00+02:00"),
        _p(9, 8, 9, "2026-10-17T16:00:00+02:00"),
        _p(9, 2, 10, "2026-10-17T18:30:00+02:00"),
        _p(9, 3, 4, "2026-10-18T14:00:00+02:00"),
        _p(9, 5, 6, "2026-10-19T21:00:00+02:00"),
    ]},
    {"matchday": 6, "matches": [_p(6, 11, 12, "2026-10-21T20:00:00+02:00")]},
    {"matchday": 10, "matches": [
        _p(10, 7, 8, "2026-10-23T21:00:00+02:00"),
        _p(10, 9, 10, "2026-10-24T16:00:00+02:00"),
        _p(10, 1, 2, "2026-10-24T18:30:00+02:00"),
        _p(10, 3, 4, "2026-10-25T14:00:00+01:00"),
        _p(10, 5, 6, "2026-10-26T21:00:00+01:00"),
    ]},
    {"matchday": 11, "matches": [
        _p(11, 1, 2, "2026-10-31T20:00:00+01:00"),
        _p(11, 3, 4, "2026-11-01T12:00:00+01:00"),
    ]},
]}


def _utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


def test_el_reset_cae_en_ronda():
    # Martes 13/10 por la tarde: el reset del miercoles, sin ronda.
    assert R.el_reset_cae_en_ronda(_utc(2026, 10, 13, 15, 0), CAL) is False
    # Viernes 16/10 por la tarde: el reset del sabado cae en la J9, que es
    # una ronda ENTERA: se puja (Biwenger mira la caja al primer partido).
    assert R.el_reset_cae_en_ronda(_utc(2026, 10, 16, 15, 0), CAL) is False
    # Domingo 18/10: el reset del lunes, tambien en la J9 entera.
    assert R.el_reset_cae_en_ronda(_utc(2026, 10, 18, 15, 0), CAL) is False
    # Lunes 19/10 a las 07:15: el reset del martes, ya fuera.
    assert R.el_reset_cae_en_ronda(_utc(2026, 10, 19, 5, 15), CAL) is False
    # Miercoles 21/10 por la noche (aplazado jugandose): el reset del
    # jueves 07:00 cae despues de las 3 h de margen, fuera.
    assert R.el_reset_cae_en_ronda(_utc(2026, 10, 21, 21, 0), CAL) is False
    # Sabado 31/10 por la tarde: el reset del domingo cae en la ronda
    # PARTIDA de la J11 (2 partidos): no se puja.
    assert R.el_reset_cae_en_ronda(_utc(2026, 10, 31, 15, 0), CAL) is True
    # Sin calendario o con basura: no se sabe.
    assert R.el_reset_cae_en_ronda(_utc(2026, 10, 13, 15, 0), {}) is None
    assert R.el_reset_cae_en_ronda(None, CAL) is None
    assert R.el_reset_cae_en_ronda("x", CAL) is None


def test_la_traza():
    t = {}
    a = _decidir(cualquier_subida=True, reset_en_ronda=False, traza=t)
    assert t["corte"] is None and t["cualquier_subida"] is True and t["reset_en_ronda"] is False
    frenos = {f["id"]: f["freno"] for f in t["mercado"]}
    assert frenos == {1: "PUJA", 2: "PUJA", 3: "SUBIDA_MINIMA", 4: "NO_SUBE",
                      5: "ESTADO", 6: "PUJA", 7: "NO_JUEGA"}, frenos
    pujas = {f["id"]: f.get("puja") for f in t["mercado"] if f["freno"] == "PUJA"}
    assert pujas == {x["player_id"]: x["importe"] for x in a if x["accion"] == "PUJAR"}
    assert t["saldo"] == 5_000_000 and t["horas_jornada"] == 100 and t["hueco"] == 9
    json.dumps(t)
    # Cortes: el corte y, por cada jugador, si pasaba el filtro (CANDIDATO).
    t = {}
    _decidir(horas_jornada=30, traza=t)
    assert t["corte"] == "CERCA_DE_LA_JORNADA"
    assert {f["id"]: f["freno"] for f in t["mercado"]}[6] == "CANDIDATO"
    t = {}
    _decidir(cualquier_subida=True, reset_en_ronda=True, traza=t)
    assert t["corte"] == "RESET_EN_RONDA_PARTIDA"
    t = {}
    _decidir(saldo=-9_000_000, traza=t)
    assert t["corte"] == "COLCHON_AGOTADO" and t["colchon"] <= 0
    t = {}
    _decidir(plantilla=set(range(100, 120)), traza=t)
    assert t["corte"] == "SIN_HUECO"
    t = {}
    _decidir(puede_escribir=False, traza=t)
    assert t["corte"] == "NO_PUEDE_ESCRIBIR"
    # Sin hueco para todos: el ultimo candidato queda como HUECO.
    t = {}
    a = _decidir(plantilla=set(range(100, 118)), cualquier_subida=True, reset_en_ronda=False, traza=t)
    frenos = {f["id"]: f["freno"] for f in t["mercado"]}
    assert len(_pujados(a)) == 2 and list(frenos.values()).count("HUECO") == 1, frenos
    # Poco disponible: DISPONIBLE.
    t = {}
    _decidir(maximo_de_puja=1_500_000, traza=t)
    assert {f["id"]: f["freno"] for f in t["mercado"]}[6] == "DISPONIBLE"


def test_apuntar_la_ronda():
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "libro_de_la_ronda.jsonl"
        lunes = _utc(2026, 10, 19, 6, 15)          # lun 08:15 Madrid
        assert R.apuntar_la_ronda({"corte": None}, [], lunes, ruta) is True
        # Misma dia de mercado, sin pujar: no se repite.
        assert R.apuntar_la_ronda({"corte": None}, [], _utc(2026, 10, 19, 9, 15), ruta) is False
        # Si se puja, si.
        assert R.apuntar_la_ronda({"corte": None}, [{"accion": "PUJAR"}],
                                  _utc(2026, 10, 19, 10, 15), ruta) is True
        # Antes del reset del martes sigue siendo el dia del lunes.
        assert R.apuntar_la_ronda({}, [], _utc(2026, 10, 20, 4, 30), ruta) is False
        # Dia nuevo de mercado (martes 07:15).
        assert R.apuntar_la_ronda({}, [], _utc(2026, 10, 20, 5, 15), ruta) is True
        filas = [json.loads(x) for x in ruta.read_text().splitlines()]
        assert [f["dia"] for f in filas] == ["2026-10-19", "2026-10-19", "2026-10-20"]
        assert [f["puja"] for f in filas] == [False, True, False]
        # Basura: no lanza y no escribe.
        assert R.apuntar_la_ronda(None, [], lunes, ruta) is False
        assert R.apuntar_la_ronda({}, [], None, ruta) is False
        assert R.apuntar_la_ronda({}, None, "x", ruta) is False
        assert len(ruta.read_text().splitlines()) == 3


def test_correr_con_y_sin_el_libro():
    snapshot = {"league": {"user": {"id": 77}},
                "market": {"status": {"balance": -9_432_317, "maximumBid": 12_000_000},
                           "sales": [], "offers": []},
                "my_team": [{"id": 10, "price": 1_000_000}],
                "catalog": {"data": {"players": {}}}}
    ahora = datetime(2026, 10, 13, 15, 10, tzinfo=timezone.utc)
    claves = {"BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1", R.ENV_PUERTA: None}
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "la_ronda.json"
        ruta.write_text(json.dumps({"10": 1_009_900}))
        libro = Path(d) / "libro_de_la_ronda.jsonl"
        with _Entorno(**claves, **{ENV_SUBIDA: None, ENV_LIBRO: None}):
            r = R.correr({"snapshot": snapshot}, 600, libro_ruta=ruta, ahora=ahora)
            assert "libro_de_la_ronda" not in r and "cualquier_subida" not in r, r
            assert not libro.exists()
        with _Entorno(**claves, **{ENV_SUBIDA: "1", ENV_LIBRO: "1"}):
            r = R.correr({"snapshot": snapshot}, 600, libro_ruta=ruta, ahora=ahora)
            assert r["libro_de_la_ronda"] is True, r
            assert r["cualquier_subida"]["activa"] is True
            # SOLO CON CAJA, con el reloj fijo (la verja corre con y sin el
            # calendario de verdad): proxima partida -> solo con caja;
            # entera y a 100 h -> el colchon; entera a 50 h -> solo con caja;
            # sin saberlo -> solo con caja.
            viejos = (R.la_proxima_ronda_es_partida, R.horas_a_la_jornada)
            try:
                for partida, horas, esperado in ((True, 100.0, True), (False, 100.0, False),
                                                 (False, 50.0, True), (None, 100.0, True),
                                                 (False, None, True)):
                    R.la_proxima_ronda_es_partida = lambda ahora, calendario=None, p=partida: p
                    R.horas_a_la_jornada = lambda ahora, ruta=None, h=horas: h
                    r = R.correr({"snapshot": snapshot}, 600, libro_ruta=ruta, ahora=ahora)
                    assert r["cualquier_subida"]["solo_con_caja"] is esperado, (partida, horas, r)
            finally:
                R.la_proxima_ronda_es_partida, R.horas_a_la_jornada = viejos
            fila = json.loads(libro.read_text().splitlines()[-1])
            assert fila["dia"] == "2026-10-13" and fila["corte"], fila


def test_solo_con_caja():
    # Saldo 2,5 M y una puja viva de 1,0 M: caja libre 1,5 M. Con
    # cualquier subida, los candidatos son 6 (2,0 M), 1 (1,5 M) y 2 (600 k);
    # solo con caja se pujan los que caben por orden de subida/precio.
    vivas = {99: {"amount": 1_000_000, "offer_id": 1}}
    t = {}
    a = _decidir(cualquier_subida=True, reset_en_ronda=False, solo_con_caja=True,
                 saldo=2_500_000, nuestras_pujas=vivas, traza=t)
    pujas = {x["player_id"]: x["importe"] for x in a if x["accion"] == "PUJAR"}
    assert sum(pujas.values()) <= 1_500_000, pujas
    assert pujas, a
    frenos = {f["id"]: f["freno"] for f in t["mercado"]}
    assert "SOLO_CON_CAJA" in frenos.values(), frenos
    assert t["solo_con_caja"] is True and t["caja_libre"] == 1_500_000
    # Sin el modo, el colchon de siempre deja pujar mas.
    b = _decidir(cualquier_subida=True, reset_en_ronda=False, saldo=2_500_000,
                 nuestras_pujas=vivas)
    assert sum(x["importe"] for x in b if x["accion"] == "PUJAR") > sum(pujas.values())
    # Sin saldo, nada.
    assert _pujados(_decidir(cualquier_subida=True, reset_en_ronda=False,
                             solo_con_caja=True, saldo=None)) == []
    # Con la caja en rojo, nada.
    assert _pujados(_decidir(cualquier_subida=True, reset_en_ronda=False,
                             solo_con_caja=True, saldo=-1)) == []
    # Sin cualquier subida, solo_con_caja no cuenta (lo de siempre).
    assert _decidir(solo_con_caja=True) == _decidir()


def test_la_proxima_ronda_es_partida():
    # Martes 20/10: la proxima es el aplazado de la J6 (1 partido): partida.
    assert R.la_proxima_ronda_es_partida(_utc(2026, 10, 20, 5, 15), CAL) is True
    # Sabado 17/10, con la J9 jugandose: la proxima es el aplazado: partida.
    assert R.la_proxima_ronda_es_partida(_utc(2026, 10, 17, 9, 0), CAL) is True
    # Jueves 22/10: la proxima es la J10 entera.
    assert R.la_proxima_ronda_es_partida(_utc(2026, 10, 22, 5, 15), CAL) is False
    # Martes 13/10: la J9 entera.
    assert R.la_proxima_ronda_es_partida(_utc(2026, 10, 13, 15, 0), CAL) is False
    # Sin rondas por delante o con basura: no se sabe.
    assert R.la_proxima_ronda_es_partida(_utc(2027, 1, 1, 0, 0), CAL) is None
    assert R.la_proxima_ronda_es_partida(None, CAL) is None
    assert R.la_proxima_ronda_es_partida(_utc(2026, 10, 13, 15, 0), {}) is None


def test_la_verja_no_escribe_en_el_libro_de_verdad():
    """La verja corre en cada vuelta con los interruptores de produccion y
    sus pruebas llaman a `correr` con fotos vacias y sin `libro_ruta`: el
    libro de verdad no se toca (03/12/2026)."""
    claves = {"BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1", R.ENV_PUERTA: None,
              ENV_SUBIDA: "1", ENV_LIBRO: "1"}
    viejo = R.LIBRO_DE_LA_RONDA
    with tempfile.TemporaryDirectory() as d:
        R.LIBRO_DE_LA_RONDA = Path(d) / "libro_de_la_ronda.jsonl"
        try:
            with _Entorno(**claves):
                for cycle in ({"snapshot": None}, None, {"snapshot": {"catalog": 7}},
                              {"snapshot": {"league": {"user": {"id": 77}}}}):
                    r = R.correr(cycle, 10)
                    assert not r.get("libro_de_la_ronda"), r
            assert not R.LIBRO_DE_LA_RONDA.exists()
        finally:
            R.LIBRO_DE_LA_RONDA = viejo


def test_con_basura_no_lanza():
    assert _pujados(_decidir(traza="x")) == [6]
    assert _pujados(_decidir(traza=[])) == [6]
    assert R.el_freno(1, 1_500_000, None, PLANTILLA, {}, set(), True) == "ESTADO"
    t = {}
    _decidir(mercado={1: "x", 2: None}, traza=t)


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
