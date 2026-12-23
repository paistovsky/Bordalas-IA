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
       atribuye las publicaciones y dice cuales habria frenado.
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
            assert ronda._con_los_conservados(ids) is ids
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
        hechas, red = _ejecuta(carpeta, [{**venta, "cierre": True}])
        assert [e["metodo"] for e in red] == ["PUT"], red
        assert hechas[0]["enviada"] is True and hechas[0]["exito"] is True, hechas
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
    cierre = {"accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "cierre": True}
    with _Interruptores({ENV: "1"}):
        assert pieza.el_permiso(cierre, real) == {"permiso_de_conservar": "EL_CIERRE"}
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
    # El cierre no cambia: ni llama a esta pieza ni pasa permiso.
    cierre = (RAIZ / "src" / "actions" / "el_cierre_de_la_jornada.py").read_text(encoding="utf-8")
    assert "conservar_se_respeta" not in cierre and "permiso_de_conservar" not in cierre
    assert "ejecutar(escrituras, escritor_factory())" in cierre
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
    assert "protegidos=_con_los_conservados(protegidos())" in fuente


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

def test_la_medida_atribuye_y_dice_lo_que_frenaria():
    from scripts import conservar_se_respeta as medida

    # La orden de hoy en pequeno: Soria y Guido, en conservar y en proteger.
    orden = {**ORDEN_SIN_TEMPORALES,
             "proteger": ORDEN_SIN_TEMPORALES["proteger"]
             + [{"player_id": SORIA}, {"player_id": GUIDO}]}
    plantilla = {SORIA: "David Soria", GUIDO: "Guido Rodríguez", MARC: "Marc Santos",
                 YAMAL: "Yamal", ROBERTO: "Roberto Fernández"}
    publicaciones = [
        # El cierre: varios a la vez.
        *[{"player_id": p, "player_name": n, "first_listed_at": "2026-12-11T22:12:16+00:00",
           "listed_price": 1} for p, n in ((SORIA, "S"), (ROBERTO, "R"), (MARC, "M"))],
        # La ronda: Guido, que la ronda pujo (aunque coincida en el minuto).
        {"player_id": GUIDO, "player_name": "G", "first_listed_at": "2026-12-11T22:12:00+00:00",
         "listed_price": 2_800_000},
        # Suelto: el motor viejo (u otro).
        {"player_id": ROBERTO, "player_name": "R", "first_listed_at": "2026-12-16T09:13:00+00:00",
         "listed_price": 7_000_000},
        # Fuera del periodo y de fuera de la plantilla.
        {"player_id": SORIA, "player_name": "S", "first_listed_at": "2026-10-01T06:00:00+00:00"},
        {"player_id": 999, "player_name": "X", "first_listed_at": "2026-12-16T09:13:00+00:00"},
    ]
    censo = [
        {"at": "2026-12-22T00:12:00+00:00", "players": [
            {"name": "Guido Rodríguez", "amount": 2_866_100, "starter": True}]},
        {"at": "2026-12-23T06:24:40+00:00", "players": [
            {"name": "Guido Rodríguez", "amount": 2_820_300, "starter": True},
            {"name": "Marc Santos", "amount": 400_000, "starter": False},
            {"name": "Nadie", "amount": 1}]},
        {"at": "2026-11-01T00:00:00+00:00", "players": [
            {"name": "Roberto Fernández", "amount": 9_000_000}]},
    ]
    r = medida.medir(orden=orden, plantilla=plantilla, publicaciones=publicaciones,
                     de_la_ronda={GUIDO}, ofertas=censo, desde="2026-12-01")
    assert r["conservados_en_la_plantilla"] == sorted([SORIA, GUIDO, ROBERTO]), r
    assert r["libres"] == [MARC], r
    por = {(p["player_id"], p["quien"]): p for p in r["publicaciones"]}
    assert len(r["publicaciones"]) == 5, r["publicaciones"]
    assert por[(SORIA, "EL_CIERRE")]["frenada"] is False
    assert por[(MARC, "EL_CIERRE")]["frenada"] is False
    assert por[(GUIDO, "LA_RONDA")]["frenada"] is True
    assert por[(ROBERTO, "EL_MOTOR_VIEJO_U_OTRO")]["frenada"] is True
    assert (r["frenadas"], r["frenadas_seguras"], r["frenadas_sueltas"]) == (2, 1, 1), r
    # Con la orden de hoy solo cuenta lo que proteger no frenaba ya (Roberto);
    # sin los de conservar en proteger, las dos.
    assert r["frenadas_que_proteger_no_frenaba"] == 1, r
    assert r["frenadas_sin_los_temporales"] == 2, r
    assert r["ofertas"] == [{
        "player_id": GUIDO, "name": "Guido Rodríguez", "dias": 2,
        "primera": "2026-12-22T00:12:00+00:00", "ultima": "2026-12-23T06:24:40+00:00",
        "ultimo_importe": 2_820_300, "maximo": 2_866_100,
        "quien_la_puede_aceptar": ["LA_ORDEN", "EL_CIERRE"], "ya_en_proteger": True}], r
    # Con basura no lanza.
    for b in (None, [], {}, "x"):
        medida.medir(orden=b, plantilla={}, publicaciones=b, de_la_ronda=set(), ofertas=b,
                     desde="")
    assert medida.la_plantilla(None) == {} and medida.los_de_la_ronda([{"mercado": [1]}]) == set()
    # Con los datos de verdad no lanza (no se mira el numero: cambian cada hora).
    texto = medida.informe(medida.medir_con_los_libros())
    assert "CONSERVAR SE RESPETA" in texto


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
