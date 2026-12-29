"""
CONSERVAR SE RESPETA (23/12/2026, V5). Guardias de
`BORDALAS_CONSERVAR_SE_RESPETA` (`src/analysis/conservar_se_respeta.py` y sus
enganches: `decision_orchestrator.los_que_se_pueden_publicar` y la cobranza
del plan, `write_client.accept_offer`, `la_orden_del_gestor.ejecutar` y
`correr`, la ronda, los chollos, la mejora del once y la rotacion).

QUE SE COMPRUEBA

    1. Nace apagado, se lee en UN sitio y al llamarse, con lo que el paso 0
       da por encendido; frase en el tablon, en la verja y NO en el YAML
       (`ENV not in yaml`). Nada al importarse.
    2. APAGADO = MAIN BYTE A BYTE. La huella (sha256) de lo que devuelven,
       apagado, la cola de la liquidez (`los_que_se_pueden_publicar`) y
       `ejecutar` con el escritor de verdad sin red (lo que devuelve y lo
       que iria a Biwenger, tambien con `de_la_orden=True`), sin
       interruptores y con los de produccion, con el interruptor sin poner,
       "0", "", "no" y "off": la de main (19c00ec5), medida con `--medir`
       en un arbol de main, en 3.11 y en 3.13. Y apagado los enganches
       devuelven el MISMO objeto (ni leen la orden), el escritor no hace
       ningun GET y la llamada al escritor es la de siempre.
    3. ENCENDIDO, LA LIQUIDEZ: el portero titular de `conservar` (Soria, el
       ensayo del 22/12) sale de la cola con CONSERVADO_POR_LA_ORDEN_DEL_GESTOR
       y el siguiente libre pasa a ser el primero; la cobranza del plan salta
       la oferta de un conservado.
    4. ENCENDIDO, EL ESCRITOR: la oferta del Computer por un conservado se
       frena sin enviar nada (ni el ensayo la apunta); la de un manager
       tambien; con permiso (EL_CIERRE, LA_ORDEN) pasa sin GET; un permiso
       que no es uno de los dos no vale; la de un libre pasa; sin poder leer
       la oferta, pasa con `conservar_sin_ver`.
    5. DEJA PASAR LA ORDEN Y EL CIERRE: por `ejecutar` con el escritor de
       verdad, la venta del cierre (`cierre: True`) y la de la orden
       (`de_la_orden`) salen; la de la ronda, los chollos o la mejora no. La
       orden entera (`correr`, `vender_si_ficha` de un conservado) vende.
       Solo el cierre escribe `"cierre": True`, solo `correr` pasa
       `de_la_orden=True` y el cierre no llama a esta pieza.
    6. LOS DEMAS ESCRITORES: la ronda no acepta ni publica a un conservado
       de su libro (y al resto, como siempre); los chollos tampoco; la
       mejora y la rotacion lo cuentan como protegido / `no_rotar`.
    7. Nunca lanza, con basura en todo.
    8. La medida (`scripts/conservar_se_respeta.py`), con datos de mentira:
       fecha a fecha con la orden vigente cada dia, sin atribuir lo que
       ningun libro atribuye (tres cubos), las ventas y quien las hizo, las
       ofertas (lo que main ya frenaba y lo nuevo) y lo que esta en venta.
    9. Las revisiones del 23/12: un solo GET con las dos guardas; el cierre
       solo vende a un conservado para llegar a 0 (`para_el_0`), no lo saca
       del once por la cartera y suelta al que sale de la mejora; la ronda
       no cuenta a un conservado en su colchon y lo puede volver a comprar.
"""

from __future__ import annotations

import copy
import hashlib
import inspect
import json
import os
import random
import sys
import tempfile

from datetime import datetime, timezone
from pathlib import Path


RAIZ = Path(__file__).parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


ENV = "BORDALAS_CONSERVAR_SE_RESPETA"
ENV_ORDEN = "BORDALAS_LA_ORDEN_DEL_GESTOR"

# Los `BORDALAS_*` que no son del bot sino de la verja: no se tocan.
DE_LA_VERJA = frozenset({"BORDALAS_VIGILA_DATA"})

APAGADO = (None, "0", "", "no", "off")

YO = 14175949
RIVAL = 13000002
SORIA, MARC, YAMAL, ROBERTO, GUIDO, HERRERA = 11, 42277, 26271, 35678, 163, 18251

# La orden del 22/12 sin los temporales en `proteger` (la del ensayo): solo
# Yamal en `proteger`; los titulares, en `conservar`.
ORDEN_SIN_TEMPORALES = {
    "escrita": "2026-12-22T09:00:00+01:00",
    # Lejos: la prueba no depende del reloj.
    "caduca": "2099-12-31T23:59:00+01:00",
    "fichar": [],
    "no_pujar": [],
    "no_rotar": [],
    "vender_si_ficha": {"jugadores": []},
    "proteger": [{"player_id": YAMAL, "nombre": "Yamal"}],
    "conservar": [{"player_id": SORIA, "nombre": "David Soria"},
                  {"player_id": ROBERTO, "nombre": "Roberto Fernández"},
                  {"player_id": GUIDO, "nombre": "Guido Rodríguez"},
                  {"player_id": HERRERA, "nombre": "Sergio Herrera"}],
}
ORDEN_CADUCADA = {**ORDEN_SIN_TEMPORALES, "caduca": "2026-11-03T23:59:00+01:00"}


def _de_fuera() -> list:
    return [k for k in os.environ if k.startswith("BORDALAS_") and k not in DE_LA_VERJA]


class _Interruptores:
    """EL ENTORNO NO DECIDE ESTA GUARDIA (doctrina 104). Pone (valor) o
    quita (None) interruptores solo dentro del `with`; cualquier otro
    `BORDALAS_*` (menos `DE_LA_VERJA`) y `GITHUB_RUN_ID`, quitados dentro;
    al salir, el entorno de antes."""

    def __init__(self, valores: dict | None = None, limpio: bool = True):
        self.valores = dict(valores or {})
        self.limpio = limpio

    def __enter__(self):
        self.antes = {k: os.environ[k] for k in _de_fuera()}
        self.run_id = os.environ.pop("GITHUB_RUN_ID", None)
        if self.limpio:
            for k in self.antes:
                os.environ.pop(k, None)
        for nombre, valor in self.valores.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor
        return self

    def __exit__(self, *_):
        for k in _de_fuera():
            os.environ.pop(k, None)
        os.environ.update(self.antes)
        if self.run_id is not None:
            os.environ["GITHUB_RUN_ID"] = self.run_id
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

    def __exit__(self, *_):
        for o, n, v in reversed(self.antes):
            setattr(o, n, v)
        return False


def _la_orden(carpeta, orden=ORDEN_SIN_TEMPORALES, nombre="orden") -> list:
    """La orden escrita en `carpeta` y `la_orden_del_gestor.RUTA` hacia ella
    (para `_Sustituye`)."""
    import src.actions.la_orden_del_gestor as orden_mod

    ruta = Path(carpeta) / f"{nombre}.json"
    ruta.write_text(orden if isinstance(orden, str) else json.dumps(orden, ensure_ascii=False),
                    encoding="utf-8")
    return [(orden_mod, "RUTA", ruta)]


def _huella(x) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False,
                                     default=str).encode("utf-8")).hexdigest()


# ============================================================
# EL ESCRITOR DE VERDAD, SIN RED
# ============================================================

def _oferta(oid, pedidos, *, de=None, importe=1_000_000):
    """Una oferta recibida como la da `/market`. `de` None: el Computer."""
    return {"id": oid, "type": "purchase", "status": "waiting", "amount": importe,
            "from": None if de is None else {"id": de, "name": "Un rival"},
            "to": {"id": YO}, "requestedPlayers": [{"id": p} for p in pedidos]}


OFERTAS = {
    "soria_del_computer": _oferta(71001, [SORIA], importe=6_590_000),
    "marc_del_computer": _oferta(71002, [MARC], importe=410_000),
    "soria_de_un_manager": _oferta(71003, [SORIA], de=RIVAL, importe=7_000_000),
    "lote_marc_guido": _oferta(71004, [MARC, GUIDO], de=RIVAL, importe=3_500_000),
    "guido_del_computer": _oferta(71005, [GUIDO], importe=2_820_300),
    "yamal_del_computer": _oferta(71006, [YAMAL], importe=30_000_000),
}
MERCADO = {"status": {"balance": 3_204_749, "maximumBid": 17_000_000}, "sales": [],
           "offers": list(OFERTAS.values())}


class _Revienta:
    pass


class _Respuesta:
    def __init__(self, status, cuerpo):
        self.status_code, self._cuerpo = status, cuerpo
        self.text = "" if cuerpo is None else json.dumps(cuerpo)

    def json(self):
        if self._cuerpo is None:
            raise ValueError("sin cuerpo")
        return copy.deepcopy(self._cuerpo)


def _fabrica(red, status=200, mercado=MERCADO):
    """El `BiwengerWriteClient` de verdad, sin login, con una sesion de
    mentira: todo lo que iria a Biwenger se apunta en `red`."""
    from src.biwenger.write_client import BiwengerWriteClient

    cuerpo = {"status": status, "data": {"id": 777}}

    class _Sesion:
        def put(self, url, json=None, timeout=None):
            red.append({"metodo": "PUT", "url": url, "json": json})
            return _Respuesta(status, cuerpo)

        def post(self, url, json=None, timeout=None):
            red.append({"metodo": "POST", "url": url, "json": json})
            return _Respuesta(status, cuerpo)

        def delete(self, url, timeout=None):
            red.append({"metodo": "DELETE", "url": url})
            return _Respuesta(status, cuerpo)

        def get(self, url, timeout=None):
            red.append({"metodo": "GET", "url": url})
            if isinstance(mercado, _Revienta):
                raise RuntimeError("Biwenger no contesta")
            return _Respuesta(200, {"status": 200, "data": copy.deepcopy(mercado)})

    class _Cliente:
        BASE_URL = "https://biwenger.invalid/api/v2"

        def __init__(self):
            self.session = _Sesion()

        def get_market(self):
            red.append({"metodo": "GET_DEL_CLIENTE"})
            return copy.deepcopy(mercado)

    def crea():
        escritor = object.__new__(BiwengerWriteClient)
        escritor.client = _Cliente()
        escritor.version, escritor.league_id, escritor.user_id = "0", 2165477, YO
        return escritor

    return crea


def _envios(red) -> list:
    return [e for e in red if e["metodo"] != "GET"]


def _gets(red) -> list:
    return [e for e in red if e["metodo"] in ("GET", "GET_DEL_CLIENTE")]


