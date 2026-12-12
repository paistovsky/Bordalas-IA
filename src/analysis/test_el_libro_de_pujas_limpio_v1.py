"""
EL LIBRO DE PUJAS LIMPIO (12/12/2026, V3.1). Guardias de
`src/intelligence/el_libro_de_pujas_limpio.py`, cableado en
`bid_outcome_ledger.summary` y `sync_bid_outcomes`, en la lista con nombre
del panel (`dashboard_state._libro_de_pujas`) y en la linea del log de
`autopilot`.

QUE SE COMPRUEBA

    1. Nace apagado, se lee al llamarse, nunca lanza, tiene frase en el
       tablon, esta en la verja, NO en el YAML, y un solo modulo lo lee.
    2. APAGADO, LO DE SIEMPRE: el resumen de un libro con las canceladas
       y las repetidas sale con los numeros y las claves de siempre; la
       vuelta (`sync_bid_outcomes`) no marca nada en el libro; el panel
       lista las anotaciones tal cual.
    3. PUESTO, con los casos del 12/12 (importes y jugadores de verdad,
       usuarios de mentira):
         - Tarrega (la orden la cancelo el 05/12): dos anotaciones, el
           tablon sin pujas perdedoras: UNA puja, CANCELADA, fuera de
           ganadas, perdidas y mediana.
         - Boyomo: dos anotaciones, el tablon nos nombra con 1.493.559:
           UNA puja, PERDIDA por 129.441 (no 129.076).
         - Otorbi: el ganador pago 1.876.000 y pujabamos 1.879.000 (con
           ella viva habriamos ganado): CANCELADA, tambien con dos
           pujas publicadas.
         - Sergio Herrera: dos anotaciones ganadas: UNA, por lo que se
           pago (1.579.900). Lo ganado sigue ganado.
         - Dos publicadas que nos superan y no salimos: el tablon no lo
           sabe y queda PERDIDA... salvo que la foto la viera retirada.
         - Una puja a otro manager no se mira contra el tablon.
    4. LA FOTO: marca la puja que ya no esta antes de su reset, la
       desmarca si vuelve, y no marca sin hora, sin lista de ofertas,
       despues del reset, antes de pujar, a otro manager ni apagada.
       El sello de la foto llega SIN ZONA y es la hora local del proceso
       (el job corre con `TZ: Europe/Madrid`), no UTC (revision 12/12):
       la foto del principio de la vuelta no marca la puja que el
       ejecutor pone despues en esa misma vuelta (invierno y verano), y
       la ultima vuelta antes del reset no convierte una derrota de
       verdad en CANCELADA.
    5. LA VUELTA DE PUNTA A PUNTA (`sync_bid_outcomes` con un libro, un
       tablon y una foto en carpetas temporales): puesta marca, cierra y
       cuenta limpio; quitada, lo de siempre.
    6. El resumen sin libro lee el del disco y su tablon; el panel sale
       limpio; la linea del log nombra las canceladas solo con el
       interruptor.
    7. Con basura no lanza.

Sin red y sin `data/`: los libros y el tablon van a carpetas temporales.
Cada prueba quita TODOS los `BORDALAS_*` que no mide (doctrina 104) y pone
solo el suyo.
"""

from __future__ import annotations

import contextlib
import copy
import json
import os
import sys
import tempfile
import time

from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.intelligence import bid_outcome_ledger as libro_mod          # noqa: E402
from src.intelligence import el_libro_de_pujas_limpio as M           # noqa: E402


ENV = "BORDALAS_EL_LIBRO_DE_PUJAS_LIMPIO"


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


# LA HORA DEL JOB. El colector sella la foto con `datetime.now()` sin zona y
# bordalas-live.yml pone `TZ: Europe/Madrid` a todo el job. Las pruebas que
# pasan por `sync_bid_outcomes` ponen esa zona al proceso; las que llaman al
# modulo directamente se la dan con `zona=MADRID`.
MADRID = ZoneInfo("Europe/Madrid")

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
        return self

    def __exit__(self, *_):
        if self.antes is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = self.antes
        time.tzset()
        return False


def _en_el_job(zona="Europe/Madrid"):
    """La zona del job, si se puede poner; si no, nada (y `_sello` pone la
    zona en el propio sello)."""
    if PUEDE_CAMBIAR_LA_ZONA:
        return _ZonaDelProceso(zona)
    return contextlib.nullcontext()


def _sello(madrid):
    """El sello de la foto como lo escribe el colector en el job: hora de
    Madrid sin zona. Sin `time.tzset` (Windows), con la zona puesta."""
    if PUEDE_CAMBIAR_LA_ZONA:
        return madrid
    return datetime.fromisoformat(madrid).replace(tzinfo=MADRID).isoformat()


class _Reloj:
    """El reloj del libro (`_ahora`) parado en `cuando`; al salir, el de
    verdad. Para que una puja de la prueba siga PENDING o su reset ya haya
    pasado venga el dia que venga la verja."""

    def __init__(self, cuando):
        self.cuando = cuando

    def __enter__(self):
        self.antes = libro_mod._ahora
        libro_mod._ahora = lambda: self.cuando
        return self

    def __exit__(self, *_):
        libro_mod._ahora = self.antes
        return False


# ------------------------------------------------------------------
# LOS CASOS DEL 12/12 (importes y jugadores de verdad; usuarios de mentira)
# ------------------------------------------------------------------

YO, LUISMI, POLLO, OTRO = 99, 11, 13, 17

TARREGA, BOYOMO, OTORBI, HERRERA, SORIA, ZABIRI = (
    26592, 33694, 34599, 18251, 11, 42610)


