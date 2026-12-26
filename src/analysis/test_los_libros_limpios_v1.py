"""
LOS LIBROS LIMPIOS (26/12/2026, V6). Guardias de
`src/intelligence/los_libros_limpios.py`, cableado en
`bid_outcome_ledger` (`sync_bid_outcomes`, `reconcile`, `summary`) y en
`position_ledger_v105.sync_position_ledger_snapshot`.

QUE SE COMPRUEBA

    1. Nace apagado, se lee al llamarse, nunca lanza, tiene frase en el
       tablon, esta en la verja, NO en el YAML, y un solo modulo lo lee.
    2. APAGADO, LO DE SIEMPRE: Ruibal retirada sale PERDIDA por 180.100
       como hoy, el importe de la oferta viva no se mira, el resumen no
       trae ni una clave nueva, y Cabrera vendida sigue
       `OPEN_POSITION_MISSING_REVIEW` sin que se lea el tablon.
    3. PUESTO, EL LIBRO DE PUJAS (importes y jugadores de verdad,
       usuarios de mentira):
         - Ruibal (el tablon del 17/12 publica a otro SIN pujas
           perdedoras): CANCELLED, sin margen, fuera de ganadas y
           perdidas; tambien la fila vieja que el libro ya daba por
           perdida.
         - Guridi: el libro tenia 969.900 y la oferta viva era de
           1.019.900: el libro guarda 1.019.900 (y lo que tenia, en
           `amount_in_book`). Si la foto no lo vio, lo pone el tablon al
           ganarse.
         - Adrian Niño: el tablon nos publica con 4.909.900: la perdida
           va contra esa puja (232.400, no 712.400).
         - Dos publicadas que nos superan y no salimos: perdida, salvo
           que la foto la viera retirada. Sin operacion en el tablon,
           igual. La marca de la foto solo decide con el tablon ya pasado
           ese reset: con el tablon roto (`[]`) o que aun no lo publica,
           sigue perdida, y la vuelta siguiente, con el tablon, perdida
           con su margen (no cancelada para siempre).
         - Una puja a otro manager ni se cancela ni se corrige su importe
           (ni ganada ni PENDING con la oferta viva).
         - La foto no corrige el importe de una puja puesta despues de
           ella ni despues del reset. Repasar dos veces no cambia nada.
    4. PUESTO, EL LIBRO DE POSICIONES:
         - Cabrera (comprado el 19/09, vendido el 30/09, recomprado el
           23/11 y vendido el 16/12): la posicion se cierra con su venta
           (2.432.000) y el segundo viaje sale cerrado aparte (4.469.900
           -> 4.856.000); `realized` lo suma.
         - Diego Rico: se cierra con la venta, y la entrada pasa a la
           compra del tablon (580.001; el libro tenia 620.000).
         - Sin venta en el tablon, sin plantilla, sin saber quienes somos
           o sin tablon: no se toca. En la plantilla, solo con la
           recompra (y esa abre una posicion nueva con su entrada). Fuera
           de la plantilla con una recompra sin vender (la foto mas vieja
           que el tablon), tampoco: dos vueltas, y al final la recompra
           queda abierta.
         - Dos veces, lo mismo: ni viajes repetidos ni cierres dobles.
    5. LA VUELTA DE PUNTA A PUNTA (`sync_bid_outcomes` y
       `sync_position_ledger_snapshot` con libros en carpetas temporales).
    6. Con basura no lanza.

Sin red y sin `data/`: los libros y el tablon van a carpetas temporales.
Cada prueba quita TODOS los `BORDALAS_*` que no mide (doctrina 104) y pone
solo el suyo. Los sellos de las fotos llevan zona: no dependen del TZ de la
maquina que corre la verja.
"""

from __future__ import annotations

import copy
import json
import os
import sys
import tempfile

from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.intelligence import bid_outcome_ledger as libro_mod      # noqa: E402
from src.intelligence import los_libros_limpios as M             # noqa: E402
from src.analysis import position_ledger_v105 as pos_mod         # noqa: E402


ENV = "BORDALAS_LOS_LIBROS_LIMPIOS"


class _Entorno:
    """
    Dentro del `with`, NINGUN `BORDALAS_*` salvo los que se pasan con
    valor; al salir, el entorno de antes tal cual (doctrina 104).
    """

    def __init__(self, **valores):
        self.valores = {k: v for k, v in valores.items() if v is not None}

    def __enter__(self):
        self.antes = {k: v for k, v in os.environ.items()
                      if k.startswith("BORDALAS_")}
        for k in self.antes:
            os.environ.pop(k, None)
        os.environ.update(self.valores)
        return self

    def __exit__(self, *_):
        for k in [k for k in os.environ if k.startswith("BORDALAS_")]:
            os.environ.pop(k, None)
        os.environ.update(self.antes)
        return False


class _EntornoRoto(dict):
    def get(self, *_a, **_k):
        raise RuntimeError("entorno roto")


def _puesto():
    return _Entorno(**{ENV: "1"})


def _epoch(iso):
    return int(datetime.fromisoformat(iso).timestamp())


# ------------------------------------------------------------------
# LOS CASOS (jugadores e importes de verdad; usuarios de mentira)
# ------------------------------------------------------------------

YO, MANZAGOOL, POLLO, LUISMI, RIVAL = 99, 11, 13, 17, 23

RUIBAL, GURIDI, NINO, CABRERA, RICO, CASTRIN, RAMON = (
    19141, 10158, 35706, 11800, 5678, 38072, 41566)


def _puja(pid, nombre, importe, puesta, resultado="PENDING", margen=None,
          **mas):
    return {
        "player_id": pid, "player_name": nombre, "amount": importe,
        "our_value": None, "win_probability": None, "market_price": None,
        "recommended_bid": None, "intent": None,
        "target_source": mas.pop("target_source", "DESCONOCIDO"),
        "market_rate_percent_per_day": None, "market_gate": None,
        "trend_days": None, "seller_user_id": mas.pop("seller_user_id", None),
        "placed_at": puesta, "outcome": resultado,
        "resolved_at": mas.pop("resolved_at", None),
        "winning_amount": mas.pop("winning_amount", None),
        "margin": margen, "event_id": mas.pop("event_id", None), **mas,
    }


