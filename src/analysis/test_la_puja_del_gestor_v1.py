"""
LA PUJA Y EL xP DEL GESTOR (05/12/2026, hito 7 en sombra). Guardias de
`src/gestor/puja.py`, `src/gestor/xp.py` y `config/los_objetivos.json`.

QUE SE COMPRUEBA

    1. Los importes: terminado en 9.900 hacia arriba y hacia abajo, la
       prima, el tramo, «da puntos».
    2. Las subastas salen del escaparate y del tablon: el dia de mercado
       es la vispera del evento, la puja rival es la mejor que no es
       nuestra, «sube» se lee del almacen de precios de antes del reset, y
       el que nadie compro es una subasta sin rival.
    3. El modelo: P(ganar) a mano en una clase, creciente con la prima, se
       encoge hacia la clase de arriba, y con `quien` solo mira las suyas.
       Sin fuga de futuro con `hasta`.
    4. La politica: reventa sin prima; sin rival +2-3 % en 9.900;
       disputado y de PUNTOS la prima mas baja con P >= 0,6 y tope +25 %;
       de 8 M para arriba no se pelea; y `maximumBid` manda.
    5. La calibracion con nuestras pujas usa solo lo de antes, se queda con
       la ultima puja de cada subasta, y el ajuste (gamma) baja la P sin
       tocar 0 y 1.
    6. El xP a 3 rondas: neutro sin calendario, 0 en la ronda que su
       equipo no juega, None sin FF. La forma de los ultimos 4 a mano
       (Remiro: 1,00).
    7. `config/los_objetivos.json`: la forma que lee la mejora, el
       criterio del hito 2 y los `proteger`/`conservar` de la orden.
    8. Con basura, nada lanza.

No lee el estado, ni la red, ni el reloj: todo con fichas escritas aqui.
"""

from __future__ import annotations

import json
import math
import sys

from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.gestor import puja as P   # noqa: E402
from src.gestor import xp as X     # noqa: E402

YO, LUISMI, POLLO, OTRO = P.NOSOTROS, P.LUISMI, P.POLLO, 14176382


def _cerca(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) <= tol


def _epoch(texto):
    return datetime.fromisoformat(texto).timestamp()


# ============================================================
# 1. LOS IMPORTES
# ============================================================

def test_los_importes():
    assert P.en_9900(2_200_000) == 2_209_900
    assert P.en_9900(2_209_900) == 2_209_900
    assert P.en_9900(2_209_901) == 2_219_900
    assert P.en_9900(275_400) == 279_900
    assert P.en_9900_hasta(2_750_000) == 2_749_900
    assert P.en_9900_hasta(2_749_900) == 2_749_900
    assert P.en_9900_hasta(2_745_000) == 2_739_900
    assert P.en_9900_hasta(5_000) is None
    assert _cerca(P.la_prima(1_100_000, 1_000_000), 0.1)
    assert P.la_prima(1, 0) is None
    assert [P.tramo(x) for x in (0, 999_999, 1_000_000, 2_999_999, 3_000_000, 8_000_000)] == [
        "<1M", "<1M", "1-3M", "1-3M", "3-8M", ">=8M"]
    assert P.da_puntos(4.0, 80, 3) is True
    assert P.da_puntos(3.9, 90, 3) is False
    assert P.da_puntos(4.5, 90, 1) is False          # el portero pide 5
    assert P.da_puntos(5.0, 79, 1) is False
    assert P.da_puntos(None, 90, 3) is None


# ============================================================
# 2. LAS SUBASTAS
# ============================================================

def _escaparate(dia, jugadores):
    return {"dia_de_mercado": dia, "players": [
        {"id": pid, "position": pos, "price": precio, "points": 20, "played": 5,
         "starter_probability": ff} for pid, pos, precio, ff in jugadores]}


def _compra(cuando, pid, ganador, importe, perdedoras=()):
    entrada = {"player": pid, "to": {"id": ganador}, "amount": importe}
    if perdedoras:
        entrada["bids"] = [{"user": {"id": u}, "amount": a} for u, a in perdedoras]
    return {"type": "market", "date": _epoch(cuando), "content": [entrada]}


def test_las_compras_son_de_la_vispera_y_ordenadas():
    # Resuelta a las 07:05 de Madrid del 11/11: es del escaparate del 10/11.
    ev = [_compra("2026-11-11T07:05:00+01:00", 7, LUISMI, 1_150_000, [(YO, 1_100_000)]),
          {"type": "transfer", "date": 1, "content": []},
          {"type": "market", "date": _epoch("2026-11-11T07:05:00+01:00"),
           "content": [{"player": 8, "from": {"id": OTRO}, "amount": 5}]}]
    compras = P.las_compras(ev)
    assert compras == {("2026-11-10", 7): [(LUISMI, 1_150_000), (YO, 1_100_000)]}


