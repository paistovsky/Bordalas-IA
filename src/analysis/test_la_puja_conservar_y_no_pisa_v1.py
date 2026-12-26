"""
EL CRUCE DE LA RONDA (26/12/2026, V6, pieza B). Guardia de tres
interruptores de `src/actions/la_ronda_de_la_manana.py` puestos A LA VEZ:

    BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA     la puja de cada candidato, segun
                                          la segunda puja esperada (nunca
                                          mas que la de siempre)
    BORDALAS_CONSERVAR_SE_RESPETA         la salida no acepta ni publica a
                                          un conservado de la orden, y el
                                          colchon no lo cuenta
    BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE   dentro de la ventana del cierre,
                                          la caja se queda en su objetivo

Cada uno tiene su guardia; esta mira que juntos no se pisen. La puja
segun la segunda va con su interruptor de bajar la puja
(BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_BAJA_LA_PUJA, revision de la V6): en
`decidir`, cada estado con el y sin el (sin el, ninguna puja baja del
maximo); en `correr`, con el (la regla entera) y el
caso del cierre tambien sin el.

QUE SE COMPRUEBA

    1. APAGADOS LOS TRES = MAIN: la huella de `decidir` en los 3.000
       estados de mentira es la de main (la de
       `test_la_ronda_no_pisa_el_cierre_v1`), y `correr` con los tres
       apagados no mira la segunda, ni la orden, ni el reloj del cierre (si
       los mirara, revientan) y hace lo mismo que sin tocarlos.
    2. En `decidir`, en los 3.000 estados, con estimaciones al azar,
       conservados al azar y la ventana dentro (objetivo 0 y el millon),
       fuera y sin reloj, los tres a la vez:
         - no lanza;
         - no puja mas que hoy: cada puja, como mucho la de siempre de ese
           jugador (y la de un manager, la de siempre justa); lo que la
           regla no puja, no se puja;
         - no vende a un conservado (ni acepta su oferta ni lo publica), y
           lo demas que no es pujar es lo de CONSERVAR SE RESPETA solo (la
           puja y el cierre no tocan la salida);
         - no pisa el cierre: dentro, la caja menos todo lo pujado se queda
           en el objetivo; sin reloj, ni una puja; fuera, lo mismo que sin
           el cierre;
         - y la sombra de la puja, en el cruce, no cambia nada.
    3. En `correr`, con los tres interruptores puestos (la segunda, la
       orden y el reloj del cierre de mentira, sin libros ni red): no
       lanza (ningun motivo ERROR), lo mismo que en `decidir` sobre lo que
       manda al escritor, y el motivo dice por que no puja.
"""

import json
import os
import random
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from src.actions import la_ronda_de_la_manana as R   # noqa: E402
from src.analysis import conservar_se_respeta as C   # noqa: E402
from src.gestor import la_segunda_puja as L          # noqa: E402
from src.analysis.test_la_ronda_no_pisa_el_cierre_v1 import (  # noqa: E402
    CAL, ESTADOS_DE_LA_HUELLA, HUELLA_DE_MAIN, la_huella, un_estado,
)

ENV_SEGUNDA = "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA"
ENV_SOMBRA = "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_EN_SOMBRA"
ENV_BAJA = "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_BAJA_LA_PUJA"
ENV_CONSERVAR = "BORDALAS_CONSERVAR_SE_RESPETA"
ENV_NO_PISA = "BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE"
ENV_COLCHON = "BORDALAS_EL_CIERRE_DEJA_EL_COLCHON"
ENV_PRIMAS = "BORDALAS_LAS_PRIMAS_MEDIDAS"
LOS_TRES = (ENV_SEGUNDA, ENV_CONSERVAR, ENV_NO_PISA)
MILLON = 1_000_000

# Los de la verja que no cambian la ronda (se dejan como esten).
DE_LA_VERJA = frozenset({"BORDALAS_VIGILA_DATA"})


