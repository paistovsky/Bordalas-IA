"""
LA PUJA SEGUN LA SEGUNDA (23/12/2026, V5, pieza A). Guardias de
`BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA` (`src/actions/la_ronda_de_la_manana.py`:
`la_segunda_de_la_vuelta`, `_la_segunda`, `decidir`, `correr`) y del
estimador `src/gestor/la_segunda_puja.py`.

QUE SE COMPRUEBA

    1. Nace apagado, se lee en un sitio con el patron de la casa, tiene
       frase en el tablon, esta en la verja y NO en el YAML.
    2. APAGADO = MAIN BYTE A BYTE: la huella de `decidir` en 3.000 estados
       de mentira es la de main (la de `test_la_ronda_no_pisa_el_cierre_v1`),
       con y sin las primas medidas, sin pasar nada y pasando None; y
       `correr` apagado no lee los libros ni le pasa nada a `decidir`.
       Encendido SIN DATOS (la estimacion None) las acciones son las de
       siempre en los 3.000.
    3. El estimador, con subastas de mentira: las ventas del tablon (las
       reemisiones, las de un manager), las subastas del escaparate (solo
       los dias resueltos; la subida de cada fuente), los cuantiles con y
       sin rival, sin fuga de futuro, la caja de los rivales, y None sin
       saber si sube o con pocas parecidas.
    4. La decision: las cuatro reglas y, en 2.000 casos al azar, el
       importe siempre entre el minimo y el maximo.
    5. Encendido en `decidir`, con casos rehechos de la semana: Castrin
       (rival esperado por encima: no puja, freno y motivo), Guridi (sin
       rival: precio + 1 %), Fofana (rival por debajo: por encima del p75,
       sin pasar del maximo), los de un manager no se tocan, y en 3.000
       estados la puja nueva nunca pasa de la de siempre y lo que no es
       pujar no cambia.
    6. `correr` encendido: la salida lo cuenta (motivo
       SEGUNDA_PUJA_POR_ENCIMA, decisiones, ahorro) y no escribe lo que no
       se puja; `la_segunda_de_la_vuelta` estima solo con lo de antes del
       dia.
    7. Las dos herramientas: la prueba hacia atras (las retiradas no
       cuentan, el credito liberado, las ganadas que se dejan) y la puja
       sugerida de un fichaje.
    8. Con basura no lanza.
"""

import inspect
import json
import math
import os
import random
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from src.actions import la_ronda_de_la_manana as R   # noqa: E402
from src.gestor import la_segunda_puja as L          # noqa: E402

ENV = "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA"
ENV_PRIMAS = "BORDALAS_LAS_PRIMAS_MEDIDAS"

# Los de la ronda que cambian lo que hace `decidir` o `correr`: cada prueba
# los pone o los quita ella (doctrina 104: la verja corre con los de
# produccion encendidos).
LIMPIO = {ENV: None, ENV_PRIMAS: None, R.ENV_NO_PISA_EL_CIERRE: None,
          R.ENV_CUALQUIER_SUBIDA: None, R.ENV_LIBRO_DE_LA_RONDA: None,
          R.ENV_PUERTA: None, R.ENV_SOLO_LO_QUE_PAGA: None, "BORDALAS_LA_HUCHA": None,
          "BORDALAS_LA_CAJA_VE_LA_ORDEN": None, "BORDALAS_EL_CIERRE_DEJA_EL_COLCHON": None,
          "BORDALAS_LA_FASE_DE_LA_J23": None}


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


def _pujas(acciones):
    return {a["player_id"]: a["importe"] for a in acciones if a.get("accion") == "PUJAR"}


def _no_pujar(acciones):
    return [a for a in acciones if a.get("accion") != "PUJAR"]


def _segunda(estimaciones):
    """Lo que `correr` le pasa a `decidir`, con estimaciones fijas por
    jugador (o una funcion)."""
    if callable(estimaciones):
        return {"estimar": estimaciones, "decisiones": [], "subastas": 0}
    return {"estimar": lambda pid, precio, ficha: estimaciones.get(pid),
            "decisiones": [], "subastas": 0}


def _est(p_rival, p50, p75, p90=None):
    return {"p_rival": p_rival, "se_espera_rival": p_rival >= L.UMBRAL_DE_RIVAL,
            "p50": p50, "p75": p75, "p90": p90 if p90 is not None else p75,
            "n_rivales": 1.0, "n": 50, "n_efectivo": 30.0}


# ------------------------------------------------------------------
# 1. UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml():
    assert R.ENV_SEGUNDA == ENV
    with _Entorno(**{ENV: None}):
        assert R.la_puja_segun_la_segunda_activa() is False
    for v in ("", "0", "no", "false", "off", "2", "sí"):
        with _Entorno(**{ENV: v}):
            assert R.la_puja_segun_la_segunda_activa() is False, v
    for v in ("1", "true", "si", "yes", " TRUE ", "Si"):
        with _Entorno(**{ENV: v}):
            assert R.la_puja_segun_la_segunda_activa() is True, v
    from src.telemetry.el_tablon import QUE_HACE
    frase = QUE_HACE.get(ENV) or ""
    assert len(frase) > 40, frase
    assert "Nunca puja mas que hoy" in frase and "Sin datos, la puja de siempre" in frase, frase
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if camino.name != "el_tablon.py" and ENV in camino.read_text(errors="ignore"):
            lectores.append(camino.name)
    assert lectores == ["la_ronda_de_la_manana.py"], lectores
    from scripts.los_interruptores import inventario, lectores as cuando_se_lee
    ruta = RAIZ / "src" / "actions" / "la_ronda_de_la_manana.py"
    assert cuando_se_lee(ruta).get(ENV) == "AL_LLAMARSE", cuando_se_lee(ruta)
    assert ENV in inventario()
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_la_puja_segun_la_segunda_v1"' in verja
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: no va en el YAML"
    assert inspect.signature(R.decidir).parameters["segunda_puja"].default is None
    # El paquete del gestor: ni escritor ni red.
    fuente = (RAIZ / "src" / "gestor" / "la_segunda_puja.py").read_text(encoding="utf-8")
    for prohibido in ("write_client", "requests", "urllib", "http.client", "socket"):
        assert prohibido not in fuente, prohibido


