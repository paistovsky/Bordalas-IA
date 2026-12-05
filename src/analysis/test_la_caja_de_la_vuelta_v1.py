"""
LA CAJA DE LA VUELTA Y EL EMBUDO DE LAS ESCRITURAS (05/12/2026, hito 6, en
sombra). Guardias de `src/analysis/la_caja_de_la_vuelta.py`,
`src/biwenger/el_embudo.py` (en `BiwengerWriteClient`), el gancho de V10 y
`scripts/cuadrar_la_caja.py`.

QUE SE COMPRUEBA

    1. Nacen apagados, con frase en el tablon. Apagados: V10 y `run_cycle`
       no abren nada y las cinco escrituras son las de siempre (misma
       salida, mismas peticiones, ningun fichero), con o sin `origen=`.
       La firma PUBLICADA sale de `__wrapped__` (la real acepta `origen` y
       `**kwargs`), asi que se prueba el comportamiento: una llamada mal
       hecha da el mismo TypeError. Que metodos llevan decorador, fijado.
    2. Los plazos: el primer partido de cada ronda (los de la ventana, el
       adelantado que abre su jornada, la parte de varios partidos); el
       partido suelto de una jornada empezada NO es plazo (E56) y se marca.
       Las rondas son las mismas que las de los otros dos relojes.
    3. La cuenta: caja_peor = saldo - pujas (todas ganadas, por jugador) -
       reservas + cobros seguros antes del plazo (hoy sin fuente: 0). Con
       dos filas reales de la bitacora del saldo (J15: 3.698.706; 02/12 a
       las 19:12: -8.021.651) y fotos hechas con sus cifras: la formula y
       el emparejamiento, no un cuadre con datos reales.
    4. Dos procesos reservando a la vez (multiprocessing): no se pierde
       ningun apunte, ni en la caja ni en el libro de las escrituras.
    5. La puja que rompe el plazo: se apunta que bloquearia y SALE IGUAL.
       Con el reloj del embudo fijo (doctrina 50).
    6. V10 que cae a mitad de vuelta (reserva sin resultado: cuenta, y se
       archiva marcada) y antes de abrir (caja de otra vuelta: no se usa).
       `run_cycle` la abre antes de escribir (el motor viejo ya la
       encuentra) y V10 la reabre sin contar dos veces lo cobrado (con
       apuntes, la foto primera; sin ellos, la de despues, que trae lo que
       se escribio con el embudo apagado); una re-ejecucion del workflow
       es otra vuelta.
    7. El origen: el que se pasa, o el de la pila sin pasarelas.
    8. Nunca se bloquea un once de 11 ni una cancelacion; la cancelacion y
       el cobro mueven la caja; en ensayo no sale nada y se apunta.
    9. Un cliente de prueba con el interruptor puesto no ensucia `data/`.
   10. Con basura, nada lanza; el escritor escribe aunque el embudo falle.
   11. Los ficheros nuevos estan clasificados como libro o no; el cuadre
       solo lee.

Sin red, sin login y sin tocar `data/`: todo va a temporales. Pone y quita
ella misma los interruptores.
"""

from __future__ import annotations

import contextlib
import inspect
import io
import json
import multiprocessing
import os
import sys
import tempfile
import types

from pathlib import Path

RAIZ = Path(__file__).parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import src.biwenger.el_embudo as embudo                     # noqa: E402
import src.biwenger.write_client as escritura               # noqa: E402

from src.analysis import la_caja_de_la_vuelta as L          # noqa: E402


# EL ENTORNO NO DECIDE ESTA GUARDIA (doctrina 104; integracion del sprint 1,
# 05/12/2026). Con `BORDALAS_MODO_SEGURO` puesto (el `--con` de la
# integracion), el escritor frena las pujas y las ventas sin marca antes de
# que salgan: aqui caian 14 de 32, que miden la caja y el embudo con las
# escrituras saliendo. Es lo que debe hacer el modo seguro, y los dos juntos
# los mide `test_el_modo_seguro_en_el_embudo_v1`. Esta mide la caja y el
# embudo solos.
os.environ.pop(escritura.MODO_SEGURO_ENV, None)


ENV_CAJA = "BORDALAS_LA_CAJA_DE_LA_VUELTA"
ENV_TURNO = "BORDALAS_LA_VUELTA_CON_TURNO"

YO = 14175949
TARREGA = 26592
CABRERA = 11800
LORENZO = 41418


# ============================================================
# AYUDAS
# ============================================================

class _Entorno:
    """Pone y quita variables de entorno (None = quitada)."""

    def __init__(self, **valores):
        self.valores = valores

    def __enter__(self):
        self.antes = {k: os.environ.get(k) for k in self.valores}
        for k, v in self.valores.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        return self

    def __exit__(self, *a):
        for k, v in self.antes.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def _apagado(**mas):
    return _Entorno(**{ENV_CAJA: None, ENV_TURNO: None, "BORDALAS_ENSAYO": None,
                       "GITHUB_RUN_ID": None, "GITHUB_RUN_ATTEMPT": None, **mas})


def _encendido(vuelta="V1", **mas):
    # Sin `GITHUB_RUN_ATTEMPT`: la verja corre en Actions, y en una
    # re-ejecucion lo trae a 2 (la vuelta seria "V1.2").
    return _Entorno(**{ENV_CAJA: "1", ENV_TURNO: "1", "BORDALAS_ENSAYO": None,
                       "GITHUB_RUN_ID": vuelta, "GITHUB_RUN_ATTEMPT": None, **mas})


class _Reloj:
    """La hora del embudo y la de la caja, fijas (doctrina 50): la sombra
    de una puja se mide al proximo plazo, y el proximo plazo depende de la
    hora. Con el reloj del sistema, la prueba se pondria roja sola el dia
    que pasara el ultimo plazo del calendario de la prueba. La caja solo
    mira el reloj cuando no se le pasa `ahora` (el gancho de `run_cycle`)."""

    def __init__(self, instante):
        self.instante = L._hora(instante)

    def __enter__(self):
        self.antes = (embudo._ahora, L._ahora)
        hora, fija = L._hora, self.instante
        embudo._ahora = lambda: fija
        L._ahora = lambda ahora=None: hora(ahora) or fija
        return self

    def __exit__(self, *a):
        embudo._ahora, L._ahora = self.antes


class _Rutas:
    """El embudo y la caja a una carpeta temporal."""

    def __init__(self, carpeta):
        self.carpeta = Path(carpeta)

    def __enter__(self):
        self.antes = (embudo.ESCRITURAS, embudo.CAJA)
        embudo.ESCRITURAS = self.carpeta / "escrituras.jsonl"
        embudo.CAJA = self.carpeta / "la_caja_de_la_vuelta.json"
        return self

    def __exit__(self, *a):
        embudo.ESCRITURAS, embudo.CAJA = self.antes

    @property
    def caja(self):
        return self.carpeta / "la_caja_de_la_vuelta.json"

    @property
    def escrituras(self):
        return self.carpeta / "escrituras.jsonl"

    @property
    def libro(self):
        return self.carpeta / "libro_de_la_caja.jsonl"

    def filas(self):
        return [json.loads(x) for x in self.escrituras.read_text(encoding="utf-8").splitlines()] \
            if self.escrituras.exists() else []


class _Respuesta:
    status_code = 200
    text = '{"status": 200}'

    def json(self):
        return {"status": 200}


class _Sesion:
    """Apunta cada escritura; `falla` hace que lance."""

    def __init__(self, falla=None):
        self.escrituras = []
        self.headers = {}
        self.falla = falla

    def _apunta(self, metodo):
        def llamada(url, *args, **kwargs):
            if self.falla is not None:
                raise self.falla
            self.escrituras.append((metodo, url, kwargs.get("json")))
            return _Respuesta()
        return llamada

    def __getattr__(self, nombre):
        if nombre in {"post", "put", "delete", "patch"}:
            return self._apunta(nombre)
        raise AttributeError(nombre)


class _Cliente:
    BASE_URL = "https://biwenger.invalid/api/v2"

    def __init__(self, falla=None):
        self.session = _Sesion(falla)


def _escritor(falla=None):
    """Un BiwengerWriteClient sin login ni red."""
    cliente = object.__new__(escritura.BiwengerWriteClient)
    cliente.client = _Cliente(falla)
    cliente.version = "0"
    cliente.league_id = 2165477
    cliente.user_id = YO
    cliente.league = {}
    return cliente


def _p(j, cuando, n=1):
    return [{"matchday": j, "home": f"Casa {j}-{i}", "away": f"Fuera {j}-{i}",
             "kickoff": cuando} for i in range(n)]


# La J6 (adelantado del 03/09, el grueso del 15-17/09 y el aplazado del
# 21/10), la J8 (09-12/10 y el Rayo-Athletic del 09/12), la J15, la J16 y la
# J23 (adelantada de dos partidos el 02/12, el grueso el 07/02).
CAL = {"matches": (
    _p(6, "2026-09-03T21:00:00+02:00") + _p(6, "2026-09-15T19:00:00+02:00", 3)
    + _p(6, "2026-09-16T21:30:00+02:00", 3) + _p(6, "2026-09-17T21:30:00+02:00", 2)
    + _p(6, "2026-10-21T20:00:00+02:00")
    + _p(8, "2026-10-09T21:00:00+02:00", 3) + _p(8, "2026-10-11T18:30:00+02:00", 3)
    + _p(8, "2026-10-12T21:00:00+02:00", 3) + _p(8, "2026-12-09T20:00:00+01:00")
    + _p(15, "2026-12-04T21:00:00+01:00", 3) + _p(15, "2026-12-06T18:30:00+01:00", 4)
    + _p(15, "2026-12-07T21:00:00+01:00", 3)
    + _p(16, "2026-12-11T21:00:00+01:00", 3) + _p(16, "2026-12-13T18:30:00+01:00", 4)
    + _p(16, "2026-12-14T21:00:00+01:00", 3)
    + _p(23, "2026-12-02T19:00:00+01:00", 2) + _p(23, "2027-02-07T17:00:00+01:00", 8)
)}