def _puja(pid, nombre, importe, puesta, resultado, margen=None, **mas):
    return {
        "player_id": pid, "player_name": nombre, "amount": importe,
        "our_value": None, "win_probability": None, "market_price": None,
        "recommended_bid": None, "intent": None,
        "target_source": mas.pop("target_source", "RENDIJA"),
        "market_rate_percent_per_day": None, "market_gate": None,
        "trend_days": None, "seller_user_id": mas.pop("seller_user_id", None),
        "placed_at": puesta, "outcome": resultado,
        "resolved_at": mas.pop("resolved_at", None),
        "winning_amount": mas.pop("winning_amount", None),
        "margin": margen, "event_id": mas.pop("event_id", None), **mas,
    }


def _libro():
    """El libro de pujas del 12/12, recortado a los casos que importan."""

    return {"version": "V1.0", "bids": {
        # Tarrega: la orden la cancelo el sab 05/12 a la 01:13 (Madrid).
        "26592:a": _puja(TARREGA, "Tárrega", 2_209_543,
                         "2026-12-04T06:20:53.402110+00:00", "LOST", 67_457,
                         winning_amount=2_277_000, event_id="ev-0512"),
        "26592:b": _puja(TARREGA, "Tárrega", 2_210_283,
                         "2026-12-04T23:12:51.364565+00:00", "LOST", 66_717,
                         winning_amount=2_277_000, event_id="ev-0512"),
        # Boyomo: el carril la repuso con otro importe.
        "33694:a": _puja(BOYOMO, "Boyomo", 1_493_924,
                         "2026-12-03T06:21:54.555100+00:00", "LOST", 129_076,
                         winning_amount=1_623_000, event_id="ev-0412"),
        "33694:b": _puja(BOYOMO, "Boyomo", 1_493_559,
                         "2026-12-03T23:13:12.367183+00:00", "LOST", 129_441,
                         winning_amount=1_623_000, event_id="ev-0412"),
        # Otorbi: el gestor la cancelo el 07/12 para que aguantara la caja.
        "34599:a": _puja(OTORBI, "David Otorbi", 1_879_000,
                         "2026-12-07T06:21:49+00:00", "LOST", -3_000,
                         winning_amount=1_876_000, event_id="ev-0812",
                         target_source="DESCONOCIDO", recorded_by="TABLON"),
        # David Soria, ganada el mismo reset.
        "11:a": _puja(SORIA, "David Soria", 4_499_900,
                      "2026-12-07T09:13:22+00:00", "WON", 0,
                      winning_amount=4_499_900, event_id="ev-0812",
                      target_source="DESCONOCIDO", recorded_by="TABLON"),
        # Zabiri: perdida de verdad (salimos entre las pujas).
        "42610:a": _puja(ZABIRI, "Zabiri", 13_419_900,
                         "2026-12-02T18:12:50+00:00", "LOST", 1_367_100,
                         winning_amount=14_787_000, event_id="ev-0312",
                         target_source="DESCONOCIDO"),
        # Sergio Herrera: dos vias pujaron en la misma vuelta.
        "18251:a": _puja(HERRERA, "Sergio Herrera", 1_858_990,
                         "2026-12-11T06:21:22.771903+00:00", "WON", 0,
                         winning_amount=1_579_900, event_id="ev-1212",
                         target_source="ACQUISITION_BOARD"),
        "18251:b": _puja(HERRERA, "Sergio Herrera", 1_545_897,
                         "2026-12-11T06:21:36.983115+00:00", "WON", 0,
                         winning_amount=1_579_900, event_id="ev-1212"),
    }}


def _op(pid, ganador, pago, *pujas):
    op = {"player": pid, "to": {"id": ganador, "name": str(ganador)},
          "amount": pago}
    if pujas:
        op["bids"] = [{"user": {"id": u, "name": str(u)}, "amount": a}
                      for u, a in pujas]
    return op


def _tablon():
    """Los eventos de mercado de esos resets (fechas de verdad, en epoch)."""

    return [
        {"event_id": "ev-0312", "date": 1796277960, "type": "market",
         "content": [_op(ZABIRI, POLLO, 14_787_000, (YO, 13_419_900))]},
        {"event_id": "ev-0412", "date": 1796364301, "type": "market",
         "content": [_op(BOYOMO, LUISMI, 1_623_000, (YO, 1_493_559))]},
        {"event_id": "ev-0512", "date": 1796450797, "type": "market",
         "content": [_op(TARREGA, POLLO, 2_277_000)]},
        {"event_id": "ev-0812", "date": 1796709906, "type": "market",
         "content": [_op(OTORBI, LUISMI, 1_876_000,
                         (POLLO, 1_800_000), (OTRO, 1_750_000)),
                     _op(SORIA, YO, 4_499_900)]},
        {"event_id": "ev-1212", "date": 1797055465, "type": "market",
         "content": [_op(HERRERA, YO, 1_579_900, (LUISMI, 1_540_001))]},
        # Lo que no es mercado no cuenta.
        {"event_id": "x", "date": 1797055465, "type": "bettingPool",
         "content": [{"player": TARREGA}]},
    ]


# Lo que el resumen de siempre dice de ese libro (medido con el codigo
# de la base, 50dc5cd8): 9 anotaciones, 3 ganadas y 6 perdidas; mediana
# de las 6 perdidas con margen ordenadas (-3.000, 66.717, 67.457, 129.076,
# 129.441, 1.367.100) = 129.076.
RESUMEN_DE_SIEMPRE = {
    "available": True, "target_source": None, "placed": 9, "won": 3,
    "lost": 6, "pending": 0, "unknown": 0, "win_rate": 3 / 9,
    "lost_with_margin": 6, "median_lost_margin": 129_076,
    "mean_lost_margin": int((67_457 + 66_717 + 129_076 + 129_441 - 3_000
                             + 1_367_100) / 6),
    "worst_lost_margin": 1_367_100,
}


def _por_nombre(filas):
    salida = {}
    for f in filas:
        salida.setdefault(f["player_name"], []).append(f)
    return salida


# ------------------------------------------------------------------
# 1. EL INTERRUPTOR
# ------------------------------------------------------------------