def _op(pid, ganador, pago, *pujas):
    op = {"player": pid, "to": {"id": ganador, "name": str(ganador)},
          "amount": pago}
    if pujas:
        op["bids"] = [{"user": {"id": u, "name": str(u)}, "amount": a}
                      for u, a in pujas]
    return op


def _mercado(ident, iso, *ops):
    return {"event_id": ident, "date": _epoch(iso), "type": "market",
            "content": list(ops)}


def _venta(ident, iso, pid, importe, a=None):
    op = {"player": pid, "from": {"id": YO, "name": "nosotros"},
          "amount": importe}
    if a is not None:
        op["to"] = {"id": a, "name": str(a)}
    return {"event_id": ident, "date": _epoch(iso), "type": "transfer",
            "content": [op]}


# El reset del 17/12 (07:00 de Madrid = 06:00 UTC): Manzagool se lleva a
# Ruibal por 1.610.000 y el tablon no publica ninguna puja perdedora.
RUIBAL_PUESTA = "2026-12-16T06:26:19+00:00"
EV_RUIBAL = _mercado("ev-1712", "2026-12-17T06:05:46+00:00",
                     _op(RUIBAL, MANZAGOOL, 1_610_000))

# Guridi: puesta 969.900 el 20/12; la orden la subio a 1.019.900 sin
# pasar por el libro; ganada en el reset del 21/12.
GURIDI_PUESTA = "2026-12-20T06:23:35+00:00"
EV_GURIDI = _mercado("ev-2112", "2026-12-21T06:04:10+00:00",
                     _op(GURIDI, YO, 1_019_900, (RIVAL, 1_000_000)))

# Adrian Niño (reset del 04/11): el tablon nos publica con 4.909.900.
NINO_PUESTA = "2026-11-03T06:20:38+00:00"
EV_NINO = _mercado("ev-0411", "2026-11-04T06:05:00+00:00",
                   _op(NINO, POLLO, 5_142_300, (YO, 4_909_900),
                       (LUISMI, 4_800_000)))

# Castrin (reset del 23/12): dos publicadas que nos superan, no salimos.
CASTRIN_PUESTA = "2026-12-22T06:21:21+00:00"
EV_CASTRIN = _mercado("ev-2312", "2026-12-23T06:04:25+00:00",
                      _op(CASTRIN, POLLO, 3_107_000, (LUISMI, 3_000_000),
                          (RIVAL, 2_900_000)))


def _tablon_de_pujas():
    return [EV_RUIBAL, EV_GURIDI, EV_NINO, EV_CASTRIN,
            {"event_id": "x", "date": _epoch("2026-12-17T06:05:46+00:00"),
             "type": "bettingPool", "content": [{"player": RUIBAL}]}]


def _plantilla(*pids):
    return [{"id": p, "name": str(p), "price": 1_000_000} for p in pids]


def _foto(sello, ofertas, plantilla=(1599,)):
    """Una foto con su sello (con zona) y nuestras pujas vivas."""
    return {
        "timestamp": sello,
        "league": {"user": {"id": YO}},
        "my_team": _plantilla(*plantilla),
        "market": {"offers": [
            {"id": 7000 + i, "from": {"id": YO}, "status": "waiting",
             "type": "purchase", "amount": importe,
             "requestedPlayers": [pid], "created": _epoch(creada)}
            for i, (pid, importe, creada) in enumerate(ofertas)
        ], "sales": []},
    }


# ------------------------------------------------------------------
# 1. EL INTERRUPTOR
# ------------------------------------------------------------------

def test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml():
    assert M.ENV == ENV
    with _Entorno():
        assert M.activa() is False
        assert M.despues_de_cerrar({"bids": {}}, [], YO) is None
        assert M.las_canceladas([]) is None
        assert M.al_sincronizar_las_posiciones({}, {}) is None
        assert M.antes_de_cerrar({"bids": {}}, {}, YO)["activa"] is False
    for valor in ("", "0", "no", "off", "2", "false"):
        with _Entorno(**{ENV: valor}):
            assert M.activa() is False, valor
    for valor in ("1", "true", "si", "yes", " TRUE ", "Si"):
        with _Entorno(**{ENV: valor}):
            assert M.activa() is True, valor
    # Al llamarse, no al importarse; y nunca lanza.
    with _Entorno(**{ENV: "1"}):
        assert M.activa() is True
        os.environ.pop(ENV, None)
        assert M.activa() is False
    real = os.environ
    os.environ = _EntornoRoto()
    try:
        assert M.activa() is False
    finally:
        os.environ = real
    from src.telemetry.el_tablon import QUE_HACE
    assert len(QUE_HACE.get(ENV) or "") > 40
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_los_libros_limpios_v1"' in verja
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    # AL ENCENDERLO (cabecera del modulo, paso 1), en el MISMO commit que
    # pone la linea en el YAML, esta guardia va al reves:
    #     assert f'{ENV}: "1"' in yaml, "encendido el dd/mm: va en el YAML"
    # Si no, la verja de produccion se pone roja y la vuelta no corre.
    assert ENV not in yaml, "nace apagado: no va en el YAML"
    # Un solo sitio lo lee: el modulo (al llamarse). El tablon solo lo nombra.
    lectores = [p for p in (RAIZ / "src").rglob("*.py")
                if "test_" not in p.name and p.name != "el_tablon.py"
                and f'"{ENV}"' in p.read_text(encoding="utf-8")]
    assert lectores == [RAIZ / "src" / "intelligence" / "los_libros_limpios.py"], lectores
    from scripts import los_interruptores as inv
    camino = RAIZ / "src" / "intelligence" / "los_libros_limpios.py"
    assert ENV in inv.literales(camino)
    assert inv.lectores(camino).get(ENV) == "AL_LLAMARSE", inv.lectores(camino)


# ------------------------------------------------------------------
# 2. APAGADO, LO DE SIEMPRE
# ------------------------------------------------------------------