MARTES = "2026-12-08T10:00:00+00:00"


def _snapshot(saldo=5_908_249, pujas=((TARREGA, 2252009567, 2_209_543),),
              ofertas=((CABRERA, 3001, 4_740_100), (LORENZO, 3002, 1_531_000))):
    offers = [{"id": oid, "status": "waiting", "amount": imp, "from": {"id": YO},
               "requestedPlayers": [{"id": pid}]} for pid, oid, imp in pujas]
    offers += [{"id": oid, "status": "waiting", "amount": imp, "from": None,
                "requestedPlayers": [{"id": pid}]} for pid, oid, imp in ofertas]
    # Una puja de otro manager y una vieja: no son nuestras ni vivas.
    offers += [{"id": 9, "status": "waiting", "amount": 1, "from": {"id": 7},
                "requestedPlayers": [{"id": 5}]},
               {"id": 8, "status": "accepted", "amount": 2, "from": {"id": YO},
                "requestedPlayers": [{"id": 6}]}]
    return {"league": {"user": {"id": YO}}, "my_team": [{"id": CABRERA, "price": 4_900_000}],
            "market": {"status": {"balance": saldo, "maximumBid": 20_191_206},
                       "offers": offers, "sales": []}}


def _caja_en(carpeta, vuelta="V1", ahora=MARTES, snapshot=None):
    """Abre de verdad una caja en `carpeta` (con la vuelta `vuelta`)."""
    foto = L.la_foto(snapshot or _snapshot())
    return L.abrir(foto, L.las_rondas(CAL), vuelta=vuelta, ahora=ahora,
                   ruta=Path(carpeta) / "la_caja_de_la_vuelta.json",
                   libro=Path(carpeta) / "libro_de_la_caja.jsonl",
                   escrituras=Path(carpeta) / "escrituras.jsonl")


def _las_cinco(cliente, execute=True, **mas):
    return [
        cliente.place_bid(player_id=10, amount=1_000_000, execute=execute, **mas),
        cliente.cancel_bid(offer_id=2252009567, execute=execute, **mas),
        cliente.accept_offer(offer_id=3002, execute=execute, **mas),
        cliente.list_player_for_sale(player_id=60, price=2_000_000, execute=execute, **mas),
        cliente.save_lineup(player_ids=list(range(100, 111)), formation="4-4-2",
                            execute=execute, **mas),
    ]


# Los trabajadores de multiprocessing (arriba del todo: con `spawn` el hijo
# importa este modulo).

def _reserva_mucho(ruta, vuelta, quien, n, importe):
    for i in range(n):
        L.reservar(importe, origen=f"proceso {quien}", motivo=str(i), ruta=ruta, vuelta=vuelta)


def _puja_por_el_embudo(carpeta, quien, n):
    embudo.ESCRITURAS = Path(carpeta) / "escrituras.jsonl"
    embudo.CAJA = Path(carpeta) / "la_caja_de_la_vuelta.json"
    cliente = _escritor()
    for i in range(n):
        cliente.place_bid(player_id=1000 * quien + i, amount=10_000, execute=True,
                          origen=f"proceso {quien}")


def _en_paralelo(objetivo, argumentos):
    try:
        contexto = multiprocessing.get_context("spawn")
    except ValueError:                              # pragma: no cover
        contexto = multiprocessing
    procesos = [contexto.Process(target=objetivo, args=a) for a in argumentos]
    for p in procesos:
        p.start()
    for p in procesos:
        p.join(120)
    assert all(p.exitcode == 0 for p in procesos), [p.exitcode for p in procesos]


# ============================================================
# 1. APAGADOS
# ============================================================

def test_nacen_apagados_y_con_frase():
    from src.telemetry.el_tablon import QUE_HACE

    with _apagado():
        assert not L.activa() and not embudo.activa()
    for valor in ("", "0", "no", "false", "off"):
        with _apagado(**{ENV_CAJA: valor, ENV_TURNO: valor}):
            assert not L.activa() and not embudo.activa(), valor
    for valor in ("1", "true", "si", "yes", " SI "):
        with _apagado(**{ENV_CAJA: valor, ENV_TURNO: valor}):
            assert L.activa() and embudo.activa(), valor
    for env in (ENV_CAJA, ENV_TURNO):
        assert len(QUE_HACE.get(env) or "") > 40, env
    assert L.ENV == ENV_CAJA and embudo.ENV == ENV_TURNO


def test_apagado_v10_no_abre_nada():
    import src.v10_full_autonomous_live as ciclo

    with tempfile.TemporaryDirectory() as d, _apagado():
        salida = L.abrir_desde_el_ciclo({"snapshot": _snapshot()}, carpeta=d, calendario=CAL)
        assert salida == {"activa": False, "motivo": "APAGADA", "resumen": None}, salida
        antes = ciclo.STATUS_PATH
        ciclo.STATUS_PATH = Path(d) / "v10_full_autonomous_status.json"
        try:
            dicho = io.StringIO()
            with contextlib.redirect_stdout(dicho):
                r = ciclo._abrir_la_caja_de_la_vuelta({"snapshot": _snapshot()})
        finally:
            ciclo.STATUS_PATH = antes
        assert r["activa"] is False and dicho.getvalue() == "", (r, dicho.getvalue())
        assert list(Path(d).iterdir()) == []
    # Y V10 la abre justo despues de `run_cycle`, antes de todo lo demas.
    fuente = inspect.getsource(ciclo.run_full_autonomous_cycle)
    assert fuente.index("cycle = run_cycle(") < fuente.index(
        "_abrir_la_caja_de_la_vuelta(cycle)") < fuente.index("subasta = _pujar_en_el_reset(cycle)")


def test_apagado_el_escritor_es_el_de_siempre():
    """Las cinco, con execute=True y en seco: la misma salida y las mismas
    peticiones que el metodo sin embudo (`__wrapped__`), y ningun fichero,
    con `origen=` o sin el."""
    with tempfile.TemporaryDirectory() as d, _apagado(), _Rutas(d):
        for execute in (True, False):
            con = _escritor()
            a = _las_cinco(con, execute=execute)
            b = _las_cinco(_escritor(), execute=execute, origen="la_mejora")
            crudo = _escritor()
            c = [
                escritura.BiwengerWriteClient.place_bid.__wrapped__(
                    crudo, player_id=10, amount=1_000_000, execute=execute),
                escritura.BiwengerWriteClient.cancel_bid.__wrapped__(
                    crudo, offer_id=2252009567, execute=execute),
                escritura.BiwengerWriteClient.accept_offer.__wrapped__(
                    crudo, offer_id=3002, execute=execute),
                escritura.BiwengerWriteClient.list_player_for_sale.__wrapped__(
                    crudo, player_id=60, price=2_000_000, execute=execute),
                escritura.BiwengerWriteClient.save_lineup.__wrapped__(
                    crudo, player_ids=list(range(100, 111)), formation="4-4-2",
                    execute=execute),
            ]
            assert a == b == c
            assert con.client.session.escrituras == crudo.client.session.escrituras
            assert len(con.client.session.escrituras) == (5 if execute else 0)
        assert list(Path(d).iterdir()) == []


_LAS_CINCO = ("place_bid", "accept_offer", "list_player_for_sale", "save_lineup", "cancel_bid")


def _el_type_error(llamada) -> str:
    try:
        llamada()
    except TypeError as error:
        return str(error)
    raise AssertionError("tenia que dar TypeError")


def test_las_firmas_no_cambian():
    """
    OJO CON LA FIRMA PUBLICADA: `inspect.signature` sigue `__wrapped__`
    (lo pone `functools.wraps`), asi que da la de siempre haga lo que haga
    el envoltorio. La REAL es `(self, *args, origen=None, **kwargs)`.
    Comparar firmas publicadas no prueba nada, asi que se prueba el
    comportamiento: apagado y encendido, una llamada mal hecha (un nombre
    que no existe, un posicional de mas, uno que falta) da el MISMO
    TypeError que el metodo sin embudo, y no apunta nada; `origen` solo
    entra por nombre, y apagado se descarta.
    """
    clase = escritura.BiwengerWriteClient
    for nombre in _LAS_CINCO:
        metodo = getattr(clase, nombre)
        real = inspect.signature(metodo, follow_wrapped=False)
        assert list(real.parameters) == ["self", "args", "origen", "kwargs"], (nombre, real)
        assert real.parameters["origen"].kind is inspect.Parameter.KEYWORD_ONLY, nombre
        assert "origen" not in inspect.signature(metodo.__wrapped__).parameters, nombre
    for entorno in (_apagado, _encendido):
        with tempfile.TemporaryDirectory() as d, entorno(), _Rutas(d):
            for nombre in _LAS_CINCO:
                crudo = getattr(clase, nombre).__wrapped__
                parametros = [p for p in inspect.signature(crudo).parameters.values()
                              if p.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD][1:]
                obligatorios = {p.name: 1 for p in parametros
                                if p.default is inspect.Parameter.empty}
                for args, kwargs in (([1] * (len(parametros) + 1), {}),
                                     ([], {**obligatorios, "no_existe": 1}),
                                     ([], {}),
                                     ([1] * len(obligatorios), {"execute": True, "otro": 2})):
                    suyo = _el_type_error(lambda: getattr(_escritor(), nombre)(*args, **kwargs))
                    assert suyo == _el_type_error(lambda: crudo(_escritor(), *args, **kwargs)), (
                        entorno.__name__, nombre, args, kwargs, suyo)
            assert list(Path(d).iterdir()) == [], (entorno.__name__, list(Path(d).iterdir()))
    with _apagado():
        # Por posicion, como siempre (en seco); y `origen` apagado se descarta.
        r = _escritor().place_bid(10, 1_000_000)
        assert r["sent"] is False and r["json"]["amount"] == 1_000_000
        assert _escritor().place_bid(10, 1_000_000, origen="la_mejora") == r
        assert _escritor().save_lineup(list(range(100, 111)), "4-4-2", origen="x") == \
            _escritor().save_lineup(list(range(100, 111)), "4-4-2")
    # Las que no pasan por el embudo, sin tocar.
    for nombre in ("counter_offer", "reject_offer", "redeem_daily_streak"):
        assert not hasattr(getattr(clase, nombre), "__wrapped__"), nombre