def test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml():
    assert M.ENV == ENV
    with _Entorno():
        assert M.activa() is False
        assert M.filas_del_panel() is None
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
    assert '"src.analysis.test_el_libro_de_pujas_limpio_v1"' in verja
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: no va en el YAML"
    # Un solo sitio lo lee: el modulo (al llamarse). El tablon solo lo nombra.
    lectores = [p for p in (RAIZ / "src").rglob("*.py")
                if "test_" not in p.name and p.name != "el_tablon.py"
                and f'"{ENV}"' in p.read_text(encoding="utf-8")]
    assert lectores == [RAIZ / "src" / "intelligence" / "el_libro_de_pujas_limpio.py"], lectores
    # Y el inventario de interruptores lo ve, leido al llamarse.
    from scripts import los_interruptores as inv
    camino = RAIZ / "src" / "intelligence" / "el_libro_de_pujas_limpio.py"
    assert ENV in inv.literales(camino)
    assert inv.lectores(camino).get(ENV) == "AL_LLAMARSE", inv.lectores(camino)


# ------------------------------------------------------------------
# 2. APAGADO, LO DE SIEMPRE
# ------------------------------------------------------------------

def test_apagado_el_resumen_de_siempre():
    with _Entorno():
        libro = _libro()
        antes = copy.deepcopy(libro)
        r = libro_mod.summary(libro)
        assert r == RESUMEN_DE_SIEMPRE, r
        # Con el tablon y nuestro id, igual: apagado no se miran.
        assert libro_mod.summary(libro, board=_tablon(), yo=YO) == RESUMEN_DE_SIEMPRE
        assert list(r) == list(RESUMEN_DE_SIEMPRE), "ni una clave nueva"
        cartera = libro_mod.summary(libro, target_source="RENDIJA")
        assert (cartera["placed"], cartera["won"], cartera["lost"]) == (5, 1, 4), cartera
        assert libro == antes, "el libro no se toca"


def test_apagado_la_vuelta_no_marca_nada_y_el_panel_lista_tal_cual():
    with _Entorno(), tempfile.TemporaryDirectory() as d:
        ruta, tablon = _escribir(d, _libro_de_la_vuelta(), _tablon_de_la_vuelta())
        r = libro_mod.sync_bid_outcomes(YO, board_path=tablon, path=ruta,
                                        roster=[{"id": 1599}], snapshot=_foto_sin_la_puja())
        guardado = json.loads(ruta.read_text(encoding="utf-8"))
        assert all(M.MARCA_RETIRADA not in e for e in guardado["bids"].values()), guardado
        assert "cancelled" not in r and "clean_book" not in r, r
        assert (r["placed"], r["won"], r["lost"]) == (1, 0, 1), r
        # El panel: `None` del modulo y la lista de siempre, con repetidas.
        assert M.filas_del_panel() is None
        filas = _panel_con(d, _libro(), _tablon())
        assert len(filas) == 8 and sum(f["name"] == "Tárrega" for f in filas) == 2, filas
        assert all(f["outcome"] in ("WON", "LOST") for f in filas), filas


# ------------------------------------------------------------------
# 3. PUESTO: LOS CASOS DEL 12/12
# ------------------------------------------------------------------

def test_puesto_el_resumen_limpio():
    with _Entorno(**{ENV: "1"}):
        libro = _libro()
        antes = copy.deepcopy(libro)
        r = libro_mod.summary(libro, board=_tablon(), yo=YO)
        # Una puja, una fila: 9 anotaciones son 6 pujas.
        assert r["placed"] == 6 and r["book_entries"] == 9, r
        # Tarrega y Otorbi, canceladas; Boyomo y Zabiri, perdidas;
        # Soria y Herrera, ganadas.
        assert (r["won"], r["lost"], r["cancelled"]) == (2, 2, 2), r
        assert r["win_rate"] == 0.5, r
        # «Nos ganan por»: solo Boyomo (con NUESTRA puja del tablon) y Zabiri.
        assert r["lost_with_margin"] == 2, r
        assert r["median_lost_margin"] == 1_367_100, r
        assert r["worst_lost_margin"] == 1_367_100, r
        assert r["mean_lost_margin"] == int((129_441 + 1_367_100) / 2), r
        assert r["clean_book"] is True, r
        assert libro == antes, "el libro no se reescribe: la cuenta se hace al leer"
        # Sin decir quienes somos, se deduce del libro (lo ganado).
        assert libro_mod.summary(libro, board=_tablon()) == r


def test_puesto_cada_caso_con_su_porque():
    with _Entorno(**{ENV: "1"}):
        filas = _por_nombre(M.limpiar(_libro(), _tablon(), YO))
        assert all(len(v) == 1 for v in filas.values()), filas
        tarrega = filas["Tárrega"][0]
        assert tarrega["outcome"] == M.CANCELADA and tarrega["decided_by"] == "TABLON"
        assert tarrega["margin"] is None and tarrega["merged"] == 2
        assert tarrega["amount"] == 2_210_283, "manda la ultima"
        assert tarrega["first_placed_at"] == "2026-12-04T06:20:53.402110+00:00"
        assert tarrega["outcome_in_book"] == "LOST"
        boyomo = filas["Boyomo"][0]
        assert (boyomo["outcome"], boyomo["amount"], boyomo["margin"]) == ("LOST", 1_493_559, 129_441), boyomo
        otorbi = filas["David Otorbi"][0]
        assert otorbi["outcome"] == M.CANCELADA and otorbi["margin"] is None, otorbi
        herrera = filas["Sergio Herrera"][0]
        assert (herrera["outcome"], herrera["amount"], herrera["merged"]) == ("WON", 1_579_900, 2), herrera
        assert filas["David Soria"][0]["outcome"] == "WON"
        assert filas["Zabiri"][0]["outcome"] == "LOST" and filas["Zabiri"][0]["margin"] == 1_367_100


