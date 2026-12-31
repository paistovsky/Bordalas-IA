"""
UN SOLO LOGIN (31/12/2026, V8). Guardias de `BORDALAS_UN_SOLO_LOGIN`
(src/biwenger/un_solo_login.py, que nace APAGADO).

POR QUE

    El 30/12 Biwenger cerro la puerta a Pepe 21 horas (403 «Not allowed»
    al login). Cada `BiwengerWriteClient()` creaba su propio cliente y
    hacia su login y dos GET /account, mientras los colectores ya
    compartian `cliente_del_ciclo()`. Menos logins al dia, menos riesgo de
    que nos cierren la puerta. Y si Biwenger dice basta (403 o 429), que
    Pepe deje de llamarle en lo que queda de este proceso.

LO QUE SE CUENTA (antes y despues)

    Una vuelta de mentira como las de produccion, contra un Biwenger de
    mentira: un colector (`cliente_del_ciclo` y GET /market), dos
    escritores (una puja y una cancelacion) y otra lectura. Apagado: 3
    logins y 5 GET /account (el colector, 1 y 1; cada escritor, 1 login y 2
    GET /account), como en los registros de produccion (la vuelta de la
    ronda de la mañana del 29/12: 3 logins y 5 GET /account). Encendido: 1
    login y 1 GET /account. De 12 peticiones a 6.

LO QUE SE FIJA

    1. Un lector (el modulo, al llamarse), su frase en el tablon, la verja
       y fuera del YAML.
    2. APAGADO ES LA BASE: la huella de la bateria (16 escenarios con 403,
       429 y 401 en el login, la cuenta, las lecturas y las escrituras) es
       la medida con este mismo codigo de prueba sobre la base de la V8
       (3fc9ab97, `git archive`): mismas peticiones, cabeceras, cuerpos,
       resultados, excepciones, esperas y salida. Y la sesion apagada no
       lleva ninguna capa nueva (tampoco una sesion de mentira que conteste
       a cualquier atributo), y la vista previa es la de siempre.
    3. Encendido: 1 login para los escritores y los colectores, el mismo
       cliente, la version de la cuenta en X-Version, la liga ya elegida.
    4. Un 403 frena (al login, a una lectura, a una escritura): la misma
       excepcion de siempre a quien llamo, una sola linea «Biwenger frena:
       HTTP 403 ...» sin credenciales, y nada mas sale a la red.
    5. Un 429 NO frena a la primera (V8.1, revision final del 31/12): una
       espera corta (`Retry-After` con tope de 5 s; sin el, 1 s) y la
       misma peticion otra vez; si vuelve el 429, frena como
       `LimiteDePeticiones`, y los dos quedan anotados como limitadas. La
       orden que sustituye una puja no se queda sin ella por un 429
       pasajero, no cancela la vieja con el freno puesto y, si la vieja ya
       no esta, lo dice en la hecha (`sin_puja`). Con la orden a managers
       (B) encendida, el 429 en la oferta y el 403 en la retirada pasan por
       `ejecutar` y el libro como deben. Y el panel
       (`build_dashboard_state`) termina con el freno puesto.
       V8.2 (revision de la V8.1): si el freno se pone durante la espera
       del 429, la peticion no se repite. En la reposicion de la orden, un
       403 a la nueva (que no lanza) tambien da `sin_puja`, y si cancelar
       la vieja no tiene exito, `la_vieja_sigue` y nunca `sin_puja`. El
       panel solo aparta el freno del 429: con el 429 dos veces en el
       tablon termina sin escribir libros con datos rotos (el marcador
       sigue con nuestro id y la inteligencia de rivales con sus managers;
       sin id en la foto, no se anota); con un 403, se cae.
       V8.3 (revision de la V8.2): cualquier 403 para el panel: con un 403
       en el saldo fresco (GET /market, dentro de un `try`), el paso entero
       (`build_dashboard.main`) escribe el status con la nota y sale con 1;
       con el 429 dos veces en el tablon y sin inteligencia buena guardada,
       sale 0, no la guarda y su bloque del status va marcado
       (`del_freno`). En la reposicion, un DELETE con 404 es que la vieja
       ya no estaba (con el freno, `sin_puja`; sin el, nada), y sin freno un
       rechazo tras cancelar no deja nota. En el tablon del freno, la cache
       de managers caducada no se usa.
    6. Un 401 entra otra vez una sola vez; la lectura se repite, la
       escritura no.
    7. El ensayo sigue sin escribir y el modo seguro sigue frenando.
    8. «Logins en esta vuelta: N» al final de la vuelta de V10.
    9. El freno del 403 que llega a `main()` de V10 sale 1 (a proposito),
       sin traceback, con el recuento publicado y lo que la cesta dejo; el
       del 429, 0, como siempre.

Sin red y sin credenciales de verdad: `requests.Session.request` es de
mentira mientras dura cada vuelta, y las esperas del 429 no esperan. El
libro de las ofertas a managers y el panel, en carpetas temporales.
"""

from __future__ import annotations

import ast
import contextlib
import hashlib
import inspect
import io
import json
import os
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).parents[2]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import requests                                          # noqa: E402

import src.biwenger.client as C                           # noqa: E402
import src.biwenger.peticiones as P                       # noqa: E402
import src.biwenger.write_client as W                     # noqa: E402

try:
    import src.biwenger.un_solo_login as M                # noqa: E402
except ImportError:          # la base de la V8, para medir su huella
    M = None


ENV = "BORDALAS_UN_SOLO_LOGIN"
ESTE = "src.analysis.test_un_solo_login_v1"

USUARIO = "nadie@ejemplo.invalid"
CLAVE = "clave de  mentira"
LIGA = 2165477
YO = 14175949
VERSION = 731

LIMPIO = {"BIWENGER_USERNAME": USUARIO, "BIWENGER_PASSWORD": CLAVE,
          "BIWENGER_LEAGUE_ID": str(LIGA)}


class _Entorno:
    """EL ENTORNO NO DECIDE ESTA GUARDIA: dentro, ningun otro `BORDALAS_*`
    ni `GITHUB_RUN_ID` (la verja corre con los de produccion), las
    credenciales de mentira y lo que se pida. Al salir, todo como estaba."""

    def __init__(self, **valores):
        self.valores = {**LIMPIO, **valores}

    def __enter__(self):
        fuera = [k for k in os.environ
                 if k.startswith("BORDALAS_") or k == "GITHUB_RUN_ID"]
        self.antes = {k: os.environ.get(k) for k in set(fuera) | set(self.valores)}
        for k in fuera:
            os.environ.pop(k, None)
        for k, v in self.valores.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        return self

    def __exit__(self, *_):
        for k in set(self.valores) | set(self.antes):
            os.environ.pop(k, None)
        for k, v in self.antes.items():
            if v is not None:
                os.environ[k] = v


# ------------------------------------------------------------------
# EL BIWENGER DE MENTIRA
# ------------------------------------------------------------------

def _json(datos) -> bytes:
    return json.dumps(datos).encode("utf-8")


NO_DEJA = (403, "Forbidden", {"status": 403, "message": "Not allowed"})
DEMASIADAS = (429, "Too Many Requests", {"status": 429, "message": "Too many requests"})
CADUCADO = (401, "Unauthorized", {"status": 401, "message": "Unauthorized"})

POR_DEFECTO = {
    "POST /auth/login": (200, "OK", {"token": "token-de-mentira"}),
    "GET /account": (200, "OK", {"status": 200, "data": {
        "version": VERSION,
        "leagues": [{"id": LIGA, "name": "El Chiringuito", "user": {"id": YO}}]}}),
    "GET /market": (200, "OK", {"status": 200, "data": {"sales": [], "offers": []}}),
    "POST /offers/": (200, "OK", {"status": 200, "data": {"id": 1}}),
    "DELETE /offers/222": (200, "OK", {"status": 200, "data": None}),
}

CABECERAS = ("User-Agent", "Authorization", "X-Version", "X-League", "X-User")


class _Biwenger:
    """Contesta por ruta (`METODO /ruta`). `guion`: {ruta: [respuestas]};
    se van gastando y la ultima se repite. Lo que no esta en el guion, lo
    de `POR_DEFECTO`; lo que no esta en ninguno, 404. Apunta cada peticion
    con las cabeceras que se mandarian (las de la sesion y las suyas). Una
    respuesta es `(codigo, razon, cuerpo)` o, con cabeceras de respuesta
    (`Retry-After`), `(codigo, razon, cuerpo, cabeceras)`."""

    def __init__(self, guion=None):
        self.guion = {k: list(v) for k, v in (guion or {}).items()}
        self.llamadas = []
        self.esperas = []

    def _toca(self, clave):
        cola = self.guion.get(clave)
        if cola:
            return cola.pop(0) if len(cola) > 1 else cola[0]
        return POR_DEFECTO.get(clave, (404, "Not Found", {}))

    @contextlib.contextmanager
    def puesto(self):
        biwenger = self
        viejo, viejo_sleep = requests.Session.request, P.time.sleep

        def falso(sesion, method, url, **kw):
            ruta = str(url).split("?", 1)[0].split("/api/v2", 1)[-1]
            clave = f"{str(method).upper()} {ruta}"
            mandadas = {**dict(sesion.headers), **dict(kw.get("headers") or {})}
            biwenger.llamadas.append([clave, {k: mandadas.get(k) for k in CABECERAS},
                                      kw.get("json"), kw.get("params")])
            codigo, razon, cuerpo, *cabeceras = biwenger._toca(clave)
            r = requests.models.Response()
            if cabeceras:
                r.headers.update(cabeceras[0])
            r.status_code = codigo
            r.reason = razon
            r._content = _json(cuerpo)
            r.url = url
            r.encoding = "utf-8"
            return r

        try:
            requests.Session.request = falso
            P.time.sleep = lambda s: biwenger.esperas.append(s)
            yield self
        finally:
            requests.Session.request, P.time.sleep = viejo, viejo_sleep

    def cuantas(self, clave) -> int:
        return sum(1 for ll in self.llamadas if ll[0] == clave)


def _limpio(valor):
    """Para la huella: nada con direcciones de memoria."""
    if isinstance(valor, C.BiwengerClient):
        return {"cliente": [valor.token, valor.league_id, valor.user_id]}
    if isinstance(valor, W.BiwengerWriteClient):
        return {"escritor": [valor.version, valor.league_id, valor.user_id,
                             valor.client.token]}
    return json.loads(json.dumps(valor, default=str))


def la_vuelta(guion=None) -> dict:
    """Una vuelta de mentira como las de produccion: el colector
    (`cliente_del_ciclo` y el mercado), dos escritores (una puja y una
    cancelacion) y otra lectura. Devuelve las peticiones, lo que hizo cada
    paso (o que excepcion lanzo), las esperas del 429 y lo que se dijo."""

    biwenger = _Biwenger(guion)
    pasos = []
    salida = io.StringIO()
    viejo_contador = P.CONTADOR
    hechos = {}

    def paso(nombre, hacer):
        try:
            hecho = hacer()
            pasos.append([nombre, "ok", _limpio(hecho)])
            hechos[nombre] = hecho
        except BaseException as error:              # noqa: BLE001
            pasos.append([nombre, type(error).__name__, str(error)])

    try:
        P.CONTADOR = P.Contador()
        if M is not None:
            M.reiniciar()
        C.reset_cliente_del_ciclo()
        with biwenger.puesto(), contextlib.redirect_stdout(salida):
            paso("colector", C.cliente_del_ciclo)
            paso("mercado", lambda: C.cliente_del_ciclo().get_market())
            paso("escritor_1", W.BiwengerWriteClient)
            if "escritor_1" in hechos:
                paso("puja", lambda: hechos["escritor_1"].place_bid(
                    player_id=111, amount=1_000_000, seller_user_id=None, execute=True))
            paso("escritor_2", W.BiwengerWriteClient)
            if "escritor_2" in hechos:
                paso("cancela", lambda: hechos["escritor_2"].cancel_bid(
                    offer_id=222, execute=True))
            paso("mercado_otra_vez", lambda: C.cliente_del_ciclo().get_market())
        contadas = P.CONTADOR.total()
        # El resumen que publica la vuelta (`_publicar_peticiones`). Con
        # «_» delante: no entra en la huella (que se midio sin el).
        resumen = P.CONTADOR.resumen()
    finally:
        P.CONTADOR = viejo_contador
        C.reset_cliente_del_ciclo()

    return {"llamadas": biwenger.llamadas, "pasos": pasos,
            "esperas": biwenger.esperas, "salida": salida.getvalue(),
            "contadas": contadas, "_biwenger": biwenger, "_hechos": hechos,
            "_resumen": resumen}