# ============================================================
# 1. NACE APAGADO, UN LECTOR, SU FRASE, LA VERJA, NO EL YAML
# ============================================================

def test_nace_apagado_un_lector_su_frase_la_verja_y_no_el_yaml():
    from src.analysis import conservar_se_respeta as pieza
    from src.telemetry.el_tablon import QUE_HACE

    assert pieza.ENV == ENV
    for valor in (None, "0", "", "no", "false", "2", "off", " 0 "):
        with _Interruptores({ENV: valor}):
            assert pieza.activo() is False, repr(valor)
    for valor in ("1", "true", "si", "yes", " SI ", "on", "sí", "Sí", " ON "):
        with _Interruptores({ENV: valor}):
            assert pieza.activo() is True, repr(valor)

    # Solo lo nombran el modulo y la frase del tablon (fuera de las pruebas).
    nombran = []
    for ruta in sorted(list((RAIZ / "src").rglob("*.py")) + list((RAIZ / "scripts").rglob("*.py"))):
        if ruta.name.startswith("test_"):
            continue
        if ENV in ruta.read_text(encoding="utf-8", errors="ignore"):
            nombran.append(ruta.relative_to(RAIZ).as_posix())
    assert nombran == ["src/analysis/conservar_se_respeta.py",
                       "src/telemetry/el_tablon.py"], nombran
    fuente = (RAIZ / "src" / "analysis" / "conservar_se_respeta.py").read_text(encoding="utf-8")
    assert fuente.count(f'ENV = "{ENV}"') == 1
    assert fuente.count("os.environ.get(ENV") == 1
    from scripts.los_interruptores import inventario, lectores

    assert lectores(RAIZ / "src" / "analysis" / "conservar_se_respeta.py").get(ENV) == "AL_LLAMARSE"
    assert ENV in inventario()

    # Nada al importarse: ninguna sentencia de modulo llama a nada.
    import ast

    for nodo in ast.parse(fuente).body:
        if isinstance(nodo, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)):
            continue
        if isinstance(nodo, ast.Expr) and isinstance(nodo.value, ast.Constant):
            continue
        texto = ast.dump(nodo)
        for prohibido in ("activo", "environ", "conservados", "protegidos", "guardar",
                          "_de_la_orden"):
            assert prohibido not in texto, ast.unparse(nodo)[:120]

    frase = str(QUE_HACE.get(ENV) or "")
    for trozo in ("conservar", "no los publica", "tampoco la del Computer",
                  "la propia orden", "el cierre de la jornada", "en negativo",
                  "La ronda y los chollos", "la mejora del once y la rotación",
                  "Si no puede leer la oferta", "apagada o caducada, todo como siempre"):
        assert trozo in frase, (trozo, frase)

    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_conservar_se_respeta_v1"' in verja
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: no va en el YAML"


def test_lo_que_el_paso_0_da_por_encendido():
    from src.analysis import conservar_se_respeta as pieza
    from src.analysis import el_paso_0

    assert pieza.ENCENDIDO == el_paso_0.ENCENDIDO
    for valor in ('"1"', "1", '"on"', '"sí"', '"si"', '"true"', '"yes"', '"0"', '""',
                  '"no"', '"off"', '"false"', '"2"', '"1"   # un motivo'):
        yaml = f"    env:\n      {ENV}: {valor}\n"
        en_el_paso_0 = ENV in el_paso_0.interruptores_encendidos_en(yaml)
        with _Interruptores({ENV: el_paso_0._limpio(valor)}):
            assert pieza.activo() is en_el_paso_0, valor


# ============================================================
# 2. APAGADO = MAIN BYTE A BYTE
# ============================================================
#
#     La bateria corre en main tal cual (solo importa lo que main tiene):
#     `--medir` en un arbol de main (19c00ec5, `git worktree add --detach`)
#     con este fichero dentro, en 3.11 y en 3.13. Lo que se mide: la cola de
#     la liquidez (con protegidos dados y leidos de la orden) y `ejecutar`
#     con el escritor de verdad sin red, con acciones de todos los motores
#     (cierre, orden, ronda, chollos, mejora, viajes), respuestas 200 y 400,
#     y `de_la_orden=True` donde se puede pasar (en main no existe: la misma
#     llamada). Con la orden encendida (conservados en ella) y sin interruptores
#     o con los de produccion (la orden en el escritor GETea el mercado).

ESTADOS_DE_LA_BATERIA = 240
POOL = (SORIA, MARC, YAMAL, ROBERTO, GUIDO, HERRERA, 5069, 24326, 10158, 3159, 29661)


def _cola_de_mentira(g):
    ids = g.sample(POOL, g.randint(0, len(POOL)))
    cola = [{"id": pid, "name": f"J{pid}", "listing_price": g.choice((150_000, 2_000_000)),
             "listing_action": "LIST_FOR_LIQUIDITY"} for pid in ids]
    if g.random() < 0.1:
        cola.append({"id": "no-es-un-id", "name": "raro"})
    if g.random() < 0.05:
        cola.append(None)
    return cola