# ------------------------------------------------------------------
# 2. APAGADO = MAIN BYTE A BYTE
# ------------------------------------------------------------------

def test_apagado_la_huella_de_main():
    from src.analysis.test_la_ronda_no_pisa_el_cierre_v1 import HUELLA_DE_MAIN, la_huella
    for primas, huella in HUELLA_DE_MAIN.items():
        with _Entorno(**{**LIMPIO, ENV_PRIMAS: primas}):
            assert la_huella(R.decidir) == huella, (primas, la_huella(R.decidir))
            assert la_huella(R.decidir, segunda_puja=None) == huella, primas


def test_encendido_sin_datos_son_las_acciones_de_siempre():
    """Con la estimacion None (sin libros o pocas parecidas) se puja lo de
    siempre: en los 3.000 estados, las mismas acciones."""
    from src.analysis.test_la_ronda_no_pisa_el_cierre_v1 import ESTADOS_DE_LA_HUELLA, un_estado
    for primas in (None, "1"):
        with _Entorno(**{**LIMPIO, ENV_PRIMAS: primas}):
            for i in range(ESTADOS_DE_LA_HUELLA):
                estado = un_estado(i)
                assert R.decidir(**estado, segunda_puja=_segunda({})) == R.decidir(**estado), i


def test_correr_apagado_no_lee_los_libros_ni_toca_decidir():
    llamadas = []
    viejos = (R.la_segunda_de_la_vuelta, R.decidir, L.las_subastas_del_disco)

    def _espia_vuelta(*a, **k):
        llamadas.append("vuelta")
        return viejos[0](*a, **k)

    def _espia_decidir(**k):
        llamadas.append(sorted(k))
        return viejos[1](**k)

    def _espia_disco(*a, **k):
        llamadas.append("disco")
        return []

    try:
        R.la_segunda_de_la_vuelta, R.decidir = _espia_vuelta, _espia_decidir
        L.las_subastas_del_disco = _espia_disco
        claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1"}
        salidas = []
        for v in (None, "", "0", "no", "off"):
            with _Entorno(**{**claves, ENV: v}), tempfile.TemporaryDirectory() as d:
                llamadas.clear()
                r = _correr(d)
                assert "la_puja_segun_la_segunda" not in r, r
                assert "vuelta" not in llamadas and "disco" not in llamadas, llamadas
                assert all("segunda_puja" not in x for x in llamadas if isinstance(x, list))
                salidas.append(r)
        assert all(s == salidas[0] for s in salidas), salidas
        assert _pujas(salidas[0]["acciones"]) == {SUBE: 1_569_900}, salidas[0]
    finally:
        R.la_segunda_de_la_vuelta, R.decidir, L.las_subastas_del_disco = viejos


# ------------------------------------------------------------------
# 3. EL ESTIMADOR
# ------------------------------------------------------------------

NOS, POLLO, LUISMI, MANZA = 14175949, 14145555, 14156489, 14176382


def _epoch(dia_del_evento, hora_utc=5):
    """El evento `market` de las 07:00 de Madrid del `dia_del_evento`."""
    d = datetime.fromisoformat(dia_del_evento).replace(hour=hora_utc, tzinfo=timezone.utc)
    return int(d.timestamp())


def _venta(pid, ganador, importe, *perdedoras, desde=None):
    c = {"player": pid, "to": {"id": ganador, "name": str(ganador)}, "amount": importe,
         "bids": [{"user": {"id": u, "name": str(u)}, "amount": a} for u, a in perdedoras]}
    if desde is not None:
        c["from"] = {"id": desde}
    return c


def test_las_ventas_del_tablon():
    eventos = [
        {"type": "market", "date": _epoch("2026-12-23"), "content": [
            _venta(1, POLLO, 3_107_000, (LUISMI, 3_025_000), (MANZA, 2_990_000)),
            _venta(2, MANZA, 1_000_000, desde=POLLO),           # de un manager: fuera
        ]},
        # La reemision del mismo hecho con una puja menos: se queda la de mas.
        {"type": "market", "date": _epoch("2026-12-23"), "content": [
            _venta(1, POLLO, 3_107_000, (LUISMI, 3_025_000))]},
        {"type": "transfer", "date": _epoch("2026-12-23"), "content": []},
        {"type": "market", "date": "basura", "content": [_venta(3, POLLO, 1)]},
        "basura", None,
    ]
    v = L.las_ventas(eventos)
    assert set(v) == {("2026-12-22", 1)}, v
    assert v[("2026-12-22", 1)] == [(POLLO, 3_107_000), (LUISMI, 3_025_000), (MANZA, 2_990_000)]
    assert L.los_dias_resueltos(eventos) == {"2026-12-22"}
    assert L.las_ventas(None) == {} and L.las_ventas([{"type": "market", "content": "x"}]) == {}


def _escaparate(dia, *jugadores):
    return {"dia_de_mercado": dia, "players": [
        {"id": pid, "price": precio, "points": puntos, "played": partidos, "position": pos}
        for pid, precio, puntos, partidos, pos in jugadores]}