class _Entorno:
    """EL ENTORNO NO DECIDE ESTA GUARDIA (doctrina 104: la verja corre con
    los de produccion encendidos). Dentro del `with`, ningun `BORDALAS_*`
    (menos `DE_LA_VERJA`) ni `GITHUB_RUN_ID`, y solo los que se pasan; al
    salir, el entorno de antes."""

    def __init__(self, **valores):
        self.valores = valores

    def __enter__(self):
        self.antes = {k: v for k, v in os.environ.items()
                      if (k.startswith("BORDALAS_") and k not in DE_LA_VERJA)
                      or k == "GITHUB_RUN_ID"}
        for k in self.antes:
            os.environ.pop(k, None)
        for k, v in self.valores.items():
            if v is not None:
                os.environ[k] = v
        return self

    def __exit__(self, *a):
        for k in [k for k in os.environ
                  if (k.startswith("BORDALAS_") and k not in DE_LA_VERJA)
                  or k == "GITHUB_RUN_ID"]:
            os.environ.pop(k, None)
        os.environ.update(self.antes)
        return False


class _Sustituye:
    """Cambia atributos de modulos SOLO dentro del `with`."""

    def __init__(self, cambios):
        self.cambios = list(cambios)

    def __enter__(self):
        self.antes = [(o, n, getattr(o, n)) for o, n, _ in self.cambios]
        for o, n, v in self.cambios:
            setattr(o, n, v)
        return self

    def __exit__(self, *a):
        for o, n, v in reversed(self.antes):
            setattr(o, n, v)
        return False


def _pujas(acciones):
    return {a["player_id"]: a["importe"] for a in acciones if a.get("accion") == "PUJAR"}


def _no_pujar(acciones):
    return [a for a in acciones if a.get("accion") != "PUJAR"]


def _est(p_rival, p50, p75, p20=0.0):
    return {"p_rival": p_rival, "se_espera_rival": p_rival >= L.UMBRAL_DE_RIVAL,
            "p20": p20, "p50": p50, "p75": p75, "p90": p75, "n_rivales": 1.0, "n": 50,
            "n_efectivo": 30.0}


def _segunda(estimar, sombra=False, baja=True):
    """Lo que `correr` le pasa a `decidir` con la puja segun la segunda
    (`baja`: con el de bajar la puja; `correr` lo pone segun el entorno)."""
    return {"estimar": estimar, "decisiones": [], "subastas": 0, "sombra": sombra,
            "baja_la_puja": baja}


def _al_azar(semilla):
    """Un estimador de mentira, fijo para cada `semilla` y jugador: sin
    datos, sin rival, rival por debajo o rival por encima."""
    def estimar(pid, precio, ficha):
        g = random.Random(semilla * 7_919 + int(pid))
        return g.choice((
            None, _est(0.2, 0.0, 0.0),
            _est(0.8, g.uniform(0.95, 1.05), g.uniform(1.0, 1.1)),
            _est(0.97, 1.3, 1.5, p20=g.uniform(1.05, 1.3)),
            _est(g.random(), g.choice((0.0, g.uniform(0.9, 1.5))), g.uniform(1.0, 1.8),
                 p20=g.choice((0.0, g.uniform(0.9, 1.4))))))
    return estimar


def _conservados(estado, semilla):
    """Conservados al azar: de la plantilla, del libro y del mercado (los
    del mercado se pueden volver a comprar: conservar solo frena la
    salida)."""
    g = random.Random(semilla)
    todos = sorted(set(estado["plantilla"]) | {int(k) for k in estado["libro"]}
                   | set(estado["mercado"]))
    return {p for p in todos if g.random() < 0.35}


# ------------------------------------------------------------------
# 1. APAGADOS LOS TRES = MAIN
# ------------------------------------------------------------------

def test_apagados_los_tres_la_huella_de_main():
    for primas, huella in HUELLA_DE_MAIN.items():
        with _Entorno(**{ENV_PRIMAS: primas}):
            assert la_huella(R.decidir) == huella, (primas, la_huella(R.decidir))
            # Pasando nada de lo de los tres (lo que `correr` pasa apagado).
            assert la_huella(R.decidir, segunda_puja=None, no_pisa_el_cierre=None) == huella