def test_dia_de_mercado():
    assert P.dia_de_mercado("2026-11-10T06:30:00+01:00") == "2026-11-09"
    assert P.dia_de_mercado("2026-11-10T07:20:00+01:00") == "2026-11-10"
    assert P.dia_de_mercado("2026-11-10T05:20:00+00:00") == "2026-11-09"
    assert P.dia_de_mercado("basura") is None


def test_sube_con_el_almacen_de_antes_del_reset():
    reset = P.el_reset("2026-11-10").timestamp()
    precios = {"7": {"t": [reset - 40 * 3600, reset - 3 * 3600, reset + 600],
                     "p": [900_000, 1_000_000, 1_050_000]}}
    assert P.subio(precios, 7, "2026-11-10", 1_050_000) is True
    assert P.subio(precios, 7, "2026-11-10", 1_000_000) is False
    assert P.subio(precios, 8, "2026-11-10", 1_000_000) is None
    # Solo vale lo de las 36 h de antes: un dato de hace 40 h no dice nada.
    viejo = {"7": {"t": [reset - 40 * 3600], "p": [900_000]}}
    assert P.subio(viejo, 7, "2026-11-10", 1_000_000) is None


def test_la_rival_es_la_mejor_que_no_es_nuestra():
    s = {"precio": 1_000_000, "pujas": [(YO, 1_200_000), (LUISMI, 1_100_000)]}
    assert _cerca(P.la_rival(s), 0.1)
    assert P.la_rival({"precio": 1_000_000, "pujas": [(YO, 1_000_000)]}) is None
    assert P.la_rival({"precio": 1_000_000, "pujas": []}) is None


def test_las_subastas_de_punta_a_punta():
    esc = [_escaparate("2026-11-10", [(7, 3, 1_000_000, 90), (8, 2, 500_000, 40)])]
    ev = [_compra("2026-11-11T07:05:00+01:00", 7, POLLO, 1_120_000, [(LUISMI, 1_050_000)])]
    subs = P.las_subastas(esc, ev, forma_de=lambda pid, dia, ficha: 5.0 if pid == 7 else 1.0)
    assert len(subs) == 2
    s7 = [s for s in subs if s["pid"] == 7][0]
    assert s7["pujas"] == [(POLLO, 1_120_000), (LUISMI, 1_050_000)]
    assert s7["puntos"] is True and s7["tramo"] == "1-3M" and s7["sube"] is None
    s8 = [s for s in subs if s["pid"] == 8][0]
    assert s8["pujas"] == [] and s8["puntos"] is False


# ============================================================
# 3. EL MODELO
# ============================================================

def _sub(dia, rival, sube=True, puntos=True, precio=2_000_000, quien=LUISMI, nuestra=None):
    pujas = []
    if rival is not None:
        pujas.append((quien, int(precio * (1 + rival))))
    if nuestra is not None:
        pujas.append((YO, int(precio * (1 + nuestra))))
    pujas.sort(key=lambda x: -x[1])
    return {"dia": dia, "pid": 1, "posicion": 3, "precio": precio, "sube": sube,
            "puntos": puntos, "tramo": P.tramo(precio), "pujas": pujas}


def test_p_ganar_a_mano():
    # 4 subastas de la misma clase: sin rival, +5 %, +10 %, +20 %.
    subs = [_sub("2026-11-01", None), _sub("2026-11-02", 0.05),
            _sub("2026-11-03", 0.10), _sub("2026-11-04", 0.20)]
    m = P.entrenar(subs)
    assert m["n"] == 4
    clase = m["clases"]["sube=1|puntos=1|tramo=1-3M"]
    assert clase["n"] == 4 and clase["sin_rival"] == 1
    # Todas las clases son la misma (todas iguales): sin encoger, a mano.
    assert _cerca(P.p_ganar(m, 0.0, sube=True, puntos=True, precio=2_000_000), 0.25)
    assert _cerca(P.p_ganar(m, 0.07, sube=True, puntos=True, precio=2_000_000), 0.5)
    assert _cerca(P.p_ganar(m, 0.15, sube=True, puntos=True, precio=2_000_000), 0.75)
    assert _cerca(P.p_ganar(m, 0.30, sube=True, puntos=True, precio=2_000_000), 1.0)
    # Empate: medio.
    assert _cerca(P.p_ganar(m, 0.10, sube=True, puntos=True, precio=2_000_000), 0.625)
    assert _cerca(P.p_rival(m, sube=True, puntos=True, precio=2_000_000), 0.75)