def _libro_ruibal_pendiente():
    return {"version": "V1.0", "bids": {
        f"{RUIBAL}:{RUIBAL_PUESTA}": _puja(
            RUIBAL, "Ruibal", 1_429_900, RUIBAL_PUESTA,
            recorded_by="TABLON"),
    }}


def test_apagado_ruibal_sale_perdida_como_hoy():
    with _Entorno():
        libro = _libro_ruibal_pendiente()
        libro_mod.reconcile(_tablon_de_pujas(), YO, ledger=libro, save=False,
                            ahora="2026-12-17T06:24:18+00:00",
                            roster=_plantilla(1599))
        fila = list(libro["bids"].values())[0]
        assert fila["outcome"] == "LOST", fila
        assert fila["margin"] == 180_100, fila
        assert fila["amount"] == 1_429_900
        for clave in ("amount_in_book", "amount_source", "outcome_in_book"):
            assert clave not in fila, clave
        r = libro_mod.summary(libro)
        assert "cancelled" not in r, r
        assert (r["won"], r["lost"]) == (0, 1), r


def test_apagado_la_oferta_viva_no_se_mira_y_las_posiciones_tampoco():
    with _Entorno(), tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "pujas.json"
        tablon = Path(d) / "tablon.json"
        libro = {"version": "V1.0", "bids": {
            f"{GURIDI}:{GURIDI_PUESTA}": _puja(GURIDI, "Guridi", 969_900,
                                               GURIDI_PUESTA, recorded_by="TABLON")}}
        ruta.write_text(json.dumps(libro), encoding="utf-8")
        tablon.write_text(json.dumps([]), encoding="utf-8")
        foto = _foto("2026-12-20T10:13:00+01:00",
                     [(GURIDI, 1_019_900, "2026-12-20T09:05:00+00:00")])
        r = libro_mod.sync_bid_outcomes(YO, board_path=tablon, path=ruta,
                                        roster=_plantilla(1599), snapshot=foto)
        fila = list(json.loads(ruta.read_text(encoding="utf-8"))["bids"].values())[0]
        assert fila["amount"] == 969_900, fila
        assert "amount_in_book" not in fila
        assert "cancelled" not in r, r
        # El libro de posiciones: Cabrera sigue abierta y el resultado no
        # trae ni una clave nueva.
        pos = Path(d) / "posiciones.json"
        pos.write_text(json.dumps(_libro_de_posiciones()), encoding="utf-8")
        antes = json.loads(pos.read_text(encoding="utf-8"))
        res = pos_mod.sync_position_ledger_snapshot(
            _foto_de_posiciones(), None, ledger_path=pos, board=_tablon_de_cabrera())
        assert "los_libros_limpios" not in res, res
        despues = json.loads(pos.read_text(encoding="utf-8"))
        cab = _la(despues, CABRERA)
        assert cab["status"] == "OPEN_POSITION_MISSING_REVIEW", cab["status"]
        assert despues["realized"] == antes["realized"]
        assert len(despues["positions"]) == len(antes["positions"])


# ------------------------------------------------------------------
# 3. PUESTO, EL LIBRO DE PUJAS
# ------------------------------------------------------------------

def test_puesto_ruibal_retirada_es_cancelada():
    with _puesto():
        libro = _libro_ruibal_pendiente()
        libro_mod.reconcile(_tablon_de_pujas(), YO, ledger=libro, save=False,
                            ahora="2026-12-17T06:24:18+00:00",
                            roster=_plantilla(1599))
        fila = list(libro["bids"].values())[0]
        assert fila["outcome"] == "CANCELLED", fila
        assert fila["resolved_by"] == "RETIRADA_TABLON", fila
        assert fila["margin"] is None
        assert fila["outcome_in_book"] == "LOST"
        assert fila["winning_amount"] == 1_610_000
        # El importe era el de la oferta viva que se recogio: no cambia.
        assert fila["amount"] == 1_429_900 and "amount_in_book" not in fila
        r = libro_mod.summary(libro)
        assert r["cancelled"] == 1, r
        assert (r["won"], r["lost"], r["lost_with_margin"]) == (0, 0, 0), r
        assert r["median_lost_margin"] is None


def test_puesto_la_ruibal_que_el_libro_ya_daba_por_perdida_tambien():
    with _puesto():
        libro = {"version": "V1.0", "bids": {
            "r": _puja(RUIBAL, "Ruibal", 1_429_900, RUIBAL_PUESTA, "LOST",
                       180_100, winning_amount=1_610_000, event_id="ev-1712",
                       resolved_at="2026-12-17T06:24:18+00:00"),
            "g": _puja(GURIDI, "Guridi", 1_019_900, GURIDI_PUESTA, "WON", 0,
                       winning_amount=1_019_900, event_id="ev-2112"),
        }}
        r = M.repasar_el_libro(libro, _tablon_de_pujas(), YO)
        assert [c["player_id"] for c in r["canceladas"]] == [RUIBAL], r
        assert libro["bids"]["r"]["outcome"] == "CANCELLED"
        assert libro["bids"]["g"]["outcome"] == "WON"
        resumen = libro_mod.summary(libro)
        assert (resumen["won"], resumen["lost"], resumen["cancelled"]) == (1, 0, 1)
        # El porcentaje de acierto ya no cuenta la retirada: 1 de 1.
        assert resumen["win" + "_rate"] == 1.0, resumen