def test_puesto_lo_que_el_tablon_no_sabe():
    with _Entorno(**{ENV: "1"}):
        # Dos publicadas que nos superan y no salimos: pudimos ser la
        # tercera. Se queda como dice el libro.
        libro = {"bids": {"z": _puja(ZABIRI, "Zabiri", 13_000_000,
                                     "2026-12-02T18:12:50+00:00", "LOST", 1_787_000)}}
        tablon = [{"event_id": "e", "date": 1796277960, "type": "market",
                   "content": [_op(ZABIRI, POLLO, 14_787_000,
                                   (LUISMI, 14_000_000), (OTRO, 13_500_000))]}]
        fila = M.limpiar(libro, tablon, YO)[0]
        assert (fila["outcome"], fila["margin"], fila["decided_by"]) == ("LOST", 1_787_000, "LIBRO"), fila
        # ... salvo que la foto la viera retirada antes del reset.
        libro["bids"]["z"][M.MARCA_RETIRADA] = "2026-12-02T22:10:00+00:00"
        fila = M.limpiar(libro, tablon, YO)[0]
        assert (fila["outcome"], fila["margin"], fila["decided_by"]) == (M.CANCELADA, None, "FOTO"), fila
        # Pero si el tablon nos nombra, manda el tablon.
        tablon[0]["content"][0]["bids"][1] = {"user": {"id": YO}, "amount": 13_000_000}
        fila = M.limpiar(libro, tablon, YO)[0]
        assert (fila["outcome"], fila["margin"], fila["decided_by"]) == ("LOST", 1_787_000, "TABLON"), fila
        # Sin tablon de ese reset (o sin evento del jugador): lo del libro.
        fila = M.limpiar({"bids": {"t": _puja(TARREGA, "Tárrega", 2_209_543,
                                              "2026-12-04T06:20:53+00:00", "LOST", 67_457)}},
                         [], YO)[0]
        assert (fila["outcome"], fila["decided_by"]) == ("LOST", "LIBRO"), fila
        otro_dia = [{"event_id": "e", "date": 1796364301, "type": "market",
                     "content": [_op(TARREGA, POLLO, 2_277_000)]}]
        fila = M.limpiar({"bids": {"t": _puja(TARREGA, "Tárrega", 2_209_543,
                                              "2026-12-04T06:20:53+00:00", "LOST", 67_457)}},
                         otro_dia, YO)[0]
        assert (fila["outcome"], fila["decided_by"]) == ("LOST", "LIBRO"), "el evento de otro reset no vale"
        # Sin saber quienes somos (ni ganadas en el libro), el tablon no decide.
        fila = M.limpiar({"bids": {"t": _puja(TARREGA, "Tárrega", 2_209_543,
                                              "2026-12-04T06:20:53+00:00", "LOST", 67_457)}},
                         _tablon())[0]
        assert fila["decided_by"] == "LIBRO", fila


def test_puesto_lo_ganado_sigue_ganado_y_los_managers_no_se_miran():
    with _Entorno(**{ENV: "1"}):
        # El libro la dio por ganada (la plantilla lo probo): aunque el
        # tablon diga otra cosa, ganada se queda.
        libro = {"bids": {"s": _puja(SORIA, "David Soria", 4_499_900,
                                     "2026-12-07T09:13:22+00:00", "WON", 0,
                                     resolved_by="EN_LA_PLANTILLA")}}
        tablon = [{"event_id": "e", "date": 1796709906, "type": "market",
                   "content": [_op(SORIA, POLLO, 4_000_000)]}]
        fila = M.limpiar(libro, tablon, YO)[0]
        assert (fila["outcome"], fila["amount"], fila["decided_by"]) == ("WON", 4_499_900, "LIBRO"), fila
        # Y si en el mismo reset hay otra anotacion despues que no es la
        # ganada, manda la ganada (con su importe y sin margen).
        libro["bids"]["t"] = _puja(SORIA, "David Soria", 4_600_000,
                                   "2026-12-07T20:00:00+00:00", "LOST", -100_100)
        filas = M.limpiar(libro, [], YO)
        assert len(filas) == 1, filas
        assert (filas[0]["outcome"], filas[0]["amount"], filas[0]["margin"],
                filas[0]["merged"], filas[0]["outcome_in_book"]) == (
                    "WON", 4_499_900, 0, 2, "WON"), filas
        # Una puja a otro manager: la puede rechazar, y eso no es
        # retirarla. Ni el tablon de mercado ni la foto deciden.
        libro = {"bids": {"m": _puja(TARREGA, "Tárrega", 2_209_543,
                                     "2026-12-04T06:20:53+00:00", "LOST", None,
                                     seller_user_id=POLLO)}}
        fila = M.limpiar(libro, _tablon(), YO)[0]
        assert (fila["outcome"], fila["decided_by"]) == ("LOST", "LIBRO"), fila
        # Sin hora no se junta con nada.
        libro = {"bids": {"a": _puja(TARREGA, "Tárrega", 1, None, "LOST"),
                          "b": _puja(TARREGA, "Tárrega", 2, None, "LOST")}}
        assert len(M.limpiar(libro, _tablon(), YO)) == 2
        # Un mercado distinto es otra puja: el mismo jugador dos dias.
        libro = {"bids": {"a": _puja(TARREGA, "Tárrega", 1, "2026-12-03T10:00:00+00:00", "LOST"),
                          "b": _puja(TARREGA, "Tárrega", 2, "2026-12-04T10:00:00+00:00", "LOST")}}
        assert len(M.limpiar(libro, [], YO)) == 2
        # Y el filtro por origen va sobre las filas limpias.
        r = libro_mod.summary(_libro(), board=_tablon(), yo=YO, target_source="RENDIJA")
        assert (r["placed"], r["won"], r["lost"], r["cancelled"], r["book_entries"]) == (3, 1, 1, 1, 5), r


