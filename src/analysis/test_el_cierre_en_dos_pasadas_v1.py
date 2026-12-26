"""
EL CIERRE EN DOS PASADAS (26/12/2026, V6). Guardias del arreglo del cierre
de la jornada con CONSERVAR SE RESPETA (`el_cierre_de_la_jornada.decidir`,
`_la_segunda_pasada`, el plan y el parte), de los menores de la ronda
(`_no_se_vende` con el reloj de la vuelta) y de la medida
(`scripts/el_cierre_en_dos_pasadas.py`). Mismo interruptor que la V5: no hay
uno nuevo.

QUE SE COMPRUEBA

    1. APAGADO = MAIN BYTE A BYTE. Sin conservados (lo que `correr` pasa
       con el interruptor apagado), la huella (sha256) de `decidir` sobre una
       bateria de 400 casos al azar (semilla fija; solo `random()`, que no
       cambia entre versiones de Python) es la de main (7be3c828: el cierre
       de la V5, el que publico 6e3ec541), medida con `--medir RUTA` sobre
       el modulo de main sacado de git, en 3.11, 3.12 y 3.13. Con `conservados=frozenset()`, la
       misma. Y por `correr`, apagado, con una orden que conserva a todo el
       banquillo, lo mismo que sin orden.
    2. LAS DOS PASADAS: primero los que no son conservados; un conservado
       solo si aun falta para llegar a 0, el minimo que lo cubre, y lo de
       la primera pasada que entonces sobra no se vende.
    3. EL DE LA CARTERA ALINEADO: despues del banquillo, y solo si hace
       falta; el once se rehace sin el.
    4. A 40 H O MAS, NI UN CONSERVADO NI `para_el_0` (39,9 h si); el plan
       dice a quien se venderia. Los relevos conservados, solo a menos de
       20 h.
    5. EL PLAN Y EL PARTE dicen la segunda pasada; sin conservados, ni la
       clave.
    6. LA RONDA: `_no_se_vende` mira la caducidad de la orden con el reloj
       que le pasan (la vuelta), no con el de la maquina; `correr` y
       `cabe_en_el_colchon` se lo pasan.
    7. LA FRASE del tablon dice las dos pasadas, las 40 h y que retirar lo
       ya publicado es a mano y opcional.
    8. Nunca lanza, con basura.
    9. La medida, con datos de mentira: el libro de la ronda (de su fichero
       o de `libro_de_la_ronda.jsonl`), conservar fuera de proteger, sin y
       con el arreglo por caja y hora, y la cadena 50 h -> 30 h frente a
       30 h directo (con un cierre de mentira donde difieren).
   10. LA REVISION DE LA V6 (un bloqueante y cinco menores):
       - encadenar 50 h -> 30 h (las ACEPTAR pasan a `vendidos`) vende lo
         mismo que decidir solo a 30 h: el caso del portero (el unico, de
         la cartera y titular escrito) y el del F2, con 0 y con 1 M; a
         50 h ni un conservado ni `para_el_0`;
       - el once rehecho sin el conservado vendido no publica al relevo
         apartado que entra en el;
       - si ni con todos los conservados se llega a 0, el plan y el parte
         lo dicen (no "el minimo que lo cubre");
       - a 40 h o mas el conservado de la cartera que se venderia se
         publica (sin aceptar); a 38 h se acepta con `para_el_0`;
       - EL RELEVO PRIMERO: lo que cubre el relevo no conservado a menos de
         20 h no lo cubre un conservado; el de la cartera que es relevo,
         solo a menos de 20 h.
"""

from __future__ import annotations

import hashlib
import importlib.util
import inspect
import json
import random
import sys
import tempfile

from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


# La huella de `decidir` sin conservados en main (7be3c828: el cierre de la
# V5, el mismo que el del commit 6e3ec541 que la publico), medida con
# `python -m src.analysis.test_el_cierre_en_dos_pasadas_v1 --medir RUTA`
# (RUTA, el modulo de main: `git show main:src/actions/el_cierre_de_la_jornada.py`)
# en 3.11, 3.12 y 3.13.
HUELLA_DE_MAIN = "bf1a34ce381086960866bef88bdb4bb17d1627c660c3b8ed150db6ff046383be"

SEMILLA = 20261226
CASOS = 400


def _T():
    """El fixture de `test_el_cierre_de_la_jornada_v1` (al importarse quita
    del entorno el modo seguro y el colchon: fuera de `_Interruptores`)."""
    import src.analysis.test_el_cierre_de_la_jornada_v1 as T

    return T


def _C():
    """Los ayudantes de `test_conservar_se_respeta_v1` (interruptores,
    sustituciones, la orden en una carpeta, el escritor sin red)."""
    import src.analysis.test_conservar_se_respeta_v1 as C

    return C


def _decidir(T, decidir=None, **k):
    if decidir is None:
        from src.actions.el_cierre_de_la_jornada import decidir
    base = dict(plantilla=T.PLANTILLA, ctx=T._ctx(), horas=30.0, saldo=-200_000, pujas={},
                intocables={"yamal"}, protegidos={9}, objetivo=1_000_000,
                ofertas={p["id"]: {"offer_id": 5000 + p["id"], "amount": int(p["price"] * 0.95)}
                         for p in T.PLANTILLA})
    base.update(k)
    return decidir(**base)


def _ventas(d) -> list:
    return [a for a in d.get("acciones") or [] if a.get("accion") == "ACEPTAR_OFERTA_DEL_COMPUTER"]


def _cobro(T, ids) -> int:
    precio = {p["id"]: p["price"] for p in T.PLANTILLA}
    return sum(int(precio[i] * 0.95) for i in ids)