def test_puesto_el_importe_de_la_oferta_viva():
    with _puesto():
        libro = {"version": "V1.0", "bids": {
            "g": _puja(GURIDI, "Guridi", 969_900, GURIDI_PUESTA)}}
        foto = _foto("2026-12-20T10:13:00+01:00",
                     [(GURIDI, 1_019_900, "2026-12-20T09:05:00+00:00")])
        r = M.el_importe_de_la_oferta_viva(libro, foto, YO)
        assert r["available"] is True
        fila = libro["bids"]["g"]
        assert fila["amount"] == 1_019_900, fila
        assert fila["amount_in_book"] == 969_900
        assert fila["amount_source"] == "OFERTA_VIVA"
        assert r["corregidas"] == [{"player_id": GURIDI, "name": "Guridi",
                                    "antes": 969_900, "ahora": 1_019_900}]
        # Otra vuelta con otro importe: `amount_in_book` guarda el primero.
        foto2 = _foto("2026-12-20T11:13:00+01:00",
                      [(GURIDI, 1_029_900, "2026-12-20T10:05:00+00:00")])
        M.el_importe_de_la_oferta_viva(libro, foto2, YO)
        assert (fila["amount"], fila["amount_in_book"]) == (1_029_900, 969_900)
        # Y al resolverse, ganada por lo que se pago.
        libro_mod.reconcile(_tablon_de_pujas(), YO, ledger=libro, save=False,
                            ahora="2026-12-21T06:30:00+00:00",
                            roster=_plantilla(1599, GURIDI))
        assert fila["outcome"] == "WON" and fila["margin"] == 0
        assert fila["amount"] == 1_019_900 and fila["amount_source"] == "TABLON"
        assert fila["amount_in_book"] == 969_900


def test_puesto_la_foto_solo_corrige_lo_que_puede_saber():
    with _puesto():
        def libro():
            return {"version": "V1.0", "bids": {
                "g": _puja(GURIDI, "Guridi", 969_900, GURIDI_PUESTA)}}
        viva = [(GURIDI, 1_019_900, "2026-12-20T09:05:00+00:00")]
        # Foto de ANTES de pujar (la de la misma vuelta): no.
        b = libro()
        M.el_importe_de_la_oferta_viva(b, _foto("2026-12-20T07:10:00+01:00", viva), YO)
        assert b["bids"]["g"]["amount"] == 969_900
        # Foto de despues del reset: no.
        b = libro()
        M.el_importe_de_la_oferta_viva(b, _foto("2026-12-21T07:30:00+01:00", viva), YO)
        assert b["bids"]["g"]["amount"] == 969_900
        # Sin hora, sin quienes somos, o la viva es a otro manager: no.
        b = libro()
        foto = _foto("2026-12-20T10:13:00+01:00", viva)
        foto.pop("timestamp")
        assert M.el_importe_de_la_oferta_viva(b, foto, YO)["available"] is False
        assert M.el_importe_de_la_oferta_viva(b, _foto("2026-12-20T10:13:00+01:00", viva),
                                              None)["available"] is False
        foto = _foto("2026-12-20T10:13:00+01:00", viva)
        foto["market"]["offers"][0]["to"] = {"id": RIVAL, "name": "rival"}
        M.el_importe_de_la_oferta_viva(b, foto, YO)
        assert b["bids"]["g"]["amount"] == 969_900
        # Una resuelta no se toca por la foto.
        b = libro()
        b["bids"]["g"]["outcome"] = "LOST"
        M.el_importe_de_la_oferta_viva(b, _foto("2026-12-20T10:13:00+01:00", viva), YO)
        assert b["bids"]["g"]["amount"] == 969_900


def test_puesto_la_perdida_contra_nuestra_puja_del_tablon():
    with _puesto():
        libro = {"version": "V1.0", "bids": {
            "n": _puja(NINO, "Adrián Niño", 4_429_900, NINO_PUESTA)}}
        libro_mod.reconcile(_tablon_de_pujas(), YO, ledger=libro, save=False,
                            ahora="2026-11-04T06:30:00+00:00",
                            roster=_plantilla(1599))
        fila = libro["bids"]["n"]
        assert fila["outcome"] == "LOST"
        assert fila["amount"] == 4_909_900 and fila["amount_in_book"] == 4_429_900
        assert fila["margin"] == 232_400, fila
        assert fila["amount_source"] == "TABLON"


def test_puesto_lo_que_el_tablon_no_sabe():
    with _puesto():
        def libro(**mas):
            return {"version": "V1.0", "bids": {
                "c": _puja(CASTRIN, "Castrín", 2_669_900, CASTRIN_PUESTA, **mas)}}
        # Dos publicadas por encima y no salimos: sigue perdida.
        b = libro()
        libro_mod.reconcile(_tablon_de_pujas(), YO, ledger=b, save=False,
                            ahora="2026-12-23T06:30:00+00:00",
                            roster=_plantilla(1599))
        assert b["bids"]["c"]["outcome"] == "LOST", b["bids"]["c"]
        assert b["bids"]["c"]["margin"] == 437_100
        # ... salvo que la foto la viera retirada antes del reset.
        b = libro(retirada_vista_en="2026-12-22T09:13:00+00:00")
        libro_mod.reconcile(_tablon_de_pujas(), YO, ledger=b, save=False,
                            ahora="2026-12-23T06:30:00+00:00",
                            roster=_plantilla(1599))
        assert b["bids"]["c"]["outcome"] == "CANCELLED", b["bids"]["c"]
        assert b["bids"]["c"]["resolved_by"] == "RETIRADA_FOTO"
        assert b["bids"]["c"]["margin"] is None
        # Sin operacion en el tablon (nadie lo compro): perdida por la
        # plantilla, o cancelada con la marca si el tablon ya ha pasado
        # ese reset (el del 20/12 trae otros jugadores, no a estos).
        ramon = "2026-12-19T13:14:34+00:00"

        def ramones():
            return {"version": "V1.0", "bids": {
                "a": _puja(RAMON, "Gerenabarrena", 2_099_900, ramon),
                "b": _puja(RAMON + 1, "Otro", 2_099_900, ramon,
                           retirada_vista_en="2026-12-19T20:00:00+00:00")}}
        ev_2012 = _mercado("ev-2012", "2026-12-20T06:05:00+00:00",
                           _op(4242, POLLO, 1_000_000))
        b = ramones()
        libro_mod.reconcile([ev_2012], YO, ledger=b, save=False,
                            ahora="2026-12-20T07:00:00+00:00",
                            roster=_plantilla(1599))
        assert b["bids"]["a"]["outcome"] == "LOST"
        assert b["bids"]["b"]["outcome"] == "CANCELLED", b["bids"]["b"]
        assert b["bids"]["b"]["resolved_by"] == "RETIRADA_FOTO"
        # Con el tablon vacio (o ilegible) o que no llega a ese reset, el
        # tablon no sabe nada: la marca no decide y sigue perdida.
        for tablon in ([], [EV_RUIBAL]):
            b = ramones()
            libro_mod.reconcile(tablon, YO, ledger=b, save=False,
                                ahora="2026-12-20T07:00:00+00:00",
                                roster=_plantilla(1599))
            assert b["bids"]["a"]["outcome"] == "LOST"
            assert b["bids"]["b"]["outcome"] == "LOST", (tablon, b["bids"]["b"])
            assert "outcome_in_book" not in b["bids"]["b"]
        # Una puja a otro manager no se cancela, ni con la marca.
        b = {"version": "V1.0", "bids": {
            "m": _puja(RUIBAL, "Ruibal", 1_429_900, RUIBAL_PUESTA, "LOST", 180_100,
                       seller_user_id=RIVAL,
                       retirada_vista_en="2026-12-16T09:00:00+00:00")}}
        M.repasar_el_libro(b, _tablon_de_pujas(), YO)
        assert b["bids"]["m"]["outcome"] == "LOST"