def test_quienes_somos_sale_de_lo_ganado():
    assert M.quienes_somos(_libro(), _tablon()) == YO
    assert M.quienes_somos({"bids": {}}, _tablon()) is None
    assert M.quienes_somos(_libro(), []) is None
    sin_evento = {"bids": {"s": _puja(SORIA, "x", 1, "2026-12-07T09:13:22+00:00", "WON")}}
    assert M.quienes_somos(sin_evento, _tablon()) is None


# ------------------------------------------------------------------
# 4. LA FOTO
# ------------------------------------------------------------------

def _pendiente(**mas):
    return {"bids": {"t": _puja(TARREGA, "Tárrega", 2_209_543,
                                "2026-12-04T06:20:53+00:00", "PENDING", **mas)}}


def _foto(ofertas, cuando="2026-12-05T01:10:00"):
    # La vuelta de la 01:10 de Madrid (00:10 UTC), sin zona, como la sella
    # el colector en el job.
    foto = {"timestamp": cuando, "league": {"user": {"id": YO}},
            "market": {"offers": ofertas}}
    if ofertas is None:
        foto["market"] = {}
    return foto


def _oferta(pid, de=YO, estado="waiting"):
    return {"id": 1, "from": {"id": de}, "status": estado, "type": "purchase",
            "amount": 2_209_543, "requestedPlayers": [pid]}


def test_la_foto_marca_y_desmarca():
    with _Entorno(**{ENV: "1"}):
        libro = _pendiente()
        r = M.anotar_las_retiradas(libro, _foto([_oferta(BOYOMO)]), YO, zona=MADRID)
        assert r["available"] and r["marcadas"] == [TARREGA], r
        # La marca, en UTC: la 01:10 de Madrid son las 00:10 UTC.
        assert libro["bids"]["t"][M.MARCA_RETIRADA] == "2026-12-05T00:10:00+00:00"
        # Una segunda foto no la mueve: la primera marca es la buena.
        M.anotar_las_retiradas(libro, _foto([], "2026-12-05T02:10:00"), YO, zona=MADRID)
        assert libro["bids"]["t"][M.MARCA_RETIRADA] == "2026-12-05T00:10:00+00:00"
        # Si vuelve a estar viva (se repuso), se borra.
        r = M.anotar_las_retiradas(libro, _foto([_oferta(TARREGA)], "2026-12-05T03:10:00"), YO,
                                   zona=MADRID)
        assert r["desmarcadas"] == [TARREGA] and M.MARCA_RETIRADA not in libro["bids"]["t"], r
        # La de otro usuario por el mismo jugador no es la nuestra.
        libro = _pendiente()
        M.anotar_las_retiradas(libro, _foto([_oferta(TARREGA, de=POLLO)]), YO, zona=MADRID)
        assert M.MARCA_RETIRADA in libro["bids"]["t"]
        # Una puja nuestra rechazada o aceptada ya no esta viva.
        libro = _pendiente()
        M.anotar_las_retiradas(libro, _foto([_oferta(TARREGA, estado="accepted")]), YO,
                               zona=MADRID)
        assert M.MARCA_RETIRADA in libro["bids"]["t"]
        # Un sello CON zona se respeta tal cual (sin mirar `zona`).
        libro = _pendiente()
        M.anotar_las_retiradas(libro, _foto([], "2026-12-05T01:10:00+00:00"), YO, zona=MADRID)
        assert libro["bids"]["t"][M.MARCA_RETIRADA] == "2026-12-05T01:10:00+00:00"


def test_la_foto_no_marca_lo_que_no_sabe():
    # La puja, a las 06:20:53 UTC (07:20:53 de Madrid) del 04/12; su
    # reset, las 07:00 de Madrid del 05/12 (06:00 UTC). Sellos de Madrid.
    casos = {
        "sin hora": (_pendiente(), {**_foto([]), "timestamp": None}, YO),
        "sin lista de ofertas": (_pendiente(), _foto(None), YO),
        "sin saber quienes somos": (_pendiente(), _foto([]), None),
        "foto antes de pujar": (_pendiente(), _foto([], "2026-12-04T07:00:00"), YO),
        # La vuelta que la puso: la foto, del principio (07:20:00 de
        # Madrid, 06:20 UTC), la puja, despues. Leida como UTC, la foto
        # parecia una hora posterior a la puja y la marcaba.
        "foto de la misma vuelta, antes de pujar": (
            _pendiente(), _foto([], "2026-12-04T07:20:00"), YO),
        # 07:10 de Madrid: ya paso el reset.
        "foto despues del reset": (_pendiente(), _foto([], "2026-12-05T07:10:00"), YO),
        "puja a otro manager": (_pendiente(seller_user_id=POLLO), _foto([]), YO),
        "ya resuelta": ({"bids": {"t": _puja(TARREGA, "T", 1, "2026-12-04T06:20:53+00:00",
                                             "LOST")}}, _foto([]), YO),
    }
    with _Entorno(**{ENV: "1"}):
        for nombre, (libro, foto, yo) in casos.items():
            antes = copy.deepcopy(libro)
            M.anotar_las_retiradas(libro, foto, yo, zona=MADRID)
            assert libro == antes, nombre
    with _Entorno():
        libro = _pendiente()
        r = M.anotar_las_retiradas(libro, _foto([]), YO)
        assert libro == _pendiente() and r["available"] is False, "apagada no marca"


# ------------------------------------------------------------------
# 5. LA VUELTA DE PUNTA A PUNTA (fechas de 2025: el reset ya paso)
# ------------------------------------------------------------------

def _libro_de_la_vuelta():
    # Pujada el jue 04/12/2025 a las 23:12; se resuelve el vie 05/12 a
    # las 07:00 de Madrid (06:00 UTC).
    return {"version": "V1.0", "bids": {
        "26592:x": _puja(TARREGA, "Tárrega", 2_210_283,
                         "2025-12-04T23:12:51+00:00", "PENDING")}}