ACCIONES_POSIBLES = (
    {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "cierre": True},
    {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER"},
    {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "viaje": True},
    {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "ronda": True},
    {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "chollo": True},
    {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "mejora": True},
    {"accion": "PONER_A_LA_VENTA", "cierre": True},
    {"accion": "PONER_A_LA_VENTA"},
    {"accion": "CANCELAR_PUJA"},
    {"accion": "NADA", "cierre": True},
    {"accion": "OTRA_COSA"},
)


def _acciones_de_mentira(g):
    acciones = []
    for _ in range(g.randint(0, 4)):
        a = dict(g.choice(ACCIONES_POSIBLES))
        oferta = g.choice(list(OFERTAS.values()))
        pid = oferta["requestedPlayers"][0]["id"]
        a.update({"player_id": pid, "offer_id": oferta["id"], "importe": oferta["amount"],
                  "precio": 1_000_000})
        acciones.append(a)
    return acciones


def _admite(funcion, parametro) -> bool:
    try:
        return parametro in inspect.signature(funcion).parameters
    except Exception:                               # noqa: BLE001
        return False


def _bateria() -> dict:
    """{nombre: sha256} de lo que devuelven, en el entorno de ahora, la cola
    de la liquidez y `ejecutar`. Solo usa lo que existe en main."""
    import src.actions.la_orden_del_gestor as orden_mod
    from src.analysis.decision_orchestrator import los_que_se_pueden_publicar

    salidas = {}
    g = random.Random(2312)
    for i in range(ESTADOS_DE_LA_BATERIA):
        cola = _cola_de_mentira(g)
        if g.random() < 0.5:
            ids = set(g.sample(POOL, g.randint(0, 3)))
            r = los_que_se_pueden_publicar(copy.deepcopy(cola), ids)
        else:
            de_la_orden = set(g.sample(POOL, g.randint(0, 3)))
            with _Sustituye([(orden_mod, "protegidos", lambda *a, _p=de_la_orden, **k: set(_p))]):
                r = los_que_se_pueden_publicar(copy.deepcopy(cola))
        salidas[f"cola/{i:03d}"] = _huella(r)

        acciones = _acciones_de_mentira(g)
        status = g.choice((200, 200, 400))
        for de_la_orden in (False, True):
            red = []
            escritor = _fabrica(red, status=status)()
            extra = ({"de_la_orden": True}
                     if de_la_orden and _admite(orden_mod.ejecutar, "de_la_orden") else {})
            try:
                hechas = orden_mod.ejecutar(copy.deepcopy(acciones), escritor, **extra)
            except Exception as error:              # noqa: BLE001
                hechas = f"LANZA {type(error).__name__}"
            salidas[f"ejecutar/{i:03d}/{int(de_la_orden)}"] = _huella(
                {"hechas": hechas, "red": red})
    return salidas


def _los_de_produccion() -> list:
    from src.analysis.los_interruptores_de_produccion import los_de_produccion

    de = los_de_produccion()
    assert de["ok"], de
    return sorted(n for n in de["interruptores"] if n != ENV)


def _huellas_apagado(valores=APAGADO) -> dict:
    """{entorno/valor: huella de la bateria}, con la orden encendida (y
    conservados en ella)."""
    todas = {}
    with tempfile.TemporaryDirectory() as carpeta:
        for entorno, nombres in (("sin_interruptores", []),
                                 ("produccion", _los_de_produccion())):
            for valor in valores:
                puestos = {n: "1" for n in nombres}
                puestos.update({ENV_ORDEN: "1", ENV: valor, "BORDALAS_ENSAYO": None,
                                "BORDALAS_MODO_SEGURO": None})
                with _Interruptores(puestos), _Sustituye(_la_orden(carpeta)):
                    b = _bateria()
                todas[f"{entorno}/{valor!r}"] = hashlib.sha256(
                    "\n".join(f"{k} {v}" for k, v in sorted(b.items())).encode("utf-8")
                ).hexdigest()
    return todas


# Medidas en main sin tocar (19c00ec5, `git worktree add --detach` con este
# fichero dentro) con `python -m src.analysis.test_conservar_se_respeta_v1
# --medir`, en 3.11 y en 3.13, con el interruptor sin poner, "0", "", "no" y
# "off" (las cinco, la misma). Quien cambie a proposito la cola de la
# liquidez o `ejecutar` vuelve a medir en el MISMO commit (en un arbol del
# main de antes de su cambio) y pone las dos.
HUELLAS_DE_MAIN = {
    (3, 11): {
        "sin_interruptores": "019791d3a81439eecdfc1129e77d8c758ce9c93bae586d14f9f2a5c7dee1c56b",
        "produccion": "d4413ccf6b025390d0de9b46829582440ac54db315d4b19243c35ebfd7d7cb23",
    },
    (3, 13): {
        "sin_interruptores": "019791d3a81439eecdfc1129e77d8c758ce9c93bae586d14f9f2a5c7dee1c56b",
        "produccion": "d4413ccf6b025390d0de9b46829582440ac54db315d4b19243c35ebfd7d7cb23",
    },
}


def test_apagado_es_main_byte_a_byte():
    esperadas = HUELLAS_DE_MAIN.get(sys.version_info[:2])
    assert esperadas is not None, f"sin huella medida para Python {sys.version_info[:2]}"
    todas = _huellas_apagado()
    assert len(todas) == 2 * len(APAGADO), sorted(todas)
    for clave, huella in todas.items():
        entorno = clave.split("/")[0]
        assert huella == esperadas[entorno], (
            f"apagado ya no es main en Python {sys.version_info[:2]} ({clave}): {huella} "
            f"(main: {esperadas[entorno]})")
    # Regla 24: la bateria VE el interruptor (encendido, otra huella) y los
    # dos entornos (la orden en el escritor GETea); si no, no probaria nada.
    encendido = _huellas_apagado(("1",))
    assert encendido["sin_interruptores/'1'"] != esperadas["sin_interruptores"], encendido
    assert encendido["produccion/'1'"] != esperadas["produccion"], encendido
    assert esperadas["sin_interruptores"] != esperadas["produccion"]


def test_apagado_los_enganches_devuelven_lo_mismo_y_no_leen_la_orden():
    from src.actions import el_cierre_de_la_jornada as cierre
    from src.actions import la_mejora_del_once as mejora
    from src.actions import la_rotacion as rotacion
    from src.actions import la_ronda_de_la_manana as ronda
    from src.actions import los_chollos as chollos
    from src.analysis import conservar_se_respeta as pieza
    import src.actions.la_orden_del_gestor as orden_mod

    leidas = []

    def _no_se_lee(*a, **k):
        leidas.append(1)
        return {SORIA}

    ids, libro = {1, 2}, {str(SORIA): 4_000_000, "5": 1}
    for valor in APAGADO:
        with _Interruptores({ENV: valor, ENV_ORDEN: "1"}), _Sustituye(
                [(orden_mod, "conservados", _no_se_lee)]):
            assert pieza.los_conservados() == frozenset()
            assert pieza.los_que_no_publica_la_liquidez() == frozenset()
            assert pieza.los_que_no_publica_la_liquidez({SORIA}) == frozenset()
            assert pieza.fuera_los_conservados([{"player_id": SORIA}]) is None
            assert pieza.con_los_conservados(ids) is ids
            assert pieza.con_los_conservados(ids, conservados={SORIA}) is ids
            assert pieza.sin_los_conservados(libro) is libro
            assert pieza.el_permiso({"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "cierre": True},
                                    _fabrica([])().accept_offer, True) == {}
            assert pieza.guardar(_fabrica([])(), 71001) is None
            assert ronda._no_se_vende() == {}
            assert cierre._los_conservados() == frozenset()
            assert chollos._sin_los_conservados(libro) is libro
            assert mejora._con_los_conservados(ids, {}) is ids
            assert mejora._con_los_conservados(ids, {"conservados": {SORIA}}) is ids
            assert rotacion._con_los_conservados(ids) is ids
    assert leidas == [], "apagado no se lee la orden"


def test_apagado_el_escritor_no_mira_nada():
    """Apagado, la oferta del Computer por un conservado se acepta como en
    main: un PUT, ningun GET (la orden en el escritor, quitada), la
    respuesta de siempre. Con y sin permiso."""
    with tempfile.TemporaryDirectory() as carpeta:
        for valor in APAGADO:
            for permiso in ({}, {"permiso_de_conservar": "EL_CIERRE"},
                            {"permiso_de_conservar": "basura"}):
                red = []
                with _Interruptores({ENV: valor, ENV_ORDEN: "1"}), _Sustituye(
                        _la_orden(carpeta)):
                    r = _fabrica(red)().accept_offer(offer_id=71001, execute=True, **permiso)
                assert [e["metodo"] for e in red] == ["PUT"], (valor, red)
                assert r["sent"] is True and r["success"] is True, r
                assert "blocked" not in r and "conservar_sin_ver" not in r, r


# ============================================================
# 3. ENCENDIDO, LA LIQUIDEZ DEL MOTOR VIEJO
# ============================================================

def test_encendido_la_liquidez_no_publica_al_portero_de_conservar():
    """El ensayo del 22/12: con la orden sin los temporales en `proteger`,
    LIQUIDITY_MAINTENANCE habria publicado a Soria (`to_list[0]`, en
    `conservar`). Encendido sale de la cola y el primero es Marc Santos."""
    from src.analysis.decision_orchestrator import los_que_se_pueden_publicar

    cola = [{"id": SORIA, "name": "David Soria", "listing_price": 6_590_000},
            {"id": YAMAL, "name": "Yamal", "listing_price": 30_000_000},
            {"id": MARC, "name": "Marc Santos", "listing_price": 410_000}]
    with tempfile.TemporaryDirectory() as carpeta:
        with _Interruptores({ENV_ORDEN: "1", ENV: None}), _Sustituye(_la_orden(carpeta)):
            apagado = los_que_se_pueden_publicar(copy.deepcopy(cola))
        assert [x["id"] for x in apagado["to_list"]] == [SORIA, MARC], apagado
        with _Interruptores({ENV_ORDEN: "1", ENV: "1"}), _Sustituye(_la_orden(carpeta)):
            r = los_que_se_pueden_publicar(copy.deepcopy(cola))
        assert [x["id"] for x in r["to_list"]] == [MARC], r
        assert r["no_se_publican"] == [
            {"id": SORIA, "name": "David Soria", "motivo": "CONSERVADO_POR_LA_ORDEN_DEL_GESTOR"},
            {"id": YAMAL, "name": "Yamal", "motivo": "PROTEGIDO_POR_LA_ORDEN_DEL_GESTOR"},
        ], r
        # Con la orden caducada (o apagada), no se frena nada.
        with _Interruptores({ENV_ORDEN: "1", ENV: "1"}), _Sustituye(
                _la_orden(carpeta, ORDEN_CADUCADA, "caducada")):
            r = los_que_se_pueden_publicar(copy.deepcopy(cola))
        assert [x["id"] for x in r["to_list"]] == [SORIA, YAMAL, MARC], r
        with _Interruptores({ENV_ORDEN: None, ENV: "1"}), _Sustituye(_la_orden(carpeta)):
            r = los_que_se_pueden_publicar(copy.deepcopy(cola))
        assert [x["id"] for x in r["to_list"]] == [SORIA, YAMAL, MARC], r
    # Las pruebas que dan sus protegidos no leen la orden: solo lo que pasan.
    with _Interruptores({ENV: "1"}):
        r = los_que_se_pueden_publicar(copy.deepcopy(cola), {YAMAL})
        assert [x["id"] for x in r["to_list"]] == [SORIA, MARC], r
        r = los_que_se_pueden_publicar(copy.deepcopy(cola), {YAMAL}, {SORIA})
        assert [x["id"] for x in r["to_list"]] == [MARC], r
        r = los_que_se_pueden_publicar(copy.deepcopy(cola), set(), {SORIA, MARC, YAMAL})
        assert r["to_list"] == [], r


def test_el_orquestador_lee_la_cola_y_salta_la_cobranza():
    """Las dos publicaciones de liquidez leen la cola filtrada (lo mira
    tambien `test_la_ranura_no_se_tira_v1`), y la cobranza pasa por
    `fuera_los_conservados` despues de los protegidos y antes de elegir."""
    from src.analysis import decision_orchestrator as orquestador
    from src.analysis import conservar_se_respeta as pieza

    fuente = inspect.getsource(orquestador.build_global_decision_uncached)
    cobrables = fuente.index("cobrables = offers_to_collect(")
    protegidos = fuente.index("fuera_los_protegidos(", cobrables)
    conservados = fuente.index("fuera_los_conservados(cobrables)", cobrables)
    elige = fuente.index("a_cobrar = cobrables[0] if cobrables else None", cobrables)
    assert cobrables < protegidos < conservados < elige
    assert '"no_se_cobran_por_conservar"' in fuente
    assert "if no_se_cobran_por_conservar is not None" in fuente

    items = [{"player_id": SORIA, "name": "David Soria", "offer_id": 1},
             {"player_id": MARC, "player_name": "Marc Santos", "offer_id": 2},
             {"player_id": "raro"}, "no es una fila"]
    with _Interruptores({ENV: "1"}):
        r = pieza.fuera_los_conservados(items, {SORIA})
        assert r["quedan"] == items[1:], r
        assert r["fuera"] == [{"player_id": SORIA, "name": "David Soria",
                               "motivo": "CONSERVADO_POR_LA_ORDEN_DEL_GESTOR"}], r
        assert pieza.fuera_los_conservados(items, set()) == {"quedan": items, "fuera": []}
        assert pieza.fuera_los_conservados("texto", {SORIA}) == {"quedan": "texto", "fuera": []}
        assert pieza.fuera_los_conservados(None, {SORIA}) == {"quedan": [], "fuera": []}


# ============================================================
# 4. ENCENDIDO, EL ESCRITOR
# ============================================================

def _acepta(carpeta, offer_id, valor="1", mercado=MERCADO, orden=ORDEN_SIN_TEMPORALES,
            ensayo=None, **k):
    import src.biwenger.write_client as escritura

    red = []
    log = Path(carpeta) / "ensayo" / "escrituras_no_enviadas.jsonl"
    if log.exists():
        log.unlink()
    with _Interruptores({ENV: valor, ENV_ORDEN: "1", "BORDALAS_ENSAYO": ensayo}), _Sustituye(
            _la_orden(carpeta, orden) + [(escritura, "ESCRITURAS_DEL_ENSAYO", str(log))]):
        r = _fabrica(red, mercado=mercado)().accept_offer(offer_id=offer_id, **k)
    apuntadas = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
    return r, red, apuntadas


def test_encendido_frena_la_oferta_del_computer_por_un_conservado():
    with tempfile.TemporaryDirectory() as carpeta:
        r, red, _ = _acepta(carpeta, 71001, execute=True)
        assert _envios(red) == [] and len(_gets(red)) == 1, red
        assert r["sent"] is False and r["success"] is False, r
        assert r["blocked"] == "CONSERVADO_POR_LA_ORDEN_DEL_GESTOR", r
        assert r["guardia"] == "CONSERVAR_SE_RESPETA" and r["status"] == "BLOQUEADA_POR_LA_ORDEN"
        assert r["de_la_orden"] == [SORIA] and r["pedidos"] == [SORIA], r
        assert r["de_un_manager"] is False and r["reason"].startswith("CONSERVAR_SE_RESPETA")
        assert r["operation"] == "ACCEPT_OFFER" and r["offer_id"] == 71001, r
        # La de Guido, igual; la de un manager por Soria y el lote con Guido,
        # tambien (sin permiso, ninguna).
        for oid, manager in ((71005, False), (71003, True), (71004, True)):
            r, red, _ = _acepta(carpeta, oid, execute=True)
            assert _envios(red) == [] and r["blocked"], (oid, r)
            assert r["de_un_manager"] is manager, r
        # La de un libre (Marc Santos) sale: un GET y el PUT.
        r, red, _ = _acepta(carpeta, 71002, execute=True)
        assert [e["metodo"] for e in red] == ["GET", "PUT"], red
        assert r["sent"] is True and r["success"] is True and "blocked" not in r, r
        # En ensayo, la frenada ni se apunta; la del libre si.
        r, red, apuntadas = _acepta(carpeta, 71001, execute=True, ensayo="1")
        assert r["blocked"] and apuntadas == [] and _envios(red) == [], (r, apuntadas)
        r, red, apuntadas = _acepta(carpeta, 71002, execute=True, ensayo="1")
        assert r["sent"] is False and len(apuntadas) == 1 and _envios(red) == [], (r, apuntadas)
        # En seco (`execute=False`) no corre: ni GET.
        r, red, _ = _acepta(carpeta, 71001, execute=False)
        assert red == [] and r["sent"] is False and r["success"] is True, r


def test_encendido_con_permiso_pasa_sin_get():
    with tempfile.TemporaryDirectory() as carpeta:
        for permiso in ("EL_CIERRE", "LA_ORDEN"):
            r, red, _ = _acepta(carpeta, 71001, execute=True, permiso_de_conservar=permiso)
            assert [e["metodo"] for e in red] == ["PUT"], (permiso, red)
            assert r["sent"] is True and r["success"] is True and "blocked" not in r, r
        # Un permiso que no es uno de los dos no vale.
        for basura in ("el_cierre", "", "LA_RONDA", 1, True):
            r, red, _ = _acepta(carpeta, 71001, execute=True, permiso_de_conservar=basura)
            assert _envios(red) == [] and r["blocked"], (basura, r)


def test_encendido_sin_ver_la_oferta_se_escribe_como_siempre():
    with tempfile.TemporaryDirectory() as carpeta:
        r, red, _ = _acepta(carpeta, 71001, execute=True, mercado=_Revienta())
        assert [e["metodo"] for e in red] == ["GET", "PUT"], red
        assert r["sent"] is True and r["conservar_sin_ver"].startswith("SIN_LEER_EL_MERCADO"), r
        r, red, _ = _acepta(carpeta, 99999, execute=True)
        assert r["sent"] is True and r["conservar_sin_ver"] == "LA_OFERTA_NO_ESTA_EN_EL_MERCADO"
        # Sin conservados en la orden (caducada, apagada): ni GET.
        r, red, _ = _acepta(carpeta, 71001, execute=True, orden=ORDEN_CADUCADA)
        assert [e["metodo"] for e in red] == ["PUT"] and "conservar_sin_ver" not in r, red


def test_con_la_orden_en_el_escritor_las_dos_guardas():
    """En produccion la orden en el escritor esta puesta: ella frena primero
    (proteger, managers); esta, despues, la del Computer por un conservado."""
    from src.analysis import la_orden_en_el_escritor as la_otra

    with tempfile.TemporaryDirectory() as carpeta:
        k = dict(execute=True)
        red = []
        with _Interruptores({ENV: "1", ENV_ORDEN: "1", la_otra.ENV: "1"}), _Sustituye(
                _la_orden(carpeta)):
            r = _fabrica(red)().accept_offer(offer_id=71006, **k)       # Yamal: la otra
            assert r["guardia"] == "LA_ORDEN_EN_EL_ESCRITOR", r
            r = _fabrica(red)().accept_offer(offer_id=71001, **k)       # Soria: esta
            assert r["guardia"] == "CONSERVAR_SE_RESPETA", r
            red.clear()
            r = _fabrica(red)().accept_offer(offer_id=71001, permiso_de_conservar="EL_CIERRE", **k)
            assert r["sent"] is True and [e["metodo"] for e in red] == ["GET", "PUT"], red
            r = _fabrica(red)().accept_offer(offer_id=71006, permiso_de_conservar="EL_CIERRE", **k)
            assert r["guardia"] == "LA_ORDEN_EN_EL_ESCRITOR", r                # proteger manda


def test_un_solo_get_con_las_dos_guardas():
    """UNA SOLA LECTURA (revision del 23/12): con la orden en el escritor
    (en produccion) y esta puestas, una aceptacion sin permiso hace UN GET
    de `/market` (antes, uno por guarda), frene o no; con permiso, el de la
    otra guarda y ninguno mas; con las dos quitadas, ninguno. Y las dos ven
    la misma oferta: la otra guarda lee y esta la reutiliza."""
    from src.analysis import la_orden_en_el_escritor as la_otra

    with tempfile.TemporaryDirectory() as carpeta:
        casos = (
            ({ENV: "1", la_otra.ENV: "1"}, 71002, {}, ["GET", "PUT"]),      # libre: pasa
            ({ENV: "1", la_otra.ENV: "1"}, 71001, {}, ["GET"]),             # conservado
            ({ENV: "1", la_otra.ENV: "1"}, 71001,
             {"permiso_de_conservar": "EL_CIERRE"}, ["GET", "PUT"]),
            ({ENV: "1", la_otra.ENV: None}, 71002, {}, ["GET", "PUT"]),
            ({ENV: None, la_otra.ENV: "1"}, 71002, {}, ["GET", "PUT"]),
            ({ENV: None, la_otra.ENV: None}, 71002, {}, ["PUT"]),
        )
        for puestos, oid, extra, metodos in casos:
            red = []
            with _Interruptores({**puestos, ENV_ORDEN: "1"}), _Sustituye(_la_orden(carpeta)):
                _fabrica(red)().accept_offer(offer_id=oid, execute=True, **extra)
            assert [e["metodo"] for e in red] == metodos, (puestos, oid, extra, red)
        # La lectura se comparte: la segunda llamada no vuelve a la red.
        red = []
        with _Interruptores({ENV: "1", ENV_ORDEN: "1"}), _Sustituye(_la_orden(carpeta)):
            lectura = la_otra.una_lectura(_fabrica(red)())
            assert red == []
            primera, segunda = lectura(), lectura()
        assert primera is segunda and len(_gets(red)) == 1, red
    fuente = inspect.getsource(__import__("src.biwenger.write_client",
                                          fromlist=["x"]).BiwengerWriteClient.accept_offer)
    assert fuente.count("una_lectura(self)") == 1
    assert 'guardar(self, "ACCEPT_OFFER", offer_id, lectura=lectura)' in fuente
    assert "self, offer_id, permiso_de_conservar, lectura=lectura" in fuente


def test_los_llamadores_leen_la_frenada():
    """El motor viejo y Competitive V2 miran `blocked` despues de escribir
    (la misma clave que la orden en el escritor); el embudo la apunta como
    BLOQUEADA; la orden y el cierre, `enviada` False y `exito` False."""
    from src.biwenger.el_embudo import _el_resultado

    assert _el_resultado({"blocked": "CONSERVADO_POR_LA_ORDEN_DEL_GESTOR", "sent": False},
                         None) == ("BLOQUEADA: CONSERVADO_POR_LA_ORDEN_DEL_GESTOR", False)
    ae = (RAIZ / "src" / "actions" / "autopilot_executor.py").read_text(encoding="utf-8")
    assert ae.count('result.get("blocked")') == 2


# ============================================================
# 5. DEJA PASAR LA ORDEN Y EL CIERRE
# ============================================================

def _ejecuta(carpeta, acciones, valor="1", **k):
    import src.actions.la_orden_del_gestor as orden_mod

    red = []
    with _Interruptores({ENV: valor, ENV_ORDEN: "1"}), _Sustituye(_la_orden(carpeta)):
        hechas = orden_mod.ejecutar(copy.deepcopy(acciones), _fabrica(red)(), **k)
    return hechas, red


def test_por_ejecutar_pasan_el_cierre_y_la_orden_y_no_los_demas():
    venta = {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": SORIA, "offer_id": 71001,
             "importe": 6_590_000}
    with tempfile.TemporaryDirectory() as carpeta:
        hechas, red = _ejecuta(carpeta, [{**venta, "cierre": True, "para_el_0": True}])
        assert [e["metodo"] for e in red] == ["PUT"], red
        assert hechas[0]["enviada"] is True and hechas[0]["exito"] is True, hechas
        # La del cierre para el colchon (o sin decirlo) no sale.
        for marca in ({"cierre": True}, {"cierre": True, "para_el_0": False}):
            hechas, red = _ejecuta(carpeta, [{**venta, **marca}])
            assert _envios(red) == [] and hechas[0]["exito"] is False, (marca, red)
        hechas, red = _ejecuta(carpeta, [venta], de_la_orden=True)
        assert [e["metodo"] for e in red] == ["PUT"] and hechas[0]["exito"] is True, hechas
        hechas, red = _ejecuta(carpeta, [{**venta, "viaje": True}], de_la_orden=True)
        assert [e["metodo"] for e in red] == ["PUT"], red
        for marca in ({}, {"ronda": True}, {"chollo": True}, {"mejora": True},
                      {"cierre": "si"}, {"viaje": True}):
            hechas, red = _ejecuta(carpeta, [{**venta, **marca}])
            assert _envios(red) == [], (marca, red)
            assert hechas[0]["enviada"] is False and hechas[0]["exito"] is False, hechas
        # Publicar no lleva permiso (ni le hace falta): sale igual.
        hechas, red = _ejecuta(carpeta, [{"accion": "PONER_A_LA_VENTA", "player_id": SORIA,
                                          "precio": 6_590_000, "cierre": True}])
        assert [e["metodo"] for e in red] == ["POST"], red
        # Apagado, todo sale.
        hechas, red = _ejecuta(carpeta, [{**venta, "ronda": True}], valor=None)
        assert [e["metodo"] for e in red] == ["PUT"], red


def test_el_permiso_solo_al_escritor_de_verdad_y_solo_para_aceptar():
    from src.analysis import conservar_se_respeta as pieza

    class _DeMentira:
        def accept_offer(self, offer_id, execute=False, **k):
            return {}

    real = _fabrica([])().accept_offer
    cierre = {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "cierre": True, "para_el_0": True}
    with _Interruptores({ENV: "1"}):
        assert pieza.el_permiso(cierre, real) == {"permiso_de_conservar": "EL_CIERRE"}
        # Revision del 23/12: el cierre, solo para llegar a 0 (no el colchon).
        for para_el_0 in (False, None, "si", 1):
            assert pieza.el_permiso({**cierre, "para_el_0": para_el_0}, real) == {}, para_el_0
        sin = {k: v for k, v in cierre.items() if k != "para_el_0"}
        assert pieza.el_permiso(sin, real) == {}
        # Ni con `de_la_orden` pasa una del cierre sin `para_el_0`.
        assert pieza.el_permiso(sin, real, True) == {}
        assert pieza.el_permiso({"accion": "ACEPTAR_OFERTA_DEL_COMPUTER"}, real, True) == {
            "permiso_de_conservar": "LA_ORDEN"}
        assert pieza.el_permiso({"accion": "ACEPTAR_OFERTA_DEL_COMPUTER"}, real) == {}
        assert pieza.el_permiso({"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "cierre": 1}, real) == {}
        assert pieza.el_permiso({**cierre, "accion": "PONER_A_LA_VENTA"}, real, True) == {}
        # Un escritor de mentira con `**kwargs` ve la llamada de siempre.
        assert pieza.el_permiso(cierre, _DeMentira().accept_offer, True) == {}
        assert pieza.el_permiso(cierre, None, True) == {}


def test_la_orden_entera_vende_a_un_conservado_de_vender_si_ficha():
    """`correr` de la orden con `vender_si_ficha` de Soria (en `conservar`) y
    su relevo dentro: encendido, la venta sale (un PUT, sin GET de esta
    pieza)."""
    import src.actions.la_orden_del_gestor as orden_mod

    orden = {**ORDEN_SIN_TEMPORALES,
             "vender_si_ficha": {"jugadores": [{"player_id": SORIA, "nombre": "David Soria",
                                                "si_esta": HERRERA, "suelo": 6_000_000}]}}
    foto = {
        "league": {"user": {"id": YO}},
        "my_team": [{"id": SORIA, "price": 6_590_000}, {"id": HERRERA, "price": 1_900_000}],
        "catalog": {"data": {"players": {str(SORIA): {"price": 6_590_000, "status": "ok"},
                                         str(HERRERA): {"price": 1_900_000, "status": "ok"}}}},
        "market": {"status": {"balance": 1_000_000, "maximumBid": 12_000_000},
                   "sales": [{"player": {"id": SORIA}, "price": 6_590_000, "user": {"id": YO}}],
                   "offers": [OFERTAS["soria_del_computer"]]},
    }
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "orden.json"
        ruta.write_text(json.dumps(orden), encoding="utf-8")
        for valor in ("1", None):
            red = []
            reloj = (lambda ahora, calendario=None:
                     {"horas_jornada": 100.0, "en_curso": False})
            with _Interruptores({ENV: valor, ENV_ORDEN: "1"}), _Sustituye(
                    [(orden_mod, "RUTA", ruta), (orden_mod, "el_reloj", reloj)]):
                s = orden_mod.correr({"snapshot": foto}, escritor_factory=_fabrica(red),
                                     ruta=ruta, ahora=datetime(2026, 12, 23, 10, tzinfo=timezone.utc),
                                     calendario=Path(carpeta) / "sin_calendario.json")
            assert [a["accion"] for a in s["acciones"]] == ["ACEPTAR_OFERTA_DEL_COMPUTER"], s
            assert [e["metodo"] for e in red] == ["PUT"], (valor, red)
            assert s["hechas"][0]["exito"] is True, s


def test_solo_el_cierre_marca_y_solo_la_orden_da_de_la_orden():
    import ast

    marcan, dan = [], []
    for ruta in sorted((RAIZ / "src").rglob("*.py")):
        if ruta.name.startswith("test_"):
            continue
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        if '"cierre": True' in texto:
            marcan.append(ruta.name)
        if "de_la_orden=True" in texto:
            dan.append(ruta.name)
    assert marcan == ["el_cierre_de_la_jornada.py"], marcan
    assert dan == ["la_orden_del_gestor.py"], dan
    orden = (RAIZ / "src" / "actions" / "la_orden_del_gestor.py").read_text(encoding="utf-8")
    assert orden.count("de_la_orden=True") == 1
    arbol = ast.parse(orden)
    correr = next(n for n in arbol.body if isinstance(n, ast.FunctionDef) and n.name == "correr")
    assert "ejecutar(acciones, escritor_factory(), de_la_orden=True)" in ast.get_source_segment(
        orden, correr)
    # El cierre no pasa permiso (lo da `ejecutar`): solo lee los conservados
    # (`_los_conservados`, una vez) y marca `para_el_0` en su venta de uno.
    cierre = (RAIZ / "src" / "actions" / "el_cierre_de_la_jornada.py").read_text(encoding="utf-8")
    assert "permiso_de_conservar" not in cierre
    assert cierre.count("from src.analysis.conservar_se_respeta import los_conservados") == 1
    assert "ejecutar(escrituras, escritor_factory())" in cierre
    marcan_el_0 = sorted(r.name for r in (RAIZ / "src").rglob("*.py")
                         if not r.name.startswith("test_")
                         and '"para_el_0":' in r.read_text(encoding="utf-8", errors="ignore"))
    assert marcan_el_0 == ["el_cierre_de_la_jornada.py"], marcan_el_0
    assert '**({"para_el_0": pid in para_el_0} if pid in conservados else {})' in cierre
    # Solo `ejecutar` da el permiso (y el escritor lo recibe).
    tienen = sorted(r.name for r in (RAIZ / "src").rglob("*.py")
                    if not r.name.startswith("test_")
                    and "permiso_de_conservar" in r.read_text(encoding="utf-8", errors="ignore"))
    assert tienen == ["conservar_se_respeta.py", "la_orden_del_gestor.py",
                      "write_client.py"], tienen


# ============================================================
# 6. LOS DEMAS ESCRITORES
# ============================================================

def test_la_ronda_no_vende_ni_publica_a_un_conservado_de_su_libro():
    from src.actions import la_ronda_de_la_manana as R

    yo, del_libro, otro = 77, GUIDO, 777_050
    plantilla = [{"id": del_libro, "price": 2_800_000}, {"id": otro, "price": 3_000_000}] + \
        [{"id": 777_100 + n, "price": 1_000_000} for n in range(9)]
    catalogo = {str(p["id"]): {"price": p["price"], "priceIncrement": -10_000, "status": "ok",
                               "points": 30, "playedHome": 5, "playedAway": 5}
                for p in plantilla}
    foto = {"league": {"user": {"id": yo}},
            "market": {"status": {"balance": 2_000_000, "maximumBid": 20_000_000},
                       "sales": [], "offers": [
                           {"id": 81, "status": "waiting", "amount": 2_900_000, "from": None,
                            "requestedPlayers": [{"id": del_libro}]}]},
            "my_team": plantilla, "catalog": {"data": {"players": catalogo}}}

    class _Escritor:
        llamadas = []

        def _ok(self, *a, **k):
            type(self).llamadas.append(k)
            return {"sent": True, "success": True, "http_status": 200}

        accept_offer = list_player_for_sale = cancel_bid = place_bid = _ok

    def vuelta(carpeta, valor):
        ruta = Path(carpeta) / "la_ronda.json"
        ruta.write_text(json.dumps({str(del_libro): 2_679_900, str(otro): 2_900_000}))
        _Escritor.llamadas = []
        from src.analysis import la_proxima_jornada

        with _Interruptores({ENV: valor, ENV_ORDEN: "1", R.ENV: "1"}), _Sustituye(
                _la_orden(carpeta)
                + [(R, "horas_a_la_jornada", lambda ahora, *a, **k: 70.0),
                   (R, "_puede_escribir", lambda ahora: True),
                   (la_proxima_jornada, "jornada_en_curso", lambda *a, **k: False)]):
            s = R.correr({"snapshot": foto}, 600, escritor_factory=_Escritor,
                         ahora=datetime(2026, 12, 23, 9, 10, tzinfo=timezone.utc),
                         libro_ruta=ruta)
        return {(a["accion"], a["player_id"]) for a in s["acciones"]
                if a["accion"] != "PUJAR"}

    with tempfile.TemporaryDirectory() as carpeta:
        apagado = vuelta(carpeta, None)
        encendido = vuelta(carpeta, "1")
    assert ("ACEPTAR_OFERTA_DEL_COMPUTER", del_libro) in apagado, apagado
    assert ("PONER_A_LA_VENTA", otro) in apagado, apagado
    assert encendido == apagado - {("ACEPTAR_OFERTA_DEL_COMPUTER", del_libro)}, encendido
    fuente = inspect.getsource(R.correr)
    # Los conservados van aparte (`no_se_vende`), no en sus `protegidos`.
    assert "protegidos=protegidos()," in fuente and "**con_los_conservados," in fuente


def test_los_chollos_no_revenden_a_un_conservado():
    from src.actions import los_chollos as C

    libro = {str(GUIDO): 2_000_000, "555": 300_000}
    vistos = []
    with tempfile.TemporaryDirectory() as carpeta:
        for valor, esperado in ((None, {str(GUIDO), "555"}), ("1", {"555"})):
            with _Interruptores({ENV: valor, ENV_ORDEN: "1"}), _Sustituye(_la_orden(carpeta)):
                visto = C._sin_los_conservados(libro)
            vistos.append(visto)
            assert set(visto) == esperado, visto
        assert libro == {str(GUIDO): 2_000_000, "555": 300_000}, "el libro guardado no cambia"
        acciones = C.decidir(mercado={}, valores={GUIDO: 2_800_000, 555: 400_000}, estados={},
                             nuestras_pujas={}, plantilla={GUIDO, 555},
                             ofertas_del_computer={GUIDO: {"offer_id": 81, "amount": 2_900_000}},
                             en_venta=set(), maximo_de_puja=0, saldo=0, minutos_al_reset=None,
                             horas_jornada=100, libro=vistos[1])
    assert [(a["accion"], a["player_id"]) for a in acciones] == [("PONER_A_LA_VENTA", 555)]
    assert "libro=_sin_los_conservados(libro)" in inspect.getsource(C.correr)


def test_la_mejora_y_la_rotacion_no_eligen_a_un_conservado_como_el_que_sale():
    from src.actions import la_mejora_del_once as M
    from src.actions import la_rotacion as T

    with tempfile.TemporaryDirectory() as carpeta:
        with _Interruptores({ENV: "1", ENV_ORDEN: "1"}), _Sustituye(_la_orden(carpeta)):
            assert M._con_los_conservados({YAMAL}, {}) == {YAMAL, SORIA, ROBERTO, GUIDO, HERRERA}
            assert M._con_los_conservados({1}, {"conservados": [GUIDO]}) == {1, GUIDO}
            # Las guardias de la mejora que traen sus protegidos y no sus
            # conservados: no se mezcla la orden de produccion.
            ids = {1}
            assert M._con_los_conservados(ids, {"protegidos": [1]}) is ids
            assert T._con_los_conservados(set(), Path(carpeta) / "orden.json") == {
                YAMAL, SORIA, ROBERTO, GUIDO, HERRERA}
    assert "_con_los_conservados(" in inspect.getsource(M.correr)
    rot = inspect.getsource(T.correr)
    assert "no_rotar=_con_los_conservados(no_rotados(orden_ruta, ahora), orden_ruta, ahora)" in rot


def _la_ronda_con_cartera(no_se_vende, saldo):
    """`la_ronda_de_la_manana.decidir` con la cartera: Isi (en el libro, en la
    plantilla, 3 M) y un candidato del mercado de 1 M que sube."""
    from src.actions import la_ronda_de_la_manana as R

    isi, candidato = 5069, 777_001
    fichas = {isi: {"price": 3_000_000, "priceIncrement": -1_000, "status": "ok",
                    "points": 30, "playedHome": 5, "playedAway": 5},
              candidato: {"price": 1_000_000, "priceIncrement": 60_000, "status": "ok",
                          "points": 40, "playedHome": 5, "playedAway": 5}}
    plantilla = {isi} | {777_100 + n for n in range(10)}
    traza = {}
    acciones = R.decidir(
        mercado={candidato: 1_000_000}, fichas=fichas, nuestras_pujas={},
        plantilla=plantilla, ofertas_del_computer={isi: {"offer_id": 81, "amount": 3_100_000}},
        en_venta=set(), maximo_de_puja=20_000_000, minutos_al_reset=600, horas_jornada=100.0,
        libro={str(isi): 2_600_000}, protegidos=set(), cartera=True, saldo=saldo,
        traza=traza, **({"no_se_vende": no_se_vende} if no_se_vende is not None else {}))
    return acciones, traza, isi, candidato


def test_la_ronda_no_cuenta_a_un_conservado_en_el_colchon():
    """El colchon de la cartera ya no cuenta a Isi (en el libro y en
    conservar) al 92 %: baja 0,92 x 3 M y la puja que antes cabia ya no
    cabe. Sin `no_se_vende`, el de siempre. Y `cabe_en_el_colchon` (la del
    motor viejo), igual."""
    from src.actions import la_ronda_de_la_manana as R

    for saldo in (0, -2_000_000):
        antes, traza_antes, isi, candidato = _la_ronda_con_cartera(None, saldo)
        ahora, traza_ahora, _, _ = _la_ronda_con_cartera({isi}, saldo)
        # El colchon baja justo 0,92 x su precio (y la ronda corta: no queda).
        assert abs(traza_antes["colchon"] - traza_ahora["colchon"] - 0.92 * 3_000_000) < 1, (
            traza_antes, traza_ahora)
        assert traza_ahora["corte"] == "COLCHON_AGOTADO", traza_ahora
        assert ("PUJAR", candidato) in {(a["accion"], a["player_id"]) for a in antes}, antes
        assert ("PUJAR", candidato) not in {(a["accion"], a["player_id"]) for a in ahora}, ahora
        # La salida tampoco vende a Isi (la oferta pasaria del suelo).
        assert ("ACEPTAR_OFERTA_DEL_COMPUTER", isi) in {
            (a["accion"], a["player_id"]) for a in antes}, antes
        assert isi not in {a["player_id"] for a in ahora}, ahora
    # Con saldo 0: el colchon era 2.760.000; ahora 0 y la ronda corta.
    _, traza, _, _ = _la_ronda_con_cartera({5069}, 0)
    assert traza["corte"] == "COLCHON_AGOTADO" and traza["colchon"] == 0, traza
    _, traza, _, _ = _la_ronda_con_cartera(None, 0)
    assert traza["colchon"] == 0.92 * 3_000_000, traza

    # `cabe_en_el_colchon`, con su interruptor y la orden.
    foto = {"league": {"user": {"id": 77}},
            "market": {"status": {"balance": 0, "maximumBid": 5_000_000}, "sales": [],
                       "offers": []},
            "my_team": [{"id": GUIDO, "price": 3_000_000}],
            "catalog": {"data": {"players": {str(GUIDO): {"price": 3_000_000}}}}}
    with tempfile.TemporaryDirectory() as carpeta:
        libro = Path(carpeta) / "la_ronda.json"
        libro.write_text(json.dumps({str(GUIDO): 2_600_000}), encoding="utf-8")
        vistos = {}
        for valor in (None, "1"):
            with _Interruptores({ENV: valor, ENV_ORDEN: "1"}), _Sustituye(_la_orden(carpeta)):
                vistos[valor] = R.cabe_en_el_colchon(foto, 999, 1_000_000, libro_ruta=libro)
    assert vistos[None]["colchon"] == int(0.92 * 3_000_000) and vistos[None]["cabe"], vistos
    assert vistos["1"]["colchon"] == 0 and vistos["1"]["cabe"] is False, vistos


def test_la_ronda_puede_volver_a_comprar_a_un_conservado_que_ya_no_es_nuestro():
    """Los conservados solo saltan la SALIDA: un jugador del mercado que sigue
    en `conservar` (lo vendio el cierre o la orden, y el gestor aun no lo ha
    quitado) se puede volver a comprar, y la traza no lo apunta PROTEGIDO."""
    from src.actions import la_ronda_de_la_manana as R

    fichas = {GUIDO: {"price": 1_000_000, "priceIncrement": 60_000, "status": "ok",
                      "points": 40, "playedHome": 5, "playedAway": 5}}
    vistos = {}
    for no_se_vende in (None, {GUIDO}):
        traza = {}
        acciones = R.decidir(
            mercado={GUIDO: 1_000_000}, fichas=fichas, nuestras_pujas={},
            plantilla={777_100 + n for n in range(10)}, ofertas_del_computer={},
            en_venta=set(), maximo_de_puja=20_000_000, minutos_al_reset=600,
            horas_jornada=100.0, libro={}, protegidos=set(), traza=traza,
            **({"no_se_vende": no_se_vende} if no_se_vende is not None else {}))
        vistos[bool(no_se_vende)] = ([(a["accion"], a["player_id"]) for a in acciones],
                                     [m.get("freno") for m in traza.get("mercado") or []])
    assert vistos[False] == vistos[True], vistos
    assert ("PUJAR", GUIDO) in vistos[True][0] and "PROTEGIDO" not in vistos[True][1], vistos
    # Y `correr` le pasa los conservados aparte, solo con el interruptor.
    with tempfile.TemporaryDirectory() as carpeta:
        with _Interruptores({ENV: "1", ENV_ORDEN: "1"}), _Sustituye(_la_orden(carpeta)):
            assert R._no_se_vende() == {"no_se_vende": {YAMAL, SORIA, ROBERTO, GUIDO, HERRERA}}
        with _Interruptores({ENV: "1", ENV_ORDEN: "1"}), _Sustituye(
                _la_orden(carpeta, ORDEN_CADUCADA, "caducada")):
            assert R._no_se_vende() == {}


def _el_cierre(T, **k):
    from src.actions.el_cierre_de_la_jornada import decidir

    base = dict(plantilla=T.PLANTILLA, ctx=T._ctx(), horas=30.0, saldo=-200_000, pujas={},
                intocables={"yamal"}, protegidos={9}, objetivo=1_000_000,
                ofertas={p["id"]: {"offer_id": 5000 + p["id"], "amount": int(p["price"] * 0.95)}
                         for p in T.PLANTILLA})
    base.update(k)
    return decidir(**base)


def _el_fixture_del_cierre():
    """`test_el_cierre_de_la_jornada_v1` (su plantilla, su calendario y sus
    fotos). Se importa fuera de `_Interruptores` (al importarse quita del
    entorno el modo seguro y el colchon)."""
    import src.analysis.test_el_cierre_de_la_jornada_v1 as T

    return T


def test_el_cierre_solo_vende_a_un_conservado_para_llegar_a_0():
    """Con el colchon de 1 M y en dos pasadas (V6). Si sin el conservado se
    llega a 0, no se vende (se elige a otro, sin `para_el_0` ni segunda
    pasada). Si sin conservados no se llega, se vende el minimo de
    conservados que cubre lo que falta, con `para_el_0: True`, y ninguno
    mas para el colchon. El que el cierre elegia solo para el colchon, si
    es conservado, ya no se elige. Sin conservados, la decision de siempre,
    letra a letra."""
    T = _el_fixture_del_cierre()
    banquillo = {p["id"] for p in T.PLANTILLA} - set(T.ONCE)
    with _Interruptores({}):
        hoy = _el_cierre(T)
        assert _el_cierre(T, conservados=frozenset()) == hoy
        hasta_0 = set(hoy["vender_hasta_0"])
        colchon = set(hoy["vender"]) - hasta_0
        # Regla 24: el caso existe (uno para llegar a 0 y otro solo para el colchon).
        assert hasta_0 and colchon, hoy
        assert banquillo == {11, 13, 14, 15, 16}, banquillo
        uno_0, uno_colchon = sorted(hasta_0)[0], sorted(colchon)[0]

        # El de llegar a 0 es conservado, pero sin el se llega: no se vende.
        d = _el_cierre(T, conservados={uno_0})
        assert uno_0 not in d["vender"] and d["vender_hasta_0"], d
        assert d["caja_proyectada"] >= 0 and "la_segunda_pasada" not in d, d
        assert ("ACEPTAR_OFERTA_DEL_COMPUTER", uno_0) not in {
            (a["accion"], a["player_id"]) for a in d["acciones"]}, d["acciones"]
        assert not any(a.get("para_el_0") for a in d["acciones"]), d["acciones"]
        assert d["conservados_solo_para_el_0"] == [uno_0], d

        # Todo el banquillo es conservado: sin ellos no se llega a 0, y se
        # vende el minimo que lo cubre (el B3, 475.000 para 200.000), con su
        # permiso; ninguno mas para el colchon (se queda corto).
        d = _el_cierre(T, conservados=banquillo)
        assert d["vender"] == d["vender_hasta_0"] == [15], d
        segunda = d["la_segunda_pasada"]
        assert segunda["se_venden"] is True and segunda["conservados"] == [15], segunda
        assert segunda["falta_sin_conservados"] == 200_000, segunda
        assert segunda["falta_con_conservados"] == 0 and segunda["niveles"] == ["banquillo"]
        venta = next(a for a in d["acciones"] if a["accion"] == "ACEPTAR_OFERTA_DEL_COMPUTER")
        assert venta["player_id"] == 15 and venta["para_el_0"] is True, venta
        assert venta["cierre"] is True, venta
        assert [a["player_id"] for a in d["acciones"]
                if a["accion"] == "ACEPTAR_OFERTA_DEL_COMPUTER"] == [15], d["acciones"]
        assert d["motivo"] == "BAJO_EL_COLCHON" and d["falta"] > 0, d

        # El que solo era para el colchon es conservado: ya no se elige.
        d = _el_cierre(T, conservados={uno_colchon})
        assert uno_colchon not in d["vender"], d
        assert ("ACEPTAR_OFERTA_DEL_COMPUTER", uno_colchon) not in {
            (a["accion"], a["player_id"]) for a in d["acciones"]}, d["acciones"]
        assert set(d["vender_hasta_0"]) == hasta_0, d
    assert "para_el_0" not in json.dumps(hoy), "sin conservados, ni la clave"
    assert "la_segunda_pasada" not in json.dumps(hoy), "sin conservados, ni la clave"


def test_el_cierre_vende_al_conservado_de_la_cartera_solo_si_hace_falta():
    """LA CARTERA: en rojo, el once se hace sin el inventario de la ronda y
    el de la ronda alineado es el ultimo recurso. Un conservado de la ronda
    (F1, el 10, titular) no sale del once por la regla de la cartera ni es
    ultimo recurso; si el banquillo cubre lo que falta, se queda. Solo si
    sin conservados no se llega a 0, la segunda pasada (V6) lo vende, con
    `para_el_0`, a menos de 40 h, y el once se rehace sin el; a 40 h o mas,
    no (el plan dice que lo venderia). El que no es conservado, como
    siempre."""
    T = _el_fixture_del_cierre()
    with _Interruptores({}):
        k = dict(cartera=True, inventario={10}, especulativas={10}, objetivo=0,
                 once_escrito=T.ONCE)
        hoy = _el_cierre(T, saldo=-20_000_000, **k)
        assert 10 not in hoy["once"]["ids"] and hoy["once"].get("sin_la_cartera"), hoy["once"]
        assert 10 in (hoy.get("ultimo_recurso") or []), hoy

        # El banquillo cubre: el conservado de la cartera se queda en el once.
        d = _el_cierre(T, conservados={10}, saldo=-2_000_000, **k)
        assert d["falta"] == 0 and d["vender"], d
        assert 10 in d["once"]["ids"] and not d["once"].get("sin_la_cartera"), d["once"]
        assert 10 not in d["vender"] and "la_segunda_pasada" not in d, d

        # El banquillo no cubre: la segunda pasada lo vende para llegar a 0.
        d = _el_cierre(T, conservados={10}, saldo=-20_000_000, **k)
        segunda = d["la_segunda_pasada"]
        assert segunda["se_venden"] is True and segunda["conservados"] == [10], segunda
        assert segunda["niveles"] == ["cartera"], segunda
        assert segunda["falta_con_conservados"] < segunda["falta_sin_conservados"], segunda
        assert 10 in d["vender"] and 10 not in (d.get("ultimo_recurso") or []), d
        venta = next(a for a in d["acciones"] if a["accion"] == "ACEPTAR_OFERTA_DEL_COMPUTER"
                     and a["player_id"] == 10)
        assert venta["para_el_0"] is True, venta
        assert 10 not in d["once"]["ids"], d["once"]
        assert d["once"]["sin_los_conservados_vendidos"] == [10], d["once"]
        assert not d["once"].get("sin_la_cartera"), d["once"]

        # A 40 h o mas, no: el plan dice que lo venderia.
        d = _el_cierre(T, conservados={10}, saldo=-20_000_000, horas=50.0, **k)
        assert 10 in d["once"]["ids"] and 10 not in d["vender"], d
        assert d["la_segunda_pasada"]["se_venden"] is False, d["la_segunda_pasada"]
        assert d["la_segunda_pasada"]["conservados"] == [10], d["la_segunda_pasada"]
        assert not any(a.get("para_el_0") for a in d["acciones"]), d["acciones"]

        # La adopcion no cambia: sigue mirando el inventario entero.
        assert _el_cierre(T, conservados={10}, cartera=True, inventario={10},
                          once_escrito=T.ONCE, saldo=50_000_000)["adoptar"] == [10]


def test_el_cierre_suelta_al_que_sale_de_la_mejora_si_es_conservado():
    """El que sale de un cambio vivo de la mejora (B1, el 13; su relevo, el
    12, ya dentro) es conservado: el escritor le frena la venta a la mejora.
    Encendido sale de `no_vender` (como en el modo seguro) y el cierre lo
    vende para llegar a 0, con su permiso: un PUT, sin GET. Apagado, lo de
    siempre: el cierre no lo toca."""
    from src.actions import el_cierre_de_la_jornada as cierre

    T = _el_fixture_del_cierre()
    trece = [p for p in T.PLANTILLA if p["id"] in T.ONCE | {13, 15}]
    orden = {**ORDEN_SIN_TEMPORALES, "conservar": [{"player_id": 13, "nombre": "B1"}]}
    salidas = {}
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "orden.json"
        for valor in (None, "1"):
            red = []
            with _Interruptores({ENV: valor, ENV_ORDEN: "1", cierre.ENV: "1"}), _Sustituye(
                    _la_orden(carpeta, orden)):
                salidas[valor] = cierre.correr(
                    status=T._status_con(trece, T.ONCE),
                    snapshot=T._foto_con(ofertas=[(77, 13, 3_800_000), (78, 15, 480_000)],
                                         saldo=-3_000_000, plantilla=trece),
                    v10={}, libros={"ronda": {}, "chollos": {}, "mejora": {"12": {"sale": 13}}},
                    calendario=T.CAL, orden_ruta=ruta, escritor_factory=_fabrica(red),
                    ahora=datetime(2026, 10, 16, 7, 0, tzinfo=timezone.utc),
                    plan_ruta=Path(carpeta) / "el_cierre.json")
            salidas[valor]["red"] = red
    apagado, encendido = salidas[None], salidas["1"]
    assert 13 not in apagado["decision"]["vender"], apagado["decision"]
    assert "conservar_no_vender" not in apagado and "conservar_no_vender" not in apagado["plan"]
    assert encendido["conservar_no_vender"] == [13], encendido
    assert encendido["plan"]["conservar_no_vender"] == [13], encendido["plan"]
    assert encendido["decision"]["vender"] == [13], encendido["decision"]
    venta = next(a for a in encendido["acciones"]
                 if a["accion"] == "ACEPTAR_OFERTA_DEL_COMPUTER" and a["player_id"] == 13)
    assert venta["para_el_0"] is True, venta
    assert [e["metodo"] for e in encendido["red"] if e["metodo"] != "POST"] == ["PUT"], \
        encendido["red"]
    hecha = next(h for h in encendido["hechas"] if h["player_id"] == 13
                 and h["accion"] == "ACEPTAR_OFERTA_DEL_COMPUTER")
    assert hecha["exito"] is True, hecha


# ============================================================
# 7. NUNCA LANZA
# ============================================================

def test_nunca_lanza():
    from src.analysis import conservar_se_respeta as pieza
    import src.actions.la_orden_del_gestor as orden_mod

    def _revienta(*a, **k):
        raise RuntimeError("revienta")

    basuras = (None, 3, "x", [], {}, [None], {"a": 1}, object(), float("nan"), -1, True)
    with tempfile.TemporaryDirectory() as carpeta:
        for orden in (ORDEN_SIN_TEMPORALES, '{"caduca": "2099-12-31", "conservar": [',
                      {"caduca": "2099-12-31T23:59:00+01:00", "conservar": [{"player_id": "x"}]}):
            with _Interruptores({ENV: "1", ENV_ORDEN: "1"}), _Sustituye(
                    _la_orden(carpeta, orden)):
                for b in basuras:
                    pieza.los_que_no_publica_la_liquidez(b)
                    pieza.fuera_los_conservados(b)
                    pieza.fuera_los_conservados([b], b)
                    pieza.con_los_conservados(b)
                    pieza.con_los_conservados(b, conservados=b)
                    pieza.sin_los_conservados(b)
                    pieza.el_permiso(b, b, b)
                    pieza.lo_que_frena(b, b, b)
                    pieza.guardar(b, b, b)
                    pieza.guardar(_fabrica([])(), b)
        with _Interruptores({ENV: "1", ENV_ORDEN: "1"}), _Sustituye(
                [(orden_mod, "conservados", _revienta)]):
            assert pieza.los_conservados() == frozenset()
            assert pieza.guardar(_fabrica([])(), 71001) is None
            ids = {1}
            assert pieza.con_los_conservados(ids) is ids
        # Si la pieza no se puede importar, el escritor escribe como siempre.
        import builtins

        real = builtins.__import__

        def _sin_la_pieza(nombre, *a, **k):
            if nombre == "src.analysis.conservar_se_respeta":
                raise ImportError("sin la pieza")
            return real(nombre, *a, **k)

        red = []
        with _Interruptores({ENV: "1", ENV_ORDEN: "1"}), _Sustituye(
                _la_orden(carpeta) + [(builtins, "__import__", _sin_la_pieza)]):
            r = _fabrica(red)().accept_offer(offer_id=71001, execute=True)
        assert r["sent"] is True and [e["metodo"] for e in red] == ["PUT"], red


# ============================================================
# 8. LA MEDIDA
# ============================================================

def test_la_medida_fecha_a_fecha():
    """La medida (rehecha el 23/12): cada publicacion con la orden VIGENTE ese
    dia (no la de hoy), tambien de los ya vendidos; dentro de un hueco del
    historial, dudosa salvo que el `por_que` de la entrada diga la fecha;
    quien publico, solo si un libro lo dice (el embudo, el plan del
    cierre) y si no, tres cubos sin atribuir; las ventas de los que estaban
    en `conservar` y quien las hizo; las ofertas, lo que main ya frenaba y
    lo nuevo; los conservados en venta ahora."""
    from scripts import conservar_se_respeta as medida

    cabrera, otro = 11800, 3159
    v1 = {**ORDEN_SIN_TEMPORALES,
          "conservar": [{"player_id": SORIA, "nombre": "David Soria"},
                        {"player_id": ROBERTO, "nombre": "Roberto Fernández"},
                        {"player_id": cabrera, "nombre": "Cabrera"},
                        {"player_id": HERRERA, "nombre": "Sergio Herrera"},
                        {"player_id": otro, "nombre": "Otro"}],
          "viajes": {"candidatos": [{"player_id": cabrera, "nombre": "Cabrera"}]}}
    v2 = {**ORDEN_SIN_TEMPORALES,
          "conservar": [{"player_id": SORIA, "nombre": "David Soria"},
                        {"player_id": ROBERTO, "nombre": "Roberto Fernández"}],
          "proteger": [{"player_id": YAMAL}, {"player_id": ROBERTO}]}
    v3 = {**v2, "conservar": v2["conservar"] + [
        {"player_id": GUIDO, "nombre": "Guido Rodríguez", "por_que": "15/12: titular."}]}
    versiones = [
        {"commit": "v1", "at": "2026-12-01T00:00:00+00:00", "hueco_antes": True,
         "asunto": "primera", "orden": v1},
        {"commit": "v2", "at": "2026-12-10T00:00:00+00:00", "hueco_antes": False,
         "asunto": "Orden: Cabrera vendido; fuera del viaje y de conservar", "orden": v2},
        # Un hueco antes: Guido entra el 15/12 (su `por_que`), no el 20/12.
        {"commit": "v3", "at": "2026-12-20T00:00:00+00:00", "hueco_antes": True,
         "asunto": "libros", "orden": v3},
    ]
    jornadas = [
        {"jornada": 15, "inicio": "2026-12-06T20:00:00+00:00", "fin": "2026-12-07T22:00:00+00:00"},
        {"jornada": 16, "inicio": "2026-12-13T20:00:00+00:00", "fin": "2026-12-14T22:00:00+00:00"},
        {"jornada": 17, "inicio": "2026-12-19T15:00:00+00:00", "fin": "2026-12-21T22:00:00+00:00"},
    ]

    def pub(pid, cuando, visto=None):
        return {"player_id": pid, "player_name": f"J{pid}", "first_listed_at": cuando,
                "last_seen": visto or cuando, "listed_price": 1}

    publicaciones = [
        pub(SORIA, "2026-12-05T06:20:00+00:00"),         # en la ventana del cierre
        pub(SORIA, "2026-12-08T06:20:00+00:00", "2026-12-23T09:30:00+00:00"),  # suelta
        pub(cabrera, "2026-12-02T06:20:00+00:00"),       # el embudo: el cierre
        pub(cabrera, "2026-12-03T06:20:00+00:00"),       # el embudo: la ronda
        pub(ROBERTO, "2026-12-12T06:20:00+00:00"),       # en proteger
        pub(MARC, "2026-12-12T06:20:00+00:00", "2026-12-20T00:00:00+00:00"),  # libre
        pub(GUIDO, "2026-12-14T06:20:00+00:00"),         # aun no era conservado
        pub(GUIDO, "2026-12-16T06:20:00+00:00", "2026-12-23T10:00:00+00:00"),  # la ronda
        pub(SORIA, "2026-11-01T06:20:00+00:00"),         # antes de `desde`
    ]
    escrituras = [
        {"at": "2026-12-02T06:15:00+00:00", "metodo": "list_player_for_sale",
         "jugador": cabrera, "origen": "src.actions.el_cierre_de_la_jornada:correr"},
        {"at": "2026-12-03T06:18:00+00:00", "metodo": "list_player_for_sale",
         "jugador": cabrera, "origen": "src.actions.la_ronda_de_la_manana:correr"},
        {"at": "2026-12-05T10:00:00+00:00", "metodo": "accept_offer",
         "jugador": HERRERA, "origen": "src.actions.el_cierre_de_la_jornada:correr"},
    ]
    censo = [
        {"at": "2026-12-12T06:24:00+00:00", "players": [
            {"name": "David Soria", "amount": 4_000_000},
            {"name": "Roberto Fernández", "amount": 7_000_000},
            {"name": "Marc Santos", "amount": 400_000}]},
        {"at": "2026-12-16T06:24:00+00:00", "players": [
            {"name": "Guido Rodríguez", "amount": 2_800_000}]},
    ]
    nombres = {SORIA: "David Soria", GUIDO: "Guido Rodríguez", ROBERTO: "Roberto Fernández",
               MARC: "Marc Santos"}
    r = medida.medir(versiones=versiones, publicaciones=publicaciones,
                     de_la_ronda={GUIDO: "2026-12-11T20:14:00+00:00"}, ofertas=censo,
                     jornadas=jornadas, desde="2026-12-01T00:00:00+00:00",
                     hasta="2026-12-23T10:00:00+00:00", orden_de_hoy=v3,
                     escrituras=escrituras, nombres=nombres)
    por = {(f["player_id"], f["cuando"][:10]): f for f in r["publicaciones"]}
    assert len(r["publicaciones"]) == 8, r["publicaciones"]
    esperado = {
        (SORIA, "2026-12-05"): (None, medida.VENTANA, medida.NO_SE_SABE),
        (SORIA, "2026-12-08"): (None, medida.OTRA, medida.NO_SE_SABE),
        (cabrera, "2026-12-02"): ("EL_CIERRE", None, medida.PASA),
        (cabrera, "2026-12-03"): ("LA_RONDA", None, medida.FRENADA),
        (ROBERTO, "2026-12-12"): (None, medida.VENTANA, medida.YA_PROTEGER),
        (MARC, "2026-12-12"): (None, medida.VENTANA, medida.NO_ERA),
        (GUIDO, "2026-12-14"): (None, medida.DE_LA_RONDA, medida.NO_ERA),
        (GUIDO, "2026-12-16"): (None, medida.DE_LA_RONDA, medida.PROBABLE),
    }
    for clave, (quien, cubo, encendido) in esperado.items():
        f = por[clave]
        assert (f["quien"], f["cubo"], f["encendido"]) == (quien, cubo, encendido), (clave, f)
    # La orden de cada fecha, no la de hoy: Cabrera (ya vendido) era conservado
    # con la v1; Guido, desde el 15/12 por su `por_que` (resuelta, no dudosa).
    assert por[(cabrera, "2026-12-02")]["orden"] == "v1"
    assert por[(GUIDO, "2026-12-16")]["resuelta"] and not por[(GUIDO, "2026-12-16")]["dudosa"]
    assert por[(GUIDO, "2026-12-14")]["era_conservado"] is False
    assert (r["cota_inferior"], r["probables"], r["cota_superior"]) == (1, 2, 4), r
    assert r["de_conservados"] == 6 and r["de_conservados_fuera_de_proteger"] == 5, r
    assert r["por_cubo"] == {medida.VENTANA: 1, medida.OTRA: 1, medida.DE_LA_RONDA: 1,
                             "EL_CIERRE": 1, "LA_RONDA": 1}, r["por_cubo"]
    # Las ventas: Cabrera por los viajes (la orden), Herrera por el cierre (el
    # embudo), el otro sin saber quien.
    ventas = {v["player_id"]: v for v in r["ventas"]}
    assert sorted(ventas) == [otro, cabrera, HERRERA], r["ventas"]
    assert ventas[cabrera]["quien"] == "LA_ORDEN (viajes)" and ventas[cabrera]["encendido"] == "PASA"
    assert ventas[cabrera]["asunto"].startswith("Orden: Cabrera vendido")
    assert ventas[HERRERA]["quien"] == "EL_CIERRE" and ventas[HERRERA]["encendido"] == "PASA"
    assert ventas[otro]["quien"] == medida.NO_SE_SABE
    assert ventas[otro]["encendido"] == "SOLO_LA_ORDEN_O_EL_CIERRE_PARA_LLEGAR_A_0"
    # Las ofertas: Soria, solo el cierre para llegar a 0; Guido (del libro de
    # la ronda), tampoco la ronda; Roberto, ya en proteger; Marc, libre.
    ofertas = {o["player_id"]: o for o in r["ofertas"]}
    assert sorted(ofertas) == sorted([SORIA, GUIDO, ROBERTO]), r["ofertas"]
    assert ofertas[SORIA]["nuevo"] == "el cierre, solo para llegar a 0"
    assert ofertas[GUIDO]["nuevo"].startswith("la ronda ya no la acepta")
    assert ofertas[ROBERTO]["nuevo"].startswith("NADA") and ofertas[ROBERTO]["dias_fuera_de_proteger"] == 0
    # En venta ahora (vistos hasta 90 min antes de lo ultimo), con la orden de hoy.
    ahora = {a["player_id"]: a for a in r["en_venta_ahora"]}
    assert sorted(ahora) == sorted([SORIA, GUIDO]), r["en_venta_ahora"]
    assert ahora[GUIDO]["cubo"] == medida.DE_LA_RONDA and ahora[GUIDO]["retirar"] is True
    # Sin version anterior: SIN_ORDEN, no cuenta.
    r = medida.medir(versiones=versiones, publicaciones=publicaciones, de_la_ronda={},
                     ofertas=[], jornadas=jornadas, desde="2026-10-01", hasta="2026-11-30")
    assert [f["encendido"] for f in r["publicaciones"]] == [medida.SIN_ORDEN], r
    assert r["sin_orden"] == 1 and r["cota_superior"] == 0
    # Las jornadas del calendario de cambios: el aplazado no estira la jornada.
    cambios = [
        {"detected_at": "1", "type": "MATCH_ADDED", "matchday": 1, "home": "A", "away": "B",
         "new_kickoff": "2026-08-15T19:30:00+02:00"},
        {"detected_at": "1", "type": "MATCH_ADDED", "matchday": 1, "home": "C", "away": "D",
         "new_kickoff": "2026-08-16T21:00:00+02:00"},
        {"detected_at": "1", "type": "MATCH_ADDED", "matchday": 1, "home": "E", "away": "F",
         "new_kickoff": "2026-08-16T17:00:00+02:00"},
        {"detected_at": "2", "type": "KICKOFF_CHANGED", "matchday": 1, "home": "E", "away": "F",
         "new_kickoff": "2026-09-30T21:00:00+02:00"},
    ]
    assert medida.las_jornadas(cambios) == [{"jornada": 1, "inicio": "2026-08-15T17:30:00+00:00",
                                             "fin": "2026-08-16T21:00:00+00:00"}]
    assert medida.en_la_ventana_del_cierre(jornadas, "2026-12-05T06:20:00+00:00") is True
    assert medida.en_la_ventana_del_cierre(jornadas, "2026-12-07T06:20:00+00:00") is False
    assert medida._fecha_del_por_que({"por_que": "30/12: x"}, "2027-01-03T00:00:00+00:00").year == 2026
    # Con basura no lanza.
    for b in (None, [], {}, "x"):
        medida.medir(versiones=b, publicaciones=b, de_la_ronda=None, ofertas=b, jornadas=b,
                     desde="", hasta=None, orden_de_hoy=b, escrituras=b, planes=b)
    assert medida.las_jornadas(None) == [] and medida.la_primera_puja_de_la_ronda(None) == {}
    # Con los datos de verdad y el git local no lanza (no se mira el numero:
    # cambian cada hora). La orden de hoy sale del historial.
    versiones_de_verdad = medida.las_ordenes()
    assert versiones_de_verdad and all(isinstance(v["orden"], dict) for v in versiones_de_verdad)
    assert [v["at"] for v in versiones_de_verdad] == sorted(v["at"] for v in versiones_de_verdad)
    texto = medida.informe(medida.medir_con_los_libros())
    assert "CONSERVAR SE RESPETA" in texto and "EN VENTA AHORA" in texto


# ============================================================

def medir() -> None:
    """La huella de la bateria, apagada, para `HUELLAS_DE_MAIN`."""
    todas = _huellas_apagado()
    por_entorno = {}
    for clave, huella in todas.items():
        por_entorno.setdefault(clave.split("/")[0], set()).add(huella)
    for entorno, huellas in sorted(por_entorno.items()):
        assert len(huellas) == 1, f"apagada depende de como se apague ({entorno})"
        print(f"Python {sys.version_info[:2]} {entorno}: {next(iter(huellas))}")


def main() -> int:
    if "--medir" in sys.argv:
        medir()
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