ESCENARIOS = {
    "todo_bien": {},
    "login_403": {"POST /auth/login": [NO_DEJA]},
    "login_429_siempre": {"POST /auth/login": [DEMASIADAS]},
    "login_429_una_vez": {"POST /auth/login": [DEMASIADAS, POR_DEFECTO["POST /auth/login"]]},
    "login_401": {"POST /auth/login": [CADUCADO]},
    "segundo_login_403": {"POST /auth/login": [POR_DEFECTO["POST /auth/login"], NO_DEJA]},
    "cuenta_403": {"GET /account": [NO_DEJA]},
    "cuenta_sin_version": {"GET /account": [(200, "OK", {"status": 200, "data": {
        "leagues": [{"id": LIGA, "name": "El Chiringuito", "user": {"id": YO}}]}})]},
    "mercado_401_una_vez": {"GET /market": [CADUCADO, POR_DEFECTO["GET /market"]]},
    "mercado_401_siempre": {"GET /market": [CADUCADO]},
    "mercado_403": {"GET /market": [NO_DEJA]},
    "mercado_429_siempre": {"GET /market": [DEMASIADAS]},
    "mercado_429_una_vez": {"GET /market": [DEMASIADAS, POR_DEFECTO["GET /market"]]},
    "puja_401": {"POST /offers/": [CADUCADO, POR_DEFECTO["POST /offers/"]]},
    "puja_403": {"POST /offers/": [NO_DEJA]},
    "mensaje_con_la_clave": {"POST /auth/login": [(403, "Forbidden", {
        "status": 403, "message": f"No: {USUARIO} con «{CLAVE}» no entra"})]},
}


def la_huella(valor=None) -> str:
    """sha256 de toda la bateria con el interruptor a `valor`."""
    h = hashlib.sha256()
    with _Entorno(**{ENV: valor}):
        for nombre in sorted(ESCENARIOS):
            hecho = la_vuelta(ESCENARIOS[nombre])
            fila = {k: v for k, v in hecho.items() if not k.startswith("_")}
            h.update(nombre.encode("utf-8"))
            h.update(json.dumps(fila, sort_keys=True, default=str).encode("utf-8"))
    return h.hexdigest()[:16]


# La huella de la base de la V8 (3fc9ab97), medida el 31/12/2026 con esta
# misma bateria sobre `git archive 3fc9ab97` (requests 2.34.2, Python 3.13):
#
#     python -c "from src.analysis.test_un_solo_login_v1 import la_huella; print(la_huella())"
#
# Si cambia la bateria, se vuelve a medir sobre la base, no sobre este arbol.
HUELLA_DE_LA_BASE = "852e9942541dcf6b"


# ------------------------------------------------------------------
# 1. UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_un_lector_su_frase_y_la_verja():
    assert M.ENV == ENV
    with _Entorno(**{ENV: None}):
        assert M.activo() is False
    for v in ("", "0", "no", "false", "off", "2", "apagado"):
        with _Entorno(**{ENV: v}):
            assert M.activo() is False and M.lo_usa_el_escritor() is False, v
    for v in ("1", "true", "si", "sí", "yes", "on", " TRUE ", "Si", "ON"):
        with _Entorno(**{ENV: v}):
            assert M.activo() is True and M.lo_usa_el_escritor() is True, v
    from src.telemetry.el_tablon import QUE_HACE
    frase = QUE_HACE.get(ENV) or ""
    assert len(frase) > 40, frase
    assert "403" in frase and "429" in frase and "401" in frase, frase
    assert "Logins en esta vuelta" in frase and "Biwenger frena" in frase, frase
    assert "ensayo" in frase and "modo seguro" in frase, frase
    # Un solo lector, el modulo, y al llamarse (apagarlo en una prueba sirve).
    from scripts.los_interruptores import es_guardia, ficheros, lectores, literales
    ruta = RAIZ / "src" / "biwenger" / "un_solo_login.py"
    assert ENV in literales(ruta), "no entra en el inventario"
    leen = sorted(
        (f.relative_to(RAIZ).as_posix(), lectores(f)[ENV]) for f in ficheros()
        if not es_guardia(f) and ENV in f.read_text(encoding="utf-8", errors="ignore")
        and ENV in lectores(f))
    assert leen == [("src/biwenger/un_solo_login.py", "AL_LLAMARSE")], leen
    for otro in ("client.py", "write_client.py"):
        assert ENV not in lectores(RAIZ / "src" / "biwenger" / otro), otro
    assert ENV not in lectores(RAIZ / "src" / "v10_full_autonomous_live.py")
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert f'"{ESTE}"' in verja
    # El patron de la casa, letra a letra.
    fuente = inspect.getsource(M.activo)
    assert 'str(os.environ.get(ENV, "")).strip().lower() in {' in fuente, fuente
    assert '"1", "true", "yes", "si", "sí", "on"}' in fuente, fuente
    nota = inspect.getsource(M)
    assert "AL ENCENDERLO" in nota and "test_encendido_va_en_el_yaml" in nota
    assert "--paso-0" in nota
    # Y el mapa de los escritores lo cuenta.
    mapa = (RAIZ / "docs" / "LOS-ESCRITORES.md").read_text(encoding="utf-8")
    assert ENV.replace("BORDALAS_", "") in mapa


def test_nace_apagado_no_va_en_el_yaml():
    """NACE APAGADO: ni la linea del env ni un comentario lo nombran. Al
    encenderlo, esta prueba se da la vuelta (ver «AL ENCENDERLO» del
    modulo)."""
    yaml = (RAIZ / ".github" / "workflows" / "bordalas-live.yml").read_text(encoding="utf-8")
    assert ENV not in yaml
    assert "UN_SOLO_LOGIN" not in yaml


# ------------------------------------------------------------------
# 2. APAGADO ES LA BASE
# ------------------------------------------------------------------

def test_apagado_es_la_base():
    # Sin el y con "0": la huella de toda la bateria es la de la base.
    for v in (None, "0"):
        assert la_huella(v) == HUELLA_DE_LA_BASE, (v, la_huella(v))


def test_apagado_los_logins_de_siempre():
    """ANTES: cada escritor entra por su cuenta (1 login y 2 GET /account).
    Y la sesion no lleva ninguna capa nueva."""
    with _Entorno(**{ENV: None}):
        hecho = la_vuelta()
        b = hecho["_biwenger"]
        assert b.cuantas("POST /auth/login") == 3, b.llamadas
        assert b.cuantas("GET /account") == 5, b.llamadas
        assert [p[1] for p in hecho["pasos"]] == ["ok"] * 7, hecho["pasos"]
        assert "Logins en esta vuelta" not in hecho["salida"]
        assert "Biwenger frena" not in hecho["salida"]
        e1, e2 = hecho["_hechos"]["escritor_1"], hecho["_hechos"]["escritor_2"]
        assert e1.client is not e2.client
        c = C.BiwengerClient()
        for metodo in ("get", "post", "put", "delete"):
            assert getattr(c.session, metodo).__qualname__ == "_con_reintento.<locals>.llamada"
        assert not getattr(c.session, "_bordalas_un_solo_login", False)
        # La vista previa, la de siempre (sin el User-Agent).
        assert list(e1.get_headers_preview()) == [
            "Content-Type", "Accept", "X-Lang", "X-Version", "X-League", "X-User",
            "Authorization"]
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            M.decir_los_logins()
        assert salida.getvalue() == ""


def test_apagado_una_sesion_de_mentira_no_se_toca():
    """UNA SESION QUE CONTESTA A TODO (arreglo de la revision del 31/12).
    Con `requests.Session` cambiado por un `MagicMock` (lo hacen los
    arneses de prueba), cualquier atributo existe y es verdadero: la marca
    de la capa de abajo tambien. Apagado, la capa de arriba no se pone
    (get/post/put/delete siguen siendo los del mock, como en la base) ni
    con un freno olvidado en el proceso. Encendido, las dos capas, con la
    marca de verdad en la sesion."""
    from unittest import mock

    with _Entorno(**{ENV: None}), mock.patch.object(requests, "Session", mock.MagicMock):
        M._LA_VUELTA["freno"] = {"codigo": 403, "donde": "x", "mensaje": "y"}
        try:
            c = C.BiwengerClient()
            for metodo in ("get", "post", "put", "delete"):
                assert isinstance(getattr(c.session, metodo), mock.MagicMock), metodo
            assert "_bordalas_un_solo_login" not in vars(c.session)
            # Lo de siempre: el mock contesta lo que se le pida.
            c.session.get.return_value = "lo que diga el mock"
            assert c.session.get("x") == "lo que diga el mock"
            c.session.get.assert_called_with("x")
        finally:
            M.reiniciar()
    with _Entorno(**{ENV: "1"}), mock.patch.object(requests, "Session", mock.MagicMock):
        c = C.BiwengerClient()
        assert vars(c.session).get("_bordalas_un_solo_login") is True
        assert c.session.get.__qualname__ == "_si_frena_no_sale.<locals>.llamada"
    # Una marca que no es `True` (lo que da un mock) no cuenta.
    with _Entorno(**{ENV: "1"}):
        class _Sesion:
            _bordalas_un_solo_login = mock.MagicMock()

            def get(self, *a, **k):
                return "sin capa"

        suelto = object.__new__(C.BiwengerClient)
        suelto.session = _Sesion()
        M.por_encima(suelto)
        assert suelto.session.get("x") == "sin capa"
        assert "get" not in vars(suelto.session)


# ------------------------------------------------------------------
# 3. ENCENDIDO: UN LOGIN PARA TODOS
# ------------------------------------------------------------------

def test_encendido_un_login_para_escritores_y_colectores():
    """DESPUES: 1 login y 1 GET /account para el colector, dos escritores y
    dos lecturas; el mismo cliente, la version de la cuenta en X-Version y
    la liga ya elegida."""
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta()
        b = hecho["_biwenger"]
        assert b.cuantas("POST /auth/login") == 1, b.llamadas
        assert b.cuantas("GET /account") == 1, b.llamadas
        assert [ll[0] for ll in b.llamadas] == [
            "POST /auth/login", "GET /account", "GET /market", "POST /offers/",
            "DELETE /offers/222", "GET /market"], b.llamadas
        assert [p[1] for p in hecho["pasos"]] == ["ok"] * 7, hecho["pasos"]
        assert M.logins() == 1
        e1, e2 = hecho["_hechos"]["escritor_1"], hecho["_hechos"]["escritor_2"]
        assert e1.client is e2.client is hecho["_hechos"]["colector"]
        assert (e1.version, e1.league_id, e1.user_id) == (VERSION, LIGA, YO)
        assert e1.league["name"] == "El Chiringuito"
        # La puja y la lectura de despues llevan la version y el nombre.
        puja = b.llamadas[3]
        assert puja[1] == {"User-Agent": C.NOMBRE_DE_PEPE,
                           "Authorization": "Bearer token-de-mentira",
                           "X-Version": str(VERSION), "X-League": str(LIGA),
                           "X-User": str(YO)}, puja
        assert puja[2] == {"to": None, "type": "purchase", "amount": 1_000_000,
                           "requestedPlayers": [111]}, puja
        resultado = hecho["_hechos"]["puja"]
        assert resultado["sent"] is True and resultado["success"] is True, resultado
        # Las mismas peticiones contadas que salieron: ni una de mas.
        assert hecho["contadas"] == len(b.llamadas), (hecho["contadas"], b.llamadas)
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            M.decir_los_logins()
        assert salida.getvalue() == "Logins en esta vuelta: 1\n", salida.getvalue()


def test_encendido_la_vista_previa_dice_el_nombre():
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta()
        e1 = hecho["_hechos"]["escritor_1"]
        vista = e1.get_headers_preview()
        assert list(vista) == ["Content-Type", "Accept", "X-Lang", "User-Agent",
                               "X-Version", "X-League", "X-User", "Authorization"], vista
        assert vista["User-Agent"] == C.NOMBRE_DE_PEPE == "Pepe/1.0"
        assert vista["Authorization"] == "*** OCULTO ***"
        assert hecho["_hechos"]["puja"]["headers"]["User-Agent"] == C.NOMBRE_DE_PEPE
        # Un escritor sin cliente (los de las pruebas): el nombre de Pepe.
        suelto = object.__new__(W.BiwengerWriteClient)
        suelto.version, suelto.league_id, suelto.user_id = 1, 2, 3
        assert suelto.get_headers_preview()["User-Agent"] == C.NOMBRE_DE_PEPE


def test_encendido_reset_no_suelta_el_freno_ni_la_cuenta():
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta()            # 1 login; `la_vuelta` resetea al salir
        assert M.logins() == 1
        b = _Biwenger()
        with b.puesto(), contextlib.redirect_stdout(io.StringIO()):
            C.cliente_del_ciclo()      # cliente nuevo: otro login
            assert M.logins() == 2 and b.cuantas("POST /auth/login") == 1
        C.reset_cliente_del_ciclo()
        # Con el freno puesto, reset no lo quita.
        hecho = la_vuelta(ESCENARIOS["login_403"])
        assert M.el_freno()["codigo"] == 403
        C.reset_cliente_del_ciclo()
        b = _Biwenger()
        with b.puesto(), contextlib.redirect_stdout(io.StringIO()):
            try:
                C.cliente_del_ciclo()
                raise AssertionError("tenia que frenar")
            except M.BiwengerFrena:
                pass
        assert b.llamadas == [], b.llamadas
        assert hecho["pasos"][0][1] == "HTTPError"
    M.reiniciar()