def _revienta(*a, **k):
    raise RuntimeError("apagado no se mira")


def test_correr_con_los_tres_apagados_no_los_mira():
    claves = {"BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1"}
    with tempfile.TemporaryDirectory() as d:
        with _Entorno(**claves):
            hoy = _correr(d, saldo=5_000_000)
        with _Entorno(**claves), _Sustituye([
                (R, "la_segunda_de_la_vuelta", _revienta),
                (R, "la_ventana_del_cierre", _revienta),
                (R, "el_objetivo_del_cierre", _revienta),
                (C, "_de_la_orden", _revienta)]):
            r = _correr(d, saldo=5_000_000, sin_parches=True)
    assert not str(r["motivo"]).startswith("ERROR"), r["motivo"]
    assert r["acciones"] == hoy["acciones"] and r["motivo"] == hoy["motivo"], (r, hoy)
    for clave in ("la_puja_segun_la_segunda", "no_pisa_el_cierre", "conservar_no_se_vende"):
        assert clave not in r, (clave, r)


# ------------------------------------------------------------------
# 2. LOS TRES EN `decidir`, EN LOS 3.000 ESTADOS
# ------------------------------------------------------------------

def test_los_tres_a_la_vez_en_los_estados_de_mentira():
    vistas = {"pujas_dentro": 0, "frenadas": 0, "no_vendidos": 0, "mas_bajas": 0,
              "no_pujadas": 0, "conservado_comprado": 0}
    for primas in (None, "1"):
        with _Entorno(**{ENV_PRIMAS: primas}):
            for i in range(ESTADOS_DE_LA_HUELLA):
                estado = un_estado(i)
                cons = _conservados(estado, i)
                hoy = R.decidir(**estado)
                solo_conservar = R.decidir(**estado, no_se_vende=cons)
                vistas["no_vendidos"] += len(
                    {a["player_id"] for a in _no_pujar(hoy)} & cons)
                for no_pisa in ({"dentro": True, "objetivo": 0},
                                {"dentro": True, "objetivo": MILLON},
                                {"dentro": False, "objetivo": MILLON},
                                {"dentro": None, "objetivo": 0}):
                    # Con el de bajar la puja y sin el.
                    for baja in (True, False):
                        pisa_aqui = dict(no_pisa)
                        seg = _segunda(_al_azar(i), baja=baja)
                        a = R.decidir(**estado, segunda_puja=seg, no_se_vende=cons,
                                      no_pisa_el_cierre=pisa_aqui)
                        _el_cruce(i, estado, cons, hoy, solo_conservar, seg, pisa_aqui, a,
                                  vistas)
                    # La sombra, en el cruce, no cambia nada.
                    pisa = {k: v for k, v in no_pisa.items() if k in ("dentro", "objetivo")}
                    sombra = R.decidir(**estado, segunda_puja=_segunda(_al_azar(i), True),
                                       no_se_vende=cons, no_pisa_el_cierre=dict(pisa))
                    sin = R.decidir(**estado, no_se_vende=cons, no_pisa_el_cierre=dict(pisa))
                    assert sombra == sin, (i, pisa, sombra, sin)
    # Que la prueba pase por todo (no solo por lo facil).
    for clave, minimo in (("pujas_dentro", 50), ("frenadas", 50), ("no_vendidos", 100),
                          ("mas_bajas", 30), ("no_pujadas", 50),
                          ("conservado_comprado", 5)):
        assert vistas[clave] >= minimo, (clave, vistas)