def test_los_decoradores_del_escritor():
    """
    Que metodos del escritor llevan decorador: los cinco del embudo, cada
    uno con su nombre, y nada mas que el `staticmethod` de siempre.

    La huella de las fuentes del escritor de `test_la_orden_en_el_escritor_v1`
    (`_fuentes`) se hace con `ast.get_source_segment` del `FunctionDef`,
    que deja FUERA los decoradores: los `@por_el_embudo` no la mueven, asi
    que esa huella no dice que el escritor siga igual. Esta si: un
    decorador nuevo, quitado o cambiado de metodo la pone en rojo.
    """
    import ast

    texto = (RAIZ / "src" / "biwenger" / "write_client.py").read_text(encoding="utf-8")
    decorados = {}
    for nodo in ast.walk(ast.parse(texto)):
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
                and nodo.decorator_list:
            decorados[nodo.name] = [ast.unparse(x) for x in nodo.decorator_list]
    esperados = {nombre: [f"por_el_embudo('{nombre}')"] for nombre in _LAS_CINCO}
    esperados["_safe_response"] = ["staticmethod"]
    assert decorados == esperados, decorados
    # Y cada uno, envuelto por el embudo de SU metodo.
    for nombre in _LAS_CINCO:
        metodo = getattr(escritura.BiwengerWriteClient, nombre)
        assert metodo.__wrapped__.__name__ == nombre and metodo.__module__ == escritura.__name__


# ============================================================
# 2. LOS PLAZOS
# ============================================================

def test_los_plazos_de_las_rondas():
    rondas = {(r["jornada"], r["inicio"][:10]): r for r in L.las_rondas(CAL)}
    # El adelantado que abre su jornada: plazo (de uno o de dos partidos).
    assert rondas[(6, "2026-09-03")]["clase"] == "ADELANTADA"
    assert rondas[(6, "2026-09-03")]["es_plazo"]
    assert rondas[(23, "2026-12-02")]["es_plazo"] and rondas[(23, "2026-12-02")]["partidos"] == 2
    # La parte de varios partidos de una jornada empezada: plazo (Luismi
    # perdio la J6 parte 2 en rojo).
    assert rondas[(6, "2026-09-15")]["es_plazo"] and rondas[(6, "2026-09-15")]["partidos"] == 8
    assert rondas[(23, "2027-02-07")]["es_plazo"]
    # El partido suelto de una jornada empezada: NO es plazo, marcado (E56).
    for clave in ((6, "2026-10-21"), (8, "2026-12-09")):
        assert rondas[clave]["clase"] == "APLAZADA", clave
        assert not rondas[clave]["es_plazo"] and rondas[clave]["suelto_sin_plazo"], clave
    for clave in ((15, "2026-12-04"), (16, "2026-12-11"), (8, "2026-10-09")):
        assert rondas[clave]["es_plazo"] and rondas[clave]["clase"] == "PRINCIPAL", clave
    # Tambien desde `matchdays` (la forma del fichero de produccion).
    por_jornada = {}
    for m in CAL["matches"]:
        por_jornada.setdefault(m["matchday"], []).append(
            {k: v for k, v in m.items() if k != "matchday"})
    otra = {"matchdays": [{"matchday": j, "matches": ms} for j, ms in por_jornada.items()]}
    assert L.las_rondas(otra) == L.las_rondas(CAL)


def test_las_rondas_son_las_de_los_otros_relojes():
    from src.analysis import el_calendario_de_puntos as C
    from src.analysis import la_proxima_jornada as P

    nuestras = [(r["jornada"], L._hora(r["inicio"]), L._hora(r["fin"]), r["partidos"])
                for r in L.las_rondas(CAL)]
    suyas = [(r["jornada"], r["inicio"], r["fin"], r["partidos"]) for r in P.las_rondas(CAL)]
    assert nuestras == suyas
    del_cierre = [(r["matchday"], L._hora(r["start"])) for r in C.las_rondas(CAL)]
    assert [(j, i) for j, i, _, _ in nuestras] == del_cierre


def test_el_proximo_plazo_salta_el_suelto():
    rondas = L.las_rondas(CAL)
    plazo = L.el_proximo_plazo(rondas, MARTES)
    assert (plazo["jornada"], plazo["inicio"]) == (16, "2026-12-11T21:00:00+01:00"), plazo
    sueltos = L.los_sueltos_antes(rondas, MARTES, plazo["inicio"])
    assert [(r["jornada"], r["inicio"]) for r in sueltos] == [(8, "2026-12-09T20:00:00+01:00")]
    # El jueves 10/12 ya no queda suelto antes del viernes.
    assert L.los_sueltos_antes(rondas, "2026-12-10T10:00:00+00:00", plazo["inicio"]) == []
    # Con la J15 por empezar, el plazo es la J15.
    assert L.el_proximo_plazo(rondas, "2026-12-04T10:00:00+00:00")["jornada"] == 15
    # Lo que guarda la caja: lo que no ha acabado.
    vienen = L.las_que_vienen(rondas, MARTES)
    assert [r["jornada"] for r in vienen][:3] == [8, 16, 23]


def test_calendario_basura():
    for cal in (None, "x", 7, {}, {"matches": "x"}, {"matches": [{"matchday": None}]},
                {"matches": [{"matchday": 3, "kickoff": "no es hora"}]},
                {"matchdays": [{"matchday": 3, "matches": [None, 5]}]}):
        assert L.las_rondas(cal) == [], cal
    assert L.el_proximo_plazo(None) is None
    assert L.el_proximo_plazo([None, {"es_plazo": True, "inicio": "x"}]) is None
    assert L.los_sueltos_antes("x") == []


# ============================================================
# 3. LA CUENTA
# ============================================================

def test_la_foto():
    foto = L.la_foto(_snapshot())
    assert foto["saldo"] == 5_908_249 and foto["maximo_de_puja"] == 20_191_206
    assert foto["pujas_vivas"] == {str(TARREGA): {"offer_id": 2252009567, "amount": 2_209_543}}
    assert [(c["player_id"], c["offer_id"], c["importe"], c["prob"])
            for c in foto["cobros_probables"]] == [(CABRERA, 3001, 4_740_100, None),
                                                   (LORENZO, 3002, 1_531_000, None)]
    assert foto["cobros_seguros"] == []
    con = L.la_foto(_snapshot(), cobros_seguros=[{"importe": 300_000, "cuando": MARTES,
                                                  "que": "premio J15"}, {"importe": 0}])
    assert con["cobros_seguros"] == [{"importe": 300_000, "cuando": MARTES, "que": "premio J15"}]
    # Sin saber quien somos, o sin saldo: no hay foto.
    sin_yo = _snapshot()
    sin_yo["league"] = {}
    assert L.la_foto(sin_yo) is None
    assert L.la_foto(sin_yo, yo=YO)["saldo"] == 5_908_249
    sin_saldo = _snapshot()
    sin_saldo["market"]["status"] = {}
    assert L.la_foto(sin_saldo) is None
    for basura in (None, "x", [], {"market": "x"}):
        assert L.la_foto(basura) is None


def test_caja_peor_la_formula():
    foto = {"saldo": 5_000_000, "pujas_vivas": {"1": {"offer_id": 11, "amount": 1_000_000},
                                                "2": {"offer_id": 12, "amount": 500_000}},
            "cobros_seguros": [{"importe": 200_000, "cuando": None},
                               {"importe": 700_000, "cuando": "2026-12-10T07:00:00+00:00"}]}
    caja = L.nueva_caja(foto, [], vuelta="V1", ahora=MARTES)
    # Sin plazo: solo los cobros sin fecha.
    assert L.caja_peor(caja) == 5_000_000 - 1_500_000 + 200_000
    # El cobro del jueves cuenta para el viernes, no para el miercoles.
    assert L.caja_peor(caja, "2026-12-11T20:00:00+00:00") == 5_000_000 - 1_500_000 + 900_000
    assert L.caja_peor(caja, "2026-12-09T19:00:00+00:00") == 5_000_000 - 1_500_000 + 200_000
    # Una reserva sin jugador (un paso que aparta dinero) resta entera.
    con = L.con_apunte(caja, {"tipo": L.RESERVA, "id": "r", "importe": 300_000})
    assert L.caja_peor(con) == 3_400_000
    assert con["apuntes"][0]["n"] == 1 and caja["apuntes"] == []
    assert L.caja_peor({"foto": {}}) is None and L.caja_peor(None) is None


def test_la_puja_sustituye_por_jugador():
    foto = {"saldo": 5_000_000, "pujas_vivas": {"1": {"offer_id": 11, "amount": 1_000_000}},
            "cobros_seguros": []}
    caja = L.nueva_caja(foto, [], ahora=MARTES)

    def con(*apuntes):
        c = caja
        for a in apuntes:
            c = L.con_apunte(c, a)
        return L.caja_peor(c)

    def reserva(ident, jugador, importe):
        return {"tipo": L.RESERVA, "id": ident, "metodo": "place_bid", "jugador": jugador,
                "importe": importe}

    def resultado(ident, exito, metodo="place_bid", **mas):
        return {"tipo": L.RESULTADO, "reserva": ident, "metodo": metodo, "exito": exito, **mas}

    # Subir la puja por el 1 a 1,5 M: sustituye (no suma).
    assert con(reserva("a", 1, 1_500_000), resultado("a", True)) == 3_500_000
    # Sin resultado (el proceso cayo): la mayor de las dos.
    assert con(reserva("a", 1, 1_500_000)) == 3_500_000
    assert con(reserva("a", 1, 400_000)) == 4_000_000
    # Fallida: la de la foto sigue.
    assert con(reserva("a", 1, 1_500_000), resultado("a", False)) == 4_000_000
    # Por otro jugador: suma.
    assert con(reserva("b", 2, 700_000), resultado("b", True)) == 3_300_000
    # La orden: puja la nueva y retira la vieja (su oferta): queda la nueva.
    assert con(reserva("a", 1, 1_200_000), resultado("a", True),
               resultado(None, True, "cancel_bid", offer_id=11, jugador=1)) == 3_800_000
    # Cancelar la de la foto: libera.
    assert con(resultado(None, True, "cancel_bid", offer_id=11, jugador=1)) == 5_000_000
    assert con(resultado(None, False, "cancel_bid", offer_id=11, jugador=1)) == 4_000_000
    # Aceptar una oferta: cobro seguro desde ese momento.
    assert con(resultado(None, True, "accept_offer", offer_id=3, importe=900_000)) == 4_900_000
    assert con(resultado(None, False, "accept_offer", offer_id=3, importe=900_000)) == 4_000_000