# ------------------------------------------------------------------
# 4. UN 403 FRENA
# ------------------------------------------------------------------

LA_LINEA_DEL_LOGIN = ("Biwenger frena: HTTP 403 «Not allowed» en POST /auth/login. "
                      "Pepe no le vuelve a llamar en lo que queda de este proceso.")


def test_un_403_al_login_frena():
    with _Entorno(**{ENV: None}):
        apagado = la_vuelta(ESCENARIOS["login_403"])
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["login_403"])
    # Apagado se intenta entrar cinco veces (cada paso, la suya).
    assert apagado["_biwenger"].cuantas("POST /auth/login") == 5
    b = hecho["_biwenger"]
    assert [ll[0] for ll in b.llamadas] == ["POST /auth/login"], b.llamadas
    # A quien llamo, la misma excepcion que sin esto.
    assert hecho["pasos"][0] == apagado["pasos"][0], (hecho["pasos"][0], apagado["pasos"][0])
    assert hecho["pasos"][0][1] == "HTTPError"
    # Lo demas, el freno, sin salir a la red.
    assert [p[1] for p in hecho["pasos"][1:]] == ["BiwengerFrena"] * 4, hecho["pasos"]
    assert "HTTP 403 en POST /auth/login" in hecho["pasos"][1][2]
    lineas = hecho["salida"].splitlines()
    assert lineas.count(LA_LINEA_DEL_LOGIN) == 1, lineas
    assert sum(1 for x in lineas if x.startswith("Biwenger frena")) == 1, lineas
    # La de «no deja entrar» de siempre, una vez (solo hubo un login).
    assert lineas.count("Biwenger no deja entrar: HTTP 403 «Not allowed»") == 1, lineas
    assert hecho["contadas"] == 1
    assert M.logins() == 1


def test_un_403_en_una_lectura_frena():
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["mercado_403"])
    b = hecho["_biwenger"]
    assert [ll[0] for ll in b.llamadas] == [
        "POST /auth/login", "GET /account", "GET /market"], b.llamadas
    assert [p[1] for p in hecho["pasos"]] == [
        "ok", "HTTPError", "BiwengerFrena", "BiwengerFrena", "BiwengerFrena"], hecho["pasos"]
    assert ("Biwenger frena: HTTP 403 «Not allowed» en GET /market. Pepe no le vuelve "
            "a llamar en lo que queda de este proceso.") in hecho["salida"].splitlines()


def test_un_403_en_una_escritura_frena():
    """La puja devuelve su resultado de siempre (no hecha, HTTP 403); la
    cancelacion y la lectura de despues ya no salen."""
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["puja_403"])
    b = hecho["_biwenger"]
    assert [ll[0] for ll in b.llamadas] == [
        "POST /auth/login", "GET /account", "GET /market", "POST /offers/"], b.llamadas
    puja = hecho["_hechos"]["puja"]
    assert puja["sent"] is True and puja["success"] is False, puja
    assert puja["http_status"] == 403, puja
    assert [p[0] for p in hecho["pasos"] if p[1] == "BiwengerFrena"] == [
        "escritor_2", "mercado_otra_vez"], hecho["pasos"]


def test_la_linea_del_freno_no_lleva_credenciales():
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["mensaje_con_la_clave"])
    salida = hecho["salida"]
    assert "Biwenger frena: HTTP 403 «No: *** con «***» no entra»" in salida, salida
    for secreto in (USUARIO, CLAVE, "token-de-mentira", "ejemplo.invalid"):
        assert secreto not in salida, (secreto, salida)
        for paso in hecho["pasos"]:
            assert secreto not in str(paso[2]), (secreto, paso)


def test_con_el_panel_si_cae_la_vuelta_la_caida_se_apunta():
    """Con el panel de la V7 encendido y en la vuelta de verdad: el 403 del
    login se apunta igual (paso, codigo y mensaje), pero con un solo intento
    en la vuelta (apagado, cinco: cada paso vuelve a entrar). Un 429 no es
    una vuelta caida: no se apunta."""
    from src.telemetry import el_panel_si_cae_la_vuelta as V7

    def libro(valor, escenario):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "la_vuelta_caida.json"
            viejo_libro, viejo_es = V7.LA_VUELTA_CAIDA, V7.ES_LA_VUELTA
            try:
                V7.LA_VUELTA_CAIDA, V7.ES_LA_VUELTA = ruta, True
                with _Entorno(**{ENV: valor, V7.ENV: "1",
                                 "GITHUB_RUN_ID": "52600000001",
                                 "GITHUB_RUN_ATTEMPT": "1"}):
                    la_vuelta(ESCENARIOS[escenario])
            finally:
                V7.LA_VUELTA_CAIDA, V7.ES_LA_VUELTA = viejo_libro, viejo_es
            return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None

    apagado, encendido = libro(None, "login_403"), libro("1", "login_403")
    for fila in (apagado, encendido):
        assert (fila["estado"], fila["paso"], fila["codigo"], fila["mensaje"]) == (
            "caida", "login", 403, "Not allowed"), fila
    assert apagado["intentos_en_la_vuelta"] == 5, apagado
    assert encendido["intentos_en_la_vuelta"] == 1, encendido
    assert libro("1", "login_429_siempre") is None
    # Y con el 403 en la cuenta (login bueno): paso «cuenta», un intento.
    apagado, encendido = libro(None, "cuenta_403"), libro("1", "cuenta_403")
    for fila in (apagado, encendido):
        assert (fila["estado"], fila["paso"], fila["codigo"], fila["mensaje"]) == (
            "caida", "cuenta", 403, "Not allowed"), fila
    assert apagado["intentos_en_la_vuelta"] == 5, apagado
    assert encendido["intentos_en_la_vuelta"] == 1, encendido


# ------------------------------------------------------------------
# 5. UN 429 NO FRENA A LA PRIMERA (V8.1): UNA ESPERA Y OTRA VEZ
# ------------------------------------------------------------------

LA_LINEA_DEL_429 = ("Biwenger frena: HTTP 429 «Too many requests» en GET /market. Pepe no "
                    "le vuelve a llamar en lo que queda de este proceso.")


def test_un_429_espera_una_vez_y_al_segundo_frena():
    """Un 429 que no cede: una espera de 1 s, la misma lectura otra vez y,
    con el segundo 429, el freno (sin los cuatro reintentos de la base)."""
    with _Entorno(**{ENV: None}):
        apagado = la_vuelta(ESCENARIOS["mercado_429_siempre"])
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["mercado_429_siempre"])
    # Apagado: cuatro reintentos con espera creciente, en cada lectura.
    assert apagado["esperas"][:4] == [1.0, 2.0, 4.0, 8.0], apagado["esperas"]
    b = hecho["_biwenger"]
    assert [ll[0] for ll in b.llamadas] == [
        "POST /auth/login", "GET /account", "GET /market", "GET /market"], b.llamadas
    assert hecho["esperas"] == [1.0], hecho["esperas"]
    assert [p[1] for p in hecho["pasos"]] == ["ok"] + ["BiwengerFrenaPorElLimite"] * 4, \
        hecho["pasos"]
    assert issubclass(M.BiwengerFrenaPorElLimite, P.LimiteDePeticiones)
    assert issubclass(M.BiwengerFrenaPorElLimite, M.BiwengerFrena)
    assert LA_LINEA_DEL_429 in hecho["salida"].splitlines(), hecho["salida"]
    assert sum(1 for x in hecho["salida"].splitlines() if x.startswith("Biwenger frena")) == 1
    # Los dos 429 en el recuento de la vuelta («Limitadas por Biwenger: 2»
    # y el `rate_limited` del registro), con el segundo de espera; la
    # lectura repetida tambien cuenta. Apagado, las cuatro esperas de los
    # reintentos en cada una de las dos lecturas del mercado: 8, y 30 s.
    assert (hecho["_resumen"]["rate_limited"], hecho["_resumen"]["waited_seconds"]) == (
        2, 1.0), hecho["_resumen"]
    assert hecho["contadas"] == len(b.llamadas) == 4, (hecho["contadas"], b.llamadas)
    assert (apagado["_resumen"]["rate_limited"], apagado["_resumen"]["waited_seconds"]) == (
        8, 30.0), apagado["_resumen"]


def test_un_429_pasajero_no_frena():
    """Un 429 que cede a la espera: la lectura se repite, entra y la vuelta
    sigue entera, sin freno ni linea. Con `Retry-After`, se espera lo que
    pide, como mucho 5 s."""
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["mercado_429_una_vez"])
        b = hecho["_biwenger"]
        assert [ll[0] for ll in b.llamadas] == [
            "POST /auth/login", "GET /account", "GET /market", "GET /market",
            "POST /offers/", "DELETE /offers/222", "GET /market"], b.llamadas
        assert [p[1] for p in hecho["pasos"]] == ["ok"] * 7, hecho["pasos"]
        assert hecho["esperas"] == [1.0], hecho["esperas"]
        assert M.el_freno() is None
        assert "Biwenger frena" not in hecho["salida"]
        assert (hecho["_resumen"]["rate_limited"], hecho["_resumen"]["waited_seconds"]) == (
            1, 1.0), hecho["_resumen"]
        assert hecho["contadas"] == len(b.llamadas)
        for pide, espera in (("3", 3.0), ("30", 5.0), ("0.5", 0.5)):
            con_cabecera = (429, "Too Many Requests", DEMASIADAS[2], {"Retry-After": pide})
            hecho = la_vuelta({"GET /market": [con_cabecera, POR_DEFECTO["GET /market"]]})
            assert hecho["esperas"] == [espera], (pide, hecho["esperas"])
            assert [p[1] for p in hecho["pasos"]] == ["ok"] * 7, (pide, hecho["pasos"])
        # Y una escritura (un 429 dice que no se hizo): se repite una vez.
        hecho = la_vuelta({"POST /offers/": [DEMASIADAS, POR_DEFECTO["POST /offers/"]]})
        assert hecho["_biwenger"].cuantas("POST /offers/") == 2
        assert hecho["_hechos"]["puja"]["success"] is True, hecho["_hechos"]["puja"]


def test_la_espera_del_429():
    def con(cabecera):
        r = requests.models.Response()
        r.status_code = 429
        if cabecera is not None:
            r.headers["Retry-After"] = cabecera
        return r

    for cabecera, espera in ((None, 1.0), ("1", 1.0), ("2.5", 2.5), ("5", 5.0), ("6", 5.0),
                             ("3600", 5.0), ("0", 1.0), ("-3", 1.0), ("nan", 1.0),
                             ("inf", 5.0), ("mañana", 1.0),
                             ("Wed, 21 Oct 2026 07:28:00 GMT", 1.0)):
        assert M.la_espera_del_429(con(cabecera)) == espera, (cabecera, espera)
    for raro in (None, object(), 3, "x"):
        assert M.la_espera_del_429(raro) == 1.0
    assert (M.TOPE_DE_LA_ESPERA, M.ESPERA_SIN_CABECERA) == (5.0, P.ESPERA_BASE) == (5.0, 1.0)


def test_el_freno_puesto_durante_la_espera_del_429_no_repite():
    """V8.2: si mientras se espera el primer 429 otro camino ya echo el
    freno (un 403), la peticion NO se repite: lanza el freno del 403 y el
    GET sale una sola vez. Lo que se espero y la limitada quedan anotados."""
    biwenger = _Biwenger({"GET /market": [DEMASIADAS, POR_DEFECTO["GET /market"]]})
    lanzado = None
    viejo_contador = P.CONTADOR
    with _Entorno(**{ENV: "1"}):
        try:
            P.CONTADOR = P.Contador()
            M.reiniciar()
            C.reset_cliente_del_ciclo()
            with biwenger.puesto(), contextlib.redirect_stdout(io.StringIO()):
                cliente = C.cliente_del_ciclo()

                def otro_camino_frena(segundos):
                    biwenger.esperas.append(segundos)
                    M._LA_VUELTA["freno"] = {"codigo": 403, "donde": "POST /offers/",
                                             "mensaje": "Not allowed"}

                P.time.sleep = otro_camino_frena
                try:
                    cliente.get_market()
                except M.BiwengerFrena as error:
                    lanzado = error
            resumen, contadas = P.CONTADOR.resumen(), P.CONTADOR.total()
        finally:
            P.CONTADOR = viejo_contador
            C.reset_cliente_del_ciclo()
    assert lanzado is not None, "tenia que frenar"
    assert not isinstance(lanzado, M.BiwengerFrenaPorElLimite), lanzado
    assert "HTTP 403" in str(lanzado), lanzado
    assert biwenger.cuantas("GET /market") == 1, biwenger.llamadas
    assert biwenger.esperas == [1.0], biwenger.esperas
    assert contadas == len(biwenger.llamadas) == 3, (contadas, biwenger.llamadas)
    assert (resumen["rate_limited"], resumen["waited_seconds"]) == (1, 1.0), resumen
    M.reiniciar()