# ============================================================
# 1. APAGADO = MAIN BYTE A BYTE
# ============================================================

def _elige(g, xs):
    return xs[int(g.random() * len(xs)) % len(xs)]


def _casos(T):
    """La bateria: `CASOS` llamadas a `decidir` con estados, horas, saldos,
    pujas, ofertas, protegidos, cartera, relevos, colchon... al azar. Solo
    `random()`: la misma en todas las versiones de Python."""
    g = random.Random(SEMILLA)
    ids = [p["id"] for p in T.PLANTILLA]
    precio = {p["id"]: p["price"] for p in T.PLANTILLA}
    ctx = T._ctx()

    def sub(p):
        return {x for x in ids if g.random() < p}

    for _ in range(CASOS):
        plantilla = []
        for p in T.PLANTILLA:
            q = dict(p)
            u = g.random()
            if u < 0.08:
                q["status"] = "doubt"
            elif u < 0.12:
                q["status"] = "injured"
            elif u < 0.14:
                q["status"] = "sanctioned"
            plantilla.append(q)
        if g.random() < 0.1:
            plantilla = [p for p in plantilla if g.random() < 0.8]
        horas = _elige(g, [5.0, 13.75, 19.9, 20.0, 30.0, 39.9, 40.0, 48.9, 63.0, 70.0, None])
        saldo = int(g.random() * 30_000_000) - 22_000_000
        pujas = {}
        for n in range(int(g.random() * 4)):
            pid = 500 + n if g.random() < 0.6 else _elige(g, ids)
            pujas[pid] = {"offer_id": (900 + n) if g.random() < 0.85 else None,
                          "amount": int(g.random() * 4_000_000)}
        ofertas = {pid: {"offer_id": 7000 + pid,
                         "amount": int(precio[pid] * (0.8 + g.random() * 0.25))}
                   for pid in sorted(sub(0.6))}
        k = dict(plantilla=plantilla, ctx=ctx, horas=horas, saldo=saldo, pujas=pujas,
                 ofertas=ofertas, en_venta=sub(0.2), especulativas=set(pujas) | sub(0.15),
                 intocables={"yamal"}, protegidos=sub(0.1) | {9}, no_vender=sub(0.08),
                 se_van=sub(0.06), once_escrito=(set(T.ONCE) if g.random() < 0.6 else sub(0.5)),
                 no_retirar=sub(0.05), inventario=sub(0.2), cartera=g.random() < 0.5,
                 relevos=sub(0.08),
                 sin_cobrar=(0 if g.random() < 0.7 else int(g.random() * 2_000_000)),
                 objetivo=(0 if g.random() < 0.5 else 1_000_000))
        if g.random() < 0.05:
            k["en_curso"] = True
        if g.random() < 0.05:
            k["puede_escribir"] = False
        yield k