def test_puesto_la_marca_de_la_foto_espera_al_tablon():
    # Puja PENDING marcada por la foto. La primera vuelta tras el reset
    # lee el tablon roto (`sync_bid_outcomes` lo deja en []): la da por
    # perdida (no esta en la plantilla) y NO la cancela. La vuelta
    # siguiente el tablon ya publica nuestra puja entre las perdedoras
    # (1.000.000 contra 1.200.000): perdida con margen 200.000, lo mismo
    # que con el tablon desde el principio.
    puesta = "2026-12-22T06:21:21+00:00"
    ev = _mercado("ev-2312b", "2026-12-23T06:04:25+00:00",
                  _op(CASTRIN, POLLO, 1_200_000, (POLLO, 1_200_000),
                      (YO, 1_000_000)))

    def libro():
        return {"version": "V1.0", "bids": {
            "c": _puja(CASTRIN, "Castrín", 1_000_000, puesta,
                       retirada_vista_en="2026-12-22T09:13:00+00:00")}}

    with _puesto(), tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "pujas.json"
        tablon = Path(d) / "tablon.json"
        ruta.write_text(json.dumps(libro()), encoding="utf-8")
        tablon.write_text("{esto no es json", encoding="utf-8")
        libro_mod.sync_bid_outcomes(YO, board_path=tablon, path=ruta,
                                    roster=_plantilla(1599), snapshot=None)
        fila = json.loads(ruta.read_text(encoding="utf-8"))["bids"]["c"]
        assert fila["outcome"] == "LOST", fila
        assert fila["resolved_by"] == "RESET_SIN_JUGADOR", fila
        assert fila["margin"] is None
        tablon.write_text(json.dumps([ev]), encoding="utf-8")
        r = libro_mod.sync_bid_outcomes(YO, board_path=tablon, path=ruta,
                                        roster=_plantilla(1599), snapshot=None)
        fila = json.loads(ruta.read_text(encoding="utf-8"))["bids"]["c"]
        assert fila["outcome"] == "LOST", fila
        assert fila["margin"] == 200_000, fila
        assert fila["winning_amount"] == 1_200_000
        assert "outcome_in_book" not in fila
        assert (r["lost"], r["cancelled"]) == (1, 0), r
        # Con el tablon desde el principio, lo mismo.
        b = libro()
        libro_mod.reconcile([ev], YO, ledger=b, save=False,
                            ahora="2026-12-23T07:30:00+00:00",
                            roster=_plantilla(1599))
        assert (b["bids"]["c"]["outcome"], b["bids"]["c"]["margin"]) == ("LOST", 200_000)


def test_puesto_las_pujas_a_un_manager_no_se_corrigen():
    with _puesto():
        # Ganada a un manager: `reconcile` le apunta lo que se pago en el
        # mercado del Computer, que no dice a quien se compro. El importe
        # se queda.
        libro = {"version": "V1.0", "bids": {
            "m": _puja(GURIDI, "Guridi", 969_900, GURIDI_PUESTA, "WON", 0,
                       seller_user_id=RIVAL, winning_amount=1_019_900,
                       event_id="ev-2112")}}
        antes = copy.deepcopy(libro)
        r = M.repasar_el_libro(libro, _tablon_de_pujas(), YO)
        assert libro == antes and r["importes"] == [], r
        # PENDING a un manager con la oferta viva por otro importe: tampoco.
        libro = {"version": "V1.0", "bids": {
            "m": _puja(GURIDI, "Guridi", 969_900, GURIDI_PUESTA,
                       seller_user_id=RIVAL)}}
        foto = _foto("2026-12-20T10:13:00+01:00",
                     [(GURIDI, 1_019_900, "2026-12-20T09:05:00+00:00")])
        foto["market"]["offers"][0]["to"] = {"id": RIVAL, "name": "rival"}
        r = M.el_importe_de_la_oferta_viva(libro, foto, YO)
        assert r["available"] is True and r["corregidas"] == [], r
        assert libro["bids"]["m"]["amount"] == 969_900
        assert "amount_in_book" not in libro["bids"]["m"]


def test_puesto_repasar_dos_veces_no_cambia_nada():
    with _puesto():
        libro = {"version": "V1.0", "bids": {
            "r": _puja(RUIBAL, "Ruibal", 1_429_900, RUIBAL_PUESTA, "LOST", 180_100,
                       winning_amount=1_610_000),
            "n": _puja(NINO, "Adrián Niño", 4_429_900, NINO_PUESTA, "LOST", 712_400,
                       winning_amount=5_142_300),
            "g": _puja(GURIDI, "Guridi", 969_900, GURIDI_PUESTA, "WON", 0,
                       winning_amount=1_019_900),
        }}
        M.repasar_el_libro(libro, _tablon_de_pujas(), YO)
        una = copy.deepcopy(libro)
        r = M.repasar_el_libro(libro, _tablon_de_pujas(), YO)
        assert libro == una
        assert r["canceladas"] == [] and r["importes"] == [], r
        # Sin tablon (se perdieron los eventos viejos), la cancelada no
        # vuelve a perdida.
        M.repasar_el_libro(libro, [], YO)
        assert libro == una
        assert libro["bids"]["n"]["margin"] == 232_400