def test_un_429_al_login_espera_y_no_es_una_caida():
    """Al login: un 429 que no cede son dos intentos y una espera,
    `LimiteDePeticiones` (V10 se retira con 0) y no se dice «no deja
    entrar» (un 429 no es una vuelta caida). Si cede, se entra."""
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["login_429_siempre"])
        assert [ll[0] for ll in hecho["_biwenger"].llamadas] == [
            "POST /auth/login", "POST /auth/login"]
        assert hecho["esperas"] == [1.0]
        assert hecho["_resumen"]["rate_limited"] == 2, hecho["_resumen"]
        assert hecho["pasos"][0][1] == "BiwengerFrenaPorElLimite", hecho["pasos"]
        assert "no deja entrar" not in hecho["salida"]
        assert M.logins() == 2
        assert C._es_el_limite(M.BiwengerFrenaPorElLimite("x"))
        # Y si cede al reintento, se entra y la vuelta sigue.
        hecho = la_vuelta(ESCENARIOS["login_429_una_vez"])
        assert [ll[0] for ll in hecho["_biwenger"].llamadas][:3] == [
            "POST /auth/login", "POST /auth/login", "GET /account"], hecho["_biwenger"].llamadas
        assert [p[1] for p in hecho["pasos"]] == ["ok"] * 7, hecho["pasos"]
        assert M.logins() == 2 and M.el_freno() is None


# ------------------------------------------------------------------
# 5 bis. LA ORDEN QUE SUSTITUYE UNA PUJA (V8.1)
# ------------------------------------------------------------------

RECHAZO = (409, "Conflict", {"status": 409, "message": "Ya hay una oferta por este jugador"})

LA_QUE_SUSTITUYE = {"accion": "PUJAR", "player_id": 111, "nombre": "Jugador 111",
                    "importe": 1_000_000, "sustituye": {"offer_id": 222, "amount": 900_000}}
OTRA_PUJA = {"accion": "PUJAR", "player_id": 333, "nombre": "Jugador 333",
             "importe": 500_000, "sustituye": None}


def la_orden_con(guion, acciones=(LA_QUE_SUSTITUYE,)) -> dict:
    """`la_orden_del_gestor.ejecutar` con el escritor de verdad
    (`BiwengerWriteClient`) contra el Biwenger de mentira."""
    from src.actions import la_orden_del_gestor as orden

    biwenger = _Biwenger(guion)
    viejo_contador = P.CONTADOR
    salida = io.StringIO()
    try:
        P.CONTADOR = P.Contador()
        M.reiniciar()
        C.reset_cliente_del_ciclo()
        with biwenger.puesto(), contextlib.redirect_stdout(salida):
            escritor = W.BiwengerWriteClient()
            antes = len(biwenger.llamadas)
            hechas = orden.ejecutar([dict(a) for a in acciones], escritor)
    finally:
        P.CONTADOR = viejo_contador
        C.reset_cliente_del_ciclo()
    return {"hechas": hechas, "_biwenger": biwenger, "esperas": biwenger.esperas,
            "escrituras": [ll[0] for ll in biwenger.llamadas[antes:]],
            "salida": salida.getvalue(), "freno": M.el_freno()}


def test_la_orden_que_sustituye_no_pierde_la_puja_por_un_429_pasajero():
    """El guion del revisor: POST (rechazo: ya hay una nuestra), DELETE de
    la vieja (bien), POST (429 pasajero), POST (bien). Apagado, la base
    espera 1 s y la puja entra. Encendido, igual (antes: freno y el jugador
    sin puja)."""
    guion = {"POST /offers/": [RECHAZO, DEMASIADAS, POR_DEFECTO["POST /offers/"]]}
    with _Entorno(**{ENV: None}):
        apagado = la_orden_con(guion)
    with _Entorno(**{ENV: "1"}):
        hecho = la_orden_con(guion)
    for h in (apagado, hecho):
        (hecha,) = h["hechas"]
        assert h["escrituras"] == ["POST /offers/", "DELETE /offers/222", "POST /offers/",
                                   "POST /offers/"], h["escrituras"]
        assert (hecha["enviada"], hecha["exito"], hecha["http_status"]) == (True, True, 200), hecha
        assert "la_vieja_sigue" not in hecha and "sin_puja" not in hecha, hecha
        assert h["esperas"] == [1.0], h["esperas"]
    assert apagado["hechas"] == hecho["hechas"]
    assert hecho["freno"] is None and "Biwenger frena" not in hecho["salida"]


def test_la_orden_con_el_429_que_no_cede_lo_dice():
    """Con dos 429 seguidos en la reposicion, el freno: la vieja ya se
    cancelo y la nueva no sale. La hecha lo dice (`sin_puja`), ademas del
    error, y la puja de despues ya no sale a la red. Apagado (la base, con
    sus cuatro reintentos), el mismo resultado sin la nota."""
    guion = {"POST /offers/": [RECHAZO, DEMASIADAS]}
    acciones = (LA_QUE_SUSTITUYE, OTRA_PUJA)
    with _Entorno(**{ENV: None}):
        apagado = la_orden_con(guion, acciones)
    with _Entorno(**{ENV: "1"}):
        hecho = la_orden_con(guion, acciones)
    (h1, h2) = hecho["hechas"]
    assert hecho["escrituras"] == ["POST /offers/", "DELETE /offers/222", "POST /offers/",
                                   "POST /offers/"], hecho["escrituras"]
    assert hecho["esperas"] == [1.0], hecho["esperas"]
    assert h1["enviada"] is False and h1["error"].startswith("BiwengerFrenaPorElLimite: "), h1
    assert h1["sin_puja"] == (
        "Biwenger frena (HTTP 429 en POST /offers/): la puja vieja (offer_id 222) ya se habia "
        "cancelado y la nueva no salio. El jugador queda sin puja hasta la vuelta siguiente, "
        "que la pone de nuevo."), h1
    assert "la_vieja_sigue" not in h1
    assert h2["enviada"] is False and h2["error"].startswith("BiwengerFrenaPorElLimite: "), h2
    assert "sin_puja" not in h2 and hecho["freno"]["codigo"] == 429
    # Apagado: la base, igual sin puja y sin la nota.
    (a1, a2) = apagado["hechas"]
    assert a1["enviada"] is False and a1["error"].startswith("LimiteDePeticiones: "), a1
    assert "sin_puja" not in a1 and "sin_puja" not in a2, apagado["hechas"]
    assert apagado["esperas"][:4] == [1.0, 2.0, 4.0, 8.0], apagado["esperas"]


def test_la_orden_con_el_freno_puesto_no_cancela_la_vieja():
    """Si el primer POST ya pone el freno (un 403), no se cancela la vieja:
    sigue viva y la hecha dice por que. Apagado, la base la cancela y
    vuelve a pujar (y el jugador se queda sin puja)."""
    guion = {"POST /offers/": [NO_DEJA]}
    with _Entorno(**{ENV: None}):
        apagado = la_orden_con(guion)
    with _Entorno(**{ENV: "1"}):
        hecho = la_orden_con(guion)
    (hecha,) = hecho["hechas"]
    assert hecho["escrituras"] == ["POST /offers/"], hecho["escrituras"]
    assert hecho["_biwenger"].cuantas("DELETE /offers/222") == 0
    assert (hecha["enviada"], hecha["exito"], hecha["http_status"]) == (True, False, 403), hecha
    assert hecha["la_vieja_sigue"] == (
        "Biwenger frena (HTTP 403 en POST /offers/): no se cancela la puja vieja (offer_id "
        "222); sigue viva y la vuelta siguiente lo intenta otra vez."), hecha
    assert apagado["escrituras"] == ["POST /offers/", "DELETE /offers/222", "POST /offers/"]
    assert "la_vieja_sigue" not in apagado["hechas"][0]
    # Con el freno de otra prueba olvidado en el proceso, apagado no mira.
    with _Entorno(**{ENV: None}):
        M._LA_VUELTA["freno"] = {"codigo": 403, "donde": "x", "mensaje": "y"}
        try:
            from src.actions.la_orden_del_gestor import _el_freno_de_biwenger

            assert _el_freno_de_biwenger() is None
        finally:
            M.reiniciar()


def test_la_orden_con_el_403_en_la_reposicion_dice_sin_puja():
    """V8.2, el caso del revisor: POST (rechazo), DELETE de la vieja (bien)
    y POST (403). El 403 pone el freno y devuelve su respuesta sin lanzar:
    la hecha queda enviada y sin exito, y ahora tambien lleva `sin_puja`
    (la vieja ya no esta y la nueva no entro). Apagado, la base: lo mismo
    sin la nota."""
    guion = {"POST /offers/": [RECHAZO, NO_DEJA]}
    with _Entorno(**{ENV: None}):
        apagado = la_orden_con(guion)
    with _Entorno(**{ENV: "1"}):
        hecho = la_orden_con(guion)
    for h in (apagado, hecho):
        assert h["escrituras"] == ["POST /offers/", "DELETE /offers/222", "POST /offers/"], \
            h["escrituras"]
        (hecha,) = h["hechas"]
        assert (hecha["enviada"], hecha["exito"], hecha["http_status"]) == (True, False, 403), \
            hecha
        assert "la_vieja_sigue" not in hecha, hecha
    (hecha,) = hecho["hechas"]
    assert hecha["sin_puja"] == (
        "Biwenger frena (HTTP 403 en POST /offers/): la puja vieja (offer_id 222) ya se habia "
        "cancelado y la nueva no entro (HTTP 403). El jugador queda sin puja hasta la vuelta "
        "siguiente, que la pone de nuevo."), hecha
    assert "sin_puja" not in apagado["hechas"][0], apagado["hechas"]
    assert {k: v for k, v in hecha.items() if k != "sin_puja"} == apagado["hechas"][0]
    # V8.3 (revision de la V8.2): sin freno, la vieja cancelada y la nueva
    # rechazada otra vez (POST 409, DELETE 200, POST 409) no deja nota, como
    # en la base: `sin_puja` solo sale con el freno puesto.
    guion = {"POST /offers/": [RECHAZO]}
    with _Entorno(**{ENV: None}):
        apagado = la_orden_con(guion)
    with _Entorno(**{ENV: "1"}):
        hecho = la_orden_con(guion)
    for h in (apagado, hecho):
        assert h["escrituras"] == ["POST /offers/", "DELETE /offers/222", "POST /offers/"], \
            h["escrituras"]
        (hecha,) = h["hechas"]
        assert (hecha["enviada"], hecha["exito"], hecha["http_status"]) == (True, False, 409), \
            hecha
        assert "sin_puja" not in hecha and "la_vieja_sigue" not in hecha, hecha
    assert hecho["freno"] is None and hecho["hechas"] == apagado["hechas"]