def test_cuadra_con_la_bitacora():
    """
    La cuenta de la caja contra la de la bitacora del saldo, con DOS FILAS
    COPIADAS TAL CUAL de `data/solvency/bitacora_del_saldo.jsonl` (lineas
    953 y 998: el 02/12 a las 19:12, con la puja por Zabiri, y la J15 al
    saque).

    LO QUE NO PRUEBA: las fotos de la caja se construyen a mano con las
    mismas cifras de esas filas (saldo y pujas), asi que `saldo - pujas ==
    balance - committed` es una identidad de la formula, no un cuadre con
    datos reales. Lo que si prueba es la formula (al euro, con las cifras de
    verdad) y el emparejamiento con la fila mas cercana a la apertura (a 30
    min o menos). El cuadre de verdad sale de `scripts/cuadrar_la_caja.py`
    con la bitacora, los logs y los artefactos de las vueltas.
    """
    filas = [
        {"at": "2026-12-02T19:12:13.970618+00:00", "balance": 5398249,
         "maximum_bid": 8430849, "roster_value": 65810000, "hours_to_reset": 10.8,
         "committed": 13419900, "source": "TABLON"},
        {"at": "2026-12-04T20:13:31.333221+00:00", "balance": 5908249,
         "maximum_bid": 20191206, "roster_value": 65970000, "hours_to_reset": 9.78,
         "committed": 2209543, "source": "TABLON"},
    ]
    assert [L.caja_de_la_bitacora(f) for f in filas] == [-8_021_651, 3_698_706]
    assert L.caja_de_la_bitacora({}) is None
    caja = L.nueva_caja(L.la_foto(_snapshot()), L.las_rondas(CAL),
                        ahora="2026-12-04T20:10:00+00:00")
    cuadre = L.cuadrar_con_la_bitacora(caja, filas)
    assert cuadre["cuadra"] is True and cuadre["diferencia"] == 0, cuadre
    assert cuadre["fila_at"] == "2026-12-04T20:13:31.333221+00:00"
    assert cuadre["caja"] == 3_698_706 == L.caja_peor(caja, "2026-12-04T21:00:00+01:00")
    zabiri = L.nueva_caja(L.la_foto(_snapshot(5_398_249, ((99, 5, 13_419_900),), ())), [],
                          ahora="2026-12-02T19:05:00+00:00")
    cuadre = L.cuadrar_con_la_bitacora(zabiri, filas)
    assert cuadre["cuadra"] is True and cuadre["caja"] == -8_021_651, cuadre
    # Con otra cifra en la foto, no cuadra y dice cuanto.
    otra = L.nueva_caja(L.la_foto(_snapshot(5_398_249, ((99, 5, 13_000_000),), ())), [],
                        ahora="2026-12-02T19:05:00+00:00")
    assert L.cuadrar_con_la_bitacora(otra, filas)["diferencia"] == 419_900
    # Lejos de toda fila (a mas de 30 min): no se dice que cuadre.
    lejos = L.nueva_caja(caja["foto"], [], ahora="2026-12-03T12:00:00+00:00")
    assert L.cuadrar_con_la_bitacora(lejos, filas)["cuadra"] is None
    # Con apuntes, la foto sola es la que se cuadra.
    con = L.con_apunte(caja, {"tipo": L.RESERVA, "id": "x", "importe": 1})
    assert L.cuadrar_con_la_bitacora(con, filas)["cuadra"] is True


# ============================================================
# 4. DOS PROCESOS A LA VEZ
# ============================================================

def test_dos_procesos_reservando_a_la_vez():
    with tempfile.TemporaryDirectory() as d, _apagado():
        caja = _caja_en(d, vuelta="V1", ahora=None)
        ruta = str(Path(d) / "la_caja_de_la_vuelta.json")
        _en_paralelo(_reserva_mucho, [(ruta, "V1", q, 25, 10_000) for q in range(4)])
        final = L.leer(ruta)
        apuntes = final["apuntes"]
        assert len(apuntes) == 100, len(apuntes)
        assert [a["n"] for a in apuntes] == list(range(1, 101))
        assert len({a["id"] for a in apuntes}) == 100
        assert len({a["pid"] for a in apuntes}) == 4
        assert L.caja_peor(final) == L.caja_peor(caja) - 100 * 10_000
        assert not Path(ruta + ".tmp").exists() and not Path(d, "la_caja_de_la_vuelta.json.tmp").exists()


def test_dos_procesos_por_el_embudo():
    with tempfile.TemporaryDirectory() as d, _encendido("V7"), _Rutas(d) as r:
        _caja_en(d, vuelta="V7", ahora=None)
        _en_paralelo(_puja_por_el_embudo, [(d, q, 10) for q in (1, 2, 3)])
        filas = r.filas()
        assert len(filas) == 30 and all(f["resultado"] == "OK" for f in filas)
        assert {f["origen"] for f in filas} == {"proceso 1", "proceso 2", "proceso 3"}
        assert all(f["origen_explicito"] and f["vuelta"] == "V7" for f in filas)
        caja = L.leer(r.caja)
        tipos = [a["tipo"] for a in caja["apuntes"]]
        assert tipos.count(L.RESERVA) == 30 and tipos.count(L.RESULTADO) == 30
        assert L.el_resumen(caja)["reservas_sin_resultado"] == 0
        assert L.caja_peor(caja) == 5_908_249 - 2_209_543 - 30 * 10_000


# ============================================================
# 5. LA PUJA QUE ROMPE EL PLAZO (SOLO SE APUNTA)
# ============================================================

def test_la_puja_que_rompe_el_plazo():
    """Con el reloj del embudo FIJO el martes 08/12 (doctrina 50): la caja
    se abre ese martes y la sombra se mide al viernes de la J16, saltando
    el suelto de la J8 del miercoles. Antes leia el reloj del sistema, y el
    07/02/2027 (el ultimo plazo del calendario de la prueba) se habria
    puesto roja sola, parando el ciclo."""
    assert "datetime.now" not in inspect.getsource(embudo._antes)
    with tempfile.TemporaryDirectory() as d, _encendido("V1"), _Rutas(d) as r, _Reloj(MARTES):
        _caja_en(d, vuelta="V1", ahora=MARTES)
        cliente = _escritor()
        # 3.698.706 - 2.800.000 = 898.706 < 1 M: bloquearia, y sale igual.
        rompe = cliente.place_bid(player_id=777, amount=2_800_000, execute=True)
        assert rompe["sent"] is True and rompe["success"] is True
        assert cliente.client.session.escrituras[-1][2]["amount"] == 2_800_000
        cabe = cliente.place_bid(player_id=778, amount=100_000, execute=True)
        assert cabe["sent"] is True
        primera, segunda = r.filas()
        sombra = primera["sombra"]
        assert sombra["caja_peor"] == 3_698_706 and sombra["despues"] == 898_706
        assert sombra["bloquearia"] is True and sombra["kappa"] == 1_000_000
        assert (sombra["jornada"], sombra["plazo"]) == (16, "2026-12-11T21:00:00+01:00"), sombra
        assert [(s["jornada"], s["inicio"]) for s in sombra["sueltos"]] == [
            (8, "2026-12-09T20:00:00+01:00")]
        assert primera["at"] == L._hora(MARTES).isoformat()
        # La segunda ya cuenta la primera (898.706 - 100.000).
        assert segunda["sombra"]["despues"] == 798_706 and segunda["sombra"]["bloquearia"]
        assert primera["metodo"] == "place_bid" and primera["jugador"] == 777
        assert primera["importe"] == 2_800_000 and primera["resultado"] == "OK"
        assert all(a["at"] == L._hora(MARTES).isoformat() for a in L.leer(r.caja)["apuntes"])
    # Pasado el ultimo plazo del calendario: no hay plazo, se dice, y la
    # cuenta es la misma (no hay cobros seguros que dependan de el).
    despues = "2027-03-01T12:00:00+00:00"
    with tempfile.TemporaryDirectory() as d, _encendido("V1"), _Rutas(d) as r, _Reloj(despues):
        _caja_en(d, vuelta="V1", ahora=despues)
        _escritor().place_bid(player_id=777, amount=2_800_000, execute=True)
        sombra = r.filas()[-1]["sombra"]
        assert sombra["motivo"] == "SIN_PLAZO_CONOCIDO" and sombra["jornada"] is None
        assert sombra["despues"] == 898_706 and sombra["bloquearia"] is True
    # Puro: subir la puja por el mismo jugador solo resta la diferencia.
    caja = L.nueva_caja(L.la_foto(_snapshot()), L.las_rondas(CAL), ahora=MARTES)
    sube = L.lo_que_bloquearia(caja, TARREGA, 2_500_000, MARTES)
    assert sube["despues"] == 3_698_706 - (2_500_000 - 2_209_543) and not sube["bloquearia"]
    assert sube["jornada"] == 16 and [s["jornada"] for s in sube["sueltos"]] == [8]
    assert sube["sueltos"][0]["caja_peor"] == sube["despues"]
    sin_plazo = L.lo_que_bloquearia(L.nueva_caja(caja["foto"], [], ahora=MARTES), 1, 1, MARTES)
    assert sin_plazo["motivo"] == "SIN_PLAZO_CONOCIDO" and sin_plazo["bloquearia"] is False