def test_las_subastas_del_escaparate():
    escaparates = [
        _escaparate("2026-12-20", (10, 1_000_000, 50, 10, 3), (11, 2_000_000, 20, 10, 2)),
        _escaparate("2026-12-21", (10, 1_050_000, 50, 10, 3), (12, 900_000, 0, 0, 4),
                    (13, 3_000_000, 60, 12, 4), (14, 500_000, 30, 10, 1)),
        _escaparate("2026-12-22", (15, 1_000_000, 40, 10, 3)),     # sin resolver
    ]
    eventos = [
        {"type": "market", "date": _epoch("2026-12-21"), "content": [_venta(11, POLLO, 2_100_000)]},
        {"type": "market", "date": _epoch("2026-12-22"), "content": [
            _venta(10, NOS, 1_100_000, (LUISMI, 1_080_000))]},
    ]
    reset_21 = L.el_reset("2026-12-21").timestamp()
    precios = {"13": {"t": [reset_21 - 40 * 3600, reset_21 - 3600], "p": [2_800_000, 2_900_000]}}
    ronda = [{"dia": "2026-12-21", "mercado": [{"id": 12, "sube": -10_000}]}]
    valoracion = [{"dia": "2026-12-20", "id": 14, "price": 480_000}]
    s = {(x["dia"], x["pid"]): x for x in L.las_subastas(
        escaparates, eventos, precios=precios, libro_de_la_ronda=ronda, valoracion=valoracion)}
    assert set(s) == {("2026-12-20", 10), ("2026-12-20", 11), ("2026-12-21", 10),
                      ("2026-12-21", 12), ("2026-12-21", 13), ("2026-12-21", 14)}, sorted(s)
    assert s[("2026-12-21", 10)]["sube"] == 50_000                   # el escaparate de la vispera
    assert abs(s[("2026-12-21", 10)]["pct"] - 0.05) < 1e-9
    assert s[("2026-12-21", 10)]["pujas"] == [(NOS, 1_100_000), (LUISMI, 1_080_000)]
    assert s[("2026-12-21", 12)]["sube"] == -10_000                  # el libro de la ronda
    assert s[("2026-12-21", 12)]["ppp"] is None                      # sin partidos
    assert s[("2026-12-21", 13)]["sube"] == 100_000                  # price_history (36 h)
    assert s[("2026-12-21", 14)]["sube"] == 20_000                   # la valoracion
    assert s[("2026-12-20", 10)]["sube"] is None and s[("2026-12-20", 10)]["pujas"] == []
    assert s[("2026-12-20", 11)]["ppp"] == 2.0 and s[("2026-12-20", 11)]["posicion"] == 2
    assert L.las_subastas(None, None) == [] and L.las_subastas(["x", {}], [1]) == []


def _sintetica(n=60, dia0="2026-11-01", prima_rival=(1.15, 1.20), sube=True, rival=True,
               precio=2_000_000, pct=0.05, ppp=5.0, pos=3, quien=POLLO, g=None):
    """`n` subastas de mentira de un mismo tipo de jugador."""
    g = g or random.Random(7)
    salida = []
    d0 = date.fromisoformat(dia0)
    for i in range(n):
        dia = date.fromordinal(d0.toordinal() + i % 40)
        p = int(precio * g.uniform(0.9, 1.1))
        pujas = []
        if rival:
            pujas = [(quien, int(p * g.uniform(*prima_rival)))]
        salida.append({"dia": dia.isoformat(), "pid": 1000 + i, "precio": p,
                       "sube": int(p * pct) if sube else -10_000, "pct": pct if sube else -0.005,
                       "ppp": ppp, "posicion": pos, "pujas": pujas})
    return salida


def test_estimar_con_rival_y_sin_rival():
    con = _sintetica(prima_rival=(1.15, 1.20))
    sin = _sintetica(n=60, rival=False, sube=False, g=random.Random(8))
    muestra = con + sin
    e = L.estimar(muestra, precio=2_000_000, sube=100_000, ppp=5.0, posicion=3)
    assert e is not None and e["se_espera_rival"] and e["p_rival"] == 1.0, e
    assert 1.15 <= e["p50"] <= e["p75"] <= e["p90"] <= 1.20, e
    assert e["p50_si_hay"] == e["p50"] and e["n_rivales"] == 1.0, e
    # El que no sube: las que no subieron, nadie puja.
    n = L.estimar(muestra, precio=2_000_000, sube=-10_000, ppp=5.0, posicion=3)
    assert n is not None and n["p_rival"] == 0.0 and not n["se_espera_rival"], n
    assert n["p50"] == 0.0 and n["p75"] == 0.0 and n["p50_si_hay"] is None, n
    # Sin saber si sube, no se estima; sin precio tampoco.
    assert L.estimar(muestra, precio=2_000_000, sube=None) is None
    assert L.estimar(muestra, precio=0, sube=1) is None
    assert L.estimar(muestra, precio="x", sube=1) is None
    # Con pocas parecidas, None (8 efectivas como minimo).
    assert L.estimar(con[:5], precio=2_000_000, sube=100_000) is None
    # Mitad con rival y mitad sin: el p50 cuenta los sin rival.
    mitad = _sintetica(n=40, g=random.Random(3)) + _sintetica(
        n=60, rival=False, g=random.Random(4))
    m = L.estimar(mitad, precio=2_000_000, sube=100_000, ppp=5.0, posicion=3, vida_media=0)
    assert abs(m["p_rival"] - 0.4) < 0.02 and not m["se_espera_rival"] and m["p50"] == 0.0, m
    assert m["p75"] >= 1.15 and m["p50_si_hay"] >= 1.15, m


def test_estimar_pesa_lo_parecido():
    """Los caros con subida grande los pelean (+30 %); los baratos que
    apenas suben, +2 %: cada candidato mira a los suyos."""
    caros = _sintetica(n=50, precio=3_000_000, pct=0.06, prima_rival=(1.28, 1.32),
                       g=random.Random(1))
    baratos = _sintetica(n=50, precio=500_000, pct=0.005, prima_rival=(1.01, 1.03),
                         g=random.Random(2))
    a = L.estimar(caros + baratos, precio=3_000_000, sube=180_000, ppp=5.0)
    b = L.estimar(caros + baratos, precio=500_000, sube=2_500, ppp=5.0)
    assert a["p50"] > 1.25 and b["p50"] < 1.05, (a, b)