# ------------------------------------------------------------------
# 4. PUESTO, EL LIBRO DE POSICIONES
# ------------------------------------------------------------------

def _posicion(pid, entrada, creada, abierta, estado="OPEN_POSITION_MISSING_REVIEW"):
    return {
        "position_id": f"BID-{pid}", "player_id": pid,
        "player_name": f"Jugador {pid}", "strategy": "ACTIVE_BID",
        "origin": "BOOTSTRAP_ACTIVE_BID", "status": estado, "offer_id": pid,
        "seller_id": None, "seller": None, "bid_amount": entrada,
        "entry_price": entrada, "current_value": 4_760_000,
        "unrealized_profit": 1, "unrealized_roi_percent": 1.0,
        "opened_at": abierta, "closed_at": None, "realized_profit": None,
        "realized_roi_percent": None, "thesis_source": "UNKNOWN_ACTIVE_BID",
        "created_at": creada, "updated_at": creada,
        "events": [{"type": "BID_IMPORTED", "at": creada, "detail": "", "data": {}}],
    }


def _libro_de_posiciones():
    return {"version": "V10.5", "updated_at": "2026-12-26T10:13:40+00:00",
            "positions": [
                _posicion(CABRERA, 3_116_031, "2026-09-19T02:53:28+00:00",
                          "2026-09-19T05:30:54+00:00"),
                _posicion(RICO, 620_000, "2026-09-30T20:10:00+00:00",
                          "2026-10-01T05:18:44+00:00"),
                # Sin venta en el tablon: se queda como esta.
                _posicion(4242, 1_000_000, "2026-12-01T20:10:00+00:00",
                          "2026-12-02T05:18:44+00:00"),
                # En la plantilla, sin venta: se queda abierta.
                _posicion(GURIDI, 1_019_900, "2026-12-20T06:23:35+00:00",
                          "2026-12-21T06:23:07+00:00", estado="OPEN_POSITION"),
                # Perdida: no se mira.
                _posicion(RUIBAL, 1_429_900, "2026-12-16T06:26:19+00:00",
                          None, estado="LOST"),
            ],
            "realized": {"closed_positions": 0, "profit_eur": 0}}


def _tablon_de_cabrera():
    return [
        _mercado("c1", "2026-09-19T05:05:18+00:00", _op(CABRERA, YO, 3_116_031)),
        _venta("v1", "2026-09-30T05:18:37+00:00", CABRERA, 2_432_000),
        _mercado("c2", "2026-11-23T06:06:05+00:00", _op(CABRERA, YO, 4_469_900)),
        _venta("v2", "2026-12-16T06:26:19+00:00", CABRERA, 4_856_000),
        # El tablon repite a veces el mismo traspaso.
        _venta("v2b", "2026-12-16T06:26:19+00:00", CABRERA, 4_856_000),
        _mercado("r1", "2026-10-01T05:05:00+00:00", _op(RICO, YO, 580_001)),
        _venta("r2", "2026-10-19T22:23:00+00:00", RICO, 430_300, a=RIVAL),
        # Una compra de otro no es nuestra.
        _mercado("x", "2026-12-21T06:04:10+00:00", _op(GURIDI, YO, 1_019_900),
                 _op(4242, POLLO, 1_000_000)),
    ]


def _foto_de_posiciones(*mas):
    return {"league": {"user": {"id": YO}},
            "my_team": _plantilla(1599, GURIDI, *mas), "market": {"offers": []}}


def _la(ledger, pid, origen=None):
    for p in ledger["positions"]:
        if p["player_id"] == pid and (origen is None or p.get("origin") == origen):
            return p
    return None


AHORA = "2026-12-26T10:00:00+00:00"


def test_puesto_cabrera_vendida_se_cierra_y_su_segundo_viaje_aparte():
    with _puesto():
        ledger = _libro_de_posiciones()
        r = M.cerrar_las_vendidas(ledger, _foto_de_posiciones(), _tablon_de_cabrera(),
                                  ahora=AHORA)
        assert r["available"] is True
        cab = _la(ledger, CABRERA, "BOOTSTRAP_ACTIVE_BID")
        assert cab["status"] == "CLOSED", cab["status"]
        assert cab["exit_price"] == 2_432_000
        assert cab["closed_at"].startswith("2026-09-30T05:18:37")
        assert cab["realized_profit"] == 2_432_000 - 3_116_031
        assert cab["sold_to"] is None and cab["exit_source"] == "TABLON"
        assert cab["events"][-1]["type"] == "POSITION_CLOSED"
        viaje = _la(ledger, CABRERA, "TABLON")
        assert viaje is not None, ledger["positions"]
        assert viaje["status"] == "CLOSED"
        assert (viaje["entry_price"], viaje["exit_price"]) == (4_469_900, 4_856_000)
        assert viaje["realized_profit"] == 386_100
        assert viaje["closed_at"].startswith("2026-12-16T06:26:19")
        assert viaje["position_id"] == f"VIAJE-{CABRERA}-{_epoch('2026-11-23T06:06:05+00:00')}"
        # Diego Rico: cerrada con su venta (a un manager), y la entrada la
        # del tablon.
        rico = _la(ledger, RICO)
        assert rico["status"] == "CLOSED"
        assert (rico["entry_price"], rico["entry_price_in_book"]) == (580_001, 620_000)
        assert rico["realized_profit"] == 430_300 - 580_001
        assert rico["sold_to"] == RIVAL
        # Lo que no tiene venta, o sigue en la plantilla, o es LOST, igual.
        assert _la(ledger, 4242)["status"] == "OPEN_POSITION_MISSING_REVIEW"
        assert _la(ledger, GURIDI)["status"] == "OPEN_POSITION"
        assert _la(ledger, RUIBAL)["status"] == "LOST"
        realizado = (2_432_000 - 3_116_031) + 386_100 + (430_300 - 580_001)
        assert ledger["realized"] == {"closed_positions": 3, "profit_eur": realizado}
        assert len(r["cerradas"]) == 2 and len(r["viajes"]) == 1, r
        # Dos veces, lo mismo.
        una = copy.deepcopy(ledger)
        r2 = M.cerrar_las_vendidas(ledger, _foto_de_posiciones(), _tablon_de_cabrera(),
                                   ahora=AHORA)
        assert ledger == una
        assert r2["cerradas"] == [] and r2["viajes"] == [], r2
        # Y V10.5 no reabre una cerrada aunque el jugador vuelva.
        pos_mod.reconcile_positions(ledger, _foto_de_posiciones(CABRERA))
        assert _la(ledger, CABRERA, "BOOTSTRAP_ACTIVE_BID")["status"] == "CLOSED"


