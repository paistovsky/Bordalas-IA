"""
LA ORDEN OFERTA A MANAGERS (31/12/2026, V8). Guardias de
`BORDALAS_LA_ORDEN_OFERTA_A_MANAGERS` (`src/actions/la_orden_oferta_a_managers.py`
y sus ganchos en `src/actions/la_orden_del_gestor.py`: `validar`, `decidir`,
`correr`, `el_credito_de_sus_ventas`; y en
`src/actions/la_caja_ve_la_orden.el_credito`).

QUE SE COMPRUEBA

    1. Nace apagado y fuera del YAML, se lee en un solo sitio y al llamarse,
       con el patron de la casa; tiene frase en el tablon, esta en el
       inventario de interruptores y en la verja. Sus numeros son los del
       cierre (64 h y colchon de 1 M).
    2. APAGADO = LA BASE BYTE A BYTE: la huella (sha256) de `validar`,
       `decidir`, `correr` (con un escritor de mentira), `protegidos`,
       `conservados`, `vetados`, `el_credito_de_sus_ventas` y
       `la_caja_ve_la_orden.el_credito` en 600 vueltas de mentira, con
       lineas de `fichar` con `vendedor` y `hasta` (bien y mal escritos),
       `sin_rescate`, ofertas nuestras a managers y la caja de los rivales,
       es la de la base de la V8 (3fc9ab97), sacada antes de tocar nada. Con
       "", "0" y "off", lo mismo. Apagado, la linea con vendedor se ignora
       como hoy (nada, en silencio).
    3. ENCENDIDO: la oferta sale con `seller_user_id` (por el `ejecutar` de
       la orden y hasta el cuerpo del POST del escritor de verdad, con un
       adaptador HTTP de mentira y el nombre de Pepe); caja insuficiente ->
       NADA; a 64 h -> CANCELAR; vendedor en rojo (o sin saber su caja) ->
       SIN_RESCATE; no listado -> NADA NO_ESTA_EN_EL_MERCADO; lo vende otro
       -> LO_VENDE_OTRO_MANAGER; la linea del Computer que vende un manager
       -> LO_VENDE_UN_MANAGER; oferta ya viva igual o mayor -> nada; paso el
       `hasta` o ya no esta a la venta -> CANCELAR; las guardias del
       fichar (parte del catalogo, tope de `maximumBid`, `no_pujar`).
    4. LA CAJA: la oferta viva (en la foto) y la de esta vuelta cuentan como
       puja viva en las cuentas que ya existen (el tablon de la solvencia,
       la foto de la orden, la ronda y el cierre, la caja ve la orden, la
       hucha y la ronda NO_PISA), y el cobro de `vender_si_ficha` no es
       credito.
    5. `validar` acepta los campos nuevos y rechaza los malos, solo
       encendido.
    6. Con basura no lanza.

Sin red, sin credenciales, sin `data/` y sin el reloj del sistema: la hora
se pasa y la orden y el calendario van a una carpeta temporal.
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

import src.actions.la_orden_del_gestor as orden_mod                 # noqa: E402
import src.actions.la_orden_oferta_a_managers as M                   # noqa: E402

ENV = "BORDALAS_LA_ORDEN_OFERTA_A_MANAGERS"

# Los de la verja que no se tocan (los pone ella).
DE_LA_VERJA = {"BORDALAS_VIGILA_DATA"}

YO = 14175949
MANZAGOOL, POLLO, LUISMI, MEX = 14176382, 14145555, 14156489, 14178736
SUAZO, PAPE = 38194, 30081                  # defensa (Sevilla) y medio (Villarreal)

# Sacada en la base de la V8 (3fc9ab97) antes de tocar nada, con
# `python3 -m src.analysis.test_la_orden_oferta_a_managers_v1 --huella`
# (3.11; el generador solo usa `random.Random` con semilla entera y
# `json.dumps(sort_keys=True)`, iguales en cualquier 3.x).
HUELLA_DE_LA_BASE = "38e17cb366b624c3ecdcdac7aed90e4e0ad585b0eac38e7705413b4aaa9a1775"


class _Interruptores:
    """Quita TODOS los `BORDALAS_*` (menos los de la verja) y `GITHUB_RUN_ID`
    y pone los que se pidan. La verja corre con los del YAML encendidos
    (la orden, conservar, la caja de la vuelta...), que leen y escriben
    ficheros de verdad: aqui no."""

    def __init__(self, **valores):
        self.valores = valores

    def __enter__(self):
        self.antes = dict(os.environ)
        for k in list(os.environ):
            if (k.startswith("BORDALAS_") and k not in DE_LA_VERJA) or k == "GITHUB_RUN_ID":
                os.environ.pop(k)
        for k, v in self.valores.items():
            if v is not None:
                os.environ[k] = v
        return self

    def __exit__(self, *a):
        os.environ.clear()
        os.environ.update(self.antes)


# ------------------------------------------------------------------
# LAS VUELTAS DE MENTIRA (las mismas con las que se saco la huella)
# ------------------------------------------------------------------

VENDEDORES = (MANZAGOOL, POLLO, LUISMI, MEX)
DEL_COMPUTER = (50_001, 50_002, 50_003)
NUESTROS = (60_001, 60_002, 60_003, 60_004)
JUGADORES = (SUAZO, PAPE) + DEL_COMPUTER + NUESTROS[:1] + (70_001,)
PUJAS = (1_489_900, 2_349_900, 4_730_000, 4_909_900, 9_990_000, 10_500_000)
ESTADOS = ("ok",) * 5 + ("warned", "doubt", "injured", "sanctioned", None)
SALDOS = (-4_797_451, -1, 0, 779_449, 1_000_000, 3_129_349, 6_000_000, 12_000_000, None)

CALENDARIO = {"matchdays": [
    {"matchday": 19, "first_kickoff": "2027-01-09T14:00:00+01:00",
     "matches": [{"kickoff": "2027-01-09T14:00:00+01:00"},
                 {"kickoff": "2027-01-10T21:00:00+01:00"},
                 {"kickoff": "2027-01-11T21:00:00+01:00"}]},
    {"matchday": 20, "first_kickoff": "2027-01-16T14:00:00+01:00",
     "matches": [{"kickoff": "2027-01-16T14:00:00+01:00"},
                 {"kickoff": "2027-01-18T21:00:00+01:00"}]},
]}

AHORAS = (
    datetime(2027, 1, 4, 10, 0, tzinfo=timezone.utc),     # ~123 h a la J19
    datetime(2027, 1, 6, 20, 0, tzinfo=timezone.utc),     # 65 h
    datetime(2027, 1, 6, 21, 0, tzinfo=timezone.utc),     # 64 h justas
    datetime(2027, 1, 6, 22, 0, tzinfo=timezone.utc),     # 63 h
    datetime(2027, 1, 10, 12, 0, tzinfo=timezone.utc),    # J19 jugandose
    datetime(2027, 1, 12, 9, 0, tzinfo=timezone.utc),     # ~100 h a la J20
)


def una_linea(g):
    pid = g.choice(JUGADORES)
    linea = {"player_id": pid, "nombre": f"Jugador {pid}", "puja": g.choice(PUJAS)}
    if g.random() < 0.6:
        linea["vendedor"] = g.choice(VENDEDORES * 3 + ("14176382", None, True, 0, -5, 1.5, [MEX]))
    if g.random() < 0.3:
        linea["hasta"] = g.choice(("2027-01-18T23:59:00+01:00", "2027-01-05", "2027-01-05T00:00:00",
                                   "mañana", 5, None, "2026-12-01T00:00:00+00:00"))
    if g.random() < 0.1:
        linea["la_pagan_sus_ventas"] = True
    if g.random() < 0.04:
        linea["puja"] = g.choice((None, "x", 0))
    return linea


def una_orden(g):
    fichar = [una_linea(g) for _ in range(g.randint(0, 4))]
    orden = {
        "caduca": g.choice(("2027-01-31T23:59:00+01:00",) * 8
                           + ("2026-12-01T00:00:00+00:00", None)),
        "fichar": fichar,
    }
    if g.random() < 0.5:
        orden["sin_rescate"] = g.choice(([POLLO, LUISMI],) * 3
                                        + ([POLLO], [], "Pollo17", [POLLO, "x"], None, [True], 5))
    if g.random() < 0.3:
        orden["no_pujar"] = [{"player_id": g.choice(JUGADORES), "nombre": "vetado"}]
    if g.random() < 0.3 and fichar:
        relevo = g.choice(fichar)["player_id"]
        orden["vender_si_ficha"] = {"jugadores": [
            {"player_id": g.choice(NUESTROS), "nombre": "el que sale",
             "si_esta": relevo, "suelo": g.choice((500_000, 2_000_000))},
        ]}
        if g.random() < 0.5:
            orden["vender_si_ficha"]["si_esta"] = relevo
    if g.random() < 0.3:
        orden["proteger"] = [{"player_id": g.choice(NUESTROS), "nombre": "protegido"}]
    if g.random() < 0.2:
        orden["conservar"] = [{"player_id": g.choice(NUESTROS), "nombre": "conservado"}]
    return orden


def una_foto(g):
    plantilla = [p for p in NUESTROS if g.random() < 0.8]
    if g.random() < 0.08:
        plantilla.append(g.choice((SUAZO, PAPE)))
    ventas = []
    for pid in (SUAZO, PAPE) + DEL_COMPUTER + (70_001,):
        if pid in plantilla:
            continue
        quien = g.choice(("COMPUTER", "COMPUTER", "MANAGER", "MANAGER", "MANAGER", "NADIE"))
        if pid in DEL_COMPUTER and quien == "MANAGER" and g.random() < 0.6:
            quien = "COMPUTER"
        if quien == "COMPUTER":
            ventas.append({"player": {"id": pid}, "price": g.choice(PUJAS) - 9_900, "user": None})
        elif quien == "MANAGER":
            ventas.append({"player": {"id": pid}, "price": g.choice(PUJAS),
                           "user": {"id": g.choice(VENDEDORES), "name": "rival"}})
    for pid in plantilla:
        if g.random() < 0.2:
            ventas.append({"player": {"id": pid}, "price": 1_000_000, "user": {"id": YO}})
    ofertas = []
    for k in range(g.choice((0, 0, 1, 2, 3))):
        pid = g.choice(JUGADORES)
        a_quien = g.choice((None, None) + VENDEDORES)
        ofertas.append({
            "id": 9_000 + k, "type": g.choice(("purchase",) * 4 + ("counterOffer",)),
            "status": g.choice(("waiting",) * 4 + ("accepted",)),
            "from": {"id": YO, "name": "Pepe"},
            "to": None if a_quien is None else {"id": a_quien, "name": "rival"},
            "amount": g.choice(PUJAS + (0,)),
            "requestedPlayers": [{"id": pid}],
        })
    for pid in plantilla:
        if g.random() < 0.3:
            ofertas.append({"id": 8_000 + pid % 1000, "type": "purchase", "status": "waiting",
                            "from": None, "to": {"id": YO}, "amount": g.choice((900_000, 2_100_000)),
                            "requestedPlayers": [{"id": pid}]})
    saldo = g.choice(SALDOS)
    valor = 1_000_000 * len(plantilla) * 4
    vivas = sum(o["amount"] for o in ofertas
                if o["from"] and o["type"] == "purchase" and o["status"] == "waiting")
    maximo = None if saldo is None else saldo + valor // 4 - vivas
    if g.random() < 0.15:
        maximo = g.choice((None, 0, 1_000_000, 30_000_000))
    foto = {
        "league": {"user": {"id": YO}} if g.random() > 0.03 else {},
        "my_team": [{"id": pid, "price": 1_000_000 * 4} for pid in plantilla],
        "market": {"status": {"balance": saldo, "maximumBid": maximo},
                   "sales": ventas, "offers": ofertas},
        "catalog": {"data": {"players": {
            str(pid): {"price": 2_000_000, "status": g.choice(ESTADOS)}
            for pid in JUGADORES + NUESTROS if g.random() < 0.95
        }}},
    }
    return foto


def una_vuelta(g):
    foto = una_foto(g)
    vuelta = {"snapshot": foto}
    if g.random() < 0.85:
        cuadra = g.choice((True, True, True, False, None))
        vuelta["competitive_observer"] = {"rival_intelligence": {
            "available": True,
            "cash_check": {"ok": cuadra},
            "managers": [
                {"user_id": uid, "name": "rival",
                 "balance": g.choice((-16_100_000, -5_000_000, -1, 0, 2_500_000, 9_000_000, None)),
                 "cash_source": g.choice(("RECONSTRUIDA",) * 4 + ("SIN_DATO",))}
                for uid in VENDEDORES if g.random() < 0.9
            ],
        }}
    return vuelta


class _Escritor:
    """El escritor de mentira: apunta lo que le piden y contesta como se le
    diga (con exito, fallo o sin enviar)."""

    def __init__(self, g=None):
        self.log = []
        self.g = g

    def _r(self):
        if self.g is None:
            return {"sent": True, "success": True}
        return self.g.choice(({"sent": True, "success": True},) * 3
                             + ({"sent": True, "success": False}, {"sent": False}))

    def place_bid(self, player_id, amount, execute=False, **kw):
        self.log.append(("place", player_id, amount, kw.get("seller_user_id")))
        return self._r()

    def cancel_bid(self, offer_id, execute=False, **kw):
        self.log.append(("cancel", offer_id))
        return self._r()

    def accept_offer(self, offer_id, execute=False, **kw):
        self.log.append(("accept", offer_id))
        return self._r()

    def list_player_for_sale(self, player_id, price, execute=False, **kw):
        self.log.append(("list", player_id, price))
        return self._r()


def _seguro(funcion):
    try:
        return funcion()
    except Exception as error:                      # noqa: BLE001
        return f"LANZA {type(error).__name__}"


def una_vuelta_entera(i, carpeta):
    """Todo lo que la pieza puede tocar, en una vuelta de mentira."""
    from src.actions import la_caja_ve_la_orden as caja_ve

    g = random.Random(7_000_003 * i + 11)
    orden = una_orden(g)
    vuelta = una_vuelta(g)
    ahora = g.choice(AHORAS)
    ruta = Path(carpeta) / "orden.json"
    ruta.write_text(json.dumps(orden), encoding="utf-8")
    calendario = Path(carpeta) / ("calendario.json" if g.random() < 0.9 else "no_existe.json")

    salida = {"validar": _seguro(lambda: orden_mod.validar(orden, ahora))}
    foto = orden_mod.leer_la_foto(vuelta["snapshot"], YO)
    foto.pop("de_managers", None)
    reloj = orden_mod.el_reloj(ahora, calendario)
    estados = orden_mod.leer_los_estados(vuelta["snapshot"])
    salida["decidir"] = _seguro(lambda: orden_mod.decidir(
        orden, **foto, ahora=ahora, horas_jornada=reloj["horas_jornada"],
        en_curso=reloj["en_curso"], estados=estados))
    escritores = []

    def fabrica():
        escritores.append(_Escritor(random.Random(i)))
        return escritores[-1]

    salida["correr"] = orden_mod.correr(copy.deepcopy(vuelta), escritor_factory=fabrica,
                                        ruta=ruta, ahora=ahora, calendario=calendario)
    salida["escrituras"] = [e.log for e in escritores]
    salida["protegidos"] = sorted(orden_mod.protegidos(ruta, ahora))
    salida["conservados"] = sorted(orden_mod.conservados(ruta, ahora))
    salida["vetados"] = sorted(orden_mod.vetados(ruta, ahora))
    salida["credito_de_sus_ventas"] = _seguro(lambda: orden_mod.el_credito_de_sus_ventas(
        orden, foto["nuestras_pujas"], foto["saldo"], foto["plantilla"],
        foto["ofertas_del_computer"], ahora=ahora, horas_jornada=reloj["horas_jornada"]))
    salida["el_credito"] = _seguro(lambda: caja_ve.el_credito(
        orden, foto["nuestras_pujas"], foto["plantilla"], foto["ofertas_del_computer"],
        estados, ahora, reloj["horas_jornada"]))
    return salida


def la_huella(n=600):
    h = hashlib.sha256()
    with tempfile.TemporaryDirectory() as carpeta:
        (Path(carpeta) / "calendario.json").write_text(json.dumps(CALENDARIO), encoding="utf-8")
        for i in range(n):
            h.update(json.dumps(una_vuelta_entera(i, carpeta), sort_keys=True,
                                default=str).encode())
    return h.hexdigest()


def _apagado(**extra):
    """Los interruptores de la huella: la orden encendida (si no, `correr`
    no hace nada) y nada mas. Con `BORDALAS_LA_ORDEN_DEL_GESTOR=None`, la
    orden apagada."""
    return _Interruptores(**{"BORDALAS_LA_ORDEN_DEL_GESTOR": "1", **extra})




# ------------------------------------------------------------------
# LAS VUELTAS DE CADA CASO
# ------------------------------------------------------------------

# Con CALENDARIO: la J19 empieza el 09/01 a las 13:00 UTC.
LEJOS = datetime(2027, 1, 4, 10, 0, tzinfo=timezone.utc)        # 123 h
A_64_H = datetime(2027, 1, 6, 21, 0, tzinfo=timezone.utc)       # 64 h justas
A_65_H = datetime(2027, 1, 6, 20, 0, tzinfo=timezone.utc)       # 65 h
OFERTA = 9_123


def _venta(pid, precio, quien=None):
    return {"player": {"id": pid}, "price": precio,
            "user": None if quien is None else {"id": quien, "name": "rival"}}


def _oferta_nuestra(pid, importe, a_quien=None, oid=OFERTA):
    return {"id": oid, "type": "purchase", "status": "waiting",
            "from": {"id": YO, "name": "Pepe"},
            "to": None if a_quien is None else {"id": a_quien, "name": "rival"},
            "amount": importe, "requestedPlayers": [{"id": pid}]}


def _foto(*, saldo=20_000_000, ventas=None, ofertas=(), plantilla=NUESTROS,
          estados=None, maximo=None):
    """Una foto de mentira coherente: `maximumBid` = saldo + plantilla/4 -
    lo pujado (la formula medida), salvo que se pase."""
    ofertas = list(ofertas)
    valor = 4_000_000 * len(plantilla)
    vivas = sum(o["amount"] for o in ofertas if (o.get("from") or {}).get("id") == YO)
    if estados is None:
        estados = {SUAZO: "ok", PAPE: "ok", 50_001: "ok"}
    return {
        "league": {"user": {"id": YO}},
        "my_team": [{"id": pid, "price": 4_000_000} for pid in plantilla],
        "market": {
            "status": {"balance": saldo,
                       "maximumBid": saldo + valor // 4 - vivas if maximo is None else maximo},
            "sales": [_venta(SUAZO, 4_730_000, MANZAGOOL)] if ventas is None else list(ventas),
            "offers": ofertas,
        },
        "catalog": {"data": {"players": {str(k): {"status": v} for k, v in estados.items()}}},
    }


def _rivales(cajas, cuadra=True):
    return {"rival_intelligence": {
        "available": True, "cash_check": {"ok": cuadra},
        "managers": [{"user_id": uid, "name": "rival", "balance": caja,
                      "cash_source": "RECONSTRUIDA" if caja is not None else "SIN_DATO"}
                     for uid, caja in cajas.items()],
    }}


def _orden(*lineas, **extra):
    return {"caduca": "2027-01-31T23:59:00+01:00", "fichar": list(lineas), **extra}


def _linea(pid=SUAZO, puja=4_909_900, vendedor=MANZAGOOL, **extra):
    linea = {"player_id": pid, "nombre": f"Jugador {pid}", "puja": puja, **extra}
    if vendedor is not None:
        linea["vendedor"] = vendedor
    return linea


class _ElLibroEn:
    """El libro de las ofertas (`M.LIBRO`) en una carpeta temporal, con lo
    que se quiera dentro (None: no existe). Nunca el de `data/`."""

    def __init__(self, carpeta, libro=None):
        self.ruta = Path(carpeta) / "las_ofertas_a_managers.json"
        self.libro = libro

    def __enter__(self):
        self.antes = M.LIBRO
        M.LIBRO = self.ruta
        if self.libro is not None:
            self.ruta.write_text(json.dumps(self.libro), encoding="utf-8")
        return self

    def leido(self):
        return json.loads(self.ruta.read_text(encoding="utf-8")) if self.ruta.exists() else None

    def __exit__(self, *a):
        M.LIBRO = self.antes


def _corre(orden, foto, *, ahora=LEJOS, rivales=None, calendario=True, escritor=None,
           libro=None, **env):
    """`correr` de la orden con su interruptor (o sin el), la orden, el
    calendario y el libro de las ofertas en una carpeta temporal y un
    escritor de mentira. `orden` None: el fichero de la orden no se puede
    leer (SIN_ORDEN). `salida["_libro"]`, el libro despues (None si no se
    escribio ni existia)."""
    escritores = []

    def fabrica():
        escritores.append(escritor or _Escritor())
        return escritores[-1]

    vuelta = {"snapshot": foto}
    if rivales is not None:
        vuelta["competitive_observer"] = rivales
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "orden.json"
        ruta.write_text("{ esto no es json" if orden is None else json.dumps(orden),
                        encoding="utf-8")
        cal = Path(carpeta) / "calendario.json"
        if calendario:
            cal.write_text(json.dumps(CALENDARIO), encoding="utf-8")
        with _ElLibroEn(carpeta, libro) as el_libro, _apagado(**env):
            salida = orden_mod.correr(vuelta, escritor_factory=fabrica, ruta=ruta,
                                      ahora=ahora, calendario=cal)
            salida["_libro"] = el_libro.leido()
    salida["_log"] = [linea for e in escritores for linea in e.log]
    salida["_escritores"] = len(escritores)
    return salida


def _encendido(orden, foto, **kw):
    return _corre(orden, foto, **{ENV: "1"}, **kw)


def _de_la_linea(salida, pid=SUAZO):
    return [a for a in salida["acciones"] if a.get("player_id") == pid]


# ------------------------------------------------------------------
# 1. EL INTERRUPTOR
# ------------------------------------------------------------------

def test_un_lector_su_frase_y_la_verja():
    assert M.ENV == ENV
    with _Interruptores():
        assert M.activo() is False
    for v in ("", "0", "no", "false", "off", "2", "nunca"):
        with _Interruptores(**{ENV: v}):
            assert M.activo() is False, v
    for v in ("1", "true", "yes", "si", "sí", "on", " TRUE ", "Si", "ON"):
        with _Interruptores(**{ENV: v}):
            assert M.activo() is True, v
    from src.telemetry.el_tablon import QUE_HACE
    frase = QUE_HACE.get(ENV) or ""
    assert len(frase) > 40, frase
    assert "vendedor" in frase and "64" in frase and "millón" in frase, frase
    assert "sin_rescate" in frase and "SIN_RESCATE" in frase, frase
    assert "NO_ESTA_EN_EL_MERCADO" in frase and "puja viva" in frase, frase
    lectores = []
    for camino in sorted(list((RAIZ / "src").rglob("*.py")) + list((RAIZ / "scripts").rglob("*.py"))):
        if camino.name.startswith("test_") or "PRE_" in camino.name or "BACKUP" in camino.name:
            continue
        if camino.name != "el_tablon.py" and ENV in camino.read_text(errors="ignore"):
            lectores.append(camino.relative_to(RAIZ).as_posix())
    assert lectores == ["src/actions/la_orden_oferta_a_managers.py"], lectores
    from scripts.los_interruptores import ficheros, lectores as cuando_se_lee
    ruta = RAIZ / "src" / "actions" / "la_orden_oferta_a_managers.py"
    assert cuando_se_lee(ruta).get(ENV) == "AL_LLAMARSE", cuando_se_lee(ruta)
    assert ruta.resolve() in {f.resolve() for f in ficheros()}
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert '"src.analysis.test_la_orden_oferta_a_managers_v1"' in verja
    fuente = inspect.getsource(M.activo)
    assert 'str(os.environ.get(ENV, "")).strip().lower() in {' in fuente, fuente
    assert '"1", "true", "yes", "si", "sí", "on"}' in fuente, fuente


def test_nace_apagado_no_va_en_el_yaml():
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: ni la linea ni un comentario que lo nombre"
    assert "LA_ORDEN_OFERTA_A_MANAGERS" not in yaml
    paso_0 = (RAIZ / "config" / "paso_0.json")
    if paso_0.exists():
        assert ENV not in paso_0.read_text(encoding="utf-8")


def test_los_numeros_son_los_del_cierre():
    from src.actions import el_cierre_de_la_jornada as cierre

    assert M.HORAS_DE_LA_RETIRADA == cierre.HORAS_CIERRE == 64
    assert M.COLCHON == cierre.COLCHON_DEL_CIERRE == 1_000_000
    # Por encima del reloj del fichar: la oferta nunca vive a menos de 40 h.
    assert M.HORAS_DE_LA_RETIRADA > orden_mod.HORAS_SIN_FICHAR == 40
    assert M.EL_PARTE_DEL_FICHAJE == "EL_PARTE_DEL_FICHAJE"
    assert orden_mod.NO_SE_FICHA == {"injured", "doubt", "sanctioned"}


# ------------------------------------------------------------------
# 2. APAGADO = LA BASE
# ------------------------------------------------------------------

def test_apagado_es_la_base_byte_a_byte():
    with _apagado():
        assert la_huella() == HUELLA_DE_LA_BASE


def test_lo_que_no_enciende_es_apagado():
    for v in ("", "0", "off"):
        with _apagado(**{ENV: v}):
            assert la_huella(150) == _la_huella_corta(), v


_CORTA = {}


def _la_huella_corta():
    if not _CORTA:
        with _apagado():
            _CORTA["h"] = la_huella(150)
    return _CORTA["h"]


def test_apagado_la_linea_con_vendedor_se_ignora_como_hoy():
    foto = _foto(ofertas=[_oferta_nuestra(PAPE, 9_000_000, MANZAGOOL)],
                 ventas=[_venta(SUAZO, 4_730_000, MANZAGOOL)])
    orden = _orden(_linea(), _linea(PAPE, 10_000_000, hasta="2027-01-01T00:00:00+00:00"),
                   _linea(70_001, 3_000_000, vendedor=None), sin_rescate=[POLLO, LUISMI])
    for ahora in (LEJOS, A_64_H):
        s = _corre(orden, foto, ahora=ahora)
        assert s["motivo"] == "NADA_QUE_HACER", s
        assert s["acciones"] == [] and s["_log"] == [] and s["_escritores"] == 0, s
        assert "a_managers" not in s
    # Y `validar` no mira los campos nuevos.
    for mala in (_orden(_linea(vendedor="Manzagool")), _orden(_linea(hasta="mañana")),
                 _orden(_linea(), sin_rescate="Pollo17")):
        with _apagado():
            assert orden_mod.validar(mala, LEJOS) is None, mala
    # Y la orden caducada no retira nada.
    caducada = dict(orden, caduca="2026-12-01T00:00:00+00:00")
    s = _corre(caducada, _foto(ofertas=[_oferta_nuestra(SUAZO, 4_000_000, MANZAGOOL)]))
    assert s["motivo"] == "CADUCADA" and s["acciones"] == [] and s["_escritores"] == 0, s


# ------------------------------------------------------------------
# 3. ENCENDIDO
# ------------------------------------------------------------------

def test_la_oferta_sale_con_seller_user_id():
    s = _encendido(_orden(_linea()), _foto())
    assert s["motivo"] == "EJECUTADA", s
    (a,) = _de_la_linea(s)
    assert a["accion"] == "PUJAR" and a["vendedor"] == MANZAGOOL and a["importe"] == 4_909_900, a
    assert a["sustituye"] is None and a["guardia"] == M.GUARDIA, a
    assert s["_log"] == [("place", SUAZO, 4_909_900, MANZAGOOL)], s["_log"]
    assert s["hechas"][0]["exito"] is True and s["hechas"][0]["vendedor"] == MANZAGOOL
    assert s["a_managers"]["activa"] is True


def test_la_oferta_llega_al_post_con_to_y_el_nombre_de_pepe():
    """Del `ejecutar` de la orden al cuerpo del POST, por el escritor de
    verdad (con el embudo) y un adaptador HTTP de mentira: sin red."""
    from src.analysis.test_pepe_con_nombre_propio_v1 import _cliente
    from src.biwenger import client as C
    from src.biwenger.write_client import BiwengerWriteClient

    enviadas = []
    escritor = object.__new__(BiwengerWriteClient)
    escritor.client = _cliente(enviadas)
    escritor.version, escritor.league, escritor.league_id, escritor.user_id = None, {}, 2165477, YO
    accion = {"accion": "PUJAR", "player_id": SUAZO, "nombre": "Suazo", "importe": 4_909_900,
              "sustituye": None, "vendedor": MANZAGOOL}
    with _Interruptores():
        (hecha,) = orden_mod.ejecutar([accion], escritor, de_la_orden=True)
    assert hecha["enviada"] is True and hecha["exito"] is True, hecha
    (peticion,) = enviadas
    assert peticion.method == "POST" and peticion.url.endswith("/offers/"), peticion.url
    assert json.loads(peticion.body) == {"to": MANZAGOOL, "type": "purchase", "amount": 4_909_900,
                                         "requestedPlayers": [SUAZO]}, peticion.body
    assert peticion.headers["User-Agent"] == C.NOMBRE_DE_PEPE == "Pepe/1.0"
    # En modo seguro la oferta no sale (es una puja); la retirada si.
    enviadas.clear()
    with _Interruptores(BORDALAS_MODO_SEGURO="1"):
        (hecha,) = orden_mod.ejecutar([accion], escritor, de_la_orden=True)
        assert hecha["enviada"] is False and enviadas == [], hecha
        (hecha,) = orden_mod.ejecutar([{"accion": "CANCELAR_PUJA", "player_id": SUAZO,
                                        "offer_id": OFERTA, "vendedor": MANZAGOOL}],
                                      escritor, de_la_orden=True)
    assert hecha["enviada"] is True and enviadas[0].method == "DELETE", hecha
    assert enviadas[0].url.endswith(f"/offers/{OFERTA}"), enviadas[0].url


def test_caja_insuficiente_nada():
    # Libre = saldo - vivas - colchon. Con una puja viva al Computer de
    # 2.000.000 por otro: 7.909.900 - 2.000.000 - 1.000.000 = 4.909.900.
    viva = _oferta_nuestra(50_001, 2_000_000, None, oid=7_001)
    ventas = [_venta(SUAZO, 4_730_000, MANZAGOOL), _venta(50_001, 1_990_000)]
    justo = _encendido(_orden(_linea()), _foto(saldo=7_909_900, ventas=ventas, ofertas=[viva]))
    assert [a["accion"] for a in _de_la_linea(justo)] == ["PUJAR"], justo["acciones"]
    corto = _encendido(_orden(_linea()), _foto(saldo=7_909_899, ventas=ventas, ofertas=[viva]))
    (a,) = _de_la_linea(corto)
    assert a["accion"] == "NADA" and a["guardia"] == M.LA_CAJA_NO_LA_PAGA, a
    assert a["motivo"].startswith("LA_CAJA_NO_LA_PAGA: ") and a["libre"] == 4_909_899, a
    assert corto["motivo"] == "NADA_QUE_HACER" and corto["_escritores"] == 0, corto
    # Sin saldo, no sale.
    sin = _encendido(_orden(_linea()), _foto(saldo=None, maximo=30_000_000))
    assert _de_la_linea(sin)[0]["guardia"] == M.LA_CAJA_NO_LA_PAGA, sin["acciones"]
    # En rojo, tampoco.
    rojo = _encendido(_orden(_linea()), _foto(saldo=-2_000_000, maximo=30_000_000))
    assert _de_la_linea(rojo)[0]["guardia"] == M.LA_CAJA_NO_LA_PAGA, rojo["acciones"]


def test_el_cobro_de_vender_si_ficha_no_es_credito():
    """El dinero de `vender_si_ficha` no paga la oferta: con 1 de menos en
    caja y una venta lista para cobrar, NADA igual."""
    orden = _orden(_linea(la_pagan_sus_ventas=True),
                   vender_si_ficha={"si_esta": SUAZO, "jugadores": [
                       {"player_id": NUESTROS[0], "nombre": "el que sale", "suelo": 500_000}]})
    foto = _foto(saldo=5_909_899)
    foto["market"]["offers"].append({"id": 8_001, "type": "purchase", "status": "waiting",
                                     "from": None, "to": {"id": YO}, "amount": 3_000_000,
                                     "requestedPlayers": [{"id": NUESTROS[0]}]})
    s = _encendido(orden, foto)
    (a,) = _de_la_linea(s)
    assert a["accion"] == "NADA" and a["guardia"] == M.LA_CAJA_NO_LA_PAGA, s["acciones"]
    # Y el credito del cierre y el de la caja ve la orden no la cuentan
    # (encendido); apagado, lo de siempre.
    from src.actions import la_caja_ve_la_orden as caja_ve

    pujas = {SUAZO: {"offer_id": OFERTA, "amount": 4_909_900}}
    ofertas = {NUESTROS[0]: {"offer_id": 8_001, "amount": 3_000_000}}
    con_vendedor = _orden(_linea(la_pagan_sus_ventas=True), vender_si_ficha=orden["vender_si_ficha"])
    sin_vendedor = _orden(_linea(vendedor=None, la_pagan_sus_ventas=True),
                          vender_si_ficha=orden["vender_si_ficha"])
    estados = {SUAZO: "ok", NUESTROS[0]: "ok"}

    def _creditos():
        return (orden_mod.el_credito_de_sus_ventas(con_vendedor, pujas, 2_000_000, set(NUESTROS),
                                                   ofertas, ahora=LEJOS, horas_jornada=123.0),
                orden_mod.el_credito_de_sus_ventas(sin_vendedor, pujas, 2_000_000, set(NUESTROS),
                                                   ofertas, ahora=LEJOS, horas_jornada=123.0),
                caja_ve.el_credito(con_vendedor, pujas, set(NUESTROS), ofertas, estados, LEJOS,
                                   123.0)["credito"],
                caja_ve.el_credito(sin_vendedor, pujas, set(NUESTROS), ofertas, estados, LEJOS,
                                   123.0)["credito"])

    with _apagado():
        apagado = _creditos()
    with _apagado(**{ENV: "1"}):
        encendido = _creditos()
    # Apagado, la linea con vendedor tiene el credito de cualquier fichaje.
    assert apagado[0] == apagado[1] and apagado[2] == apagado[3], apagado
    assert apagado[0] or apagado[2], ("el caso tiene que tener credito apagado", apagado)
    # Encendido, la del manager ninguno; la del Computer, el de siempre.
    assert encendido[0] == {} and encendido[2] == {}, encendido
    assert encendido[1] == apagado[1] and encendido[3] == apagado[3], encendido


def test_a_64_h_se_cancela():
    viva = _oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL)
    s = _encendido(_orden(_linea()), _foto(ofertas=[viva]), ahora=A_64_H)
    (a,) = _de_la_linea(s)
    assert a["accion"] == "CANCELAR_PUJA" and a["offer_id"] == OFERTA, a
    assert a["guardia"] == M.CERCA_DE_LA_JORNADA and a["vendedor"] == MANZAGOOL, a
    assert s["_log"] == [("cancel", OFERTA)], s["_log"]
    # A 65 h, con la viva igual que la escrita: nada.
    s = _encendido(_orden(_linea()), _foto(ofertas=[viva]), ahora=A_65_H)
    assert s["acciones"] == [] and s["_escritores"] == 0, s
    # A 64 h sin viva: NADA con el motivo, sin escritor.
    s = _encendido(_orden(_linea()), _foto(), ahora=A_64_H)
    (a,) = _de_la_linea(s)
    assert a["accion"] == "NADA" and a["guardia"] == M.CERCA_DE_LA_JORNADA, a
    assert s["_escritores"] == 0
    # Sin calendario, como a 64 h.
    s = _encendido(_orden(_linea()), _foto(ofertas=[viva]), calendario=False)
    (a,) = _de_la_linea(s)
    assert a["accion"] == "CANCELAR_PUJA" and a["guardia"] == M.SIN_CALENDARIO, a
    # Una puja nuestra al Computer por el mismo jugador no es de esta pieza.
    del_computer = _oferta_nuestra(SUAZO, 4_000_000, None)
    s = _encendido(_orden(_linea()), _foto(ofertas=[del_computer]), ahora=A_64_H)
    assert [a["accion"] for a in _de_la_linea(s)] == ["NADA"], s["acciones"]


def test_paso_el_hasta_o_ya_no_lo_vende_se_retira():
    viva = _oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL)
    s = _encendido(_orden(_linea(hasta="2027-01-04T09:00:00+00:00")), _foto(ofertas=[viva]))
    (a,) = _de_la_linea(s)
    assert a["accion"] == "CANCELAR_PUJA" and a["guardia"] == M.PASO_EL_HASTA, a
    s = _encendido(_orden(_linea(hasta="2027-01-05T09:00:00+00:00")), _foto())
    assert [a["accion"] for a in _de_la_linea(s)] == ["PUJAR"], s["acciones"]
    for ventas, guardia in (([], M.NO_ESTA_EN_EL_MERCADO),
                            ([_venta(SUAZO, 4_730_000, MEX)], M.LO_VENDE_OTRO_MANAGER),
                            ([_venta(SUAZO, 4_720_100)], M.LO_VENDE_EL_COMPUTER)):
        s = _encendido(_orden(_linea()), _foto(ventas=ventas, ofertas=[viva]))
        (a,) = _de_la_linea(s)
        assert a["accion"] == "CANCELAR_PUJA" and a["guardia"] == guardia, (guardia, a)
        assert s["_log"] == [("cancel", OFERTA)], s["_log"]


def test_vendedor_en_rojo_sin_rescate():
    orden = _orden(_linea(vendedor=POLLO), sin_rescate=[POLLO, LUISMI])
    foto = _foto(ventas=[_venta(SUAZO, 4_730_000, POLLO)])
    rojo = _encendido(orden, foto, rivales=_rivales({POLLO: -16_100_000, LUISMI: 2_000_000}))
    (a,) = _de_la_linea(rojo)
    assert a["accion"] == "NADA" and a["guardia"] == M.SIN_RESCATE, a
    assert rojo["_escritores"] == 0
    # Sin saber su caja: sin retrato, sin `cash_check.ok`, o SIN_DATO.
    for rivales in (None, _rivales({POLLO: 9_000_000}, cuadra=False),
                    _rivales({POLLO: 9_000_000}, cuadra=None), _rivales({POLLO: None}),
                    _rivales({LUISMI: 9_000_000})):
        s = _encendido(orden, foto, rivales=rivales)
        assert _de_la_linea(s)[0]["guardia"] == M.SIN_RESCATE, (rivales, s["acciones"])
    # Con caja >= 0 conocida, la oferta sale.
    s = _encendido(orden, foto, rivales=_rivales({POLLO: 0}))
    assert [a["accion"] for a in _de_la_linea(s)] == ["PUJAR"], s["acciones"]
    # Uno que no esta en sin_rescate, aunque este en rojo, si.
    s = _encendido(_orden(_linea(vendedor=POLLO), sin_rescate=[LUISMI]), foto,
                   rivales=_rivales({POLLO: -16_100_000}))
    assert [a["accion"] for a in _de_la_linea(s)] == ["PUJAR"], s["acciones"]
    # Con la oferta viva y el vendedor en rojo: se retira.
    s = _encendido(orden, _foto(ventas=[_venta(SUAZO, 4_730_000, POLLO)],
                                ofertas=[_oferta_nuestra(SUAZO, 4_000_000, POLLO)]),
                   rivales=_rivales({POLLO: -1}))
    (a,) = _de_la_linea(s)
    assert a["accion"] == "CANCELAR_PUJA" and a["guardia"] == M.SIN_RESCATE, a


def test_no_listado_nada_y_lo_vende_un_manager():
    s = _encendido(_orden(_linea()), _foto(ventas=[]))
    (a,) = _de_la_linea(s)
    assert a["accion"] == "NADA" and a["guardia"] == M.NO_ESTA_EN_EL_MERCADO, a
    assert a["motivo"].startswith("NO_ESTA_EN_EL_MERCADO: "), a
    s = _encendido(_orden(_linea()), _foto(ventas=[_venta(SUAZO, 4_730_000, MEX)]))
    assert _de_la_linea(s)[0]["guardia"] == M.LO_VENDE_OTRO_MANAGER, s["acciones"]
    # La linea del Computer (sin vendedor) que vende un manager.
    s = _encendido(_orden(_linea(vendedor=None)), _foto())
    (a,) = _de_la_linea(s)
    assert a["accion"] == "NADA" and a["guardia"] == M.LO_VENDE_UN_MANAGER, a
    assert a["vendedor_en_la_foto"] == MANZAGOOL and a["pide"] == 4_730_000, a
    s = _encendido(_orden(_linea(vendedor=None)), _foto(ventas=[]))
    assert _de_la_linea(s)[0]["guardia"] == M.NO_ESTA_EN_EL_MERCADO, s["acciones"]
    # La del Computer que si vende el Computer sigue como siempre.
    s = _encendido(_orden(_linea(vendedor=None)), _foto(ventas=[_venta(SUAZO, 4_720_100)]))
    (a,) = _de_la_linea(s)
    assert a["accion"] == "PUJAR" and "vendedor" not in a, a
    assert s["_log"] == [("place", SUAZO, 4_909_900, None)], s["_log"]


def test_oferta_ya_viva_nada():
    for importe in (4_909_900, 5_500_000):
        s = _encendido(_orden(_linea()), _foto(ofertas=[_oferta_nuestra(SUAZO, importe, MANZAGOOL)]))
        assert s["acciones"] == [] and s["motivo"] == "NADA_QUE_HACER", s
        assert s["_escritores"] == 0
    # Menor: se sube en dos vueltas (revision del 31/12): en esta se
    # retira la vieja (una escritura) y en la siguiente sale la nueva.
    s = _encendido(_orden(_linea()), _foto(ofertas=[_oferta_nuestra(SUAZO, 4_000_000, MANZAGOOL)]))
    (a,) = _de_la_linea(s)
    assert a["accion"] == "CANCELAR_PUJA" and a["guardia"] == M.SE_SUBE, a
    assert a["offer_id"] == OFERTA and a["puja_nueva"] == 4_909_900, a
    assert a["importe_viejo"] == 4_000_000 and "importe" not in a, a
    assert s["_log"] == [("cancel", OFERTA)], s["_log"]
    s = _encendido(_orden(_linea()), _foto())
    (a,) = _de_la_linea(s)
    assert a["accion"] == "PUJAR" and a["sustituye"] is None, a
    assert s["_log"] == [("place", SUAZO, 4_909_900, MANZAGOOL)], s["_log"]
    # Una oferta viva a OTRO manager no es la de la linea.
    s = _encendido(_orden(_linea()), _foto(ofertas=[_oferta_nuestra(SUAZO, 6_000_000, MEX)]))
    (a,) = _de_la_linea(s)
    assert a["accion"] == "PUJAR" and a["sustituye"] is None, a
    # Una escritura por jugador y vuelta, aunque la linea este dos veces.
    s = _encendido(_orden(_linea(), _linea(puja=5_000_000)), _foto())
    assert [a["accion"] for a in _de_la_linea(s)] == ["PUJAR"], s["acciones"]
    assert len(s["_log"]) == 1, s["_log"]


def test_las_guardias_del_fichar():
    viva = _oferta_nuestra(SUAZO, 4_000_000, MANZAGOOL)
    # El parte: lesionado, en duda o sancionado.
    for parte in ("injured", "doubt", "sanctioned"):
        s = _encendido(_orden(_linea()), _foto(estados={SUAZO: parte}))
        assert _de_la_linea(s)[0]["guardia"] == M.EL_PARTE_DEL_FICHAJE, (parte, s["acciones"])
        s = _encendido(_orden(_linea()), _foto(estados={SUAZO: parte}, ofertas=[viva]))
        (a,) = _de_la_linea(s)
        assert a["accion"] == "CANCELAR_PUJA" and a["guardia"] == M.EL_PARTE_DEL_FICHAJE, a
    # Sin estado: ni se pone ni se sube; la viva se queda.
    s = _encendido(_orden(_linea()), _foto(estados={}, ofertas=[viva]))
    (a,) = _de_la_linea(s)
    assert a["accion"] == "NADA" and a["guardia"] == M.EL_PARTE_DEL_FICHAJE, a
    # El tope de maximumBid.
    s = _encendido(_orden(_linea()), _foto(maximo=4_909_899))
    assert _de_la_linea(s)[0]["guardia"] == M.SUPERA_EL_TOPE, s["acciones"]
    # En no_pujar: no se oferta y la viva se retira una sola vez.
    s = _encendido(_orden(_linea(), no_pujar=[{"player_id": SUAZO, "nombre": "Suazo"}]),
                   _foto(ofertas=[viva]))
    cancelaciones = [a for a in s["acciones"] if a["accion"] == "CANCELAR_PUJA"]
    assert len(cancelaciones) == 1 and cancelaciones[0]["guardia"] == M.EN_NO_PUJAR, s["acciones"]
    assert s["_log"] == [("cancel", OFERTA)], s["_log"]
    # Ya nuestro: nada.
    s = _encendido(_orden(_linea()), _foto(plantilla=NUESTROS + (SUAZO,)))
    assert _de_la_linea(s) == [], s["acciones"]
    # Ganado, es de `fichar`: nadie lo vende (`protegidos`).
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "orden.json"
        ruta.write_text(json.dumps(_orden(_linea())), encoding="utf-8")
        with _apagado(**{ENV: "1"}):
            assert SUAZO in orden_mod.protegidos(ruta, LEJOS)


def test_la_orden_caducada_retira_sus_ofertas():
    orden = dict(_orden(_linea(), _linea(PAPE, 10_000_000, vendedor=MEX)),
                 caduca="2026-12-01T00:00:00+00:00")
    foto = _foto(ofertas=[_oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL),
                          _oferta_nuestra(PAPE, 9_000_000, MANZAGOOL, oid=9_124),
                          _oferta_nuestra(50_001, 1_000_000, None, oid=9_125)])
    s = _encendido(orden, foto)
    assert s["motivo"] == "CADUCADA", s
    assert [(a["accion"], a["offer_id"], a["guardia"]) for a in s["acciones"]] == [
        ("CANCELAR_PUJA", OFERTA, M.LA_ORDEN_NO_VALE)], s["acciones"]
    assert s["_log"] == [("cancel", OFERTA)], s["_log"]
    # Mal escrita con el interruptor: igual.
    mala = _orden(_linea(), _linea(PAPE, 10_000_000, vendedor="Mex"))
    s = _encendido(mala, foto)
    assert s["motivo"] == M.VENDEDOR_MAL_ESCRITO and s["_log"] == [("cancel", OFERTA)], s


# ------------------------------------------------------------------
# 4. LA OFERTA VIVA CUENTA COMO PUJA VIVA
# ------------------------------------------------------------------

def test_la_oferta_cuenta_como_puja_viva_en_la_caja():
    from src.actions import el_cierre_de_la_jornada as cierre
    from src.actions import la_caja_ve_la_orden as caja_ve
    from src.actions.la_ronda_de_la_manana import _lo_de_antes
    from src.analysis import la_hucha
    from src.analysis.bid_exposure_engine import build_bid_exposure
    from src.analysis.pujas_del_dueno import pujas_comprometidas, valor_de_plantilla

    viva = _oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL)
    foto = _foto(saldo=12_000_000, ofertas=[viva])
    # En la foto: el tablon (solvencia y panel) y la foto de la orden, la
    # ronda y el cierre.
    exposicion = build_bid_exposure(foto)
    assert exposicion["committed_total"] == 4_909_900, exposicion
    assert exposicion["operations"][0]["counterparty_id"] == MANZAGOOL, exposicion
    estado = foto["market"]["status"]
    pujas = pujas_comprometidas(exposicion=exposicion, balance=estado["balance"],
                                maximum_bid=estado["maximumBid"],
                                valor_plantilla=valor_de_plantilla(foto["my_team"]))
    assert pujas["committed"] == 4_909_900, pujas
    nuestras = orden_mod.leer_la_foto(foto, YO)["nuestras_pujas"]
    assert nuestras == {SUAZO: {"offer_id": OFERTA, "amount": 4_909_900}}, nuestras
    assert cierre.las_pujas_vivas({"nuestras_pujas": nuestras}, {})[SUAZO]["amount"] == 4_909_900
    assert M.las_pujas_vivas(foto)["committed"] == 4_909_900
    # La de esta vuelta (un PUJAR de la orden con vendedor): la caja ve la
    # orden, la hucha y la ronda NO_PISA, y el cierre.
    s = _encendido(_orden(_linea()), _foto(saldo=12_000_000))
    hechas = s["hechas"]
    assert hechas and hechas[0]["vendedor"] == MANZAGOOL and hechas[0]["exito"] is True, hechas
    vistas, visto = caja_ve.las_pujas_de_la_vuelta({}, hechas)
    assert vistas[SUAZO]["amount"] == 4_909_900 and visto["pujas"] == {SUAZO: 4_909_900}, vistas
    assert la_hucha.lo_pujado_en(hechas) == 4_909_900
    assert _lo_de_antes({"orden": la_hucha.lo_pujado_en(hechas), "otros": 0}, False) == 4_909_900
    vuelta = cierre.lo_de_esta_vuelta({"orden": {"hechas": hechas}})
    assert vuelta["pujas"] == {SUAZO: 4_909_900}, vuelta
    assert cierre.las_pujas_vivas({"nuestras_pujas": {}}, vuelta)[SUAZO]["amount"] == 4_909_900
    # La retirada de esta vuelta la quita.
    retirada = [{"accion": "CANCELAR_PUJA", "player_id": SUAZO, "offer_id": OFERTA,
                 "vendedor": MANZAGOOL, "enviada": True, "exito": True}]
    assert caja_ve.las_pujas_de_la_vuelta(nuestras, retirada)[0] == {}
    assert SUAZO not in cierre.las_pujas_vivas(
        {"nuestras_pujas": nuestras}, cierre.lo_de_esta_vuelta({"orden": {"hechas": retirada}}))
    # Y en la caja de la propia oferta: dos lineas en la misma vuelta, la
    # segunda ve la primera (12 M - 4,9 M - 1 M = 6,09 M < 6,5 M).
    dos = _orden(_linea(), _linea(PAPE, 6_500_000))
    foto = _foto(saldo=12_000_000, ventas=[_venta(SUAZO, 4_730_000, MANZAGOOL),
                                           _venta(PAPE, 9_640_000, MANZAGOOL)])
    s = _encendido(dos, foto)
    assert [a["accion"] for a in _de_la_linea(s, SUAZO)] == ["PUJAR"], s["acciones"]
    (b,) = _de_la_linea(s, PAPE)
    assert b["accion"] == "NADA" and b["guardia"] == M.LA_CAJA_NO_LA_PAGA, b
    # Y una oferta viva de la vuelta anterior tambien: la nueva no cabe.
    foto = _foto(saldo=12_000_000, ventas=[_venta(PAPE, 9_640_000, MANZAGOOL)],
                 ofertas=[_oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL)])
    s = _encendido(_orden(_linea(PAPE, 6_500_000)), foto)
    assert _de_la_linea(s, PAPE)[0]["guardia"] == M.LA_CAJA_NO_LA_PAGA, s["acciones"]


# ------------------------------------------------------------------
# 7. LA REVISION DEL 31/12
# ------------------------------------------------------------------

def _puesta(pid=SUAZO, vendedor=MANZAGOOL, importe=4_909_900, offer_id=OFERTA):
    return {"player_id": pid, "vendedor": vendedor, "importe": importe,
            "nombre": f"Jugador {pid}", "cuando": "2027-01-03T10:00:00+00:00",
            "offer_id": offer_id}


def _claves(filas):
    return [(f["player_id"], f["vendedor"], f["importe"]) for f in filas or []]


def test_la_caja_no_depende_del_orden_de_las_lineas():
    """Hallazgo 1: con 7 M de saldo, [Suazo a Manzagool 4,9 M] y [50001 al
    Computer 5 M]. En cualquier orden sale la del Computer y la del manager
    no (7 - 5 - 1 = 1 M < 4,9 M). Antes, con la del manager delante, salian
    las dos: 9,9 M de pujas vivas sobre 7 M."""
    ventas = [_venta(SUAZO, 4_730_000, MANZAGOOL), _venta(50_001, 4_990_000)]
    foto = _foto(saldo=7_000_000, ventas=ventas)
    manager, computer = _linea(), _linea(50_001, 5_000_000, vendedor=None)
    for lineas in ((manager, computer), (computer, manager)):
        s = _encendido(_orden(*lineas), copy.deepcopy(foto))
        assert [a["accion"] for a in _de_la_linea(s, 50_001)] == ["PUJAR"], s["acciones"]
        (a,) = _de_la_linea(s, SUAZO)
        assert a["accion"] == "NADA" and a["guardia"] == M.LA_CAJA_NO_LA_PAGA, a
        assert a["libre"] == 1_000_000, a
        assert s["_log"] == [("place", 50_001, 5_000_000, None)], s["_log"]
    # Con 10.909.900 caben las dos, y en cualquier orden.
    foto = _foto(saldo=10_909_900, ventas=ventas)
    for lineas in ((manager, computer), (computer, manager)):
        s = _encendido(_orden(*lineas), copy.deepcopy(foto))
        assert sorted(s["_log"]) == [("place", SUAZO, 4_909_900, MANZAGOOL),
                                     ("place", 50_001, 5_000_000, None)], s["_log"]


def test_la_rechazada_no_se_manda_cada_hora():
    """Hallazgo 2: el libro recuerda la oferta que el manager rechazo y no
    se vuelve a mandar la misma cada hora."""
    orden = _orden(_linea())
    viva = _oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL)
    # Vuelta 1: sale la oferta y el libro la apunta (sin offer_id aun).
    s = _encendido(orden, _foto())
    assert s["_log"] == [("place", SUAZO, 4_909_900, MANZAGOOL)], s["_log"]
    libro = s["_libro"]
    assert _claves(libro["puestas"]) == [(SUAZO, MANZAGOOL, 4_909_900)], libro
    assert libro["puestas"][0]["offer_id"] is None and libro["rechazadas"] == [], libro
    # Vuelta 2: viva en la foto; el libro aprende su offer_id. Nada que hacer.
    s = _encendido(orden, _foto(ofertas=[viva]), libro=libro)
    assert s["acciones"] == [] and s["_escritores"] == 0, s
    libro = s["_libro"]
    assert libro["puestas"][0]["offer_id"] == OFERTA, libro
    # Vuelta 3: Manzagool la rechaza (desaparece, o sale 'rejected') y lo
    # sigue vendiendo: NADA LA_RECHAZO, sin escribir.
    for ofertas in ([], [dict(viva, status="rejected")]):
        s = _encendido(orden, _foto(ofertas=ofertas), libro=libro)
        (a,) = _de_la_linea(s)
        assert a["accion"] == "NADA" and a["guardia"] == M.LA_RECHAZO, a
        assert a["rechazada"] == 4_909_900 and a["motivo"].startswith("LA_RECHAZO: "), a
        assert s["_escritores"] == 0 and s["motivo"] == "NADA_QUE_HACER", s
        assert s["_libro"]["puestas"] == [], s["_libro"]
        assert _claves(s["_libro"]["rechazadas"]) == [(SUAZO, MANZAGOOL, 4_909_900)], s["_libro"]
    rechazada = s["_libro"]
    # Una hora despues, igual; y el libro no cambia.
    s = _encendido(orden, _foto(), libro=rechazada,
                   ahora=datetime(2027, 1, 4, 11, 0, tzinfo=timezone.utc))
    assert _de_la_linea(s)[0]["guardia"] == M.LA_RECHAZO and s["_escritores"] == 0, s
    assert s["_libro"] == rechazada, s["_libro"]
    # Mas baja tampoco; por encima de la rechazada, sale.
    s = _encendido(_orden(_linea(puja=4_000_000)), _foto(), libro=rechazada)
    assert _de_la_linea(s)[0]["guardia"] == M.LA_RECHAZO, s["acciones"]
    s = _encendido(_orden(_linea(puja=5_200_000)), _foto(), libro=rechazada)
    assert s["_log"] == [("place", SUAZO, 5_200_000, MANZAGOOL)], s["_log"]
    # Si Manzagool deja de venderlo, la rechazada se olvida: si lo vuelve a
    # poner, es otra venta y la oferta sale.
    s = _encendido(orden, _foto(ventas=[]), libro=rechazada)
    assert _de_la_linea(s)[0]["guardia"] == M.NO_ESTA_EN_EL_MERCADO, s["acciones"]
    assert s["_libro"]["rechazadas"] == [], s["_libro"]
    s = _encendido(orden, _foto(), libro=s["_libro"])
    assert s["_log"] == [("place", SUAZO, 4_909_900, MANZAGOOL)], s["_log"]
    # Lo que retiramos nosotros no es un rechazo: paso el `hasta`, se
    # retira, sale del libro, y con un `hasta` nuevo vuelve a salir.
    vieja = _orden(_linea(hasta="2027-01-04T09:00:00+00:00"))
    s = _encendido(vieja, _foto(ofertas=[viva]), libro={"puestas": [_puesta()], "rechazadas": []})
    assert s["_log"] == [("cancel", OFERTA)] and s["_libro"]["puestas"] == [], s
    s = _encendido(_orden(_linea(hasta="2027-01-08T09:00:00+00:00")), _foto(), libro=s["_libro"])
    assert s["_log"] == [("place", SUAZO, 4_909_900, MANZAGOOL)], (s["acciones"], s["_libro"])
    # Una retirada que falla no sale del libro (la oferta sigue viva).
    malo = _Escritor()
    malo._r = lambda: {"sent": True, "success": False}
    s = _encendido(vieja, _foto(ofertas=[viva]), libro={"puestas": [_puesta()], "rechazadas": []},
                   escritor=malo)
    assert s["_log"] == [("cancel", OFERTA)] and _claves(s["_libro"]["puestas"]) == [
        (SUAZO, MANZAGOOL, 4_909_900)], s["_libro"]
    # Ganada: el jugador es nuestro y sale del libro (ni puesta ni rechazada).
    s = _encendido(orden, _foto(plantilla=NUESTROS + (SUAZO,), ventas=[]),
                   libro={"puestas": [_puesta()], "rechazadas": []})
    assert s["_libro"] == {"puestas": [], "rechazadas": []}, s["_libro"]


def test_la_que_nadie_vigilaria_se_retira():
    """Hallazgo 3: la oferta del libro se retira aunque su linea se borre,
    la orden no se pueda leer o se apague la orden."""
    viva = _oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL)
    libro = {"puestas": [_puesta()], "rechazadas": []}
    otra = _linea(PAPE, 10_000_000, vendedor=None)

    def _retiradas(s):
        return [(a["offer_id"], a["guardia"]) for a in s["acciones"]
                if a["accion"] == "CANCELAR_PUJA"]

    # (1) El gestor borra la linea: se retira, lejos de la jornada.
    s = _encendido(_orden(otra), _foto(ofertas=[viva]), libro=libro)
    assert _retiradas(s) == [(OFERTA, M.YA_NO_ESTA_EN_LA_ORDEN)], s["acciones"]
    assert s["_log"] == [("cancel", OFERTA)] and s["_libro"]["puestas"] == [], s
    assert s["_libro"]["rechazadas"] == [], s["_libro"]
    # O le quita el vendedor.
    s = _encendido(_orden(_linea(vendedor=None)), _foto(ofertas=[viva]), libro=libro)
    assert _retiradas(s) == [(OFERTA, M.YA_NO_ESTA_EN_LA_ORDEN)], s["acciones"]
    # Una nuestra que no esta en el libro (la de la mano del dueño) no se toca.
    s = _encendido(_orden(otra), _foto(ofertas=[viva]))
    assert _retiradas(s) == [] and s["_escritores"] == 0, s
    # (2) La orden no se puede leer (SIN_ORDEN): se retira la del libro.
    s = _encendido(None, _foto(ofertas=[viva]), libro=libro)
    assert s["motivo"] == "SIN_ORDEN" and _retiradas(s) == [(OFERTA, M.LA_ORDEN_NO_VALE)], s
    assert s["_log"] == [("cancel", OFERTA)] and s["_libro"]["puestas"] == [], s
    # Sin libro, SIN_ORDEN no sabe de quien es: no toca nada.
    s = _encendido(None, _foto(ofertas=[viva]))
    assert s["motivo"] == "SIN_ORDEN" and s["_escritores"] == 0 and s["_libro"] is None, s
    # Caducada: las del libro y las de sus lineas, una vez cada una.
    caducada = dict(_orden(_linea()), caduca="2026-12-01T00:00:00+00:00")
    s = _encendido(caducada, _foto(ofertas=[viva, _oferta_nuestra(PAPE, 9_000_000, MEX, oid=9_124)]),
                   libro={"puestas": [_puesta(), _puesta(PAPE, MEX, 9_000_000, 9_124)],
                          "rechazadas": []})
    assert sorted(_retiradas(s)) == [(OFERTA, M.LA_ORDEN_NO_VALE), (9_124, M.LA_ORDEN_NO_VALE)], s
    assert sorted(s["_log"]) == [("cancel", OFERTA), ("cancel", 9_124)], s["_log"]
    # (3) La orden apagada con este interruptor puesto: se retira la del libro.
    s = _corre(_orden(_linea()), _foto(ofertas=[viva]), libro=libro,
               BORDALAS_LA_ORDEN_DEL_GESTOR=None, **{ENV: "1"})
    assert s["motivo"] == "APAGADA" and _retiradas(s) == [(OFERTA, M.LA_ORDEN_APAGADA)], s
    assert s["_log"] == [("cancel", OFERTA)] and s["_libro"]["puestas"] == [], s
    # Sin nada vivo, la orden apagada no escribe ni el libro.
    s = _corre(_orden(_linea()), _foto(), libro=None, BORDALAS_LA_ORDEN_DEL_GESTOR=None, **{ENV: "1"})
    assert s["acciones"] == [] and s["_escritores"] == 0 and s["_libro"] is None, s
    # (4) Sin este interruptor no se mira nada (la base): ni la orden
    # apagada ni la que no se lee retiran, y el libro ni se toca.
    for orden, env in ((_orden(_linea()), {"BORDALAS_LA_ORDEN_DEL_GESTOR": None}), (None, {})):
        s = _corre(orden, _foto(ofertas=[viva]), libro=libro, **env)
        assert s["acciones"] == [] and s["_escritores"] == 0, s
        assert s["_libro"] == libro, s["_libro"]


def test_la_pendiente_cuenta_como_viva():
    """Hallazgo 6: los estados vivos son los del tablon ('waiting',
    'pending' y sin estado): con una 'pending' no se manda otra."""
    for estado in ("pending", "", "WAITING"):
        s = _encendido(_orden(_linea()),
                       _foto(ofertas=[dict(_oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL), status=estado)]))
        assert s["acciones"] == [] and s["_escritores"] == 0, (estado, s)
    for estado in ("accepted", "rejected", "cancelled"):
        s = _encendido(_orden(_linea()),
                       _foto(ofertas=[dict(_oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL), status=estado)]))
        assert s["_log"] == [("place", SUAZO, 4_909_900, MANZAGOOL)], (estado, s["_log"])


def test_la_viva_que_la_caja_ya_no_paga_se_retira():
    """Hallazgo 7: la caja se vuelve a mirar con la oferta viva."""
    viva = _oferta_nuestra(SUAZO, 4_909_900, MANZAGOOL)
    s = _encendido(_orden(_linea()), _foto(saldo=2_000_000, ofertas=[viva]))
    (a,) = _de_la_linea(s)
    assert a["accion"] == "CANCELAR_PUJA" and a["guardia"] == M.LA_CAJA_NO_LA_PAGA, a
    assert a["offer_id"] == OFERTA and a["libre"] == 1_000_000, a
    assert s["_log"] == [("cancel", OFERTA)], s["_log"]
    # Justo (saldo - colchon = la oferta): se queda; uno menos, se retira.
    s = _encendido(_orden(_linea()), _foto(saldo=5_909_900, ofertas=[viva]))
    assert s["acciones"] == [] and s["_escritores"] == 0, s
    s = _encendido(_orden(_linea()), _foto(saldo=5_909_899, ofertas=[viva]))
    assert [a["guardia"] for a in _de_la_linea(s)] == [M.LA_CAJA_NO_LA_PAGA], s["acciones"]
    # Sin saldo no se sabe: se queda.
    s = _encendido(_orden(_linea()), _foto(saldo=None, maximo=30_000_000, ofertas=[viva]))
    assert s["acciones"] == [] and s["_escritores"] == 0, s
    # Lo que se pone no se retira en la vuelta siguiente si nada cambia:
    # puesta con lo justo, la vuelta de despues (viva en la foto) se queda.
    ventas = [_venta(SUAZO, 4_730_000, MANZAGOOL)]
    s = _encendido(_orden(_linea()), _foto(saldo=5_909_900, ventas=ventas))
    assert s["_log"] == [("place", SUAZO, 4_909_900, MANZAGOOL)], s["acciones"]
    s = _encendido(_orden(_linea()), _foto(saldo=5_909_900, ventas=ventas, ofertas=[viva]),
                   libro=s["_libro"])
    assert s["acciones"] == [] and s["_escritores"] == 0, s
    # Una puja al Computer de esta vuelta tambien la deja sin caja: con
    # 10 M, la viva de 4,9 M y 5 M al Computer (10 - 5 - 1 = 4 < 4,9).
    ventas = [_venta(SUAZO, 4_730_000, MANZAGOOL), _venta(50_001, 4_990_000)]
    s = _encendido(_orden(_linea(), _linea(50_001, 5_000_000, vendedor=None)),
                   _foto(saldo=10_000_000, ventas=ventas, ofertas=[viva]))
    assert s["_log"] == [("place", 50_001, 5_000_000, None), ("cancel", OFERTA)], s["_log"]


def test_subir_es_una_escritura_y_no_pierde_la_vieja():
    """Hallazgo 5: subir una oferta a un manager es retirarla (SE_SUBE) y
    ponerla en la vuelta siguiente: nunca tres escrituras, y con un
    escritor que falla, una sola."""
    menor = _oferta_nuestra(SUAZO, 4_000_000, MANZAGOOL)
    malo = _Escritor()
    malo._r = lambda: {"sent": True, "success": False}
    s = _encendido(_orden(_linea()), _foto(ofertas=[menor]), escritor=malo,
                   libro={"puestas": [_puesta(importe=4_000_000)], "rechazadas": []})
    assert s["_log"] == [("cancel", OFERTA)], s["_log"]
    assert _claves(s["_libro"]["puestas"]) == [(SUAZO, MANZAGOOL, 4_000_000)], s["_libro"]
    # Si la nueva no la paga la caja, ni se retira la vieja.
    s = _encendido(_orden(_linea()), _foto(saldo=5_000_000, ofertas=[menor]))
    (a,) = _de_la_linea(s)
    assert a["accion"] == "NADA" and a["guardia"] == M.LA_CAJA_NO_LA_PAGA, a
    assert s["_escritores"] == 0
    # Ni si no cabe en la hucha.
    from src.analysis import la_hucha

    foto = _foto(ofertas=[menor])
    orden = _orden(_linea())
    with tempfile.TemporaryDirectory() as carpeta, _ElLibroEn(carpeta), _apagado(**{ENV: "1"}):
        f = orden_mod.leer_la_foto(foto, YO)
        a_managers = M.lo_de_la_vuelta({"snapshot": foto}, orden, f.pop("de_managers"), ahora=LEJOS)

        def _con(libre):
            return [x for x in orden_mod.decidir(
                orden, **f, ahora=LEJOS, horas_jornada=123.0, en_curso=False,
                estados=orden_mod.leer_los_estados(foto),
                hucha={"activa": True, "libre": libre, "player_id": PAPE},
                a_managers=a_managers) if x["player_id"] == SUAZO]

        (x,) = _con(909_899)
        assert x["accion"] == "NADA" and x["guardia"] == la_hucha.GUARDIA, x
        (x,) = _con(909_900)
        assert x["accion"] == "CANCELAR_PUJA" and x["guardia"] == M.SE_SUBE, x


def test_la_del_computer_con_el_parte_malo_fuera_del_mercado_deja_su_nada():
    """Hallazgo 8: la linea del Computer con el parte malo que no esta en su
    mercado deja su NADA con el motivo (encendido); apagado, en silencio."""
    for parte in ("injured", "doubt", "sanctioned"):
        s = _encendido(_orden(_linea(70_001, 3_000_000, vendedor=None)),
                       _foto(ventas=[], estados={70_001: parte}))
        (a,) = _de_la_linea(s, 70_001)
        assert a["accion"] == "NADA" and a["guardia"] == M.NO_ESTA_EN_EL_MERCADO, a
        assert a["estado_del_fichaje"] == parte, a
        s = _encendido(_orden(_linea(SUAZO, 3_000_000, vendedor=None)),
                       _foto(estados={SUAZO: parte}))
        (a,) = _de_la_linea(s)
        assert a["guardia"] == M.LO_VENDE_UN_MANAGER and a["vendedor_en_la_foto"] == MANZAGOOL, a
        s = _corre(_orden(_linea(70_001, 3_000_000, vendedor=None)),
                   _foto(ventas=[], estados={70_001: parte}))
        assert s["acciones"] == [] and s["motivo"] == "NADA_QUE_HACER", s


def test_el_libro_solo_se_escribe_si_cambia():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "libro.json"
        libro = {"puestas": [_puesta()], "rechazadas": []}
        assert M.guardar_el_libro(libro, copy.deepcopy(libro), ruta) is None
        assert not ruta.exists()
        assert M.guardar_el_libro(libro, {}, ruta) is None and ruta.exists()
        assert M.leer_el_libro(ruta) == M.el_libro(libro)
        assert not (Path(carpeta) / "libro.json.tmp").exists()
    # Casar sin saber quien somos o sin `market.offers` no apunta rechazos.
    foto = _foto()
    for yo, f in ((None, foto), (YO, {**foto, "market": {"sales": foto["market"]["sales"]}})):
        assert M.casar_el_libro({"puestas": [_puesta()]}, f, yo, LEJOS)["puestas"] == [
            M.el_libro({"puestas": [_puesta()]})["puestas"][0]], yo


# ------------------------------------------------------------------
# 5. VALIDAR
# ------------------------------------------------------------------

def test_validar_acepta_lo_nuevo_y_rechaza_lo_malo():
    buenas = (
        _orden(_linea()),
        _orden(_linea(hasta="2027-01-10T23:59:00+01:00")),
        _orden(_linea(hasta="2027-01-10")),
        _orden(_linea(), sin_rescate=[POLLO, LUISMI]),
        _orden(_linea(), sin_rescate=[]),
        _orden(_linea(vendedor=None)),
    )
    malas = (
        (_orden(_linea(vendedor="14176382")), M.VENDEDOR_MAL_ESCRITO),
        (_orden(_linea(vendedor=True)), M.VENDEDOR_MAL_ESCRITO),
        (_orden(_linea(vendedor=0)), M.VENDEDOR_MAL_ESCRITO),
        (_orden(_linea(vendedor=-5)), M.VENDEDOR_MAL_ESCRITO),
        (_orden(_linea(vendedor=1.5)), M.VENDEDOR_MAL_ESCRITO),
        (_orden({"player_id": SUAZO, "puja": 1_000_000, "vendedor": None}), M.VENDEDOR_MAL_ESCRITO),
        (_orden(_linea(hasta="mañana")), M.HASTA_MAL_ESCRITO),
        (_orden(_linea(hasta=5)), M.HASTA_MAL_ESCRITO),
        (_orden(_linea(hasta=None)), M.HASTA_MAL_ESCRITO),
        (_orden(_linea(), sin_rescate="Pollo17"), M.SIN_RESCATE_MAL_ESCRITO),
        (_orden(_linea(), sin_rescate=[POLLO, "x"]), M.SIN_RESCATE_MAL_ESCRITO),
        (_orden(_linea(), sin_rescate=[True]), M.SIN_RESCATE_MAL_ESCRITO),
        (_orden(_linea(), sin_rescate=None), M.SIN_RESCATE_MAL_ESCRITO),
    )
    with _apagado(**{ENV: "1"}):
        for orden in buenas:
            assert orden_mod.validar(orden, LEJOS) is None, orden
        for orden, motivo in malas:
            assert orden_mod.validar(orden, LEJOS) == motivo, (orden, motivo)
        # Lo de siempre va antes.
        assert orden_mod.validar(_orden({"player_id": SUAZO, "puja": "x", "vendedor": "y"}),
                                 LEJOS) == "FICHAJE_MAL_ESCRITO"
    with _apagado():
        for orden, _ in malas:
            assert orden_mod.validar(orden, LEJOS) is None, orden


# ------------------------------------------------------------------
# 6. CON BASURA NO LANZA
# ------------------------------------------------------------------

def test_con_basura_no_lanza():
    basuras = (None, 5, "x", [], {}, {"snapshot": "x"}, {"snapshot": {"market": {"offers": "x"}}},
               {"snapshot": {"market": {"offers": [None, 5, {"from": 5}]}}},
               {"competitive_observer": {"rival_intelligence": {"cash_check": {"ok": True},
                                                                "managers": [None, {"user_id": "x"}]}}})
    with tempfile.TemporaryDirectory() as carpeta, _ElLibroEn(carpeta), _apagado(**{ENV: "1"}):
        for b in basuras:
            assert M.el_libro(b) == {"puestas": [], "rechazadas": []}, b
            assert M.casar_el_libro(b, b, YO, b) == {"puestas": [], "rechazadas": []}, b
            assert M.apuntar_lo_hecho(b, b, b) == {"puestas": [], "rechazadas": []}, b
            assert isinstance(M.las_huerfanas(b, b), list)
            assert isinstance(M.el_libro_de_la_vuelta(b, b), dict)
            assert M.cerrar_el_libro(b, b, b) is None
            assert M.validar(b) in (None, M.VENDEDOR_MAL_ESCRITO, M.HASTA_MAL_ESCRITO,
                                    M.SIN_RESCATE_MAL_ESCRITO)
            assert isinstance(M.las_ofertas_a_managers(b, YO), dict)
            assert isinstance(M.las_cajas_de_los_rivales(b), dict)
            assert isinstance(M.las_pujas_vivas(b), dict)
            a = M.lo_de_la_vuelta(b, b, b)
            assert set(a) == {"de_managers", "ofertas", "sin_rescate", "cajas", "vivas",
                              "libro", "libro_leido"}, a
            assert isinstance(M.la_retirada_sin_orden(b, b, "X"), list)
            assert isinstance(M.fuera_del_mercado(b, SUAZO, b), dict)
            assert M.la_linea(b if isinstance(b, dict) else {}, a_managers=b, mercado=None,
                              saldo=b, maximo_de_puja=None, ahora=b, horas_jornada=b,
                              estados=None, acciones=b) == []
            assert isinstance(M.la_linea(_linea(), a_managers=b, mercado=b, saldo=b,
                                         maximo_de_puja=b, ahora=b, horas_jornada=b,
                                         estados=None, acciones=b), list)
            assert M.no_tiene_credito(b) is False
            assert isinstance(M.el_resumen(b), dict)
    # Un libro roto se lee vacio, y uno que no se puede escribir da el
    # error sin lanzar.
    with tempfile.TemporaryDirectory() as carpeta:
        roto = Path(carpeta) / "roto.json"
        for texto in ("{ no es json", "[1, 2]", '{"puestas": 5, "rechazadas": [null, {"player_id": "x"}]}'):
            roto.write_text(texto, encoding="utf-8")
            assert M.leer_el_libro(roto) == {"puestas": [], "rechazadas": []}, texto
        assert M.leer_el_libro(Path(carpeta) / "no_existe.json") == {"puestas": [], "rechazadas": []}
        lleno = {"puestas": [{"player_id": SUAZO, "vendedor": MANZAGOOL, "importe": 1}],
                 "rechazadas": []}
        error = M.guardar_el_libro(lleno, {}, Path(carpeta) / "roto.json" / "no_cabe.json")
        assert isinstance(error, str) and error, error
    # Con una foto rota, `correr` dice lo mismo que apagado (lo que no
    # lee la foto de siempre tampoco lo lee esto).
    for foto in ({"league": {"user": {"id": YO}}, "market": "x"},
                 {"league": {"user": {"id": YO}}, "market": {"offers": [None, "x"], "sales": 5}},
                 {"league": {"user": {"id": YO}}}):
        apagado = _corre(_orden(_linea()), copy.deepcopy(foto))
        encendido = _encendido(_orden(_linea()), copy.deepcopy(foto))
        assert apagado["_log"] == [] and encendido["_log"] == [], (apagado, encendido)
        if str(apagado["motivo"]).startswith("ERROR"):
            assert encendido["motivo"] == apagado["motivo"], (apagado, encendido)
        else:
            assert not str(encendido["motivo"]).startswith("ERROR"), encendido


# ------------------------------------------------------------------

TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]


def main() -> None:
    if "--huella" in sys.argv:
        with _apagado():
            print(f"{tuple(sys.version_info[:2])} huella {la_huella()}")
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