def test_estimar_sin_fuga_de_futuro_y_la_caja_de_los_rivales():
    antes = _sintetica(n=40, dia0="2026-11-01", prima_rival=(1.01, 1.02), g=random.Random(5))
    despues = _sintetica(n=40, dia0="2026-12-20", prima_rival=(1.40, 1.50), g=random.Random(6))
    todo = antes + despues
    e = L.estimar(todo, precio=2_000_000, sube=100_000, ppp=5.0, posicion=3, hasta="2026-12-20")
    assert e["hasta"] < "2026-12-20" and e["p90"] <= 1.02, e
    assert L.estimar(todo, precio=2_000_000, sube=100_000, hasta="2026-11-01") is None
    # Pollo solo puede pujar 2,1 M hoy: sus pujas de +40 % cuentan como +5 %.
    c = L.estimar(despues, precio=2_000_000, sube=100_000, ppp=5.0, posicion=3,
                  cajas_rivales={POLLO: 2_100_000})
    assert c["p90"] <= 1.05 + 1e-9, c
    # Y si no le llega ni al precio, no cuenta.
    s = L.estimar(despues, precio=2_000_000, sube=100_000, cajas_rivales={POLLO: 1_000_000})
    assert s["p_rival"] == 0.0, s
    # Nuestra puja nunca es la rival.
    nuestras = [dict(x, pujas=[(NOS, x["precio"] * 2)]) for x in despues]
    assert L.estimar(nuestras, precio=2_000_000, sube=100_000)["p_rival"] == 0.0


def test_p_ganar():
    muestra = _sintetica(n=60, prima_rival=(1.10, 1.20), g=random.Random(9))
    assert L.p_ganar(muestra, 2_000_000 * 1.05, precio=2_000_000, sube=100_000) == 0.0
    assert L.p_ganar(muestra, 2_000_000 * 1.25, precio=2_000_000, sube=100_000) == 1.0
    q = L.p_ganar(muestra, 2_000_000 * 1.15, precio=2_000_000, sube=100_000)
    assert 0.2 < q < 0.8, q
    assert L.p_ganar(muestra, 1, precio=0, sube=1) is None
    assert L.p_ganar(muestra[:3], 1, precio=2_000_000, sube=1) is None


# ------------------------------------------------------------------
# 4. LA DECISION
# ------------------------------------------------------------------

def test_por_encima_en_9900():
    assert L.por_encima_en_9900(6_723_387) == 6_729_900
    assert L.por_encima_en_9900(6_729_900) == 6_739_900      # estrictamente por encima
    assert L.por_encima_en_9900(6_729_899.5) == 6_729_900
    assert L.por_encima_en_9900(0) == 9_900
    for basura in (None, "x", -1, float("nan"), float("inf")):
        assert L.por_encima_en_9900(basura) is None, basura