def _el_cruce(i, estado, cons, hoy, solo_conservar, seg, no_pisa, a, vistas):
    """Lo que tiene que cumplir `a` (los tres a la vez) en el estado `i`."""
    pujas, de_siempre = _pujas(a), _pujas(hoy)
    # NO VENDE A UN CONSERVADO; lo demas que no es pujar, lo de conservar.
    assert not {x["player_id"] for x in _no_pujar(a)} & cons, (i, cons, a)
    assert _no_pujar(a) == _no_pujar(solo_conservar), (i, no_pisa, a)
    # NO PUJA MAS QUE HOY.
    decisiones = {d["player_id"]: d for d in seg["decisiones"]}
    for pid, importe in pujas.items():
        assert pid in estado["mercado"], (i, pid)
        if pid in estado["de_managers"]:
            assert importe == R.la_puja(estado["mercado"][pid]), (i, pid, importe)
            continue
        d = decisiones[pid]
        assert d["accion"] == "PUJAR" and d["final"] == "PUJA", (i, d)
        assert 0 <= importe <= d["maximo"] <= R.TOPE_POR_VIAJE, (i, pid, importe, d)
        if pid in de_siempre:
            assert d["maximo"] == de_siempre[pid] and importe <= de_siempre[pid], (i, pid, d)
        if importe < d["maximo"]:
            # Sin el de bajar la puja, ninguna baja del maximo.
            assert seg.get("baja_la_puja") is True, (i, pid, importe, d)
            vistas["mas_bajas"] += 1
        if pid in cons:
            vistas["conservado_comprado"] += 1
    for d in seg["decisiones"]:
        assert d["final"], (i, d)
        if d["accion"] != "PUJAR":
            assert d["player_id"] not in pujas, (i, d)
            if d["player_id"] in de_siempre:
                vistas["no_pujadas"] += 1
    # NO PISA EL CIERRE.
    pujado = sum(pujas.values())
    if no_pisa["dentro"] is True:
        if pujado:
            vistas["pujas_dentro"] += 1
            assert no_pisa["caja"] is not None, (i, no_pisa)
            assert no_pisa["caja"] - pujado >= no_pisa["objetivo"], (i, no_pisa, a)
        vistas["frenadas"] += bool(no_pisa.get("frenadas"))
    elif no_pisa["dentro"] is None:
        assert pujas == {}, (i, a)
    else:
        sin_cierre = R.decidir(**estado, segunda_puja=_segunda(
            _al_azar(i), baja=seg.get("baja_la_puja")), no_se_vende=cons)
        assert a == sin_cierre, (i, a, sin_cierre)


# ------------------------------------------------------------------
# 3. LOS TRES EN `correr`
# ------------------------------------------------------------------

YO = 77
SUBE = 777_001              # del Computer, 1,5 M, +30.000
SUBE_B = 777_002            # del Computer, 900.000, +30.000
CONSERVADO = 777_050        # de la ronda, en la plantilla; el Computer ofrece
OTRO = 777_051              # de la ronda, en la plantilla; baja: a la venta
AHORA = datetime(2026, 12, 16, 9, 10, tzinfo=timezone.utc)   # mie 10:10: escribe
DENTRO = {"reset": "2026-12-17T06:00:00+00:00", "horas": 55.0, "dentro": True,
          "ronda": {"jornada": 17, "inicio": "2026-12-19T14:00:00+01:00", "aparte": False}}
FUERA = {**DENTRO, "horas": 79.0, "dentro": False}
SIN_RELOJ = {"reset": None, "ronda": None, "horas": None, "dentro": None}


def _ficha(precio, sube):
    return {"price": precio, "priceIncrement": sube, "status": "ok", "points": 40,
            "playedHome": 5, "playedAway": 5, "position": 2}


def _foto(saldo):
    plantilla = ([{"id": CONSERVADO, "price": 2_800_000}, {"id": OTRO, "price": 3_000_000}]
                 + [{"id": 777_100 + n, "price": 1_000_000} for n in range(9)])
    catalogo = {str(p["id"]): _ficha(p["price"], -10_000) for p in plantilla}
    catalogo[str(SUBE)] = _ficha(1_500_000, 30_000)
    catalogo[str(SUBE_B)] = _ficha(900_000, 30_000)
    return {
        "league": {"user": {"id": YO}},
        "market": {"status": {"balance": saldo, "maximumBid": 20_000_000},
                   "sales": [{"player": {"id": SUBE}, "user": None, "price": 1_500_000},
                             {"player": {"id": SUBE_B}, "user": None, "price": 900_000}],
                   "offers": [{"id": 81, "status": "waiting", "amount": 2_900_000,
                               "from": None, "requestedPlayers": [{"id": CONSERVADO}]}]},
        "my_team": plantilla,
        "catalog": {"data": {"players": catalogo}},
    }