# ============================================================
# 6. V10 QUE CAE
# ============================================================

def test_v10_cae_a_mitad_de_vuelta():
    with tempfile.TemporaryDirectory() as d, _encendido("V1"), _Rutas(d) as r:
        _caja_en(d, vuelta="V1", ahora=None)
        # El proceso aparto 1 M y cayo antes de escribir: cuenta.
        assert L.reservar(1_000_000, jugador=55, origen="la_mejora", ruta=r.caja)
        caja = L.leer(r.caja)
        assert L.caja_peor(caja) == 3_698_706 - 1_000_000
        assert L.el_resumen(caja)["reservas_sin_resultado"] == 1
        # La escritura que lanza: la excepcion sale tal cual, se apunta, y su
        # reserva se suelta (no salio).
        roto = _escritor(falla=ConnectionError("se cayo la red"))
        try:
            roto.place_bid(player_id=56, amount=500_000, execute=True)
            raise AssertionError("tenia que lanzar")
        except ConnectionError as error:
            assert str(error) == "se cayo la red"
        fila = r.filas()[-1]
        assert fila["resultado"] == "EXCEPCION: ConnectionError" and fila["exito"] is False
        assert L.caja_peor(L.leer(r.caja)) == 3_698_706 - 1_000_000
        # La vuelta siguiente archiva la caja (sin lo que se puede rehacer),
        # marcada, y con ella sale la misma cuenta.
        siguiente = _caja_en(d, vuelta="V2", ahora=None)
        assert siguiente["apuntes"] == [] and siguiente["vuelta"] == "V2"
        archivo = [json.loads(x) for x in r.libro.read_text(encoding="utf-8").splitlines()]
        assert len(archivo) == 1 and archivo[0]["vuelta"] == "V1"
        assert archivo[0]["reservas_sin_resultado"] == 1
        assert archivo[0]["caja_peor"] == 3_698_706 - 1_000_000
        assert len(archivo[0]["caja"]["apuntes"]) == 3
        assert "plazos" not in archivo[0]["caja"] and "antes_de_abrir" not in archivo[0]["caja"]
        assert "cobros_probables" not in archivo[0]["caja"]["foto"]
        assert L.caja_peor(archivo[0]["caja"]) == archivo[0]["caja_peor"]
        assert len(json.dumps(archivo[0])) < 3000
        # V10 que abre dos veces la misma vuelta conserva lo apuntado.
        L.reservar(5, ruta=r.caja, vuelta="V2")
        otra_vez = _caja_en(d, vuelta="V2", ahora=None)
        assert len(otra_vez["apuntes"]) == 1
        assert len(r.libro.read_text(encoding="utf-8").splitlines()) == 1


def test_v10_cae_antes_de_abrir():
    """La caja del disco es de la vuelta anterior (V10 cayo antes de que
    `run_cycle` abriera la suya, o alli no se pudo): no se usa ni se toca."""
    with tempfile.TemporaryDirectory() as d, _Rutas(d) as r:
        with _apagado():
            _caja_en(d, vuelta="V0", ahora=None)
        antes = r.caja.read_bytes()
        with _encendido("V1"):
            assert L.reservar(1, ruta=r.caja) is None
            res = _escritor().place_bid(player_id=1, amount=50_000_000, execute=True)
            assert res["sent"] is True
        fila = r.filas()[-1]
        assert fila["caja"] == "DE_OTRA_VUELTA"
        assert fila["sombra"] == {"bloquearia": None, "motivo": "SIN_CAJA_DE_ESTA_VUELTA"}
        assert r.caja.read_bytes() == antes
        r.caja.unlink()
        with _encendido("V1"):
            _escritor().place_bid(player_id=1, amount=1, execute=True)
        assert r.filas()[-1]["caja"] == "SIN_CAJA"
        # Sin GITHUB_RUN_ID (a mano): vale la abierta hace menos de 45 min.
        with _encendido(None):
            _caja_en(d, vuelta=None, ahora=None)
            _escritor().place_bid(player_id=1, amount=1, execute=True)
        assert r.filas()[-1]["caja"] == "DE_ESTA_VUELTA"
        vieja = {"foto": {"saldo": 1}, "vuelta": None, "abierta_en": "2026-12-01T00:00:00+00:00"}
        assert not L.es_de_esta_vuelta(vieja, None, MARTES)


def test_v10_abre_la_caja():
    import src.v10_full_autonomous_live as ciclo

    otra = _snapshot(saldo=6_000_000)
    with tempfile.TemporaryDirectory() as d, _encendido("V9"):
        # La escritura del motor viejo ya esta en el libro de las escrituras.
        Path(d, "escrituras.jsonl").write_text(
            json.dumps({"vuelta": "V9", "metodo": "accept_offer", "resultado": "OK"}) + "\n"
            + json.dumps({"vuelta": "V8", "metodo": "place_bid"}) + "\n", encoding="utf-8")
        salida = L.abrir_desde_el_ciclo({"snapshot": _snapshot(), "post_action": {
            "snapshot": otra}}, carpeta=d, calendario=CAL, ahora=MARTES)
        assert salida["activa"] and salida["motivo"] == "ABIERTA", salida
        caja = L.leer(Path(d) / "la_caja_de_la_vuelta.json")
        assert caja["vuelta"] == "V9" and caja["de_donde"] == "post_action"
        assert caja["foto"]["saldo"] == 6_000_000
        assert [e["metodo"] for e in caja["antes_de_abrir"]] == ["accept_offer"]
        assert caja["cerrojo"] in ("flock", "msvcrt")
        assert salida["resumen"]["caja_peor"] == 6_000_000 - 2_209_543
        assert salida["resumen"]["jornada"] == 16
        assert "caja_peor 3790457" in L.la_frase(salida)
        # El gancho de V10, en la carpeta de su estado, y SIN IMPRIMIR NADA
        # (la pantalla de la vuelta tiene huella en la verja). El calendario
        # de la cache, cambiado por el de la prueba: la verja no lee la
        # carpeta de estado (regla 23).
        import src.analysis.matchday_calendar_engine as motor_del_calendario

        antes = (ciclo.STATUS_PATH, motor_del_calendario.load_calendar_cache)
        ciclo.STATUS_PATH = Path(d) / "otra" / "v10_full_autonomous_status.json"
        motor_del_calendario.load_calendar_cache = lambda: CAL
        try:
            dicho = io.StringIO()
            with contextlib.redirect_stdout(dicho):
                r = ciclo._abrir_la_caja_de_la_vuelta({"snapshot": _snapshot()})
        finally:
            ciclo.STATUS_PATH, motor_del_calendario.load_calendar_cache = antes
        assert r["activa"] and (Path(d) / "otra" / "la_caja_de_la_vuelta.json").exists(), r
        assert dicho.getvalue() == "", dicho.getvalue()
        # Sin foto o con basura: no abre y lo dice.
        for mala in (None, {}, {"snapshot": "x"}, "x"):
            assert L.abrir_desde_el_ciclo(mala, carpeta=d, calendario=CAL)["motivo"] == "SIN_FOTO"
            assert L.abrir_antes_de_escribir(mala, carpeta=d, calendario=CAL)["motivo"] == \
                "SIN_FOTO"


def test_run_cycle_abre_la_caja_antes_de_escribir():
    """
    La caja se abre en `run_cycle` ANTES de la escritura del motor viejo y
    de la parte competitiva, con la foto de antes de escribir. Asi la puja
    del motor viejo pasa por el embudo con la caja de ESTA vuelta y su
    sombra queda medida (abierta despues, en V10, salia DE_OTRA_VUELTA y
    sin sombra). V10, despues, la vuelve a abrir: es la misma vuelta y
    tiene apuntes, asi que se quedan la foto primera y sus apuntes.
    """
    import src.autopilot as motor

    fuente = inspect.getsource(motor.run_cycle)
    gancho = "if live:\n        _abrir_la_caja_antes_de_escribir(snapshot)"
    assert fuente.count("_abrir_la_caja_antes_de_escribir(") == fuente.count(gancho) == 1
    assert fuente.index("= refresh_snapshot()") < fuente.index(gancho) < fuente.index(
        "execute_autopilot_decision(") < fuente.index("execute_competitive_live_action(")
    # Apagado: ni lee, ni escribe, ni imprime.
    with tempfile.TemporaryDirectory() as d, _apagado():
        dicho = io.StringIO()
        with contextlib.redirect_stdout(dicho):
            r = motor._abrir_la_caja_antes_de_escribir(_snapshot(), carpeta=d)
        assert r == {"activa": False, "motivo": "APAGADA", "resumen": None}, r
        assert dicho.getvalue() == "" and list(Path(d).iterdir()) == []
    # Encendido: la caja de la vuelta R5 con la foto de antes de escribir.
    with tempfile.TemporaryDirectory() as d, _encendido("R5"), _Rutas(d) as rutas, \
            _Reloj(MARTES):
        dicho = io.StringIO()
        with contextlib.redirect_stdout(dicho):
            r = motor._abrir_la_caja_antes_de_escribir(_snapshot(), carpeta=d, calendario=CAL,
                                                       ahora=MARTES)
        assert r["motivo"] == "ABIERTA" and dicho.getvalue() == "", (r, dicho.getvalue())
        caja = L.leer(rutas.caja)
        assert caja["vuelta"] == "R5" and caja["de_donde"] == "antes_de_escribir"
        assert caja["antes_de_abrir"] == [] and caja["foto"]["saldo"] == 5_908_249
        # Los cobros seguros no tienen fuente: la foto los lleva vacios.
        assert caja["foto"]["cobros_seguros"] == []
        # El motor viejo puja (por el escritor de verdad, sin red): la caja
        # ya es de esta vuelta, con reserva, resultado y sombra.
        escritor = _escritor()
        escritor.place_bid(player_id=777, amount=2_800_000, execute=True,
                           origen="src.autopilot_executor")
        fila = rutas.filas()[-1]
        assert fila["caja"] == "DE_ESTA_VUELTA" and fila["sombra"]["bloquearia"] is True
        assert fila["sombra"]["jornada"] == 16
        # V10, tras `run_cycle`, con la foto de despues (ya con la puja):
        # la misma vuelta, la misma foto, los mismos apuntes y la misma caja.
        despues = _snapshot(pujas=((TARREGA, 2252009567, 2_209_543), (777, 4040, 2_800_000)))
        antes = L.caja_peor(L.leer(rutas.caja))
        salida = L.abrir_desde_el_ciclo({"snapshot": _snapshot(),
                                         "post_action": {"snapshot": despues}},
                                        carpeta=d, calendario=CAL, ahora=MARTES)
        assert salida["motivo"] == "ABIERTA", salida
        reabierta = L.leer(rutas.caja)
        assert reabierta["de_donde"] == "antes_de_escribir" and reabierta["foto"] == caja["foto"]
        assert len(reabierta["apuntes"]) == 2 and L.caja_peor(reabierta) == antes == 898_706
        assert reabierta["reaperturas"] == [{"at": L._hora(MARTES).isoformat(),
                                             "de_donde": "post_action", "saldo": 5_908_249,
                                             "pujas": 2_209_543 + 2_800_000,
                                             "se_queda": "LA_PRIMERA"}]
        assert not rutas.libro.exists()