def test_decidir_la_puja_las_cuatro_reglas():
    precio = 2_640_000
    # Sin datos: lo de siempre.
    d = L.decidir_la_puja(None, precio=precio, maximo=2_669_900, minimo=2_666_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 2_669_900, L.REGLA_SIN_DATOS)
    # Sin rival: el minimo.
    d = L.decidir_la_puja(_est(0.3, 0.0, 1.05), precio=precio, maximo=2_749_900, minimo=2_666_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 2_666_000, L.REGLA_SIN_RIVAL), d
    # Rival por encima (Castrin): no se puja.
    d = L.decidir_la_puja(_est(0.97, 1.16, 1.5), precio=precio, maximo=2_669_900, minimo=2_666_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("NO_PUJAR", None, L.REGLA_RIVAL_POR_ENCIMA)
    assert d["rival_p50"] == int(round(1.16 * precio)) and "no se puja" in d["frase"], d
    # Rival por debajo (Fofana): por encima del p75, sin pasar del maximo.
    d = L.decidir_la_puja(_est(0.81, 1.0105, 1.1187), precio=6_010_000, maximo=7_309_900,
                          minimo=6_070_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 6_729_900, L.REGLA_P75), d
    # Con el p75 por encima del maximo: el maximo.
    d = L.decidir_la_puja(_est(0.82, 1.035, 1.1418), precio=910_000, maximo=969_900,
                          minimo=919_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 969_900, L.REGLA_MAXIMO), d
    # El p75 por debajo del minimo: el minimo.
    d = L.decidir_la_puja(_est(0.6, 1.0, 1.001), precio=1_000_000, maximo=1_060_000,
                          minimo=1_010_000)
    assert d["importe"] == 1_010_000 and d["regla"] == L.REGLA_P75, d
    # Basura en el maximo: no se puja; sin minimo, el maximo.
    assert L.decidir_la_puja(_est(0.9, 1.0, 1.1), precio=1, maximo=None)["accion"] == "NO_PUJAR"
    assert L.decidir_la_puja(_est(0.2, 0.0, 0.0), precio=1_000_000,
                             maximo=1_010_000)["importe"] == 1_010_000


def test_decidir_la_puja_siempre_entre_el_minimo_y_el_maximo():
    g = random.Random(23)
    for _ in range(2_000):
        precio = g.choice((150_000, 600_000, 999_999, 1_500_000, 2_640_000, 6_010_000))
        minimo = int(precio * g.uniform(0.95, 1.05))
        maximo = int(precio * g.uniform(0.9, 1.3))
        p_rival = g.random()
        p50 = g.choice((0.0, g.uniform(0.95, 1.6)))
        est = g.choice((None, _est(p_rival, p50, p50 + g.uniform(0, 0.5)), {"p50": "x"}, "x"))
        d = L.decidir_la_puja(est, precio=precio, maximo=maximo, minimo=minimo)
        if d["accion"] == "PUJAR":
            assert min(minimo, maximo) <= d["importe"] <= maximo, (est, d)
        else:
            assert d["importe"] is None and d["regla"] == L.REGLA_RIVAL_POR_ENCIMA, (est, d)
            assert d["rival_p50"] > maximo, d


# ------------------------------------------------------------------
# 5. ENCENDIDO EN `decidir`: LOS CASOS DE LA SEMANA
# ------------------------------------------------------------------

def _ficha(precio, sube, status="ok", puntos=60, partidos=14, posicion=2):
    return {"price": precio, "priceIncrement": sube, "status": status, "points": puntos,
            "playedHome": partidos // 2, "playedAway": partidos - partidos // 2,
            "position": posicion}


CASTRIN, GURIDI, FOFANA, DEL_MANAGER = 38072, 10158, 43272, 555


def _la_semana(**extra):
    fichas = {CASTRIN: _ficha(2_640_000, 150_000), GURIDI: _ficha(910_000, 30_000, posicion=3),
              FOFANA: _ficha(1_400_000, 60_000), DEL_MANAGER: _ficha(1_200_000, 40_000)}
    estado = dict(
        mercado={CASTRIN: 2_640_000, GURIDI: 910_000, FOFANA: 1_400_000, DEL_MANAGER: 1_200_000},
        fichas=fichas, nuestras_pujas={}, plantilla=set(range(500, 512)),
        ofertas_del_computer={}, en_venta=set(), maximo_de_puja=16_000_000,
        minutos_al_reset=600, horas_jornada=100.0, libro={}, cartera=True, saldo=5_000_000,
        de_managers=frozenset({DEL_MANAGER}))
    estado.update(extra)
    return estado


ESTIMACIONES = {
    CASTRIN: _est(0.97, 1.16, 1.50),         # Pollo 3.107.000, Luismi 3.025.000
    GURIDI: _est(0.20, 0.0, 0.0, 1.10),      # nadie mas pujo
    FOFANA: _est(0.80, 1.02, 1.05, 1.12),    # rival por debajo de lo que pagariamos
    DEL_MANAGER: _est(0.99, 2.0, 2.0),       # no es subasta: no se mira
}


def test_encendido_los_casos_de_la_semana():
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: None}):
        hoy = _pujas(R.decidir(**_la_semana()))
        # Sin el interruptor (cartera +12 % / +4 %): las cuatro.
        assert hoy == {CASTRIN: 2_749_900, GURIDI: 1_019_900, FOFANA: 1_459_900,
                       DEL_MANAGER: 1_212_000}, hoy
        segunda, traza = _segunda(ESTIMACIONES), {}
        acciones = R.decidir(**_la_semana(), segunda_puja=segunda, traza=traza)
        nuevas = _pujas(acciones)
        # Castrin: no se puja; Guridi: precio + 1 %; Fofana: por encima del
        # p75 (1.470.000) sin pasar de 1.459.900 -> el maximo; el del manager,
        # lo de siempre.
        assert CASTRIN not in nuevas, nuevas
        assert nuevas[GURIDI] == R.la_puja(910_000) == 919_000, nuevas
        assert nuevas[FOFANA] == 1_459_900 and nuevas[DEL_MANAGER] == 1_212_000, nuevas
        filas = {f["id"]: f for f in traza["mercado"]}
        assert filas[CASTRIN]["freno"] == "SEGUNDA_PUJA_POR_ENCIMA", filas[CASTRIN]
        assert filas[CASTRIN]["segunda"]["regla"] == L.REGLA_RIVAL_POR_ENCIMA
        assert filas[GURIDI]["segunda"]["regla"] == L.REGLA_SIN_RIVAL
        assert "segunda" not in filas[DEL_MANAGER], filas[DEL_MANAGER]
        decisiones = {d["player_id"]: d for d in segunda["decisiones"]}
        assert set(decisiones) == {CASTRIN, GURIDI, FOFANA}, decisiones
        assert decisiones[CASTRIN]["accion"] == "NO_PUJAR" and "no se puja" in decisiones[CASTRIN]["frase"]
        assert decisiones[CASTRIN]["maximo"] == 2_749_900
        resumen = R.el_resumen_de_la_segunda(segunda)
        assert resumen["no_pujadas"] == 1 and resumen["ahorro"] == 1_019_900 - 919_000, resumen
        # Con el p75 de Fofana mas abajo: justo por encima de el.
        mas_bajo = {**ESTIMACIONES, FOFANA: _est(0.8, 1.01, 1.02)}
        nuevas = _pujas(R.decidir(**_la_semana(), segunda_puja=_segunda(mas_bajo)))
        assert nuevas[FOFANA] == L.por_encima_en_9900(1.02 * 1_400_000) == 1_429_900, nuevas


def test_encendido_la_puja_mas_baja_cabe_donde_antes_no():
    """La puja nueva pasa los mismos topes: con 950.000 disponibles Guridi
    no cabia a 1.019.900 y a 919.000 si."""
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: None}):
        estado = _la_semana(maximo_de_puja=1_950_000, mercado={GURIDI: 910_000})
        assert _pujas(R.decidir(**estado)) == {}
        assert _pujas(R.decidir(**estado, segunda_puja=_segunda(ESTIMACIONES))) == {GURIDI: 919_000}