class _Escritor:
    llamadas: list = []

    def _ok(self, *a, **k):
        type(self).llamadas.append(k)
        return {"sent": True, "success": True, "http_status": 200}

    accept_offer = list_player_for_sale = cancel_bid = place_bid = _ok


def _correr(carpeta, saldo, ventana=None, estimaciones=None, conservados=(),
            sin_parches=False):
    """`correr` con el reloj fijo (70 h a la jornada), el calendario de la
    prueba del cierre, y de mentira la ventana del cierre, la segunda (sin
    leer libros) y los conservados de la orden (sin leer la orden). Con
    `sin_parches`, solo el reloj."""
    calendario = Path(carpeta) / "calendario.json"
    calendario.write_text(json.dumps(CAL))
    cambios = [(R, "horas_a_la_jornada", lambda ahora, *a, **k: 70.0),
               (R, "_puede_escribir", lambda ahora: True), (R, "CALENDARIO", calendario)]
    if not sin_parches:
        cambios += [
            (R, "la_ventana_del_cierre", lambda ahora, *a, **k: dict(ventana or DENTRO)),
            (R, "la_segunda_de_la_vuelta", lambda ahora=None, subastas=None, sombra=False:
             _segunda(lambda pid, precio, ficha: (estimaciones or {}).get(pid), sombra)),
            (C, "_de_la_orden", lambda ruta=None, ahora=None: frozenset(conservados))]
    ruta = Path(carpeta) / "la_ronda.json"
    ruta.write_text(json.dumps({str(CONSERVADO): 2_679_900, str(OTRO): 2_900_000}))
    _Escritor.llamadas = []
    with _Sustituye(cambios):
        return R.correr({"snapshot": _foto(saldo)}, 600, escritor_factory=_Escritor,
                        ahora=AHORA, libro_ruta=ruta)