def test_puesto_en_la_plantilla_solo_con_la_recompra():
    with _puesto():
        # Cabrera otra vez en la plantilla, sin la segunda venta: la
        # posicion vieja se cierra en el 30/09 y la recompra abre otra con
        # su entrada de verdad.
        tablon = [e for e in _tablon_de_cabrera() if e["event_id"] not in ("v2", "v2b")]
        ledger = _libro_de_posiciones()
        ledger["positions"][0]["status"] = "OPEN_POSITION"
        r = M.cerrar_las_vendidas(ledger, _foto_de_posiciones(CABRERA), tablon, ahora=AHORA)
        assert _la(ledger, CABRERA, "BOOTSTRAP_ACTIVE_BID")["status"] == "CLOSED"
        nueva = _la(ledger, CABRERA, "TABLON")
        assert nueva["status"] == "OPEN_POSITION", nueva
        assert nueva["entry_price"] == 4_469_900 and nueva["closed_at"] is None
        assert nueva["current_value"] == 1_000_000
        assert [a["player_id"] for a in r["abiertas"]] == [CABRERA]
        # Y otra vuelta no la abre dos veces.
        M.cerrar_las_vendidas(ledger, _foto_de_posiciones(CABRERA), tablon, ahora=AHORA)
        assert sum(1 for p in ledger["positions"] if p["player_id"] == CABRERA) == 2
        # En la plantilla con la venta y SIN la recompra: falta un evento,
        # no se toca.
        tablon = [e for e in _tablon_de_cabrera() if e["event_id"] in ("c1", "v1")]
        ledger = _libro_de_posiciones()
        ledger["positions"][0]["status"] = "OPEN_POSITION"
        M.cerrar_las_vendidas(ledger, _foto_de_posiciones(CABRERA), tablon, ahora=AHORA)
        assert _la(ledger, CABRERA)["status"] == "OPEN_POSITION"


def test_puesto_la_foto_vieja_no_deja_la_recompra_sin_abrir():
    # Comprado el 02/11, vendido el 01/12 y recomprado el 20/12. La
    # primera vuelta lleva una foto mas vieja que el tablon (sin el
    # jugador: la de la vuelta anterior, si fallo la descarga): falta un
    # evento y no se toca. La siguiente, con el jugador en la plantilla:
    # se cierra con su venta y la recompra queda ABIERTA con su entrada.
    tablon = [
        _mercado("k1", "2026-11-02T06:05:00+00:00", _op(CABRERA, YO, 3_000_000)),
        _venta("k2", "2026-12-01T10:00:00+00:00", CABRERA, 3_500_000),
        _mercado("k3", "2026-12-20T06:05:00+00:00", _op(CABRERA, YO, 4_000_000)),
    ]
    with _puesto(), tempfile.TemporaryDirectory() as d:
        pos = Path(d) / "posiciones.json"
        pos.write_text(json.dumps({
            "version": "V10.5", "positions": [
                _posicion(CABRERA, 3_000_000, "2026-11-01T20:00:00+00:00",
                          "2026-11-02T06:30:00+00:00", estado="OPEN_POSITION")],
            "realized": {"closed_positions": 0, "profit_eur": 0}}), encoding="utf-8")
        res = pos_mod.sync_position_ledger_snapshot(
            _foto_de_posiciones(), None, ledger_path=pos, board=tablon)
        assert res["los_libros_limpios"]["cerradas"] == [], res["los_libros_limpios"]
        assert res["summary"]["counts"] == {"OPEN_POSITION_MISSING_REVIEW": 1}, res["summary"]
        res = pos_mod.sync_position_ledger_snapshot(
            _foto_de_posiciones(CABRERA), None, ledger_path=pos, board=tablon)
        assert res["summary"]["counts"] == {"CLOSED": 1, "OPEN_POSITION": 1}, res["summary"]
        guardado = json.loads(pos.read_text(encoding="utf-8"))
        vieja = _la(guardado, CABRERA, "BOOTSTRAP_ACTIVE_BID")
        assert (vieja["status"], vieja["exit_price"]) == ("CLOSED", 3_500_000), vieja
        abierta = _la(guardado, CABRERA, "TABLON")
        assert abierta["status"] == "OPEN_POSITION", abierta
        assert abierta["entry_price"] == 4_000_000 and abierta["closed_at"] is None
        assert guardado["realized"] == {"closed_positions": 1, "profit_eur": 500_000}


def test_puesto_sin_lo_necesario_no_se_toca():
    with _puesto():
        for foto, tablon in (
            ({"league": {"user": {"id": YO}}, "my_team": []}, _tablon_de_cabrera()),
            ({"my_team": _plantilla(1599)}, _tablon_de_cabrera()),
            (_foto_de_posiciones(), []),
            (_foto_de_posiciones(), None),
        ):
            ledger = _libro_de_posiciones()
            antes = copy.deepcopy(ledger)
            r = M.cerrar_las_vendidas(ledger, foto, tablon, ahora=AHORA)
            assert r["available"] is False
            assert ledger == antes


# ------------------------------------------------------------------
# 5. LA VUELTA DE PUNTA A PUNTA
# ------------------------------------------------------------------