class _Alto(Exception):
    """Para `run_cycle` justo despues de la escritura del motor viejo."""


def _run_cycle_hasta_la_puja(motor, snapshot, live, puja):
    """
    Corre el `run_cycle` DE VERDAD con lo de antes de escribir cambiado por
    nada (sin red, sin `data/`, sin imprimir fuera) y un motor viejo que
    puja `puja` (jugador, importe) por el escritor de verdad y para la
    vuelta. Devuelve lo que imprimio.
    """
    vacio = lambda *a, **k: {}                                  # noqa: E731
    nada = lambda *a, **k: None                                 # noqa: E731

    def el_motor_viejo(decision=None, execute=False):
        if execute:
            _escritor().place_bid(player_id=puja[0], amount=puja[1], execute=True)
        raise _Alto()

    cambios = {
        "refresh_snapshot": lambda: ("foto.json", snapshot),
        "build_market_clock": vacio, "print_market_clock": nada,
        "reset_rival_intelligence_cache": nada, "build_cycle_acquisition_board": vacio,
        "print_acquisition_board": nada, "players_with_live_bid": lambda *a, **k: set(),
        "build_bid_exposure": vacio, "build_global_decision": lambda *a, **k: {"state": {}},
        "print_position_guardrail": nada, "build_competitive_observer": vacio,
        "print_cycle_result": nada, "print_competitive_observer": nada,
        "append_competitive_log": nada, "ensure_lineup_baseline": lambda *a, **k: False,
        "select_live_decision": vacio, "execute_autopilot_decision": el_motor_viejo,
    }
    import src.analysis.sale_intent as intencion

    antes = {k: getattr(motor, k) for k in cambios}
    intencion_antes = intencion.build_sale_intent
    dicho = io.StringIO()
    try:
        for k, v in cambios.items():
            setattr(motor, k, v)
        intencion.build_sale_intent = vacio
        with contextlib.redirect_stdout(dicho):
            try:
                motor.run_cycle(live=live, competitive_live=live)
                raise AssertionError("tenia que parar en el motor viejo")
            except _Alto:
                pass
    finally:
        for k, v in antes.items():
            setattr(motor, k, v)
        intencion.build_sale_intent = intencion_antes
    return dicho.getvalue()


def test_run_cycle_de_verdad_abre_antes_del_motor_viejo():
    """
    El `run_cycle` de verdad (todo lo de antes de escribir, cambiado por
    nada): encendido y en vivo, la caja de ESTA vuelta esta abierta cuando
    el motor viejo puja, asi que su escritura queda DE_ESTA_VUELTA, con su
    reserva, su resultado y su sombra. Es el escritor que puja sobre deuda
    (speculation_engine): el que mas hay que medir en la semana en sombra.
    Apagado, o en seco, ni se abre ni se escribe nada en la carpeta.
    """
    import src.autopilot as motor
    import src.analysis.la_caja_de_la_vuelta as libro

    with tempfile.TemporaryDirectory() as d, _encendido("R8"), _Rutas(d) as rutas, \
            _Reloj(MARTES):
        # La caja de la vuelta anterior en disco (la de R7).
        _caja_en(d, vuelta="R7", ahora="2026-12-08T09:00:00+00:00")
        # La carpeta y el calendario de la caja, los de la prueba (la verja
        # no lee la carpeta de estado, regla 23).
        import src.analysis.matchday_calendar_engine as motor_del_calendario

        antes = (libro.DIRECTORIO, motor_del_calendario.load_calendar_cache)
        libro.DIRECTORIO = Path(d)
        motor_del_calendario.load_calendar_cache = lambda: CAL
        try:
            _run_cycle_hasta_la_puja(motor, _snapshot(), True, (777, 2_800_000))
        finally:
            libro.DIRECTORIO, motor_del_calendario.load_calendar_cache = antes
        fila = rutas.filas()[-1]
        assert fila["vuelta"] == "R8" and fila["caja"] == "DE_ESTA_VUELTA", fila
        assert fila["sombra"]["bloquearia"] is True and fila["sombra"]["despues"] == 898_706
        assert fila["sombra"]["jornada"] == 16
        caja = L.leer(rutas.caja)
        assert caja["vuelta"] == "R8" and caja["de_donde"] == "antes_de_escribir"
        assert [a["tipo"] for a in caja["apuntes"]] == [L.RESERVA, L.RESULTADO]
        assert L.caja_peor(caja) == 898_706
        # La de R7, archivada.
        archivo = [json.loads(x) for x in rutas.libro.read_text(encoding="utf-8").splitlines()]
        assert [a["vuelta"] for a in archivo] == ["R7"]
    # En seco (con el interruptor) y apagado (en vivo): nada en la carpeta.
    for entorno, live in ((_encendido("R9"), False), (_apagado(), True)):
        with tempfile.TemporaryDirectory() as d, entorno, _Rutas(d):
            antes = libro.DIRECTORIO
            libro.DIRECTORIO = Path(d)
            try:
                _run_cycle_hasta_la_puja(motor, _snapshot(), live, (777, 1))
            finally:
                libro.DIRECTORIO = antes
            assert list(Path(d).iterdir()) == [], (live, list(Path(d).iterdir()))


def test_reabrir_sin_apuntes_pone_la_foto_nueva():
    """
    Con la caja encendida y el EMBUDO APAGADO, la puja del motor viejo no
    deja apunte. Si V10, al reabrir, se quedara la foto de antes de
    escribir, la caja no veria esa puja y saldria MAYOR que la real (5 M
    de mas aqui): lo contrario del peor caso. Sin apuntes no hay nada que
    contar dos veces, asi que se pone la foto de despues, y la primera
    queda resumida en la reapertura.
    """
    import src.autopilot as motor

    despues = _snapshot(pujas=((TARREGA, 2252009567, 2_209_543), (777, 4040, 5_000_000)))
    with tempfile.TemporaryDirectory() as d, _encendido("R6", **{ENV_TURNO: None}), \
            _Rutas(d) as rutas, _Reloj(MARTES):
        assert L.activa() and not embudo.activa()
        motor._abrir_la_caja_antes_de_escribir(_snapshot(), carpeta=d, calendario=CAL,
                                               ahora=MARTES)
        # El motor viejo puja 5 M con el embudo apagado: nada se apunta.
        assert _escritor().place_bid(player_id=777, amount=5_000_000, execute=True)["sent"]
        assert L.leer(rutas.caja)["apuntes"] == [] and rutas.filas() == []
        salida = L.abrir_desde_el_ciclo({"snapshot": _snapshot(),
                                         "post_action": {"snapshot": despues}},
                                        carpeta=d, calendario=CAL, ahora=MARTES)
        assert salida["motivo"] == "ABIERTA", salida
        caja = L.leer(rutas.caja)
        assert caja["vuelta"] == "R6" and caja["de_donde"] == "post_action"
        assert L.caja_peor(caja) == 5_908_249 - 2_209_543 - 5_000_000
        assert caja["reaperturas"] == [{
            "at": L._hora(MARTES).isoformat(), "de_donde": "post_action",
            "saldo": 5_908_249, "pujas": 2_209_543 + 5_000_000, "se_queda": "LA_NUEVA",
            "primera": {"abierta_en": L._hora(MARTES).isoformat(),
                        "de_donde": "antes_de_escribir", "saldo": 5_908_249,
                        "pujas": 2_209_543}}], caja["reaperturas"]
        assert caja["plazos"] and not rutas.libro.exists()
        # Y la reapertura se archiva con la caja al cerrar la vuelta.
        _caja_en(d, vuelta="R7", ahora=MARTES)
        archivo = [json.loads(x) for x in rutas.libro.read_text(encoding="utf-8").splitlines()]
        assert archivo[0]["caja"]["reaperturas"] == caja["reaperturas"]
        assert archivo[0]["caja_peor"] == L.caja_peor(caja)