def test_encendido_nunca_mas_que_la_de_siempre_en_3000_estados():
    from src.analysis.test_la_ronda_no_pisa_el_cierre_v1 import un_estado
    g = random.Random(41)

    def _al_azar(pid, precio, ficha):
        return g.choice((None, _est(g.random(), g.choice((0.0, g.uniform(0.9, 1.5))),
                                    g.uniform(1.0, 1.8))))

    for primas in (None, "1"):
        with _Entorno(**{**LIMPIO, ENV_PRIMAS: primas}):
            for i in range(3_000):
                estado = un_estado(i)
                hoy = R.decidir(**estado)
                segunda = _segunda(_al_azar)
                nuevas = R.decidir(**estado, segunda_puja=segunda)
                assert _no_pujar(nuevas) == _no_pujar(hoy), i
                maximos = {d["player_id"]: d for d in segunda["decisiones"]}
                for pid, importe in _pujas(nuevas).items():
                    if pid in estado["de_managers"]:
                        # A los de un manager, lo que piden + 1 % (la puerta):
                        # no se mira la segunda puja.
                        assert importe == R.la_puja(estado["mercado"][pid]), (i, pid)
                        continue
                    d = maximos[pid]
                    assert d["accion"] == "PUJAR", (i, d)
                    assert importe <= d["maximo"], (i, pid, importe, d)
                    assert importe >= min(d["maximo"], R.la_puja(d["precio"])), (i, pid, d)
                for d in segunda["decisiones"]:
                    if d["accion"] != "PUJAR":
                        assert d["player_id"] not in _pujas(nuevas), (i, d)


def test_encendido_con_un_estimador_roto_puja_lo_de_siempre():
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: None}):
        hoy = R.decidir(**_la_semana())
        for roto in ({"estimar": lambda *a: 1 / 0}, {"estimar": "x"}, {}, "basura",
                     {"estimar": lambda *a: "basura"}, {"estimar": lambda *a: {"p50": None}}):
            assert R.decidir(**_la_semana(), segunda_puja=roto) == hoy, roto


# ------------------------------------------------------------------
# 6. `correr` ENCENDIDO
# ------------------------------------------------------------------

YO = 77
SUBE = 777_001              # del Computer, 1,5 M, +30.000
DE_LA_RONDA_C = 777_050     # de la ronda en la plantilla
AHORA = datetime(2026, 12, 16, 9, 10, tzinfo=timezone.utc)


def _foto(saldo=2_000_000):
    plantilla = [{"id": DE_LA_RONDA_C, "price": 3_000_000}] + \
        [{"id": 777_100 + n, "price": 1_000_000} for n in range(10)]
    catalogo = {str(p["id"]): _ficha(p["price"], 0) for p in plantilla}
    catalogo[str(SUBE)] = _ficha(1_500_000, 30_000)
    return {
        "league": {"user": {"id": YO}},
        "market": {"status": {"balance": saldo, "maximumBid": 20_000_000},
                   "sales": [{"player": {"id": SUBE}, "user": None, "price": 1_500_000},
                             {"player": {"id": DE_LA_RONDA_C}, "user": {"id": YO},
                              "price": 3_000_000}],
                   "offers": []},
        "my_team": plantilla,
        "catalog": {"data": {"players": catalogo}},
    }


class _Escritor:
    llamadas: list = []

    def _ok(self, *a, **k):
        type(self).llamadas.append(k)
        return {"sent": True, "success": True, "http_status": 200}

    accept_offer = list_player_for_sale = cancel_bid = place_bid = _ok


def _correr(carpeta, estimaciones=None):
    """`correr` con el reloj fijo (70 h a la jornada), un calendario vacio
    y, si se dan, las estimaciones de la segunda puja (sin leer libros)."""
    calendario = Path(carpeta) / "calendario.json"
    calendario.write_text(json.dumps({"matchdays": []}))
    cambios = [(R, "horas_a_la_jornada", lambda ahora, *a, **k: 70.0),
               (R, "_puede_escribir", lambda ahora: True), (R, "CALENDARIO", calendario)]
    if estimaciones is not None:
        cambios.append((R, "la_segunda_de_la_vuelta",
                        lambda ahora=None, subastas=None: {**_segunda(estimaciones),
                                                           "subastas": 123}))
    antes = [(m, n, getattr(m, n)) for m, n, _ in cambios]
    try:
        for m, n, v in cambios:
            setattr(m, n, v)
        ruta = Path(carpeta) / "la_ronda.json"
        if not ruta.exists():
            ruta.write_text(json.dumps({str(DE_LA_RONDA_C): 2_900_000}))
        _Escritor.llamadas = []
        return R.correr({"snapshot": _foto()}, 600, escritor_factory=_Escritor, ahora=AHORA,
                        libro_ruta=ruta)
    finally:
        for m, n, v in antes:
            setattr(m, n, v)


def test_correr_encendido_cuenta_lo_que_decide_y_no_escribe_lo_que_no_puja():
    claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1", ENV: "1"}
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        r = _correr(d, {SUBE: _est(0.95, 1.20, 1.30)})
        assert _pujas(r["acciones"]) == {}, r["acciones"]
        assert r["motivo"] == "SEGUNDA_PUJA_POR_ENCIMA", r["motivo"]
        s = r["la_puja_segun_la_segunda"]
        assert s["activa"] and s["subastas"] == 123 and s["no_pujadas"] == 1, s
        assert s["decisiones"][0]["regla"] == L.REGLA_RIVAL_POR_ENCIMA, s
        assert not any("amount" in k or "importe" in k for k in _Escritor.llamadas)
        json.dumps(r)                                   # la salida se puede apuntar
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        r = _correr(d, {SUBE: _est(0.1, 0.0, 0.0)})
        assert _pujas(r["acciones"]) == {SUBE: R.la_puja(1_500_000)}, r["acciones"]
        assert r["motivo"] == "EJECUTADA", r["motivo"]
        assert r["la_puja_segun_la_segunda"]["ahorro"] == 1_569_900 - 1_515_000
        assert json.loads((Path(d) / "la_ronda.json").read_text())[str(SUBE)] == 1_515_000
    # Sin datos (la estimacion None): la puja de siempre.
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        r = _correr(d, {})
        assert _pujas(r["acciones"]) == {SUBE: 1_569_900}, r["acciones"]