def test_correr_con_los_tres_a_la_vez():
    base = {"BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1"}
    los_tres = {**base, **{k: "1" for k in LOS_TRES}, ENV_BAJA: "1"}
    # La de siempre de cada uno (con caja de sobra): a 70 h, la prima de la
    # cartera (sin las primas medidas).
    with tempfile.TemporaryDirectory() as d, _Entorno(**base):
        rico = _correr(d, 50_000_000, sin_parches=True)
    de_siempre = _pujas(rico["acciones"])
    assert de_siempre == {SUBE: 1_569_900, SUBE_B: 1_009_900}, de_siempre
    assert ("ACEPTAR_OFERTA_DEL_COMPUTER", CONSERVADO) in {
        (a["accion"], a["player_id"]) for a in rico["acciones"]}, rico["acciones"]
    assert ("PONER_A_LA_VENTA", OTRO) in {
        (a["accion"], a["player_id"]) for a in rico["acciones"]}, rico["acciones"]
    estimaciones = (
        {},                                                        # sin datos
        {SUBE: _est(0.2, 0.0, 0.0), SUBE_B: _est(0.2, 0.0, 0.0)},  # sin rival
        {SUBE: _est(0.97, 1.3, 1.5, p20=1.2)},                     # rival por encima
        {SUBE: _est(0.8, 1.0, 1.02), SUBE_B: _est(0.97, 1.3, 1.5, p20=1.2)},
    )
    vistas = set()
    for saldo in (-1_000_000, 1_600_000, 2_520_000, 2_600_000, 3_500_000, 5_000_000):
        for colchon in (None, "1"):
            objetivo = MILLON if colchon else 0
            for ventana in (DENTRO, FUERA, SIN_RELOJ):
                for est in estimaciones:
                    for cons in ((), (CONSERVADO,), (OTRO, SUBE), (CONSERVADO, OTRO)):
                        with tempfile.TemporaryDirectory() as d, \
                                _Entorno(**los_tres, **{ENV_COLCHON: colchon}):
                            r = _correr(d, saldo, ventana, est, cons)
                        caso = (saldo, colchon, ventana["dentro"], est, cons)
                        # NO LANZA.
                        assert not str(r["motivo"]).startswith("ERROR"), (caso, r["motivo"])
                        pujas = _pujas(r["acciones"])
                        # NO VENDE A UN CONSERVADO (ni lo manda al escritor).
                        assert not {a["player_id"] for a in _no_pujar(r["acciones"])} \
                            & set(cons), (caso, r["acciones"])
                        for k in _Escritor.llamadas:
                            if "price" in k:                    # a la venta
                                assert k["player_id"] not in cons, (caso, k)
                            if CONSERVADO in cons:              # su oferta, la 81
                                assert k.get("offer_id") != 81, (caso, k)
                        # La salida dice cuales de su libro no vende.
                        de_su_libro = sorted(set(cons) & {CONSERVADO, OTRO})
                        assert r.get("conservar_no_se_vende", []) == de_su_libro, (caso, r)
                        # NO PUJA MAS QUE HOY.
                        for pid, importe in pujas.items():
                            assert importe <= de_siempre[pid], (caso, pid, importe)
                            if importe < de_siempre[pid]:
                                vistas.add("mas_baja")
                        decisiones = r["la_puja_segun_la_segunda"]["decisiones"]
                        for dec in decisiones:
                            if dec["accion"] != "PUJAR":
                                assert dec["player_id"] not in pujas, (caso, dec)
                        # NO PISA EL CIERRE.
                        pujado = sum(pujas.values())
                        if ventana["dentro"] is True and pujado:
                            vistas.add("dentro")
                            assert saldo - pujado >= objetivo, (caso, pujas)
                        if ventana["dentro"] is None:
                            assert pujas == {}, (caso, pujas)
                            # (o la ronda ya se habia cortado antes: sin colchon)
                            assert r["no_pisa_el_cierre"]["motivo"] in (
                                "SIN_RELOJ", "CORTE_PREVIO"), (caso, r)
                        if ventana["dentro"] is True and saldo - min(
                                de_siempre.values()) < objetivo and not pujas:
                            vistas.add("frenada")
                        # Si no se hace nada, el motivo dice por que.
                        if not r["acciones"]:
                            assert r["motivo"] in ("NADA_QUE_HACER", "NO_PISA_EL_CIERRE",
                                                   R.FRENO_SEGUNDA), (caso, r["motivo"])
                        json.dumps(r, default=str)
    assert vistas == {"mas_baja", "dentro", "frenada"}, vistas