def test_reabrir_la_misma_vuelta_no_cuenta_dos_veces():
    """
    El caso de la revision: saldo 3 M y una oferta del Computer de 1 M.
    Aceptada, la caja es 4 M. Si al reabrir la MISMA vuelta se pusiera la
    foto nueva (saldo 4 M, que ya trae el cobro) con los apuntes viejos,
    el cobro sumaria dos veces: 5 M. Se queda la foto primera: 4 M.

    Una RE-EJECUCION del workflow trae el mismo `GITHUB_RUN_ID` y la cache
    de ese run: con `GITHUB_RUN_ATTEMPT` 2 es otra vuelta ("R1.2"), la del
    primer intento se archiva y se abre con la foto nueva, sin apuntes.
    """
    def foto(saldo, ofertas=()):
        return {"league": {"user": {"id": YO}}, "my_team": [],
                "market": {"status": {"balance": saldo, "maximumBid": 1}, "sales": [],
                           "offers": [{"id": oid, "status": "waiting", "amount": imp,
                                       "from": None, "requestedPlayers": [{"id": pid}]}
                                      for pid, oid, imp in ofertas]}}

    with tempfile.TemporaryDirectory() as d, _encendido("R1"), _Rutas(d) as r, _Reloj(MARTES):
        assert L.vuelta_de_ahora() == "R1"
        L.abrir_antes_de_escribir(foto(3_000_000, ((77, 500, 1_000_000),)), carpeta=d,
                                  calendario=CAL, ahora=MARTES)
        _escritor().accept_offer(offer_id=500, execute=True)
        assert L.caja_peor(L.leer(r.caja)) == 4_000_000
        L.abrir_desde_el_ciclo({"snapshot": foto(4_000_000)}, carpeta=d, calendario=CAL,
                               ahora=MARTES)
        caja = L.leer(r.caja)
        assert L.caja_peor(caja) == 4_000_000, L.el_desglose(caja)
        assert caja["foto"]["saldo"] == 3_000_000 and len(caja["reaperturas"]) == 1
        # Y una tercera vez, igual (las reaperturas se acumulan).
        L.abrir_desde_el_ciclo({"snapshot": foto(4_000_000)}, carpeta=d, calendario=CAL,
                               ahora=MARTES)
        assert L.caja_peor(L.leer(r.caja)) == 4_000_000
        assert len(L.leer(r.caja)["reaperturas"]) == 2
        assert not r.libro.exists()
    # La re-ejecucion: otra vuelta.
    with tempfile.TemporaryDirectory() as d, _Rutas(d) as r:
        with _encendido("R1"):
            L.abrir_antes_de_escribir(foto(3_000_000, ((77, 500, 1_000_000),)), carpeta=d,
                                      calendario=CAL, ahora=MARTES)
            _escritor().accept_offer(offer_id=500, execute=True)
        for intento, vuelta in ((None, "R1"), ("", "R1"), ("1", "R1"), ("2", "R1.2"),
                                (" 3 ", "R1.3")):
            with _encendido("R1", GITHUB_RUN_ATTEMPT=intento):
                assert L.vuelta_de_ahora() == vuelta, (intento, L.vuelta_de_ahora())
        with _encendido("R1", GITHUB_RUN_ATTEMPT="2"):
            L.abrir_desde_el_ciclo({"snapshot": foto(4_000_000)}, carpeta=d, calendario=CAL,
                                   ahora=MARTES)
            caja = L.leer(r.caja)
            assert caja["vuelta"] == "R1.2" and caja["apuntes"] == []
            assert L.caja_peor(caja) == 4_000_000 and caja["foto"]["saldo"] == 4_000_000
            # Lo del primer intento esta en el libro de las escrituras y no
            # cuenta (la foto nueva ya lo trae).
            assert caja["antes_de_abrir"] == []
        archivo = [json.loads(x) for x in r.libro.read_text(encoding="utf-8").splitlines()]
        assert [a["vuelta"] for a in archivo] == ["R1"] and archivo[0]["caja_peor"] == 4_000_000
    with _encendido(None, GITHUB_RUN_ATTEMPT="2"):
        assert L.vuelta_de_ahora() is None


# ============================================================
# 7. EL ORIGEN
# ============================================================

def _un_motor(cliente):
    return cliente.place_bid(player_id=3, amount=3, execute=True)


def test_el_origen():
    with tempfile.TemporaryDirectory() as d, _encendido("V1"), _Rutas(d) as r:
        _caja_en(d, vuelta="V1", ahora=None)
        cliente = _escritor()
        cliente.place_bid(player_id=1, amount=1, execute=True, origen="la_mejora_del_once")
        _un_motor(cliente)
        # Por la pasarela de la orden (la usan la mejora, el cierre, la ronda
        # y los chollos): el origen es quien la llama, no `ejecutar`.
        from src.actions.la_orden_del_gestor import ejecutar

        ejecutar([{"accion": "PUJAR", "player_id": 4, "importe": 4}], cliente)
        # Por un `*_executor`: tampoco es el origen.
        falso = types.ModuleType("src.actions.el_falso_executor")
        exec("def enviar(c):\n    return c.cancel_bid(offer_id=5, execute=True)\n",
             falso.__dict__)
        falso.enviar(cliente)
        explicita, motor, orden, ejecutor = r.filas()
    nombre = __spec__.name if __name__ == "__main__" and __spec__ else __name__
    assert explicita["origen"] == "la_mejora_del_once" and explicita["origen_explicito"]
    assert motor["origen"] == f"{nombre}._un_motor" and not motor["origen_explicito"]
    assert motor["cadena"][:2] == [f"{nombre}._un_motor", f"{nombre}.test_el_origen"]
    assert orden["cadena"][0] == "src.actions.la_orden_del_gestor.ejecutar"
    assert orden["origen"] == f"{nombre}.test_el_origen"
    assert ejecutor["cadena"][0] == "src.actions.el_falso_executor.enviar"
    assert ejecutor["origen"] == f"{nombre}.test_el_origen"
    # Todo pasarela: el primero.
    assert embudo._es_pasarela("src.actions.carril_executor.correr")
    assert not embudo._es_pasarela("src.actions.la_orden_del_gestor.correr")
    assert embudo.el_origen("  ")["origen_explicito"] is False


# ============================================================
# 8. EL ONCE, LA CANCELACION, EL COBRO Y EL ENSAYO
# ============================================================

def test_nunca_se_bloquea_el_once_ni_la_cancelacion():
    with tempfile.TemporaryDirectory() as d, _encendido("V1"), _Rutas(d) as r:
        _caja_en(d, vuelta="V1", ahora=None)
        cliente = _escritor()
        once = cliente.save_lineup(player_ids=list(range(100, 111)), formation="4-4-2",
                                   execute=True)
        quita = cliente.cancel_bid(offer_id=2252009567, execute=True)
        assert once["sent"] and quita["sent"] and len(cliente.client.session.escrituras) == 2
        f_once, f_quita = r.filas()
        assert f_once["nunca_se_bloquea"] == "ONCE" and "sombra" not in f_once
        assert f_once["jugadores"] == list(range(100, 111))
        assert f_quita["nunca_se_bloquea"] == "CANCELACION" and "sombra" not in f_quita
        # La cancelacion, con el jugador y el importe de la foto, libera.
        assert (f_quita["jugador"], f_quita["importe"]) == (TARREGA, 2_209_543)
        assert L.caja_peor(L.leer(r.caja)) == 5_908_249
        # Un once que no es de 11 (lo rechaza el escritor): se apunta sin
        # la marca, y el ValueError sale igual.
        try:
            cliente.save_lineup(player_ids=[1, 2], formation="4-4-2", execute=True)
            raise AssertionError("tenia que lanzar")
        except ValueError:
            pass
        corto = r.filas()[-1]
        assert corto["nunca_se_bloquea"] is None and corto["resultado"] == "EXCEPCION: ValueError"


def test_aceptar_una_oferta_y_publicar():
    with tempfile.TemporaryDirectory() as d, _encendido("V1"), _Rutas(d) as r:
        _caja_en(d, vuelta="V1", ahora=None)
        cliente = _escritor()
        cliente.accept_offer(offer_id=3002, execute=True)
        cliente.list_player_for_sale(player_id=CABRERA, price=5_000_000, execute=True)
        cobro, venta = r.filas()
        assert (cobro["jugador"], cobro["importe"], cobro["resultado"]) == (
            LORENZO, 1_531_000, "OK")
        assert L.caja_peor(L.leer(r.caja)) == 3_698_706 + 1_531_000
        # Publicar no mueve la caja: el importe es lo que se pide.
        assert (venta["jugador"], venta["importe"]) == (CABRERA, 5_000_000)
        assert "sombra" not in venta and "sombra" not in cobro


def test_en_ensayo_no_sale_nada_y_se_apunta():
    with tempfile.TemporaryDirectory() as d, _encendido("V1", BORDALAS_ENSAYO="1"), \
            _Rutas(d) as r:
        libro_antes = escritura.ESCRITURAS_DEL_ENSAYO
        escritura.ESCRITURAS_DEL_ENSAYO = str(Path(d) / "ensayo.jsonl")
        try:
            _caja_en(d, vuelta="V1", ahora=None)
            cliente = _escritor()
            _las_cinco(cliente)
        finally:
            escritura.ESCRITURAS_DEL_ENSAYO = libro_antes
        assert cliente.client.session.escrituras == []
        filas = r.filas()
        assert len(filas) == 5
        assert {f["resultado"] for f in filas} == {"NO_ENVIADA (ensayo)"}
        # La reserva de la puja se suelta: no salio.
        caja = L.leer(r.caja)
        assert L.caja_peor(caja) == 3_698_706
        assert L.el_resumen(caja)["reservas_sin_resultado"] == 0


def test_en_seco_y_bloqueadas():
    with tempfile.TemporaryDirectory() as d, _encendido("V1"), _Rutas(d) as r:
        _caja_en(d, vuelta="V1", ahora=None)
        _las_cinco(_escritor(), execute=False)
        assert r.filas() == []
        # Lo que frena el propio escritor se apunta como bloqueada.
        import src.actions.la_orden_del_gestor as orden

        antes = orden.protegidos
        orden.protegidos = lambda *a, **k: {CABRERA}
        try:
            frenada = _escritor().list_player_for_sale(player_id=CABRERA, price=1,
                                                      execute=True)
        finally:
            orden.protegidos = antes
        assert frenada["blocked"] == "PROTEGIDO_POR_LA_ORDEN_DEL_GESTOR"
        assert r.filas()[-1]["resultado"] == "BLOQUEADA: PROTEGIDO_POR_LA_ORDEN_DEL_GESTOR"