def _tablon_de_la_vuelta():
    # Se lo lleva Pollo y el tablon publica dos pujas que no son nuestras:
    # el tablon no sabe si la nuestra seguia viva.
    cuando = int(datetime(2025, 12, 5, 6, 6, tzinfo=timezone.utc).timestamp())
    return [{"event_id": "ev", "date": cuando, "type": "market",
             "content": [_op(TARREGA, POLLO, 2_400_000,
                             (LUISMI, 2_300_000), (OTRO, 2_250_000))]}]


def _foto_sin_la_puja():
    # La vuelta de la 01:10 de Madrid (00:10 UTC, despues de la puja de
    # las 23:12 UTC): la orden ya la retiro. Solo queda la puja de otro
    # por otro jugador. Sellada como en el job: hora de Madrid sin zona.
    return {"timestamp": _sello("2025-12-05T01:10:00"), "league": {"user": {"id": YO}},
            "market": {"offers": [_oferta(BOYOMO, de=POLLO)]}, "my_team": [{"id": 1599}]}


def _escribir(d, libro, tablon):
    ruta = Path(d) / "libro.json"
    ruta.write_text(json.dumps(libro), encoding="utf-8")
    camino = Path(d) / "tablon.json"
    camino.write_text(json.dumps(tablon), encoding="utf-8")
    return ruta, camino


def test_la_vuelta_puesta_marca_cierra_y_cuenta_limpio():
    with _Entorno(**{ENV: "1"}), _en_el_job(), tempfile.TemporaryDirectory() as d:
        ruta, tablon = _escribir(d, _libro_de_la_vuelta(), _tablon_de_la_vuelta())
        r = libro_mod.sync_bid_outcomes(YO, board_path=tablon, path=ruta,
                                        roster=[{"id": 1599}], snapshot=_foto_sin_la_puja())
        guardado = json.loads(ruta.read_text(encoding="utf-8"))
        entrada = guardado["bids"]["26592:x"]
        # El libro de siempre la cierra como siempre (LOST con margen)...
        assert entrada["outcome"] == "LOST" and entrada["margin"] == 189_717, entrada
        # ... con la marca de la foto guardada en el mismo libro (en UTC).
        assert entrada[M.MARCA_RETIRADA] == "2025-12-05T00:10:00+00:00", entrada
        # Y el resumen la cuenta como cancelada.
        assert (r["placed"], r["won"], r["lost"], r["cancelled"]) == (1, 0, 0, 1), r
        assert r["median_lost_margin"] is None and r["lost_with_margin"] == 0, r
        assert "recogidas_del_tablon" in r and "recogidas_de_la_plantilla" in r
        # Sin la foto, el tablon no lo sabe: perdida, como siempre.
        ruta, tablon = _escribir(d, _libro_de_la_vuelta(), _tablon_de_la_vuelta())
        r = libro_mod.sync_bid_outcomes(YO, board_path=tablon, path=ruta, roster=[{"id": 1599}])
        assert (r["lost"], r["cancelled"]) == (1, 0), r


# ------------------------------------------------------------------
# 5b. LA HORA DE LA FOTO ES LA DEL JOB (revision 12/12)
# ------------------------------------------------------------------

def _foto_de_la_vuelta(sello, ofertas=()):
    return {"timestamp": _sello(sello), "league": {"user": {"id": YO}},
            "market": {"offers": list(ofertas)}, "my_team": [{"id": 1599}]}


def _cartera(puesta, importe=2_210_283):
    return {"version": "V1.0", "bids": {
        "26592:c": _puja(TARREGA, "Tárrega", importe, puesta, "PENDING",
                         target_source="SUBASTA_CARTERA")}}


def test_la_puja_de_la_misma_vuelta_no_sale_cancelada():
    """
    run_cycle toma la foto al empezar la vuelta y el ejecutor puja
    despues, en la misma vuelta; `sync_bid_outcomes` corre al final con
    esa foto. La puja no sale en ella porque aun no existia: no esta
    retirada. Con el sello leido como UTC, la foto parecia una hora
    (invierno) o dos (verano) posterior y la puja salia CANCELADA en el
    log, el status.json y el panel hasta la vuelta siguiente.
    """
    with _Entorno(**{ENV: "1"}), _en_el_job(), tempfile.TemporaryDirectory() as d:
        # Invierno: foto de las 11:00:05 de Madrid (10:00:05 UTC); puja a
        # las 10:02 UTC; la vuelta acaba a las 10:03 UTC.
        ruta, tablon = _escribir(d, _cartera("2026-12-12T10:02:00+00:00"), [])
        with _Reloj("2026-12-12T10:03:00+00:00"):
            r = libro_mod.sync_bid_outcomes(
                YO, board_path=tablon, path=ruta, roster=[{"id": 1599}],
                snapshot=_foto_de_la_vuelta("2026-12-12T11:00:05",
                                            [_oferta(BOYOMO, de=POLLO)]))
        guardado = json.loads(ruta.read_text(encoding="utf-8"))
        assert all(M.MARCA_RETIRADA not in e for e in guardado["bids"].values()), guardado
        assert (r["placed"], r["pending"], r["cancelled"]) == (1, 1, 0), r
        r = libro_mod.summary(guardado, board=[], yo=YO, target_source="SUBASTA_CARTERA")
        assert (r["pending"], r["cancelled"]) == (1, 0), r

        # Verano (dos horas): la foto guardada del 18/09 se sello a las
        # 16:16:38 de Madrid, 14:16:38 UTC. Una puja de las 14:17 UTC de
        # esa vuelta no se marca.
        libro = _cartera("2026-09-18T14:17:00+00:00")
        r = M.anotar_las_retiradas(libro, _foto_de_la_vuelta("2026-09-18T16:16:38"), YO)
        assert r["available"] and r["marcadas"] == [], r
        assert M.MARCA_RETIRADA not in libro["bids"]["26592:c"]

        # Y una foto de verdad posterior a la puja (y antes del reset) si
        # la marca, con la hora en UTC.
        libro = _cartera("2026-12-12T10:02:00+00:00")
        r = M.anotar_las_retiradas(libro, _foto_de_la_vuelta("2026-12-12T12:00:00"), YO)
        assert r["marcadas"] == [TARREGA], r
        assert libro["bids"]["26592:c"][M.MARCA_RETIRADA] == "2026-12-12T11:00:00+00:00"

    # Con el proceso en UTC (el job sin `TZ`), el sello es hora UTC y se
    # lee como tal: la misma vuelta tampoco marca nada.
    if PUEDE_CAMBIAR_LA_ZONA:
        with _Entorno(**{ENV: "1"}), _ZonaDelProceso("UTC"):
            libro = _cartera("2026-12-12T10:02:00+00:00")
            r = M.anotar_las_retiradas(libro, _foto_de_la_vuelta("2026-12-12T10:00:05"), YO)
            assert r["available"] and r["marcadas"] == [], r