def test_la_vuelta_puesta_de_punta_a_punta():
    with _puesto(), tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "pujas.json"
        tablon = Path(d) / "tablon.json"
        libro = {"version": "V1.0", "bids": {
            "r": _puja(RUIBAL, "Ruibal", 1_429_900, RUIBAL_PUESTA, "LOST", 180_100,
                       winning_amount=1_610_000, event_id="ev-1712"),
            "g": _puja(GURIDI, "Guridi", 969_900, GURIDI_PUESTA, recorded_by="TABLON"),
        }}
        ruta.write_text(json.dumps(libro), encoding="utf-8")
        tablon.write_text(json.dumps(_tablon_de_pujas()), encoding="utf-8")
        # La foto de antes del reset (Guridi aun no es nuestro); la
        # plantilla que se le pasa al libro, la de despues.
        foto = _foto("2026-12-20T10:13:00+01:00",
                     [(GURIDI, 1_019_900, "2026-12-20T09:05:00+00:00")])
        r = libro_mod.sync_bid_outcomes(YO, board_path=tablon, path=ruta,
                                        roster=_plantilla(1599, GURIDI), snapshot=foto)
        guardado = json.loads(ruta.read_text(encoding="utf-8"))["bids"]
        assert guardado["r"]["outcome"] == "CANCELLED", guardado["r"]
        assert guardado["g"]["outcome"] == "WON", guardado["g"]
        assert guardado["g"]["amount"] == 1_019_900
        assert guardado["g"]["amount_in_book"] == 969_900
        assert guardado["g"]["amount_source"] == "OFERTA_VIVA"
        assert (r["won"], r["lost"], r["cancelled"]) == (1, 0, 1), r
        # Las posiciones, con el tablon que se le pasa.
        pos = Path(d) / "posiciones.json"
        pos.write_text(json.dumps(_libro_de_posiciones()), encoding="utf-8")
        res = pos_mod.sync_position_ledger_snapshot(
            _foto_de_posiciones(), None, ledger_path=pos, board=_tablon_de_cabrera())
        assert res["los_libros_limpios"]["available"] is True, res
        guardado = json.loads(pos.read_text(encoding="utf-8"))
        assert _la(guardado, CABRERA, "BOOTSTRAP_ACTIVE_BID")["status"] == "CLOSED"
        assert _la(guardado, CABRERA, "TABLON")["exit_price"] == 4_856_000
        assert guardado["realized"]["closed_positions"] == 3
        assert res["summary"]["counts"].get("CLOSED") == 3, res["summary"]
        # Un libro de otra ruta sin tablon no lee el de produccion.
        otra = Path(d) / "otra.json"
        otra.write_text(json.dumps(_libro_de_posiciones()), encoding="utf-8")
        res = pos_mod.sync_position_ledger_snapshot(
            _foto_de_posiciones(), None, ledger_path=otra)
        assert res["los_libros_limpios"]["available"] is False, res
        assert _la(json.loads(otra.read_text(encoding="utf-8")),
                   CABRERA)["status"] == "OPEN_POSITION_MISSING_REVIEW"


# ------------------------------------------------------------------
# 6. CON BASURA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    with _puesto():
        for libro in (None, "x", 3, {}, {"bids": None}, {"bids": {"a": "x"}},
                      {"bids": {"a": {"outcome": "LOST", "placed_at": "x"}}},
                      {"bids": {"a": {"outcome": "WON", "winning_amount": "x"}}}):
            for tablon in (None, "x", [], [{"type": "market", "date": "x"}],
                           [{"type": "market", "date": 1, "content": "x"}],
                           _tablon_de_pujas()):
                assert isinstance(M.repasar_el_libro(libro, tablon, YO), dict)
                assert isinstance(M.repasar_el_libro(libro, tablon, "x"), dict)
            assert isinstance(M.el_importe_de_la_oferta_viva(libro, "x", YO), dict)
            assert isinstance(M.el_importe_de_la_oferta_viva(
                libro, _foto("2026-12-20T10:13:00+01:00", []), YO), dict)
            assert isinstance(M.antes_de_cerrar(libro, None, YO), dict)
        for ledger in (None, "x", {}, {"positions": None}, {"positions": ["x", {}]},
                       {"positions": [{"status": "OPEN_POSITION", "player_id": "x"}]}):
            for tablon in (None, "x", [], _tablon_de_cabrera(),
                           [{"type": "transfer", "date": 1, "content": ["x", {}]}]):
                for foto in (None, "x", {}, _foto_de_posiciones()):
                    assert isinstance(M.cerrar_las_vendidas(ledger, foto, tablon), dict)
        assert M.compras_y_ventas("x", YO) == ({}, {})
        assert M.leer_el_tablon("/no/existe.json") == []
        assert M.las_canceladas(["x", None, {"outcome": "CANCELLED"}]) == 1


TESTS = [
    test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml,
    test_apagado_ruibal_sale_perdida_como_hoy,
    test_apagado_la_oferta_viva_no_se_mira_y_las_posiciones_tampoco,
    test_puesto_ruibal_retirada_es_cancelada,
    test_puesto_la_ruibal_que_el_libro_ya_daba_por_perdida_tambien,
    test_puesto_el_importe_de_la_oferta_viva,
    test_puesto_la_foto_solo_corrige_lo_que_puede_saber,
    test_puesto_la_perdida_contra_nuestra_puja_del_tablon,
    test_puesto_lo_que_el_tablon_no_sabe,
    test_puesto_la_marca_de_la_foto_espera_al_tablon,
    test_puesto_las_pujas_a_un_manager_no_se_corrigen,
    test_puesto_repasar_dos_veces_no_cambia_nada,
    test_puesto_cabrera_vendida_se_cierra_y_su_segundo_viaje_aparte,
    test_puesto_en_la_plantilla_solo_con_la_recompra,
    test_puesto_la_foto_vieja_no_deja_la_recompra_sin_abrir,
    test_puesto_sin_lo_necesario_no_se_toca,
    test_la_vuelta_puesta_de_punta_a_punta,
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
