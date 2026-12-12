"""
LA CAJA VE LA ORDEN (09/12/2026, V3). Guardias de
`src/actions/la_caja_ve_la_orden.py`, cableado en
`el_cierre_de_la_jornada.correr`, `la_ronda_de_la_manana.correr` y la
vuelta de v10 (`run_full_autonomous_cycle`).

QUE SE COMPRUEBA

    1. Nace apagado, se lee al llamarse, nunca lanza, tiene frase en el
       tablon, esta en la verja y NO en el YAML.
    2. EL CIERRE, con la orden de Pepelu del 09/12 en datos de mentira
       (los mismos importes): `fichar` Pepelu a 4.519.900, Remiro (relevo
       David Soria, ya nuestro; `desde` el jue 00:00) y Dani Lorenzo
       (relevo Pepelu), saldo 1.848.449, mie 09/12 a las 23:07. Apagado,
       la caja de siempre (-2.671.451) y vende a Boye, un `conservar` de
       fuera de su once. Puesto, las ventas de la orden pagan 4.078.900 y
       la caja queda en +1.407.449: no vende a nadie. Igual con la puja de
       esta vuelta (estado de v10) y el jueves con Remiro ya cobrado.
    3. Lo que NO cuenta: oferta bajo el suelo, relevo en duda, ultimo
       recurso, puja por encima de lo escrito, sin `si_esta` para todos,
       relevo sin puja viva, reset sin margen antes de la ronda, la orden
       apagada o caducada y el modo seguro. Con `la_pagan_sus_ventas`, el
       mayor de los dos creditos, no la suma; varios fichajes, cada venta
       una vez y nunca mas que la puja.
    3b. Revision del 09/12: la venta que la orden YA PUDO hacer en esta
       vuelta (su `desde` paso antes de que corriera en v10) y no hizo
       (fallida, frenada, reventada o sin intentarlo) no cuenta, y el
       cierre vende como siempre; si la mando sin saber si entro, si. Un
       jugador en `proteger` (el escritor no acepta ofertas por el) no
       cuenta, ni la venta que se cobraria con la orden ya caducada.
    3c. Revision de los arreglos (12/12): con la oferta de hoy, el
       credito pide DOS vueltas entre su `desde` (o ahora) y la ronda (un
       `desde` a las 20:00 para una ronda de las 21:00 ya no cuenta, y el
       cierre vende a Boye en esa vuelta, como apagado); y «ya pudo» se
       mira con la hora de la propia orden (`corrio`, que apunta solo con
       el interruptor puesto), no con la del final de v10.
    4. LA RONDA: con la foto de antes de la orden pujaba por otro con la
       caja ya comprometida por la puja de la orden (cartera puesta).
       Puesto, ve esa puja (y deja de ver la que la orden retiro): el
       colchon se agota y no puja. Su `decidir` y su `correr` (la cartera
       dice las pujas que conto). Una PUJAR que revento al mandarse (un
       timeout) cuenta: Biwenger pudo tomarla.
    5. La vuelta de v10 le pasa a la ronda las `hechas` de la orden solo
       con el interruptor: quitado, la llamada de siempre.
    6. Con basura no lanza.

Sin red y sin `data/`: el plan, la orden, el libro de la ronda y el estado
de v10 van a carpetas temporales y el escritor es de mentira. Cada prueba
quita TODOS los `BORDALAS_*` que no mide (doctrina 104) y pone solo los
suyos.
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import sys
import tempfile

from datetime import datetime, timedelta, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.actions import el_cierre_de_la_jornada as cierre     # noqa: E402
from src.actions import la_caja_ve_la_orden as M              # noqa: E402
from src.actions import la_orden_del_gestor as orden_mod      # noqa: E402
from src.actions import la_ronda_de_la_manana as ronda        # noqa: E402


ENV = "BORDALAS_LA_CAJA_VE_LA_ORDEN"
ENV_CIERRE = "BORDALAS_EL_CIERRE_DE_LA_JORNADA"
ENV_ORDEN = "BORDALAS_LA_ORDEN_DEL_GESTOR"
ENV_RONDA = "BORDALAS_LA_RONDA_DE_LA_MANANA"
ENV_CARTERA = "BORDALAS_LA_CARTERA"
ENV_MODO_SEGURO = "BORDALAS_MODO_SEGURO"


class _Entorno:
    """
    Dentro del `with`, NINGUN `BORDALAS_*` (ni `GITHUB_RUN_ID`) salvo los
    que se pasan con valor; al salir, el entorno de antes tal cual. Los de
    produccion que la verja pone (cartera, modo seguro, la orden...)
    cambian lo que mide el cierre y la ronda: aqui no deciden (doctrina
    104).
    """

    def __init__(self, **valores):
        self.valores = {k: v for k, v in valores.items() if v is not None}

    def __enter__(self):
        self.antes = {k: v for k, v in os.environ.items()
                      if k.startswith("BORDALAS_") or k == "GITHUB_RUN_ID"}
        for k in self.antes:
            os.environ.pop(k, None)
        os.environ.update(self.valores)
        return self

    def __exit__(self, *_):
        for k in [k for k in os.environ if k.startswith("BORDALAS_") or k == "GITHUB_RUN_ID"]:
            os.environ.pop(k, None)
        os.environ.update(self.antes)
        return False


# ------------------------------------------------------------------
# LA LIGA DE MENTIRA (la J16 empieza el vie 11/12 a las 21:00 de Madrid)
# ------------------------------------------------------------------

AHORA = datetime(2026, 12, 9, 22, 7, tzinfo=timezone.utc)        # mie 23:07 Madrid
JUEVES = datetime(2026, 12, 9, 23, 7, tzinfo=timezone.utc)       # jue 00:07 Madrid
RESET = datetime(2026, 12, 10, 6, 0, tzinfo=timezone.utc)        # jue 07:00 Madrid
INICIO = datetime(2026, 12, 11, 20, 0, tzinfo=timezone.utc)      # vie 21:00 Madrid

YO = 99
SALDO = 1_848_449
PUJA = 4_519_900

PEPELU, SORIA, REMIRO, DANI, BOYE, RAMON, YAMAL, MARC = (
    12221, 11, 7003, 41418, 12494, 41411, 26271, 42277)

TABLA = [
    {"rank": i, "team": f"Equipo {i}", "biwenger_team_id": i, "played": 15,
     "points": p, "goals_for": 20, "goals_against": 20}
    for i, p in zip(range(1, 11), [36, 33, 30, 26, 24, 21, 18, 15, 12, 8])
]
ESTRELLAS = [{"id": 900 + i, "team_id": i, "price": 100_000_000, "position": 4}
             for i in range(1, 5)]


def _p(j, casa, fuera, cuando):
    return {"matchday": j, "home": f"Equipo {casa}", "away": f"Equipo {fuera}",
            "kickoff": cuando}


CAL = {"matchdays": [
    {"matchday": 16, "matches": [
        _p(16, 7, 1, "2026-12-11T21:00:00+01:00"),
        _p(16, 8, 9, "2026-12-12T16:00:00+01:00"),
        _p(16, 2, 10, "2026-12-12T18:30:00+01:00"),
        _p(16, 3, 4, "2026-12-13T14:00:00+01:00"),
        _p(16, 5, 6, "2026-12-14T21:00:00+01:00"),
    ]},
    {"matchday": 17, "matches": [
        _p(17, 7, 8, "2026-12-18T21:00:00+01:00"),
        _p(17, 9, 10, "2026-12-19T16:00:00+01:00"),
        _p(17, 1, 2, "2026-12-19T18:30:00+01:00"),
        _p(17, 3, 4, "2026-12-20T14:00:00+01:00"),
        _p(17, 5, 6, "2026-12-21T21:00:00+01:00"),
    ]},
    {"matchday": 18, "matches": [
        _p(18, 10, 7, "2027-01-02T21:00:00+01:00"),
        _p(18, 1, 8, "2027-01-03T16:00:00+01:00"),
        _p(18, 2, 9, "2027-01-03T18:30:00+01:00"),
        _p(18, 3, 4, "2027-01-04T14:00:00+01:00"),
        _p(18, 5, 6, "2027-01-04T21:00:00+01:00"),
    ]},
]}


def _j(pid, nombre, pos, equipo, tasa, prob, precio, status="ok"):
    return {"id": pid, "name": nombre, "position": pos, "team_id": equipo,
            "points": int(tasa * 30), "played": 30, "starter_probability": prob,
            "price": precio, "status": status}


# La plantilla del 09/12 con equipos de mentira. Once 5-3-2 (el escrito):
# Soria; Kike, Cabrera, Iglesias, Javi, Marc; Olasagasti, Ivan, Dani;
# Roberto, Abde. Fuera: Remiro (lo vende la orden), Ramon y Boye (los dos
# `conservar`), Yamal (lesionado e intocable).
PLANTILLA = [
    _j(SORIA, "David Soria", 1, 7, 4, 95, 4_270_000),
    _j(REMIRO, "Remiro", 1, 8, 3, 90, 2_500_000),
    _j(28115, "Kike Salas", 2, 9, 4, 95, 6_370_000),
    _j(11800, "Cabrera", 2, 10, 3, 80, 4_970_000),
    _j(23840, "Juan Iglesias", 2, 9, 4, 95, 4_550_000, status="warned"),
    _j(33839, "Javi Rodriguez", 2, 8, 3, 70, 1_840_000),
    _j(MARC, "Marc Santos", 2, 7, 3, 90, 690_000),
    _j(29661, "Olasagasti", 3, 7, 4, 90, 3_290_000),
    _j(12403, "Ivan Martin", 3, 8, 3, 80, 2_230_000),
    _j(DANI, "Dani Lorenzo", 3, 10, 3, 40, 1_420_000),
    _j(RAMON, "Ramon Enriquez", 3, 10, 1, 40, 490_000),
    _j(35678, "Roberto Fernandez", 4, 10, 5, 90, 7_130_000),
    _j(30510, "Abde Rebbach", 4, 9, 3, 80, 1_240_000, status="warned"),
    _j(YAMAL, "Yamal", 4, 1, 9, 0, 24_670_000, status="injured"),
    _j(BOYE, "Boye", 4, 9, 4, 0, 4_790_000, status="doubt"),
]
ONCE_ESCRITO = [SORIA, 28115, 23840, 11800, MARC, 33839, 29661, 12403, DANI, 35678, 30510]
PUBLICADOS = [33839, REMIRO, 11800, 23840, 35678, DANI, 29661, 12403, RAMON, 28115, BOYE]
OFERTAS = {REMIRO: 2_640_000, 11800: 5_206_300, 23840: 4_731_800, 35678: 7_410_800,
           DANI: 1_438_900, 29661: 3_268_900, 12403: 2_174_700, RAMON: 472_600,
           28115: 6_085_700, BOYE: 4_554_700}

ORDEN = {
    "escrita": "2026-12-09T08:30:00+01:00",
    "caduca": "2026-12-21T23:59:00+01:00",
    "fichar": [{"player_id": PEPELU, "nombre": "Pepelu", "puja": PUJA}],
    "vender_si_ficha": {"jugadores": [
        {"player_id": REMIRO, "nombre": "Remiro", "suelo": 2_350_000,
         "desde": "2026-12-10T00:00:00+01:00", "si_esta": SORIA},
        {"player_id": DANI, "nombre": "Dani Lorenzo", "suelo": 1_350_000, "si_esta": PEPELU},
    ]},
    "proteger": [{"player_id": YAMAL, "nombre": "Yamal"},
                 {"player_id": MARC, "nombre": "Marc Santos"}],
    "conservar": [{"player_id": REMIRO, "nombre": "Remiro"},
                  {"player_id": BOYE, "nombre": "Boye"},
                  {"player_id": RAMON, "nombre": "Ramon Enriquez"},
                  {"player_id": DANI, "nombre": "Dani Lorenzo"}],
}


def _status(plantilla=PLANTILLA):
    roster = [{"id": p["id"], "name": p["name"], "position": p["position"],
               "team_name": f"Equipo {p['team_id']}", "price": p["price"],
               "points": p["points"], "played_home": 15, "played_away": 15,
               "starter_probability": p["starter_probability"], "status": p["status"]}
              for p in plantilla]
    liga = ESTRELLAS + [{k: v for k, v in p.items() if k != "starter_probability"}
                        for p in plantilla]
    return {"league_center": {"laliga": {"standings": TABLA}},
            "todaLaLiga": {"players": liga}, "roster": {"players": roster},
            "libro_del_escaparate": {"players": []},
            "lineup": {"players": [{"id": i} for i in ONCE_ESCRITO]}}


def _foto(saldo=SALDO, pujas=((9, PEPELU, PUJA),), ofertas=None, plantilla=PLANTILLA,
          estado_pepelu="warned"):
    """La foto de Biwenger: nuestras pujas [(offer_id, player_id, importe)]
    y las ofertas del Computer {player_id: importe}."""
    ofertas = OFERTAS if ofertas is None else ofertas
    ids = {p["id"] for p in plantilla}
    catalogo = {str(p["id"]): {"status": p["status"]} for p in plantilla}
    catalogo[str(PEPELU)] = {"status": estado_pepelu}
    return {
        "league": {"user": {"id": YO}},
        "market": {
            "status": {"balance": saldo, "maximumBid": 19_460_949},
            "sales": ([{"player": {"id": PEPELU}, "user": None, "price": 4_030_000}]
                      + [{"player": {"id": p}, "user": {"id": YO}, "price": 1}
                         for p in PUBLICADOS if p in ids]),
            "offers": (
                [{"id": o, "status": "waiting", "amount": a, "requestedPlayers": [{"id": p}],
                  "from": {"id": YO}} for o, p, a in pujas]
                + [{"id": 1000 + p, "status": "waiting", "amount": a,
                    "requestedPlayers": [{"id": p}], "from": None}
                   for p, a in ofertas.items() if p in ids]),
        },
        "my_team": [{"id": p["id"], "price": p["price"]} for p in plantilla],
        "catalog": {"data": {"players": catalogo}},
    }


class _Escritor:
    llamadas: list = []

    def _ok(self, *a, **k):
        type(self).llamadas.append(k)
        return {"sent": True, "success": True, "http_status": 200}

    accept_offer = list_player_for_sale = cancel_bid = place_bid = _ok


def _el_cierre(carpeta, orden=ORDEN, ahora=AHORA, foto=None, v10=None, plantilla=PLANTILLA):
    ruta = Path(carpeta) / "la_orden.json"
    ruta.write_text(json.dumps(orden))
    _Escritor.llamadas = []
    return cierre.correr(
        status=_status(plantilla), snapshot=foto if foto is not None else _foto(),
        v10=v10 or {}, libros={"ronda": {}, "chollos": {}, "mejora": {}},
        calendario=CAL, orden_ruta=ruta, escritor_factory=_Escritor, ahora=ahora,
        plan_ruta=Path(carpeta) / "el_cierre.json")


def _aceptadas(r):
    return sorted(a["player_id"] for a in r["acciones"]
                  if a.get("accion") == "ACEPTAR_OFERTA_DEL_COMPUTER")


# ------------------------------------------------------------------
# 1. NACE APAGADO, UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml():
    assert M.ENV == ENV
    with _Entorno():
        assert M.activa() is False
        assert M.para_la_ronda({"hechas": [{"accion": "PUJAR"}]}) == {}
    for valor in ("", "0", "no", "off", "2", "false"):
        with _Entorno(**{ENV: valor}):
            assert M.activa() is False, valor
    for valor in ("1", "true", "si", "yes", " TRUE "):
        with _Entorno(**{ENV: valor}):
            assert M.activa() is True, valor
    from src.telemetry.el_tablon import QUE_HACE
    assert len(QUE_HACE.get(ENV) or "") > 40
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_la_caja_ve_la_orden_v1"' in verja
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: no va en el YAML"
    # Un solo sitio lo lee: el modulo (al llamarse). El tablon solo lo nombra.
    lectores = [p for p in (RAIZ / "src").rglob("*.py")
                if "test_" not in p.name and p.name != "el_tablon.py"
                and f'"{ENV}"' in p.read_text(encoding="utf-8")]
    assert lectores == [RAIZ / "src" / "actions" / "la_caja_ve_la_orden.py"], lectores


# ------------------------------------------------------------------
# 2. EL CIERRE: LA ORDEN DE PEPELU DEL 09/12
# ------------------------------------------------------------------

def test_apagado_el_cierre_de_siempre_vende_a_boye():
    with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1"}), tempfile.TemporaryDirectory() as d:
        r = _el_cierre(d)
        decision = r["decision"]
        assert decision["caja"] == SALDO - PUJA == -2_671_451, decision["caja"]
        assert decision["motivo"] == "EN_ROJO_SE_VENDE", decision["motivo"]
        assert _aceptadas(r) == [BOYE], r["acciones"]
        assert "la_caja_ve_la_orden" not in r
        plan = json.loads((Path(d) / "el_cierre.json").read_text())
        assert "la_caja_ve_la_orden" not in plan, plan
        assert any(k.get("offer_id") == 1000 + BOYE for k in _Escritor.llamadas)


def test_puesto_las_ventas_de_la_orden_pagan_a_pepelu():
    with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1", ENV: "1"}), \
            tempfile.TemporaryDirectory() as d:
        r = _el_cierre(d)
        decision = r["decision"]
        bloque = r["la_caja_ve_la_orden"]
        # Remiro (2.640.000, ya se vende: su `desde` llega a las 00:00, antes
        # de que caduque su oferta) y Dani Lorenzo (1.438.900, en la vuelta
        # de las 07:15 tras el reset que resuelve la puja).
        assert bloque["credito"] == {PEPELU: 4_078_900}, bloque
        assert {(v["player_id"], v["como"]) for v in bloque["ventas"]} == {
            (REMIRO, "YA_SE_VENDE"), (DANI, "SU_RELEVO")}, bloque["ventas"]
        assert decision["caja"] == SALDO - PUJA + 4_078_900 == 1_407_449, decision["caja"]
        assert decision["motivo"] == "EN_POSITIVO", decision["motivo"]
        assert _aceptadas(r) == [] and not [k for k in _Escritor.llamadas
                                            if "offer_id" in k], r["acciones"]
        plan = json.loads((Path(d) / "el_cierre.json").read_text())
        assert plan["la_caja_ve_la_orden"]["credito"] == {str(PEPELU): 4_078_900}, plan
        assert plan["caja"] == 1_407_449
        assert any("LA CAJA VE LA ORDEN" in linea for linea in cierre.el_parte(r))


def test_puesto_tambien_con_la_puja_de_esta_vuelta_y_con_remiro_cobrado():
    with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1", ENV: "1"}), \
            tempfile.TemporaryDirectory() as d:
        # La orden puso la puja en ESTA vuelta: la foto es de antes.
        v10 = {"timestamp": AHORA.isoformat(), "orden_del_gestor": {"hechas": [
            {"accion": "PUJAR", "player_id": PEPELU, "importe": PUJA, "exito": True}]}}
        r = _el_cierre(d, foto=_foto(pujas=()), v10=v10)
        assert r["la_caja_ve_la_orden"]["credito"] == {PEPELU: 4_078_900}, r
        assert r["decision"]["caja"] == 1_407_449 and _aceptadas(r) == [], r["decision"]
        # Jueves 00:07: Remiro cobrado (en el saldo, fuera de la plantilla).
        # Solo queda Dani: 1.438.900 y la caja en positivo.
        sin_remiro = [p for p in PLANTILLA if p["id"] != REMIRO]
        r = _el_cierre(d, ahora=JUEVES, plantilla=sin_remiro,
                       foto=_foto(saldo=SALDO + 2_640_000, plantilla=sin_remiro))
        assert r["la_caja_ve_la_orden"]["credito"] == {PEPELU: 1_438_900}, r
        assert r["decision"]["caja"] == SALDO + 2_640_000 - PUJA + 1_438_900, r["decision"]
        assert _aceptadas(r) == [], r["acciones"]
    with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1"}), tempfile.TemporaryDirectory() as d:
        # Apagado, el jueves aun vendia a Boye por 31.451.
        r = _el_cierre(d, ahora=JUEVES, plantilla=sin_remiro,
                       foto=_foto(saldo=SALDO + 2_640_000, plantilla=sin_remiro))
        assert r["decision"]["caja"] == -31_451 and _aceptadas(r) == [BOYE], r["decision"]


def test_sin_credito_el_cierre_sigue_vendiendo():
    with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1", ENV: "1"}), \
            tempfile.TemporaryDirectory() as d:
        # Ofertas bajo el suelo: nada cuenta y vende a Boye, como siempre.
        bajas = {**OFERTAS, REMIRO: 2_300_000, DANI: 1_300_000}
        r = _el_cierre(d, foto=_foto(ofertas=bajas))
        assert r["la_caja_ve_la_orden"]["credito"] == {}, r["la_caja_ve_la_orden"]
        assert r["decision"]["caja"] == -2_671_451 and _aceptadas(r) == [BOYE], r["decision"]
        # Pepelu en duda: la orden no cobraria a Dani; Remiro si cuenta.
        r = _el_cierre(d, foto=_foto(estado_pepelu="doubt"))
        assert r["la_caja_ve_la_orden"]["credito"] == {PEPELU: 2_640_000}, r
        assert r["decision"]["caja"] == -31_451, r["decision"]
    # En modo seguro el escritor frena las ventas de la orden: sin credito
    # (las vende el cierre, que las tiene como candidatas).
    with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1", ENV: "1", ENV_MODO_SEGURO: "1"}), \
            tempfile.TemporaryDirectory() as d:
        r = _el_cierre(d)
        assert "la_caja_ve_la_orden" not in r and r["decision"]["caja"] == -2_671_451, r
    # La orden apagada o caducada: ni credito ni clave.
    with _Entorno(**{ENV_CIERRE: "1", ENV: "1"}), tempfile.TemporaryDirectory() as d:
        r = _el_cierre(d)
        assert "la_caja_ve_la_orden" not in r and r["decision"]["caja"] == -2_671_451, r
    with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1", ENV: "1"}), \
            tempfile.TemporaryDirectory() as d:
        r = _el_cierre(d, orden={**ORDEN, "caduca": "2026-12-09T08:00:00+01:00"})
        assert "la_caja_ve_la_orden" not in r and r["decision"]["caja"] == -2_671_451, r


def test_lo_que_aun_no_se_ha_cobrado_no_vale_para_adoptar():
    # La adopcion no tiene vuelta atras: pide la caja en >= 0 YA cobrada.
    # Olasagasti como si fuera de la ronda, en el once y en el escrito.
    from src.analysis.el_calendario_de_puntos import contexto

    ids = {p["id"] for p in PLANTILLA}
    base = dict(plantilla=cierre.las_fichas(_status(), ids), ctx=contexto(
        _status(), CAL, AHORA, cierre.RONDAS_A_MIRAR), horas=45.9, saldo=SALDO,
        pujas={PEPELU: {"offer_id": 9, "amount": PUJA - 4_078_900}},
        intocables={"yamal"}, protegidos={YAMAL, MARC, PEPELU}, no_vender={REMIRO, DANI},
        se_van={REMIRO}, once_escrito=set(ONCE_ESCRITO), inventario={29661})
    d = cierre.decidir(**base)
    assert d["caja"] == 1_407_449 and d["adoptar"] == [29661], d["adoptar"]
    d = cierre.decidir(**base, sin_cobrar=4_078_900)
    assert d["caja"] == 1_407_449 and d["motivo"] == "EN_POSITIVO", d["motivo"]
    assert d["adoptar"] == [] and d["no_adoptados"][0]["player_id"] == 29661, d
    assert "-2671451" in d["no_adoptados"][0]["motivo"], d["no_adoptados"]
    # De punta a punta: el cierre le pasa a `decidir` lo restado.
    with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1", ENV: "1"}), \
            tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "la_orden.json"
        ruta.write_text(json.dumps(ORDEN))
        r = cierre.correr(
            status=_status(), snapshot=_foto(), v10={},
            libros={"ronda": {"29661": 3_000_000}, "chollos": {}, "mejora": {}},
            calendario=CAL, orden_ruta=ruta, escritor_factory=_Escritor, ahora=AHORA,
            plan_ruta=Path(d) / "el_cierre.json")
        assert r["la_caja_ve_la_orden"]["restado"] == {PEPELU: 4_078_900}, r
        assert r["decision"]["adoptar"] == [] and r["adoptados"] == [], r["decision"]
        assert [a["player_id"] for a in r["decision"]["no_adoptados"]] == [29661]


# ------------------------------------------------------------------
# 3. EL CREDITO, PIEZA A PIEZA
# ------------------------------------------------------------------

def _credito(orden=ORDEN, pujas=None, plantilla=None, ofertas=None, estados=None,
             ahora=AHORA, horas=None, **k):
    pujas = {PEPELU: {"offer_id": 9, "amount": PUJA}} if pujas is None else pujas
    plantilla = {p["id"] for p in PLANTILLA} if plantilla is None else plantilla
    ofertas = ({p: {"offer_id": 1, "amount": a} for p, a in OFERTAS.items()}
               if ofertas is None else ofertas)
    estados = ({**{p["id"]: p["status"] for p in PLANTILLA}, PEPELU: "warned"}
               if estados is None else estados)
    horas = (INICIO - ahora).total_seconds() / 3600 if horas is None else horas
    return M.el_credito(orden, pujas, plantilla, ofertas, estados, ahora, horas, **k)


def _con(jugadores, general=None, fichar=None):
    venta = {"jugadores": jugadores}
    if general is not None:
        venta["si_esta"] = general
    return {**ORDEN, "vender_si_ficha": venta, "fichar": fichar or ORDEN["fichar"]}


def test_lo_que_no_cuenta():
    base = _credito()
    assert base["credito"] == {PEPELU: 4_078_900} and base["fuera"] == [], base
    remiro, dani = ORDEN["vender_si_ficha"]["jugadores"]
    # El ultimo recurso no se cuenta (solo se vende en rojo).
    c = _credito(_con([{**remiro, "si_saldo_negativo": True}, dani]))
    assert c["credito"] == {PEPELU: 1_438_900}, c
    # Una puja por encima de lo escrito (subida a mano): sin credito.
    assert _credito(pujas={PEPELU: {"amount": PUJA + 1}})["credito"] == {}
    # Sin puja viva por el fichaje: nada que pagar.
    assert _credito(pujas={})["credito"] == {}
    # Ya es nuestro (ganado): la puja no esta viva; la caja manda.
    assert _credito(plantilla={p["id"] for p in PLANTILLA} | {PEPELU})["credito"] == {}
    # Sin `si_esta` general, uno sin el suyo: la orden no vende a ninguno.
    c = _credito(_con([remiro, {k: v for k, v in dani.items() if k != "si_esta"}]))
    assert c["credito"] == {} and c["fuera"][0]["player_id"] is None, c
    # Con el general (Pepelu), Remiro espera tambien a Pepelu: los dos pagan.
    c = _credito(_con([remiro, dani], general=PEPELU))
    assert c["credito"] == {PEPELU: 4_078_900}, c
    assert {v["como"] for v in c["ventas"]} == {"SU_RELEVO"}, c["ventas"]
    # Un relevo que ni es nuestro ni tiene puja viva (otro fichaje): no.
    c = _credito(_con([remiro, {**dani, "si_esta": 555}]))
    assert c["credito"] == {PEPELU: 2_640_000}, c
    # David Soria (relevo de Remiro) en duda: Remiro no se cobraria.
    estados = {**{p["id"]: p["status"] for p in PLANTILLA}, PEPELU: "warned", SORIA: "doubt"}
    assert _credito(estados=estados)["credito"] == {PEPELU: 1_438_900}
    # Sin catalogo no se sabe si el relevo esta sano: nada.
    assert _credito(estados={})["credito"] == {}
    # Intocable por su nombre: nunca (la orden ni se valida, pero por si acaso).
    c = _credito(_con([{**remiro, "nombre": "Yamal"}, dani]))
    assert c["credito"] == {PEPELU: 1_438_900}, c


def test_el_reloj_de_las_ventas():
    # Las de su relevo se cobran tras el reset: con la ronda a menos de 2 h
    # del reset, no llegan.
    c = _credito(horas=(RESET + timedelta(hours=1) - AHORA).total_seconds() / 3600)
    assert DANI not in {v["player_id"] for v in c["ventas"]}, c
    # Remiro: con la oferta de hoy, la vuelta de la 01:00 (su `desde` es a
    # las 00:00 de Madrid).
    remiro = next(v for v in _credito()["ventas"] if v["player_id"] == REMIRO)
    assert remiro["cobra"] == "2026-12-10T00:00:00+00:00", remiro
    # Un `desde` despues de la zona de silencio: con la renovada, a las 07:15.
    tarde = _con([{**ORDEN["vender_si_ficha"]["jugadores"][0],
                   "desde": "2026-12-10T05:30:00+01:00"},
                  ORDEN["vender_si_ficha"]["jugadores"][1]])
    remiro = next(v for v in _credito(tarde)["ventas"] if v["player_id"] == REMIRO)
    assert remiro["cobra"] == "2026-12-10T06:15:00+00:00", remiro
    # Un `desde` despues de esa vuelta: hoy no cuenta.
    lejos = _con([{**ORDEN["vender_si_ficha"]["jugadores"][0],
                   "desde": "2026-12-11T00:00:00+01:00"},
                  ORDEN["vender_si_ficha"]["jugadores"][1]])
    assert _credito(lejos)["credito"] == {PEPELU: 1_438_900}
    # `cuando_se_cobra`, a pelo.
    assert M.cuando_se_cobra(ahora=AHORA, reset=RESET, inicio=INICIO) == AHORA + M.VUELTA
    assert M.cuando_se_cobra(ahora=AHORA, reset=RESET, inicio=INICIO,
                             tras_el_reset=True) == RESET + M.VUELTA_DEL_RESET
    assert M.cuando_se_cobra(ahora=AHORA, reset=RESET,
                             inicio=RESET + timedelta(minutes=90), tras_el_reset=True) is None
    # La ronda antes del reset: con la oferta de hoy, si da tiempo a una vuelta.
    assert M.cuando_se_cobra(ahora=AHORA, reset=RESET,
                             inicio=AHORA + timedelta(minutes=30)) is None
    assert M.cuando_se_cobra(ahora=AHORA, reset=RESET,
                             inicio=AHORA + timedelta(hours=3)) == AHORA + M.VUELTA


def test_varios_fichajes_cada_venta_una_vez_y_nunca_mas_que_la_puja():
    otro = 777
    fichar = [{"player_id": PEPELU, "nombre": "Pepelu", "puja": PUJA},
              {"player_id": otro, "nombre": "Otro", "puja": 3_000_000}]
    remiro, dani = ORDEN["vender_si_ficha"]["jugadores"]
    orden = _con([remiro, dani], fichar=fichar)
    pujas = {PEPELU: {"amount": PUJA}, otro: {"amount": 3_000_000}}
    estados = {**{p["id"]: p["status"] for p in PLANTILLA}, PEPELU: "warned", otro: "ok"}
    # Con lo de hoy (4.078.900 < la puja de Pepelu), todo para Pepelu.
    c = _credito(orden, pujas=pujas, estados=estados)
    assert c["credito"] == {PEPELU: 4_078_900}, c
    # Con Remiro a 5 M: Dani es de Pepelu; Remiro (ya se vende) completa a
    # Pepelu y lo que sobra va al siguiente, sin pasar de su puja.
    ofertas = {p: {"amount": a} for p, a in {**OFERTAS, REMIRO: 5_000_000}.items()}
    c = _credito(orden, pujas=pujas, estados=estados, ofertas=ofertas)
    assert c["credito"] == {PEPELU: PUJA, otro: 1_438_900 + 5_000_000 - PUJA}, c
    assert sum(c["credito"].values()) == 1_438_900 + 5_000_000
    remiro_fila = next(v for v in c["ventas"] if v["player_id"] == REMIRO)
    assert remiro_fila["para"] == [PEPELU, otro], remiro_fila
    # Nunca mas que la puja: una oferta enorme no deja credito de sobra.
    grandes = {p: {"amount": a} for p, a in OFERTAS.items()}
    grandes[DANI] = {"amount": 9_000_000}
    assert _credito(ofertas=grandes)["credito"] == {PEPELU: PUJA}
    # Con `la_pagan_sus_ventas` ya restado (1.000.000), el mayor de los dos.
    vivas = {PEPELU: {"amount": PUJA - 1_000_000}}
    restado = M.descontar(vivas, {PEPELU: 4_078_900}, {PEPELU: 1_000_000})
    assert restado == {PEPELU: 3_078_900} and vivas[PEPELU]["amount"] == PUJA - 4_078_900
    vivas = {PEPELU: {"amount": PUJA - 4_500_000}}
    assert M.descontar(vivas, {PEPELU: 4_078_900}, {PEPELU: 4_500_000}) == {}
    assert vivas[PEPELU]["amount"] == PUJA - 4_500_000


# ------------------------------------------------------------------
# 3b. LO QUE LA ORDEN YA PUDO COBRAR, PROTEGER Y LA CADUCIDAD
# ------------------------------------------------------------------

# Remiro con su `desde` ya pasado (mie 20:00 de Madrid): la orden pudo
# cobrarlo en esta vuelta, en v10, antes que el cierre.
REMIRO_YA = {**ORDEN["vender_si_ficha"]["jugadores"][0], "desde": "2026-12-09T20:00:00+01:00"}
PASADO = _con([REMIRO_YA, ORDEN["vender_si_ficha"]["jugadores"][1]])


def _aceptar_remiro(**como):
    return {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": REMIRO, "nombre": "Remiro",
            "offer_id": 1000 + REMIRO, "importe": 2_640_000, "suelo": 2_350_000, **como}


def _motivos(c, pid):
    return [v["motivo"] for v in c["fuera"] if v["player_id"] == pid]


def test_la_venta_que_la_orden_ya_pudo_hacer_no_cuenta():
    hora = AHORA - timedelta(minutes=5)          # el estado de v10 de esta vuelta
    # Sin saber que hizo la orden: no cuenta (solo Dani, por su relevo).
    for vuelta in (None, {}, {"hechas": [], "hora": hora}):
        c = _credito(PASADO, de_esta_vuelta=vuelta)
        assert c["credito"] == {PEPELU: 1_438_900}, (vuelta, c)
        assert any("ya pudo cobrarlo" in m for m in _motivos(c, REMIRO)), c["fuera"]
    # Fallida, frenada por el escritor o reventada: tampoco. Cada hora igual:
    # el cierre ya no espera a la ultima vuelta para cubrirla.
    for como in ({"enviada": True, "exito": False, "http_status": 500},
                 {"enviada": False, "exito": False, "blocked": "PROTEGIDO"},
                 {"enviada": False, "error": "ReadTimeout: Timeout"}):
        c = _credito(PASADO, de_esta_vuelta={"hechas": [_aceptar_remiro(**como)], "hora": hora})
        assert c["credito"] == {PEPELU: 1_438_900}, (como, c)
    # Mandada sin saber si entro: quiza ya esta cobrada; cuenta.
    c = _credito(PASADO, de_esta_vuelta={
        "hechas": [_aceptar_remiro(enviada=True, exito=None)], "hora": hora})
    assert c["credito"] == {PEPELU: 4_078_900}, c
    # Sin `desde`, igual que pasado.
    sin_desde = _con([{k: v for k, v in REMIRO_YA.items() if k != "desde"},
                      ORDEN["vender_si_ficha"]["jugadores"][1]])
    assert _credito(sin_desde, de_esta_vuelta={"hechas": [], "hora": hora})["credito"] == {
        PEPELU: 1_438_900}
    # Un `desde` que llega DESPUES de que corriera la orden (entre v10 y el
    # cierre): la orden no lo vio; lo cobra la vuelta siguiente y cuenta.
    justo = _con([{**REMIRO_YA, "desde": (AHORA - timedelta(minutes=2)).isoformat()},
                  ORDEN["vender_si_ficha"]["jugadores"][1]])
    c = _credito(justo, de_esta_vuelta={"hechas": [], "hora": hora})
    assert c["credito"] == {PEPELU: 4_078_900}, c
    remiro = next(v for v in c["ventas"] if v["player_id"] == REMIRO)
    assert remiro["cobra"] == (AHORA + M.VUELTA).isoformat(), remiro
    # Sin la hora de v10, la del cierre: ese `desde` ya paso y no cuenta.
    assert _credito(justo, de_esta_vuelta={"hechas": []})["credito"] == {PEPELU: 1_438_900}
    # La orden de Pepelu (el `desde` de Remiro aun no ha llegado): como antes.
    assert _credito(de_esta_vuelta=None)["credito"] == {PEPELU: 4_078_900}
    # Lo que lee el cierre del estado de v10 de esta vuelta.
    v10 = {"timestamp": "2026-12-09T22:02:00Z",
           "orden_del_gestor": {"hechas": [_aceptar_remiro(enviada=True, exito=False)]}}
    vuelta = M.la_vuelta_de_la_orden(v10)
    assert vuelta["hora"] == AHORA - timedelta(minutes=5), vuelta
    assert vuelta["hechas"] == v10["orden_del_gestor"]["hechas"], vuelta
    assert M.la_vuelta_de_la_orden({}) == {"hechas": [], "hora": None}


def test_el_cierre_cubre_la_venta_que_la_orden_no_hizo():
    # De punta a punta: la orden (en v10, 5 min antes) intento cobrar a
    # Remiro y fallo. Puesto, el cierre ya no cuenta a Remiro y vende para
    # cubrir lo que falta en ESTA vuelta, no en la ultima antes de la ronda.
    v10 = {"timestamp": (AHORA - timedelta(minutes=5)).isoformat(), "orden_del_gestor": {
        "hechas": [_aceptar_remiro(enviada=True, exito=False, http_status=500)]}}
    with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1", ENV: "1"}), \
            tempfile.TemporaryDirectory() as d:
        r = _el_cierre(d, orden=PASADO, v10=copy.deepcopy(v10))
        bloque = r["la_caja_ve_la_orden"]
        assert bloque["credito"] == {PEPELU: 1_438_900}, bloque
        assert any("ya pudo cobrarlo" in m for m in _motivos(bloque, REMIRO)), bloque
        assert r["decision"]["caja"] == SALDO - PUJA + 1_438_900, r["decision"]
        assert _aceptadas(r) == [BOYE], r["acciones"]
        # Si la mando sin saber si entro, cuenta (como con su `desde` por llegar).
        v10["orden_del_gestor"]["hechas"] = [_aceptar_remiro(enviada=True, exito=None)]
        r = _el_cierre(d, orden=PASADO, v10=copy.deepcopy(v10))
        assert r["la_caja_ve_la_orden"]["credito"] == {PEPELU: 4_078_900}, r
        assert r["decision"]["caja"] == 1_407_449 and _aceptadas(r) == [], r["decision"]


def test_proteger_y_la_orden_caducada_al_cobrar():
    # Remiro en `proteger` (como el parche del 09/12): con LA ORDEN EN EL
    # ESCRITOR no se acepta ninguna oferta por el. No cuenta.
    protegida = {**ORDEN, "proteger": ORDEN["proteger"] + [{"player_id": REMIRO,
                                                             "nombre": "Remiro"}]}
    c = _credito(protegida)
    assert c["credito"] == {PEPELU: 1_438_900}, c
    assert any("proteger" in m for m in _motivos(c, REMIRO)), c["fuera"]
    # La orden caduca el jue a las 05:00: Dani (se cobraria a las 07:15) no
    # cuenta; Remiro (la vuelta de la 01:00) si.
    c = _credito({**ORDEN, "caduca": "2026-12-10T05:00:00+01:00"})
    assert c["credito"] == {PEPELU: 2_640_000}, c
    assert any("caduca" in m for m in _motivos(c, DANI)), c["fuera"]
    # Caduca a las 23:30 del miercoles: ni Remiro.
    assert _credito({**ORDEN, "caduca": "2026-12-09T23:30:00+01:00"})["credito"] == {}
    # `para_el_cierre` le pasa a `el_credito` lo de esta vuelta.
    hora = AHORA - timedelta(minutes=5)
    with _Entorno(**{ENV: "1", ENV_ORDEN: "1"}):
        args = (PASADO, {PEPELU: {"offer_id": 9, "amount": PUJA}}, {p["id"] for p in PLANTILLA},
                {p: {"amount": a} for p, a in OFERTAS.items()},
                {**{p["id"]: p["status"] for p in PLANTILLA}, PEPELU: "warned"},
                AHORA, (INICIO - AHORA).total_seconds() / 3600)
        assert M.para_el_cierre(*args)["credito"] == {PEPELU: 1_438_900}
        assert M.para_el_cierre(*args, de_esta_vuelta={
            "hechas": [_aceptar_remiro(enviada=True, exito=None)], "hora": hora,
        })["credito"] == {PEPELU: 4_078_900}


# ------------------------------------------------------------------
# 3c. LA REVISION DE LOS ARREGLOS (12/12): DOS VUELTAS Y LA HORA DE LA ORDEN
# ------------------------------------------------------------------

def test_un_desde_justo_antes_de_la_ronda_pide_dos_vueltas():
    # La J16 empieza el vie 11/12 a las 21:00 de Madrid (INICIO) y la puja
    # por Pepelu sigue viva (un aplazado o una puja a mano). El reset de
    # despues es el sab a las 07:00: con la oferta de hoy o nada.
    reset = datetime(2026, 12, 12, 6, 0, tzinfo=timezone.utc)
    viernes = datetime(2026, 12, 11, 16, 7, tzinfo=timezone.utc)       # vie 17:07 Madrid
    # Un `desde` a las 20:00: solo quedaria la vuelta de las 20:07. Antes,
    # credito; si esa vuelta se perdia, la ronda empezaba sin cubrir.
    assert M.cuando_se_cobra(ahora=viernes, reset=reset, inicio=INICIO,
                             desde=INICIO - timedelta(hours=1)) is None
    assert M.cuando_se_cobra(ahora=viernes, reset=reset, inicio=INICIO,
                             desde=INICIO - timedelta(minutes=119)) is None
    assert M.VUELTAS_ANTES_DE_LA_RONDA == 2
    # A las 19:00: la de las 19:07 la cobra y la de las 20:07 es la de
    # repuesto. Se cobra en la primera.
    holgado = INICIO - timedelta(hours=2)
    assert M.cuando_se_cobra(ahora=viernes, reset=reset, inicio=INICIO,
                             desde=holgado) == holgado + M.VUELTA
    # Sin `desde`, lo mismo con `ahora`.
    assert M.cuando_se_cobra(ahora=INICIO - timedelta(minutes=90), reset=reset,
                             inicio=INICIO) is None
    assert M.cuando_se_cobra(ahora=INICIO - timedelta(hours=2), reset=reset,
                             inicio=INICIO) == INICIO - M.VUELTA

    remiro, dani = ORDEN["vender_si_ficha"]["jugadores"]
    tarde = _con([{**remiro, "desde": "2026-12-11T20:00:00+01:00"}, dani])
    # Las vueltas de las 17:07, 18:07 y 19:07 de Madrid: Remiro no cuenta
    # (y Dani tampoco: su relevo se resuelve el sab, despues de la ronda).
    for hora in (16, 17, 18):
        ahora = datetime(2026, 12, 11, hora, 7, tzinfo=timezone.utc)
        c = _credito(tarde, ahora=ahora,
                     de_esta_vuelta={"hechas": [], "hora": ahora - timedelta(minutes=5)})
        assert c["credito"] == {}, (ahora, c)
        assert any("antes de que empiece la ronda" in m for m in _motivos(c, REMIRO)), c["fuera"]
    # Con su `desde` a las 19:00, en la de las 17:07 si cuenta.
    a_tiempo = _con([{**remiro, "desde": "2026-12-11T19:00:00+01:00"}, dani])
    c = _credito(a_tiempo, ahora=viernes,
                 de_esta_vuelta={"hechas": [], "hora": viernes - timedelta(minutes=5)})
    assert c["credito"] == {PEPELU: 2_640_000}, c

    # De punta a punta (la del revisor): saldo 1.900.000, vuelta de las
    # 19:07 de Madrid. Antes, puesto, el credito de Remiro dejaba la caja
    # en +20.100 y no vendia. Ahora, puesto y quitado, vende a Boye ya.
    ahora = datetime(2026, 12, 11, 18, 7, tzinfo=timezone.utc)
    v10 = {"timestamp": (ahora - timedelta(minutes=5)).isoformat(),
           "orden_del_gestor": {"hechas": []}}
    for puesto in (None, "1"):
        with _Entorno(**{ENV_CIERRE: "1", ENV_ORDEN: "1", ENV: puesto}), \
                tempfile.TemporaryDirectory() as d:
            r = _el_cierre(d, orden=tarde, ahora=ahora, foto=_foto(saldo=1_900_000),
                           v10=copy.deepcopy(v10))
            assert r["decision"]["caja"] == 1_900_000 - PUJA, (puesto, r["decision"])
            assert _aceptadas(r) == [BOYE], (puesto, r["acciones"])
            if puesto:
                assert r["la_caja_ve_la_orden"]["credito"] == {}, r["la_caja_ve_la_orden"]
            else:
                assert "la_caja_ve_la_orden" not in r


def _el_calendario(carpeta):
    ruta = Path(carpeta) / "calendario.json"
    ruta.write_text(json.dumps(CAL))
    return ruta


def test_la_hora_de_la_orden_es_la_suya_no_la_del_final_de_v10():
    # La orden corre a las 23:58 del mie (antes del `desde` de Remiro, jue
    # 00:00); los chollos y la ronda acaban y el estado de v10 se sella a
    # las 00:01. El cierre de las 00:03 leia «ya pudo y no lo cobro», le
    # quitaba el credito y podia vender a Boye.
    corrio = datetime(2026, 12, 9, 22, 58, tzinfo=timezone.utc)
    sello = datetime(2026, 12, 9, 23, 1, tzinfo=timezone.utc)
    al_cierre = datetime(2026, 12, 9, 23, 3, tzinfo=timezone.utc)
    v10 = {"timestamp": sello.isoformat(),
           "orden_del_gestor": {"corrio": corrio.isoformat(), "hechas": []}}
    vuelta = M.la_vuelta_de_la_orden(v10)
    assert vuelta == {"hechas": [], "hora": corrio}, vuelta
    c = _credito(ahora=al_cierre, de_esta_vuelta=vuelta)
    assert c["credito"] == {PEPELU: 4_078_900}, c
    # Sin `corrio` (una orden de antes), la hora de v10, como siempre.
    sin = M.la_vuelta_de_la_orden({**v10, "orden_del_gestor": {"hechas": []}})
    assert sin["hora"] == sello, sin
    assert _credito(ahora=al_cierre, de_esta_vuelta=sin)["credito"] == {PEPELU: 1_438_900}
    # Con basura en `corrio`, tambien la de v10.
    for basura in ("x", 5, None, ""):
        raro = M.la_vuelta_de_la_orden({**v10, "orden_del_gestor": {"corrio": basura}})
        assert raro["hora"] == sello, (basura, raro)

    # La orden apunta `corrio` solo con el interruptor puesto; quitado, su
    # salida de siempre, sin la clave. El resto, igual.
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "la_orden.json"
        ruta.write_text(json.dumps(ORDEN))
        calendario = _el_calendario(d)
        salidas = {}
        for puesto in (None, "1"):
            with _Entorno(**{ENV_ORDEN: "1", ENV: puesto}):
                salidas[puesto] = orden_mod.correr(
                    {"snapshot": _foto()}, escritor_factory=_Escritor, ruta=ruta,
                    ahora=corrio, calendario=calendario)
    assert "corrio" not in salidas[None], salidas[None]
    assert salidas["1"]["corrio"] == corrio.isoformat(), salidas["1"]
    assert {k: v for k, v in salidas["1"].items() if k != "corrio"} == salidas[None]
    # Y el cierre la lee del estado de v10.
    assert M.la_vuelta_de_la_orden({"timestamp": sello.isoformat(),
                                    "orden_del_gestor": salidas["1"]})["hora"] == corrio


# ------------------------------------------------------------------
# 4. LA RONDA
# ------------------------------------------------------------------

OTRO = 32363            # sube, esta bien y juega: la ronda puja por el


def _ficha(precio, sube, estado="ok"):
    return {"price": precio, "priceIncrement": sube, "status": estado,
            "points": 60, "playedHome": 7, "playedAway": 7}


HECHAS_DE_LA_ORDEN = [
    {"accion": "PUJAR", "player_id": PEPELU, "importe": PUJA, "exito": True, "enviada": True},
    {"accion": "CANCELAR_PUJA", "player_id": 32000, "offer_id": 5, "exito": True},
]


def test_las_pujas_de_la_vuelta():
    foto = {32000: {"offer_id": 5, "amount": 700_000}, 1: {"offer_id": 6, "amount": 1}}
    pujas, visto = M.las_pujas_de_la_vuelta(foto, HECHAS_DE_LA_ORDEN)
    assert pujas == {1: {"offer_id": 6, "amount": 1},
                     PEPELU: {"offer_id": None, "amount": PUJA}}, pujas
    assert visto == {"pujas": {PEPELU: PUJA}, "canceladas": [32000]}, visto
    assert 32000 in foto, "no toca las de la foto"
    # Fallida no cuenta; enviada sin saber si entro, si; la que revento al
    # mandarse (un timeout despues de que Biwenger la tomara), tambien, como
    # la cuenta la hucha; en ensayo (ni enviada ni error), no. Una
    # cancelacion sin exito deja la puja.
    pujas, _ = M.las_pujas_de_la_vuelta(foto, [
        {"accion": "PUJAR", "player_id": 2, "importe": 10, "exito": False, "enviada": True},
        {"accion": "PUJAR", "player_id": 3, "importe": 20, "exito": None, "enviada": True},
        {"accion": "PUJAR", "player_id": 4, "importe": 30, "exito": None, "enviada": False},
        {"accion": "PUJAR", "player_id": 6, "importe": 40, "enviada": False,
         "error": "ReadTimeout: Timeout"},
        {"accion": "CANCELAR_PUJA", "player_id": 1, "exito": None},
        {"accion": "NADA", "player_id": 5}])
    assert set(pujas) == {32000, 1, 3, 6} and pujas[3]["amount"] == 20, pujas
    assert pujas[6] == {"offer_id": None, "amount": 40}, pujas
    # Una subida sustituye a la de la foto.
    pujas, _ = M.las_pujas_de_la_vuelta({PEPELU: {"offer_id": 9, "amount": 4_359_900}},
                                       HECHAS_DE_LA_ORDEN[:1])
    assert pujas == {PEPELU: {"offer_id": None, "amount": PUJA}}, pujas


def _decidir_la_ronda(nuestras_pujas):
    return ronda.decidir(
        mercado={OTRO: 2_200_000}, fichas={OTRO: _ficha(2_200_000, 60_000)},
        nuestras_pujas=nuestras_pujas, plantilla={p["id"] for p in PLANTILLA},
        ofertas_del_computer={}, en_venta=set(), maximo_de_puja=19_460_949,
        minutos_al_reset=600, horas_jornada=45.9, libro={}, cartera=True, saldo=SALDO)


def test_la_ronda_ve_la_puja_de_la_orden():
    # Con la foto de antes de la orden: colchon 1.848.449 y puja por OTRO.
    acciones = _decidir_la_ronda({})
    assert [(a["accion"], a["player_id"]) for a in acciones] == [("PUJAR", OTRO)], acciones
    # Con lo que la orden pujo en esta vuelta: colchon -2.671.451, no puja.
    pujas, _ = M.las_pujas_de_la_vuelta({}, HECHAS_DE_LA_ORDEN)
    assert _decidir_la_ronda(pujas) == []


def _la_foto_de_la_ronda():
    s = _foto(pujas=())
    s["market"]["sales"].append({"player": {"id": OTRO}, "user": None, "price": 2_200_000})
    catalogo = s["catalog"]["data"]["players"]
    catalogo[str(OTRO)] = _ficha(2_200_000, 60_000)
    catalogo[str(PEPELU)] = _ficha(4_030_000, 0, "warned")
    return s


def _correr_la_ronda(carpeta, **k):
    """`ronda.correr` con el reloj y el calendario de la prueba."""
    ruta = Path(carpeta) / "calendario.json"
    ruta.write_text(json.dumps(CAL))
    cambios = [(ronda, "horas_a_la_jornada", lambda ahora, *a, **kk: 45.9),
               (ronda, "_puede_escribir", lambda ahora: True),
               (ronda, "CALENDARIO", ruta)]
    antes = [(m, n, getattr(m, n)) for m, n, _ in cambios]
    try:
        for m, n, v in cambios:
            setattr(m, n, v)
        _Escritor.llamadas = []
        return ronda.correr({"snapshot": _la_foto_de_la_ronda()}, 600,
                            escritor_factory=_Escritor, ahora=AHORA,
                            libro_ruta=Path(carpeta) / "la_ronda.json", **k)
    finally:
        for m, n, v in antes:
            setattr(m, n, v)


def test_la_ronda_de_punta_a_punta():
    hechas = {"de_esta_vuelta": copy.deepcopy(HECHAS_DE_LA_ORDEN)}
    # Apagado: aunque le lleguen las hechas, la foto de siempre, y puja.
    with _Entorno(**{ENV_RONDA: "1", ENV_CARTERA: "1"}), tempfile.TemporaryDirectory() as d:
        r = _correr_la_ronda(d, **hechas)
        assert [(a["accion"], a["player_id"]) for a in r["acciones"]] == [("PUJAR", OTRO)], r
        assert "la_caja_ve_la_orden" not in r
        assert r["cartera"]["pujas_vivas"] == 0, r["cartera"]
        assert [k.get("player_id") for k in _Escritor.llamadas] == [OTRO]
        sin = _correr_la_ronda(d)
        assert sin["acciones"] == r["acciones"] and "la_caja_ve_la_orden" not in sin
    # Puesto: ve la puja de la orden y no puja (ni escribe).
    with _Entorno(**{ENV_RONDA: "1", ENV_CARTERA: "1", ENV: "1"}), \
            tempfile.TemporaryDirectory() as d:
        r = _correr_la_ronda(d, **hechas)
        assert r["acciones"] == [] and r["motivo"] == "NADA_QUE_HACER", r
        assert r["la_caja_ve_la_orden"] == {"activa": True, "pujas": {str(PEPELU): PUJA},
                                            "canceladas": [32000]}, r
        # La cartera dice las pujas con las que conto (la de la orden).
        assert r["cartera"]["pujas_vivas"] == 1, r["cartera"]
        assert _Escritor.llamadas == []
        # Sin hechas (otra llamada, la de siempre): la foto.
        r = _correr_la_ronda(d)
        assert [(a["accion"], a["player_id"]) for a in r["acciones"]] == [("PUJAR", OTRO)], r
        assert "la_caja_ve_la_orden" not in r


# ------------------------------------------------------------------
# 5. LA VUELTA DE V10
# ------------------------------------------------------------------

def _la_vuelta_de_v10():
    """`run_full_autonomous_cycle` con todo cambiado: la orden puja por
    Pepelu; devuelve lo que recibio la ronda (los argumentos con nombre)."""
    import src.actions.la_racha as racha
    import src.actions.la_revision_de_pujas as revision
    import src.actions.los_chollos as chollos
    import src.v10_full_autonomous_live as ciclo

    recibido = {}

    def _paso(nombre, hechas):
        def correr(cycle, *a, **k):
            if nombre == "ronda":
                recibido.update(copy.deepcopy(k))
            return {"motivo": "CAMBIADO", "acciones": [], "hechas": copy.deepcopy(hechas),
                    "retiradas": [], "avisos": []}
        return correr

    with tempfile.TemporaryDirectory() as d:
        cambios = [
            (ciclo, "run_cycle", lambda **k: {"snapshot": _foto(pujas=())}),
            (ciclo, "_estado_publicado", lambda c: {"market_clock": {"seconds_to_reset": 7200}}),
            (ciclo, "_pujar_en_el_reset", lambda c: {"sent": []}),
            (ciclo, "_renovar_en_la_ventana", lambda c: {"available": False}),
            (ciclo, "build_controlled_run", lambda **k: {"writes_biwenger": False,
                                                         "status": "PRUEBA"}),
            (ciclo, "print_controlled_buy", lambda *a, **k: None),
            (ciclo, "_verify_v10_write", lambda a: {"attempted": False}),
            (ciclo, "_publicar_peticiones", lambda: None),
            (ciclo, "sync_position_manager", lambda **k: {"board": {}}),
            (ciclo, "print_position_manager", lambda *a, **k: None),
            (ciclo, "sync_counter_repricing", lambda **k: {"board": {}}),
            (ciclo, "print_counter_repricing", lambda *a, **k: None),
            (ciclo, "_temporal_block", lambda c: "PRUEBA"),
            (ciclo, "_correr_el_carril", lambda c, a, **k: {"bids": []}),
            (ciclo, "_llenar_el_escaparate", lambda c, a: {"listed": []}),
            (ciclo, "STATUS_PATH", Path(d) / "v10_full_autonomous_status.json"),
            (orden_mod, "correr", _paso("orden", HECHAS_DE_LA_ORDEN)),
            (revision, "correr", _paso("revision", [])),
            (chollos, "correr", _paso("chollos", [])),
            (ronda, "correr", _paso("ronda", [])),
            (racha, "cobrar", lambda c: {"racha": None, "motivo": "CAMBIADA"}),
        ]
        antes = [(m, n, getattr(m, n)) for m, n, _ in cambios]
        try:
            for m, n, v in cambios:
                setattr(m, n, v)
            with contextlib.redirect_stdout(io.StringIO()):
                ciclo.run_full_autonomous_cycle()
        finally:
            for m, n, v in antes:
                setattr(m, n, v)
    return recibido


def test_v10_pasa_las_hechas_de_la_orden_solo_con_el_interruptor():
    with _Entorno():
        assert _la_vuelta_de_v10() == {}, "quitado: la llamada de siempre"
    with _Entorno(**{ENV: "1"}):
        recibido = _la_vuelta_de_v10()
        assert recibido == {"de_esta_vuelta": HECHAS_DE_LA_ORDEN}, recibido


# ------------------------------------------------------------------
# 6. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    with _Entorno():
        _con_basura()
    with _Entorno(**{ENV: "1"}):
        assert M.para_el_cierre(None, None, None, None, None, None, None) is None
        assert M.para_la_ronda({"hechas": "x"}) == {"de_esta_vuelta": []}


def _con_basura():
    vacio = {"credito": {}, "ventas": [], "fuera": []}
    for basura in (None, "x", 5, [1, 2], {"a": object()}, {"fichar": "x"}):
        assert M.el_credito(basura, basura, basura, basura, basura, basura, basura) == vacio
        assert M.el_credito(basura, {PEPELU: {"amount": 1}}, set(), {}, {}, AHORA, 40) == vacio
        assert M.para_la_ronda(basura) == {}
        assert M.las_pujas_de_la_vuelta(basura, basura)[1] == {"pujas": {}, "canceladas": []}
        assert M.descontar({}, basura, basura) == {}
        assert M.la_vuelta_de_la_orden(basura) == {"hechas": [], "hora": None}
        assert M.el_credito(ORDEN, {PEPELU: {"amount": PUJA}}, {p["id"] for p in PLANTILLA},
                            {}, {}, AHORA, 40, de_esta_vuelta=basura)["credito"] == {}
        assert isinstance(M.el_parte(basura), list)
        assert M.cuando_se_cobra(ahora=basura, reset=basura, inicio=basura) is None
    assert _credito(ahora="x", horas=40)["credito"] == {}
    assert _credito(horas="x")["credito"] == {}
    rara = {**ORDEN, "vender_si_ficha": {"si_esta": SORIA, "jugadores": [
        None, 5, {"player_id": "x"}, {**ORDEN["vender_si_ficha"]["jugadores"][0],
                                      "desde": "no es una fecha"}]}}
    c = _credito(rara)
    assert c["credito"] == {} and c["fuera"][0]["motivo"] == "su desde no se puede leer", c


TESTS = [
    test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml,
    test_apagado_el_cierre_de_siempre_vende_a_boye,
    test_puesto_las_ventas_de_la_orden_pagan_a_pepelu,
    test_puesto_tambien_con_la_puja_de_esta_vuelta_y_con_remiro_cobrado,
    test_sin_credito_el_cierre_sigue_vendiendo,
    test_lo_que_aun_no_se_ha_cobrado_no_vale_para_adoptar,
    test_lo_que_no_cuenta,
    test_el_reloj_de_las_ventas,
    test_varios_fichajes_cada_venta_una_vez_y_nunca_mas_que_la_puja,
    test_la_venta_que_la_orden_ya_pudo_hacer_no_cuenta,
    test_el_cierre_cubre_la_venta_que_la_orden_no_hizo,
    test_proteger_y_la_orden_caducada_al_cobrar,
    test_un_desde_justo_antes_de_la_ronda_pide_dos_vueltas,
    test_la_hora_de_la_orden_es_la_suya_no_la_del_final_de_v10,
    test_las_pujas_de_la_vuelta,
    test_la_ronda_ve_la_puja_de_la_orden,
    test_la_ronda_de_punta_a_punta,
    test_v10_pasa_las_hechas_de_la_orden_solo_con_el_interruptor,
    test_con_basura_no_lanza,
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
        except Exception as error:                  # noqa: BLE001
            fallos += 1
            print(f"FALLA {test.__name__}: {type(error).__name__}: {error}")
    print("=" * 60)
    print(f"{len(TESTS) - fallos}/{len(TESTS)} en verde")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