def _tablon_del_reset_de_la_cartera():
    # El reset del dom 13/12: las 07:00 de Madrid, 06:00 UTC. Se lo lleva
    # Pollo y el tablon publica dos pujas perdedoras por encima de la
    # nuestra: fuimos terceros. Una derrota de verdad.
    cuando = int(datetime(2026, 12, 13, 6, 5, tzinfo=timezone.utc).timestamp())
    return [{"event_id": "ev-1312", "date": cuando, "type": "market",
             "content": [_op(TARREGA, POLLO, 2_400_000,
                             (LUISMI, 2_300_000), (OTRO, 2_250_000))]}]


def test_la_ultima_vuelta_antes_del_reset_no_convierte_una_derrota_en_cancelada():
    """
    Las vueltas de la madrugada (cron-job.org): 04:45 y 04:50 de Madrid, y
    la siguiente ya a las 07:15, despues del reset. En la de las 04:50 la
    foto se sella «04:50» y la cartera puja a las 03:51 UTC. Leida como
    UTC, la foto parecia de despues de la puja y la marcaba; la vuelta de
    las 07:15 ya es posterior al reset y no la desmarcaba. En el reset
    fuimos terceros: el libro limpio decia CANCELADA (por la FOTO) en vez
    de PERDIDA, y la derrota salia de la cuenta y de la mediana.
    """
    with _Entorno(**{ENV: "1"}), _en_el_job(), tempfile.TemporaryDirectory() as d:
        ruta, tablon = _escribir(d, _cartera("2026-12-13T03:51:00+00:00"), [])

        # La vuelta de las 04:50 de Madrid: la foto, del principio; la
        # puja, despues.
        with _Reloj("2026-12-13T03:52:00+00:00"):
            r = libro_mod.sync_bid_outcomes(
                YO, board_path=tablon, path=ruta, roster=[{"id": 1599}],
                snapshot=_foto_de_la_vuelta("2026-12-13T04:50:00"))
        guardado = json.loads(ruta.read_text(encoding="utf-8"))
        assert M.MARCA_RETIRADA not in guardado["bids"]["26592:c"], guardado
        assert (r["pending"], r["cancelled"]) == (1, 0), r

        # La vuelta de las 07:15 de Madrid, con el tablon del reset.
        tablon.write_text(json.dumps(_tablon_del_reset_de_la_cartera()), encoding="utf-8")
        with _Reloj("2026-12-13T06:16:00+00:00"):
            r = libro_mod.sync_bid_outcomes(
                YO, board_path=tablon, path=ruta, roster=[{"id": 1599}],
                snapshot=_foto_de_la_vuelta("2026-12-13T07:15:00"))
        guardado = json.loads(ruta.read_text(encoding="utf-8"))
        entrada = guardado["bids"]["26592:c"]
        assert M.MARCA_RETIRADA not in entrada, entrada
        assert entrada["outcome"] == "LOST" and entrada["margin"] == 189_717, entrada
        assert (r["won"], r["lost"], r["cancelled"], r["pending"]) == (0, 1, 0, 0), r
        assert (r["lost_with_margin"], r["median_lost_margin"]) == (1, 189_717), r
        r = libro_mod.summary(guardado, board=_tablon_del_reset_de_la_cartera(), yo=YO,
                              target_source="SUBASTA_CARTERA")
        assert (r["lost"], r["cancelled"]) == (1, 0), r

        # La misma madrugada con otra hora (REPRO B): puja a las 04:10 UTC
        # y foto sellada «05:08» (04:08 UTC, de antes de la puja).
        libro = _cartera("2026-12-13T04:10:00+00:00")
        r = M.anotar_las_retiradas(libro, _foto_de_la_vuelta("2026-12-13T05:08:00"), YO)
        assert r["available"] and r["marcadas"] == [], r


# ------------------------------------------------------------------
# 6. EL DISCO, EL PANEL Y EL LOG
# ------------------------------------------------------------------

def _panel_con(d, libro, tablon):
    """`dashboard_state._libro_de_pujas` con el libro y el tablon en `d`."""
    ruta, camino = _escribir(d, libro, tablon)
    antes = (libro_mod.LEDGER_PATH, libro_mod.BOARD_EVENTS_PATH)
    libro_mod.LEDGER_PATH, libro_mod.BOARD_EVENTS_PATH = ruta, camino
    try:
        from src.telemetry.dashboard_state import _libro_de_pujas
        return _libro_de_pujas()
    finally:
        libro_mod.LEDGER_PATH, libro_mod.BOARD_EVENTS_PATH = antes