def test_la_orden_si_no_cancela_la_vieja_lo_dice():
    """V8.2: en la reposicion, si cancelar la vieja no tiene exito y la
    nueva no entra, la hecha lleva `la_vieja_sigue` con el motivo y nunca
    `sin_puja` (el jugador conserva la vieja). Con un 403 al DELETE (el
    freno: la nueva ya no sale a la red), con un 409 sin freno y con un 429
    que no cede al DELETE. Si la nueva entra pese a todo, ninguna nota.
    V8.3 (revision de la V8.2): un DELETE con 404 es que la vieja ya no
    estaba, no que siga viva: con la nueva en 403 o en 429 dos veces (el
    freno), `sin_puja`; con la nueva rechazada sin freno (409), ninguna
    nota. Apagado, la base: sin notas."""
    no_esta = (404, "Not Found", {"status": 404})
    casos = {
        "403": {"POST /offers/": [RECHAZO], "DELETE /offers/222": [NO_DEJA]},
        "409": {"POST /offers/": [RECHAZO], "DELETE /offers/222": [RECHAZO]},
        "429": {"POST /offers/": [RECHAZO], "DELETE /offers/222": [DEMASIADAS]},
        "entra": {"POST /offers/": [RECHAZO, POR_DEFECTO["POST /offers/"]],
                  "DELETE /offers/222": [no_esta]},
        "404_y_403": {"POST /offers/": [RECHAZO, NO_DEJA], "DELETE /offers/222": [no_esta]},
        "404_y_429": {"POST /offers/": [RECHAZO, DEMASIADAS], "DELETE /offers/222": [no_esta]},
        "404_y_409": {"POST /offers/": [RECHAZO], "DELETE /offers/222": [no_esta]},
    }
    hechos, apagados = {}, {}
    for nombre, guion in casos.items():
        with _Entorno(**{ENV: None}):
            apagados[nombre] = la_orden_con(guion)
        with _Entorno(**{ENV: "1"}):
            hechos[nombre] = la_orden_con(guion)
    for nombre, h in apagados.items():
        (hecha,) = h["hechas"]
        assert "la_vieja_sigue" not in hecha and "sin_puja" not in hecha, (nombre, hecha)
    # 403 al DELETE: el freno; la vieja sigue y la nueva no sale.
    h = hechos["403"]
    (hecha,) = h["hechas"]
    assert h["escrituras"] == ["POST /offers/", "DELETE /offers/222"], h["escrituras"]
    assert apagados["403"]["escrituras"] == ["POST /offers/", "DELETE /offers/222",
                                             "POST /offers/"], apagados["403"]["escrituras"]
    assert hecha["enviada"] is False and hecha["error"].startswith("BiwengerFrena: "), hecha
    assert hecha["la_vieja_sigue"] == (
        "Biwenger frena (HTTP 403 en DELETE /offers/{id}): la puja vieja (offer_id 222) no se "
        "pudo cancelar (HTTP 403); sigue viva y la vuelta siguiente lo intenta otra vez."), hecha
    assert "sin_puja" not in hecha
    # 409 al DELETE, sin freno: la nueva sale, la rechazan otra vez.
    h = hechos["409"]
    (hecha,) = h["hechas"]
    assert h["escrituras"] == ["POST /offers/", "DELETE /offers/222", "POST /offers/"]
    assert (hecha["enviada"], hecha["exito"], hecha["http_status"]) == (True, False, 409), hecha
    assert hecha["la_vieja_sigue"] == (
        "La puja vieja (offer_id 222) no se pudo cancelar (HTTP 409); sigue viva y la vuelta "
        "siguiente lo intenta otra vez."), hecha
    assert "sin_puja" not in hecha and h["freno"] is None
    assert {k: v for k, v in hecha.items() if k != "la_vieja_sigue"} == \
        apagados["409"]["hechas"][0]
    # 429 que no cede al DELETE: `cancel_bid` lanza el freno del 429.
    h = hechos["429"]
    (hecha,) = h["hechas"]
    assert h["escrituras"] == ["POST /offers/", "DELETE /offers/222", "DELETE /offers/222"]
    assert hecha["error"].startswith("BiwengerFrenaPorElLimite: "), hecha
    assert hecha["la_vieja_sigue"].startswith(
        "Biwenger frena (HTTP 429 en DELETE /offers/{id}): la puja vieja (offer_id 222) no se "
        "pudo cancelar (BiwengerFrenaPorElLimite: "), hecha
    assert "sin_puja" not in hecha
    # La nueva entra pese al DELETE fallido: ninguna nota.
    (hecha,) = hechos["entra"]["hechas"]
    assert hecha["exito"] is True and "la_vieja_sigue" not in hecha and "sin_puja" not in hecha
    assert hecha == apagados["entra"]["hechas"][0]
    # V8.3: DELETE 404 (la vieja ya no estaba) y la nueva en 403: el freno,
    # y el jugador sin puja.
    h = hechos["404_y_403"]
    (hecha,) = h["hechas"]
    assert h["escrituras"] == ["POST /offers/", "DELETE /offers/222", "POST /offers/"]
    assert (hecha["enviada"], hecha["exito"], hecha["http_status"]) == (True, False, 403), hecha
    assert hecha["sin_puja"] == (
        "Biwenger frena (HTTP 403 en POST /offers/): la puja vieja (offer_id 222) ya no estaba "
        "(HTTP 404 al cancelarla) y la nueva no entro (HTTP 403). El jugador queda sin puja "
        "hasta la vuelta siguiente, que la pone de nuevo."), hecha
    assert "la_vieja_sigue" not in hecha and h["freno"]["codigo"] == 403
    assert {k: v for k, v in hecha.items() if k != "sin_puja"} == \
        apagados["404_y_403"]["hechas"][0]
    # DELETE 404 y la nueva con 429 dos veces: el freno del 429 lanza.
    h = hechos["404_y_429"]
    (hecha,) = h["hechas"]
    assert h["escrituras"] == ["POST /offers/", "DELETE /offers/222", "POST /offers/",
                               "POST /offers/"], h["escrituras"]
    assert hecha["enviada"] is False and hecha["error"].startswith(
        "BiwengerFrenaPorElLimite: "), hecha
    assert hecha["sin_puja"] == (
        "Biwenger frena (HTTP 429 en POST /offers/): la puja vieja (offer_id 222) ya no estaba "
        "(HTTP 404 al cancelarla) y la nueva no salio. El jugador queda sin puja hasta la "
        "vuelta siguiente, que la pone de nuevo."), hecha
    assert "la_vieja_sigue" not in hecha
    # DELETE 404 y la nueva rechazada sin freno (409): ninguna nota, como en
    # la base (antes: «la_vieja_sigue ... sigue viva», que era falso).
    h = hechos["404_y_409"]
    (hecha,) = h["hechas"]
    assert h["escrituras"] == ["POST /offers/", "DELETE /offers/222", "POST /offers/"]
    assert (hecha["enviada"], hecha["exito"], hecha["http_status"]) == (True, False, 409), hecha
    assert "la_vieja_sigue" not in hecha and "sin_puja" not in hecha and h["freno"] is None
    assert hecha == apagados["404_y_409"]["hechas"][0]


# ------------------------------------------------------------------
# 5 ter. A Y B JUNTOS: EL FRENO EN LAS OFERTAS A MANAGERS (V8.1)
# ------------------------------------------------------------------

def _con_la_orden_a_managers(guion, orden, foto, *, libro=None):
    """`la_orden_del_gestor.correr` de punta a punta (decidir, `ejecutar` y
    el libro de las ofertas en una carpeta temporal, con `_corre` de la
    prueba de B) con los dos interruptores, el escritor de verdad y el
    Biwenger de mentira."""
    import src.analysis.test_la_orden_oferta_a_managers_v1 as TB

    biwenger = _Biwenger(guion)
    viejo_contador = P.CONTADOR
    try:
        P.CONTADOR = P.Contador()
        M.reiniciar()
        C.reset_cliente_del_ciclo()
        with _Entorno(**{ENV: "1"}), biwenger.puesto(), \
                contextlib.redirect_stdout(io.StringIO()):
            escritor = W.BiwengerWriteClient()
            escritor.log = []          # `_corre` junta el `log` de sus escritores
            antes = len(biwenger.llamadas)
            salida = TB._corre(orden, foto, escritor=escritor, libro=libro,
                               **{ENV: "1", TB.ENV: "1"})
    finally:
        P.CONTADOR = viejo_contador
        C.reset_cliente_del_ciclo()
    salida["_escrituras"] = [ll[0] for ll in biwenger.llamadas[antes:]]
    salida["_esperas"] = biwenger.esperas
    salida["_freno"] = M.el_freno()
    return salida


def test_con_la_orden_a_managers_el_429_en_la_oferta():
    """La puja al Computer entra; la oferta al manager recibe 429 dos veces:
    freno, el error queda en la hecha y el libro no apunta la oferta. Con
    un 429 pasajero, la oferta entra y el libro la apunta."""
    import src.analysis.test_la_orden_oferta_a_managers_v1 as TB

    orden = TB._orden(TB._linea(50_001, 2_500_000, vendedor=None), TB._linea())
    foto = TB._foto(ventas=[TB._venta(TB.SUAZO, 4_730_000, TB.MANZAGOOL),
                            TB._venta(50_001, 2_000_000)])
    bien = POR_DEFECTO["POST /offers/"]
    s = _con_la_orden_a_managers({"POST /offers/": [bien, DEMASIADAS]}, orden, foto)
    assert [(a["accion"], a["player_id"], a.get("vendedor")) for a in s["acciones"]] == [
        ("PUJAR", 50_001, None), ("PUJAR", TB.SUAZO, TB.MANZAGOOL)], s["acciones"]
    assert s["_escrituras"] == ["POST /offers/"] * 3, s["_escrituras"]
    al_computer, al_manager = s["hechas"]
    assert (al_computer["enviada"], al_computer["exito"]) == (True, True), al_computer
    assert al_manager["enviada"] is False, al_manager
    assert al_manager["error"].startswith("BiwengerFrenaPorElLimite: "), al_manager
    assert "sin_puja" not in al_manager and "la_vieja_sigue" not in al_manager
    assert s["_freno"]["codigo"] == 429 and s["_esperas"] == [1.0]
    assert (s["_libro"] or {}).get("puestas", []) == [], s["_libro"]
    # Un 429 pasajero: la oferta entra y el libro la apunta.
    s = _con_la_orden_a_managers({"POST /offers/": [bien, DEMASIADAS, bien]}, orden, foto)
    assert s["_escrituras"] == ["POST /offers/"] * 3, s["_escrituras"]
    assert [h["exito"] for h in s["hechas"]] == [True, True], s["hechas"]
    assert s["_freno"] is None and s["_esperas"] == [1.0]
    assert TB._claves(s["_libro"]["puestas"]) == [(TB.SUAZO, TB.MANZAGOOL, 4_909_900)], \
        s["_libro"]


def test_con_la_orden_a_managers_el_403_en_la_retirada():
    """La oferta viva al manager se retira (paso su `hasta`) y Biwenger
    contesta 403 al DELETE: la hecha queda enviada y sin exito, el libro
    conserva la oferta puesta (para retirarla en otra vuelta) y el freno
    queda puesto."""
    import src.analysis.test_la_orden_oferta_a_managers_v1 as TB

    viva = TB._oferta_nuestra(TB.SUAZO, 4_909_900, TB.MANZAGOOL)
    libro = {"puestas": [TB._puesta()], "rechazadas": []}
    orden = TB._orden(TB._linea(hasta="2027-01-04T09:00:00+00:00"))
    s = _con_la_orden_a_managers({f"DELETE /offers/{TB.OFERTA}": [NO_DEJA]}, orden,
                                 TB._foto(ofertas=[viva]), libro=libro)
    (a,) = s["acciones"]
    assert a["accion"] == "CANCELAR_PUJA" and a["guardia"] == TB.M.PASO_EL_HASTA, a
    assert s["_escrituras"] == [f"DELETE /offers/{TB.OFERTA}"], s["_escrituras"]
    (hecha,) = s["hechas"]
    assert (hecha["enviada"], hecha["exito"], hecha["http_status"]) == (True, False, 403), hecha
    assert s["_freno"]["codigo"] == 403, s["_freno"]
    leido = s["_libro"] if s["_libro"] is not None else libro
    assert TB._claves(leido["puestas"]) == [(TB.SUAZO, TB.MANZAGOOL, 4_909_900)], leido


# ------------------------------------------------------------------
# 5 quater. EL PANEL Y EL FRENO (V8.1; V8.2, revision de la V8.1)
# ------------------------------------------------------------------

@contextlib.contextmanager
def _en_una_carpeta_vacia():
    """El directorio de trabajo en una carpeta temporal vacia (con su
    `data/`), y de vuelta pase lo que pase."""
    antes = os.getcwd()
    with tempfile.TemporaryDirectory(prefix="un_solo_login_") as carpeta:
        try:
            os.chdir(carpeta)
            (Path(carpeta) / "data" / "rival_intelligence").mkdir(parents=True)
            yield Path(carpeta)
        finally:
            os.chdir(antes)