def _huella(decidir, **extra) -> str:
    T = _T()
    salidas = [decidir(**caso, **extra) for caso in _casos(T)]
    texto = json.dumps(salidas, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def test_apagado_decidir_es_main_byte_a_byte():
    from src.actions.el_cierre_de_la_jornada import decidir

    C = _C()
    with C._Interruptores({}):
        sin = _huella(decidir)
        vacio = _huella(decidir, conservados=frozenset())
    assert sin == HUELLA_DE_MAIN, f"sin conservados no es main: {sin}"
    assert vacio == HUELLA_DE_MAIN, f"con conservados vacio no es main: {vacio}"


def test_la_bateria_cubre_lo_que_toca_el_arreglo():
    """Regla 24: la bateria pasa por los caminos que el arreglo toca (el
    ultimo recurso de la cartera y del relevo, el colchon, en rojo, sin
    llegar)."""
    from src.actions.el_cierre_de_la_jornada import decidir

    T = _T()
    salidas = [decidir(**caso) for caso in _casos(T)]
    motivos = {s.get("motivo") for s in salidas}
    assert {"FALTA", "EN_ROJO_SE_VENDE", "BAJO_EL_COLCHON", "EN_POSITIVO"} <= motivos, motivos
    assert sum(bool(s.get("ultimo_recurso")) for s in salidas) >= 10
    assert sum(bool(s.get("ultimo_recurso_relevo")) for s in salidas) >= 3
    assert sum(bool(s.get("once", {}).get("sin_la_cartera")) for s in salidas) >= 10


def _correr_con_la_orden(T, C, valor, orden, saldo=-3_000_000):
    """`correr` con el interruptor `valor`, la orden `orden` (None: sin
    orden) y el escritor sin red."""
    from src.actions import el_cierre_de_la_jornada as cierre

    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / ("orden.json" if orden is not None else "no_hay.json")
        cambios = C._la_orden(carpeta, orden) if orden is not None else [
            (sys.modules["src.actions.la_orden_del_gestor"], "RUTA", ruta)]
        red = []
        with C._Interruptores({C.ENV: valor, C.ENV_ORDEN: "1", cierre.ENV: "1"}), \
                C._Sustituye(cambios):
            salida = cierre.correr(
                status=T._status_con(T.PLANTILLA, T.ONCE),
                snapshot=T._foto_con(ofertas=[(70 + p["id"], p["id"], int(p["price"] * 0.95))
                                              for p in T.PLANTILLA],
                                     saldo=saldo, plantilla=T.PLANTILLA),
                v10={}, libros={"ronda": {}, "chollos": {}, "mejora": {}},
                calendario=T.CAL, orden_ruta=ruta, escritor_factory=C._fabrica(red),
                ahora=datetime(2026, 10, 16, 7, 0, tzinfo=timezone.utc),
                plan_ruta=Path(carpeta) / "el_cierre.json")
    salida["red"] = red
    return salida


def test_apagado_por_correr_la_orden_no_cuenta():
    """Apagado, con una orden que conserva a todo el banquillo, `correr`
    decide y escribe lo mismo que sin orden; encendido, la segunda pasada."""
    import src.actions.la_orden_del_gestor  # noqa: F401  (para `sys.modules`)

    T, C = _T(), _C()
    banquillo = sorted({p["id"] for p in T.PLANTILLA} - set(T.ONCE))
    orden = {**C.ORDEN_SIN_TEMPORALES, "proteger": [],
             "conservar": [{"player_id": pid, "nombre": str(pid)} for pid in banquillo]}
    salidas = {}
    for valor in C.APAGADO + ("1",):
        for con in (True, False):
            salidas[(valor, con)] = _correr_con_la_orden(T, C, valor, orden if con else None)

    def lo_que_cuenta(s):
        return json.dumps({"decision": s["decision"], "acciones": s["acciones"],
                           "red": s["red"]}, sort_keys=True, default=str)

    sin_orden = lo_que_cuenta(salidas[(None, False)])
    for valor in C.APAGADO:
        assert lo_que_cuenta(salidas[(valor, True)]) == sin_orden, valor
        assert "la_segunda_pasada" not in salidas[(valor, True)]["plan"], valor
    encendido = salidas[("1", True)]
    assert encendido["decision"]["la_segunda_pasada"]["se_venden"] is True, encendido["decision"]
    # Sin el colchon (el fixture lo quita del entorno): `vender` es lo de llegar a 0.
    assert encendido["plan"]["la_segunda_pasada"]["conservados"] == \
        sorted(encendido["decision"]["vender"]), encendido["plan"]
    assert _ventas(encendido) and encendido["decision"]["falta"] == 0, encendido["decision"]
    assert all(a.get("para_el_0") is True for a in _ventas(encendido)), encendido["acciones"]


# ============================================================
# 2. LAS DOS PASADAS
# ============================================================

def test_primero_los_que_no_son_conservados():
    """Si sin conservados se llega a 0, ninguno se vende, aunque fuera el
    que el cierre de siempre elegia (el B3)."""
    T = _T()
    hoy = _decidir(T)
    assert hoy["vender_hasta_0"] == [15], hoy                      # Regla 24
    d = _decidir(T, conservados={15})
    assert 15 not in d["vender"] and d["vender_hasta_0"] and d["caja_proyectada"] >= 0, d
    assert "la_segunda_pasada" not in d, d
    assert not any(a.get("para_el_0") for a in d["acciones"]), d["acciones"]


def test_un_conservado_solo_si_aun_falta_y_el_minimo():
    """Con todo el banquillo conservado, sin ellos no se llega a 0: se
    vende el minimo que cubre lo que falta (el B3: 475.000 para 200.000) y
    lleva `para_el_0: True`; nada mas, ni para el colchon."""
    T = _T()
    banquillo = {11, 13, 14, 15, 16}
    d = _decidir(T, conservados=banquillo)
    assert d["vender"] == d["vender_hasta_0"] == [15], d
    assert [a["player_id"] for a in _ventas(d)] == [15], d["acciones"]
    assert all(a["para_el_0"] is True for a in _ventas(d)), d["acciones"]
    assert d["caja_proyectada"] == -200_000 + _cobro(T, [15]), d
    # Hasta 0, se vende mas, siempre el minimo.
    d = _decidir(T, conservados=banquillo, saldo=-4_000_000, objetivo=0)
    assert set(d["vender"]) <= banquillo and d["falta"] == 0, d
    caja = -4_000_000 + _cobro(T, d["vender"])
    assert caja >= 0, d
    # Quitar a cualquiera de los vendidos deja la caja en rojo.
    for pid in d["vender"]:
        assert caja - _cobro(T, [pid]) < 0, (pid, d["vender"])


def test_lo_que_sobra_de_la_primera_pasada_no_se_vende():
    """La primera pasada vende al F2, al B2 y al lesionado y aun faltan
    500.000; la segunda pone al B1 (conservado) y, con el dentro, la
    primera se vuelve a elegir para lo que queda: el F2 ya no hace falta."""
    T = _T()
    k = dict(saldo=-10_000_000, objetivo=0)
    d = _decidir(T, conservados={13, 15}, **k)
    segunda = d["la_segunda_pasada"]
    assert segunda["falta_sin_conservados"] == 10_000_000 - _cobro(T, [11, 14, 16]), segunda
    assert segunda["conservados"] == [13] and segunda["se_venden"] is True, segunda
    assert sorted(d["vender"]) == [13, 14, 16] and 11 not in d["vender"], d
    assert d["falta"] == 0, d
    caja = -10_000_000 + _cobro(T, d["vender"])
    for pid in d["vender"]:
        assert caja - _cobro(T, [pid]) < 0, (pid, d["vender"])
    venta = {a["player_id"]: a for a in _ventas(d)}
    assert venta[13]["para_el_0"] is True and "para_el_0" not in venta[14], venta
    # El F2, que no se vende, sigue publicado (publicar no es vender).
    assert ("PONER_A_LA_VENTA", 11) in {(a["accion"], a["player_id"]) for a in d["acciones"]}


# ============================================================
# 3. EL DE LA CARTERA ALINEADO
# ============================================================

def test_el_de_la_cartera_despues_del_banquillo_y_solo_si_hace_falta():
    """El F1 (10, titular) es de la ronda y conservado, y el B3 (15)
    tambien. Primero el banquillo: si el B3 cubre, el 10 se queda en el
    once; si no, tambien el 10, y el once se rehace sin el."""
    T = _T()
    k = dict(cartera=True, inventario={10}, especulativas={10}, objetivo=0,
             once_escrito=set(T.ONCE), conservados={10, 15})
    # El banquillo sin el B3 deja 1.225.000 sin cubrir a -15 M; el B3 (475.000) no llega.
    falta_1 = 15_000_000 - _cobro(T, [11, 13, 14, 16])
    d = _decidir(T, saldo=-15_000_000, **k)
    segunda = d["la_segunda_pasada"]
    assert segunda["falta_sin_conservados"] == falta_1, segunda
    assert segunda["niveles"] == ["banquillo", "cartera"] and 10 in segunda["conservados"]
    assert 10 in d["vender"] and 10 not in d["once"]["ids"], d
    assert d["once"]["sin_los_conservados_vendidos"] == [10], d["once"]
    assert len(d["once"]["ids"]) == 11, d["once"]
    assert {a["player_id"] for a in _ventas(d) if a.get("para_el_0")} == set(
        segunda["conservados"]), d["acciones"]
    # Lo del once nuevo no se publica (no se vende).
    publicados = {a["player_id"] for a in d["acciones"] if a["accion"] == "PONER_A_LA_VENTA"}
    assert not publicados & set(d["once"]["ids"]), (publicados, d["once"])
    # Con el B3 basta: el 10 se queda.
    d = _decidir(T, saldo=-(_cobro(T, [11, 13, 14, 16]) + 300_000), **k)
    assert d["la_segunda_pasada"]["conservados"] == [15], d["la_segunda_pasada"]
    assert d["la_segunda_pasada"]["niveles"] == ["banquillo"], d["la_segunda_pasada"]
    assert 10 in d["once"]["ids"] and 10 not in d["vender"], d
    assert "sin_los_conservados_vendidos" not in d["once"], d["once"]
    # Sin cartera, el 10 es un titular del once: nunca.
    sin = dict(k, cartera=False)
    d = _decidir(T, saldo=-15_000_000, **sin)
    assert 10 not in d["vender"] and 10 in d["once"]["ids"], d
    assert d["la_segunda_pasada"]["niveles"] == ["banquillo"], d["la_segunda_pasada"]
    # Protegido o en `no_vender`, tampoco.
    for extra in ({"protegidos": {9, 10}}, {"no_vender": {10}}):
        d = _decidir(T, saldo=-15_000_000, **{**k, **extra})
        assert 10 not in d["vender"], (extra, d)


# ============================================================
# 4. A 40 H O MAS, NI UN CONSERVADO NI `para_el_0`
# ============================================================

def test_a_40_h_o_mas_ni_para_el_0():
    T = _T()
    banquillo = {11, 13, 14, 15, 16}
    for horas in (40.0, 48.9, 63.0):
        d = _decidir(T, conservados=banquillo, horas=horas)
        assert d["vender"] == [] and not _ventas(d), (horas, d)
        assert not any("para_el_0" in a for a in d["acciones"]), (horas, d["acciones"])
        assert d["la_segunda_pasada"]["se_venden"] is False, d["la_segunda_pasada"]
        assert d["la_segunda_pasada"]["conservados"] == [15], d["la_segunda_pasada"]
        assert "40 h o mas" in d["la_segunda_pasada"]["motivo"], d["la_segunda_pasada"]
    d = _decidir(T, conservados=banquillo, horas=39.9)
    assert d["vender"] == [15] and _ventas(d)[0]["para_el_0"] is True, d
    # Fuera de la ventana (o sin calendario), ni se mira.
    d = _decidir(T, conservados=banquillo, horas=70.0)
    assert "la_segunda_pasada" not in d and not _ventas(d), d


def test_el_relevo_conservado_solo_a_menos_de_20_h():
    """El relevo (B3, 15) es conservado: a 30 h no se toca (como siempre);
    a menos de 20 h, si el banquillo conservado no llega, tambien el."""
    T = _T()
    k = dict(conservados={11, 13, 14, 15, 16}, relevos={15}, objetivo=0)
    falta = _cobro(T, [11, 13, 14, 16]) + 300_000
    d = _decidir(T, saldo=-falta, horas=30.0, **k)
    assert 15 not in d["vender"] and d["la_segunda_pasada"]["niveles"] == ["banquillo"], d
    assert d["falta"] == 300_000, d
    d = _decidir(T, saldo=-falta, horas=10.0, **k)
    assert 15 in d["vender"] and d["falta"] == 0, d
    assert d["la_segunda_pasada"]["niveles"] == ["banquillo", "relevos"], d["la_segunda_pasada"]
    assert 15 in d["ultimo_recurso_relevo"], d
    assert all(a["para_el_0"] is True for a in _ventas(d)), d["acciones"]


# ============================================================
# 5. EL PLAN Y EL PARTE
# ============================================================

def test_el_plan_y_el_parte():
    from src.actions import el_cierre_de_la_jornada as cierre

    T = _T()
    d = _decidir(T, cartera=True, inventario={10}, especulativas={10}, objetivo=0,
                 once_escrito=set(T.ONCE), conservados={10}, saldo=-20_000_000)
    ahora = datetime(2026, 10, 16, 7, 0, tzinfo=timezone.utc)
    plan = cierre._el_plan(d, {"dentro": True}, ahora)
    assert plan["la_segunda_pasada"] == d["la_segunda_pasada"], plan
    texto = "\n".join(cierre.el_parte({"motivo": d["motivo"], "decision": d, "plan": plan}))
    assert "Conservar, la segunda pasada:" in texto, texto
    assert "sin los conservados que se venden para llegar a 0: [10]" in texto, texto
    # Sin conservados, ni la clave ni la linea.
    hoy = _decidir(T)
    plan = cierre._el_plan(hoy, {"dentro": True}, ahora)
    assert "la_segunda_pasada" not in plan, plan
    texto = "\n".join(cierre.el_parte({"motivo": hoy["motivo"], "decision": hoy, "plan": plan}))
    assert "segunda pasada" not in texto and "conservados" not in texto, texto


# ============================================================
# 6. LA RONDA: EL RELOJ DE LA VUELTA
# ============================================================

def test_la_ronda_mira_la_orden_con_el_reloj_de_la_vuelta():
    from src.actions import la_ronda_de_la_manana as R

    C = _C()
    assert "ahora" in inspect.signature(R._no_se_vende).parameters
    assert "ahora" in inspect.signature(R.cabe_en_el_colchon).parameters
    fuente = inspect.getsource(R.correr)
    assert "_no_se_vende(ahora)" in fuente, "correr no le pasa el reloj"
    assert "_no_se_vende(ahora)" in inspect.getsource(R.cabe_en_el_colchon)
    # La orden caduca el 03/11/2026: antes, cuenta; despues, no.
    antes = datetime(2026, 11, 1, 9, 0, tzinfo=timezone.utc)
    despues = datetime(2026, 11, 5, 9, 0, tzinfo=timezone.utc)
    with tempfile.TemporaryDirectory() as carpeta:
        with C._Interruptores({C.ENV: "1", C.ENV_ORDEN: "1"}), C._Sustituye(
                C._la_orden(carpeta, C.ORDEN_CADUCADA, "caducada")):
            assert R._no_se_vende(antes) == {"no_se_vende": {
                C.YAMAL, C.SORIA, C.ROBERTO, C.GUIDO, C.HERRERA}}
            assert R._no_se_vende(despues) == {}
            assert R._no_se_vende() == {}                  # el reloj de la maquina
            # Un reloj que no es reloj: un dict, sin lanzar.
            assert isinstance(R._no_se_vende("basura"), dict)
        # Apagado, nada, con cualquier reloj.
        with C._Interruptores({C.ENV: None, C.ENV_ORDEN: "1"}), C._Sustituye(
                C._la_orden(carpeta, C.ORDEN_CADUCADA, "caducada")):
            assert R._no_se_vende(antes) == {}


# ============================================================
# 7. LA FRASE DEL TABLON
# ============================================================

def test_la_frase_dice_las_dos_pasadas_y_el_paso_2():
    from src.telemetry.el_tablon import QUE_HACE

    frase = QUE_HACE["BORDALAS_CONSERVAR_SE_RESPETA"]
    for trozo in ("dos pasadas", "40 horas", "el mínimo", "de la cartera",
                  "lo hace el dueño a mano, y es opcional", "ni para el colchón"):
        assert trozo in frase, trozo
    assert "antes de encenderlo se retiran" not in frase
    from src.analysis import conservar_se_respeta as pieza

    doc = pieza.__doc__
    assert "OPCIONAL, A MANO, DEL DUEÑO" in doc and "40 h" in doc


# ============================================================
# 8. NUNCA LANZA
# ============================================================

def test_nunca_lanza():
    from src.actions import el_cierre_de_la_jornada as cierre

    T = _T()
    basura = (None, "x", 7, [], {}, [None, "a", {"id": "b"}], {"id": None}, float("nan"))
    for b in basura:
        r = cierre._la_segunda_pasada(falta=b, horas=b, banquillo=b, de_la_cartera=b,
                                      relevos=b)
        assert r["vende"] is False and r["elegidos"] == [], (b, r)
        d = _decidir(T, conservados=b)
        assert isinstance(d, dict) and d.get("motivo"), (b, d)
        d = _decidir(T, conservados=b, cartera=True, inventario=b, once_escrito=b,
                     relevos=b, saldo=-20_000_000, horas=10.0)
        assert isinstance(d, dict) and d.get("motivo"), (b, d)
    # Un candidato sin cobro: no se vende a ninguno.
    r = cierre._la_segunda_pasada(falta=100, horas=10.0, banquillo=[{"id": 1}])
    assert r["vende"] is False, r


# ============================================================
# 9. LA MEDIDA
# ============================================================

def _la_medida():
    ruta = RAIZ / "scripts" / "el_cierre_en_dos_pasadas.py"
    spec = importlib.util.spec_from_file_location("el_cierre_en_dos_pasadas", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_la_medida_con_datos_de_mentira():
    from src.actions import el_cierre_de_la_jornada as cierre

    M = _la_medida()
    # El libro de la ronda: su fichero manda; si no, el jsonl desde el
    # ultimo dia vacio, solo las pujas (freno PUJA) de la plantilla.
    filas = [{"expuesto": 500, "mercado": [{"id": 9, "freno": "PUJA"}]},
             {"expuesto": 0, "mercado": []},
             {"expuesto": 300, "mercado": [{"id": 1, "freno": "PUJA"},
                                            {"id": 2, "freno": "CARO"},
                                            {"id": 77, "freno": "PUJA"}]},
             {"expuesto": 700, "mercado": [{"id": 3, "freno": "PUJA"}]}]
    libro = M.el_libro_de_la_ronda([1, 2, 3, 9], None, filas)
    assert libro == {"ids": [1, 3], "de_donde": "libro_de_la_ronda.jsonl", "expuesto": 700}
    libro = M.el_libro_de_la_ronda([1, 2, 3, 9], {"2": 100, "77": 5}, filas)
    assert libro["ids"] == [2] and libro["de_donde"] == "la_ronda.json", libro
    # Conservar fuera de proteger.
    orden = {"proteger": [{"player_id": 1}, {"player_id": 2}], "fichar": [{"player_id": 5}],
             "conservar": [{"player_id": 2}, {"player_id": 3}]}
    assert M.la_orden_sin_proteger_conservar(orden) == {
        "conservados": [1, 2, 3, 5], "protegidos": [1, 5]}
    # La medida: una plantilla de mentira (la del cierre), con el banquillo
    # conservado; el cierre de antes es el de main (aqui, uno que no sabe
    # de dos pasadas: el de hoy sin conservados no cambia la regla).
    T = _T()
    plantilla = [{"id": p["id"], "name": p["name"], "position": p["position"]}
                 for p in T.PLANTILLA]
    datos = {
        "orden": {"proteger": [{"player_id": 9}],
                  "conservar": [{"player_id": pid} for pid in (11, 13, 14, 15, 16)]},
        "marcador": {"jornadas": {"x": {"escrito_en": "2026-10-15", "round_id": 1,
                                        "plantilla": plantilla,
                                        "once_editable": {"players": sorted(T.ONCE)}}}},
        "ronda": {"ids": [], "de_donde": "prueba", "expuesto": 0},
        "puntos": {str(p["id"]): [p["points"], 10, p["price"]] for p in T.PLANTILLA},
        "precios": {str(p["id"]): {"p": [p["price"]]} for p in T.PLANTILLA},
        "estados": {str(p["id"]): p.get("status") or "ok" for p in T.PLANTILLA},
        "saldo": 2_000_000, "plazo": "2026-10-16T21:00:00+02:00",
    }
    m = M.medir(datos, antes=cierre, horas=(30.0, 50.0), cajas=(-200_000,))
    filas = {(f["caja"], f["horas"]): f for f in m["filas"]}
    assert set(filas) == {(2_000_000, 30.0), (2_000_000, 50.0), (-200_000, 30.0),
                          (-200_000, 50.0)}, filas
    assert filas[(2_000_000, 30.0)]["hoy"] and filas[(2_000_000, 30.0)]["con"]["vender"] == []
    con = filas[(-200_000, 30.0)]["con"]
    assert con["segunda"]["se_venden"] is True and con["para_el_0"] == con["hasta_0"], con
    assert filas[(-200_000, 50.0)]["con"]["para_el_0"] == [], filas[(-200_000, 50.0)]
    assert m["protegidos"] == [9] and m["conservados"] == [9, 11, 13, 14, 15, 16], m
    texto = M.informe(m)
    assert "SIN el arreglo" in texto and "CON el arreglo" in texto and "(HOY)" in texto
    # LA CADENA (revision de la V6): por caja, 50 h y luego 30 h con lo
    # vendido a 50 h ya fuera, frente a 30 h directo.
    cadenas = {c["caja"]: c for c in m["encadenadas"]}
    assert set(cadenas) == {2_000_000, -200_000}, cadenas
    for c in cadenas.values():
        assert c["horas"] == [50.0, 30.0] and c["con"]["igual"] is True, c
        assert [v["horas"] for v in c["con"]["por_vuelta"]] == [50.0, 30.0], c
    assert cadenas[2_000_000]["con"]["vendidos"] == [], cadenas
    con = cadenas[-200_000]["con"]
    assert con["vendidos"] == con["directo"] and con["vendidos"], con
    assert con["caja_final"] == -200_000 + sum(int(p["price"] * 0.95) for p in T.PLANTILLA
                                               if p["id"] in con["vendidos"]), con
    assert "ENCADENADO 50 h -> 30 h" in texto and "IGUAL" in texto, texto
    # Un cierre de mentira que vende de mas en la primera vuelta: la cadena
    # vende al 11 a 50 h y al 13 a 30 h; directo a 30 h, solo al 13.

    class _DeMasEnLaPrimera:
        @staticmethod
        def decidir(**k):
            vendidos = k.get("vendidos") or {}
            quien = [11] if k["horas"] >= 40 else [13]
            return {"motivo": "EN_ROJO_SE_VENDE", "vender": quien, "once": {"ids": []},
                    "acciones": [{"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": p,
                                  "importe": 1_000 * p} for p in quien if p not in vendidos]}

    m = M.medir(datos, antes=_DeMasEnLaPrimera, horas=(30.0,), cajas=(-200_000,))
    sin = {c["caja"]: c for c in m["encadenadas"]}[-200_000]["sin"]
    assert sin["vendidos"] == [11, 13] and sin["directo"] == [13], sin
    assert sin["caja_final"] == -200_000 + 24_000 and sin["caja_directo"] == -200_000 + 13_000
    assert sin["igual"] is False, sin
    assert "DIFIERE" in M.informe(m), M.informe(m)
    # Sin el cierre de antes (un clon sin el commit), lo dice.
    m = M.medir(datos, antes=None, horas=(30.0,), cajas=())
    assert m["filas"][0]["sin"] is None and "no se pudo leer de git" in M.informe(m)
    assert m["encadenadas"][0]["sin"] is None, m["encadenadas"]
    # Sin cadena, ni la seccion.
    m = M.medir(datos, antes=cierre, horas=(30.0,), cajas=(), encadenado=())
    assert m["encadenadas"] == [] and "ENCADENADO" not in M.informe(m)


def test_la_medida_no_escribe_ni_llama_a_nadie():
    fuente = (RAIZ / "scripts" / "el_cierre_en_dos_pasadas.py").read_text(encoding="utf-8")
    for prohibido in ("requests", "urllib", "write_text", "open(", "BORDALAS_",
                      "biwenger.com", "api.github"):
        assert prohibido not in fuente, prohibido


# ============================================================
# 10. LA REVISION DE LA V6
# ============================================================

def _encadenado(T, horas, **k):
    """Las vueltas de `horas`, una tras otra: lo que acepta cada una pasa a
    `vendidos` de la siguiente. (lo vendido, la ultima decision)."""
    vendidos, d = {}, None
    for h in horas:
        d = _decidir(T, horas=h, vendidos=dict(vendidos), **k)
        for a in _ventas(d):
            vendidos.setdefault(a["player_id"], a["importe"])
    return vendidos, d


def _escrituras(d, pid) -> list:
    return [a["accion"] for a in d["acciones"] if a.get("player_id") == pid
            and a["accion"] in ("PONER_A_LA_VENTA", "ACEPTAR_OFERTA_DEL_COMPUTER", "NADA")]


# El portero: el P1 (1, el unico portero) y el D1 (2) son de la cartera y
# titulares del once escrito (su ultimo recurso), el B2 (14) tambien es de la
# cartera; conservados, el B1 (protegido), el lesionado (16) y los del once.
PORTERO = dict(saldo=-10_000_000, cartera=True, inventario={1, 2, 14},
               conservados={3, 7, 8, 10, 13, 16}, protegidos={9, 13}, once_escrito=None)
# El F2: sin conservados no se llega a 0 (el B1 y el B3 son conservados).
F2 = dict(saldo=-10_000_000, conservados={13, 15})


def test_encadenar_50_y_30_vende_lo_mismo_que_30_directo():
    """El bloqueante de la revision: la primera vuelta en rojo (a 40 h o mas)
    vendia todo lo que no es conservado, ultimo recurso de la cartera
    incluido (el portero), y a 30 h ademas al conservado. Ahora la cadena
    vende lo mismo que decidir solo a 30 h (y lo que se vende a 50 h, nada de
    conservar ni `para_el_0`)."""
    T = _T()
    for nombre, caso in (("portero", PORTERO), ("F2", F2)):
        caso = dict(caso)
        if "once_escrito" in caso:
            caso["once_escrito"] = set(T.ONCE)
        for objetivo in (0, 1_000_000):
            k = dict(caso, objetivo=objetivo)
            cadena, _ = _encadenado(T, (50.0, 30.0), **k)
            directo, d30 = _encadenado(T, (30.0,), **k)
            assert set(cadena) == set(directo), (nombre, objetivo, cadena, directo)
            assert sum(cadena.values()) == sum(directo.values()), (nombre, objetivo)
            d50 = _decidir(T, horas=50.0, **k)
            assert not set(a["player_id"] for a in _ventas(d50)) & k["conservados"], d50
            assert not any("para_el_0" in a for a in d50["acciones"]), d50["acciones"]
            assert d50["la_segunda_pasada"]["se_venden"] is False, d50["la_segunda_pasada"]
            assert "no se vende ya" in d50["la_segunda_pasada"]["motivo"], d50
            assert d30["la_segunda_pasada"]["se_venden"] is True, d30["la_segunda_pasada"]
            if nombre == "portero":
                # El unico portero, titular escrito, no se vende en ningun camino.
                assert 1 not in cadena and 1 not in directo, (objetivo, cadena)
    # Regla 24: sin el arreglo (un cierre que a 50 h vende sin contar con los
    # conservados de 30 h) el portero se vendia a 50 h; aqui la cartera
    # sigue siendo el ultimo recurso de la primera pasada a 30 h.
    d = _decidir(_T(), horas=30.0, **dict(PORTERO, once_escrito=set(T.ONCE), objetivo=0))
    assert d.get("ultimo_recurso") == [1, 2] and 2 in d["vender"], d


def test_el_once_rehecho_no_publica_al_relevo_apartado():
    """Se vende al F1 (10, de la cartera, conservado, en el once) y el once
    se rehace con el F2 (11), que era un relevo apartado: no se publica ni
    se vende. Igual si el relevo es conservado."""
    T = _T()
    k = dict(horas=30.0, saldo=-20_000_000, cartera=True, inventario={10},
             once_escrito=set(T.ONCE), objetivo=0, relevos={11})
    for conservados in ({10}, {10, 11}):
        d = _decidir(T, conservados=conservados, **k)
        assert d["once"]["sin_los_conservados_vendidos"] == [10], d["once"]
        assert 11 in d["once"]["ids"], d["once"]
        assert _escrituras(d, 11) == [], (conservados, d["acciones"])
        assert 11 not in d.get("relevos_aparte", []), d
        publicados = {a["player_id"] for a in d["acciones"]
                      if a["accion"] in ("PONER_A_LA_VENTA", "NADA")}
        assert not publicados & set(d["once"]["ids"]), (publicados, d["once"])


def test_si_ni_con_todos_se_llega_lo_dice():
    """Con solo el F1 conservado (de la cartera) no se llega a 0: el plan y
    el parte dicen que se vende a todos los que se pueden y lo que aun
    falta, no "el minimo que lo cubre"."""
    from src.actions import el_cierre_de_la_jornada as cierre

    T = _T()
    d = _decidir(T, horas=30.0, saldo=-20_000_000, cartera=True, inventario={10},
                 once_escrito=set(T.ONCE), objetivo=0, conservados={10})
    segunda = d["la_segunda_pasada"]
    falta = segunda["falta_con_conservados"]
    assert falta > 0 and d["motivo"] == "FALTA" and d["falta"] == falta, d
    assert segunda["se_venden"] is True and segunda["conservados"] == [10], segunda
    assert "el minimo que lo cubre" not in segunda["motivo"], segunda
    assert f"todos los que se pueden, y aun faltan {falta}" in segunda["motivo"], segunda
    plan = cierre._el_plan(d, {"dentro": True}, datetime(2026, 10, 16, 7, 0, tzinfo=timezone.utc))
    texto = "\n".join(cierre.el_parte({"motivo": d["motivo"], "decision": d, "plan": plan}))
    assert f"todos los que se pueden, y aun faltan {falta}" in texto, texto
    # Si llega, el de siempre.
    d = _decidir(T, horas=30.0, conservados={11, 13, 14, 15, 16})
    assert d["la_segunda_pasada"]["motivo"].endswith("el minimo que lo cubre"), d


def test_a_40_h_o_mas_se_publica_el_de_la_cartera():
    """El F1 (10, de la cartera, conservado, en el once) se venderia a menos
    de 40 h: a 48,9 h ya se publica (sin elegirlo ni aceptar su oferta); a
    38 h se acepta con `para_el_0`. Apagado, como siempre."""
    T = _T()
    k = dict(saldo=-20_000_000, cartera=True, inventario={10}, once_escrito=set(T.ONCE),
             objetivo=0, conservados={10})
    d = _decidir(T, horas=48.9, **k)
    assert _escrituras(d, 10) == ["PONER_A_LA_VENTA"], d["acciones"]
    poner = next(a for a in d["acciones"] if a["player_id"] == 10)
    assert poner["elegido"] is False and 10 not in d["vender"], poner
    assert d["la_segunda_pasada"]["se_publican"] == [10], d["la_segunda_pasada"]
    assert 10 in d["once"]["ids"], d["once"]
    # Ya publicado: ni se vuelve a publicar ni se acepta.
    d = _decidir(T, horas=48.9, en_venta={10}, **k)
    assert _escrituras(d, 10) == [], d["acciones"]
    d = _decidir(T, horas=38.0, **k)
    venta = [a for a in _ventas(d) if a["player_id"] == 10]
    assert venta and venta[0]["para_el_0"] is True, d["acciones"]
    # Del banquillo, nada nuevo: ya se publicaban.
    d = _decidir(T, horas=48.9, conservados={13, 15}, saldo=-10_000_000, objetivo=0)
    assert "se_publican" not in d["la_segunda_pasada"], d["la_segunda_pasada"]


def test_el_relevo_primero():
    """(a) El F2 (11) es un relevo que no es conservado: a 30 h no se puede
    vender, pero a menos de 20 h si, y lo que cubre no lo cubre un
    conservado. (b) El F1 (10), de la cartera, conservado y relevo: solo a
    menos de 20 h."""
    T = _T()
    k = dict(relevos={11}, conservados={13, 15}, objetivo=0)
    d = _decidir(T, horas=30.0, saldo=-9_000_000, **k)
    assert not {a["player_id"] for a in _ventas(d)} & {13, 15}, d
    assert not any(a.get("para_el_0") for a in d["acciones"]), d["acciones"]
    segunda = d["la_segunda_pasada"]
    assert segunda["se_venden"] is False and segunda["relevo_primero"] == [11], segunda
    assert "no se vende a ningun conservado" in segunda["motivo"], segunda
    d = _decidir(T, horas=15.0, saldo=-9_000_000, **k)
    assert sorted(d["vender"]) == [11, 14, 16] and d["falta"] == 0, d
    # Si el relevo cubre solo una parte, el conservado cubre el resto (el B3,
    # no el B1), y la cadena 30 h -> 15 h vende lo mismo que 15 h directo.
    d = _decidir(T, horas=30.0, saldo=-9_700_000, **k)
    assert d["la_segunda_pasada"]["conservados"] == [15], d["la_segunda_pasada"]
    assert 13 not in d["vender"], d
    cadena, _ = _encadenado(T, (30.0, 15.0), saldo=-9_700_000, **k)
    directo, _ = _encadenado(T, (15.0,), saldo=-9_700_000, **k)
    assert set(cadena) == set(directo) and 13 not in cadena, (cadena, directo)
    # (b)
    k = dict(cartera=True, inventario={7, 8, 10}, relevos={9, 10}, conservados={10},
             once_escrito=set(T.ONCE), saldo=-15_000_000, objetivo=0)
    d = _decidir(T, horas=30.0, **k)
    assert 10 not in d["vender"] and 10 in d["once"]["ids"], d
    assert _escrituras(d, 10) == [], d["acciones"]
    assert "a menos de 20 h, tambien los relevos conservados [10]" in \
        d["la_segunda_pasada"]["motivo"], d["la_segunda_pasada"]
    d = _decidir(T, horas=15.0, **k)
    assert d["la_segunda_pasada"]["niveles"] == ["relevos"], d["la_segunda_pasada"]
    assert 10 in d["ultimo_recurso_relevo"] and 10 not in d["once"]["ids"], d
    assert [a["para_el_0"] for a in _ventas(d) if a["player_id"] == 10] == [True], d


# ============================================================

def medir(ruta=None) -> None:
    """La huella de la bateria con el `decidir` del modulo en `ruta` (el de
    main) o, sin ruta, con el de este arbol."""
    if ruta:
        spec = importlib.util.spec_from_file_location("el_cierre_de_main", ruta)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
    else:
        from src.actions import el_cierre_de_la_jornada as modulo
    print(f"Python {sys.version_info[:2]}: {_huella(modulo.decidir)}")


def main() -> int:
    if "--medir" in sys.argv:
        i = sys.argv.index("--medir")
        medir(sys.argv[i + 1] if len(sys.argv) > i + 1 else None)
        return 0
    pruebas = [(n, f) for n, f in sorted(globals().items())
               if n.startswith("test_") and callable(f)]
    fallos = 0
    for nombre, prueba in pruebas:
        try:
            prueba()
            print(f"OK   {nombre}")
        except Exception as error:                  # noqa: BLE001
            fallos += 1
            print(f"FALLA {nombre}: {type(error).__name__}: {error}"[:2000])
    print("=" * 60)
    print(f"{len(pruebas) - fallos}/{len(pruebas)} en verde")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