def test_el_disco_y_el_panel_salen_limpios():
    with _Entorno(**{ENV: "1"}), tempfile.TemporaryDirectory() as d:
        filas = _panel_con(d, _libro(), _tablon())
        assert len(filas) == 6, filas
        assert [f["name"] for f in filas] == [
            "Sergio Herrera", "David Soria", "David Otorbi", "Tárrega", "Boyomo", "Zabiri"], filas
        assert set(filas[0]) == {"name", "amount", "outcome", "source", "margin", "placed_at"}
        estado = {f["name"]: (f["outcome"], f["margin"]) for f in filas}
        assert estado["Tárrega"] == (M.CANCELADA, None) and estado["Boyomo"] == ("LOST", 129_441), estado
        # El resumen sin libro lee el del disco y su tablon.
        ruta, camino = _escribir(d, _libro(), _tablon())
        antes = (libro_mod.LEDGER_PATH, libro_mod.BOARD_EVENTS_PATH)
        libro_mod.LEDGER_PATH, libro_mod.BOARD_EVENTS_PATH = ruta, camino
        try:
            r = libro_mod.summary()
        finally:
            libro_mod.LEDGER_PATH, libro_mod.BOARD_EVENTS_PATH = antes
        assert (r["won"], r["lost"], r["cancelled"]) == (2, 2, 2), r
        # Con una ruta propia y sin tablon, solo se junta (no lee el de produccion).
        r = libro_mod.summary(path=ruta)
        assert (r["placed"], r["cancelled"]) == (6, 0), r
        # Si el libro limpio falla, `None` y el panel lista lo de siempre
        # (mejor eso que un libro vacio).
        original = M.limpiar

        def _rota(*_a, **_k):
            raise RuntimeError("roto")

        M.limpiar = _rota
        try:
            assert M.filas_del_panel() is None
            filas = _panel_con(d, _libro(), _tablon())
        finally:
            M.limpiar = original
        assert len(filas) == 8 and sum(f["name"] == "Tárrega" for f in filas) == 2, filas


def test_la_linea_del_log_nombra_las_canceladas_solo_con_el_interruptor():
    fuente = (RAIZ / "src" / "autopilot.py").read_text(encoding="utf-8")
    # La linea de siempre, tal cual.
    assert (
        'f"Libro de pujas: {bid_outcomes[\'won\']} ganadas y "\n'
        '            f"{bid_outcomes[\'lost\']} perdidas; nos ganan por "\n'
        '            f"{bid_outcomes[\'median_lost_margin\']:,} de mediana."\n'
        '            .replace(",", ".")'
    ) in fuente
    # Y la de las canceladas, solo si el resumen trae `cancelled`, que
    # solo trae con el interruptor puesto. Fuera del `if` de la mediana:
    # si todas las derrotas eran canceladas, tambien se dice.
    assert '\n    if bid_outcomes.get("cancelled"):\n' in fuente
    assert "canceladas por nosotros" not in fuente, "no siempre las retiramos nosotros"
    with _Entorno():
        assert "cancelled" not in libro_mod.summary(_libro(), board=_tablon(), yo=YO)
    with _Entorno(**{ENV: "1"}):
        assert libro_mod.summary(_libro(), board=_tablon(), yo=YO)["cancelled"] == 2


# ------------------------------------------------------------------
# 7. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    basura = [None, 7, "x", [], {"bids": None}, {"bids": {"a": 1, "b": None}},
              {"bids": {"a": {"player_id": "x", "placed_at": "ayer", "outcome": None}}},
              {"bids": {"a": {"player_id": 5, "placed_at": 7, "amount": "x"}}}]
    tablones = [None, 7, "x", {}, {"events": None}, [None, {"type": "market", "date": "x"}],
                [{"type": "market", "date": 1796450797, "content": [None, {"player": "x"},
                                                                      {"player": TARREGA, "to": 5,
                                                                       "bids": [None, 3]}]}]]
    with _Entorno(**{ENV: "1"}):
        for libro in basura:
            for tablon in tablones:
                assert isinstance(M.limpiar(libro, tablon, YO), list)
                assert isinstance(M.limpiar(libro, tablon), list)
            assert isinstance(M.anotar_las_retiradas(libro, _foto([]), YO), dict)
            assert isinstance(M.anotar_las_retiradas(libro, "x", YO), dict)
            if isinstance(libro, dict) and isinstance(libro.get("bids"), dict):
                assert isinstance(libro_mod.summary(libro, board=tablones[-1], yo="x"), dict)
        assert M.lo_que_dice_el_tablon(None, YO, 1) is None
        # Sin jugador no casa con las operaciones sin jugador del tablon.
        sin_jugador = [{"type": "market", "date": 1796450797,
                        "content": [{"to": {"id": POLLO}, "amount": 1}]}]
        reset = datetime(2026, 12, 5, 6, 0, tzinfo=timezone.utc)
        assert M._ops_del_reset(M._mercados(sin_jugador), reset, None) == []
        assert M._ops_del_reset(M._mercados(sin_jugador), reset, TARREGA) == []
        assert M.lo_que_dice_el_tablon([("e", {"to": None, "bids": "x"})], YO, None) is not None
        assert M.leer_el_tablon("/no/existe.json") == []
        with tempfile.TemporaryDirectory() as d:
            assert M.filas_del_panel(ruta_libro=Path(d) / "no.json",
                                     ruta_tablon=Path(d) / "no.json") == []


TESTS = [
    test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml,
    test_apagado_el_resumen_de_siempre,
    test_apagado_la_vuelta_no_marca_nada_y_el_panel_lista_tal_cual,
    test_puesto_el_resumen_limpio,
    test_puesto_cada_caso_con_su_porque,
    test_puesto_lo_que_el_tablon_no_sabe,
    test_puesto_lo_ganado_sigue_ganado_y_los_managers_no_se_miran,
    test_quienes_somos_sale_de_lo_ganado,
    test_la_foto_marca_y_desmarca,
    test_la_foto_no_marca_lo_que_no_sabe,
    test_la_vuelta_puesta_marca_cierra_y_cuenta_limpio,
    test_la_puja_de_la_misma_vuelta_no_sale_cancelada,
    test_la_ultima_vuelta_antes_del_reset_no_convierte_una_derrota_en_cancelada,
    test_el_disco_y_el_panel_salen_limpios,
    test_la_linea_del_log_nombra_las_canceladas_solo_con_el_interruptor,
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