def test_p_ganar_crece_con_la_prima_y_se_encoge():
    subs = [_sub("2026-11-01", 0.10) for _ in range(5)] + \
           [_sub("2026-11-01", None, sube=False, puntos=False) for _ in range(95)]
    m = P.entrenar(subs)
    anterior = -1
    for x in (0.0, 0.05, 0.11, 0.2):
        q = P.p_ganar(m, x, sube=True, puntos=True, precio=2_000_000)
        assert q >= anterior
        anterior = q
    # Con 5 de su clase (todas con rival a +10 %) y 95 sin rival arriba,
    # P(ganar a +5 %) no es 0: se encoge hacia todas (0,95).
    q = P.p_ganar(m, 0.05, sube=True, puntos=True, precio=2_000_000)
    assert 0.0 < q < 0.6
    # La de los que no suben, casi 1.
    assert P.p_ganar(m, 0.02, sube=False, puntos=False, precio=2_000_000) > 0.95


def test_quien_mira_solo_las_suyas():
    subs = [_sub("2026-11-01", 0.20, quien=POLLO) for _ in range(10)] + \
           [_sub("2026-11-01", 0.02, quien=LUISMI) for _ in range(10)]
    m = P.entrenar(subs)
    assert P.p_ganar(m, 0.10, sube=True, quien=POLLO) < 0.2
    assert P.p_ganar(m, 0.10, sube=True, quien=LUISMI) > 0.8
    assert P.p_ganar(m, 0.10, sube=True, quien=999) is None
    assert _cerca(P.p_de_quien(m, POLLO, sube=True), 0.5)


def test_nuestra_puja_no_es_rival():
    m = P.entrenar([_sub("2026-11-01", None, nuestra=0.30)])
    assert m["clases"]["*"]["sin_rival"] == 1
    assert "str" not in m["quien"] and str(YO) not in m["quien"]


def test_sin_fuga_de_futuro():
    subs = [_sub("2026-11-01", 0.05), _sub("2026-11-05", 0.30)]
    m = P.entrenar(subs, hasta="2026-11-05")
    assert m["n"] == 1 and m["hasta"] == "2026-11-01"
    assert P.p_ganar(P.entrenar([]), 0.1) is None


# ============================================================
# 4. LA POLITICA
# ============================================================

def _modelo_disputado(rivales):
    return P.entrenar([_sub("2026-11-01", r) for r in rivales])


def test_reventa_sin_prima():
    m = _modelo_disputado([0.1] * 10)
    p = P.la_puja(m, 2_000_000, sube=True, puntos=True, tesis="REVENDER")
    assert p["importe"] == 2_009_900 and p["regla"] == P.REGLA_REVENTA


def test_sin_rival_dos_o_tres_por_ciento():
    m = P.entrenar([_sub("2026-11-01", None, sube=False) for _ in range(20)])
    p = P.la_puja(m, 2_000_000, sube=False, puntos=True)
    assert p["regla"] == P.REGLA_SIN_RIVAL and not p["disputado"]
    assert p["importe"] % 10_000 == 9_900
    assert 0.02 <= p["prima"] <= 0.03
    # Precios pequeños: el 9.900 de +2 % se pasa de +3 %; el de hasta +3 %
    # baja de lo que pide, asi que se queda el de +2 %.
    p = P.la_puja(m, 270_000, sube=False, puntos=True)
    assert p["importe"] == 279_900


def test_disputado_y_de_puntos_la_prima_mas_baja_con_06():
    # Rivales a +4, +6, +8, +12 y +30 %: P(ganar) >= 0,6 pide pasar a 3 de
    # 5 -> por encima de +8 %.
    m = _modelo_disputado([0.04, 0.06, 0.08, 0.12, 0.30])
    p = P.la_puja(m, 2_000_000, sube=True, puntos=True)
    assert p["regla"] == P.REGLA_PRIMA and p["disputado"]
    assert p["importe"] % 10_000 == 9_900
    assert 0.08 < p["prima"] <= 0.12
    assert p["p_ganar"] >= P.P_OBJETIVO
    # Y la de un pelo menos no llega.
    assert P.p_ganar(m, 0.08, sube=True, puntos=True, precio=2_000_000) < P.P_OBJETIVO


def test_el_tope_del_25():
    m = _modelo_disputado([0.40] * 10)
    p = P.la_puja(m, 2_000_000, sube=True, puntos=True)
    assert p["regla"] == P.REGLA_TOPE
    assert p["importe"] == 2_499_900 and p["prima"] <= P.TOPE
    assert p["p_ganar"] < P.P_OBJETIVO