def test_el_tablon_del_panel_con_y_sin_freno():
    """`_el_tablon_de_la_vuelta` (V8.2): con el freno del 429
    (`BiwengerFrenaPorElLimite`), el tablon guardado, sin red y con la
    misma forma: la liga y el id propio de la foto, los eventos del tablon
    ya guardado, los managers de su cache (si esta fresca) y los perfiles
    de la suya, y `del_freno`. El freno del 403 (`BiwengerFrena` a secas) y
    cualquier otro error (el `LimiteDePeticiones` de la base, una caida de
    red) suben como siempre. La nota del panel solo sale con el interruptor
    y el freno puesto."""
    import src.telemetry.dashboard_state as D
    from src.biwenger import cache_del_reset as cache
    from src.collectors.board_history_collector import save_cached_profiles

    viejo = D.collect_board_history
    foto = {"league": {"id": LIGA, "user": {"id": YO}}}
    eventos = [{"type": "transfer", "date": 1}, {"type": "market", "date": 2}]
    managers = [{"id": YO, "name": "Pepe"}, {"id": 1, "name": "Rival Uno"}]

    def lanza(error):
        def tablon(*a, **k):
            raise error
        return tablon

    try:
        with _Entorno(**{ENV: "1"}), _en_una_carpeta_vacia() as carpeta:
            M._LA_VUELTA["freno"] = {"codigo": 429, "donde": "GET /league/{id}/board",
                                     "mensaje": "Too many requests"}
            D.collect_board_history = lanza(M.BiwengerFrenaPorElLimite("x"))
            # Sin nada guardado y sin foto: vacio, con la misma forma.
            with contextlib.redirect_stdout(io.StringIO()) as salida:
                tablon = D._el_tablon_de_la_vuelta()
            assert tablon["events"] == [] and tablon["users"] == [], tablon
            assert tablon["current_user_id"] is None and tablon["own_finances"] == {}
            assert tablon["del_freno"] is True and tablon["profiles"] == [], tablon
            assert ("Biwenger frena: HTTP 429 «Too many requests» en GET /league/{id}/board. "
                    "Pepe no le vuelve a llamar en lo que queda de este proceso. El panel "
                    "sigue sin el tablon de Biwenger en esta vuelta: usa el ya guardado y la "
                    "foto, sin red.") in salida.getvalue(), salida.getvalue()
            assert D._sin_id_por_el_freno(tablon) is True
            # Con la foto, el tablon guardado y las caches: de ahi sale todo.
            (carpeta / "data" / "rival_intelligence" / "board_events.json").write_text(
                json.dumps(eventos), encoding="utf-8")
            cache.escribir("managers", managers)
            save_cached_profiles([{"id": 1, "name": "Rival Uno", "players": []}])
            with contextlib.redirect_stdout(io.StringIO()):
                tablon = D._el_tablon_de_la_vuelta(foto)
            assert (tablon["league_id"], tablon["current_user_id"]) == (LIGA, YO), tablon
            assert tablon["events"] == eventos and tablon["persisted_events"] == 2, tablon
            assert tablon["users"] == managers, tablon
            assert [p["id"] for p in tablon["profiles"]] == [1], tablon
            assert tablon["own_finances"] == {} and tablon["del_freno"] is True
            assert set(tablon) == set(D._el_tablon_guardado()), sorted(tablon)
            assert D._sin_id_por_el_freno(tablon) is False
            # V8.3: con la cache de managers caducada (de antes del ultimo
            # reset), la lista de managers no se usa: vacia.
            from datetime import datetime, timezone

            cache.escribir("managers", managers, ahora=datetime(2020, 1, 1, tzinfo=timezone.utc))
            with contextlib.redirect_stdout(io.StringIO()):
                caducado = D._el_tablon_de_la_vuelta(foto)
            assert caducado["users"] == [], caducado["users"]
            assert caducado["events"] == eventos and caducado["current_user_id"] == YO
            # La marca del status solo con el tablon del freno (V8.3).
            assert D._la_marca_del_freno({"managers": []}, caducado)["del_freno"] is True
            assert D._la_marca_del_freno({"managers": [1]}, {"current_user_id": YO}) == {}
            assert D._la_nota_del_freno().startswith("Biwenger frena: HTTP 429 ")
            # El freno del 403 NO se aparta (V8.2), ni lo de la base ni la red.
            M._LA_VUELTA["freno"] = {"codigo": 403, "donde": "GET /user/{id}",
                                     "mensaje": "Not allowed"}
            for error in (M.BiwengerFrena("y"), P.LimiteDePeticiones("la base"),
                          requests.exceptions.ConnectionError("red")):
                D.collect_board_history = lanza(error)
                try:
                    D._el_tablon_de_la_vuelta(foto)
                    raise AssertionError(f"tenia que subir: {error!r}")
                except type(error) as subio:
                    assert not isinstance(subio, M.BiwengerFrenaPorElLimite)
            D.collect_board_history = lambda: {"events": [1], "current_user_id": YO}
            assert D._el_tablon_de_la_vuelta(foto) == {"events": [1], "current_user_id": YO}
            # Sin el freno, nada de esto se mira.
            assert D._sin_id_por_el_freno({"current_user_id": None}) is False
            assert D._la_inteligencia_de_antes({"current_user_id": YO}) is None
        with _Entorno(**{ENV: None}):
            # Apagado, con un freno olvidado en el proceso: ni nota.
            assert D._la_nota_del_freno() is None
            D.collect_board_history = lanza(P.LimiteDePeticiones("la base"))
            try:
                D._el_tablon_de_la_vuelta()
                raise AssertionError("tenia que subir")
            except P.LimiteDePeticiones:
                pass
    finally:
        D.collect_board_history = viejo
        M.reiniciar()


BIEN = (200, "OK", {"status": 200, "data": []})


def _el_panel_con(*, guion=None, freno=None, foto_league=None, antes=None, mirar=None,
                  con_main=False):
    """`build_dashboard_state()` de punta a punta con el interruptor puesto,
    sobre una copia de `data/` (como `test_el_ciclo_publica_v1`), con una
    foto (una jornada en curso, la 4915, y `league` = `foto_league`) y un
    calendario de mentira. A Biwenger contesta el Biwenger de mentira con
    `guion`; a lo demas, ConnectionError. Las esperas no esperan. `freno`
    lo pone a mano antes de empezar; `antes(carpeta)` prepara la copia y
    `mirar(carpeta)` lee lo que haga falta antes de borrarla. Devuelve
    {estado | error, log, biwenger, mirado, cambio}: `cambio` son los
    ficheros de `data/` del arbol que cambiaron (ninguno). Con `con_main`
    (V8.3), el paso entero, `build_dashboard.main()` (monta el estado y
    escribe el status en la copia): en vez de `estado`, `sale` (el codigo
    con el que sale: 0 si termina) y `status` (el status.json escrito, o
    None)."""
    import src.telemetry.dashboard_state as D
    from datetime import datetime, timedelta, timezone

    from src.analysis import matchday_calendar_engine as CAL
    from src.analysis.test_el_ciclo_publica_v1 import (
        _como_estaban, _lo_que_cambio, _sobre_una_copia,
    )

    ahora = datetime.now(timezone.utc)
    partidos = [{"matchday": j, "kickoff": (ahora + timedelta(days=d, hours=k)).isoformat(),
                 "home": f"Local {k}", "away": f"Visitante {k}"}
                for j, d in ((19, 2), (20, 9)) for k in range(10)]
    calendario = {"season": "2026/27", "source": "PRUEBA", "source_errors": [],
                  "fetched_at": ahora.isoformat(), "matches": partidos,
                  "matchdays": CAL.build_matchdays(partidos)}
    foto = {"timestamp": ahora.replace(tzinfo=None).isoformat(timespec="seconds"),
            "market": {"status": {"balance": 1_000_000, "maximumBid": 2_000_000},
                       "sales": [], "offers": []},
            "my_team": [], "catalog": {"data": {"players": {}}},
            "rounds": {"data": {"round": {"id": 4915}, "league": {"standings": []}}},
            "league": foto_league if foto_league is not None else {"id": LIGA,
                                                                   "user": {"id": YO}}}
    biwenger = _Biwenger(guion)
    salida = {"biwenger": biwenger, "mirado": None}
    libros = _como_estaban()
    viejo_contador = P.CONTADOR
    try:
        P.CONTADOR = P.Contador()
        with _Entorno(**{ENV: "1"}), _sobre_una_copia() as carpeta, biwenger.puesto(), \
                contextlib.redirect_stdout(io.StringIO()) as log:
            del_biwenger = requests.Session.request

            def solo_biwenger(sesion, method, url, **kw):
                if "biwenger" not in str(url):
                    raise requests.exceptions.ConnectionError("sin red en la prueba")
                return del_biwenger(sesion, method, url, **kw)

            requests.Session.request = solo_biwenger
            (carpeta / "data" / "calendar").mkdir(parents=True, exist_ok=True)
            (carpeta / "data" / "calendar" / "laliga_calendar.json").write_text(
                json.dumps(calendario, default=str), encoding="utf-8")
            (carpeta / "data" / "snapshot_20261231_100700.json").write_text(
                json.dumps(foto), encoding="utf-8")
            # SIN LAS CACHES DE LA CARPETA DE ESTADO (V8.2.1, 31/12). En
            # Actions, `data/` trae lo que dejo la ultima vuelta: con la lista
            # de managers fresca en la cache no se pide GET /league ni los
            # perfiles, y la prueba del 403 no se encontraba el freno (el
            # ensayo del 31/12 cayo asi). Ninguno de estos esta en git: se
            # quitan de la copia para que la prueba sea la misma aqui y alli.
            # Quien los quiera, que los ponga en `antes`.
            for suelto in (("autopilot", "cache_biwenger.json"),
                           ("rival_intelligence", "profiles_cache.json"),
                           ("rival_intelligence", "rival_intelligence.json")):
                (carpeta / "data").joinpath(*suelto).unlink(missing_ok=True)
            if antes is not None:
                antes(carpeta)
            M.reiniciar()
            C.reset_cliente_del_ciclo()
            if freno is not None:
                M._LA_VUELTA["freno"] = dict(freno)
            try:
                if con_main:
                    from src.telemetry import build_dashboard as B

                    try:
                        B.main()
                        salida["sale"] = 0
                    except SystemExit as fin:
                        salida["sale"] = fin.code
                    escrito = carpeta / "dashboard" / "data" / "status.json"
                    salida["status"] = (json.loads(escrito.read_text(encoding="utf-8"))
                                        if escrito.exists() else None)
                else:
                    salida["estado"] = D.build_dashboard_state()
            except Exception as error:              # noqa: BLE001
                salida["error"] = error
            salida["freno"] = M.el_freno()
            if mirar is not None:
                salida["mirado"] = mirar(carpeta)
    finally:
        P.CONTADOR = viejo_contador
        C.reset_cliente_del_ciclo()
        M.reiniciar()
    salida["log"] = log.getvalue()
    salida["cambio"] = _lo_que_cambio(libros)
    return salida


def _los_libros_del_freno(carpeta) -> dict:
    """El marcador y la inteligencia de rivales de la copia, leidos."""
    marcador = json.loads((carpeta / "data" / "intelligence" / "marcador.json")
                          .read_text(encoding="utf-8"))
    rival = carpeta / "data" / "rival_intelligence" / "rival_intelligence.json"
    return {"marcador": marcador,
            "rival": rival.read_text(encoding="utf-8") if rival.exists() else None}


def _la_inteligencia_de_la_vuelta_buena(carpeta) -> None:
    """La inteligencia de rivales que dejo la vuelta buena anterior (tres
    managers), en la copia."""
    from src.analysis.rival_intelligence_engine import (
        build_rival_intelligence, save_rival_intelligence,
    )

    with contextlib.redirect_stdout(io.StringIO()):
        save_rival_intelligence(build_rival_intelligence(
            events=[], users=[{"id": YO, "name": "Pepe"}, {"id": 1, "name": "Rival Uno"},
                              {"id": 2, "name": "Rival Dos"}],
            profiles=[], catalog={}, current_user_id=YO, own_finances={}))


LA_LINEA_DEL_TABLON = (
    "Biwenger frena: HTTP 429 «Too many requests» en GET /league/{id}/board. Pepe no le "
    "vuelve a llamar en lo que queda de este proceso.")


def test_el_panel_termina_con_el_freno_puesto():
    """`build_dashboard_state()` con el freno del 429 puesto a mano antes
    de empezar: termina, con la nota en `meta.biwenger_frena`, el id propio
    de la foto y sin salir a Biwenger. Los libros de `data/` del arbol no
    se tocan."""
    s = _el_panel_con(freno={"codigo": 429, "donde": "GET /league/{id}/board",
                             "mensaje": "Too many requests"})
    assert "error" not in s, s.get("error")
    estado = s["estado"]
    assert not s["cambio"], s["cambio"]
    assert isinstance(estado, dict) and len(estado) >= 30, len(estado)
    for bloque in ("meta", "summary", "lineup", "rival_intelligence", "consistency"):
        assert bloque in estado, bloque
    assert estado["meta"]["biwenger_frena"] == LA_LINEA_DEL_TABLON, estado["meta"]
    assert (estado["meta"]["current_user_id"], estado["meta"]["league_id"]) == (YO, LIGA)
    assert "El panel sigue sin el tablon de Biwenger en esta vuelta" in s["log"], s["log"]
    assert s["biwenger"].llamadas == [], s["biwenger"].llamadas


