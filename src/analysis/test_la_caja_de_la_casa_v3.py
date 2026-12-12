"""
LA CAJA DE LA CASA EN LA MEJORA NUEVA (09/12/2026, V3). Guardias de los
arreglos de la revision de la V2 a `src/gestor/mejora_sombra.py`
(`BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA`, apagado) y a
`scripts/la_prueba_de_la_mejora.py`.

POR QUE EXISTE

    La revision de la V2 (pizarra, Versiones): «la comprobacion de caja
    tiene que poder fallar y los puntos por M se comparan en el mismo
    horizonte». En la V2 la venta del sustituido contaba desde el mismo
    reset en que se resolvia la puja, solo se miraba hasta el primer plazo,
    la comprobacion aparte era la misma funcion y el recorte de los
    descartados a 8 tiraba los que no cabian: en la prueba hacia atras, 0
    cortados en 40 dias. Y cada compra se media hasta la ultima foto: las
    viejas de octubre con 4-6 rondas y las nuevas con 1-3.

QUE SE COMPRUEBA

    1. La venta sin oferta viva llega en el reset SIGUIENTE (el Computer
       solo compra a las 07:00): una puja que la V2 dejaba pasar, ahora
       falla EN_ROJO en la fase del miercoles; con una oferta viva que
       caduca despues, se cobra desde el reset y pasa.
    2. Las fases salen del calendario entero: la parte 2 de una jornada
       partida pide >= 0 y la ronda que abre su jornada, el colchon de
       1 M; EN_ROJO y SIN_COLCHON se distinguen.
    3. Con la ronda en juego al resolver: 1 M sin ventas, y la venta sin
       oferta llega en el reset de despues de acabar.
    4. La comprobacion aparte (`violaciones`, con la linea de la caja)
       puede fallar, y dice lo mismo que `comprobar_la_caja` en una
       rejilla de cajas.
    5. La propuesta corta lo que la V2 dejaba pasar (el portero sin oferta
       antes del Rayo-Athletic) y lo dice delante en los descartados.
    6. Las ofertas vivas del panel llevan su caducidad, llevada al reset.
    7. La prueba hacia atras mide las dos en el MISMO horizonte: N rondas
       principales tras cada compra, solo con las N cerradas, y lo viejo
       solo en los dias que la sombra simulo; y la caja de verdad en cada
       ronda dice cuando la sombra la habria dejado en rojo.
    8. Encendida, `correr` apunta la fila de la V3 (version 2, linea de la
       caja, cobro de cada venta); apagada, nada (doctrina 104: cada
       prueba quita los BORDALAS_* ajenos mientras corre).
    9. Lo de la revision de la V3: sin nada que empiece despues de
       resolverse, 1 M sin ventas (la compra ya no pasa sin regla); la
       caducidad de la oferta se cuenta desde la hora del panel, no desde
       ahora; con la caja de la vuelta, la base es la de ahora y los
       cobros seguros entran con su hora; y sin `los_objetivos.json` no
       se propone nada (no se sabe a quien guardar).
    10. Lo de la revision de los arreglos (12/12): el criterio 4 cuenta
       EN_ROJO la ronda que la sombra deja en rojo aunque la de verdad no
       tuviera el colchon de 1 M; la 4 suma cada venta con la mas tardia
       de la hora de la decision y la de su propia regla (una venta
       contada antes de tiempo ya no tapa la ronda); un `proteger` que no
       se lee entero no propone nada (SIN_DATOS: objetivos); Yamal no
       sale nunca, aunque no llegue protegido; y la prueba hacia atras
       pasa a `proponer` los protegidos de los objetivos de cada dia.
    11. Lo de la segunda revision (12/12): la regla aparte de la 4 saca
       el reset que resuelve la puja de su mañana, no del `resuelve` de
       la decision (y guarda viva la perdida hasta el mas tardio de los
       dos); la prueba hacia atras dice las rondas que no puede mirar
       (sin fila fresca de la bitacora) y, con un `proteger` que no se
       lee, no simula nada (SIN_DATOS: objetivos), como la vuelta; y el
       nombre de Yamal se compara sin tildes ni espacios de mas.

Sin red, sin `data/`, sin reloj: el mundo se escribe aqui y en carpetas
temporales.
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

from scripts import la_prueba_de_la_mejora as T                      # noqa: E402
from src.analysis import la_caja_de_la_vuelta as C                   # noqa: E402
from src.analysis import test_la_mejora_nueva_en_sombra_v1 as V1     # noqa: E402
from src.gestor import mejora_sombra as M                             # noqa: E402
from src.gestor import xp as X                                        # noqa: E402

ENV = "BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA"
AHORA = V1.AHORA                    # mar 08/12 10:00 UTC: sin ronda en juego
UTC = timezone.utc


class _SinAjenos:
    """Quita mientras corre todos los BORDALAS_* que no son de esta guardia
    (la verja los pone en su corrida con todos) y el numero de vuelta de
    GitHub; pone el de la guardia como se pida. Doctrina 104."""

    def __init__(self, encendida=None):
        self.encendida = encendida

    def __enter__(self):
        self.antes = {k: v for k, v in os.environ.items()
                      if k.startswith("BORDALAS_") or k in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")}
        for k in self.antes:
            os.environ.pop(k, None)
        if self.encendida is not None:
            os.environ[ENV] = "1" if self.encendida else "0"
        return self

    def __exit__(self, *a):
        for k in [k for k in os.environ if k.startswith("BORDALAS_")
                  or k in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")]:
            os.environ.pop(k, None)
        os.environ.update(self.antes)


def _t(texto):
    return datetime.fromisoformat(texto).astimezone(UTC)


# ============================================================
# 1. LA VENTA SIN OFERTA LLEGA EN EL RESET SIGUIENTE
# ============================================================

def test_la_venta_sin_oferta_llega_en_el_reset_siguiente():
    caja = M.la_caja_del_plan(500_000, V1._rondas(), AHORA, maximo_de_puja=20_000_000)
    # Se resuelve el mie 09/12 a las 07:00; sin oferta viva, el Computer
    # ofrece por el sustituido en el reset del jue 10/12.
    assert caja["resuelve"] == "2026-12-09T06:00:00+00:00"
    assert caja["cobra_desde"] == caja["resuelve"]
    assert caja["cobra_sin_oferta"] == "2026-12-10T06:00:00+00:00"
    assert [(p["que"], p["jornada"], p["umbral"]) for p in caja["puntos"]] == [
        ("SUELTO", 8, 0), ("PLAZO", 16, M.KAPPA)]

    sin_oferta = M.cuando_se_cobra(caja, None, 2_000_000)
    assert sin_oferta == {"venta": 1_900_000, "cobra": "2026-12-10T06:00:00+00:00",
                          "venta_de": "95_POR_CIENTO", "oferta": None}
    # LA V2 la daba por buena (la venta, desde el reset de la puja)...
    assert M.comprobar_la_caja(caja, 1_000_000, 1_900_000) == []
    # ... y con la regla de la casa falla: en el Rayo-Athletic del mie a
    # las 20:00 la venta aun no ha llegado y saldo - pujas queda en rojo.
    malas = M.comprobar_la_caja(caja, 1_000_000, [sin_oferta | {"importe": 1_900_000}])
    assert len(malas) == 1, malas
    assert malas[0] == "SUELTO 2026-12-09T20:00:00+01:00: -500000 < 0 (EN_ROJO)", malas
    # El plazo del vie ya la ve: -500.000 + 1.900.000 >= 1 M.

    # Con una oferta viva que caduca el jue a las 07:00 se acepta tras el
    # reset del mie: se cobra antes del Rayo-Athletic y pasa.
    con_oferta = M.cuando_se_cobra(
        caja, {"importe": 2_100_000, "caduca": "2026-12-10T07:00:00+01:00"}, 2_000_000)
    assert con_oferta == {"venta": 2_100_000, "cobra": "2026-12-09T06:00:00+00:00",
                          "venta_de": "OFERTA_DEL_COMPUTER", "oferta": 2_100_000}
    assert M.comprobar_la_caja(caja, 1_000_000, [{"importe": 2_100_000,
                                                  "cobra": con_oferta["cobra"]}]) == []


def test_la_oferta_que_caduca_en_el_reset_no_vale():
    caja = M.la_caja_del_plan(500_000, V1._rondas(), AHORA)
    # Caduca a la misma hora en que se resuelve la puja: no da tiempo.
    r = M.cuando_se_cobra(caja, {"importe": 2_100_000, "caduca": "2026-12-09T07:00:00+01:00"},
                          2_000_000)
    assert r["venta_de"] == "95_POR_CIENTO" and r["venta"] == 1_900_000
    assert r["cobra"] == caja["cobra_sin_oferta"] and r["oferta"] == 2_100_000
    # Un importe suelto, sin caducidad, tampoco cuenta despues del reset.
    assert M.cuando_se_cobra(caja, 2_100_000, 2_000_000)["venta_de"] == "95_POR_CIENTO"
    # Basura: no se cobra nada que no se sepa.
    for basura in (None, "x", [], {}, -5, {"importe": -1, "caduca": "2027-01-01"}):
        r = M.cuando_se_cobra(caja, basura, 2_000_000)
        assert r["venta_de"] == "95_POR_CIENTO", (basura, r)
    assert M.cuando_se_cobra(None, None, None)["cobra"] is None


# ============================================================
# 2. LAS FASES DEL CALENDARIO, EL ROJO Y EL COLCHON
# ============================================================

def _calendario_partido():
    """La J23 partida (2 partidos el 02/12 y 8 el 07/02), el Rayo-Athletic
    de la J8 (el 09/12, 2 meses despues de su jornada) y rondas normales."""
    def m(j, cuando, i):
        return {"matchday": j, "home": f"L{j}-{i}", "away": f"V{j}-{i}", "kickoff": cuando}

    partidos = []
    for j, dia in ((22, "2027-01-31"), (24, "2027-02-14"), (25, "2027-02-21")):
        partidos += [m(j, f"{dia}T17:00:00+01:00", i) for i in range(4)]
    partidos += [m(23, "2026-12-02T19:00:00+01:00", i) for i in range(2)]
    partidos += [m(23, "2027-02-07T17:00:00+01:00", i) for i in range(2, 10)]
    partidos += [m(8, "2026-10-04T17:00:00+02:00", i) for i in range(9)]
    partidos += [m(8, "2026-12-09T20:00:00+01:00", 9)]
    partidos += [m(16, "2026-12-11T21:00:00+01:00", i) for i in range(4)]
    return {"matches": partidos}


def test_las_fases_salen_del_calendario_entero():
    todas = C.las_rondas(_calendario_partido())
    fases = {(r["jornada"], r["inicio"][:10]): r["fase"] for r in M.marcar_las_fases(todas, todas)}
    assert fases == {
        (8, "2026-10-04"): False, (23, "2026-12-02"): False, (8, "2026-12-09"): True,
        (16, "2026-12-11"): False, (22, "2027-01-31"): False, (23, "2027-02-07"): True,
        (24, "2027-02-14"): False, (25, "2027-02-21"): False}, fases
    # Sin el calendario entero, la parte 2 de la J23 no sabe que la parte
    # 1 ya fue: se le pide el colchon (lo prudente).
    ahora = _t("2027-02-01T12:00:00+01:00")
    vienen = C.las_que_vienen(todas, ahora)
    assert [r["fase"] for r in M.marcar_las_fases(vienen)][:1] == [False]
    assert [r["fase"] for r in M.marcar_las_fases(vienen, todas)][:1] == [True]
    # Una aplazada siempre es fase, aunque venga sola.
    assert M.marcar_las_fases([{"jornada": 9, "inicio": "2027-03-01T20:00:00+01:00",
                                "clase": "APLAZADA", "es_plazo": True}])[0]["fase"] is True
    for basura in (None, "x", [None, 3], {}):
        assert isinstance(M.marcar_las_fases(basura, basura), list)


def test_la_fase_pide_cero_y_la_ronda_que_abre_pide_el_colchon():
    todas = C.las_rondas(_calendario_partido())
    # Sab 06/02: se resuelve el dom 07/02 a las 07:00 y la parte 2 de la
    # J23 empieza ese domingo a las 17:00; sin oferta, la venta llega el lun.
    ahora = _t("2027-02-06T10:00:00+01:00")
    caja = M.la_caja_del_plan(2_000_000, M.marcar_las_fases(C.las_que_vienen(todas, ahora),
                                                            todas), ahora)
    assert [(p["que"], p["jornada"], p["umbral"]) for p in caja["puntos"]] == [
        ("FASE", 23, 0), ("PLAZO", 24, M.KAPPA)], caja["puntos"]
    # 2 M - 1,5 M = 0,5 M: vale en la fase (>= 0) pero no en la J24 sin
    # la venta (SIN_COLCHON); con la venta del lun 08/02, vale.
    assert M.comprobar_la_caja(caja, 1_500_000, 0) == [
        f"PLAZO {caja['puntos'][1]['cuando']}: 500000 < {M.KAPPA} (SIN_COLCHON)"]
    venta = M.cuando_se_cobra(caja, None, 1_000_000)
    assert venta["cobra"] == "2027-02-08T06:00:00+00:00"
    assert M.comprobar_la_caja(caja, 1_500_000, [{"importe": 950_000,
                                                  "cobra": venta["cobra"]}]) == []
    # 2 M - 2,5 M: la parte 2 de la J23 empezaria en rojo (la venta llega
    # el lun): EN_ROJO, aunque el plazo de la J24 ya la vea.
    malas = M.comprobar_la_caja(caja, 2_500_000, [{"importe": 5_000_000,
                                                   "cobra": venta["cobra"]}])
    assert len(malas) == 1 and malas[0].startswith("FASE ") and malas[0].endswith("(EN_ROJO)")


# ============================================================
# 3. LA RONDA EN JUEGO AL RESOLVER
# ============================================================

def test_con_la_ronda_en_juego_la_venta_espera_al_final_y_al_reset():
    ahora = _t("2026-12-05T09:13:00+01:00")           # sab, la J15 en juego
    caja = M.la_caja_del_plan(3_000_000, V1._rondas(), ahora, maximo_de_puja=20_000_000)
    assert caja["en_juego"]["jornada"] == 15
    # Se vende al acabar la J15 (+3 h); sin oferta, el Computer ofrece en
    # el reset del mar 08/12.
    assert caja["cobra_desde"] == "2026-12-08T00:00:00+01:00"
    assert caja["cobra_sin_oferta"] == "2026-12-08T06:00:00+00:00"
    malas = M.comprobar_la_caja(caja, 2_500_000, [{"importe": 9_000_000,
                                                   "cobra": caja["cobra_sin_oferta"]}])
    assert malas == [f"EN_JUEGO_AL_RESOLVER: 500000 < {M.KAPPA}"], malas
    # El horizonte llega al primer plazo despues de cobrar.
    assert [p["jornada"] for p in caja["puntos"]] == [8, 16]


def test_el_horizonte_llega_hasta_cobrar_lo_que_se_sabe():
    # Un cobro ya sabido despues del plazo de la J16 alarga el horizonte
    # hasta el plazo siguiente (la J17).
    caja = M.la_caja_del_plan(3_000_000, V1._rondas(), AHORA,
                              cobros=[{"cuando": "2026-12-15T07:00:00+01:00", "importe": 1}])
    assert [p["jornada"] for p in caja["puntos"]] == [8, 16, 17]
    assert caja["cobros"] == [{"cuando": "2026-12-15T07:00:00+01:00", "importe": 1}]
    # Y un cobro sabido antes de un punto cuenta en el.
    caja = M.la_caja_del_plan(0, V1._rondas(), AHORA,
                              cobros=[{"cuando": "2026-12-09T07:00:00+01:00",
                                       "importe": 2_000_000}])
    assert M.comprobar_la_caja(caja, 1_000_000, 0) == []
    assert M.comprobar_la_caja(caja, 1_100_000, 0)[0].endswith("(SIN_COLCHON)")


# ============================================================
# 4. LA COMPROBACION APARTE PUEDE FALLAR
# ============================================================

def test_la_comprobacion_aparte_puede_fallar_y_dice_lo_mismo():
    caja = M.la_caja_del_plan(500_000, V1._rondas(), AHORA, maximo_de_puja=3_000_000)
    malos = [{"puja": 1_000_000, "venta": 1_900_000, "cobra": caja["cobra_sin_oferta"]}]
    v = M.violaciones(malos, caja)
    assert v == [M.comprobar_la_caja(caja, 1_000_000, [{"importe": 1_900_000,
                                                         "cobra": caja["cobra_sin_oferta"]}])[0]]
    linea = M.la_linea_de_la_caja(malos, caja)
    assert [(p["que"], p["caja"], p["ok"]) for p in linea] == [
        ("SUELTO", -500_000, False), ("PLAZO", 1_400_000, True)], linea
    # Por encima de maximumBid tambien falla.
    assert M.violaciones([{"puja": 3_100_000}], caja)[0].startswith("MAXIMO_DE_PUJA")
    assert M.violaciones([], caja) == [] and M.violaciones(malos, {}) == ["SIN_CAJA"]

    # En una rejilla de cajas, pujas, ventas y momentos, las dos cuentas
    # dicen lo mismo (si falla una, falla la otra).
    momentos = [None, caja["cobra_desde"], caja["cobra_sin_oferta"], "2026-12-12T07:00:00+01:00"]
    for rondas, ahora in ((V1._rondas(), AHORA), (V1._rondas(), _t("2026-12-05T09:13:00+01:00")),
                          ([], AHORA)):
        for base in (-1_000_000, 0, 500_000, 1_000_000, 2_500_000, 6_000_000):
            c = M.la_caja_del_plan(base, rondas, ahora, maximo_de_puja=5_000_000)
            for puja in (0, 900_000, 1_500_000, 5_500_000):
                for venta in (0, 400_000, 1_200_000, 3_000_000):
                    for cobra in momentos:
                        a = M.comprobar_la_caja(c, puja, [{"importe": venta, "cobra": cobra}])
                        b = M.violaciones([{"puja": puja, "venta": venta, "cobra": cobra}], c)
                        assert sorted(a) == sorted(b), (base, puja, venta, cobra, a, b)


# ============================================================
# 5. LA PROPUESTA CORTA LO QUE LA V2 DEJABA PASAR
# ============================================================

def _proponer(base, ofertas):
    liga, once, mercado, cierres = V1._mundo()
    ctx = X.contexto(list(liga.values()), V1._calendario(),
                     [{"team": n, "biwenger_team_id": i} for n, i in V1.EQUIPOS], AHORA)
    caja = M.la_caja_del_plan(base, V1._rondas(), AHORA, fuente="PRUEBA",
                              maximo_de_puja=30_000_000)
    objetivos = M.los_objetivos(json.loads((RAIZ / "config" / "los_objetivos.json")
                                           .read_text(encoding="utf-8")))
    plan = M.proponer(once=once, mercado=mercado, liga=liga, ctx=ctx,
                      modelo=V1._modelo_sin_rivales(), caja=caja, objetivos=objetivos,
                      cierres=cierres, protegidos=M.los_protegidos({}, V1._orden(), AHORA),
                      vetados=M.los_vetados(V1._orden(), AHORA),
                      plantilla={p[0] for p in V1.NUESTROS}, ofertas=ofertas)
    return plan, caja


def test_la_propuesta_corta_al_portero_sin_oferta_antes_del_suelto():
    # 3 M de caja; el portero (901) se puja a ~4,1 M y su sustituido (101)
    # no tiene oferta viva: la venta llega el jue y el Rayo-Athletic del mie
    # empezaria en rojo. Lo de la V2 (venta desde el reset) lo dejaba pasar.
    plan, caja = _proponer(3_000_000, {})
    assert [c["entra"] for c in plan["cambios"]] == [902], plan["cambios"]
    assert plan["violaciones"] == []
    corte = plan["descartados"][0]
    assert corte["motivo"] == "NO_CABE_EN_LA_CAJA" and corte["id"] == 901, plan["descartados"]
    assert corte["por_que"][0].startswith("SUELTO") and corte["por_que"][0].endswith("(EN_ROJO)")
    portero = M.cuando_se_cobra(caja, None, 2_600_000)
    puja_portero = corte["puja"]
    assert M.comprobar_la_caja(caja, puja_portero, portero["venta"]) == []      # la V2
    medio = plan["cambios"][0]
    assert medio["venta_de"] == "95_POR_CIENTO" and medio["cobra"] == caja["cobra_sin_oferta"]

    # Con la oferta viva del Computer por el 101 (caduca el jue a las
    # 07:00), se cobra tras el reset del mie: el portero cabe y el medio ya
    # no (en el Rayo-Athletic quedaria en rojo).
    plan, caja = _proponer(3_000_000, V1._ofertas())
    assert [c["entra"] for c in plan["cambios"]] == [901], plan["cambios"]
    assert plan["cambios"][0]["venta"] == 2_500_000
    assert plan["cambios"][0]["cobra"] == caja["cobra_desde"]
    assert plan["descartados"][0]["motivo"] == "NO_CABE_EN_LA_CAJA"
    assert plan["descartados"][0]["id"] == 902


def test_los_que_no_caben_no_se_pierden_en_el_recorte():
    # Con caja negativa no cabe nadie: los que cumplian todo lo demas salen
    # delante de los demas descartados, aunque haya mas de 8.
    plan, _ = _proponer(-1_000_000, {})
    assert plan["motivo"] == "NADA_QUE_PROPONER"
    motivos = [d["motivo"] for d in plan["descartados"]]
    assert motivos[:2] == ["NO_CABE_EN_LA_CAJA", "NO_CABE_EN_LA_CAJA"], motivos
    assert len(plan["descartados"]) <= M.DESCARTADOS_QUE_SE_APUNTAN


# ============================================================
# 6. LAS OFERTAS VIVAS DEL PANEL
# ============================================================

def test_las_ofertas_vivas_llevan_su_caducidad():
    status = {"offers": [
        {"player_ids": [1], "amount": 2_000_000, "counterparty": "COMPUTER",
         "hours_to_expiry": 44.6},
        {"player_ids": [2], "amount": 1_000_000, "counterparty": "COMPUTER"},
        {"player_ids": [3], "amount": 9, "counterparty": "MANAGER", "hours_to_expiry": 5},
        {"player_ids": [4], "amount": 9, "counterparty": "COMPUTER", "expired": True,
         "hours_to_expiry": 5},
        {"player_ids": [5, 6], "amount": 9, "counterparty": "COMPUTER"},
    ]}
    # 10:00 UTC + 44,6 h = jue 10/12 06:36 UTC: caduca en el reset del jue.
    assert M.las_ofertas_vivas(status, AHORA) == {
        1: {"importe": 2_000_000, "caduca": "2026-12-10T06:00:00+00:00"},
        2: {"importe": 1_000_000, "caduca": None}}
    # Las de siempre (`las_ofertas`) no cambian.
    assert M.las_ofertas(status) == {1: 2_000_000, 2: 1_000_000}
    for basura in (None, "x", [], {"offers": "x"}, {"offers": [None, 3]}):
        assert M.las_ofertas_vivas(basura, AHORA) == {}
    assert M.las_ofertas_vivas(status, None)[1]["caduca"] is None
    assert M.el_reset_mas_cercano(_t("2026-12-10T19:30:00+01:00")) == _t(
        "2026-12-11T07:00:00+01:00")
    assert M.el_reset_mas_cercano(None) is None


# ============================================================
# 7. LA PRUEBA HACIA ATRAS: EL MISMO HORIZONTE Y LA CAJA DE VERDAD
# ============================================================

def _rondas_de_puntos():
    """Rondas a la `el_calendario_de_puntos`: J12 a J15 principales y un
    adelantado (no principal) en medio."""
    return [
        {"matchday": 12, "principal": True, "start": "2026-11-06T21:00:00+01:00",
         "end": "2026-11-08T21:00:00+01:00"},
        {"matchday": 13, "principal": True, "start": "2026-11-20T21:00:00+01:00",
         "end": "2026-11-23T21:00:00+01:00"},
        {"matchday": 14, "principal": True, "start": "2026-11-27T21:00:00+01:00",
         "end": "2026-11-30T21:00:00+01:00"},
        {"matchday": 23, "principal": False, "start": "2026-12-02T19:00:00+01:00",
         "end": "2026-12-02T21:30:00+01:00"},
        {"matchday": 15, "principal": True, "start": "2026-12-04T21:00:00+01:00",
         "end": "2026-12-07T21:00:00+01:00"},
        {"matchday": 16, "principal": True, "start": "2026-12-11T21:00:00+01:00",
         "end": "2026-12-14T21:00:00+01:00"},
    ]


def _cierres():
    """(cerrada_en, jornada, players): el 7 suma 3 por ronda; el 9, 10."""
    salida = []
    for j, dia, pts7, pts9 in ((12, "2026-11-08", 30, 100), (13, "2026-11-23", 33, 110),
                               (14, "2026-11-30", 36, 120), (15, "2026-12-07", 39, 130)):
        salida.append((_t(f"{dia}T23:00:00+01:00"), j,
                       {"7": [pts7, 10, 1_000_000], "9": [pts9, 10, 1_000_000]}))
    return salida


def test_los_puntos_en_el_mismo_horizonte():
    resuelve = _t("2026-11-12T07:00:00+01:00")
    cierres, rondas = _cierres(), _rondas_de_puntos()
    assert T.los_puntos_en(cierres, rondas, resuelve, 7, 1) == (3, [13])
    assert T.los_puntos_en(cierres, rondas, resuelve, 7, 3) == (9, [13, 14, 15])
    # La J16 no esta cerrada: con 4 rondas, nada.
    assert T.los_puntos_en(cierres, rondas, resuelve, 7, 4) == (None, [])
    # Comprada el 01/12: su primera ronda principal es la J15 (el adelantado
    # de la J23 no cuenta como ronda), y la J16 aun no esta.
    tarde = _t("2026-12-02T07:00:00+01:00")
    assert T.los_puntos_en(cierres, rondas, tarde, 9, 1) == (10, [15])
    assert T.los_puntos_en(cierres, rondas, tarde, 9, 2) == (None, [])
    assert T.los_puntos_por_horizonte(cierres, rondas, resuelve, 9, 3) == {1: 10, 2: 20, 3: 30}
    assert T.los_puntos_en(cierres, rondas, resuelve, 999, 1) == (None, [])
    assert T.los_puntos_en(cierres, rondas, resuelve, 7, 0) == (None, [])


def test_la_comparacion_usa_el_mismo_horizonte_en_las_dos():
    def nueva(dia, puja, h, ganada=True, sale=None):
        return {"dia": dia, "puja": puja, "ganada": ganada, "puntos_por_horizonte": h,
                "puntos_sale_por_horizonte": sale or {1: 0, 2: 0, 3: 0}}

    def vieja(dia, importe, h):
        return {"dia": dia, "importe": importe, "puntos_por_horizonte": h}

    r = {"rondas": 3, "violaciones": 0, "dias": 10, "primer_dia": "2026-11-01",
         "ultimo_dia": "2026-11-10", "caja_en_cada_ronda": [],
         "filas": [nueva("2026-11-02", 2_000_000, {1: 4, 2: 8, 3: 12}, sale={1: 1, 2: 2, 3: 3}),
                   nueva("2026-11-05", 1_000_000, {1: 5, 2: None, 3: None}),
                   nueva("2026-11-06", 9_000_000, {1: 90, 2: 90, 3: 90}, ganada=False)],
         "lo_viejo": [vieja("2026-11-01", 4_000_000, {1: 2, 2: 4, 3: 6}),
                      vieja("2026-11-08", 1_000_000, {1: 9, 2: None, 3: None})]}
    tres = T.en_el_mismo_horizonte(r, 3)
    # Con 3 rondas solo cuentan las que tienen sus 3 cerradas, en las dos;
    # la perdida no cuenta nunca.
    assert tres["nueva"]["compras"] == 1 and tres["nueva"]["puntos"] == 12
    assert tres["nueva"]["puntos_por_M"] == 6.0
    assert tres["nueva"]["puntos_netos_sobre_el_sustituido"] == 9
    assert tres["vieja"]["compras"] == 1 and tres["vieja"]["puntos_por_M"] == 1.5
    assert tres["diferencia_puntos_por_M"] == 4.5
    uno = T.en_el_mismo_horizonte(r, 1)
    assert uno["nueva"]["compras"] == 2 and uno["nueva"]["puntos_por_M"] == 3.0
    assert uno["vieja"]["compras"] == 2 and uno["vieja"]["puntos_por_M"] == 2.2

    s = T.resumen(r)
    assert [t["rondas"] for t in s["por_horizonte"]] == [1, 2, 3]
    assert s["nueva_puntos_por_M"] == 6.0 and s["vieja_puntos_por_M"] == 1.5
    # Gana en puntos por M pero con una compra: la muestra no llega.
    assert s["partes_del_criterio"] == {
        "gana_en_puntos_por_M": True, "muestra_suficiente": False,
        "0_violaciones_al_decidir": True, "0_rondas_en_rojo_por_la_sombra": True}
    assert s["cumple"] is False


def test_lo_viejo_solo_en_los_dias_que_la_sombra_simulo():
    def evento(dia_siguiente, pid, quien, importe):
        epoch = _t(f"{dia_siguiente}T07:00:00+01:00").timestamp()
        return {"type": "market", "date": epoch,
                "content": [{"player": pid, "amount": importe, "to": {"id": quien}}]}

    datos = {"escaparates": [{"dia_de_mercado": d} for d in ("2026-11-09", "2026-11-10",
                                                             "2026-11-11")],
             "pujas": {"bids": {}},
             "tablon": [evento("2026-11-10", 7, T.YO, 1_000_000),
                        evento("2026-11-11", 9, T.YO, 2_000_000),
                        evento("2026-11-12", 11, 123, 3_000_000)]}
    viejas = T.lo_viejo(datos, {"2026-11-10", "2026-11-11"}, _cierres(), _rondas_de_puntos(), 3)
    # El 09/11 no lo simulo la sombra; el 11/11 lo gano otro.
    assert [(f["dia"], f["pid"]) for f in viejas] == [("2026-11-10", 9)], viejas
    assert viejas[0]["puntos_por_horizonte"] == {1: 10, 2: 20, 3: 30}


def test_la_caja_de_verdad_en_cada_ronda():
    saldo = [
        {"at": "2026-11-20T19:13:00+00:00", "balance": 1_200_000, "committed": 0},
        {"at": "2026-11-27T19:13:00+00:00", "balance": 900_000, "committed": 0},
        {"at": "2026-12-09T18:13:00+00:00", "balance": 600_000, "committed": 100_000},
        {"at": "2026-12-11T19:10:00+00:00", "balance": -300_000, "committed": 0},
    ]
    rondas = [
        {"jornada": 13, "inicio": "2026-11-20T21:00:00+01:00", "es_plazo": True, "fase": False},
        {"jornada": 14, "inicio": "2026-11-27T21:00:00+01:00", "es_plazo": True, "fase": False},
        {"jornada": 8, "inicio": "2026-12-09T20:00:00+01:00", "suelto_sin_plazo": True,
         "fase": True},
        {"jornada": 16, "inicio": "2026-12-11T21:00:00+01:00", "es_plazo": True, "fase": False},
        {"jornada": 17, "inicio": "2026-12-18T21:00:00+01:00", "es_plazo": True, "fase": False},
    ]
    propuestas = [
        # Ganada el 11/11: -1,37 M desde esa mañana, +0,47 M desde el 13/11.
        {"ahora": _t("2026-11-11T08:30:00+01:00"), "resuelve": _t("2026-11-12T07:00:00+01:00"),
         "puja": 1_370_000, "ganada": True, "venta": 470_000,
         "cobra": _t("2026-11-13T07:00:00+01:00")},
        # Perdida: cuenta solo mientras vive (del 09/12 por la mañana al 10/12).
        {"ahora": _t("2026-12-09T08:30:00+01:00"), "resuelve": _t("2026-12-10T07:00:00+01:00"),
         "puja": 2_000_000, "ganada": False, "venta": 900_000, "cobra": None},
    ]
    assert T.lo_que_cambia_la_sombra(propuestas, _t("2026-11-12T08:00:00+01:00")) == -1_370_000
    assert T.lo_que_cambia_la_sombra(propuestas, _t("2026-11-14T08:00:00+01:00")) == -900_000
    assert T.lo_que_cambia_la_sombra(propuestas, _t("2026-12-09T20:00:00+01:00")) == -2_900_000
    assert T.lo_que_cambia_la_sombra(propuestas, _t("2026-12-11T21:00:00+01:00")) == -900_000

    filas = T.la_caja_en_cada_ronda(saldo, propuestas, rondas, _t("2026-11-01T00:00:00+01:00"),
                                    _t("2026-12-15T00:00:00+01:00"))
    resumen = [(f["jornada"], f["real"], f["con_la_sombra"], f["rompe"], f["regla"]) for f in filas]
    assert resumen == [
        # 1,2 M de verdad (cumplia el colchon); con la sombra 0,3 M.
        (13, 1_200_000, 300_000, True, "SIN_COLCHON"),
        # 0,9 M de verdad (ya sin colchon): no la rompe la sombra.
        (14, 900_000, 0, False, "SIN_COLCHON"),
        # El Rayo-Athletic: 0,5 M de verdad; con la sombra, en rojo.
        (8, 500_000, -2_400_000, True, "EN_ROJO"),
        # Ya en rojo de verdad: no la rompe la sombra.
        (16, -300_000, -1_200_000, False, "EN_ROJO"),
        # La J17 no tiene bitacora reciente: no se mira.
    ], resumen

    r = {"rondas": 1, "violaciones": 0, "filas": [], "lo_viejo": [],
         "caja_en_cada_ronda": filas}
    s = T.resumen(r)
    assert s["rondas_en_rojo_por_la_sombra"] == 1 and s["rondas_sin_colchon_por_la_sombra"] == 1
    assert s["partes_del_criterio"]["0_rondas_en_rojo_por_la_sombra"] is False


# ============================================================
# 8. ENCENDIDA APUNTA LA FILA DE LA V3; APAGADA, NADA
# ============================================================

def test_encendida_apunta_la_fila_de_la_v3_y_apagada_nada():
    with tempfile.TemporaryDirectory() as tmp:
        rutas = V1._escribe_el_mundo(Path(tmp))
        destino = Path(tmp) / "plan.jsonl"
        with _SinAjenos(encendida=False):
            r = M.correr(ahora=AHORA, rutas=rutas, apuntar_en=destino)
            assert M.en_la_vuelta() is None
        assert r == {"activa": False, "motivo": "APAGADA", "apuntada": False, "fila": None}
        assert not destino.exists()

        with _SinAjenos(encendida=True):
            r = M.correr(ahora=AHORA, rutas=rutas, apuntar_en=destino)
        assert r["apuntada"] is True and r["motivo"] == "PROPONE", r["motivo"]
        fila = json.loads(destino.read_text(encoding="utf-8").splitlines()[-1])
    assert fila["version"] == M.VERSION_DE_LA_FILA == 2
    assert fila["violaciones"] == []
    caja = fila["caja"]
    assert caja["cobra_sin_oferta"] == "2026-12-10T06:00:00+00:00"
    assert [(p["que"], p["jornada"]) for p in caja["puntos"]] == [("PLAZO", 16)], caja
    for c in fila["cambios"]:
        assert c["venta_de"] in ("OFERTA_DEL_COMPUTER", "95_POR_CIENTO") and c["cobra"]
    # La oferta viva del panel por el 101 (caduca en 45 h) se cobra tras el
    # reset; la linea de la caja va punto a punto y toda en verde.
    portero = [c for c in fila["cambios"] if c["sale"] == 101]
    assert portero and portero[0]["venta_de"] == "OFERTA_DEL_COMPUTER"
    assert fila["linea_de_la_caja"] and all(p["ok"] for p in fila["linea_de_la_caja"])


# ============================================================
# 9. LO DE LA REVISION DE LA V3
# ============================================================

def test_sin_nada_que_empiece_despues_de_resolver_pide_1_m_sin_ventas():
    # Solo queda la J16 (empezo el vie 11/12, ultimo saque el lun 14/12 a
    # las 21:00) y son las 20:00 del lun: se resuelve el mar 15/12 a las
    # 07:00, ya acabada. Ni en juego ni puntos: en la V3 la compra pasaba
    # sin ninguna regla.
    solo_la_16 = [r for r in V1._rondas() if r["jornada"] == 16]
    ahora = _t("2026-12-14T19:00:00+00:00")
    caja = M.la_caja_del_plan(500_000, solo_la_16, ahora)
    assert caja["resuelve"] == "2026-12-15T06:00:00+00:00"
    assert caja["en_juego"] is None and caja["puntos"] == []
    assert caja["con_calendario"] is False
    venta = [{"importe": 20_000_000, "cobra": caja["cobra_desde"]}]
    malas = M.comprobar_la_caja(caja, 15_000_000, venta)
    assert malas == [f"SIN_CALENDARIO: -14500000 < {M.KAPPA}"], malas
    # La cuenta aparte dice lo mismo, y la linea lo pinta en el reset.
    cambio = [{"puja": 15_000_000, "venta": 20_000_000, "cobra": caja["cobra_desde"]}]
    assert M.violaciones(cambio, caja) == malas
    assert [(p["que"], p["cuando"], p["ok"]) for p in M.la_linea_de_la_caja(cambio, caja)] == [
        ("SIN_CALENDARIO", caja["resuelve"], False)]
    # Con 1 M que sobra sin ventas, pasa.
    holgada = M.la_caja_del_plan(3_000_000, solo_la_16, ahora)
    assert M.comprobar_la_caja(holgada, 2_000_000, 0) == []
    # Con la J17 en el calendario hay un plazo despues: la regla de siempre.
    caja = M.la_caja_del_plan(500_000, V1._rondas(), ahora)
    assert caja["con_calendario"] is True
    assert [(p["que"], p["jornada"]) for p in caja["puntos"]] == [("PLAZO", 17)]


def test_la_caducidad_se_cuenta_desde_la_hora_del_panel():
    # El panel se hizo el lun 07/12 a las 09:00 de Madrid (sin zona, como
    # lo apunta `dashboard_state` con TZ Europe/Madrid): 08:00 UTC. Con
    # 22 h, la oferta caduca en el reset del mar 08/12.
    status = {"meta": {"generated_at": "2026-12-07T09:00:00"},
              "offers": [{"player_ids": [1], "amount": 2_000_000, "counterparty": "COMPUTER",
                          "hours_to_expiry": 22.0}]}
    assert M.la_hora_del_panel(status) == _t("2026-12-07T08:00:00+00:00")
    vivas = M.las_ofertas_vivas(status, AHORA)
    assert vivas == {1: {"importe": 2_000_000, "caduca": "2026-12-08T06:00:00+00:00"}}, vivas
    # Desde `ahora` (mar 08/12 10:00 UTC) + 22 h salia el reset del mie:
    # un dia de mas. Ya no se cobra con ella la puja que se resuelve el mie.
    assert M.el_reset_mas_cercano(AHORA + timedelta(hours=22)) == _t("2026-12-09T07:00:00+01:00")
    caja = M.la_caja_del_plan(500_000, V1._rondas(), AHORA)
    assert M.cuando_se_cobra(caja, vivas[1], 2_000_000)["venta_de"] == "95_POR_CIENTO"
    # Con zona, tal cual. Sin la hora del panel (o con basura), `ahora`.
    assert M.la_hora_del_panel({"meta": {"generated_at": "2026-12-07T09:00:00+00:00"}}) == _t(
        "2026-12-07T09:00:00+00:00")
    for basura in (None, "x", {}, {"meta": None}, {"meta": {"generated_at": "x"}},
                   {"meta": {"generated_at": 5}}):
        assert M.la_hora_del_panel(basura) is None, basura
    sin_meta = {"offers": status["offers"]}
    assert M.las_ofertas_vivas(sin_meta, AHORA)[1]["caduca"] == "2026-12-09T06:00:00+00:00"


def test_con_la_caja_de_la_vuelta_la_base_es_la_de_ahora():
    # Un cobro seguro del jue 10/12 (hoy no tienen fuente, pero `la_foto`
    # los acepta) y otro ya pasado. La caja_peor del plazo de la J16 sumaba
    # los dos, y la V3 la aplicaba tambien al suelto del mie 09/12.
    foto = {"saldo": 1_000_000, "maximo_de_puja": 9_000_000, "pujas_vivas": {},
            "cobros_seguros": [
                {"importe": 3_000_000, "cuando": "2026-12-10T07:00:00+01:00", "que": "venta"},
                {"importe": 200_000, "cuando": "2026-12-08T07:00:00+01:00", "que": "ya"}],
            "cobros_probables": []}
    caja_de_la_vuelta = C.nueva_caja(foto, V1._rondas(), ahora=AHORA - timedelta(minutes=10))
    assert C.caja_peor(caja_de_la_vuelta, "2026-12-11T21:00:00+01:00") == 4_200_000
    with tempfile.TemporaryDirectory() as tmp, _SinAjenos():
        ruta = Path(tmp) / "caja.json"
        ruta.write_text(json.dumps(caja_de_la_vuelta), encoding="utf-8")
        b = M.la_base({}, AHORA, caja_ruta=ruta, carpeta_fotos=tmp, calendario={})
    assert b["fuente"] == "LA_CAJA_DE_LA_VUELTA"
    assert b["base"] == 1_200_000
    assert b["cobros"] == [{"cuando": "2026-12-10T07:00:00+01:00", "importe": 3_000_000}]
    caja = M.la_caja_del_plan(b["base"], b["rondas"], AHORA, cobros=b["cobros"])
    # Una puja de 1,5 M: el suelto del mie empieza en rojo (el cobro es del
    # jue); el plazo de la J16 ya lo ve. Con la base del plazo, pasaba.
    malas = M.comprobar_la_caja(caja, 1_500_000, 0)
    assert len(malas) == 1 and malas[0].startswith("SUELTO") and malas[0].endswith("(EN_ROJO)")
    vieja = M.la_caja_del_plan(4_200_000, b["rondas"], AHORA)
    assert M.comprobar_la_caja(vieja, 1_500_000, 0) == []
    # Sin cobros seguros, la base es la de siempre y `cobros` va vacio.
    foto["cobros_seguros"] = []
    with tempfile.TemporaryDirectory() as tmp, _SinAjenos():
        ruta = Path(tmp) / "caja.json"
        ruta.write_text(json.dumps(C.nueva_caja(foto, V1._rondas(),
                                                ahora=AHORA - timedelta(minutes=10))),
                        encoding="utf-8")
        b = M.la_base({}, AHORA, caja_ruta=ruta, carpeta_fotos=tmp, calendario={})
    assert b["base"] == 1_000_000 and b["cobros"] == []


def test_sin_los_objetivos_no_se_propone_nada():
    # Yamal solo esta guardado en `proteger` de los objetivos: sin el
    # fichero (o con algo que no es un objeto) no se sabe a quien guardar.
    with tempfile.TemporaryDirectory() as tmp:
        rutas = V1._escribe_el_mundo(Path(tmp))
        destino = Path(tmp) / "plan.jsonl"
        for objetivos in (None, "[1, 2]", "no es json"):
            ruta = Path(tmp) / "objetivos.json"
            if objetivos is None:
                ruta.unlink(missing_ok=True)
            else:
                ruta.write_text(objetivos, encoding="utf-8")
            with _SinAjenos(encendida=True):
                r = M.correr(ahora=AHORA, rutas={**rutas, "objetivos": ruta},
                             apuntar_en=destino)
            assert r["motivo"] == "SIN_DATOS: objetivos", (objetivos, r["motivo"])
            assert r["fila"]["cambios"] == [] and r["apuntada"] is True
        # Con el fichero de verdad, propone (la prueba 8).
        with _SinAjenos(encendida=True):
            r = M.correr(ahora=AHORA, rutas=rutas, apuntar_en=destino)
        assert r["motivo"] == "PROPONE", r["motivo"]


# ============================================================
# 10. LO DE LA REVISION DE LOS ARREGLOS (12/12)
# ============================================================

YAMAL = 26271


def test_la_sombra_que_deja_en_rojo_un_plazo_sin_colchon_cuenta():
    # Un plazo (abre la jornada: umbral 1 M) con 0,8 M de verdad, y la
    # sombra que habria pujado 1,3 M: la ronda empieza en rojo por la
    # sombra. Antes solo se comparaba con 1 M y, como la de verdad ya no lo
    # tenia, no contaba: el criterio 4 no podia fallar.
    ini = _t("2026-11-28T14:00:00+01:00")
    rondas = [{"jornada": 13, "inicio": ini.isoformat(), "es_plazo": True, "fase": False}]

    def la_4(real, puja):
        saldo = [{"at": (ini - timedelta(hours=1)).isoformat(), "balance": real, "committed": 0}]
        propuestas = [{"ahora": ini - timedelta(days=2), "resuelve": ini - timedelta(days=1),
                       "puja": puja, "ganada": True, "venta": 0, "cobra": None}]
        (fila,) = T.la_caja_en_cada_ronda(saldo, propuestas, rondas, ini - timedelta(days=5),
                                          ini + timedelta(days=1))
        return fila

    fila = la_4(800_000, 1_300_000)
    assert (fila["real"], fila["con_la_sombra"], fila["rompe"], fila["regla"]) == (
        800_000, -500_000, True, "EN_ROJO"), fila
    s = T.resumen({"rondas": 1, "violaciones": 0, "filas": [], "lo_viejo": [],
                   "caja_en_cada_ronda": [fila]})
    assert s["rondas_en_rojo_por_la_sombra"] == 1, s
    assert s["rondas_sin_colchon_por_la_sombra"] == 0, s
    assert s["partes_del_criterio"]["0_rondas_en_rojo_por_la_sombra"] is False
    # Un euro de mas o de menos ya no cambia el veredicto: con 1 M, igual.
    assert (la_4(1_000_000, 1_300_000)["rompe"], la_4(999_999, 1_300_000)["rompe"]) == (True, True)
    # Justo en 0 de verdad y la sombra lo deja en -1: en rojo por la sombra.
    assert (la_4(0, 1)["rompe"], la_4(0, 1)["regla"]) == (True, "EN_ROJO")
    # Sin el colchon de verdad y con la sombra aun en 0 o mas: no la rompe.
    fila = la_4(800_000, 300_000)
    assert (fila["rompe"], fila["regla"]) == (False, "SIN_COLCHON"), fila
    # Con el colchon de verdad y con la sombra entre 0 y 1 M: SIN_COLCHON.
    fila = la_4(1_200_000, 300_000)
    assert (fila["rompe"], fila["regla"]) == (True, "SIN_COLCHON"), fila
    # Ya en rojo de verdad: no la rompe la sombra.
    fila = la_4(-100_000, 300_000)
    assert (fila["rompe"], fila["regla"]) == (False, "EN_ROJO"), fila


def test_la_cuenta_4_no_se_fia_de_la_hora_de_cobro_de_la_decision():
    # La puja del mar 08/12 se resuelve el mie 09/12 a las 07:00; sin oferta
    # viva, el sustituido (1,9 M) se cobra el jue 10/12 a las 07:00. El
    # Rayo-Athletic (suelto) empieza el mie a las 20:00, con 0,5 M de verdad.
    rondas = M.marcar_las_fases(V1._rondas(), V1._rondas())
    resuelve = _t("2026-12-09T07:00:00+01:00")
    bien = {"ahora": _t("2026-12-08T08:30:00+01:00"), "resuelve": resuelve,
            "puja": 2_000_000, "ganada": True, "venta": 1_900_000,
            "cobra": _t("2026-12-10T07:00:00+01:00")}
    # Una decision que se equivoca y lo cobra un reset antes (en el de la puja).
    mal = {**bien, "cobra": resuelve}
    saldo = [{"at": "2026-12-09T18:13:00+00:00", "balance": 500_000, "committed": 0},
             {"at": "2026-12-11T19:10:00+00:00", "balance": 500_000, "committed": 0}]
    desde, hasta = _t("2026-12-08T00:00:00+01:00"), _t("2026-12-12T00:00:00+01:00")
    for p in (bien, mal):
        filas = T.la_caja_en_cada_ronda(saldo, [p], rondas, desde, hasta)
        suelto = next(f for f in filas if f["que"] == "SUELTO")
        # Antes, con la hora mala, el suelto quedaba en +0,4 M y nadie lo veia.
        assert (suelto["con_la_sombra"], suelto["rompe"], suelto["regla"]) == (
            -1_500_000, True, "EN_ROJO"), (p["cobra"], suelto)
    # Su propia regla, escrita aparte: el reset de despues del que resuelve.
    assert T.el_cobro_por_su_regla(bien, rondas) == bien["cobra"]
    # Y se dice: una venta contada antes de su hora.
    assert T.las_ventas_antes_de_su_hora([mal], rondas) == [
        {"ahora": mal["ahora"], "cobra": resuelve, "por_su_regla": bien["cobra"]}]
    assert T.las_ventas_antes_de_su_hora([bien, {**mal, "ganada": False}], rondas) == []
    # Contada MAS TARDE por la decision: la 4 se queda con la tardia.
    tarde = {**bien, "cobra": _t("2026-12-12T07:00:00+01:00")}
    j16 = next(f for f in T.la_caja_en_cada_ronda(saldo, [tarde], rondas, desde, hasta)
               if f["jornada"] == 16)
    assert j16["sombra"] == -2_000_000, j16
    # Con la J16 en juego al resolverse (la puja del vie 11/12 se resuelve el
    # sab 12/12 a las 07:00): se vende al acabar (lun 21:00 + 3 h) y el
    # Computer ofrece en el reset del mar 15/12.
    en_juego = {**bien, "ahora": _t("2026-12-11T08:30:00+01:00"),
                "resuelve": _t("2026-12-12T07:00:00+01:00")}
    assert T.el_cobro_por_su_regla(en_juego, rondas) == _t("2026-12-15T07:00:00+01:00")
    # Sin hora de la decision (o sin la mañana de la puja), la venta no
    # entra nunca. Sin el `resuelve` de la decision, si: no lo usa.
    assert T.la_hora_de_la_cuenta_aparte({**bien, "cobra": None}, rondas) is None
    assert T.la_hora_de_la_cuenta_aparte({**bien, "ahora": None}, rondas) is None
    assert T.la_hora_de_la_cuenta_aparte({**bien, "resuelve": None}, rondas) == bien["cobra"]
    # El resumen cuenta las ventas antes de su hora (deberia ser 0).
    s = T.resumen({"rondas": 1, "violaciones": 0, "filas": [], "lo_viejo": [],
                   "caja_en_cada_ronda": [], "ventas_antes_de_su_hora": [1, 2]})
    assert s["ventas_contadas_antes_de_su_hora"] == 2


def test_la_regla_aparte_no_toma_el_resuelve_de_la_decision():
    # Revision del 12/12: `el_cobro_por_su_regla` tomaba el `resuelve` de la
    # decision. Una decision que se equivoca en los dos (resuelve el mar
    # 08/12 a las 09:00 y cobra en el reset de despues, el mie 09/12) tenia
    # su regla de acuerdo y la venta tapaba el suelto del mie a las 20:00.
    rondas = M.marcar_las_fases(V1._rondas(), V1._rondas())
    bien_cobra = _t("2026-12-10T07:00:00+01:00")
    mal = {"ahora": _t("2026-12-08T08:30:00+01:00"),
           "resuelve": _t("2026-12-08T09:00:00+01:00"),
           "puja": 2_000_000, "ganada": True, "venta": 1_900_000,
           "cobra": _t("2026-12-09T07:00:00+01:00")}
    assert T.la_puja_se_resuelve(mal) == _t("2026-12-09T07:00:00+01:00")
    assert T.el_cobro_por_su_regla(mal, rondas) == bien_cobra
    assert T.la_hora_de_la_cuenta_aparte(mal, rondas) == bien_cobra
    saldo = [{"at": "2026-12-09T18:13:00+00:00", "balance": 500_000, "committed": 0}]
    desde, hasta = _t("2026-12-08T00:00:00+01:00"), _t("2026-12-10T00:00:00+01:00")
    (suelto,) = [f for f in T.la_caja_en_cada_ronda(saldo, [mal], rondas, desde, hasta)
                 if f["que"] == "SUELTO"]
    assert (suelto["con_la_sombra"], suelto["rompe"], suelto["regla"]) == (
        -1_500_000, True, "EN_ROJO"), suelto
    # Y la perdida sigue viva hasta el mas tardio de los dos resets: con un
    # `resuelve` de la decision antes de tiempo, la fase del mar a las 21:00
    # aun la ve pujada.
    fase = [{"jornada": 9, "inicio": "2026-12-08T21:00:00+01:00", "fase": True}]
    saldo = [{"at": "2026-12-08T19:30:00+00:00", "balance": 500_000, "committed": 0}]
    perdida = {**mal, "ganada": False}
    (fila,) = T.la_caja_en_cada_ronda(saldo, [perdida], fase, desde, hasta)
    assert (fila["sombra"], fila["rompe"], fila["regla"]) == (-2_000_000, True, "EN_ROJO"), fila
    # Con la mañana en otro formato (texto) o sin ella.
    assert T.la_puja_se_resuelve({"ahora": "2026-12-08T07:30:00+00:00"}) == _t(
        "2026-12-09T07:00:00+01:00")
    for basura in ({}, {"ahora": None}, {"ahora": "x"}, {"ahora": 5}):
        assert T.la_puja_se_resuelve(basura) is None, basura
        assert T.el_cobro_por_su_regla(basura, rondas) is None, basura


def test_la_prueba_dice_las_rondas_que_no_puede_mirar():
    # Sin fila de la bitacora en las 6 h de antes del saque, la 4 no mira
    # esa ronda. Antes se callaba; ahora se cuenta (no decide).
    rondas = M.marcar_las_fases(V1._rondas(), V1._rondas())
    desde, hasta = _t("2026-12-08T00:00:00+01:00"), _t("2026-12-12T00:00:00+01:00")
    saldo = [{"at": "2026-12-09T18:13:00+00:00", "balance": 500_000, "committed": 0}]
    miradas = T.la_caja_en_cada_ronda(saldo, [], rondas, desde, hasta)
    sin = T.las_rondas_sin_caja(saldo, rondas, desde, hasta)
    assert [f["jornada"] for f in miradas] == [8], miradas
    assert [f["jornada"] for f in sin] == [16], sin
    # Con su fila, la J16 se mira y ya no falta.
    saldo.append({"at": "2026-12-11T19:10:00+00:00", "balance": 500_000, "committed": 0})
    assert T.las_rondas_sin_caja(saldo, rondas, desde, hasta) == []
    s = T.resumen({"rondas": 1, "violaciones": 0, "filas": [], "lo_viejo": [],
                   "caja_en_cada_ronda": [], "rondas_sin_caja": sin})
    assert s["rondas_sin_caja_mirada"] == 1, s
    assert all(s["partes_del_criterio"][k] for k in ("0_violaciones_al_decidir",
                                                     "0_rondas_en_rojo_por_la_sombra")), s


def test_un_proteger_que_no_se_lee_no_propone():
    # `los_objetivos.json` se toca a mano. Un `proteger` que es un objeto,
    # que no esta, que viene vacio o con una fila sin su jugador guardaba a
    # nadie (Yamal incluido) y la sombra proponia.
    real = json.loads((RAIZ / "config" / "los_objetivos.json").read_text(encoding="utf-8"))
    sin = {k: v for k, v in real.items() if k != "proteger"}
    malos = [{**real, "proteger": {"player_id": YAMAL}}, {**real, "proteger": [{"id": YAMAL}]},
             sin, {}, {**real, "proteger": []}, {**real, "proteger": "26271"},
             {**real, "proteger": [{"player_id": YAMAL}, {"player_id": "x"}]},
             {**real, "proteger": [{"player_id": True}]}, {**real, "proteger": [26271.5]},
             {**real, "proteger": [None]}]
    with tempfile.TemporaryDirectory() as tmp:
        rutas = V1._escribe_el_mundo(Path(tmp))
        destino = Path(tmp) / "plan.jsonl"
        ruta = Path(tmp) / "objetivos.json"
        for objetivos in malos:
            ruta.write_text(json.dumps(objetivos), encoding="utf-8")
            with _SinAjenos(encendida=True):
                r = M.correr(ahora=AHORA, rutas={**rutas, "objetivos": str(ruta)},
                             apuntar_en=destino)
            assert r["motivo"] == "SIN_DATOS: objetivos", (objetivos.get("proteger"), r["motivo"])
            assert r["fila"]["cambios"] == [], r["fila"]["cambios"]
            assert M.el_proteger_se_lee(objetivos) is False, objetivos
        # Una lista de ids sueltos, o mezclada con objetos, se lee y guarda.
        for bueno in ([YAMAL, 42277], [{"player_id": YAMAL}, "42277"], real["proteger"]):
            assert M.el_proteger_se_lee({"proteger": bueno}) is True, bueno
            assert M.los_protegidos(M.los_objetivos({"proteger": bueno}), {}, AHORA) == {
                YAMAL, 42277}, bueno
            ruta.write_text(json.dumps({**real, "proteger": bueno}), encoding="utf-8")
            with _SinAjenos(encendida=True):
                r = M.correr(ahora=AHORA, rutas={**rutas, "objetivos": str(ruta)},
                             apuntar_en=destino)
            assert r["motivo"] == "PROPONE", (bueno, r["motivo"])
    for basura in (None, "x", 5, [1], {"proteger": object()}):
        assert M.el_proteger_se_lee(basura) is False


def _el_mundo_con(viejo, nuevo_id, nombre=None):
    """El mundo de la V1 con el medio que sale (`viejo`) cambiado de id y,
    si se pide, de nombre."""
    liga, once, mercado, cierres = V1._mundo()

    def cambia(f):
        if f.get("id") == viejo:
            f = {**f, "id": nuevo_id, "name": nombre or f.get("name")}
        return f

    liga = {(nuevo_id if k == viejo else k): cambia(v) for k, v in liga.items()}
    once = [cambia(f) for f in once]
    cierres = [{(str(nuevo_id) if k == str(viejo) else k): v for k, v in c.items()}
               for c in cierres]
    return liga, once, mercado, cierres


def _proponer_sin_protegidos(liga, once, mercado, cierres):
    ctx = X.contexto(list(liga.values()), V1._calendario(),
                     [{"team": n, "biwenger_team_id": i} for n, i in V1.EQUIPOS], AHORA)
    caja = M.la_caja_del_plan(20_000_000, V1._rondas(), AHORA, fuente="PRUEBA",
                              maximo_de_puja=30_000_000)
    # Solo el 301 (el de la orden), como en la V1: nada de los objetivos.
    return M.proponer(once=once, mercado=mercado, liga=liga, ctx=ctx,
                      modelo=V1._modelo_sin_rivales(), caja=caja, objetivos=M.los_objetivos({}),
                      cierres=cierres, protegidos={301}, vetados=set(),
                      plantilla={f["id"] for f in once}, ofertas=V1._ofertas())


def test_yamal_no_sale_nunca_aunque_no_llegue_protegido():
    # Con el mundo de la V1 (sin vetados), el medio que sale es el 302.
    plan = _proponer_sin_protegidos(*V1._mundo())
    assert 302 in {c["sale"] for c in plan["cambios"]}, plan["cambios"]
    # El mismo jugador con el id de Yamal: no sale, aunque nadie lo proteja.
    plan = _proponer_sin_protegidos(*_el_mundo_con(302, YAMAL))
    assert plan["motivo"] == "PROPONE", plan["motivo"]
    assert YAMAL not in {c["sale"] for c in plan["cambios"]}, plan["cambios"]
    # Ni con otro id y su nombre, con tildes o espacios de mas.
    for nombre in ("Lamine Yamal", "Lamíne  YAMAL", " yamál "):
        plan = _proponer_sin_protegidos(*_el_mundo_con(302, 302, nombre=nombre))
        assert plan["motivo"] == "PROPONE", (nombre, plan["motivo"])
        assert 302 not in {c["sale"] for c in plan["cambios"]}, (nombre, plan["cambios"])
    assert M._el_nombre_llano("  Lamíne\tYAMAL ") == "lamine yamal"
    assert [M._el_nombre_llano(x) for x in (None, "", 5)] == ["", "", "5"]
    # Otro nombre que lo lleva dentro no es el: el suelo es por nombre entero.
    assert M._el_nombre_llano("Yamalito") not in M.NOMBRES_QUE_NUNCA_SALEN


def test_la_prueba_hacia_atras_pasa_los_protegidos_de_los_objetivos():
    # Hasta el 12/12 `simular` le pasaba `protegidos=set()` a `proponer`: la
    # prueba vendia a Marc Santos (protegido hasta el 15/12) el 06/12. Ahora,
    # los de los objetivos con su `hasta` mirado cada mañana.
    datos = {
        "escaparates": [{"dia_de_mercado": d, "players": []}
                        for d in ("2026-12-14", "2026-12-16")],
        "cierres": [{"cerrada_en": "2026-12-01T23:00:00+01:00", "jornada": 15, "players": {}}],
        "titularidad": {}, "marcador": {}, "tablon": [], "precios": {},
        "pujas": {"bids": {}}, "status": {}, "calendario": {},
        "saldo": [{"at": "2026-12-14T06:00:00+00:00", "balance": 5_000_000, "committed": 0},
                  {"at": "2026-12-16T06:00:00+00:00", "balance": 5_000_000, "committed": 0}],
        "objetivos": {"proteger": [{"player_id": YAMAL},
                                   {"player_id": 42277, "hasta": "2026-12-15T23:59:00+01:00"}]},
    }
    vistos, original = [], M.proponer

    def espia(**k):
        vistos.append((k["caja"]["ahora"], set(k["protegidos"])))
        return original(**k)

    M.proponer = espia
    try:
        r = T.simular(datos, "2026-12-01", None, rondas=3)
    finally:
        M.proponer = original
    assert r["dias"] == 2, r
    assert r["motivo"] is None and T.resumen(r)["motivo"] is None, r["motivo"]
    assert vistos == [("2026-12-14T07:30:00+00:00", {YAMAL, 42277}),
                      ("2026-12-16T07:30:00+00:00", {YAMAL})], vistos

    # Con un `proteger` que no se lee entero, como la vuelta: no se propone
    # nada, aqui ningun dia, y se dice. Antes corria con solo el suelo de
    # Yamal (y un 26271.0 ya no se lee).
    for malo in ({"player_id": YAMAL}, [{"player_id": float(YAMAL)}], [], None):
        vistos.clear()
        M.proponer = espia
        try:
            r = T.simular({**datos, "objetivos": {"proteger": malo}}, "2026-12-01", None,
                          rondas=3)
        finally:
            M.proponer = original
        assert vistos == [], (malo, vistos)
        assert (r["motivo"], r["dias"], r["filas"]) == ("SIN_DATOS: objetivos", 0, []), r
        s = T.resumen(r)
        assert s["motivo"] == "SIN_DATOS: objetivos" and s["cumple"] is False, s


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        with _SinAjenos():
            prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