# ============================================================
# 9. NO ENSUCIA PRODUCCION
# ============================================================

def test_un_cliente_de_prueba_no_ensucia_produccion():
    """Con el interruptor puesto y las rutas de produccion, un cliente que
    no es el de Biwenger no apunta nada (las demas guardias de la verja
    corren con esto puesto en el `--con`)."""
    assert embudo.ESCRITURAS == embudo._ESCRITURAS_DE_PRODUCCION
    assert embudo.CAJA == embudo._CAJA_DE_PRODUCCION
    # Las rutas de produccion, de las constantes (no se lee su contenido:
    # solo se mira que nadie las toque).
    produccion = [RAIZ / embudo._ESCRITURAS_DE_PRODUCCION, RAIZ / embudo._CAJA_DE_PRODUCCION,
                  embudo._ESCRITURAS_DE_PRODUCCION, embudo._CAJA_DE_PRODUCCION]
    antes = [(p.exists(), p.stat().st_mtime if p.exists() else None) for p in produccion]
    with _encendido("V1"):
        cliente = _escritor()
        _las_cinco(cliente)
        assert len(cliente.client.session.escrituras) == 5
        assert embudo._antes(cliente, "place_bid", {"execute": True}, None) is None
    assert [(p.exists(), p.stat().st_mtime if p.exists() else None) for p in produccion] == antes
    # Solo una ruta llevada a otro sitio no basta.
    with tempfile.TemporaryDirectory() as d:
        viejo = embudo.ESCRITURAS
        embudo.ESCRITURAS = Path(d) / "e.jsonl"
        try:
            assert not embudo._redirigido()
        finally:
            embudo.ESCRITURAS = viejo


# ============================================================
# 10. NUNCA LANZA
# ============================================================

def test_nunca_lanza():
    for basura in (None, "x", 3, [], {"foto": "x"}, {"foto": {"saldo": "x"}},
                   {"foto": {"saldo": 1, "pujas_vivas": "x", "cobros_seguros": [None, 3]},
                    "apuntes": [None, "x", {"tipo": L.RESERVA, "importe": "x"}]}):
        L.caja_peor(basura)
        L.el_desglose(basura, "x")
        L.lo_que_bloquearia(basura, "x", "y", "z")
        L.el_resumen(basura)
        L.es_de_esta_vuelta(basura, "x", "y")
        L.cuadrar_con_la_bitacora(basura, basura)
        L.la_frase(basura)
        L.las_que_vienen(basura)
        L.caja_de_la_bitacora(basura)
    with tempfile.TemporaryDirectory() as d:
        # Una carpeta donde va el fichero: no se puede guardar, y no lanza.
        Path(d, "la_caja_de_la_vuelta.json").mkdir()
        assert L.abrir({"saldo": 1}, [], vuelta="V1", ruta=Path(d) / "la_caja_de_la_vuelta.json",
                       libro=Path(d) / "l.jsonl", escrituras=Path(d) / "e.jsonl") is None
        assert L.apuntar({"tipo": L.RESERVA}, ruta=Path(d) / "la_caja_de_la_vuelta.json") is None
        assert L.leer(Path(d) / "no_existe.json") is None
        assert L.las_escrituras(Path(d) / "no_existe.jsonl") == []
    # El embudo con la caja rota: la escritura sale igual.
    with tempfile.TemporaryDirectory() as d, _encendido("V1"), _Rutas(d) as r:
        r.caja.write_text("{no es json", encoding="utf-8")
        cliente = _escritor()
        res = cliente.place_bid(player_id=1, amount=1, execute=True)
        assert res["sent"] and res["success"]
        assert r.filas()[-1]["caja"] == "SIN_CAJA"
    # Y si el embudo entero fallara, tambien.
    with tempfile.TemporaryDirectory() as d, _encendido("V1"), _Rutas(d):
        antes = embudo._antes
        embudo._antes = None    # llamarlo lanza TypeError
        try:
            res = _escritor().place_bid(player_id=1, amount=1, execute=True)
        finally:
            embudo._antes = antes
        assert res["sent"] and res["success"]


# ============================================================
# 11. LOS LIBROS Y EL CUADRE
# ============================================================

def test_los_ficheros_nuevos_estan_clasificados():
    from src.estado.los_libros import NO_SON_LIBROS, rutas, sin_clasificar

    libros = (L.ESCRITURAS.as_posix(), L.LIBRO.as_posix())
    assert all(r in rutas() for r in libros), libros
    assert L.RUTA.as_posix() in {r for r, _ in NO_SON_LIBROS}
    sueltos = sin_clasificar(RAIZ)
    assert not any("caja" in r or "escrituras" in r for r in sueltos), sueltos
    gitignore = (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()
    for ruta in libros:
        assert f"!/{ruta}" in gitignore, ruta
    assert embudo.ESCRITURAS == L.ESCRITURAS and embudo.CAJA == L.RUTA
    assert L.VUELTA_VIEJA_MINUTOS == __import__(
        "src.actions.la_mejora_del_once", fromlist=["x"]).VUELTA_VIEJA_MINUTOS


def test_cuadrar_la_caja_solo_lee():
    sys.path.insert(0, str(RAIZ / "scripts"))
    try:
        import cuadrar_la_caja as cuadre
    finally:
        sys.path.remove(str(RAIZ / "scripts"))
    with tempfile.TemporaryDirectory() as d:
        bitacora = Path(d) / "bitacora.jsonl"
        bitacora.write_text("\n".join(json.dumps(f) for f in (
            {"at": "2026-12-02T18:11:07+00:00", "balance": 5398249, "committed": 0,
             "hours_to_reset": 11.8},
            {"at": "2026-12-04T19:10:00+00:00", "balance": 5908249, "committed": 2209543,
             "hours_to_reset": 10.8},
        )) + "\n", encoding="utf-8")
        log = Path(d) / "dl_46935707276"
        log.mkdir()
        (log / "0_Bordalas live controlled cycle.txt").write_text(
            "﻿2026-12-02T18:07:11.1234567Z arranca\n"
            "  NADA_QUE_HACER  caja de la jornada 1445626  minimo 0\n"
            "  Cupo: {'ventana': 0}  Caja: {'saldo': 5398249, 'pujas_vivas': 13419900, "
            "'cobros_esperados': 0, 'aceptado_en_esta_vuelta': 0, 'antes': -8021651, "
            "'despues': -8021651}\n", encoding="utf-8")
        cal = Path(d) / "cal.json"
        cal.write_text(json.dumps(CAL), encoding="utf-8")
        antes = sorted(p.name for p in Path(d).rglob("*"))
        dicho = io.StringIO()
        with contextlib.redirect_stdout(dicho):
            codigo = cuadre.main(["--bitacora", str(bitacora), "--logs", str(Path(d)),
                                  "--calendario", str(cal), "--libro", str(Path(d) / "no")])
        texto = dicho.getvalue()
        assert codigo == 0
        assert sorted(p.name for p in Path(d).rglob("*")) == antes
    assert "LA CAJA   -8.021.651" in texto, texto
    assert "mejora 1.445.626 (+9.467.277)" in texto and "rotacion -8.021.651 (=)" in texto
    assert "foto de antes de lo que escribio la vuelta" in texto
    assert "J15  PRINCIPAL  04/12 21:00  PLAZO" in texto, texto
    assert "LAS OCHO CAJAS DE HOY" in texto and texto.count("      cuenta:") == 8
    fuente = (RAIZ / "scripts" / "cuadrar_la_caja.py").read_text(encoding="utf-8")
    for escribe in ("write_text", "write_bytes", '"w"', '"a"', "os.replace", "requests"):
        assert escribe not in fuente, escribe


TESTS = [
    test_nacen_apagados_y_con_frase,
    test_apagado_v10_no_abre_nada,
    test_apagado_el_escritor_es_el_de_siempre,
    test_las_firmas_no_cambian,
    test_los_decoradores_del_escritor,
    test_los_plazos_de_las_rondas,
    test_las_rondas_son_las_de_los_otros_relojes,
    test_el_proximo_plazo_salta_el_suelto,
    test_calendario_basura,
    test_la_foto,
    test_caja_peor_la_formula,
    test_la_puja_sustituye_por_jugador,
    test_cuadra_con_la_bitacora,
    test_dos_procesos_reservando_a_la_vez,
    test_dos_procesos_por_el_embudo,
    test_la_puja_que_rompe_el_plazo,
    test_v10_cae_a_mitad_de_vuelta,
    test_v10_cae_antes_de_abrir,
    test_v10_abre_la_caja,
    test_run_cycle_abre_la_caja_antes_de_escribir,
    test_run_cycle_de_verdad_abre_antes_del_motor_viejo,
    test_reabrir_la_misma_vuelta_no_cuenta_dos_veces,
    test_reabrir_sin_apuntes_pone_la_foto_nueva,
    test_el_origen,
    test_nunca_se_bloquea_el_once_ni_la_cancelacion,
    test_aceptar_una_oferta_y_publicar,
    test_en_ensayo_no_sale_nada_y_se_apunta,
    test_en_seco_y_bloqueadas,
    test_un_cliente_de_prueba_no_ensucia_produccion,
    test_nunca_lanza,
    test_los_ficheros_nuevos_estan_clasificados,
    test_cuadrar_la_caja_solo_lee,
]


def main() -> int:
    fallos = 0
    for test in TESTS:
        try:
            test()
            print(f"OK   {test.__name__}")
        except Exception as error:                  # noqa: BLE001
            fallos += 1
            import traceback

            print(f"FALLA {test.__name__}: {type(error).__name__}: {error}")
            traceback.print_exc()
    print("=" * 60)
    print(f"{len(TESTS) - fallos}/{len(TESTS)} en verde")
    return 1 if fallos else 0


if __name__ == "__main__":
    raise SystemExit(main())