def test_el_panel_con_el_429_nacido_en_el_tablon():
    """El guion del revisor: el login y la cuenta bien, y 429 dos veces en
    GET /league/{id}/board (el freno nace dentro del tablon). El panel
    termina, con la nota, y NO escribe libros con datos rotos: el marcador
    de la copia sigue con `mi_user_id` 14175949 en todas sus rondas (la
    4915 se anota con el id de la foto) y la inteligencia de rivales de la
    vuelta buena (3 managers) no se reescribe ni baja a 0 en el status. Sin
    el id propio en la foto, la jornada no se anota."""
    tablon = f"GET /league/{LIGA}/board"
    s = _el_panel_con(guion={tablon: [DEMASIADAS]},
                      antes=_la_inteligencia_de_la_vuelta_buena, mirar=_los_libros_del_freno)
    assert "error" not in s, s.get("error")
    assert not s["cambio"], s["cambio"]
    b = s["biwenger"]
    assert [ll[0] for ll in b.llamadas] == [
        "POST /auth/login", "GET /account", tablon, tablon], b.llamadas
    assert b.esperas == [1.0], b.esperas
    assert s["freno"]["codigo"] == 429 and s["freno"]["donde"] == "GET /league/{id}/board"
    estado, libros = s["estado"], s["mirado"]
    assert estado["meta"]["biwenger_frena"] == LA_LINEA_DEL_TABLON, estado["meta"]
    assert estado["meta"]["current_user_id"] == YO, estado["meta"]
    jornadas = libros["marcador"]["jornadas"]
    assert {r: j.get("mi_user_id") for r, j in jornadas.items()
            if j.get("mi_user_id") != YO} == {}, "un mi_user_id roto en el marcador"
    assert libros["marcador"]["updated_at"] != json.loads(
        (RAIZ / "data" / "intelligence" / "marcador.json").read_text(encoding="utf-8")
    )["updated_at"], "la jornada se tenia que anotar con el id de la foto"
    assert len(json.loads(libros["rival"])["managers"]) == 3, libros["rival"][:200]
    assert len(estado["rival_intelligence"]["managers"]) == 3, estado["rival_intelligence"]
    # La conservada es un dato (la de la vuelta buena): sin la marca (V8.3).
    assert "del_freno" not in estado["rival_intelligence"], estado["rival_intelligence"]
    assert "se conserva la de la ultima vuelta buena (3 managers" in s["log"], s["log"]
    # La misma inteligencia, sin reescribir: la de antes, byte a byte.
    quedo = {}
    s2 = _el_panel_con(guion={tablon: [DEMASIADAS]}, foto_league={"id": LIGA},
                       antes=lambda c: (_la_inteligencia_de_la_vuelta_buena(c), quedo.update(
                           _los_libros_del_freno(c))), mirar=_los_libros_del_freno)
    assert "error" not in s2, s2.get("error")
    assert s2["mirado"]["rival"] == quedo["rival"], "la inteligencia se ha reescrito"
    # Sin el id propio ni en la foto: el marcador no se toca.
    assert s2["mirado"]["marcador"] == quedo["marcador"], "el marcador se ha anotado sin id"
    assert "la jornada no se anota en esta vuelta" in s2["log"], s2["log"]
    assert s2["estado"]["meta"]["current_user_id"] is None


def test_el_panel_con_el_403_se_cae():
    """El freno del 403 NO se aparta (V8.2): tumba el panel, como en la V8,
    para que GitHub se salte los pasos de despues. Un 403 directo al
    tablon sube como el error de siempre; uno que aguanta un `try` (el
    perfil de un rival) deja el freno, y la siguiente lectura sin `try`
    (las finanzas) lanza `BiwengerFrena` sin salir a la red."""
    tablon = f"GET /league/{LIGA}/board"
    s = _el_panel_con(guion={tablon: [NO_DEJA]})
    assert isinstance(s.get("error"), requests.exceptions.HTTPError), s.get("error")
    assert s["freno"]["codigo"] == 403 and not s["cambio"], (s["freno"], s["cambio"])
    assert [ll[0] for ll in s["biwenger"].llamadas] == [
        "POST /auth/login", "GET /account", tablon], s["biwenger"].llamadas
    rivales = (200, "OK", {"status": 200, "data": {"users": [{"id": 1, "name": "Rival Uno"}]}})
    s = _el_panel_con(guion={tablon: [BIEN], "GET /league": [rivales], "GET /user/1": [NO_DEJA]})
    error = s.get("error")
    assert isinstance(error, M.BiwengerFrena), error
    assert not isinstance(error, M.BiwengerFrenaPorElLimite), error
    assert s["freno"] == {"codigo": 403, "donde": "GET /user/{id}", "mensaje": "Not allowed"}
    assert [ll[0] for ll in s["biwenger"].llamadas] == [
        "POST /auth/login", "GET /account", tablon, "GET /league", "GET /user/1"], \
        s["biwenger"].llamadas
    assert not s["cambio"], s["cambio"]


def _sin_caches_de_estado(carpeta) -> None:
    """La copia sin la cache de managers ni la de perfiles: que las
    peticiones del panel no dependan de lo que la cache de Actions haya
    traido a `data/` (en CI, una lista de managers fresca se salta el GET
    /league)."""
    (carpeta / "data" / "autopilot" / "cache_biwenger.json").unlink(missing_ok=True)
    (carpeta / "data" / "rival_intelligence" / "profiles_cache.json").unlink(missing_ok=True)


def _sin_la_inteligencia_guardada(carpeta) -> None:
    """La copia sin `rival_intelligence.json` (como tras un fallo de la
    cache de Actions) y sin las caches de estado."""
    (carpeta / "data" / "rival_intelligence" / "rival_intelligence.json").unlink(
        missing_ok=True)
    _sin_caches_de_estado(carpeta)


def test_el_panel_con_el_429_y_sin_inteligencia_guardada():
    """V8.3 (revision de la V8.2): el paso entero (`build_dashboard.main`)
    con 429 dos veces en el tablon y SIN una inteligencia de rivales buena
    guardada. Termina bien (sale 0: el freno del 429 no para el panel) y
    escribe el status con la nota. La inteligencia se monta solo en memoria
    y NO se guarda (`rival_intelligence.json` no se crea), y su bloque del
    status lleva `del_freno` y `nota_del_freno`, para que nadie lea sus
    managers (0 aqui) como un dato."""
    tablon = f"GET /league/{LIGA}/board"
    s = _el_panel_con(guion={tablon: [DEMASIADAS]}, con_main=True,
                      antes=_sin_la_inteligencia_guardada, mirar=_los_libros_del_freno)
    assert "error" not in s, s.get("error")
    assert s["sale"] == 0, (s["sale"], s["log"][-600:])
    assert not s["cambio"], s["cambio"]
    assert [ll[0] for ll in s["biwenger"].llamadas] == [
        "POST /auth/login", "GET /account", tablon, tablon], s["biwenger"].llamadas
    assert s["mirado"]["rival"] is None, "la inteligencia del freno se ha guardado"
    status = s["status"]
    assert isinstance(status, dict), "el status no se ha escrito"
    assert status["meta"]["biwenger_frena"] == LA_LINEA_DEL_TABLON, status["meta"]
    bloque = status["rival_intelligence"]
    assert bloque["del_freno"] is True and bloque["managers"] == [], bloque
    assert bloque["nota_del_freno"] == (
        f"{LA_LINEA_DEL_TABLON} Sin una inteligencia de rivales buena guardada, esta se ha "
        f"montado solo en memoria con el tablon ya guardado, sin el de Biwenger, y no se "
        f"guarda: sus 0 managers no son un dato."), bloque["nota_del_freno"]
    assert "# DASHBOARD TELEMETRY V2.0: OK" in s["log"], s["log"][-600:]
    assert "PARADO" not in s["log"], s["log"][-600:]


LA_LINEA_DEL_SALDO = (
    "Biwenger frena: HTTP 403 «Not allowed» en GET /market. Pepe no le vuelve a llamar en "
    "lo que queda de este proceso.")


def test_el_panel_con_el_403_en_el_saldo_fresco_sale_con_1():
    """CUALQUIER 403 PARA EL PANEL (V8.3, decision del gestor). El guion del
    revisor: el tablon, GET /league y las finanzas bien, y 403 en GET
    /market, la lectura del saldo fresco (`_saldo_fresco`), que ya iba
    dentro de un `try`. `build_dashboard_state` termina (antes el paso
    quedaba en verde y la mejora, el cierre, el parte y la rotacion volvian
    a entrar en Biwenger tras un «no»), pero `build_dashboard.main` escribe
    el status, con la nota en `meta.biwenger_frena`, y DESPUES sale con 1:
    el paso en rojo y GitHub se salta los de despues. El freno no deja
    salir nada mas a Biwenger. Apagado (con un freno olvidado), con el del
    429 o sin freno, `el_403_que_para_el_panel` no para nada."""
    import src.telemetry.dashboard_state as D

    tablon = f"GET /league/{LIGA}/board"
    liga = (200, "OK", {"status": 200, "data": {"users": []}})
    s = _el_panel_con(guion={tablon: [BIEN], "GET /league": [liga],
                             f"GET /user/{YO}/finances": [BIEN], "GET /market": [NO_DEJA]},
                      con_main=True, antes=_sin_caches_de_estado)
    assert "error" not in s, s.get("error")
    assert s["sale"] == 1, (s["sale"], s["log"][-600:])
    assert s["freno"] == {"codigo": 403, "donde": "GET /market", "mensaje": "Not allowed"}
    assert [ll[0] for ll in s["biwenger"].llamadas] == [
        "POST /auth/login", "GET /account", tablon, "GET /league",
        f"GET /user/{YO}/finances", "GET /market"], s["biwenger"].llamadas
    assert not s["cambio"], s["cambio"]
    status = s["status"]
    assert isinstance(status, dict), "el status no se ha escrito antes de salir"
    assert status["meta"]["biwenger_frena"] == LA_LINEA_DEL_SALDO, status["meta"]
    log = s["log"]
    assert "# DASHBOARD TELEMETRY V2.0: PARADO (Biwenger frena con 403)" in log, log[-600:]
    assert "# DASHBOARD TELEMETRY V2.0: OK" not in log, log[-600:]
    assert log.index("Archivo:") < log.index("PARADO"), "salio antes de escribir el status"
    # La funcion que lo decide.
    try:
        with _Entorno(**{ENV: "1"}):
            assert D.el_403_que_para_el_panel() is None
            M._LA_VUELTA["freno"] = {"codigo": 429, "donde": "GET /market",
                                     "mensaje": "Too many requests"}
            assert D.el_403_que_para_el_panel() is None
            M._LA_VUELTA["freno"] = {"codigo": 403, "donde": "GET /market",
                                     "mensaje": "Not allowed"}
            assert D.el_403_que_para_el_panel() == LA_LINEA_DEL_SALDO
        with _Entorno(**{ENV: None}):
            assert D.el_403_que_para_el_panel() is None
    finally:
        M.reiniciar()


def test_v10_se_retira_con_el_freno_del_429():
    """El `main` de V10 trata el freno del 429 como el 429 que no cede:
    sale 0 y publica el recuento."""
    import src.v10_full_autonomous_live as V

    viejo_ciclo, viejo_publicar = V.run_full_autonomous_cycle, V._publicar_peticiones
    publicadas = []

    def ciclo():
        raise M.BiwengerFrenaPorElLimite("Biwenger ha frenado a Pepe (HTTP 429)")

    try:
        V.run_full_autonomous_cycle = ciclo
        V._publicar_peticiones = lambda: publicadas.append(1)
        with contextlib.redirect_stdout(io.StringIO()) as salida:
            assert V.main() == 0
        assert publicadas == [1]
        assert "LIMITE DE PETICIONES DE BIWENGER" in salida.getvalue()
    finally:
        V.run_full_autonomous_cycle, V._publicar_peticiones = viejo_ciclo, viejo_publicar


@contextlib.contextmanager
def _main_de_v10(ciclo):
    """`main()` de V10 con `ciclo` en vez de la vuelta, y espias en
    `_publicar_peticiones` y `_lo_que_la_cesta_dejo`. Luego, como estaba."""
    import src.v10_full_autonomous_live as V

    viejos = (V.run_full_autonomous_cycle, V._publicar_peticiones, V._lo_que_la_cesta_dejo)
    espias = {"publicadas": [], "cesta": []}

    def cesta(error, de_antes=None, **k):
        espias["cesta"].append((type(error).__name__, k.get("motivo", "LIMITE_DE_PETICIONES")))

    try:
        V.run_full_autonomous_cycle = ciclo
        V._publicar_peticiones = lambda: espias["publicadas"].append(1)
        V._lo_que_la_cesta_dejo = cesta
        yield V, espias
    finally:
        V.run_full_autonomous_cycle, V._publicar_peticiones, V._lo_que_la_cesta_dejo = viejos


def test_v10_cae_en_rojo_con_el_freno_del_403():
    """EL FRENO DEL 403 NO TUMBA LA VUELTA A CIEGAS (arreglo de la revision
    del 31/12). `BiwengerFrena` (un 403) llega a `main()` cuando un `try`
    aguanto el 403 y la siguiente llamada sin `try` se encontro el freno.
    Sale 1 a proposito (el paso en rojo, corre «El panel si cae la vuelta»
    y GitHub se salta los pasos de despues, como con un 403 al login), sin
    traceback, con el recuento publicado y lo que la cesta dejo con su
    motivo. Cualquier otra excepcion sube como siempre."""

    def ciclo():
        raise M.BiwengerFrena("Biwenger ha frenado a Pepe en este proceso (HTTP 403 en "
                              "GET /user/{id}): no se le vuelve a llamar en lo que queda "
                              "de proceso.")

    with _main_de_v10(ciclo) as (V, espias), \
            contextlib.redirect_stdout(io.StringIO()) as salida:
        assert V.main() == 1
    assert espias["publicadas"] == [1], espias
    assert espias["cesta"] == [("BiwengerFrena", "BIWENGER_FRENA")], espias
    texto = salida.getvalue()
    assert "BIWENGER HA FRENADO A PEPE" in texto and "HTTP 403" in texto, texto
    assert "Traceback" not in texto
    # El del 429 sigue siendo la retirada con 0 (y su motivo de siempre).
    def ciclo_429():
        raise M.BiwengerFrenaPorElLimite("Biwenger ha frenado a Pepe (HTTP 429)")

    with _main_de_v10(ciclo_429) as (V, espias), contextlib.redirect_stdout(io.StringIO()):
        assert V.main() == 0
    assert espias["cesta"] == [("BiwengerFrenaPorElLimite", "LIMITE_DE_PETICIONES")], espias
    # Otra cosa sube igual que siempre, sin publicar el recuento.
    def ciclo_roto():
        raise RuntimeError("otra cosa")

    with _main_de_v10(ciclo_roto) as (V, espias), contextlib.redirect_stdout(io.StringIO()):
        try:
            V.main()
            raise AssertionError("tenia que subir")
        except RuntimeError as error:
            assert str(error) == "otra cosa"
    assert espias["publicadas"] == [] and espias["cesta"] == [], espias
    # Si el freno no se pudiera importar, una clase que nadie lanza.
    assert V._el_freno_de_biwenger() is M.BiwengerFrena
    assert not issubclass(V._NadieLaLanza, (RuntimeError, P.LimiteDePeticiones))