def test_de_8_millones_no_se_pelea_con_pollo():
    m = P.entrenar([_sub("2026-11-01", 0.15, precio=9_000_000, quien=POLLO) for _ in range(10)])
    p = P.la_puja(m, 9_000_000, sube=True, puntos=True)
    assert p["regla"] == P.REGLA_POLLO and p["disputado"]
    assert p["prima"] <= 0.03


def test_maximum_bid_manda():
    m = P.entrenar([_sub("2026-11-01", None, sube=False) for _ in range(20)])
    assert P.la_puja(m, 2_000_000, sube=False, puntos=True, maximo=2_000_000) is None
    assert P.la_puja(m, 2_000_000, sube=False, puntos=True, maximo=3_000_000) is not None
    assert P.la_puja(m, 0, sube=False) is None


# ============================================================
# 5. LA CALIBRACION Y EL AJUSTE
# ============================================================

def test_la_calibracion_usa_lo_de_antes_y_la_ultima_puja():
    subs = []
    for d in range(1, 11):
        subs.append({**_sub(f"2026-11-{d:02d}", 0.05), "pid": 100 + d})
    subs.append({**_sub("2026-11-20", None, nuestra=0.02), "pid": 7})
    libro = {"bids": {
        "7:a": {"player_id": 7, "amount": 2_010_000, "placed_at": "2026-11-20T08:00:00+00:00",
                "outcome": "WON"},
        "7:b": {"player_id": 7, "amount": 2_040_000, "placed_at": "2026-11-20T09:00:00+00:00",
                "outcome": "WON"},
        "9:a": {"player_id": 9, "amount": 1, "placed_at": "2026-11-20T09:00:00+00:00",
                "outcome": "PENDING"},
    }}
    c = P.calibracion(subs, libro)
    assert c["n"] == 1 and c["ganadas"] == 1
    # Con lo de antes del 20/11 (10 subastas con rival a +5 %), una puja a
    # +2 % gana con P ~ 0: el futuro (que gano) no se ve.
    assert c["filas"][0][0] < 0.1
    assert P.calibracion(subs, libro, desde="2026-11-21")["n"] == 0


def test_el_ajuste_baja_la_p_sin_tocar_los_extremos():
    m = _modelo_disputado([0.04, 0.06, 0.08, 0.12, 0.30])
    filas = [(0.8, 0)] * 10 + [(0.8, 1)] * 6
    a = P.con_el_ajuste(m, {"filas": filas})
    g = a["ajuste"]["gamma"]
    assert g > 1 and a["ajuste"]["brier_despues"] <= a["ajuste"]["brier_antes"]
    antes = P.p_ganar(m, 0.10, sube=True, puntos=True, precio=2_000_000)
    despues = P.p_ganar(a, 0.10, sube=True, puntos=True, precio=2_000_000)
    assert _cerca(despues, antes ** g)
    assert _cerca(P.p_ganar(a, 0.5, sube=True, puntos=True, precio=2_000_000), 1.0)
    # Pocas filas: sin ajuste.
    assert P.con_el_ajuste(m, {"filas": filas[:3]})["ajuste"]["gamma"] == 1.0


# ============================================================
# 6. EL xP A 3 RONDAS Y LA FORMA
# ============================================================

def _calendario():
    partidos = []
    for j, dia in ((16, "2026-12-12"), (17, "2026-12-19"), (18, "2027-01-03")):
        partidos.append({"matchday": j, "home": "Equipo A", "away": "Equipo B",
                         "kickoff": f"{dia}T18:00:00+01:00"})
        if j != 17:
            partidos.append({"matchday": j, "home": "Equipo C", "away": "Equipo D",
                             "kickoff": f"{dia}T20:00:00+01:00"})
    return {"matches": partidos}


def _clasificacion():
    return [{"team": n, "biwenger_team_id": i} for n, i in
            (("Equipo A", 1), ("Equipo B", 2), ("Equipo C", 3), ("Equipo D", 4))]


def test_el_xp_a_tres_rondas():
    ahora = datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc)
    ctx = X.contexto([], _calendario(), _clasificacion(), ahora)
    assert ctx["con_calendario"] and len(ctx["rondas"]) == 3
    ficha = {"points": 40, "played": 10, "position": 3, "team_id": 3}
    r = X.xp_rondas(ctx, ficha, 90)
    # El equipo C no juega la J17: esa ronda vale 0 y las otras dos igual.
    assert r["rondas"][1] == 0 and r["rondas"][0] > 0
    assert _cerca(r["rondas"][0], r["rondas"][2], 1e-4)
    assert _cerca(r["por_ronda"], r["total"] / 3)
    # Sin calendario: tres rondas neutras, el xP base.
    neutro = X.xp_rondas(X.contexto([], None, None, ahora), ficha, 90)
    assert neutro["motivo"] == "RONDAS_NEUTRAS" and len(neutro["rondas"]) == 3
    assert _cerca(neutro["rondas"][0], neutro["rondas"][1])
    # Sin FF: None, no 0.
    assert X.xp_rondas(ctx, ficha, None)["por_ronda"] is None