def test_la_segunda_de_la_vuelta_sin_fuga_de_futuro():
    muestra = _sintetica(n=40, dia0="2026-11-01", prima_rival=(1.01, 1.02), g=random.Random(5)) \
        + _sintetica(n=40, dia0="2026-12-20", prima_rival=(1.40, 1.50), g=random.Random(6))
    vuelta = R.la_segunda_de_la_vuelta(datetime(2026, 12, 20, 9, 0, tzinfo=timezone.utc),
                                       subastas=muestra)
    assert vuelta["subastas"] == 80 and vuelta["decisiones"] == []
    e = vuelta["estimar"](1, 2_000_000, _ficha(2_000_000, 100_000, puntos=70, posicion=3))
    # Sin pasarlas, las del disco, y solo la primera vez que se estima.
    leidas = []
    viejo = L.las_subastas_del_disco
    try:
        L.las_subastas_del_disco = lambda *a, **k: leidas.append(1) or list(muestra)
        perezosa = R.la_segunda_de_la_vuelta(datetime(2026, 12, 20, 9, 0, tzinfo=timezone.utc))
        assert leidas == [] and perezosa["subastas"] == 0
        a = perezosa["estimar"](1, 2_000_000, _ficha(2_000_000, 100_000, puntos=70, posicion=3))
        perezosa["estimar"](2, 2_000_000, _ficha(2_000_000, 100_000, puntos=70, posicion=3))
        assert leidas == [1] and perezosa["subastas"] == 80 and a == e, (leidas, a, e)
    finally:
        L.las_subastas_del_disco = viejo
    assert e is not None and e["hasta"] < "2026-12-20" and e["p90"] <= 1.02, e
    # Sin subastas, sin ficha o con basura: None, nunca lanza.
    vacia = R.la_segunda_de_la_vuelta(AHORA, subastas=[])
    assert vacia["subastas"] == 0 and vacia["estimar"](1, 1_000_000, {}) is None
    assert vuelta["estimar"](1, 1_000_000, None) is None          # sin ficha: no se sabe si sube
    assert vuelta["estimar"](1, 1_000_000, {"price": "x", "priceIncrement": "y"}) is None
    rota = R.la_segunda_de_la_vuelta("basura", subastas="basura")
    assert rota["estimar"](1, 1, {}) is None


def test_las_subastas_del_disco_sin_libros():
    """El lector del disco, con libros de mentira en una carpeta temporal
    (las rutas de los libros cambiadas para la prueba: la verja no lee la
    carpeta de estado)."""
    nombres = ("TABLON", "ESCAPARATE", "PRECIOS", "LIBRO_DE_LA_RONDA", "VALORACION")
    viejos = {n: getattr(L, n) for n in nombres}
    try:
        for n in nombres:
            setattr(L, n, Path("libros_de_mentira") / f"{n.lower()}.json")
        with tempfile.TemporaryDirectory() as d:
            assert L.las_subastas_del_disco(d) == []
            assert L.las_fuentes(d) == {"eventos": [], "escaparates": [], "precios": {},
                                        "libro_de_la_ronda": [], "valoracion": []}
            base = Path(d)
            (base / L.TABLON).parent.mkdir(parents=True)
            (base / L.TABLON).write_text(json.dumps([
                {"type": "market", "date": _epoch("2026-12-22"),
                 "content": [_venta(10, POLLO, 1_100_000)]}]))
            (base / L.ESCAPARATE).write_text(
                json.dumps(_escaparate("2026-12-21", (10, 1_000_000, 50, 10, 3))) + "\nbasura\n")
            (base / L.PRECIOS).write_text("no es json")
            s = L.las_subastas_del_disco(d)
            assert [(x["dia"], x["pid"], x["pujas"]) for x in s] == [
                ("2026-12-21", 10, [(POLLO, 1_100_000)])], s
            assert L.las_subastas_del_disco(d) == s          # recordadas
    finally:
        for n, v in viejos.items():
            setattr(L, n, v)
        L._CACHE.clear()


# ------------------------------------------------------------------
# 7. LAS DOS HERRAMIENTAS
# ------------------------------------------------------------------

def test_la_prueba_hacia_atras():
    from scripts import la_prueba_de_la_segunda_puja as P
    ventas = {
        ("2026-12-22", CASTRIN): [(POLLO, 3_107_000), (LUISMI, 3_025_000), (MANZA, 2_990_000)],
        ("2026-12-20", GURIDI): [(NOS, 1_019_900)],
        ("2026-12-09", FOFANA): [(NOS, 7_309_900), (POLLO, 6_717_000)],
        ("2026-12-07", 99): [(POLLO, 1_876_000)],             # la retiramos (Otorbi)
    }
    libro = {"bids": {
        "a": {"player_id": CASTRIN, "player_name": "Castrin", "amount": 2_669_900,
              "market_price": 2_640_000, "placed_at": "2026-12-22T06:21:21+00:00", "outcome": "LOST"},
        "b": {"player_id": 99, "player_name": "Otorbi", "amount": 1_879_000,
              "market_price": 1_860_000, "placed_at": "2026-12-07T09:00:00+00:00", "outcome": "LOST"},
        "c": {"player_id": 7, "player_name": "De un manager", "amount": 1, "market_price": 1,
              "placed_at": "2026-12-07T09:00:00+00:00", "outcome": "WON", "seller_user_id": 5},
    }}
    escaparate_de = {("2026-12-22", CASTRIN): 2_640_000, ("2026-12-20", GURIDI): 910_000,
                     ("2026-12-09", FOFANA): 6_010_000}
    filas = P.nuestras_pujas(libro, ventas, escaparate_de)
    por = {f["pid"]: f for f in filas}
    assert set(por) == {CASTRIN, GURIDI, FOFANA, 99}, por
    assert por[99]["retirada"] and not por[CASTRIN]["retirada"], por
    assert por[GURIDI]["ganada"] and por[GURIDI]["rival"] is None and por[GURIDI]["importe"] == 1_019_900
    assert por[FOFANA]["rival"] == 6_717_000 and not por[CASTRIN]["ganada"]
    por_subasta = {("2026-12-22", CASTRIN): {"sube": 150_000}, ("2026-12-20", GURIDI): {"sube": 30_000},
                   ("2026-12-09", FOFANA): {"sube": 50_000}}
    viejos = L.estimar
    fijas = {2_640_000: _est(0.97, 1.16, 1.50), 910_000: _est(0.2, 0.0, 0.0),
             6_010_000: _est(0.81, 1.0105, 1.1187), 1_860_000: None}
    try:
        L.estimar = lambda subastas, precio, **k: fijas.get(precio)
        P.repetir(filas, [], por_subasta)
    finally:
        L.estimar = viejos
    assert por[CASTRIN]["nueva"] is None and not por[CASTRIN]["ganada_nueva"]
    assert por[GURIDI]["nueva"] == 919_000 and por[GURIDI]["ganada_nueva"]
    assert por[FOFANA]["nueva"] == 6_729_900 and por[FOFANA]["ganada_nueva"]
    r = P.resumen(filas)
    assert (r["medibles"], r["retiradas"], r["ganadas"], r["ganadas_nueva"]) == (3, 1, 2, 2), r
    assert r["perdidas_ahorradas"] == 1 and r["credito_liberado"] == 2_669_900, r
    assert r["de_mas_hoy"] == (1_019_900 - 910_000) + (7_309_900 - 6_717_000), r
    assert r["de_mas_nueva"] == (919_000 - 910_000) + (6_729_900 - 6_717_000), r
    assert r["ganadas_dejadas"] == [], r


