"""
EL CIERRE DEJA EL COLCHON (12/12/2026, `BORDALAS_EL_CIERRE_DEJA_EL_COLCHON`).
Guardias del objetivo de caja de `src/actions/el_cierre_de_la_jornada.py`.

POR QUE

    La regla de la casa: al primer partido de la ronda, caja (saldo menos
    las pujas vivas) >= 1.000.000. El cierre apuntaba a >= 0. Con la
    cartera y la ronda encendidas, la ronda compra a credito hasta el
    jueves 21:07 y el que cuadra la caja es el cierre: dejaba la ronda en
    0,3-0,9 M en 4 de cada 10 simulaciones de la J17.

QUE SE COMPRUEBA

    1. Apagado (quitado, "", "0") y con `objetivo=0`, el cierre de hoy
       letra a letra: la salida de `decidir` en las situaciones de las
       guardias del cierre y la de `correr` de punta a punta (su salida,
       el plan que escribe, su parte, lo que manda al escritor y los
       libros), medidas con el codigo de version-2212 ANTES del cambio.
    2. Puesto, caja 0,5 M dentro de la ventana: deficit 0,5 M, vende del
       banquillo y dice BAJO_EL_COLCHON.
    3. El borde: caja 1.000.000 justos, EN_POSITIVO y no vende.
    4. A 39 h: con -0,3 M y una puja de la ronda de 2 M, la retira y no
       vende; con una de 0,5 M, la retira y aun vende hasta 1 M.
    5. Con la cartera: caja 0,4 M y lo de la ronda en el once escrito:
       sale del once del cierre (y es el ultimo recurso si el banquillo no
       llega).
    6. El suelo a menos de 20 h: con la caja en +0,5 M sigue el 90 %; con
       -0,5 M, la que haya, solo mientras la caja siga por debajo de 0.
    7. Yamal (26271) y los protegidos no se eligen nunca.
    8. El lector: "1", "", quitado y un entorno que lanza.
    9. `correr` pasa el objetivo solo con el interruptor (espia).
   10. Se adopta solo con la caja en >= objetivo.
   11. EL SEGURO: si con el objetivo `decidir` da ERROR, se vuelve a
       decidir con 0 y vale esa; el plan lo dice (`objetivo_caido`).
   12. Nace apagado, un solo lector, su frase en el tablon, en la verja y
       NO en el YAML.

Todo con los datos de mentira de `test_el_cierre_de_la_jornada_v1` (la
liga de 10, la J9 del viernes 16/10 a las 21:00 y la plantilla de 16). Sin
red y sin `data/`: el plan, la orden y los libros van a carpetas temporales
y el escritor es de mentira. Cada prueba quita TODOS los `BORDALAS_*` (y
`GITHUB_RUN_ID`) y pone solo los suyos (doctrina 104).

    python -m src.analysis.test_el_cierre_deja_el_colchon_v1
    python -m src.analysis.test_el_cierre_deja_el_colchon_v1 --huella
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import types

from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.actions import el_cierre_de_la_jornada as cierre       # noqa: E402
from src.analysis import test_el_cierre_de_la_jornada_v1 as c    # noqa: E402
from src.analysis.el_calendario_de_puntos import contexto        # noqa: E402


ENV = "BORDALAS_EL_CIERRE_DEJA_EL_COLCHON"
ENV_CIERRE = "BORDALAS_EL_CIERRE_DE_LA_JORNADA"
ENV_ORDEN = "BORDALAS_LA_ORDEN_DEL_GESTOR"
ENV_CARTERA = "BORDALAS_LA_CARTERA"
COLCHON = 1_000_000

AHORA = c.AHORA                                                   # mie 14/10 20:07, a 48,9 h
LUNES = datetime(2026, 10, 12, 10, 7, tzinfo=timezone.utc)        # a 105 h: fuera
JUEVES = datetime(2026, 10, 15, 5, 15, tzinfo=timezone.utc)       # jue 07:15, a 37,75 h
VIERNES = datetime(2026, 10, 16, 5, 15, tzinfo=timezone.utc)      # vie 07:15, a 13,75 h
MARTES = datetime(2026, 10, 20, 10, 0, tzinfo=timezone.utc)       # el aplazado, a 32 h


class _Entorno:
    """
    Dentro del `with`, NINGUN `BORDALAS_*` (ni `GITHUB_RUN_ID`) salvo los
    que se pasan con valor; al salir, el entorno de antes tal cual. Los de
    produccion que pone la verja (la cartera, la orden, el modo seguro...)
    o el `--con` no deciden lo que se mide aqui (doctrina 104).
    """

    def __init__(self, valores=None, **mas):
        todos = {**dict(valores or {}), **mas}
        self.valores = {k: v for k, v in todos.items() if v is not None}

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


class _Escritor:
    """El escritor de mentira: apunta cada llamada (metodo y argumentos)."""

    llamadas: list = []

    def _ok(self, que, k):
        type(self).llamadas.append([que, dict(k)])
        return {"sent": True, "success": True, "http_status": 200}

    def accept_offer(self, **k):
        return self._ok("accept_offer", k)

    def list_player_for_sale(self, **k):
        return self._ok("list_player_for_sale", k)

    def cancel_bid(self, **k):
        return self._ok("cancel_bid", k)

    def place_bid(self, **k):
        return self._ok("place_bid", k)


class _Roto:
    def __init__(self):
        raise RuntimeError("login")


# ------------------------------------------------------------------
# LA HUELLA
# ------------------------------------------------------------------

def _normal(x):
    """Lo mismo, con los conjuntos ordenados y las claves en texto: la
    huella no depende de PYTHONHASHSEED."""
    if isinstance(x, dict):
        return {str(k): _normal(v) for k, v in x.items()}
    if isinstance(x, (set, frozenset)):
        return sorted((_normal(v) for v in x),
                      key=lambda v: json.dumps(v, sort_keys=True, default=repr))
    if isinstance(x, (list, tuple)):
        return [_normal(v) for v in x]
    if isinstance(x, datetime):
        return x.isoformat()
    if isinstance(x, Path):
        return str(x)
    return x


def _huella(cosa) -> str:
    crudo = json.dumps(_normal(cosa), sort_keys=True, ensure_ascii=False, default=repr)
    return hashlib.sha256(crudo.encode("utf-8")).hexdigest()


def _resumen(huellas) -> str:
    return hashlib.sha256("".join(huellas).encode("ascii")).hexdigest()


# ------------------------------------------------------------------
# LA BATERIA: las situaciones de las guardias del cierre
# ------------------------------------------------------------------

_PUJAS_39 = {500: {"offer_id": 9, "amount": 1_200_000},
             600: {"offer_id": 61, "amount": 1_500_000},
             601: {"offer_id": 62, "amount": 400_000}}
_OFERTAS = {13: {"offer_id": 77, "amount": 3_700_000},
            15: {"offer_id": 78, "amount": 400_000},
            10: {"offer_id": 79, "amount": 9_000_000},
            9: {"offer_id": 80, "amount": 30_000_000},
            11: {"offer_id": 81, "amount": 3_100_000}}
_ONCE_DUDA = [({**p, "status": "doubt", "price": 9_000_000} if p["id"] == 10 else dict(p))
              for p in c.PLANTILLA if p["id"] in c.ONCE]
_ROJO = dict(saldo=0, pujas={500: {"offer_id": 9, "amount": 20_000_000}})


def _decisiones() -> dict:
    """{nombre: kwargs de `c._d`}: lo que ya miden las guardias del cierre,
    y la franja nueva (caja entre 0 y 1 M), que hoy es EN_POSITIVO."""
    return {
        "en_rojo": {},
        "en_positivo": dict(saldo=10_000_000, protegidos={9, 15}, en_venta={14},
                            ofertas={13: {"offer_id": 77, "amount": 4_000_000},
                                     10: {"offer_id": 78, "amount": 9_000_000}}),
        "falta": dict(_ROJO),
        "retira_a_30h": dict(horas=30, pujas=_PUJAS_39, especulativas={600, 601}),
        "retira_una_a_30h": dict(horas=30, pujas={**_PUJAS_39, 500: {"offer_id": 9,
                                                                     "amount": 500_000}},
                                 especulativas={600, 601}),
        "no_retira_a_50h": dict(horas=50, pujas=_PUJAS_39, especulativas={600, 601}),
        "ofertas_a_48h": dict(ofertas=_OFERTAS, en_venta={13, 15, 11}),
        "ofertas_a_15h": dict(ofertas=_OFERTAS, en_venta={13, 15, 11}, horas=15),
        "vendido_en_la_vuelta": dict(ofertas=_OFERTAS, vendidos={13: 3_700_000}),
        "titular_en_duda": dict(plantilla=_ONCE_DUDA, horas=15,
                                ofertas={10: {"offer_id": 79, "amount": 8_000_000}},
                                once_escrito=c.ONCE, protegidos=set()),
        "titular_lesionado": dict(plantilla=[{**p, "status": "injured"} if p["id"] == 10
                                             else p for p in _ONCE_DUDA],
                                  horas=15, ofertas={10: {"offer_id": 79,
                                                          "amount": 8_000_000}},
                                  once_escrito=c.ONCE, protegidos=set()),
        "sin_once_escrito": dict(plantilla=_ONCE_DUDA, horas=15,
                                 ofertas={10: {"offer_id": 79, "amount": 8_000_000}},
                                 protegidos=set()),
        "adopta_en_positivo": dict(saldo=10_000_000, inventario={12}, once_escrito=c.ONCE),
        "no_adopta_en_rojo": dict(inventario={12}, once_escrito=c.ONCE),
        "no_adopta_fuera_del_escrito": dict(saldo=10_000_000, inventario={12},
                                            once_escrito=(c.ONCE - {12}) | {11}),
        "cartera_en_rojo": dict(inventario={12}, once_escrito=(c.ONCE - {12}) | {11},
                                cartera=True),
        "cartera_ultimo_recurso": dict(_ROJO, inventario={12}, once_escrito=c.ONCE,
                                       cartera=True),
        "cartera_en_positivo": dict(saldo=10_000_000, inventario={12}, once_escrito=c.ONCE,
                                    cartera=True),
        "relevo_a_15h": dict(_ROJO, horas=15, relevos={11}),
        "relevo_a_30h": dict(_ROJO, horas=30, relevos={11}),
        "sin_cobrar": dict(saldo=5_500_000, inventario={12}, once_escrito=c.ONCE,
                           sin_cobrar=800_000),
        "no_vender_y_se_van": dict(se_van={10}, no_vender={10, 13}),
        "yamal_sin_protegidos": dict(protegidos=set(), intocables=set(), horas=15,
                                     saldo=-30_000_000,
                                     ofertas={9: {"offer_id": 80, "amount": 30_000_000}}),
        "aplazado": dict(ctx=contexto(c.STATUS, c.CAL_CON_APLAZADO, MARTES, 12), horas=32.0),
        # La franja del colchon: hoy, EN_POSITIVO y solo publica.
        "caja_medio_millon": dict(saldo=5_500_000, ofertas=_OFERTAS, en_venta={13, 15, 11}),
        "caja_medio_millon_a_15h": dict(saldo=5_500_000, horas=15, ofertas=_OFERTAS,
                                        en_venta={13, 15, 11}),
        "caja_un_millon": dict(saldo=6_000_000),
        "retira_con_caja_positiva_a_30h": dict(horas=30, saldo=1_900_000,
                                               pujas={600: {"offer_id": 61,
                                                            "amount": 1_000_000}},
                                               especulativas={600}),
        "fuera_de_la_ventana": dict(horas=70, saldo=-20_000_000),
        "sin_saldo": dict(saldo=None),
    }


def _orden(carpeta, **datos) -> Path:
    ruta = Path(carpeta) / "orden.json"
    ruta.write_text(json.dumps({"caduca": "2026-11-30T23:59:00+01:00", **datos}))
    return ruta


def _correr(carpeta, *, ahora=AHORA, saldo=1_000_000, pujas=((9, 500, 5_000_000),),
            ofertas=(), once_escrito=(), plantilla=None, v10=None, libros=None,
            libros_rutas=None, orden=None, escritor=_Escritor):
    """`correr` de punta a punta con la foto y el panel de mentira; lo que
    sale, el plan que escribe, lo que manda al escritor y su parte."""
    plantilla = c.PLANTILLA if plantilla is None else plantilla
    plan = Path(carpeta) / "el_cierre.json"
    _Escritor.llamadas = []
    r = cierre.correr(
        status=c._status_con(plantilla, once_escrito),
        snapshot=c._foto_con(pujas=list(pujas), ofertas=list(ofertas), saldo=saldo,
                             plantilla=plantilla),
        v10=v10 or {}, libros=libros, libros_rutas=libros_rutas, calendario=c.CAL,
        orden_ruta=orden or (Path(carpeta) / "no_hay_orden.json"),
        escritor_factory=escritor, ahora=ahora, plan_ruta=plan)
    return {"salida": r, "plan": plan.read_text(encoding="utf-8") if plan.exists() else None,
            "escritor": list(_Escritor.llamadas), "parte": cierre.el_parte(r)}


def _corridas() -> dict:
    """{nombre: (interruptores, funcion(carpeta))}: `correr` de punta a punta."""

    def apagado(d):
        return _correr(d)

    def de_punta_a_punta(d):
        orden = _orden(d, fichar=[{"player_id": 500, "nombre": "Fichaje", "puja": 5_000_000}],
                       proteger=[{"player_id": 9, "nombre": "Yamal"}],
                       vender_si_ficha={"jugadores": [
                           {"player_id": 16, "nombre": "Lesionado", "suelo": 1,
                            "si_esta": 500}]})
        v10 = {"timestamp": AHORA.isoformat(),
               "ronda": {"hechas": [{"accion": "PUJAR", "player_id": 700,
                                     "importe": 300_000, "exito": True}]},
               "orden_del_gestor": {"hechas": [{"accion": "ACEPTAR_OFERTA_DEL_COMPUTER",
                                                "player_id": 14, "importe": 900_000,
                                                "exito": True}]}}
        return _correr(d, ofertas=[(77, 13, 3_700_000)], v10=v10, orden=orden,
                       libros={"ronda": {"700": 300_000}, "chollos": {}, "mejora": {}})

    def conservar(d):
        orden = _orden(d, proteger=[{"player_id": 9, "nombre": "Yamal"}],
                       conservar=[{"player_id": 13, "nombre": "B1"},
                                  {"player_id": 11, "nombre": "F2"}])
        once = [dict(p) for p in c.PLANTILLA if p["id"] in c.ONCE | {11, 13}]
        return _correr(d, ofertas=[(77, 13, 3_700_000), (81, 11, 3_100_000)], plantilla=once,
                       once_escrito=c.ONCE | {11}, orden=orden, libros={})

    def adopta_de_sus_ficheros(d):
        rutas = {k: Path(d) / f"{k}.json" for k in ("ronda", "chollos", "mejora",
                                                     "vuelta_mejora")}
        rutas["ronda"].write_text(json.dumps({"14": 900_000, "700": 300_000}))
        rutas["chollos"].write_text(json.dumps({"12": 2_500_000}))
        rutas["mejora"].write_text(json.dumps({}))
        salida = _correr(d, saldo=10_000_000, once_escrito=c.ONCE, libros_rutas=rutas)
        salida["libros"] = {k: rutas[k].read_text() for k in ("ronda", "chollos")}
        return salida

    def en_el_colchon(d):
        # Caja 0,5 M: hoy EN_POSITIVO, solo publica (y adopta a F3).
        return _correr(d, saldo=5_500_000, ofertas=[(77, 13, 3_700_000), (78, 15, 450_000)],
                       once_escrito=c.ONCE,
                       libros={"ronda": {}, "chollos": {"12": 2_500_000}, "mejora": {}})

    def en_rojo_con_la_cartera(d):
        return _correr(d, saldo=4_600_000, ofertas=[(77, 13, 3_700_000), (82, 12, 2_900_000)],
                       once_escrito=c.ONCE,
                       libros={"ronda": {"12": 2_500_000}, "chollos": {}, "mejora": {}})

    def retira_a_37h(d):
        return _correr(d, ahora=JUEVES, saldo=200_000,
                       pujas=((61, 600, 500_000),), ofertas=[(78, 15, 450_000)],
                       libros={"ronda": {"600": 500_000}, "chollos": {}, "mejora": {}})

    def a_13h_bajo_el_suelo(d):
        return _correr(d, ahora=VIERNES, saldo=5_500_000,
                       ofertas=[(77, 13, 3_000_000), (78, 15, 300_000), (83, 14, 700_000)],
                       libros={"ronda": {}, "chollos": {}, "mejora": {}})

    def fuera_de_la_ventana(d):
        return _correr(d, ahora=LUNES, libros={})

    def error_del_escritor(d):
        return _correr(d, libros={}, escritor=_Roto)

    con_cierre = {ENV_CIERRE: "1"}
    return {
        "apagado": ({}, apagado),
        "de_punta_a_punta": ({**con_cierre, ENV_ORDEN: "1"}, de_punta_a_punta),
        "conservar": ({**con_cierre, ENV_ORDEN: "1"}, conservar),
        "adopta_de_sus_ficheros": (con_cierre, adopta_de_sus_ficheros),
        "en_el_colchon": (con_cierre, en_el_colchon),
        "en_rojo_con_la_cartera": ({**con_cierre, ENV_CARTERA: "1"}, en_rojo_con_la_cartera),
        "retira_a_37h": (con_cierre, retira_a_37h),
        "a_13h_bajo_el_suelo": (con_cierre, a_13h_bajo_el_suelo),
        "fuera_de_la_ventana": (con_cierre, fuera_de_la_ventana),
        "error_del_escritor": (con_cierre, error_del_escritor),
    }


def la_bateria(colchon=None, objetivo=None) -> dict:
    """
    {situacion: huella}. `colchon`, el valor del interruptor (None:
    quitado). `objetivo`, si no es None, se pasa a `decidir` tal cual.
    """
    huellas = {}
    with _Entorno({ENV: colchon}):
        for nombre, k in _decisiones().items():
            if objetivo is not None:
                k = {**k, "objetivo": objetivo}
            huellas[f"decidir/{nombre}"] = _huella(c._d(**k))
    for nombre, (interruptores, funcion) in _corridas().items():
        with _Entorno({**interruptores, ENV: colchon}), tempfile.TemporaryDirectory() as d:
            huellas[f"correr/{nombre}"] = _huella(funcion(d))
    return huellas


# La huella de la bateria con el cierre de version-2212 (2a3c6fd7) ANTES de
# este cambio, el 12/12/2026: sha256 de todas las huellas seguidas, en el
# orden de la bateria (`_resumen`). Apagado tiene que salir la misma, letra
# a letra, en cada version de Python de la verja. Medida en las dos con
# PYTHONHASHSEED 0 y 7: la misma (los conjuntos se ordenan antes de la
# huella, `_normal`). Si algun dia se cambia el cierre A PROPOSITO, se
# rehace con el interruptor quitado (`--huella`) y se dice en el commit.
HUELLA_DE_HOY = "1b82df04dd30f36d614f959e907f1d21dd8158d2544a1896865a8e5457fb04b5"
HUELLAS_DE_HOY = {
    (3, 11): HUELLA_DE_HOY,
    (3, 13): HUELLA_DE_HOY,
}


def _d(**k):
    """`decidir` con los datos del cierre, sin ningun interruptor puesto."""
    with _Entorno():
        return c._d(**k)


def _on(**k):
    return _d(objetivo=COLCHON, **k)


def _acciones(d, accion=None):
    return [(a["accion"], a["player_id"]) for a in d["acciones"]
            if accion is None or a["accion"] == accion]


def _cobro(pid, plantilla=None):
    return int(next(p["price"] for p in (plantilla or c.PLANTILLA) if p["id"] == pid) * 0.95)


# ------------------------------------------------------------------
# 1. APAGADO, EL CIERRE DE HOY LETRA A LETRA
# ------------------------------------------------------------------

def test_apagado_es_el_cierre_de_hoy_letra_a_letra():
    esperada = HUELLAS_DE_HOY.get(tuple(sys.version_info[:2]))
    assert esperada is not None, f"sin huella medida para Python {sys.version_info[:2]}"
    hoy = la_bateria()
    assert len(hoy) == len(_decisiones()) + len(_corridas())
    assert _resumen(hoy.values()) == esperada, _resumen(hoy.values())
    # Puesto a "", "0" o "no", lo mismo. Y `decidir(objetivo=0)` a mano, lo mismo.
    for valor in ("", "0", "no"):
        assert la_bateria(valor) == hoy, valor
    assert la_bateria(objetivo=0) == hoy
    # Con 0, ni la clave; ni en el plan.
    assert "objetivo" not in _d() and "objetivo" not in _d(objetivo=0)
    assert "objetivo" not in cierre._el_plan(_d(), {}, AHORA)


# ------------------------------------------------------------------
# 2-3. LA CAJA ENTRE 0 Y 1 M, Y EL BORDE
# ------------------------------------------------------------------

def test_puesto_con_medio_millon_vende_del_banquillo():
    # Saldo 5,5 M y la puja de la orden de 5 M: caja +0,5 M a 48,9 h.
    k = dict(saldo=5_500_000, ofertas={13: {"offer_id": 77, "amount": 3_700_000}},
             en_venta={13})
    hoy = _d(**k)
    assert hoy["motivo"] == "EN_POSITIVO" and hoy["deficit"] == 0 and hoy["vender"] == [], hoy
    d = _on(**k)
    assert d["objetivo"] == COLCHON and d["caja"] == d["caja_tras_cancelar"] == 500_000, d
    assert d["deficit"] == 500_000 and d["falta"] == 0, d
    assert d["vender"] and set(d["vender"]) <= c.BANQUILLO, d["vender"]
    assert not set(d["vender"]) & c.ONCE
    assert sum(_cobro(p) for p in d["vender"]) >= 500_000, d["vender"]
    # Aun por debajo del colchon (las ventas no se han cobrado): no es
    # EN_POSITIVO ni EN_ROJO.
    assert d["motivo"] == "BAJO_EL_COLCHON", d["motivo"]
    # Con oferta desde el 90 %, se cobra (B1: 3,7 M de 4 M).
    assert ("ACEPTAR_OFERTA_DEL_COMPUTER", 13) in _acciones(d), d["acciones"]
    # Y llega: la proyectada, en el colchon.
    assert d["caja_proyectada"] >= COLCHON, d["caja_proyectada"]


def test_el_borde_un_millon_justo_no_vende():
    ofertas = {13: {"offer_id": 77, "amount": 3_700_000}, 15: {"offer_id": 78,
                                                                 "amount": 475_000}}
    d = _on(saldo=6_000_000, ofertas=ofertas, en_venta={13, 15})
    assert d["caja"] == COLCHON and d["motivo"] == "EN_POSITIVO", d
    assert d["deficit"] == 0 and d["vender"] == [] and d["falta"] == 0, d
    assert _acciones(d, "ACEPTAR_OFERTA_DEL_COMPUTER") == [], d["acciones"]
    # Un euro menos: deficit de 1 y BAJO_EL_COLCHON.
    d = _on(saldo=5_999_999, ofertas=ofertas, en_venta={13, 15})
    assert d["deficit"] == 1 and d["motivo"] == "BAJO_EL_COLCHON" and d["vender"], d


def test_los_motivos():
    # Solo B3 (0,475 M) se puede vender: el resto, protegido.
    solo_b3 = dict(protegidos={9, 11, 13, 14, 16})
    # En rojo y las ventas llegan al objetivo: EN_ROJO_SE_VENDE.
    d = _on(saldo=4_500_000)
    assert d["caja"] == -500_000 and d["falta"] == 0 and d["motivo"] == "EN_ROJO_SE_VENDE", d
    # En rojo, llega a 0 pero no al colchon: BAJO_EL_COLCHON (falta, para el
    # objetivo: 1,2 M - 0,475 M).
    d = _on(saldo=4_800_000, **solo_b3)
    assert d["caja"] == -200_000 and d["vender"] == [15], d
    assert d["falta"] == 1_200_000 - _cobro(15) and d["motivo"] == "BAJO_EL_COLCHON", d
    # Ni a 0: FALTA (lo que falta para 0 es `falta` - `objetivo`).
    d = _on(saldo=3_000_000, **solo_b3)
    assert d["motivo"] == "FALTA" and d["falta"] - COLCHON == 2_000_000 - _cobro(15), d
    assert _d(saldo=3_000_000, **solo_b3)["motivo"] == "FALTA"
    # En positivo y sin nada que vender: BAJO_EL_COLCHON, no FALTA.
    d = _on(saldo=5_300_000, protegidos={9, 11, 13, 14, 15, 16})
    assert d["motivo"] == "BAJO_EL_COLCHON" and d["falta"] == 700_000, d
    assert _d(saldo=5_300_000, protegidos={9, 11, 13, 14, 15, 16})["motivo"] == "EN_POSITIVO"
    # Su parte lo dice.
    r = {"motivo": d["motivo"], "decision": d, "plan": cierre._el_plan(d, {}, AHORA)}
    parte = "\n".join(cierre.el_parte(r))
    assert "El colchon: la caja tiene que quedar en >= 1.000.000" in parte, parte
    assert "FALTA 700.000 para el colchon de 1.000.000" in parte, parte


# ------------------------------------------------------------------
# 4. A 39 H: LAS PUJAS DE LA RONDA
# ------------------------------------------------------------------

def test_a_39_horas_retira_la_puja_de_la_ronda_hasta_el_colchon():
    puja = lambda importe: {600: {"offer_id": 61, "amount": importe}}     # noqa: E731
    # -0,3 M con una puja de la ronda de 2 M: la retira (+1,7 M) y no vende.
    d = _on(horas=39, saldo=1_700_000, pujas=puja(2_000_000), especulativas={600})
    assert d["caja"] == -300_000 and d["cancelar"] == [600], d
    assert d["caja_tras_cancelar"] == 1_700_000 and d["vender"] == [], d
    assert d["motivo"] == "EN_POSITIVO_RETIRANDO_PUJAS", d["motivo"]
    assert _acciones(d, "ACEPTAR_OFERTA_DEL_COMPUTER") == []
    # -0,3 M con una de 0,5 M: la retira (+0,2 M) y aun vende hasta 1 M.
    d = _on(horas=39, saldo=200_000, pujas=puja(500_000), especulativas={600})
    assert d["cancelar"] == [600] and d["caja_tras_cancelar"] == 200_000, d
    assert d["deficit"] == 800_000 and d["vender"] and d["falta"] == 0, d
    assert sum(_cobro(p) for p in d["vender"]) >= 800_000
    assert d["motivo"] == "BAJO_EL_COLCHON", d["motivo"]
    # Hoy, la retira y para en 0.
    hoy = _d(horas=39, saldo=200_000, pujas=puja(500_000), especulativas={600})
    assert hoy["cancelar"] == [600] and hoy["vender"] == [], hoy
    assert hoy["motivo"] == "EN_POSITIVO_RETIRANDO_PUJAS"
    # En +0,5 M con una de 1 M: hoy no la toca; con el colchon, la retira
    # y lo dice.
    k = dict(horas=39, saldo=1_500_000, pujas=puja(1_000_000), especulativas={600})
    assert _d(**k)["cancelar"] == []
    d = _on(**k)
    assert d["cancelar"] == [600] and d["motivo"] == "EN_POSITIVO_RETIRANDO_PUJAS", d
    motivo = next(a["motivo"] for a in d["acciones"] if a["accion"] == "CANCELAR_PUJA")
    assert motivo.startswith("bajo el colchon de 1000000 a 39.0 h"), motivo
    # A mas de 40 h, nunca (se vende para cubrirla, como siempre).
    assert _on(**{**k, "horas": 41})["cancelar"] == []
    # La de la orden (no especulativa) tampoco.
    assert _on(**{**k, "especulativas": set()})["cancelar"] == []


# ------------------------------------------------------------------
# 5. CON LA CARTERA
# ------------------------------------------------------------------

def test_con_la_cartera_lo_de_la_ronda_sale_del_once_y_es_el_ultimo_recurso():
    # Caja +0,4 M y F3 (12), de la ronda, en el once del cierre y en el
    # escrito. Hoy: en positivo, se queda y se adopta.
    k = dict(saldo=5_400_000, inventario={12}, once_escrito=c.ONCE, cartera=True)
    hoy = _d(**k)
    assert 12 in hoy["once"]["ids"] and hoy["adoptar"] == [12], hoy
    # Con el colchon: deficit 0,6 M, sale del once del cierre (no se adopta)
    # y el banquillo lo cubre.
    d = _on(**k)
    assert d["deficit"] == 600_000 and d["once"].get("sin_la_cartera"), d["once"]
    assert 12 not in d["once"]["ids"] and d["adoptar"] == [], d
    assert 12 not in d["vender"] and 12 in d["titulares_que_no_se_venden"], d
    # Con el banquillo protegido (solo B3, 0,475 M), es el ultimo recurso.
    d = _on(protegidos={9, 11, 13, 14, 16}, **k)
    assert d.get("ultimo_recurso") == [12] and 12 in d["vender"], d
    assert 12 not in d["titulares_que_no_se_venden"] and d["falta"] == 0, d
    # Hoy, con ese banquillo, ni lo toca.
    hoy = _d(protegidos={9, 11, 13, 14, 16}, **k)
    assert "ultimo_recurso" not in hoy and hoy["vender"] == [] and hoy["adoptar"] == [12]


# ------------------------------------------------------------------
# 6. EL SUELO A MENOS DE 20 H
# ------------------------------------------------------------------

_BAJAS = {11: {"offer_id": 81, "amount": 2_000_000}, 13: {"offer_id": 77, "amount": 3_000_000},
          14: {"offer_id": 83, "amount": 600_000}, 15: {"offer_id": 78, "amount": 300_000},
          16: {"offer_id": 86, "amount": 4_000_000}}


def _suelos(d):
    return {a["player_id"]: a["suelo"] for a in d["acciones"]
            if a["accion"] == "ACEPTAR_OFERTA_DEL_COMPUTER"}


def test_a_menos_de_20_horas_el_suelo_sigue_en_el_90_si_la_caja_esta_en_positivo():
    publicados = set(_BAJAS)
    # +0,5 M a 15 h, ofertas todas bajo el 90 %: no se malvende por el colchon.
    d = _on(horas=15, saldo=5_500_000, ofertas=_BAJAS, en_venta=publicados)
    assert d["vender"] and _suelos(d) == {}, d["acciones"]
    for pid in d["vender"]:
        nada = [a for a in d["acciones"] if a["player_id"] == pid]
        assert [a["accion"] for a in nada] == ["NADA"] and "90 %" in nada[0]["motivo"], nada
    # -0,5 M a 15 h: la que haya (suelo 0), como siempre.
    d = _on(horas=15, saldo=4_500_000, ofertas=_BAJAS, en_venta=publicados)
    assert d["caja_tras_cancelar"] == -500_000 and _suelos(d), d["acciones"]
    assert set(_suelos(d).values()) == {0}, _suelos(d)
    # A 25 h, en rojo, el 90 % de siempre.
    assert _suelos(_on(horas=25, saldo=4_500_000, ofertas=_BAJAS, en_venta=publicados)) == {}


def test_a_cualquier_precio_solo_hasta_llegar_a_0():
    # Solo B2 (14, 1 M) y B3 (15, 0,5 M). Caja -0,2 M a 15 h: con el colchon
    # el deficit es 1,2 M y se eligen los dos; las dos ofertas, bajo el 90 %.
    k = dict(horas=15, saldo=4_800_000, protegidos={9, 11, 13, 16}, en_venta={14, 15},
             ofertas={14: {"offer_id": 83, "amount": 600_000},
                      15: {"offer_id": 78, "amount": 300_000}})
    d = _on(**k)
    assert sorted(d["vender"]) == [14, 15] and d["deficit"] == 1_200_000, d
    # B2 a lo que haya (-0,2 M + 0,6 M = +0,4 M); B3 ya solo seria colchon:
    # al 90 % (450.000), y su oferta de 300.000 no llega.
    assert _suelos(d) == {14: 0}, d["acciones"]
    nada = next(a for a in d["acciones"] if a["player_id"] == 15)
    assert nada["accion"] == "NADA", nada
    # Lo que se cobra desde el 90 % cuenta primero: con la de B3 en 460.000
    # (+0,26 M), la de B2 bajo el 90 % ya no se acepta.
    k["ofertas"] = {**k["ofertas"], 15: {"offer_id": 78, "amount": 460_000}}
    d = _on(**k)
    assert _suelos(d) == {15: 450_000}, d["acciones"]
    # Hoy (objetivo 0), el deficit es 0,2 M: solo B3, a lo que haya.
    hoy = _d(**{**k, "ofertas": {**k["ofertas"], 15: {"offer_id": 78, "amount": 300_000}}})
    assert hoy["vender"] == [15] and _suelos(hoy) == {15: 0}, hoy["acciones"]


# ------------------------------------------------------------------
# 7. YAMAL Y LOS PROTEGIDOS
# ------------------------------------------------------------------

def test_yamal_y_los_protegidos_nunca():
    # Yamal con su id de verdad (26271) y su nombre, sin protegidos ni
    # intocables: ni se elige ni se publica, aunque falten 30 M.
    plantilla = [({**p, "id": 26271, "name": "Lamine Yamal"} if p["id"] == 9 else p)
                 for p in c.PLANTILLA]
    ofertas = {p["id"]: {"offer_id": 1000 + p["id"], "amount": p["price"]} for p in plantilla}
    for estado in ("ok", "injured"):
        pl = [{**p, "status": estado} if p["id"] == 26271 else p for p in plantilla]
        for protegidos in (set(), {26271, 13, 16}):
            d = _on(plantilla=pl, protegidos=protegidos, intocables=set(), horas=15,
                    saldo=-30_000_000, ofertas=ofertas)
            tocados = {pid for _, pid in _acciones(d)}
            elegibles = {x["id"] for x in d["candidatos"]}
            assert 26271 not in tocados | elegibles | set(d["vender"]), (estado, d)
            for pid in protegidos:
                assert pid not in tocados | elegibles | set(d["vender"]), (pid, d)
    # Y en la franja del colchon, igual.
    d = _on(plantilla=plantilla, protegidos={13, 16}, intocables=set(), horas=15,
            saldo=5_500_000, ofertas=ofertas)
    assert not {26271, 13, 16} & ({pid for _, pid in _acciones(d)} | set(d["vender"])), d


# ------------------------------------------------------------------
# 8. EL LECTOR
# ------------------------------------------------------------------

class _EntornoRoto:
    def get(self, *a, **k):
        raise RuntimeError("entorno ilegible")

    def __getitem__(self, k):
        raise RuntimeError("entorno ilegible")


def test_el_lector():
    assert cierre.ENV_COLCHON == ENV and cierre.COLCHON_DEL_CIERRE == COLCHON
    with _Entorno():
        assert cierre.el_colchon_activo() is False
    for valor in ("", "0", "no", "off", "2", "false", "  "):
        with _Entorno({ENV: valor}):
            assert cierre.el_colchon_activo() is False, valor
    for valor in ("1", "true", "si", "yes", " TRUE ", " 1 "):
        with _Entorno({ENV: valor}):
            assert cierre.el_colchon_activo() is True, valor
            # Al llamarse, no al importarse.
            os.environ.pop(ENV, None)
            assert cierre.el_colchon_activo() is False, valor
    real = cierre.os
    cierre.os = types.SimpleNamespace(environ=_EntornoRoto())
    try:
        assert cierre.el_colchon_activo() is False
    finally:
        cierre.os = real


# ------------------------------------------------------------------
# 9. CORRER PASA EL OBJETIVO SOLO CON EL INTERRUPTOR
# ------------------------------------------------------------------

class _Espia:
    """Sustituye a `cierre.decidir` y apunta con que se le llama."""

    def __init__(self, falla_con_objetivo=False, falla_siempre=False):
        self.llamadas = []
        self.falla_con_objetivo = falla_con_objetivo
        self.falla_siempre = falla_siempre

    def __enter__(self):
        self.real = cierre.decidir
        cierre.decidir = self
        return self

    def __exit__(self, *_):
        cierre.decidir = self.real
        return False

    def __call__(self, **k):
        self.llamadas.append(dict(k))
        if self.falla_siempre or (self.falla_con_objetivo and k.get("objetivo")):
            # Lo que devuelve `decidir` cuando algo lanza dentro.
            return {**self.real(**{**k, "horas": 999}), "activo": False, "acciones": [],
                    "adoptar": [], "motivo": "ERROR: ZeroDivisionError: de mentira"}
        return self.real(**k)


def _el_colchon(d, colchon, **k):
    k.setdefault("saldo", 5_500_000)
    k.setdefault("ofertas", [(77, 13, 3_700_000)])
    k.setdefault("libros", {"ronda": {}, "chollos": {}, "mejora": {}})
    with _Entorno({ENV_CIERRE: "1", ENV: colchon}):
        salida = _correr(d, **k)
    salida["publicado"] = json.loads(salida["plan"]) if salida["plan"] else None
    return salida


def test_correr_pasa_el_objetivo_solo_con_el_interruptor():
    with tempfile.TemporaryDirectory() as d:
        with _Espia() as espia:
            quitado = _el_colchon(d, None)
        assert len(espia.llamadas) == 1 and "objetivo" not in espia.llamadas[0]
        assert "objetivo" not in quitado["publicado"] and "objetivo" not in quitado["salida"][
            "decision"]
        with _Espia() as espia:
            _el_colchon(d, "0")
        assert len(espia.llamadas) == 1 and "objetivo" not in espia.llamadas[0]
        with _Espia() as apagado:
            _el_colchon(d, None)
        with _Espia() as espia:
            _el_colchon(d, "1")
        assert len(espia.llamadas) == 1 and espia.llamadas[0]["objetivo"] == COLCHON
        # Lo demas, lo mismo que sin el interruptor.
        sin_objetivo = {k: v for k, v in espia.llamadas[0].items() if k != "objetivo"}
        assert _huella(sin_objetivo) == _huella(apagado.llamadas[0])
        # De punta a punta: con +0,5 M, hoy EN_POSITIVO y adopta a F3; con
        # el colchon, BAJO_EL_COLCHON, cobra a B1 y no adopta.
        # (La adopcion saca a F3 del libro EN SITIO: un libro nuevo cada vez.)
        def libros():
            return {"ronda": {}, "chollos": {"12": 2_500_000}, "mejora": {}}

        hoy = _el_colchon(d, None, libros=libros(), once_escrito=c.ONCE)
        assert hoy["salida"]["motivo"] == "EN_POSITIVO", hoy["salida"]["motivo"]
        assert [a["player_id"] for a in hoy["salida"]["adoptados"]] == [12]
        assert not [x for x in hoy["escritor"] if x[0] == "accept_offer"]
        puesto = _el_colchon(d, "1", libros=libros(), once_escrito=c.ONCE)
        assert puesto["salida"]["motivo"] == "BAJO_EL_COLCHON", puesto["salida"]["motivo"]
        assert puesto["publicado"]["objetivo"] == COLCHON and puesto["publicado"]["deficit"] == \
            500_000, puesto["publicado"]
        assert puesto["salida"]["adoptados"] == [] and puesto["publicado"]["no_adoptados"], puesto
        assert ["accept_offer", {"offer_id": 77, "execute": True}] in puesto["escritor"], \
            puesto["escritor"]
        assert "objetivo_caido" not in puesto["salida"] and "objetivo_caido" not in \
            puesto["publicado"]
        assert any("El colchon" in linea for linea in puesto["parte"]), puesto["parte"]
        # Fuera de la ventana, el plan dice el objetivo (para el ensayo); quitado, no.
        fuera = _el_colchon(d, "1", ahora=LUNES)
        assert fuera["publicado"]["motivo"] == "FUERA_DE_LA_VENTANA"
        assert fuera["publicado"]["objetivo"] == COLCHON, fuera["publicado"]
        assert "objetivo" not in _el_colchon(d, None, ahora=LUNES)["publicado"]
        # Con el cierre apagado, el colchon no hace nada.
        with _Entorno({ENV: "1"}), _Espia() as espia:
            r = cierre.correr(status={}, snapshot={}, v10={}, libros={}, calendario=c.CAL,
                              ahora=AHORA, plan_ruta=Path(d) / "nada.json")
        assert r["motivo"] == "APAGADA" and espia.llamadas == []


# ------------------------------------------------------------------
# 10. SE ADOPTA SOLO CON LA CAJA EN EL OBJETIVO
# ------------------------------------------------------------------

def test_se_adopta_solo_con_la_caja_en_el_objetivo():
    k = dict(inventario={12}, once_escrito=c.ONCE)
    # Hoy, con +0,5 M, se adopta.
    assert _d(saldo=5_500_000, **k)["adoptar"] == [12]
    # Con el colchon: con +0,5 M o con 999.999, no (y dice por que).
    for saldo in (5_500_000, 5_999_999):
        d = _on(saldo=saldo, **k)
        assert d["adoptar"] == [] and [a["player_id"] for a in d["no_adoptados"]] == [12], d
        assert "colchon de 1000000" in d["no_adoptados"][0]["motivo"], d["no_adoptados"]
    # Con 1.000.000 justos o mas, si.
    for saldo in (6_000_000, 10_000_000):
        d = _on(saldo=saldo, **k)
        assert d["adoptar"] == [12] and d["no_adoptados"] == [], d
    # En rojo, el motivo de siempre.
    d = _on(saldo=4_500_000, **k)
    assert d["adoptar"] == [] and "colchon" not in d["no_adoptados"][0]["motivo"], d
    # Lo aun no cobrado de la orden no cuenta: 1,5 M - 0,6 M sin cobrar = 0,9 M.
    d = _on(saldo=6_500_000, sin_cobrar=600_000, **k)
    assert d["adoptar"] == [] and "colchon" in d["no_adoptados"][0]["motivo"], d
    assert _on(saldo=6_500_000, sin_cobrar=400_000, **k)["adoptar"] == [12]


# ------------------------------------------------------------------
# 11. EL SEGURO: ERROR CON EL OBJETIVO, SE DECIDE CON 0
# ------------------------------------------------------------------

def test_el_seguro_si_el_objetivo_da_error_se_decide_con_0():
    with tempfile.TemporaryDirectory() as d:
        hoy = _el_colchon(d, None, saldo=4_500_000)
        with _Espia(falla_con_objetivo=True) as espia:
            r = _el_colchon(d, "1", saldo=4_500_000)
        # Dos llamadas: con el objetivo (ERROR) y con 0 (la de siempre).
        assert len(espia.llamadas) == 2, espia.llamadas
        assert espia.llamadas[0]["objetivo"] == COLCHON and "objetivo" not in espia.llamadas[1]
        decision = r["salida"]["decision"]
        assert decision == hoy["salida"]["decision"], decision
        assert r["salida"]["motivo"] == "EN_ROJO_SE_VENDE" == hoy["salida"]["motivo"]
        assert r["salida"]["objetivo_caido"] is True
        assert r["salida"]["error_con_el_objetivo"].startswith("ERROR: ZeroDivisionError")
        # Lo que se manda es lo de la decision con 0.
        assert r["escritor"] == hoy["escritor"] and r["escritor"], r["escritor"]
        plan = r["publicado"]
        assert plan["objetivo_caido"] is True and plan["activo"] is True, plan
        assert plan["error_con_el_objetivo"].startswith("ERROR"), plan
        assert "objetivo" not in plan and plan["vender"] == hoy["publicado"]["vender"], plan
        assert any("EL SEGURO DEL COLCHON" in linea for linea in r["parte"]), r["parte"]
        # Sin el interruptor, un ERROR es un ERROR, como siempre: una llamada.
        with _Espia(falla_siempre=True) as espia:
            r = _el_colchon(d, None, saldo=4_500_000)
        assert len(espia.llamadas) == 1 and r["salida"]["motivo"].startswith("ERROR"), r
        assert "objetivo_caido" not in r["salida"] and "objetivo_caido" not in r["publicado"]
        # Con el interruptor y ERROR tambien con 0: vale el segundo ERROR.
        with _Espia(falla_siempre=True) as espia:
            r = _el_colchon(d, "1", saldo=4_500_000)
        assert len(espia.llamadas) == 2 and r["salida"]["motivo"].startswith("ERROR"), r
        assert r["escritor"] == [] and r["publicado"]["objetivo_caido"] is True


# ------------------------------------------------------------------
# 12. NACE APAGADO: UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml():
    import inspect

    assert inspect.signature(cierre.decidir).parameters["objetivo"].default == 0
    from src.telemetry.el_tablon import QUE_HACE
    assert len(QUE_HACE.get(ENV) or "") > 40, QUE_HACE.get(ENV)
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_el_cierre_deja_el_colchon_v1"' in verja
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: no va en el YAML"
    lectores = []
    for camino in (RAIZ / "src").rglob("*.py"):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if camino.name != "el_tablon.py" and ENV in camino.read_text(errors="ignore"):
            lectores.append(camino.name)
    assert lectores == ["el_cierre_de_la_jornada.py"], lectores
    from scripts.los_interruptores import inventario, lectores as cuando_se_lee
    ruta = RAIZ / "src" / "actions" / "el_cierre_de_la_jornada.py"
    assert cuando_se_lee(ruta).get(ENV) == "AL_LLAMARSE", cuando_se_lee(ruta)
    assert ENV in inventario()


def test_con_basura_no_lanza():
    for basura in (None, "x", -5, 1.5, [1], {"a": 1}, object()):
        d = _d(objetivo=basura)
        assert isinstance(d, dict) and d["motivo"], (basura, d)
    # Un objetivo negativo o basura es 0: lo de siempre.
    assert _d(objetivo=-1_000_000) == _d() == _d(objetivo="x")
    for basura in (None, "x", 5, [1, 2], {"a": object()}):
        cierre.el_parte({"decision": {"objetivo": basura, "falta": basura}, "plan": basura})
        cierre._el_plan({"objetivo": basura}, basura, AHORA)


TESTS = [
    test_apagado_es_el_cierre_de_hoy_letra_a_letra,
    test_puesto_con_medio_millon_vende_del_banquillo,
    test_el_borde_un_millon_justo_no_vende,
    test_los_motivos,
    test_a_39_horas_retira_la_puja_de_la_ronda_hasta_el_colchon,
    test_con_la_cartera_lo_de_la_ronda_sale_del_once_y_es_el_ultimo_recurso,
    test_a_menos_de_20_horas_el_suelo_sigue_en_el_90_si_la_caja_esta_en_positivo,
    test_a_cualquier_precio_solo_hasta_llegar_a_0,
    test_yamal_y_los_protegidos_nunca,
    test_el_lector,
    test_correr_pasa_el_objetivo_solo_con_el_interruptor,
    test_se_adopta_solo_con_la_caja_en_el_objetivo,
    test_el_seguro_si_el_objetivo_da_error_se_decide_con_0,
    test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml,
    test_con_basura_no_lanza,
]


def main() -> None:
    if "--huella" in sys.argv:
        hoy = la_bateria()
        for nombre, huella in hoy.items():
            print(f"  {nombre:<44} {huella}")
        print(f"{tuple(sys.version_info[:2])} {_resumen(hoy.values())}")
        return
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