def test_la_forma_de_remiro():
    # Las fotos de cierre J7-J14 de Remiro y su (56, 14) del 05/12: 1,00.
    cierres = [{"7003": v} for v in ([36, 6], [41, 7], [48, 8], [51, 9], [52, 10],
                                     [52, 10], [58, 12], [54, 13])]
    serie = X.la_serie(7003, cierres, 56, 14)
    assert len(serie) == 9
    assert _cerca(X.forma(serie), 1.0)
    assert X.los_partidos(serie)[:4] == [2.0, -4.0, 3.0, 3.0]
    assert _cerca(X.de_temporada(56, 14), 4.0)
    assert X.forma([]) is None and X.de_temporada(5, 0) is None


# ============================================================
# 7. LOS OBJETIVOS
# ============================================================

def test_los_objetivos_del_fichero():
    datos = json.loads((RAIZ / "config" / "los_objetivos.json").read_text(encoding="utf-8"))
    c = datos["criterio_unico"]
    assert c["mejora_minima_pts_ronda"] == 1.5 and c["ff_minimo"] == 80
    assert c["portero"] == {"ultimos_4_minimo": 5.3, "o_temporada_minimo": 5.2,
                            "con_ultimos_4_minimo": 4.0, "precio_maximo": 4_500_000}
    assert c["medio"] == {"ultimos_4_minimo": 4.0}
    assert {k: v["necesidad"] for k, v in datos["necesidad"].items()} == {
        "1": "ALTA", "2": "NINGUNA", "3": "ALTA", "4": "NINGUNA"}
    assert datos["necesidad"]["1"]["ganancia_minima"] == 0.3
    proteger = {f["player_id"] for f in datos["proteger"]}
    assert 26271 in proteger                         # Yamal se queda
    # Copiados de la orden del 05/12 (que caduca el 21/12). NO se compara
    # con la orden de hoy: el gestor la cambia a mano y una guardia que se
    # pone roja al tocar la orden pararia la vuelta.
    assert datos["copiados_de"]["fichero"] == "config/la_orden_del_gestor.json"
    assert all(isinstance(f["player_id"], int) and f.get("nombre")
               for f in datos["proteger"] + datos["conservar"])
    assert len(datos["conservar"]) >= 1
    # Y lo que lee la mejora en sombra.
    from src.gestor.mejora_sombra import los_objetivos
    leido = los_objetivos(datos)
    assert leido["ganancia"] == {1: 0.3, 2: 0.5, 3: 0.3, 4: 0.5}
    assert leido["criterio"]["portero"]["precio_maximo"] == 4_500_000


# ============================================================
# 8. CON BASURA, NADA LANZA
# ============================================================

def test_con_basura_nada_lanza():
    basura = (None, "x", [], {}, -1, float("nan"), float("inf"), object(), True)
    for b in basura:
        P.en_9900(b)
        P.en_9900_hasta(b)
        P.la_prima(b, b)
        P.tramo(b)
        P.da_puntos(b, b, b)
        P.el_reset(b)
        P.dia_de_mercado(b)
        P.las_compras(b)
        P.subio(b, b, b, b)
        P.las_subastas(b, b, precios=b)
        P.la_rival(b) if isinstance(b, dict) else None
        m = P.entrenar(b)
        P.p_ganar(b, b, sube=b, puntos=b, precio=b, quien=b)
        P.p_rival(b, sube=b, puntos=b, precio=b)
        P.p_de_quien(b, b, sube=b)
        P.resumen(b)
        P.la_puja(b, b, sube=b, puntos=b, tesis=b, maximo=b)
        P.calibracion(b, b)
        P.con_el_ajuste(m, b)
        P.el_modelo(b, b)
        X.contexto(b, b, b, b, b)
        X.xp_rondas(b, b, b)
        X.los_partidos(b)
        X.forma(b, b)
        X.de_temporada(b, b)
        X.la_serie(b, b, b, b)
    q = P.p_ganar(_modelo_disputado([0.1]), float("nan"))
    assert q is None
    assert math.isfinite(P.p_ganar(_modelo_disputado([0.1]), 0.2))


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