def test_la_puja_sugerida_de_un_fichaje():
    from scripts import la_segunda_puja as S
    muestra = _sintetica(n=60, prima_rival=(1.10, 1.20), g=random.Random(11))
    ficha = {"precio": 2_000_000, "sube": 100_000, "puntos": 70, "partidos": 14, "posicion": 3}
    s = S.la_sugerencia(muestra, ficha)
    d = s["decision"]
    assert d["accion"] == "PUJAR" and d["regla"] == L.REGLA_P75, d
    assert d["importe"] == L.por_encima_en_9900(int(round(s["estimacion"]["p75"] * 2_000_000))), d
    assert s["asegurarla"] >= d["importe"] and s["p_ganar_asegurada"] >= s["p_ganar"] >= 0.7, s
    # Con la orden por debajo del p50 rival: no llega.
    s = S.la_sugerencia(muestra, ficha, maximo=2_050_000)
    assert s["decision"]["accion"] == "NO_PUJAR", s
    # Sin datos: lo minimo de la ronda.
    s = S.la_sugerencia([], ficha)
    assert s["estimacion"] is None and s["decision"]["importe"] == R.la_puja(2_000_000), s
    # La ficha de los libros (de mentira, sin disco).
    fuentes = {"escaparates": [_escaparate("2026-12-21", (CASTRIN, 2_640_000, 67, 16, 2))],
               "precios": {}, "libro_de_la_ronda": [
                   {"dia": "2026-12-21", "mercado": [{"id": CASTRIN, "sube": 150_000,
                                                      "valor": 2_640_000}]}]}
    f = S.la_ficha(CASTRIN, fuentes)
    assert (f["precio"], f["sube"], f["puntos"], f["partidos"], f["posicion"]) == (
        2_640_000, 150_000, 67, 16, 2), f
    assert S.la_ficha(1, {})["precio"] is None


# ------------------------------------------------------------------
# 8. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    basuras = (None, "x", 1, [], {}, [None, "x", {"precio": "x"}, {"precio": 0}],
               [{"precio": 1_000_000, "sube": "x", "dia": None, "pujas": "x"}],
               [{"precio": 1_000_000, "sube": 1, "dia": "x", "pujas": [("a", "b"), None]}])
    for b in basuras:
        assert L.estimar(b, precio=1_000_000, sube=1) is None, b
        assert L.las_subastas(b, b) == [] or isinstance(L.las_subastas(b, b), list)
        assert L.las_ventas(b) == {} or isinstance(L.las_ventas(b), dict)
        assert L.p_ganar(b, 1, precio=1, sube=1) is None
        d = L.decidir_la_puja(b, precio=b, maximo=1_000_000, minimo=b)
        assert d["accion"] == "PUJAR" and d["importe"] == 1_000_000, (b, d)
    for x in (None, "x", float("nan"), -5, 10 ** 30):
        L.dia_de_mercado(x)
        L.el_reset(x)
        L.precio_antes_del_reset(x, x, x)
        L.precio_en(x, x, x)
        L.la_subida(x, x, x, precios=x)
        R.el_resumen_de_la_segunda(x)
    assert math.isfinite(L.SIGMA_PRECIO)
    claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1", ENV: "1"}
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        calendario = Path(d) / "calendario.json"
        calendario.write_text(json.dumps({"matchdays": []}))
        cambios = [(R, "horas_a_la_jornada", lambda ahora, *a, **k: 70.0),
                   (R, "_puede_escribir", lambda ahora: True), (R, "CALENDARIO", calendario),
                   (R, "la_segunda_de_la_vuelta",
                    lambda ahora=None, subastas=None: {"estimar": lambda *a: 1 / 0})]
        antes = [(m, n, getattr(m, n)) for m, n, _ in cambios]
        try:
            for m, n, v in cambios:
                setattr(m, n, v)
            for cycle in (None, {}, {"snapshot": "x"}, {"snapshot": {"market": "x"}},
                          {"snapshot": _foto()}):
                r = R.correr(cycle, 600, escritor_factory=_Escritor, ahora=AHORA,
                             libro_ruta=Path(d) / "la_ronda.json")
                assert isinstance(r, dict) and "motivo" in r, r
            # Con el estimador roto, la puja de siempre.
            assert not str(r["motivo"]).startswith("ERROR"), r["motivo"]
            assert _pujas(r["acciones"]) == {SUBE: 1_569_900}, r["acciones"]
        finally:
            for m, n, v in antes:
                setattr(m, n, v)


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