def test_v10_con_el_403_de_verdad():
    """La sonda del revisor, con el Biwenger de mentira: el 403 de una
    lectura que aguanta un `try` (el perfil de un rival) pone el freno; el
    escritor del paso 5, sin `try`, se lo encuentra. Encendido: una linea
    «Biwenger frena», nada mas sale a la red, `main()` sale 1 y publica el
    recuento. Apagado, el 403 se aguanta y la vuelta sigue (sale 0)."""

    def ciclo():
        try:
            C.cliente_del_ciclo().get_market()
        except Exception:                           # noqa: BLE001
            pass
        W.BiwengerWriteClient()
        return {}

    for valor, sale in ((None, 0), ("1", 1)):
        biwenger = _Biwenger(ESCENARIOS["mercado_403"])
        viejo_contador = P.CONTADOR
        try:
            P.CONTADOR = P.Contador()
            M.reiniciar()
            C.reset_cliente_del_ciclo()
            with _Entorno(**{ENV: valor}), biwenger.puesto(), \
                    _main_de_v10(ciclo) as (V, espias), \
                    contextlib.redirect_stdout(io.StringIO()) as salida:
                assert V.main() == sale, (valor, salida.getvalue())
        finally:
            P.CONTADOR = viejo_contador
            C.reset_cliente_del_ciclo()
            M.reiniciar()
        assert espias["publicadas"] == [1], (valor, espias)
        lineas = salida.getvalue().splitlines()
        frena = [x for x in lineas if x.startswith("Biwenger frena")]
        if valor is None:
            assert frena == [] and "BIWENGER HA FRENADO A PEPE" not in lineas, lineas
            assert biwenger.cuantas("POST /auth/login") == 2, biwenger.llamadas
        else:
            assert frena == ["Biwenger frena: HTTP 403 «Not allowed» en GET /market. Pepe "
                             "no le vuelve a llamar en lo que queda de este proceso."], lineas
            assert "BIWENGER HA FRENADO A PEPE" in lineas, lineas
            assert [ll[0] for ll in biwenger.llamadas] == [
                "POST /auth/login", "GET /account", "GET /market"], biwenger.llamadas


# ------------------------------------------------------------------
# 6. UN 401, UN LOGIN MAS
# ------------------------------------------------------------------

def test_un_401_en_una_lectura_entra_otra_vez():
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["mercado_401_una_vez"])
        b = hecho["_biwenger"]
        assert [ll[0] for ll in b.llamadas] == [
            "POST /auth/login", "GET /account", "GET /market", "POST /auth/login",
            "GET /market", "POST /offers/", "DELETE /offers/222", "GET /market"], b.llamadas
        assert [p[1] for p in hecho["pasos"]] == ["ok"] * 7, hecho["pasos"]
        assert M.logins() == 2
        assert ("Biwenger pide entrar otra vez (HTTP 401 en GET /market): un login mas "
                "en esta vuelta; la lectura se repite una vez.") in hecho["salida"].splitlines()
        assert hecho["contadas"] == len(b.llamadas)


def test_un_401_solo_entra_otra_vez_una_vez():
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["mercado_401_siempre"])
        b = hecho["_biwenger"]
        assert b.cuantas("POST /auth/login") == 2, b.llamadas
        # Primera lectura: 401, login, 401 (se repite una vez). La ultima:
        # 401 y ya no se entra otra vez.
        assert [ll[0] for ll in b.llamadas][:5] == [
            "POST /auth/login", "GET /account", "GET /market", "POST /auth/login",
            "GET /market"], b.llamadas
        assert [ll[0] for ll in b.llamadas][-1] == "GET /market"
        assert hecho["pasos"][1][1] == "HTTPError" and hecho["pasos"][-1][1] == "HTTPError"
        assert M.el_freno() is None


def test_un_401_en_una_escritura_no_la_repite():
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["puja_401"])
        b = hecho["_biwenger"]
        assert [ll[0] for ll in b.llamadas] == [
            "POST /auth/login", "GET /account", "GET /market", "POST /offers/",
            "POST /auth/login", "DELETE /offers/222", "GET /market"], b.llamadas
        puja = hecho["_hechos"]["puja"]
        assert puja["http_status"] == 401 and puja["success"] is False, puja
        assert "la escritura no se repite." in hecho["salida"]


def test_un_401_al_login_no_entra_otra_vez():
    with _Entorno(**{ENV: "1"}):
        hecho = la_vuelta(ESCENARIOS["login_401"])
        b = hecho["_biwenger"]
        # Cada paso lo intenta (un 401 al login no frena), y ninguno entra
        # «otra vez»: es el login.
        assert b.cuantas("POST /auth/login") == 5 and len(b.llamadas) == 5, b.llamadas
        assert "pide entrar otra vez" not in hecho["salida"]


# ------------------------------------------------------------------
# 7. EL ENSAYO Y EL MODO SEGURO NO CAMBIAN
# ------------------------------------------------------------------

def test_el_ensayo_sigue_sin_escribir():
    with tempfile.TemporaryDirectory() as carpeta:
        log = Path(carpeta) / "ensayo" / "escrituras_no_enviadas.jsonl"
        viejo = W.ESCRITURAS_DEL_ENSAYO
        try:
            W.ESCRITURAS_DEL_ENSAYO = str(log)
            with _Entorno(**{ENV: "1", W.ENSAYO_ENV: "1"}):
                hecho = la_vuelta()
        finally:
            W.ESCRITURAS_DEL_ENSAYO = viejo
        b = hecho["_biwenger"]
        assert [ll[0] for ll in b.llamadas] == [
            "POST /auth/login", "GET /account", "GET /market", "GET /market"], b.llamadas
        assert hecho["_hechos"]["puja"]["sent"] is False
        assert hecho["_hechos"]["cancela"]["sent"] is False
        apuntadas = [json.loads(x)["operation"] for x in log.read_text().splitlines()]
        assert apuntadas == ["BID", "CANCEL_BID"], apuntadas


def test_el_modo_seguro_sigue_frenando():
    with _Entorno(**{ENV: "1", W.MODO_SEGURO_ENV: "1"}):
        hecho = la_vuelta()
    b = hecho["_biwenger"]
    assert b.cuantas("POST /offers/") == 0 and b.cuantas("DELETE /offers/222") == 1, b.llamadas
    assert hecho["_hechos"]["puja"]["blocked"] == W.MOTIVO_MODO_SEGURO


# ------------------------------------------------------------------
# 8. LA CUENTA AL FINAL DE LA VUELTA DE V10, Y NUNCA FALLA
# ------------------------------------------------------------------

def test_v10_dice_los_logins_al_final():
    """En el bloque `__main__` de V10, en un `finally` alrededor de
    `SystemExit(main())` (tambien si la vuelta cae), despues de marcar la
    vuelta."""
    v10 = RAIZ / "src" / "v10_full_autonomous_live.py"
    arbol = ast.parse(v10.read_text(encoding="utf-8"))
    bloques = [n for n in arbol.body if isinstance(n, ast.If)
               and "__main__" in ast.unparse(n.test)]
    assert len(bloques) == 1, len(bloques)
    dentro = ast.unparse(bloques[0])
    assert dentro.index("esta_es_la_vuelta()") < dentro.index("SystemExit(main())"), dentro
    intentos = [n for n in ast.walk(bloques[0]) if isinstance(n, ast.Try)
                and "SystemExit(main())" in ast.unparse(n.body[0]) and n.finalbody]
    assert len(intentos) == 1, dentro
    assert "decir_los_logins()" in ast.unparse(intentos[0].finalbody), dentro


def test_nunca_falla():
    with _Entorno(**{ENV: "1"}):
        for raro in (None, object(), 3, "x"):
            M.por_debajo(raro)
            M.por_encima(raro)
        with contextlib.redirect_stdout(io.StringIO()):
            M.decir_los_logins()
        M.si_frena_que_pare()
        assert M._es_el_login(None, None) is False
        assert M._codigo(object()) is None
    with _Entorno(**{ENV: None}):
        # Apagado, con el freno puesto (de otra prueba), nada frena.
        M._LA_VUELTA["freno"] = {"codigo": 403, "donde": "x", "mensaje": "y"}
        try:
            M.si_frena_que_pare()
            hecho = la_vuelta()
            assert [p[1] for p in hecho["pasos"]] == ["ok"] * 7, hecho["pasos"]
        finally:
            M.reiniciar()


# ------------------------------------------------------------------
# ANTES Y DESPUES
# ------------------------------------------------------------------

def los_logins_de_una_vuelta() -> dict:
    """{apagado|encendido: (logins, GET /account, peticiones)} de la vuelta
    de mentira (un colector, dos escritores y dos lecturas)."""
    salida = {}
    for nombre, valor in (("apagado", None), ("encendido", "1")):
        with _Entorno(**{ENV: valor}):
            b = la_vuelta()["_biwenger"]
        salida[nombre] = (b.cuantas("POST /auth/login"), b.cuantas("GET /account"),
                          len(b.llamadas))
    if M is not None:
        M.reiniciar()
    return salida


TESTS = [
    test_un_lector_su_frase_y_la_verja,
    test_nace_apagado_no_va_en_el_yaml,
    test_apagado_es_la_base,
    test_apagado_los_logins_de_siempre,
    test_apagado_una_sesion_de_mentira_no_se_toca,
    test_encendido_un_login_para_escritores_y_colectores,
    test_encendido_la_vista_previa_dice_el_nombre,
    test_encendido_reset_no_suelta_el_freno_ni_la_cuenta,
    test_un_403_al_login_frena,
    test_un_403_en_una_lectura_frena,
    test_un_403_en_una_escritura_frena,
    test_la_linea_del_freno_no_lleva_credenciales,
    test_con_el_panel_si_cae_la_vuelta_la_caida_se_apunta,
    test_un_429_espera_una_vez_y_al_segundo_frena,
    test_un_429_pasajero_no_frena,
    test_la_espera_del_429,
    test_el_freno_puesto_durante_la_espera_del_429_no_repite,
    test_un_429_al_login_espera_y_no_es_una_caida,
    test_la_orden_que_sustituye_no_pierde_la_puja_por_un_429_pasajero,
    test_la_orden_con_el_429_que_no_cede_lo_dice,
    test_la_orden_con_el_freno_puesto_no_cancela_la_vieja,
    test_la_orden_con_el_403_en_la_reposicion_dice_sin_puja,
    test_la_orden_si_no_cancela_la_vieja_lo_dice,
    test_con_la_orden_a_managers_el_429_en_la_oferta,
    test_con_la_orden_a_managers_el_403_en_la_retirada,
    test_el_tablon_del_panel_con_y_sin_freno,
    test_el_panel_termina_con_el_freno_puesto,
    test_el_panel_con_el_429_nacido_en_el_tablon,
    test_el_panel_con_el_403_se_cae,
    test_el_panel_con_el_429_y_sin_inteligencia_guardada,
    test_el_panel_con_el_403_en_el_saldo_fresco_sale_con_1,
    test_v10_se_retira_con_el_freno_del_429,
    test_v10_cae_en_rojo_con_el_freno_del_403,
    test_v10_con_el_403_de_verdad,
    test_un_401_en_una_lectura_entra_otra_vez,
    test_un_401_solo_entra_otra_vez_una_vez,
    test_un_401_en_una_escritura_no_la_repite,
    test_un_401_al_login_no_entra_otra_vez,
    test_el_ensayo_sigue_sin_escribir,
    test_el_modo_seguro_sigue_frenando,
    test_v10_dice_los_logins_al_final,
    test_nunca_falla,
]


def main() -> None:
    fallos = 0
    for test in TESTS:
        try:
            if M is not None:
                M.reiniciar()
            test()
            print(f"OK   {test.__name__}")
        except AssertionError as error:
            fallos += 1
            print(f"FALLA {test.__name__}: {error}")
        except Exception as error:                  # noqa: BLE001
            fallos += 1
            print(f"FALLA {test.__name__}: {type(error).__name__}: {error}")
    print("=" * 60)
    print(f"Una vuelta de mentira (logins, GET /account, peticiones): "
          f"{los_logins_de_una_vuelta()}")
    print(f"{len(TESTS) - fallos}/{len(TESTS)} en verde")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