def test_correr_la_puja_mas_baja_cabe_en_el_cierre_y_la_de_siempre_no():
    """El cruce que importa: dentro de la ventana con el millon y 2.520.000
    de caja. Hoy la ronda puja SUBE_B (1.009.900: va primero, sube mas por
    euro) y SUBE ya no cabe (1.510.100 - 1.569.900 < 1 M). Con la regla y
    el de bajar la puja, SUBE_B no se puja (rival esperado por encima; la
    de siempre pasaba todos los topes: SEGUNDA_PUJA_POR_ENCIMA) y SUBE, sin
    rival esperado, va a 1.519.900 (precio + 1 % en 9.900): la de siempre
    (1.569.900) tampoco cabria sola (950.100 < 1 M), la mas baja si
    (1.000.100). Ni un euro por encima de la de siempre, la caja en el
    millon y el conservado sin vender. SUBE es de LAS QUE SOLO CABEN CON LA
    REGLA (la otra pasada: la de siempre no la pujaba): no cuenta como
    comparable, cuenta en `nuevas_que_caben`, y la sombra lo ve igual. Sin
    el de bajar la puja, solo no se puja a SUBE_B: SUBE no cabe y no se
    compra nada."""
    base = {"BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1", ENV_COLCHON: "1",
            ENV_CONSERVAR: "1", ENV_NO_PISA: "1"}
    sin_rival = {SUBE: _est(0.2, 0.0, 0.0), SUBE_B: _est(0.97, 1.3, 1.5, p20=1.2)}
    with tempfile.TemporaryDirectory() as d, _Entorno(**base):
        hoy = _correr(d, 2_520_000, DENTRO, sin_rival, (CONSERVADO,))
    assert _pujas(hoy["acciones"]) == {SUBE_B: 1_009_900}, hoy["acciones"]
    with tempfile.TemporaryDirectory() as d, \
            _Entorno(**base, **{ENV_SEGUNDA: "1", ENV_BAJA: "1"}):
        r = _correr(d, 2_520_000, DENTRO, sin_rival, (CONSERVADO,))
    assert _pujas(r["acciones"]) == {SUBE: 1_519_900}, r["acciones"]
    assert 2_520_000 - 1_519_900 >= MILLON > 2_520_000 - 1_569_900
    assert ("ACEPTAR_OFERTA_DEL_COMPUTER", CONSERVADO) not in {
        (a["accion"], a["player_id"]) for a in r["acciones"]}, r["acciones"]
    s = r["la_puja_segun_la_segunda"]
    finales = {dd["player_id"]: dd["final"] for dd in s["decisiones"]}
    assert finales == {SUBE: "PUJA", SUBE_B: R.FRENO_SEGUNDA}, finales
    assert (s["no_pujadas"], s["cuentan"], s["mas_bajas"]) == (1, 1, 0), s
    assert s["nuevas_que_caben"] == 1, s
    assert s["con_la_regla_tambien"] == [{"player_id": SUBE, "importe": 1_519_900}], s
    assert r["no_pisa_el_cierre"]["motivo"] == "DENTRO_CON_CAJA", r["no_pisa_el_cierre"]
    # EN SOMBRA (con el de bajar la puja): se puja lo de hoy y la otra pasada
    # ve que con la regla entraria SUBE. Antes contaba en `fuera` sin aviso.
    with tempfile.TemporaryDirectory() as d, \
            _Entorno(**base, **{ENV_SOMBRA: "1", ENV_BAJA: "1"}):
        r = _correr(d, 2_520_000, DENTRO, sin_rival, (CONSERVADO,))
    assert _pujas(r["acciones"]) == {SUBE_B: 1_009_900}, r["acciones"]
    s = r["la_puja_segun_la_segunda"]
    assert (s["cuentan"], s["fuera"], s["nuevas_que_caben"]) == (1, {}, 1), s
    assert s["con_la_regla_tambien"] == [{"player_id": SUBE, "importe": 1_519_900}], s
    # SIN EL DE BAJAR LA PUJA: no se puja a SUBE_B y SUBE, a lo de siempre,
    # no cabe en el cierre: nada que comprar, y nada que solo quepa con la
    # regla (ni encendida ni en sombra).
    for interruptor in (ENV_SEGUNDA, ENV_SOMBRA):
        with tempfile.TemporaryDirectory() as d, _Entorno(**base, **{interruptor: "1"}):
            r = _correr(d, 2_520_000, DENTRO, sin_rival, (CONSERVADO,))
        s = r["la_puja_segun_la_segunda"]
        if interruptor == ENV_SEGUNDA:
            assert _pujas(r["acciones"]) == {}, r["acciones"]
        else:
            assert _pujas(r["acciones"]) == {SUBE_B: 1_009_900}, r["acciones"]
        assert s["nuevas_que_caben"] == 0 and s["con_la_regla_tambien"] == [], s
        dec = {dd["player_id"]: dd for dd in s["decisiones"]}
        assert dec[SUBE]["importe"] == 1_569_900 and dec[SUBE]["propuesta"] == 1_519_900, dec


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]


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
