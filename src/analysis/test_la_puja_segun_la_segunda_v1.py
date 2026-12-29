"""
LA PUJA SEGUN LA SEGUNDA (23/12/2026, V5, pieza A). Guardias de
`BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA` (`src/actions/la_ronda_de_la_manana.py`:
`la_segunda_de_la_vuelta`, `_la_segunda`, `decidir`, `correr`) y del
estimador `src/gestor/la_segunda_puja.py`.

QUE SE COMPRUEBA

    1. Nacen apagados (el interruptor y su sombra), se leen en un sitio
       con el patron de la casa, tienen frase en el tablon, estan en la
       verja y NO en el YAML.
    2. APAGADO = MAIN BYTE A BYTE: la huella de `decidir` en 3.000 estados
       de mentira es la de main (la de `test_la_ronda_no_pisa_el_cierre_v1`),
       con y sin las primas medidas, sin pasar nada y pasando None; y
       `correr` apagado no lee los libros ni le pasa nada a `decidir`.
       Encendido SIN DATOS (la estimacion None) las acciones son las de
       siempre en los 3.000. EN SOMBRA, con estimaciones al azar, las
       acciones y los frenos son los de main en los 3.000, y `correr` en
       sombra puja y dice lo mismo que apagado (solo apunta).
    3. El estimador, con subastas de mentira: las ventas del tablon (las
       reemisiones, las de un manager), las subastas del escaparate (solo
       los dias resueltos; la subida de cada fuente), los cuantiles con y
       sin rival, sin fuga de futuro, la caja de los rivales, y None sin
       saber si sube o con pocas parecidas.
    4. La decision: las cuatro reglas (no se puja solo si con el maximo
       se ganaria menos de 1 de cada 5: el p20 rival), con basura que
       desborda la puja de siempre y, en 2.000 casos al azar, el importe
       siempre entre el minimo y el maximo.
    5. Encendido en `decidir`, con casos de mentira: rival esperado por
       encima (no puja, freno y motivo), sin rival (precio + 1 % en
       9.900), rival por debajo (por encima del p75, sin pasar del
       maximo), los de un manager no se tocan, el que no cabe en el tope
       por viaje conserva su freno, el que no se puja con un maximo que
       un tope ya frenaba conserva ese freno (y no cuenta como no pujado
       ni ahorrado), las que no llegan por el hueco, y en 3.000 estados la
       puja nueva nunca pasa de la de siempre y lo que no es pujar no
       cambia.
    6. `correr` encendido: la salida lo cuenta (motivo
       SEGUNDA_PUJA_POR_ENCIMA, decisiones, ahorro) y no escribe lo que no
       se puja; `la_segunda_de_la_vuelta` estima solo con lo de antes del
       dia.
    7. Las dos herramientas: la prueba hacia atras (las retiradas no
       cuentan, el credito liberado, las ganadas que se dejan; solo lo que
       la ronda habria pujado, con su maximo; la semana de sombra contra
       el tablon) y la puja sugerida de un fichaje.
    8. Con basura no lanza.

    V6 (26/12/2026, pieza B):
    9. LA GUARDIA DEL 9.900: lo que propone la regla termina siempre en
       9.900, nunca baja de lo que pide (el precio) ni del minimo y nunca
       pasa del maximo; si no cabe ninguna, la de siempre (SIN_9900). Con
       bordes uno a uno y un barrido alrededor de cada 9.900.
   10. La semana de sombra solo cuenta los candidatos con freno PUJA (y lo
       que deja la ronda en el estado, igual) y escribe el criterio de
       encendido: 0 ganadas dejadas; si la rama que BAJA la puja no se ha
       dado, lo dice.
   11. La prueba hacia atras con el calendario de CADA dia (el que se
       sabia en cada vuelta), no el de hoy.
   12. El libro de la ronda apunta la vuelta (hora y ciclo) en que cambia
       la segunda de un candidato, y la semana de sombra la cuenta; sin la
       segunda, las mismas lineas que antes.
   13. Revision de la V6: las lineas de la V5 (sin `segunda_cambia`) con la
       puja rebajada se leen como las de la V6 sin el de bajar la puja (no
       son ganadas dejadas del no pujar); y la sombra puede quitarse del
       YAML sin poner roja esta guardia.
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
ENV_SOMBRA = "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_EN_SOMBRA"
ENV_BAJA = "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_BAJA_LA_PUJA"
ENV_PRIMAS = "BORDALAS_LAS_PRIMAS_MEDIDAS"

# Los de la ronda que cambian lo que hace `decidir` o `correr`: cada prueba
# los pone o los quita ella (doctrina 104: la verja corre con los de
# produccion encendidos).
LIMPIO = {ENV: None, ENV_SOMBRA: None, ENV_BAJA: None, ENV_PRIMAS: None,
          R.ENV_NO_PISA_EL_CIERRE: None,
          R.ENV_CUALQUIER_SUBIDA: None, R.ENV_LIBRO_DE_LA_RONDA: None,
          R.ENV_PUERTA: None, R.ENV_SOLO_LO_QUE_PAGA: None, "BORDALAS_LA_HUCHA": None,
          "BORDALAS_LA_CAJA_VE_LA_ORDEN": None, "BORDALAS_EL_CIERRE_DEJA_EL_COLCHON": None,
          "BORDALAS_LA_FASE_DE_LA_J23": None,
          # CONSERVAR SE RESPETA (V5; V6 lo quita aqui): con el puesto la ronda
          # lee la orden de verdad y saca de su salida y de su colchon a los
          # conservados de su libro; esta guardia mide la puja: se quita.
          "BORDALAS_CONSERVAR_SE_RESPETA": None}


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


def _segunda(estimaciones, sombra=False, baja=True):
    """Lo que `correr` le pasa a `decidir`, con estimaciones fijas por
    jugador (o una funcion). `baja`: con el interruptor de bajar la puja
    (`ENV_BAJA`; `correr` lo pone segun el entorno). Las pruebas de la
    regla entera lo dan puesto; sin el, solo queda no pujar."""
    if callable(estimaciones):
        return {"estimar": estimaciones, "decisiones": [], "subastas": 0, "sombra": sombra,
                "baja_la_puja": baja}
    return {"estimar": lambda pid, precio, ficha: estimaciones.get(pid),
            "decisiones": [], "subastas": 0, "sombra": sombra, "baja_la_puja": baja}


def _est(p_rival, p50, p75, p90=None, p20=None):
    """Una estimacion de mentira; `p20` (el cuantil de no pujar) en 0 si
    no se da: entonces nunca se deja de pujar."""
    return {"p_rival": p_rival, "se_espera_rival": p_rival >= L.UMBRAL_DE_RIVAL,
            "p20": p20 if p20 is not None else 0.0,
            "p50": p50, "p75": p75, "p90": p90 if p90 is not None else p75,
            "n_rivales": 1.0, "n": 50, "n_efectivo": 30.0}


def _los_del_yaml():
    """Los interruptores que nombra el YAML, por su nombre entero (uno no
    se confunde con el que lo lleva dentro: la sombra)."""
    import re

    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    return set(re.findall(r"BORDALAS_[A-Z0-9_]+", yaml))


# ------------------------------------------------------------------
# 1. UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml():
    assert R.ENV_SEGUNDA == ENV and R.ENV_SEGUNDA_EN_SOMBRA == ENV_SOMBRA
    assert R.ENV_SEGUNDA_BAJA == ENV_BAJA
    for nombre, lector in ((ENV, R.la_puja_segun_la_segunda_activa),
                           (ENV_SOMBRA, R.la_puja_segun_la_segunda_en_sombra),
                           (ENV_BAJA, R.la_puja_segun_la_segunda_baja_la_puja)):
        with _Entorno(**{ENV: None, ENV_SOMBRA: None, ENV_BAJA: None}):
            assert lector() is False, nombre
        for v in ("", "0", "no", "false", "off", "2", "sí"):
            with _Entorno(**{nombre: v}):
                assert lector() is False, (nombre, v)
        for v in ("1", "true", "si", "yes", " TRUE ", "Si"):
            with _Entorno(**{nombre: v}):
                assert lector() is True, (nombre, v)
    # Uno no enciende el otro.
    with _Entorno(**{ENV: "1", ENV_SOMBRA: None}):
        assert R.la_puja_segun_la_segunda_en_sombra() is False
    with _Entorno(**{ENV: None, ENV_SOMBRA: "1"}):
        assert R.la_puja_segun_la_segunda_activa() is False
    with _Entorno(**{ENV: "1", ENV_SOMBRA: "1", ENV_BAJA: None}):
        assert R.la_puja_segun_la_segunda_baja_la_puja() is False
    with _Entorno(**{ENV: None, ENV_SOMBRA: None, ENV_BAJA: "1"}):
        assert not R.la_puja_segun_la_segunda_activa()
        assert not R.la_puja_segun_la_segunda_en_sombra()
    from src.telemetry.el_tablon import QUE_HACE
    frase = QUE_HACE.get(ENV) or ""
    assert len(frase) > 40, frase
    assert "Por jugador nunca puja mas que hoy" in frase, frase
    assert "pueden caber jugadores que hoy frenan los topes" in frase, frase
    assert "Sin datos, la puja de siempre" in frase and "Guridi" not in frase, frase
    sombra = QUE_HACE.get(ENV_SOMBRA) or ""
    assert len(sombra) > 40 and "no cambia ninguna puja" in sombra, sombra
    # Sin el de bajar la puja, la frase no promete pujar menos.
    assert "aparte" in frase and "p75" not in frase, frase
    baja = QUE_HACE.get(ENV_BAJA) or ""
    assert len(baja) > 40 and "por debajo de 1 M" in baja and "Sola no hace nada" in baja, baja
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
    assert cuando_se_lee(ruta).get(ENV_SOMBRA) == "AL_LLAMARSE", cuando_se_lee(ruta)
    assert cuando_se_lee(ruta).get(ENV_BAJA) == "AL_LLAMARSE", cuando_se_lee(ruta)
    assert ENV in inventario() and ENV_SOMBRA in inventario() and ENV_BAJA in inventario()
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_la_puja_segun_la_segunda_v1"' in verja
    yaml = _los_del_yaml()
    assert ENV not in yaml, "nace apagado: no va en el YAML"
    # La sombra se encendio el 26/12 (cola de encendidos 4d) y su linea esta
    # en el YAML, pero esta guardia NO exige que siga (revision de la V6,
    # 26/12/2026): su marcha atras es «quitar esta linea», y exigirla aqui
    # pondria roja la verja de produccion (va antes de V10, del cierre y del
    # once, sin `continue-on-error`) justo cuando se quita. Que la sombra
    # este encendida sin su paso 0 lo vigila `test_el_paso_0_no_se_olvida_v1`.
    # La puja de verdad y la de bajar la puja siguen apagadas (estas dos).
    assert ENV_BAJA not in yaml, "el de bajar la puja nace apagado: no va en el YAML"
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


def test_en_sombra_la_huella_de_main():
    """EN SOMBRA (`ENV_SEGUNDA_EN_SOMBRA`): con estimaciones al azar,
    `decidir` decide y apunta, pero las acciones y la traza (sin la
    `segunda` de cada fila) dan la huella de main en los 3.000 estados.
    Y decide de verdad: hay pujas que la regla no habria puesto."""
    from src.analysis.test_la_ronda_no_pisa_el_cierre_v1 import HUELLA_DE_MAIN, la_huella
    vistas = {"no_pujar_puestas": 0, "decisiones": 0, "apuntadas": 0}

    def _en_sombra(**k):
        g = random.Random(json.dumps(sorted(map(str, k["mercado"].items()))))

        def _al_azar(pid, precio, ficha):
            p50 = g.choice((0.0, g.uniform(0.9, 1.5)))
            return g.choice((None, _est(g.random(), p50, g.uniform(1.0, 1.8),
                                        p20=g.choice((0.0, g.uniform(0.9, 1.4))))))

        sombra = _segunda(_al_azar, sombra=True)
        acciones = R.decidir(**k, segunda_puja=sombra)
        vistas["decisiones"] += len(sombra["decisiones"])
        vistas["no_pujar_puestas"] += sum(1 for d in sombra["decisiones"]
                                          if d["accion"] != "PUJAR" and d["final"] == "PUJA")
        assert all(d["final"] for d in sombra["decisiones"]), sombra["decisiones"]
        traza = k.get("traza")
        if isinstance(traza, dict):
            for fila in traza.get("mercado") or []:
                vistas["apuntadas"] += "segunda" in fila
                fila.pop("segunda", None)
        return acciones

    for primas, huella in HUELLA_DE_MAIN.items():
        with _Entorno(**{**LIMPIO, ENV_PRIMAS: primas}):
            assert la_huella(_en_sombra) == huella, primas
    assert vistas["decisiones"] > 100 and vistas["no_pujar_puestas"] > 10, vistas
    assert vistas["apuntadas"] > 50, vistas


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


def test_correr_en_sombra_puja_y_dice_lo_de_siempre():
    """`correr` en sombra: las mismas acciones, el mismo motivo y lo mismo
    escrito que apagado; la salida cuenta lo que la regla habria hecho
    (`sombra`) y el libro de la ronda apunta la `segunda` del candidato.
    Con las dos puestas, manda el interruptor."""
    claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1",
              R.ENV_LIBRO_DE_LA_RONDA: "1"}
    no_pujar = {SUBE: _est(0.95, 1.20, 1.30, p20=1.10)}
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        apagado = _correr(d)
        escrito = json.loads((Path(d) / "la_ronda.json").read_text())
    with _Entorno(**{**claves, ENV_SOMBRA: "1"}), tempfile.TemporaryDirectory() as d:
        r = _correr(d, no_pujar)
        assert r["acciones"] == apagado["acciones"] and r["motivo"] == apagado["motivo"], r
        assert _pujas(r["acciones"]) == {SUBE: 1_569_900}, r["acciones"]
        assert json.loads((Path(d) / "la_ronda.json").read_text()) == escrito
        s = r["la_puja_segun_la_segunda"]
        assert s["sombra"] and not s["activa"] and s["subastas"] == 123, s
        assert s["no_pujadas"] == 1 and s["ahorro"] == 0, s
        assert s["decisiones"][0]["final"] == "PUJA", s
        assert s["decisiones"][0]["regla"] == L.REGLA_RIVAL_POR_ENCIMA, s
        lineas = (Path(d) / "libro_de_la_ronda.jsonl").read_text().splitlines()
        fila = {m["id"]: m for m in json.loads(lineas[-1])["mercado"]}[SUBE]
        assert fila["freno"] == "PUJA" and fila["puja"] == 1_569_900, fila
        assert fila["segunda"]["accion"] == "NO_PUJAR", fila
        assert fila["segunda"]["rival_p20"] == int(round(1.10 * 1_500_000)), fila
        json.dumps(r)
    # Mas baja en sombra (con el de bajar la puja): se puja lo de siempre y
    # el ahorro es el que habria.
    with _Entorno(**{**claves, ENV_SOMBRA: "1", ENV_BAJA: "1"}), \
            tempfile.TemporaryDirectory() as d:
        r = _correr(d, {SUBE: _est(0.1, 0.0, 0.0)})
        assert _pujas(r["acciones"]) == {SUBE: 1_569_900}, r["acciones"]
        s = r["la_puja_segun_la_segunda"]
        assert s["no_pujadas"] == 0 and s["ahorro"] == 1_569_900 - 1_519_900, s
        assert (s["cuentan"], s["mas_bajas"], s["nuevas_que_caben"]) == (1, 1, 0), s
    # Sin el de bajar la puja, la sombra mide lo que haria el interruptor
    # tal como esta: el maximo (lo que proponia, en `propuesta`).
    with _Entorno(**{**claves, ENV_SOMBRA: "1"}), tempfile.TemporaryDirectory() as d:
        r = _correr(d, {SUBE: _est(0.1, 0.0, 0.0)})
        assert _pujas(r["acciones"]) == {SUBE: 1_569_900}, r["acciones"]
        s = r["la_puja_segun_la_segunda"]
        assert s["ahorro"] == 0 and s["mas_bajas"] == 0, s
        d0 = s["decisiones"][0]
        assert d0["importe"] == 1_569_900 and d0["propuesta"] == 1_519_900, d0
        assert d0["regla"] == L.REGLA_SIN_RIVAL and "Sin bajar la puja" in d0["frase"], d0
        lineas = (Path(d) / "libro_de_la_ronda.jsonl").read_text().splitlines()
        fila = {m["id"]: m for m in json.loads(lineas[-1])["mercado"]}[SUBE]
        assert fila["segunda"]["propuesta"] == 1_519_900, fila
        assert fila["de_siempre"] is True and fila["con_la_regla"] == 1_569_900, fila
    # Con las dos, manda el interruptor (no se puja).
    with _Entorno(**{**claves, ENV: "1", ENV_SOMBRA: "1"}), tempfile.TemporaryDirectory() as d:
        r = _correr(d, no_pujar)
        assert _pujas(r["acciones"]) == {} and r["motivo"] == R.FRENO_SEGUNDA, r
        assert r["la_puja_segun_la_segunda"]["activa"], r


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
    # Sin rival: el minimo, en 9.900 (la guardia del 9.900: 2.666.000 no
    # termina en 9.900; la primera que no baja de el, 2.669.900).
    d = L.decidir_la_puja(_est(0.3, 0.0, 1.05), precio=precio, maximo=2_749_900, minimo=2_666_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 2_669_900, L.REGLA_SIN_RIVAL), d
    # Rival por encima (Castrin, p20 por encima del maximo: con el se
    # ganaria menos de 1 de cada 5): no se puja.
    d = L.decidir_la_puja(_est(0.97, 1.16, 1.5, p20=1.06), precio=precio, maximo=2_669_900,
                          minimo=2_666_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("NO_PUJAR", None, L.REGLA_RIVAL_POR_ENCIMA)
    assert d["rival_p50"] == int(round(1.16 * precio)) and "no se puja" in d["frase"], d
    assert d["rival_p20"] == int(round(1.06 * precio)) >= 2_669_900, d
    # El p20 justo en el maximo: un empate es perder, no se puja.
    d = L.decidir_la_puja(_est(0.97, 1.16, 1.5, p20=1.0), precio=2_669_900, maximo=2_669_900)
    assert d["accion"] == "NO_PUJAR", d
    # El p50 por encima pero el p20 por debajo (Cabrera, Javi Rodriguez: se
    # gana casi a cara o cruz): se puja el maximo, no se tira.
    d = L.decidir_la_puja(_est(0.75, 1.0064, 1.0378, p20=0.0), precio=2_360_000,
                          maximo=2_389_900, minimo=2_389_900)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 2_389_900, L.REGLA_MAXIMO), d
    # Sin p20 (una estimacion de antes): sin datos, lo de siempre.
    sin_p20 = {k: v for k, v in _est(0.97, 1.16, 1.5, p20=1.06).items() if k != "p20"}
    d = L.decidir_la_puja(sin_p20, precio=precio, maximo=2_669_900, minimo=2_666_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 2_669_900, L.REGLA_SIN_DATOS), d
    # Basura que desborda (p50 = p75 = 1e303): lo de siempre, no NO_PUJAR.
    d = L.decidir_la_puja(_est(0.9, 1e303, 1e303, p20=1e303), precio=precio, maximo=2_669_900,
                          minimo=2_666_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 2_669_900, L.REGLA_SIN_DATOS), d
    # Rival por debajo (Fofana): por encima del p75, sin pasar del maximo.
    d = L.decidir_la_puja(_est(0.81, 1.0105, 1.1187), precio=6_010_000, maximo=7_309_900,
                          minimo=6_070_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 6_729_900, L.REGLA_P75), d
    # Con el p75 por encima del maximo: el maximo.
    d = L.decidir_la_puja(_est(0.82, 1.035, 1.1418), precio=910_000, maximo=969_900,
                          minimo=919_000)
    assert (d["accion"], d["importe"], d["regla"]) == ("PUJAR", 969_900, L.REGLA_MAXIMO), d
    # El p75 por debajo del minimo: el minimo, en 9.900 (1.010.000 ->
    # 1.019.900, sin pasar del maximo).
    d = L.decidir_la_puja(_est(0.6, 1.0, 1.001), precio=1_000_000, maximo=1_060_000,
                          minimo=1_010_000)
    assert d["importe"] == 1_019_900 and d["regla"] == L.REGLA_P75, d
    # Basura en el maximo: no se puja; sin minimo, el maximo (1.010.000: no
    # cabe una en 9.900 entre el minimo, que es el maximo, y el maximo).
    assert L.decidir_la_puja(_est(0.9, 1.0, 1.1), precio=1, maximo=None)["accion"] == "NO_PUJAR"
    d = L.decidir_la_puja(_est(0.2, 0.0, 0.0), precio=1_000_000, maximo=1_010_000)
    assert (d["importe"], d["regla"]) == (1_010_000, L.REGLA_SIN_9900), d


def _hay_9900_entre(desde, hasta):
    """Si hay un importe terminado en 9.900 en [desde, hasta] (a mano)."""
    primera = (desde // 10_000) * 10_000 + 9_900
    if primera < desde:
        primera += 10_000
    return primera <= hasta


def test_decidir_la_puja_siempre_entre_el_minimo_y_el_maximo():
    """En 2.000 casos al azar: la puja nunca pasa del maximo ni baja del
    minimo ni de lo que pide (por defecto el precio); la que propone la
    regla, en 9.900; SIN_9900 solo si no cabe ninguna en 9.900; no se puja
    solo si el p20 rival llega a lo mas que se pujaria (o el maximo no
    llega a lo que pide)."""
    g = random.Random(23)
    vistas = {}
    for _ in range(2_000):
        precio = g.choice((150_000, 600_000, 999_999, 1_500_000, 2_640_000, 6_010_000))
        minimo = int(precio * g.uniform(0.95, 1.05))
        maximo = int(precio * g.uniform(0.9, 1.3))
        p_rival = g.random()
        p50 = g.choice((0.0, g.uniform(0.95, 1.6)))
        p20 = g.choice((0.0, p50 * g.uniform(0.8, 1.0)))
        est = g.choice((None, _est(p_rival, p50, p50 + g.uniform(0, 0.5), p20=p20),
                        {"p50": "x"}, "x"))
        d = L.decidir_la_puja(est, precio=precio, maximo=maximo, minimo=minimo)
        vistas[d["regla"]] = vistas.get(d["regla"], 0) + 1
        suelo = max(min(minimo, maximo), precio)
        if d["accion"] == "PUJAR":
            assert min(minimo, maximo) <= d["importe"] <= maximo, (est, d)
            assert d["importe"] >= precio, (est, d)
            if d["regla"] in L.REGLAS_EN_9900:
                assert d["importe"] % 10_000 == 9_900, (est, d)
                assert d["techo"] == L.hasta_en_9900(maximo) and d["importe"] <= d["techo"], d
            elif d["regla"] == L.REGLA_SIN_9900:
                assert d["importe"] == maximo and not _hay_9900_entre(suelo, maximo), (est, d)
            else:
                assert d["regla"] == L.REGLA_SIN_DATOS and d["importe"] == maximo, (est, d)
        elif d["regla"] == L.REGLA_SIN_DATOS:
            # El maximo no llega a lo que pide (el precio): no se puja.
            assert d["importe"] is None and maximo < precio, (est, d)
        else:
            assert d["importe"] is None and d["regla"] == L.REGLA_RIVAL_POR_ENCIMA, (est, d)
            assert d["rival_p20"] >= (d["techo"] or maximo), d
            assert d["rival_p50"] >= d["rival_p20"], d
    # El azar pasa por todas las reglas (que la prueba no se quede en una).
    for regla in (L.REGLA_SIN_DATOS, L.REGLA_SIN_RIVAL, L.REGLA_P75, L.REGLA_MAXIMO,
                  L.REGLA_SIN_9900, L.REGLA_RIVAL_POR_ENCIMA):
        assert vistas.get(regla, 0) > 0, vistas


def test_la_guardia_del_9900_con_bordes():
    """LA GUARDIA DEL 9.900 (26/12/2026, V6): la puja que propone la regla
    termina siempre en 9.900, nunca baja de lo que pide ni del minimo y
    nunca pasa del maximo; si no cabe ninguna, la de siempre (SIN_9900).
    Los bordes, uno a uno."""
    sin, con = _est(0.2, 0.0, 0.0), _est(0.9, 1.0, 5.0)        # sin rival / p75 altisimo
    # Los dos redondeos.
    assert L.desde_en_9900(1_009_900) == 1_009_900 and L.desde_en_9900(1_009_901) == 1_019_900
    assert L.desde_en_9900(1_000_000) == 1_009_900 and L.desde_en_9900(0) == 9_900
    assert L.hasta_en_9900(1_009_900) == 1_009_900 and L.hasta_en_9900(1_009_899) == 999_900
    assert L.hasta_en_9900(3_000_000) == 2_999_900 and L.hasta_en_9900(9_900) == 9_900
    assert L.hasta_en_9900(9_899) is None
    for basura in (None, "x", -1, float("nan"), float("inf")):
        assert L.desde_en_9900(basura) is None and L.hasta_en_9900(basura) is None, basura

    def _d(est, **k):
        k.setdefault("precio", 1_000_000)
        return L.decidir_la_puja(est, **k)

    # El maximo del tope por viaje (3.000.000): 2.999.900, no 3.000.000.
    d = _d(con, precio=2_970_000, maximo=3_000_000, minimo=2_999_900)
    assert (d["importe"], d["regla"], d["techo"]) == (2_999_900, L.REGLA_MAXIMO, 2_999_900), d
    # El maximo ya en 9.900: el mismo.
    d = _d(con, maximo=1_019_900, minimo=1_009_900)
    assert (d["importe"], d["regla"]) == (1_019_900, L.REGLA_MAXIMO), d
    # Un euro por debajo de un 9.900: el de debajo.
    d = _d(con, maximo=1_019_899, minimo=1_009_900)
    assert (d["importe"], d["regla"]) == (1_009_900, L.REGLA_MAXIMO), d
    # Sin rival con el minimo justo en 9.900; y un euro por encima: el siguiente.
    assert _d(sin, maximo=1_059_900, minimo=1_009_900)["importe"] == 1_009_900
    assert _d(sin, maximo=1_059_900, minimo=1_009_901)["importe"] == 1_019_900
    # Lo que pide manda sobre un minimo mas bajo (nunca por debajo del precio).
    d = _d(sin, maximo=1_059_900, minimo=900_000)
    assert (d["importe"], d["pide"]) == (1_009_900, 1_000_000), d
    d = _d(sin, maximo=1_059_900, minimo=900_000, pide=1_010_000)
    assert d["importe"] == 1_019_900, d
    # Justo cabe una: suelo y techo coinciden.
    d = _d(con, maximo=1_009_900, minimo=1_009_900)
    assert (d["importe"], d["techo"]) == (1_009_900, 1_009_900), d
    assert _d(sin, maximo=1_009_900, minimo=1_009_900)["importe"] == 1_009_900
    # No cabe ninguna (500.000 a menos de 64 h: maximo y minimo 505.000; o
    # el 9.900 de debajo del maximo baja de lo que pide): la de siempre.
    for k in (dict(precio=500_000, maximo=505_000, minimo=505_000),
              dict(maximo=1_009_899, minimo=1_000_000),
              dict(maximo=1_015_000, minimo=1_015_000),
              dict(maximo=1_015_000, minimo=900_000, pide=1_010_000)):
        for est in (sin, con):
            d = _d(est, **k)
            assert (d["accion"], d["importe"], d["regla"], d["techo"]) == (
                "PUJAR", k["maximo"], L.REGLA_SIN_9900, None), (k, d)
    # Sin hueco en 9.900 pero el p20 rival llega al maximo: no se puja.
    d = _d(_est(0.95, 1.2, 1.3, p20=1.1), precio=500_000, maximo=505_000, minimo=505_000)
    assert (d["accion"], d["regla"]) == ("NO_PUJAR", L.REGLA_RIVAL_POR_ENCIMA), d
    # El no pujar se mide contra el techo en 9.900: con el maximo en 3.000.000
    # y el p20 rival en 2.999.950 (entre el techo y el maximo), con 2.999.900
    # se ganaria menos de 1 de cada 5: no se puja. Con el p20 un euro por
    # debajo del techo, se puja el techo.
    d = _d(_est(0.95, 1.2, 1.3, p20=2_999_950 / 2_970_000), precio=2_970_000,
           maximo=3_000_000, minimo=2_999_900)
    assert (d["accion"], d["regla"]) == ("NO_PUJAR", L.REGLA_RIVAL_POR_ENCIMA), d
    d = _d(_est(0.95, 1.2, 1.3, p20=2_999_899 / 2_970_000), precio=2_970_000,
           maximo=3_000_000, minimo=2_999_900)
    assert (d["accion"], d["importe"]) == ("PUJAR", 2_999_900), d
    # El p75 justo por debajo del techo: el techo por P75; justo en el techo:
    # su 9.900 de encima pasa del techo, el techo por HASTA_EL_MAXIMO.
    d = _d(_est(0.9, 1.0, 1_049_899 / 1_000_000), maximo=1_049_900, minimo=1_009_900)
    assert (d["importe"], d["regla"]) == (1_049_900, L.REGLA_P75), d
    d = _d(_est(0.9, 1.0, 1_049_900 / 1_000_000), maximo=1_049_900, minimo=1_009_900)
    assert (d["importe"], d["regla"]) == (1_049_900, L.REGLA_MAXIMO), d
    # El maximo por debajo de lo que pide: no se puja (ni con datos ni sin).
    for est in (None, sin, con):
        d = _d(est, maximo=999_999, minimo=990_000)
        assert (d["accion"], d["importe"], d["regla"]) == ("NO_PUJAR", None,
                                                           L.REGLA_SIN_DATOS), (est, d)
        assert "no llega a lo que pide" in d["frase"], d
    # Barrido de bordes: todo maximo y suelo alrededor de los 9.900, con y
    # sin rival y con el p75 a varias alturas.
    for pide in (999_000, 999_900, 1_000_000, 1_000_100, 1_009_899, 1_009_900, 1_009_901):
        for maximo in range(pide - 100, pide + 30_001, 4_950):
            for minimo in (None, pide - 1, pide, pide + 9_900, maximo):
                for est in (sin, con, _est(0.9, 1.0, 1.0), _est(0.9, 1.0, 1.02),
                            _est(0.9, 1.0, 1.02, p20=1.01)):
                    d = L.decidir_la_puja(est, precio=1_000_000, maximo=maximo,
                                          minimo=minimo, pide=pide)
                    if d["accion"] != "PUJAR":
                        continue
                    i = d["importe"]
                    assert i <= maximo and i >= pide, (pide, maximo, minimo, est, d)
                    assert i >= min(minimo if minimo and minimo > 0 else maximo, maximo), d
                    if d["regla"] in L.REGLAS_EN_9900:
                        assert i % 10_000 == 9_900, (pide, maximo, minimo, est, d)
                    else:
                        assert d["regla"] == L.REGLA_SIN_9900 and i == maximo, d
                        suelo = max(pide, min(minimo if minimo and minimo > 0 else maximo,
                                              maximo))
                        assert not _hay_9900_entre(suelo, maximo), (pide, maximo, minimo, d)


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
    CASTRIN: _est(0.97, 1.16, 1.50, p20=1.10),   # Pollo 3.107.000, Luismi 3.025.000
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
        # Castrin: no se puja; Guridi (sin rival): precio + 1 % en 9.900;
        # Fofana: por encima del p75 (1.470.000) sin pasar de 1.459.900 ->
        # el maximo; el del manager, lo de siempre.
        assert CASTRIN not in nuevas, nuevas
        assert nuevas[GURIDI] == R.en_9900(R.la_puja(910_000)) == 919_900, nuevas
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
        assert {p: d["final"] for p, d in decisiones.items()} == {
            CASTRIN: R.FRENO_SEGUNDA, GURIDI: "PUJA", FOFANA: "PUJA"}, decisiones
        resumen = R.el_resumen_de_la_segunda(segunda)
        assert resumen["no_pujadas"] == 1 and resumen["ahorro"] == 1_019_900 - 919_900, resumen
        assert resumen["activa"] and not resumen["sombra"], resumen
        # Con el p75 de Fofana mas abajo: justo por encima de el.
        mas_bajo = {**ESTIMACIONES, FOFANA: _est(0.8, 1.01, 1.02)}
        nuevas = _pujas(R.decidir(**_la_semana(), segunda_puja=_segunda(mas_bajo)))
        assert nuevas[FOFANA] == L.por_encima_en_9900(1.02 * 1_400_000) == 1_429_900, nuevas


def test_encendido_la_puja_mas_baja_cabe_donde_antes_no():
    """La puja nueva pasa los mismos topes: con 950.000 disponibles Guridi
    no cabia a 1.019.900 y a 919.900 si."""
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: None}):
        estado = _la_semana(maximo_de_puja=1_950_000, mercado={GURIDI: 910_000})
        assert _pujas(R.decidir(**estado)) == {}
        assert _pujas(R.decidir(**estado, segunda_puja=_segunda(ESTIMACIONES))) == {GURIDI: 919_900}


def test_encendido_el_que_no_cabe_en_el_tope_por_viaje_conserva_su_freno():
    """Uno de mas de 3 M (la_puja por encima de `TOPE_POR_VIAJE`): la ronda
    nunca lo puja; encendida ni se le mira la segunda y el freno sigue
    siendo TOPE_POR_VIAJE (no SEGUNDA_PUJA_POR_ENCIMA, ni cuenta como no
    pujado)."""
    caro = 777
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: None}):
        estado = _la_semana(mercado={caro: 3_110_000},
                            fichas={caro: _ficha(3_110_000, 150_000)})
        t_hoy, t_nueva = {}, {}
        assert _pujas(R.decidir(**estado, traza=t_hoy)) == {}
        segunda = _segunda({caro: _est(0.99, 1.3, 1.4, p20=1.2)})
        assert _pujas(R.decidir(**estado, segunda_puja=segunda, traza=t_nueva)) == {}
        assert t_hoy["mercado"][0]["freno"] == "TOPE_POR_VIAJE", t_hoy
        assert t_nueva["mercado"][0]["freno"] == "TOPE_POR_VIAJE", t_nueva
        assert "segunda" not in t_nueva["mercado"][0] and segunda["decisiones"] == [], segunda
        assert R.el_resumen_de_la_segunda(segunda)["no_pujadas"] == 0


def test_encendido_un_tope_que_ya_frenaba_conserva_su_freno_y_no_cuenta():
    """Con `maximo_de_puja` de 900.000 (disponible negativo) main no puja a
    nadie (DISPONIBLE). Encendida tampoco, y el freno es el mismo: el que
    no se puja no cuenta como no pujado (su maximo no cabia) y lo que no se
    pone no cuenta como ahorrado; el motivo de `correr` seria el de
    siempre."""
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: None}):
        estado = _la_semana(maximo_de_puja=900_000,
                            mercado={GURIDI: 910_000, CASTRIN: 2_640_000})
        t_hoy, t_nueva = {}, {}
        assert R.decidir(**estado, traza=t_hoy) == []
        segunda = _segunda(ESTIMACIONES)
        assert R.decidir(**estado, segunda_puja=segunda, traza=t_nueva) == []
        frenos = {f["id"]: f["freno"] for f in t_nueva["mercado"]}
        assert frenos == {f["id"]: f["freno"] for f in t_hoy["mercado"]} == {
            GURIDI: "DISPONIBLE", CASTRIN: "DISPONIBLE"}, (frenos, t_hoy)
        finales = {d["player_id"]: (d["accion"], d["final"]) for d in segunda["decisiones"]}
        assert finales == {CASTRIN: ("NO_PUJAR", "DISPONIBLE"),
                           GURIDI: ("PUJAR", "DISPONIBLE")}, finales
        resumen = R.el_resumen_de_la_segunda(segunda)
        assert resumen["no_pujadas"] == 0 and resumen["ahorro"] == 0, resumen
        # Y con la hucha corta (1 M libre, la de siempre era 2.749.900): el
        # freno de la hucha, no el de la segunda.
        hucha = {"activa": True, "maximo_para_gastar": 20_000_000, "libre": 1_000_000}
        estado = _la_semana(mercado={CASTRIN: 2_640_000})
        segunda, traza = _segunda(ESTIMACIONES), {}
        assert R.decidir(**estado, hucha=hucha, segunda_puja=segunda, traza=traza) == []
        assert traza["mercado"][0]["freno"] == "HUCHA", traza
        assert segunda["decisiones"][0]["final"] == "HUCHA", segunda
        assert R.el_resumen_de_la_segunda(segunda)["no_pujadas"] == 0


def test_encendido_las_que_no_llegan_por_el_hueco():
    """Con hueco para uno (19 en plantilla, cartera), el segundo no llega a
    los topes: su decision queda con final HUECO y no cuenta. Y si el
    primero no se puja, el hueco es para el segundo."""
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: None}):
        estado = _la_semana(plantilla=set(range(500, 519)),
                            mercado={CASTRIN: 2_640_000, FOFANA: 1_400_000})
        assert _pujas(R.decidir(**estado)) == {CASTRIN: 2_749_900}
        pujan = {CASTRIN: _est(0.6, 1.0, 1.01), FOFANA: _est(0.6, 1.0, 1.01)}
        segunda = _segunda(pujan)
        assert set(_pujas(R.decidir(**estado, segunda_puja=segunda))) == {CASTRIN}
        finales = {d["player_id"]: d["final"] for d in segunda["decisiones"]}
        assert finales == {CASTRIN: "PUJA", FOFANA: "HUECO"}, finales
        segunda = _segunda({**pujan, CASTRIN: ESTIMACIONES[CASTRIN]})
        assert set(_pujas(R.decidir(**estado, segunda_puja=segunda))) == {FOFANA}
        finales = {d["player_id"]: d["final"] for d in segunda["decisiones"]}
        assert finales == {CASTRIN: R.FRENO_SEGUNDA, FOFANA: "PUJA"}, finales


def test_encendido_nunca_mas_que_la_de_siempre_en_3000_estados():
    from src.analysis.test_la_ronda_no_pisa_el_cierre_v1 import un_estado
    g = random.Random(41)

    def _al_azar(pid, precio, ficha):
        return g.choice((None, _est(g.random(), g.choice((0.0, g.uniform(0.9, 1.5))),
                                    g.uniform(1.0, 1.8),
                                    p20=g.choice((0.0, g.uniform(0.9, 1.4))))))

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
                    assert d["accion"] == "PUJAR" and d["final"] == "PUJA", (i, d)
                    assert importe <= d["maximo"], (i, pid, importe, d)
                    assert importe >= min(d["maximo"], R.la_puja(d["precio"])), (i, pid, d)
                for d in segunda["decisiones"]:
                    assert d["final"], (i, d)
                    assert d["maximo"] <= R.TOPE_POR_VIAJE, (i, d)
                    if d["accion"] != "PUJAR":
                        assert d["player_id"] not in _pujas(nuevas), (i, d)


def test_encendido_con_un_estimador_roto_puja_lo_de_siempre():
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: None}):
        hoy = R.decidir(**_la_semana())
        desborda = {"p_rival": 0.9, "se_espera_rival": True, "p20": 1e303, "p50": 1e303,
                    "p75": 1e303}
        for roto in ({"estimar": lambda *a: 1 / 0}, {"estimar": "x"}, {}, "basura",
                     {"estimar": lambda *a: "basura"}, {"estimar": lambda *a: {"p50": None}},
                     {"estimar": lambda *a: desborda}):
            traza = {}
            assert R.decidir(**_la_semana(), segunda_puja=roto, traza=traza) == hoy, roto
            assert all(f["freno"] != R.FRENO_SEGUNDA for f in traza["mercado"]), traza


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
                        lambda ahora=None, subastas=None, sombra=False: {
                            **_segunda(estimaciones, sombra=sombra), "subastas": 123}))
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
        r = _correr(d, {SUBE: _est(0.95, 1.20, 1.30, p20=1.10)})
        assert _pujas(r["acciones"]) == {}, r["acciones"]
        assert r["motivo"] == "SEGUNDA_PUJA_POR_ENCIMA", r["motivo"]
        s = r["la_puja_segun_la_segunda"]
        assert s["activa"] and s["subastas"] == 123 and s["no_pujadas"] == 1, s
        assert s["decisiones"][0]["regla"] == L.REGLA_RIVAL_POR_ENCIMA, s
        assert not any("amount" in k or "importe" in k for k in _Escritor.llamadas)
        json.dumps(r)                                   # la salida se puede apuntar
    with _Entorno(**{**claves, ENV_BAJA: "1"}), tempfile.TemporaryDirectory() as d:
        r = _correr(d, {SUBE: _est(0.1, 0.0, 0.0)})
        assert _pujas(r["acciones"]) == {SUBE: R.en_9900(R.la_puja(1_500_000))}, r["acciones"]
        assert r["motivo"] == "EJECUTADA", r["motivo"]
        assert r["la_puja_segun_la_segunda"]["ahorro"] == 1_569_900 - 1_519_900
        assert json.loads((Path(d) / "la_ronda.json").read_text())[str(SUBE)] == 1_519_900
    # Sin el de bajar la puja: solo no pujar; si puja, lo de siempre.
    with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
        r = _correr(d, {SUBE: _est(0.1, 0.0, 0.0)})
        assert _pujas(r["acciones"]) == {SUBE: 1_569_900}, r["acciones"]
        s = r["la_puja_segun_la_segunda"]
        assert s["ahorro"] == 0 and s["decisiones"][0]["propuesta"] == 1_519_900, s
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
    fijas = {2_640_000: _est(0.97, 1.16, 1.50, p20=1.06), 910_000: _est(0.2, 0.0, 0.0),
             6_010_000: _est(0.81, 1.0105, 1.1187), 1_860_000: None}
    try:
        L.estimar = lambda subastas, precio, **k: fijas.get(precio)
        P.repetir(filas, [], por_subasta)
    finally:
        L.estimar = viejos
    assert por[CASTRIN]["nueva"] is None and not por[CASTRIN]["ganada_nueva"]
    assert por[GURIDI]["nueva"] == 919_900 and por[GURIDI]["ganada_nueva"]
    assert por[FOFANA]["nueva"] == 6_729_900 and por[FOFANA]["ganada_nueva"]
    r = P.resumen(filas)
    assert (r["medibles"], r["retiradas"], r["ganadas"], r["ganadas_nueva"]) == (3, 1, 2, 2), r
    assert r["perdidas_ahorradas"] == 1 and r["credito_liberado"] == 2_669_900, r
    assert r["de_mas_hoy"] == (1_019_900 - 910_000) + (7_309_900 - 6_717_000), r
    assert r["de_mas_nueva"] == (919_900 - 910_000) + (6_729_900 - 6_717_000), r
    assert r["ganadas_dejadas"] == [], r


def _calendario_de_mentira():
    """Una jornada el viernes 25/12 a las 21:00 de Madrid y la siguiente
    el viernes 01/01."""
    return {"matches": [{"matchday": 18, "kickoff": "2026-12-25T21:00:00+01:00"},
                        {"matchday": 18, "kickoff": "2026-12-26T18:00:00+01:00"},
                        {"matchday": 19, "kickoff": "2027-01-01T21:00:00+01:00"}]}


def test_la_prueba_hacia_atras_solo_lo_que_pujaria_la_ronda():
    """La tabla de la ronda: solo las pujas que la ronda habria hecho (sube
    la subida minima, juega, cabe en el tope por viaje, ese dia compra),
    con SU maximo (la prima de la cartera con LAS PRIMAS MEDIDAS a 64 h o
    mas; si no, precio + 1 %), y la ronda de siempre frente a la regla. Las
    retiradas cuentan: la mejor rival se sabe igual."""
    from scripts import la_prueba_de_la_segunda_puja as P
    cal = _calendario_de_mentira()
    # El 21/12 (07:15) faltan ~110 h: prima. El 23/12, ~62 h: precio + 1 %.
    # El 24/12, ~38 h a las 07:15 y en todo el dia: la ronda no compra.
    assert P.las_horas_de_la_ronda("2026-12-21", cal) > 64
    assert 40 <= P.las_horas_de_la_ronda("2026-12-23", cal) < 64
    assert P.las_horas_de_la_ronda("2026-12-24", cal) is None
    assert P.las_horas_de_la_ronda("2026-12-21", {}) is None
    with _Entorno(**{ENV_PRIMAS: None}):
        # Con las primas de produccion aunque fuera esten quitadas.
        assert P.el_maximo_de_la_ronda(910_000, 30_000, 110.0) == 969_900
        assert P.el_maximo_de_la_ronda(2_640_000, 150_000, 110.0) == 2_669_900
        assert P.el_maximo_de_la_ronda(2_640_000, 150_000, 62.0) == R.la_puja(2_640_000)
        assert P.el_maximo_de_la_ronda(2_970_000, 180_000, 110.0) == 3_000_000   # Rudiger
        assert os.environ.get(ENV_PRIMAS) is None
    base = {"venta": True, "retirada": False, "ganada": False, "rival": None,
            "importe": 9_999_999}

    def _f(pid, dia, precio, **k):
        return {**base, "pid": pid, "dia": dia, "nombre": str(pid), "base": precio,
                "precio": precio, **k}

    filas = [
        _f(1, "2026-12-21", 2_640_000, rival=3_107_000),               # Castrin
        _f(2, "2026-12-21", 910_000, ganada=True),                       # Guridi
        _f(3, "2026-12-21", 6_010_000, ganada=True, rival=6_717_000),  # Fofana: tope
        _f(4, "2026-12-21", 3_190_000, ganada=True),                     # no sube
        _f(5, "2026-12-21", 1_500_000, rival=1_510_000),               # subida corta
        _f(6, "2026-12-21", 1_500_000, rival=1_510_000),               # no juega
        _f(7, "2026-12-23", 1_860_000, retirada=True, rival=1_876_000),  # a 62 h, retirada
        _f(8, "2026-12-24", 1_000_000, rival=1_100_000),               # cerca de la jornada
        _f(9, "2026-12-21", 1_000_000),                                  # sin subida
    ]
    por_subasta = {
        ("2026-12-21", 1): {"sube": 150_000, "ppp": 4.2, "partidos": 16},
        ("2026-12-21", 2): {"sube": 30_000, "ppp": 5.0, "partidos": 10},
        ("2026-12-21", 3): {"sube": 60_000, "ppp": 5.0, "partidos": 10},
        ("2026-12-21", 4): {"sube": -30_000, "ppp": 5.0, "partidos": 10},
        ("2026-12-21", 5): {"sube": 10_000, "ppp": 5.0, "partidos": 10},
        ("2026-12-21", 6): {"sube": 60_000, "ppp": 2.0, "partidos": 10},
        ("2026-12-23", 7): {"sube": 30_000, "ppp": 4.0, "partidos": 12},
        ("2026-12-24", 8): {"sube": 30_000, "ppp": 4.0, "partidos": 12},
    }
    ronda, fuera = P.las_de_la_ronda(filas, por_subasta, None, cal)
    assert fuera == {"TOPE_POR_VIAJE": 1, "NO_SUBE": 1, "SUBIDA_MINIMA": 1, "NO_JUEGA": 1,
                     "CERCA_DE_LA_JORNADA": 1, "SIN_SUBIDA": 1}, fuera
    por = {f["pid"]: f for f in ronda}
    assert set(por) == {1, 2, 7}, por
    assert (por[1]["maximo"], por[2]["maximo"], por[7]["maximo"]) == (
        2_669_900, 969_900, R.la_puja(1_860_000)), por
    assert all("maximo" not in f for f in filas)              # copias: las de todas, intactas
    fijas = {2_640_000: _est(0.97, 1.16, 1.5, p20=1.06), 910_000: _est(0.82, 1.035, 1.14),
             1_860_000: _est(0.74, 1.006, 1.038)}
    viejos = L.estimar
    try:
        L.estimar = lambda subastas, precio, **k: fijas.get(precio)
        P.repetir(ronda, [], por_subasta)
    finally:
        L.estimar = viejos
    assert por[1]["nueva"] is None and not por[1]["ganada_maximo"]
    assert por[2]["nueva"] == 969_900 and por[2]["ganada_maximo"] and por[2]["ganada_nueva"]
    assert por[7]["nueva"] == 1_879_000 and por[7]["ganada_nueva"]
    r = P.resumen(ronda, "maximo")
    assert (r["medibles"], r["ganadas"], r["ganadas_nueva"]) == (3, 2, 2), r
    assert r["perdidas_ahorradas"] == 1 and r["credito_liberado"] == 2_669_900, r
    assert r["de_mas_hoy"] == r["de_mas_nueva"] == (969_900 - 910_000) + (1_879_000 - 1_876_000)
    assert r["ganadas_dejadas"] == [], r


def test_la_semana_de_sombra_contra_el_tablon():
    """`--sombra`: lo que el libro de la ronda apunto de cada candidato
    (`segunda`), con el tablon del reset: no pujadas perdidas igual o
    ganadas, mas bajas que ganan igual o se pierden, y la calibracion.
    Las lineas son de la V5 (sin `segunda_cambia`, la puja rebajada en
    `importe`): se leen tal cual con `baja_la_puja=True` (la rama que baja;
    sin el, como la V6: `test_las_lineas_de_la_v5_se_leen_como_la_v6`)."""
    from scripts import la_prueba_de_la_segunda_puja as P

    def _fila(pid, accion, maximo, importe, r20, r50, r75, freno="PUJA"):
        return {"id": pid, "freno": freno, "puja": maximo,
                "segunda": {"accion": accion, "regla": "X", "maximo": maximo,
                            "importe": importe, "rival_p20": r20, "rival_p50": r50,
                            "rival_p75": r75}}

    libro = [
        {"dia": "2026-12-28", "mercado": [
            _fila(1, "NO_PUJAR", 2_669_900, None, 2_800_000, 3_050_000, 3_900_000),
            _fila(2, "NO_PUJAR", 1_679_900, None, 1_700_000, 1_900_000, 2_700_000),
            _fila(3, "PUJAR", 1_019_900, 919_900, 0, 0, 0),
            _fila(4, "PUJAR", 1_569_900, 1_529_900, 0, 1_510_000, 1_520_000),
            {"id": 5, "freno": "NO_SUBE"}]},
        # La ultima linea del dia manda; un dia sin resolver no cuenta.
        {"dia": "2026-12-28", "mercado": [
            _fila(1, "NO_PUJAR", 2_669_900, None, 2_800_000, 3_050_000, 3_900_000)]},
        {"dia": "2026-12-29", "mercado": [
            _fila(6, "NO_PUJAR", 1_000_000, None, 1_100_000, 1_200_000, 1_300_000)]},
        "basura",
    ]
    eventos = [{"type": "market", "date": _epoch("2026-12-29"), "content": [
        _venta(1, POLLO, 3_107_000, (NOS, 2_669_900)),
        _venta(2, NOS, 1_679_900, (LUISMI, 1_650_000)),
        _venta(4, LUISMI, 1_540_000, (NOS, 1_569_900))]}]
    filas = P.la_sombra(libro, eventos, baja_la_puja=True)
    por = {f["pid"]: f for f in filas}
    assert set(por) == {1, 2, 3, 4, 6}, por
    assert por[1]["rival"] == 3_107_000 and not por[1]["ganada"] and por[1]["resuelta"]
    assert por[3]["rival"] == 0 and por[6]["resuelta"] is False and por[6]["rival"] is None
    r = P.el_resumen_de_la_sombra(filas)
    assert (r["apuntadas"], r["resueltas"], r["no_pujar"]) == (5, 4, 2), r
    assert r["no_pujar_perdidas_igual"] == 1 and r["credito_liberado"] == 2_669_900, r
    assert [x["pid"] for x in r["no_pujar_dejadas"]] == [2], r
    assert (r["mas_bajas"], r["mas_bajas_ganan"], r["ahorro"]) == (2, 1, 100_000), r
    assert [x["pid"] for x in r["mas_bajas_pierden"]] == [4], r
    assert r["calibradas"] == 4 and (r["bajo_p20"], r["bajo_p50"], r["bajo_p75"]) == (
        0.5, 0.5, 0.75), r
    assert P.la_sombra(None, None) == [] and P.la_sombra(["x", {"mercado": "x"}], "x") == []


def test_la_sombra_solo_cuenta_el_freno_puja_y_escribe_el_criterio():
    """V6 (1): la semana de sombra solo cuenta los candidatos con freno PUJA
    (la ronda los pujo); los de otro freno se dicen aparte y no cuentan.
    De las vueltas del dia manda la que pujo. Y escribe el criterio de
    encendido: 0 ganadas dejadas; si la rama que BAJA la puja no se ha dado,
    lo dice. Lineas con la puja rebajada en `importe` (el 3 y el 4): con
    `baja_la_puja=True`, como se apuntan con el de bajar la puja."""
    from scripts import la_prueba_de_la_segunda_puja as P

    def _fila(pid, accion, maximo, importe, freno="PUJA", r20=0, r50=0, r75=0):
        return {"id": pid, "freno": freno, "puja": maximo if freno == "PUJA" else None,
                "segunda": {"accion": accion, "regla": "X", "maximo": maximo,
                            "importe": importe, "rival_p20": r20, "rival_p50": r50,
                            "rival_p75": r75}}

    libro = [
        {"dia": "2026-12-28", "at": "2026-12-28T07:15:00+01:00", "mercado": [
            # 1: la ronda lo pujo en esta vuelta (la regla no pujaba).
            _fila(1, "NO_PUJAR", 2_669_900, None, r20=2_800_000, r50=3_050_000,
                  r75=3_900_000),
            # 2: lo freno el tope por viaje: con la regla o sin ella, no se pujaba.
            _fila(2, "NO_PUJAR", 3_000_000, None, freno="TOPE_POR_VIAJE"),
            # 3: lo freno la hucha, y la regla pujaba mas bajo.
            _fila(3, "PUJAR", 1_569_900, 1_519_900, freno="HUCHA")]},
        # La vuelta siguiente el 1 ya tiene puja viva (otro freno): manda la
        # vuelta en que se pujo.
        {"dia": "2026-12-28", "at": "2026-12-28T08:15:00+01:00", "mercado": [
            _fila(1, "PUJAR", 2_669_900, 2_669_900, freno="YA_PUJADA")]},
    ]
    eventos = [{"type": "market", "date": _epoch("2026-12-29"), "content": [
        _venta(1, POLLO, 3_107_000, (NOS, 2_669_900)),
        _venta(2, POLLO, 3_100_000),
        _venta(3, NOS, 1_569_900, (LUISMI, 1_520_000))]}]
    filas = P.la_sombra(libro, eventos, baja_la_puja=True)
    por = {f["pid"]: f for f in filas}
    assert por[1]["freno"] == "PUJA" and por[1]["accion"] == "NO_PUJAR", por[1]
    assert por[1]["at"] == "2026-12-28T07:15:00+01:00", por[1]
    r = P.el_resumen_de_la_sombra(filas)
    assert (r["apuntadas"], r["resueltas"], r["cuentan"]) == (3, 3, 1), r
    assert r["fuera_por_freno"] == {"TOPE_POR_VIAJE": 1}, r
    # Sin el filtro, el 3 (ganado con 1.569.900 y perdido con 1.519.900 frente
    # a 1.520.000) seria una ganada dejada: no cuenta, la hucha lo frenaba.
    assert (r["no_pujar"], r["no_pujar_perdidas_igual"], r["mas_bajas"]) == (1, 1, 0), r
    assert r["ganadas_dejadas"] == [] and r["mas_bajas_pierden"] == [], r
    # Pero el 3 es de LOS QUE SOLO CABEN CON LA REGLA: la hucha frenaba la
    # de siempre (1.569.900) y la regla pujaba menos (1.519.900). Se cruza
    # con el tablon (con 1.519.900 frente a 1.520.000 no se gana) y el
    # criterio avisa y no lo da por bueno.
    assert [x["pid"] for x in r["nuevas"]] == [3] and r["nuevas_ganadas"] == [], r
    c = r["criterio"]
    assert not c["cumple"] and c["veredicto"] not in ("ENCENDER", "ENCENDER_SOLO_NO_PUJAR"), c
    assert c["nuevas_que_caben"] == 1, c
    assert any("solo caben con la regla no se mide (1 candidato)" in a for a in c["avisos"]), c
    # Con muestra de sobra, el 3 es lo unico que impide encender: sin el,
    # ENCENDER_SOLO_NO_PUJAR (la rama que baja no se ha dado).
    mas = [{"dia": "2026-12-27", "at": f"2026-12-27T{7 + k:02d}:15:00+01:00", "mercado": [
        _fila(100 + k, "NO_PUJAR" if k < 3 else "PUJAR", 1_009_900,
              None if k < 3 else 1_009_900)]} for k in range(10)]
    ventas = [_venta(100 + k, POLLO, 1_200_000, (NOS, 1_009_900)) if k < 3
              else _venta(100 + k, NOS, 1_009_900) for k in range(10)]
    eventos_mas = [{"type": "market", "date": _epoch("2026-12-28"), "content": ventas},
                   *eventos]
    r = P.el_resumen_de_la_sombra(P.la_sombra(mas + libro, eventos_mas, baja_la_puja=True))
    assert r["cuentan"] == 11 and r["ganadas_dejadas"] == [] and len(r["nuevas"]) == 1, r
    c = r["criterio"]
    assert c["veredicto"] == "ENCENDER_SIN_PROBAR" and not c["cumple"], c
    assert "solo caben con la regla" in c["frase"], c
    sin_el_3 = [dict(x, mercado=[m for m in x["mercado"] if m["id"] != 3]) for x in mas + libro]
    c = P.el_resumen_de_la_sombra(
        P.la_sombra(sin_el_3, eventos_mas, baja_la_puja=True))["criterio"]
    assert c["veredicto"] == "ENCENDER_SOLO_NO_PUJAR" and c["cumple"], c
    assert not c["baja_la_puja"], c
    # Con una ganada dejada que si cuenta: no se enciende.
    libro.append({"dia": "2026-12-28", "at": "2026-12-28T09:15:00+01:00", "mercado": [
        _fila(4, "PUJAR", 1_679_900, 1_609_900)]})
    eventos[0]["content"].append(_venta(4, NOS, 1_679_900, (LUISMI, 1_650_000)))
    r = P.el_resumen_de_la_sombra(P.la_sombra(libro, eventos, baja_la_puja=True))
    assert r["cuentan"] == 2 and [x["pid"] for x in r["ganadas_dejadas"]] == [4], r
    assert r["criterio"]["veredicto"] == "NO_ENCENDER" and not r["criterio"]["cumple"], r
    assert "NO SE ENCIENDE" in r["criterio"]["frase"], r
    # `--desde`: solo desde ese dia de mercado.
    assert P.la_sombra(libro, eventos, desde="2026-12-29") == []
    assert len(P.la_sombra(libro, eventos, desde="2026-12-28")) == 4
    # Lo que imprime: el criterio y el veredicto, y los que no cuentan.
    import contextlib
    import io
    texto = io.StringIO()
    with contextlib.redirect_stdout(texto):
        P._imprimir_la_sombra(r)
    texto = texto.getvalue()
    assert "EL CRITERIO DE ENCENDIDO" in texto and "VEREDICTO: NO_ENCENDER" in texto, texto
    assert "No cuentan" in texto and "TOPE_POR_VIAJE" in texto, texto
    assert "n = 2" in texto and "SOLO CABEN CON LA REGLA 1" in texto, texto


def test_las_lineas_de_la_v5_se_leen_como_la_v6():
    """Revision de la V6 (26/12/2026): desde el 26/12 la sombra de la V5
    apunta en `segunda.importe` lo que propone la regla, que puede ser menos
    que el maximo; la V6, sin el de bajar la puja, apunta el maximo y lo
    rebajado en `propuesta`. Leida tal cual, una fila de la V5 en que el
    rival gana por menos que la de siempre era una «mas baja que se pierde»
    (ganada dejada: NO_ENCENDER), cuando el interruptor tal como se
    encenderia habria pujado el maximo y ganado. Las lineas sin
    `segunda_cambia` (la V5) se leen como la V6; con `baja_la_puja=True`, tal
    cual. Las de la V6 (con `segunda_cambia`), siempre tal cual."""
    from scripts import la_prueba_de_la_segunda_puja as P

    seg_v5 = {"accion": "PUJAR", "regla": "SIN_RIVAL", "maximo": 349_900,
              "importe": 339_900, "rival_p20": 0, "rival_p50": 0, "rival_p75": 0}
    v5 = [{"dia": "2026-12-28", "at": "2026-12-28T07:50:00+01:00", "mercado": [
        {"id": 41605, "freno": "PUJA", "puja": 349_900, "segunda": seg_v5}]}]
    v6 = [{"dia": "2026-12-28", "at": "2026-12-28T07:50:00+01:00", "ciclo": None,
           "segunda_cambia": [41605], "mercado": [
               {"id": 41605, "freno": "PUJA", "puja": 349_900, "de_siempre": True,
                "con_la_regla": 349_900,
                "segunda": {**seg_v5, "importe": 349_900, "propuesta": 339_900}}]}]
    # El reset del 29/12: la ronda pujo 349.900 y gano; el rival, 345.000.
    eventos = [{"type": "market", "date": _epoch("2026-12-29"), "content": [
        _venta(41605, NOS, 349_900, (POLLO, 345_000))]}]
    # La fila de la V5, leida como la V6: el maximo, y lo rebajado en propuesta.
    filas = P.la_sombra(v5, eventos)
    assert len(filas) == 1 and (filas[0]["importe"], filas[0]["propuesta"]) == (
        349_900, 339_900), filas
    r = P.el_resumen_de_la_sombra(filas)
    assert (r["cuentan"], r["mas_bajas"], r["ganadas_dejadas"]) == (1, 0, []), r
    assert r["criterio"]["veredicto"] == "SIN_MEDIDA_SUFICIENTE", r["criterio"]
    # La misma vuelta escrita por la V6: lo mismo.
    r6 = P.el_resumen_de_la_sombra(P.la_sombra(v6, eventos))
    assert (r6["cuentan"], r6["mas_bajas"], r6["ganadas_dejadas"]) == (1, 0, []), r6
    assert r6["criterio"]["veredicto"] == "SIN_MEDIDA_SUFICIENTE", r6["criterio"]
    assert P.el_resumen_de_la_sombra(P.la_sombra(v6, eventos, baja_la_puja=True))[
        "ganadas_dejadas"] == [], "las lineas de la V6, siempre tal cual"
    # Con `baja_la_puja=True`, la de la V5 tal cual (la rama que baja): con
    # 339.900 frente a 345.000 se pierde una que la de siempre ganaba.
    rb = P.el_resumen_de_la_sombra(P.la_sombra(v5, eventos, baja_la_puja=True))
    assert (rb["mas_bajas"], [x["pid"] for x in rb["ganadas_dejadas"]]) == (1, [41605]), rb
    assert rb["criterio"]["veredicto"] == "NO_ENCENDER", rb["criterio"]
    # Una linea de la V6 con el de bajar la puja puesto (rebajada, sin
    # propuesta): se lee tal cual, aunque no traiga la otra pasada.
    v6_baja = [{**v6[0], "mercado": [
        {"id": 41605, "freno": "PUJA", "puja": 349_900, "segunda": seg_v5}]}]
    rbaja = P.el_resumen_de_la_sombra(P.la_sombra(v6_baja, eventos))
    assert [x["pid"] for x in rbaja["ganadas_dejadas"]] == [41605], rbaja
    # Lo que no es pujar menos no cambia: NO_PUJAR y el maximo, tal cual.
    otras = [{"dia": "2026-12-28", "mercado": [
        {"id": 1, "freno": "PUJA", "puja": 1_009_900,
         "segunda": {"accion": "NO_PUJAR", "maximo": 1_009_900, "importe": None}},
        {"id": 2, "freno": "PUJA", "puja": 1_009_900,
         "segunda": {"accion": "PUJAR", "maximo": 1_009_900, "importe": 1_009_900}}]}]
    por = {f["pid"]: f for f in P.la_sombra(otras, [])}
    assert (por[1]["importe"], por[1]["propuesta"]) == (None, None), por
    assert (por[2]["importe"], por[2]["propuesta"]) == (1_009_900, None), por


def test_el_criterio_de_encendido():
    """V6 (1), revisado: el veredicto puro de la semana de sombra. Pide
    muestra (al menos `MINIMO_QUE_CUENTAN` medidas y `MINIMO_POR_RAMA`
    casos de NO pujar), no se da por bueno con candidatos que solo caben
    con la regla, y sin la rama que BAJA medida solo enciende el no pujar
    (ENCENDER_SOLO_NO_PUJAR: la puja segun la segunda sin el de bajar)."""
    n, rama = L.MINIMO_QUE_CUENTAN, L.MINIMO_POR_RAMA
    assert n >= 10 and rama >= 3, (n, rama)
    c = L.el_criterio_de_encendido(0, 0, 0, 0)
    assert c["veredicto"] == "SIN_MEDIDA" and not c["cumple"] and len(c["avisos"]) == 2, c
    c = L.el_criterio_de_encendido(12, [{"pid": 1}], 3, 3)
    assert c["veredicto"] == "NO_ENCENDER" and not c["cumple"], c
    assert "1 ganada de 12" in c["frase"] and c["avisos"] == [], c
    # Todo probado: los dos interruptores.
    c = L.el_criterio_de_encendido(12, 0, 3, 3)
    assert c["veredicto"] == "ENCENDER" and c["cumple"] and c["baja_la_puja"], c
    assert c["avisos"] == [], c
    # MUESTRA MINIMA: con 1 o 2 medidas (y 0 dejadas) no se enciende, y la
    # frase dice la n.
    for medidas, bajas, no in ((1, 0, 1), (2, 1, 1), (n - 1, 3, 3)):
        c = L.el_criterio_de_encendido(medidas, 0, bajas, no)
        assert c["veredicto"] == "SIN_MEDIDA_SUFICIENTE" and not c["cumple"], c
        assert f"n = {medidas}" in c["frase"] and c["medidas"] == medidas, c
    # Una dejada manda aunque la muestra sea corta.
    c = L.el_criterio_de_encendido(2, 1, 0, 1)
    assert c["veredicto"] == "NO_ENCENDER", c
    # La rama de NO pujar con menos de `MINIMO_POR_RAMA`: sin probar (no cumple).
    c = L.el_criterio_de_encendido(12, 0, 3, rama - 1)
    assert c["veredicto"] == "ENCENDER_SIN_PROBAR" and not c["cumple"], c
    assert "NO pujar" in c["frase"] and "NO la prueba" in c["frase"], c
    # LA RAMA QUE BAJA sin medir (con las primas medidas, lo normal): solo
    # el no pujar. Cumple para la puja segun la segunda, no para bajar.
    for bajas in (0, rama - 1):
        c = L.el_criterio_de_encendido(12, 0, bajas, 3)
        assert c["veredicto"] == "ENCENDER_SOLO_NO_PUJAR" and c["cumple"], c
        assert not c["baja_la_puja"] and "BAJA" in " ".join(c["avisos"]), c
        assert "_BAJA_LA_PUJA" in c["frase"], c
    # LAS QUE SOLO CABEN CON LA REGLA: con alguna, el aviso y nunca ENCENDER
    # (ni el no pujar solo).
    for bajas, no in ((3, 3), (0, 3), (3, 0)):
        c = L.el_criterio_de_encendido(12, 0, bajas, no, 2)
        assert c["veredicto"] == "ENCENDER_SIN_PROBAR" and not c["cumple"], c
        assert "solo caben con la regla no se mide (2 candidatos)" in c["frase"], c
        assert c["nuevas_que_caben"] == 2, c
    c = L.el_criterio_de_encendido(12, 0, 3, 3, [{"pid": 9}])
    assert c["veredicto"] == "ENCENDER_SIN_PROBAR" and "(1 candidato)" in c["frase"], c
    for basura in (None, "x", float("nan")):
        c = L.el_criterio_de_encendido(basura, basura, basura, basura, basura)
        assert c["veredicto"] in ("SIN_MEDIDA",) and not c["cumple"], c
    assert "0 ganadas dejadas" in L.CRITERIO_DE_ENCENDIDO
    assert "freno PUJA" in L.CRITERIO_DE_ENCENDIDO and "BAJA" in L.CRITERIO_DE_ENCENDIDO
    assert "solo caben con la regla" in L.CRITERIO_DE_ENCENDIDO
    assert "por debajo de 1 M" in L.CRITERIO_DE_ENCENDIDO
    assert f"al menos {n} resueltos" in L.CRITERIO_DE_ENCENDIDO
    assert L.FRENOS_QUE_CUENTAN == {"PUJA", R.FRENO_SEGUNDA}
    assert L.FRENOS_DE_TOPE == {"TOPE_TOTAL", "DISPONIBLE", "HUCHA", "SOLO_CON_CAJA",
                                "NO_PISA_EL_CIERRE", "COLCHON"}
    assert L.es_nueva_que_cabe("HUCHA", "PUJAR", 909_900, 959_900)
    assert not L.es_nueva_que_cabe("TOPE_POR_VIAJE", "PUJAR", 909_900, 959_900)
    assert not L.es_nueva_que_cabe("HUCHA", "PUJAR", 959_900, 959_900)
    assert not L.es_nueva_que_cabe("HUCHA", "NO_PUJAR", None, 959_900)
    assert not L.es_nueva_que_cabe("PUJA", "PUJAR", 909_900, 959_900)
    assert not L.es_nueva_que_cabe(None, None, "x", None)


def test_el_resumen_de_la_ronda_cuenta_solo_lo_que_pujaba():
    """V6 (1): lo que la ronda deja en el estado (`la_puja_segun_la_segunda`)
    dice cuantas decisiones cuentan (final PUJA; con el interruptor, tambien
    SEGUNDA_PUJA_POR_ENCIMA), cuantas bajan la puja, las de otro freno y el
    criterio. Lo de antes (`no_pujadas`, `ahorro`) igual."""
    decisiones = [
        {"player_id": 1, "accion": "PUJAR", "importe": 909_900, "maximo": 1_000_000,
         "final": "PUJA"},
        {"player_id": 2, "accion": "NO_PUJAR", "importe": None, "maximo": 1_000_000,
         "final": "PUJA"},
        {"player_id": 3, "accion": "PUJAR", "importe": 1_000_000, "maximo": 1_000_000,
         "final": "PUJA"},
        {"player_id": 4, "accion": "PUJAR", "importe": 509_900, "maximo": 600_000,
         "final": "TOPE_POR_VIAJE"},
        {"player_id": 5, "accion": "NO_PUJAR", "importe": None, "maximo": 600_000,
         "final": R.FRENO_SEGUNDA},
    ]
    s = R.el_resumen_de_la_segunda({"sombra": True, "decisiones": decisiones, "subastas": 9})
    assert s["sombra"] and (s["no_pujadas"], s["ahorro"]) == (1, 90_100), s
    assert (s["cuentan"], s["mas_bajas"]) == (3, 1), s
    assert s["fuera"] == {"TOPE_POR_VIAJE": 1, R.FRENO_SEGUNDA: 1}, s
    assert s["criterio"] == L.CRITERIO_DE_ENCENDIDO, s
    s = R.el_resumen_de_la_segunda({"sombra": False, "decisiones": decisiones})
    assert s["activa"] and (s["no_pujadas"], s["cuentan"], s["mas_bajas"]) == (1, 4, 1), s
    assert s["fuera"] == {"TOPE_POR_VIAJE": 1}, s
    s = R.el_resumen_de_la_segunda("basura")
    assert (s["cuentan"], s["mas_bajas"], s["fuera"]) == (0, 0, {}), s


def test_la_prueba_hacia_atras_con_el_calendario_de_cada_dia():
    """V6 (3): la prueba hacia atras mira cuanto faltaba para la jornada con
    el calendario que se sabia AQUEL dia, no con el de hoy. La J18 estaba el
    27/12 y el 23/12 a mediodia se adelanta al 25/12: el 23/12 a las 07:15
    aun faltaban ~4 dias (prima de la cartera); con el calendario de hoy
    serian ~62 h (precio + 1 %)."""
    from scripts import la_prueba_de_la_segunda_puja as P
    cambios = [
        {"detected_at": "2026-08-13T10:00:00Z", "type": "MATCH_ADDED", "matchday": 18,
         "home": "A", "away": "B", "new_kickoff": "2026-12-27T21:00:00+01:00"},
        {"detected_at": "2026-08-13T10:00:00Z", "type": "MATCH_ADDED", "matchday": 18,
         "home": "C", "away": "D", "new_kickoff": "2026-12-27T18:00:00+01:00"},
        {"detected_at": "2026-08-13T10:00:00Z", "type": "MATCH_ADDED", "matchday": 19,
         "home": "A", "away": "D", "new_kickoff": "2027-01-01T21:00:00+01:00"},
        {"detected_at": "2026-12-23T12:00:00+00:00", "type": "KICKOFF_CHANGED",
         "matchday": 18, "home": "A", "away": "B", "old_kickoff": "2026-12-27T21:00:00+01:00",
         "new_kickoff": "2026-12-25T21:00:00+01:00"},
        {"detected_at": "2026-12-23T12:00:00Z", "type": "KICKOFF_CHANGED", "matchday": 18,
         "home": "C", "away": "D", "old_kickoff": "2026-12-27T18:00:00+01:00",
         "new_kickoff": "2026-12-26T18:00:00+01:00"},
        # Uno sin hora de deteccion: se da por sabido siempre.
        {"type": "MATCH_ADDED", "matchday": 19, "home": "B", "away": "C",
         "new_kickoff": "2027-01-02T21:00:00+01:00"},
        "basura",
    ]
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "calendar_changes.jsonl"
        ruta.write_text("\n".join(json.dumps(c) if isinstance(c, dict) else c
                                  for c in cambios), encoding="utf-8")
        lista = P.los_cambios_del_calendario(ruta)
        hoy = P.el_calendario(ruta)
    assert len(lista) == 6 and lista[-1][0] is None, lista
    # El de hoy: la ultima hora de cada partido.
    assert sorted(m["kickoff"] for m in hoy["matches"] if m["matchday"] == 18) == [
        "2026-12-25T21:00:00+01:00", "2026-12-26T18:00:00+01:00"], hoy
    # El de entonces: antes del 23/12 a mediodia, la J18 el 27/12.
    antes = P.el_calendario(hasta=datetime(2026, 12, 23, 6, 15, tzinfo=timezone.utc),
                            cambios=lista)
    assert sorted(m["kickoff"] for m in antes["matches"] if m["matchday"] == 18) == [
        "2026-12-27T18:00:00+01:00", "2026-12-27T21:00:00+01:00"], antes
    assert len(antes["matches"]) == 4, antes
    assert P.el_calendario(hasta=datetime(2026, 8, 1, tzinfo=timezone.utc),
                           cambios=lista)["matches"] == [
        {"matchday": 19, "kickoff": "2027-01-02T21:00:00+01:00"}]
    # Las horas a la jornada: el 23/12 de entonces, ~107 h; con el de hoy, ~62 h.
    de_cada_dia = P.las_horas_de_la_ronda("2026-12-23", lista)
    de_hoy = P.las_horas_de_la_ronda("2026-12-23", hoy)
    assert de_cada_dia > 100 and 40 <= de_hoy < 64, (de_cada_dia, de_hoy)
    # El 24/12 ya se sabia el cambio: la ronda no compra en todo el dia.
    assert P.las_horas_de_la_ronda("2026-12-24", lista) is None
    assert P.las_horas_de_la_ronda("2026-12-21", lista) > 64
    assert P.las_horas_de_la_ronda("2026-12-21", []) is None
    # Y el maximo de la ronda sale de ahi: prima (de entonces) frente a + 1 %.
    fila = {"venta": True, "retirada": False, "ganada": True, "rival": None,
            "importe": 9_999_999, "pid": 1, "dia": "2026-12-23", "nombre": "1",
            "base": 2_640_000, "precio": 2_640_000}
    por_subasta = {("2026-12-23", 1): {"sube": 150_000, "ppp": 4.2, "partidos": 16}}
    with _Entorno(**{ENV_PRIMAS: None}):
        ronda, _ = P.las_de_la_ronda([fila], por_subasta, None, lista)
        assert [f["maximo"] for f in ronda] == [2_669_900], ronda
        ronda, _ = P.las_de_la_ronda([fila], por_subasta, None, hoy)
        assert [f["maximo"] for f in ronda] == [R.la_puja(2_640_000)], ronda
    # La salida de la prueba usa los cambios, no el calendario de hoy.
    import re
    fuente = inspect.getsource(P.main)
    assert "los_cambios_del_calendario()" in fuente, fuente
    assert not re.search(r"(?<![a-z_])el_calendario\(", fuente), fuente


def test_el_libro_apunta_la_vuelta_en_que_cambia_la_segunda():
    """V6 (4): con la segunda en las filas (interruptor o sombra), el libro
    de la ronda apunta tambien la vuelta en que cambia la segunda de algun
    candidato, con la hora y el ciclo; la semana de sombra lo cuenta. Sin
    la segunda, las mismas lineas que antes."""
    from scripts import la_prueba_de_la_segunda_puja as P

    def _t(*segundas):
        return {"corte": None, "mercado": [
            {"id": pid, "freno": "CANDIDATO", **({"segunda": seg} if seg else {})}
            for pid, seg in segundas]}

    a = {"accion": "PUJAR", "regla": "SIN_RIVAL", "maximo": 1_019_900, "importe": 1_009_900}
    b = {"accion": "NO_PUJAR", "regla": "RIVAL_POR_ENCIMA", "maximo": 2_669_900,
         "importe": None}
    b2 = {**b, "accion": "PUJAR", "regla": "HASTA_EL_MAXIMO", "importe": 2_669_900}
    hora = lambda h: datetime(2026, 12, 28, h, 15, tzinfo=timezone.utc)    # noqa: E731
    with tempfile.TemporaryDirectory() as d, _Entorno(GITHUB_RUN_ID="111"):
        ruta = Path(d) / "libro_de_la_ronda.jsonl"
        # Sin segunda: lo de siempre (la primera vuelta del dia y nada mas).
        sin = Path(d) / "sin.jsonl"
        assert R.apuntar_la_ronda(_t((1, None)), [], hora(6), sin) is True
        assert R.apuntar_la_ronda(_t((1, None), (2, None)), [], hora(7), sin) is False
        fila = json.loads(sin.read_text())
        assert "ciclo" not in fila and "segunda_cambia" not in fila, fila
        assert list(fila) == ["at", "dia", "puja", "corte", "mercado"], fila
        # Con segunda: la primera vuelta, con todos los que la traen.
        assert R.apuntar_la_ronda(_t((1, a), (2, b), (3, None)), [], hora(6), ruta) is True
        # La misma segunda en la vuelta siguiente: nada.
        assert R.apuntar_la_ronda(_t((1, a), (2, b)), [], hora(7), ruta) is False
        huellas = R.las_segundas_del_dia(ruta, "2026-12-28")
        assert huellas == {1: R._la_huella_de_la_segunda({"segunda": a, "freno": "X"}),
                           2: R._la_huella_de_la_segunda({"segunda": b})}, huellas
        assert json.loads(huellas[2]) == {"segunda": b, "freno": None, "de_siempre": None,
                                          "con_la_regla": None}, huellas
        # Cambia la del 2: se apunta, con la hora y el ciclo.
        with _Entorno(GITHUB_RUN_ID="222"):
            assert R.apuntar_la_ronda(_t((1, a), (2, b2)), [], hora(8), ruta) is True
        # Vuelve a ser la de antes: tambien es un cambio.
        assert R.apuntar_la_ronda(_t((1, a), (2, b)), [], hora(9), ruta) is True
        # Un candidato nuevo con segunda: se apunta; luego, igual, nada.
        assert R.apuntar_la_ronda(_t((1, a), (2, b), (4, a)), [], hora(10), ruta) is True
        assert R.apuntar_la_ronda(_t((1, a), (2, b), (4, a)), [], hora(11), ruta) is False
        # Si puja, se apunta aunque nada cambie (lo de siempre).
        assert R.apuntar_la_ronda(_t((1, a), (2, b), (4, a)), [{"accion": "PUJAR"}],
                                  hora(12), ruta) is True
        filas = [json.loads(x) for x in ruta.read_text().splitlines()]
        assert [f["segunda_cambia"] for f in filas] == [[1, 2], [2], [2], [4], []], filas
        assert [f["ciclo"] for f in filas] == ["111", "222", "111", "111", "111"], filas
        assert [f["at"][11:16] for f in filas] == ["06:15", "08:15", "09:15", "10:15",
                                                    "12:15"], filas
        # Dia nuevo de mercado: todos de nuevo.
        assert R.apuntar_la_ronda(_t((1, a)), [], datetime(2026, 12, 29, 6, 15,
                                                            tzinfo=timezone.utc), ruta)
        assert json.loads(ruta.read_text().splitlines()[-1])["segunda_cambia"] == [1]
        # La semana de sombra lo cuenta: el 2 cambio dos veces (08:15 y 09:15).
        libro = [json.loads(x) for x in ruta.read_text().splitlines()]
    sombra = {(f["dia"], f["pid"]): f for f in P.la_sombra(libro, [])}
    dos = sombra[("2026-12-28", 2)]
    assert dos["cambios"] == 2, dos
    assert [(v["at"][11:16], v["ciclo"]) for v in dos["vueltas"]] == [
        ("06:15", "111"), ("08:15", "222"), ("09:15", "111")], dos
    assert sombra[("2026-12-28", 1)]["cambios"] == 0
    r = P.el_resumen_de_la_sombra(list(sombra.values()))
    assert [(x["dia"], x["pid"]) for x in r["con_cambios"]] == [("2026-12-28", 2)], r
    # Basura: no lanza.
    assert R.las_segundas_del_dia(None, "x") == {} and R.los_cambios_de_la_segunda("x", 3) == []
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "l.jsonl"
        ruta.write_text("basura\n{\"dia\": \"2026-12-28\", \"mercado\": \"x\"}\n")
        assert R.las_segundas_del_dia(ruta, "2026-12-28") == {}


def test_encendida_se_apunta_la_vuelta_en_que_pasa_a_no_pujarse():
    """Revision de la V6: encendida, la vuelta en que un candidato pasa de
    otro freno (COLCHON) a SEGUNDA_PUJA_POR_ENCIMA se apunta aunque su
    segunda no cambie y nadie puje: el libro compara la segunda Y el freno
    si es de los que cuentan. A las 07:15 la foto aun no ve el saldo de una
    oferta aceptada (COLCHON); a las 08:15 pasa todos los topes y la regla
    no puja. La semana de sombra lo cuenta: el rival pujo 1.290.000 y la de
    siempre (1.299.900) lo habria ganado: una ganada dejada."""
    from scripts import la_prueba_de_la_segunda_puja as P

    seg = {"accion": "NO_PUJAR", "regla": "RIVAL_POR_ENCIMA", "maximo": 1_299_900,
           "importe": None, "p_rival": 0.95, "rival_p20": 1_310_000, "rival_p50": 1_400_000,
           "rival_p75": 1_500_000}

    def _t(freno):
        return {"corte": None, "saldo": 900_000, "mercado": [
            {"id": 9, "precio": 1_250_000, "freno": freno, "puja": 1_299_900,
             "segunda": dict(seg)},
            {"id": 8, "precio": 500_000, "freno": "NO_SUBE"}]}

    hora = lambda h: datetime(2026, 12, 28, h, 15, tzinfo=timezone.utc)    # noqa: E731
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "libro_de_la_ronda.jsonl"
        assert R.apuntar_la_ronda(_t("COLCHON"), [], hora(6), ruta) is True
        # Lo mismo otra vez: nada.
        assert R.apuntar_la_ronda(_t("COLCHON"), [], hora(6), ruta) is False
        # Pasa a no pujarse, con la misma segunda y sin ninguna puja: se apunta.
        assert R.apuntar_la_ronda(_t(R.FRENO_SEGUNDA), [], hora(7), ruta) is True
        assert R.apuntar_la_ronda(_t(R.FRENO_SEGUNDA), [], hora(8), ruta) is False
        libro = [json.loads(x) for x in ruta.read_text().splitlines()]
    assert [x["segunda_cambia"] for x in libro] == [[9], [9]], libro
    eventos = [{"type": "market", "date": _epoch("2026-12-29"), "content": [
        _venta(9, POLLO, 1_290_000)]}]
    filas = P.la_sombra(libro, eventos)
    assert len(filas) == 1 and filas[0]["freno"] == R.FRENO_SEGUNDA, filas
    r = P.el_resumen_de_la_sombra(filas)
    assert r["cuentan"] == 1 and r["fuera_por_freno"] == {}, r
    assert [x["pid"] for x in r["ganadas_dejadas"]] == [9], r
    assert r["criterio"]["veredicto"] == "NO_ENCENDER", r["criterio"]
    # Sin el freno en la comparacion (lo de antes) la segunda vuelta no se
    # apuntaba, y la sombra se quedaba con COLCHON: no contaba.
    r = P.el_resumen_de_la_sombra(P.la_sombra(libro[:1], eventos))
    assert r["cuentan"] == 0 and r["fuera_por_freno"] == {"COLCHON": 1}, r


def test_la_otra_pasada_en_sombra_y_encendida():
    """Revision de la V6: con la segunda (o su sombra) `correr` repite
    `decidir` con la otra regla, sin traza ni escritor, y apunta que
    candidatos puja una y no la otra. El caso: el colchon de la cartera da
    para uno. La de siempre puja a BARATO (900.000, va primero: 1.009.900)
    y a SUBE (1.569.900) ya no le cabe (COLCHON). La regla no puja a
    BARATO (rival esperado por encima) y con el credito que deja libre,
    SUBE cabe: una compra de mas (sin bajar la puja, al maximo) que la
    sombra apunta (`con_la_regla`) y la semana de sombra cruza con el
    tablon (ganada, lo pagado y la caja que quedaria)."""
    from scripts import la_prueba_de_la_segunda_puja as P

    barato = 777_002
    claves = {**LIMPIO, "BORDALAS_LA_RONDA_DE_LA_MANANA": "1", R.ENV_CARTERA: "1",
              R.ENV_LIBRO_DE_LA_RONDA: "1"}
    estimaciones = {barato: _est(0.95, 1.20, 1.30, p20=1.15), SUBE: _est(0.1, 0.0, 0.0)}
    foto_de_siempre = _foto

    def _con_barato(saldo=-2_500_000):
        # Colchon: -2.500.000 + 92 % de 3 M (el de la ronda) = 260.000; BARATO
        # cuesta 181.900 y SUBE 189.900: cabe uno.
        f = foto_de_siempre(saldo)
        f["market"]["sales"].append({"player": {"id": barato}, "user": None,
                                     "price": 900_000})
        f["catalog"]["data"]["players"][str(barato)] = _ficha(900_000, 30_000)
        return f

    def _el_libro(carpeta):
        return [json.loads(x) for x in
                (Path(carpeta) / "libro_de_la_ronda.jsonl").read_text().splitlines()]

    eventos = [{"type": "market", "date": _epoch("2026-12-17"), "content": [
        _venta(barato, POLLO, 1_100_000, (NOS, 1_009_900)),
        _venta(SUBE, LUISMI, 1_540_000)]}]
    globals()["_foto"] = _con_barato
    try:
        with _Entorno(**claves), tempfile.TemporaryDirectory() as d:
            hoy = _correr(d, estimaciones)
            linea = _el_libro(d)[-1]
        assert _pujas(hoy["acciones"]) == {barato: 1_009_900}, hoy["acciones"]
        frenos = {m["id"]: m["freno"] for m in linea["mercado"]}
        assert frenos[SUBE] == "COLCHON", frenos
        # Apagada, ni la otra pasada ni nada de ella en el libro.
        assert all("de_siempre" not in m and "con_la_regla" not in m
                   for m in linea["mercado"]), linea
        # EN SOMBRA: se puja lo de siempre y se apunta lo de la regla.
        with _Entorno(**{**claves, ENV_SOMBRA: "1"}), tempfile.TemporaryDirectory() as d:
            r = _correr(d, estimaciones)
            libro = _el_libro(d)
        assert r["acciones"] == hoy["acciones"], r["acciones"]
        s = r["la_puja_segun_la_segunda"]
        assert s["con_la_regla_tambien"] == [{"player_id": SUBE, "importe": 1_569_900}], s
        assert s["nuevas_que_caben"] == 1 and s["desplazadas"] == [], s
        assert (s["cuentan"], s["no_pujadas"], s["fuera"]) == (1, 1, {}), s
        dec = {x["player_id"]: x for x in s["decisiones"]}
        assert dec[barato]["de_siempre"] and dec[barato]["con_la_regla"] is None, dec
        assert not dec[SUBE]["de_siempre"] and dec[SUBE]["con_la_regla"] == 1_569_900, dec
        assert dec[SUBE]["final"] == "COLCHON", dec
        filas = {m["id"]: m for m in libro[-1]["mercado"]}
        assert filas[SUBE]["freno"] == "COLCHON" and filas[SUBE]["de_siempre"] is False
        assert filas[SUBE]["con_la_regla"] == 1_569_900, filas[SUBE]
        assert filas[barato]["de_siempre"] is True and filas[barato]["con_la_regla"] is None
        # La semana de sombra lo cruza con el tablon: BARATO se perdio igual
        # (credito libre) y SUBE se habria ganado (1.569.900 frente a
        # 1.540.000) pagando 1.569.900 de mas.
        rs = P.el_resumen_de_la_sombra(P.la_sombra(libro, eventos))
        assert rs["cuentan"] == 1 and rs["no_pujar_perdidas_igual"] == 1, rs
        assert [x["pid"] for x in rs["nuevas"]] == [SUBE], rs
        assert [x["pid"] for x in rs["nuevas_ganadas"]] == [SUBE], rs
        assert rs["nuevas_pagado"] == 1_569_900, rs
        assert rs["caja_tras_las_nuevas"] == {"2026-12-16": -2_500_000 - 1_569_900}, rs
        c = rs["criterio"]
        assert not c["cumple"] and c["nuevas_que_caben"] == 1, c
        assert any("solo caben con la regla" in a for a in c["avisos"]), c
        # ENCENDIDA: no se puja a BARATO y se puja a SUBE; la otra pasada (sin
        # la regla) dice que la de siempre no lo pujaba: no es comparable, es
        # de las que solo caben con la regla.
        with _Entorno(**{**claves, ENV: "1"}), tempfile.TemporaryDirectory() as d:
            r = _correr(d, estimaciones)
            libro = _el_libro(d)
        assert _pujas(r["acciones"]) == {SUBE: 1_569_900}, r["acciones"]
        s = r["la_puja_segun_la_segunda"]
        assert s["con_la_regla_tambien"] == [{"player_id": SUBE, "importe": 1_569_900}], s
        assert (s["cuentan"], s["no_pujadas"], s["nuevas_que_caben"]) == (1, 1, 1), s
        filas = {m["id"]: m for m in libro[-1]["mercado"]}
        assert filas[SUBE]["freno"] == "PUJA" and filas[SUBE]["de_siempre"] is False, filas
        assert filas[barato]["freno"] == R.FRENO_SEGUNDA, filas
        assert filas[barato]["de_siempre"] is True, filas
        rs = P.el_resumen_de_la_sombra(P.la_sombra(libro, eventos))
        assert rs["cuentan"] == 1 and [x["pid"] for x in rs["nuevas"]] == [SUBE], rs
        assert rs["no_pujar_perdidas_igual"] == 1 and rs["ganadas_dejadas"] == [], rs
    finally:
        globals()["_foto"] = foto_de_siempre


def test_la_otra_pasada_desplazadas_y_con_basura():
    """`la_otra_pasada` sola: las DESPLAZADAS (la de siempre las puja y la
    regla, que tambien las queria pujar, no: una nueva le quito el
    credito), la caja del cierre de antes de decidir (no se toca) y con
    basura no lanza ni apunta nada. Con 950.000 disponibles: la de siempre
    no puede con Y (1.009.900) y puja Z (899.900); con la regla y bajar la
    puja, Y va a lo minimo (909.900), cabe, y a Z ya no le llega."""
    from scripts import la_prueba_de_la_segunda_puja as P

    y, z = 901, 902
    fichas = {y: _ficha(900_000, 40_000), z: _ficha(800_000, 30_000)}
    estado = dict(mercado={y: 900_000, z: 800_000}, fichas=fichas, nuestras_pujas={},
                  plantilla=set(range(500, 512)), ofertas_del_computer={}, en_venta=set(),
                  maximo_de_puja=1_950_000, minutos_al_reset=600, horas_jornada=100.0,
                  libro={}, cartera=True, saldo=5_000_000, de_managers=frozenset())
    estimaciones = {y: _est(0.1, 0.0, 0.0), z: _est(0.8, 1.0, 1.2)}
    with _Entorno(**{**LIMPIO, ENV_PRIMAS: None}):
        assert _pujas(R.decidir(**estado)) == {z: 899_900}
        pisa = {"dentro": True, "objetivo": 0}
        antes = json.loads(json.dumps(pisa))
        segunda, traza = _segunda(estimaciones, sombra=True), {}
        acciones = R.decidir(**estado, segunda_puja=segunda, no_pisa_el_cierre=pisa,
                             traza=traza)
        assert _pujas(acciones) == {z: 899_900}, acciones
        otra = R.la_otra_pasada({**estado, "no_pisa_el_cierre": pisa}, acciones, segunda,
                                no_pisa_antes=antes, traza=traza)
        assert antes == {"dentro": True, "objetivo": 0}, antes
        assert otra["de_siempre"] == {z: 899_900}, otra
        assert otra["con_la_regla"] == {y: 909_900}, otra
        assert otra["nuevas"] == {y: 909_900} and otra["desplazadas"] == [z], otra
        assert segunda["desplazadas"] == [z], segunda
        filas = {m["id"]: m for m in traza["mercado"]}
        assert filas[z]["de_siempre"] is True and filas[z]["con_la_regla"] is None, filas
        assert filas[y]["freno"] == "DISPONIBLE" and filas[y]["con_la_regla"] == 909_900
        s = R.el_resumen_de_la_segunda(segunda)
        assert (s["cuentan"], s["nuevas_que_caben"], s["desplazadas"]) == (1, 1, [z]), s
        # La semana de sombra: Z se gano con la de siempre; con la regla no se
        # habria pujado (desplazada): una ganada dejada.
        libro = [{"dia": "2026-12-28", "at": "2026-12-28T08:15:00+01:00", **traza}]
        eventos = [{"type": "market", "date": _epoch("2026-12-29"), "content": [
            _venta(z, NOS, 899_900, (LUISMI, 850_000))]}]
        rs = P.el_resumen_de_la_sombra(P.la_sombra(libro, eventos))
        assert rs["desplazadas"] == 1 and [x["pid"] for x in rs["desplazadas_dejadas"]] == [z]
        assert [x["pid"] for x in rs["ganadas_dejadas"]] == [z], rs
        assert rs["criterio"]["veredicto"] == "NO_ENCENDER", rs["criterio"]
        # Sin bajar la puja, Y no cabe tampoco con la regla: ni nuevas ni
        # desplazadas.
        segunda = _segunda(estimaciones, sombra=True, baja=False)
        acciones = R.decidir(**estado, segunda_puja=segunda)
        otra = R.la_otra_pasada(estado, acciones, segunda)
        assert otra["nuevas"] == {} and otra["desplazadas"] == [], otra
        assert R.el_resumen_de_la_segunda(segunda)["nuevas_que_caben"] == 0
    # Con basura: None y no apunta.
    for basura in ((None, [], {}), ({}, None, "x"), ("x", "x", {"decisiones": "x"})):
        assert R.la_otra_pasada(*basura) is None, basura
    seg = {"decisiones": [{"player_id": 1, "accion": "PUJAR"}], "sombra": True}
    assert R.la_otra_pasada({"mercado": "x"}, [], seg) is None
    assert "con_la_regla_tambien" not in seg and "de_siempre" not in seg["decisiones"][0]


def test_la_puja_sugerida_de_un_fichaje():
    from scripts import la_segunda_puja as S
    muestra = _sintetica(n=60, prima_rival=(1.10, 1.20), g=random.Random(11))
    ficha = {"precio": 2_000_000, "sube": 100_000, "puntos": 70, "partidos": 14, "posicion": 3}
    s = S.la_sugerencia(muestra, ficha)
    d = s["decision"]
    assert d["accion"] == "PUJAR" and d["regla"] == L.REGLA_P75, d
    assert d["importe"] == L.por_encima_en_9900(int(round(s["estimacion"]["p75"] * 2_000_000))), d
    assert s["asegurarla"] >= d["importe"] and s["p_ganar_asegurada"] >= s["p_ganar"] >= 0.7, s
    # Con la orden por debajo del p20 rival (se ganaria menos de 1 de cada
    # 5): no llega.
    s = S.la_sugerencia(muestra, ficha, maximo=2_050_000)
    assert s["decision"]["accion"] == "NO_PUJAR", s
    assert s["decision"]["rival_p20"] >= 2_050_000, s
    # Sin datos: lo minimo de la ronda (precio + 1 % en 9.900).
    s = S.la_sugerencia([], ficha)
    assert s["estimacion"] is None and s["decision"]["importe"] == 2_029_900, s
    assert s["decision"]["importe"] == R.en_9900(R.la_puja(2_000_000)), s
    # LA GUARDIA DEL 9.900 en la sugerida (V6): sin datos y con la orden a
    # 2.345.678, el 9.900 de debajo (2.339.900), no la orden tal cual; con la
    # orden por debajo del precio, no se puja; con la orden a 2.005.000 no
    # cabe ninguna en 9.900 entre el precio y la orden: la orden.
    s = S.la_sugerencia([], ficha, maximo=2_345_678)
    assert (s["decision"]["importe"], s["decision"]["regla"]) == (2_339_900, L.REGLA_SIN_DATOS)
    s = S.la_sugerencia([], ficha, maximo=1_990_000)
    assert s["decision"]["accion"] == "NO_PUJAR" and s["decision"]["importe"] is None, s
    s = S.la_sugerencia([], ficha, maximo=2_005_000)
    assert s["decision"]["importe"] == 2_005_000, s
    # Con datos: en 9.900, entre el precio y la orden, en muchas ordenes; la
    # de asegurarla dice si pasa de la orden.
    for orden in (2_000_000, 2_009_899, 2_009_900, 2_050_000, 2_123_456, 2_300_000, 3_000_000):
        s = S.la_sugerencia(muestra, ficha, maximo=orden)
        d = s["decision"]
        if d["accion"] == "PUJAR":
            assert 2_000_000 <= d["importe"] <= orden, (orden, d)
            assert d["importe"] % 10_000 == 9_900 or (
                d["regla"] == L.REGLA_SIN_9900 and d["importe"] == orden), (orden, d)
        assert s["asegurarla_pasa_del_maximo"] == (s["asegurarla"] > orden), (orden, s)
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
