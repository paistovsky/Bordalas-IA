"""
EL PANEL SI CAE LA VUELTA (30/12/2026, V7). Guardias de
`BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA` (`src/telemetry/el_panel_si_cae_la_vuelta.py`),
de la linea «Biwenger no deja entrar» del login (`src/biwenger/client.py`,
sin interruptor) y del paso nuevo de `bordalas-live.yml`.

QUE SE COMPRUEBA

    1. Nace apagado, se lee en un solo sitio con el patron de la casa, al
       llamarse; tiene frase en el tablon, esta en el inventario y en la
       verja, y NO va en el YAML (ni la linea del env ni el comentario del
       paso lo nombran).
    2. APAGADO = MAIN. La huella (sha256) de lo que hace `login()` -las
       peticiones, la excepcion que lanza y el token que deja- en 1.500
       estados de mentira (2xx, 3xx, 4xx, 5xx, JSON con y sin token o
       mensaje, HTML, vacio, sin red) es la de origin/main (d0e4e940), sacada
       antes de tocar nada; y apagado no escribe ningun fichero. El modulo,
       apagado, sale 0 sin leer ni escribir nada, con y sin `--antes`, y
       `apuntar_*` no leen ni escriben.
    3. Encendido, con un status.json de mentira y un panel del gestor de
       mentira: la alarma URGENTE arriba del todo con «La vuelta de las
       10:07 no pudo entrar en Biwenger (HTTP 403). Los datos son de la
       última vuelta buena, 01:07.», las entradas del gestor de ahora, los
       datos marcados como viejos, `generated_at` sin tocar, la bandera de
       subir y sin apilar el aviso de una vuelta caida anterior.
    4. Sin panel en el arbol, pide el de Cloudflare y lo lee aunque wrangler
       le ponga su letrero delante; si Cloudflare dice que no lo tiene, uno
       minimo valido con la hora de la foto de V10; si Cloudflare no
       contesta, NO sube nada (un minimo pisaria el panel bueno), y un
       minimo que viene de Cloudflare no se da por un panel con datos. Una
       caida de otra vuelta no se da por el login. Si el panel del gestor no
       se lee, se quedan las entradas de la base. Las frases de otro dia
       («desde el 29/12 a las 01:07»).
    5. El libro de la vuelta caida: desde cuando y cuantas seguidas (una
       vuelta de GitHub cuenta una vez), `ok` al primer login bueno, sin
       reescribir lo que ya esta en `ok` ni crear nada si no hubo caida; una
       caida de hace mas de 6 h empieza de cero; un 429 no es una caida.
       SOLO LA VUELTA DE VERDAD APUNTA: un login que no es el de V10
       (`esta_es_la_vuelta`, solo en su `__main__`) no toca el libro, y la
       sonda de `test_peticiones_v1` que la verja corre antes de V10 lo deja
       igual byte a byte, encendido y con el libro en `caida` (en proceso y
       como la corre la verja, con el libro en la ruta relativa de verdad).
    6. Nunca falla: con lo que reviente dentro, sale 0 y lo dice.
    7. La linea del login no lleva credenciales (espia sobre `requests`):
       ni el email ni la contraseña ni un email que devuelva Biwenger, como
       mucho 200 caracteres, y la excepcion es la misma de siempre. Tambien
       con una contraseña corta o con espacios dobles y tabuladores. Encendido,
       el libro tampoco las lleva, y si apuntar revienta la excepcion que
       sube sigue siendo la de Biwenger.
    8. El paso del YAML: justo despues de V10, con `if: failure()` y
       `continue-on-error` y tope de 4 min, el comando de subida copiado letra a letra del
       de «Update Cloudflare dashboard», y corrido de verdad con bash y un
       `npx` de mentira: apagado no deja nada ni llama a wrangler; encendido
       sube (y lee antes el de Cloudflare si no hay panel); si Cloudflare no
       contesta, no sube.

    Sin red, sin credenciales de verdad y sin tocar los libros de verdad:
    todo en carpetas temporales.
"""

import contextlib
import hashlib
import io
import json
import os
import random
import subprocess
import sys
import tempfile
import textwrap
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

import requests                                      # noqa: E402

from src.biwenger import client as C                 # noqa: E402
from src.biwenger import peticiones as P             # noqa: E402
from src.telemetry import el_panel_si_cae_la_vuelta as M   # noqa: E402

ENV = "BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA"
YAML = RAIZ / ".github" / "workflows" / "bordalas-live.yml"
ESTE = "src.analysis.test_el_panel_si_cae_la_vuelta_v1"

USUARIO = "pepe.de.mentira@example.com"
CLAVE = "clave-de-mentira-123"

# Las que miran el login: fuera de Actions (sin vuelta de GitHub) y con
# credenciales de mentira.
#
# UN SOLO LOGIN (31/12/2026, V8): y sin `BORDALAS_UN_SOLO_LOGIN`. Encendido,
# un 403 frena el resto del PROCESO (es lo que tiene que hacer), y aqui cada
# prueba hace su login de mentira en el mismo proceso: tras la primera con
# 403, las demas fallarian en el acto con el freno en vez de mirar el login.
# Lo que este fichero fija es el login de main; lo que hace el login con el
# freno (la misma excepcion, la misma linea y la caida apuntada, en el
# login y en la cuenta) lo fija `test_un_solo_login_v1`.
#
# No basta con soltar el freno entre escenario y escenario (lo propuso la
# revision del 31/12; medido ese dia con `un_solo_login.reiniciar()` antes
# de cada login): encendido, el login cambia A PROPOSITO en lo que estas
# pruebas fijan letra a letra. Un 429 sale en el primer intento y no tras
# los cuatro reintentos (otra excepcion, otras peticiones), y un 403 añade
# la linea «Biwenger frena: ...» a la salida. La huella de los 1.500
# estados, la linea del login, la caida que se apunta y entrar con la
# cuenta fallaban por eso, no por el freno de una prueba anterior.
LIMPIO = {ENV: None, "GITHUB_RUN_ID": None, "GITHUB_RUN_ATTEMPT": None,
          "BORDALAS_UN_SOLO_LOGIN": None,
          "BIWENGER_USERNAME": USUARIO, "BIWENGER_PASSWORD": CLAVE}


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
        return self

    def __exit__(self, *a):
        for k, v in self.antes.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


@contextlib.contextmanager
def _el_libro_en(ruta):
    """El libro de la vuelta caida del modulo, en `ruta` (temporal)."""
    viejo = M.LA_VUELTA_CAIDA
    try:
        M.LA_VUELTA_CAIDA = Path(ruta)
        yield Path(ruta)
    finally:
        M.LA_VUELTA_CAIDA = viejo


@contextlib.contextmanager
def _la_vuelta_de_verdad(si=True):
    """Este proceso hace de vuelta de V10 (`esta_es_la_vuelta`), y luego
    se deja como estaba."""
    viejo = M.ES_LA_VUELTA
    try:
        M.ES_LA_VUELTA = si
        yield
    finally:
        M.ES_LA_VUELTA = viejo


def _utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


def _foto(carpeta) -> dict:
    """Lo que hay en una carpeta: ruta relativa -> sha256."""
    salida = {}
    for f in sorted(Path(carpeta).rglob("*")):
        if f.is_file():
            salida[f.relative_to(carpeta).as_posix()] = hashlib.sha256(f.read_bytes()).hexdigest()
    return salida


# ------------------------------------------------------------------
# 1. UN LECTOR, SU FRASE, LA VERJA Y NO EL YAML
# ------------------------------------------------------------------

def test_un_lector_su_frase_y_la_verja():
    assert M.ENV == ENV
    with _Entorno(**{ENV: None}):
        assert M.activo() is False
    for v in ("", "0", "no", "false", "off", "2", "apagado"):
        with _Entorno(**{ENV: v}):
            assert M.activo() is False, v
    for v in ("1", "true", "si", "sí", "yes", "on", " TRUE ", "Si", "ON"):
        with _Entorno(**{ENV: v}):
            assert M.activo() is True, v
    from src.telemetry.el_tablon import QUE_HACE
    frase = QUE_HACE.get(ENV) or ""
    assert len(frase) > 40, frase
    assert "HTTP 403" in frase and "no puja" in frase.lower(), frase
    assert "solo hace que se vea" in frase, frase
    # Un solo lector, el modulo, y al llamarse (apagarlo en una prueba sirve).
    # Lo mismo que da `inventario()` de scripts/los_interruptores.py, pero
    # solo con los ficheros que lo nombran (el inventario entero son 12 s).
    from scripts.los_interruptores import es_guardia, ficheros, lectores, literales
    ruta = RAIZ / "src" / "telemetry" / "el_panel_si_cae_la_vuelta.py"
    assert ENV in literales(ruta), "no entra en el inventario"
    leen = sorted(
        (f.relative_to(RAIZ).as_posix(), lectores(f)[ENV]) for f in ficheros()
        if not es_guardia(f) and ENV in f.read_text(encoding="utf-8", errors="ignore")
        and ENV in lectores(f))
    assert leen == [("src/telemetry/el_panel_si_cae_la_vuelta.py", "AL_LLAMARSE")], leen
    # El login no lee el entorno: llama al modulo.
    assert ENV not in lectores(RAIZ / "src" / "biwenger" / "client.py")
    verja = (RAIZ / "scripts" / "run_validation_gate.py").read_text(encoding="utf-8")
    assert f'"{ESTE}"' in verja
    # El patron de la casa, letra a letra.
    import inspect
    fuente = inspect.getsource(M.activo)
    assert 'str(os.environ.get(ENV, "")).strip().lower() in {' in fuente, fuente
    assert '"1", "true", "yes", "si", "sí", "on"}' in fuente, fuente
    # Lo que hay que hacer al encenderlo esta escrito en la nota del modulo.
    nota = inspect.getsource(M)
    assert "AL ENCENDERLO" in nota and "test_encendido_va_en_el_yaml" in nota
    assert "--paso-0" in nota


def test_nace_apagado_no_va_en_el_yaml():
    """
    NACE APAGADO. Ni la linea del env ni el comentario del paso nuevo lo
    nombran (el modulo lo lee del entorno). Al encenderlo, esta prueba se
    da la vuelta (`test_encendido_va_en_el_yaml`) en el mismo commit.
    """
    yaml = YAML.read_text(encoding="utf-8")
    assert ENV not in yaml, "nace apagado: no va en el YAML"
    from src.analysis.el_paso_0 import interruptores_encendidos_en
    assert ENV not in interruptores_encendidos_en(yaml)


# ------------------------------------------------------------------
# 2. APAGADO = MAIN
# ------------------------------------------------------------------
#
#     La huella del login: 1.500 estados de mentira (codigo HTTP de 2xx a
#     5xx, razon, cuerpo JSON con y sin token, con mensaje corto, largo o
#     con un email, HTML, vacio, una lista; y sin red: ConnectionError y
#     Timeout). De cada uno, las peticiones (metodo, url, argumentos, JSON),
#     la excepcion (tipo y texto), el token y la cabecera Authorization. La
#     salida por pantalla NO entra: la linea nueva del log es lo unico que
#     cambia sin interruptor. Sacada de origin/main (d0e4e940) antes de
#     tocar nada, con requests 2.34.2 (el de requirements.txt) y Python 3.13.

HUELLA_DE_MAIN = "6e42889ed9a78795"
ESTADOS_DE_LA_HUELLA = 1_500

CODIGOS = (200, 201, 204, 301, 400, 401, 403, 404, 418, 429, 500, 502, 503)
RAZONES = ("OK", "Forbidden", "Not Found", "", None, "Too Many Requests", "Server Error")


def un_cuerpo(g, i):
    tipo = g.randrange(10)
    if tipo == 0:
        return json.dumps({"token": f"token-de-mentira-{i}"}).encode()
    if tipo == 1:
        return json.dumps({"status": 200, "data": {"id": i}}).encode()
    if tipo == 2:
        return json.dumps({"status": 403, "message": "Not allowed"}).encode()
    if tipo == 3:
        return json.dumps({"status": 400, "message": "x" * g.choice((150, 199, 200, 201, 450))}).encode()
    if tipo == 4:
        return json.dumps({"message": f"El usuario {USUARIO} no existe"}).encode()
    if tipo == 5:
        return b"<html><body>Forbidden</body></html>"
    if tipo == 6:
        return b""
    if tipo == 7:
        return b"[]"
    if tipo == 8:
        return json.dumps({"token": f"token-de-mentira-{i}", "message": "ok"}).encode()
    return json.dumps({"status": g.choice(CODIGOS), "message": None}).encode()


def un_estado(i):
    """Un estado de mentira del login, fijo para cada `i`."""
    g = random.Random(7_919 * i + 3)
    if g.random() < 0.04:
        return {"lanza": g.choice(("conexion", "tiempo"))}
    return {"codigo": g.choice(CODIGOS), "razon": g.choice(RAZONES), "cuerpo": un_cuerpo(g, i)}


def la_respuesta(estado, url):
    r = requests.models.Response()
    r.status_code = estado["codigo"]
    r.reason = estado["razon"]
    r._content = estado["cuerpo"]
    r.url = url
    r.encoding = "utf-8"
    return r


@contextlib.contextmanager
def _biwenger_de_mentira(estado, llamadas):
    """ESPIA SOBRE `requests`: toda peticion de cualquier `Session` (por
    debajo del contador y del reintento del 429) contesta `estado` y se
    apunta. Nada sale a la red; las esperas del 429 no esperan."""
    viejo, viejo_sleep = requests.Session.request, P.time.sleep

    def falso(self, method, url, **kw):
        llamadas.append([method, url, sorted(kw), kw.get("json")])
        if "lanza" in estado:
            raise (requests.ConnectionError if estado["lanza"] == "conexion"
                   else requests.Timeout)("de mentira")
        return la_respuesta(estado, url)

    try:
        requests.Session.request = falso
        P.time.sleep = lambda s: None
        yield
    finally:
        requests.Session.request, P.time.sleep = viejo, viejo_sleep


def una_vuelta(estado):
    """Lo que hace `login` con un estado: llamadas, excepcion, token."""
    llamadas = []
    with _biwenger_de_mentira(estado, llamadas):
        c = C.BiwengerClient()
        try:
            c.login()
            error = None
        except BaseException as e:   # noqa: BLE001
            error = [type(e).__name__, str(e)]
        return [llamadas, error, c.token, c.session.headers.get("Authorization")]


def la_huella(n=ESTADOS_DE_LA_HUELLA):
    """sha256 de lo que hace `login` en `n` estados. Con el contador de
    peticiones a cero, como en un proceso nuevo: el texto de la parada del
    429 lleva los segundos esperados de todo el proceso."""
    h = hashlib.sha256()
    viejo = P.CONTADOR
    try:
        P.CONTADOR = P.Contador()
        with contextlib.redirect_stdout(io.StringIO()):
            for i in range(n):
                h.update(json.dumps(una_vuelta(un_estado(i)), sort_keys=True,
                                    default=str).encode())
    finally:
        P.CONTADOR = viejo
    return h.hexdigest()[:16]


def test_apagado_el_login_es_el_de_main():
    # Sin el y con "0": los demas valores apagados dan `activo()` False
    # igual (la primera prueba), y la huella no mira el valor.
    for v in (None, "0"):
        with _Entorno(**{**LIMPIO, ENV: v}), tempfile.TemporaryDirectory() as d:
            with _el_libro_en(Path(d) / "la_vuelta_caida.json"):
                assert la_huella() == HUELLA_DE_MAIN, (v, la_huella())
            assert _foto(d) == {}, (v, _foto(d))


def test_apagado_el_paso_no_lee_ni_escribe():
    """Apagado, el modulo sale 0 sin leer nada (ni el panel, ni Cloudflare,
    ni el libro) y sin escribir nada, con y sin `--antes`."""
    leidos = []
    viejos = (M._leer, M.leer_el_panel, M.leer_el_de_kv, M._escribir)

    def _espia(nombre, f):
        def g(*a, **k):
            leidos.append(nombre)
            return f(*a, **k)
        return g

    try:
        M._leer = _espia("_leer", viejos[0])
        M.leer_el_panel = _espia("leer_el_panel", viejos[1])
        M.leer_el_de_kv = _espia("leer_el_de_kv", viejos[2])
        M._escribir = _espia("_escribir", viejos[3])
        for v in (None, "", "0", "off"):
            with _Entorno(**{**LIMPIO, ENV: v}), tempfile.TemporaryDirectory() as d:
                rutas = _rutas(d)
                _escribir_status(rutas["arbol"])
                rutas["de_kv"].parent.mkdir(parents=True, exist_ok=True)
                rutas["de_kv"].write_text('{"meta": {}}', encoding="utf-8")
                antes = _foto(d)
                salida = io.StringIO()
                with contextlib.redirect_stdout(salida):
                    assert M.correr(antes=True, **rutas) == 0
                    assert M.correr(**rutas) == 0
                    assert M.apuntar_la_caida("login", 403, "Not allowed",
                                              ruta=rutas["caida_ruta"]) is None
                    assert M.apuntar_que_entra(ruta=rutas["caida_ruta"]) is None
                assert _foto(d) == antes, v
                assert salida.getvalue() == "", salida.getvalue()
                assert leidos == [], leidos
    finally:
        M._leer, M.leer_el_panel, M.leer_el_de_kv, M._escribir = viejos


# ------------------------------------------------------------------
# 3. ENCENDIDO: EL AVISO Y LAS ENTRADAS
# ------------------------------------------------------------------

# 30/12 10:07:30 de Madrid; la ultima vuelta buena, la de las 01:07 (la
# ultima antes del primer 403, a las 00:07 UTC).
AHORA = _utc(2026, 12, 30, 9, 7, 30)
VUELTA = {"GITHUB_RUN_ID": "52600000001", "GITHUB_RUN_ATTEMPT": "1"}


def _rutas(d):
    d = Path(d)
    return {
        "arbol": d / M.EL_PANEL,
        "de_kv": d / M.LA_DE_KV,
        "pide": d / M.PIDE,
        "sube": d / M.SUBE,
        "caida_ruta": d / M.LA_VUELTA_CAIDA,
        "ultima_v10": d / M.LA_ULTIMA_V10,
        "gestor_ruta": d / "docs" / "EL-PANEL-DEL-GESTOR.json",
    }


def un_status():
    """Un status.json de mentira de la ultima vuelta buena."""
    return {
        "meta": {"generated_at": "2026-12-30T01:07:12", "mode": "LIVE", "league_id": 1},
        "summary": {"target_matchday": 18, "balance": 1_670_000},
        "lineup": {"playable": 11, "players": [{"id": 1, "name": "Yamal"}]},
        "cycle": {"timestamp": "2026-12-30T00:07:12+00:00", "stale": False},
        "gestor": {"ok": True, "entradas": [{"fecha": "2026-12-29T23:37+01:00", "tipo": "parte",
                                             "titulo": "viejo", "texto": "de ayer"}], "n": 1},
        "alarmas": {"ok": True, "version": 2, "at": "2026-12-30T01:07:12+01:00", "n": 1,
                    "urgentes": 0, "avisos": 1, "infos": 0, "ronda_en_juego": None,
                    "alarmas": [{"tipo": "jugador_tocado", "gravedad": "aviso",
                                 "jugador_id": 7, "nombre": "Roberto",
                                 "texto": "Roberto en duda.", "desde": "2026-12-29",
                                 "clave": "jugador_tocado:7", "datos": {}}],
                    "sin_mirar": []},
    }


def un_panel_del_gestor():
    return {"entradas": [
        {"fecha": "2026-12-30T08:24+01:00", "tipo": "urgente",
         "titulo": "Pepe no puede entrar en Biwenger", "texto": "Desde la 01:07 de hoy..."},
        {"fecha": "2026-12-29T23:37+01:00", "tipo": "parte", "titulo": "Roberto", "texto": "x"},
        {"fecha": "2026-12-30T07:15+01:00", "tipo": "once", "titulo": "El once", "texto": "y"},
    ]}


def una_caida(**extra):
    fila = {"version": 1, "estado": "caida", "paso": "login", "codigo": 403,
            "mensaje": "Not allowed", "hora_utc": "2026-12-30T09:07:05Z",
            "hora_madrid": "2026-12-30T10:07:05+01:00", "desde_utc": "2026-12-30T00:07:20Z",
            "desde_madrid": "2026-12-30T01:07:20+01:00", "seguidas": 10,
            "vuelta": "52600000001.1", "intentos_en_la_vuelta": 1}
    fila.update(extra)
    return fila


def _escribir_status(ruta, status=None):
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    Path(ruta).write_text(json.dumps(status or un_status()), encoding="utf-8")


def _preparar(d, *, status=True, caida=True, gestor=True):
    rutas = _rutas(d)
    if status:
        _escribir_status(rutas["arbol"], None if status is True else status)
    if caida:
        rutas["caida_ruta"].parent.mkdir(parents=True, exist_ok=True)
        rutas["caida_ruta"].write_text(json.dumps(una_caida() if caida is True else caida),
                                       encoding="utf-8")
    if gestor:
        rutas["gestor_ruta"].parent.mkdir(parents=True, exist_ok=True)
        rutas["gestor_ruta"].write_text(json.dumps(un_panel_del_gestor()), encoding="utf-8")
    return rutas


def _correr(rutas, antes=False, ahora=AHORA):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = M.correr(antes=antes, ahora=ahora, **rutas)
    return codigo, salida.getvalue()


TEXTO_DE_LAS_10_07 = ("La vuelta de las 10:07 no pudo entrar en Biwenger (HTTP 403). "
                      "Los datos son de la última vuelta buena, 01:07.")


def test_encendido_el_aviso_y_las_entradas():
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d:
        rutas = _preparar(d)
        # Con panel en el arbol no pide el de Cloudflare.
        assert _correr(rutas, antes=True)[0] == 0
        assert not rutas["pide"].exists()
        codigo, dice = _correr(rutas)
        assert codigo == 0 and TEXTO_DE_LAS_10_07 in dice, dice
        assert rutas["sube"].exists()
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        primera = s["alarmas"]["alarmas"][0]
        assert primera["gravedad"] == "urgente" and primera["tipo"] == "la_vuelta_caida"
        assert primera["texto"].startswith(TEXTO_DE_LAS_10_07), primera["texto"]
        assert "Biwenger dice: «Not allowed»." in primera["texto"]
        assert "Van 10 vueltas seguidas sin entrar, desde las 01:07." in primera["texto"]
        assert primera["desde"] == "2026-12-30T01:07:20+01:00"
        # La alarma de antes sigue, detras, y la cuenta esta rehecha.
        assert [a["clave"] for a in s["alarmas"]["alarmas"]] == ["la_vuelta_caida:",
                                                                "jugador_tocado:7"]
        assert (s["alarmas"]["n"], s["alarmas"]["urgentes"], s["alarmas"]["avisos"]) == (2, 1, 1)
        # Las entradas del gestor de ahora, lo mas nuevo primero (el tablon).
        assert [e["titulo"] for e in s["gestor"]["entradas"]] == [
            "Pepe no puede entrar en Biwenger", "El once", "Roberto"], s["gestor"]
        # Datos viejos; la hora de la ultima vuelta buena, intacta.
        assert s["meta"]["generated_at"] == "2026-12-30T01:07:12"
        assert s["meta"]["datos_viejos"] is True and s["cycle"]["stale"] is True
        assert s["la_vuelta_caida"]["codigo"] == 403
        assert s["la_vuelta_caida"]["origen"] == "arbol"
        assert s["meta"]["vuelta_caida"] == s["la_vuelta_caida"]
        # Lo demas del panel, igual.
        base = un_status()
        for k in ("summary", "lineup"):
            assert s[k] == base[k], k
        assert s["meta"]["league_id"] == 1


def test_encendido_no_apila_el_aviso():
    """La vuelta siguiente parte del panel que dejo esta (el de Cloudflare
    lo lleva): un solo aviso, el nuevo."""
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d:
        rutas = _preparar(d)
        _correr(rutas)
        rutas["caida_ruta"].write_text(json.dumps(una_caida(
            hora_utc="2026-12-30T10:07:09Z", seguidas=11)), encoding="utf-8")
        _correr(rutas, ahora=_utc(2026, 12, 30, 10, 7, 40))
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        nuestras = [a for a in s["alarmas"]["alarmas"] if a["tipo"] == "la_vuelta_caida"]
        assert len(nuestras) == 1, nuestras
        assert nuestras[0]["texto"].startswith("La vuelta de las 11:07 "), nuestras[0]["texto"]
        assert "Van 11 vueltas seguidas" in nuestras[0]["texto"]
        assert s["alarmas"]["n"] == 2 and s["meta"]["generated_at"] == "2026-12-30T01:07:12"


def test_encendido_sin_panel_pide_el_de_cloudflare():
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d:
        rutas = _preparar(d, status=False)
        codigo, dice = _correr(rutas, antes=True)
        assert codigo == 0 and rutas["pide"].exists(), dice
        assert not rutas["arbol"].exists() and not rutas["sube"].exists()
        # Lo que deja `wrangler kv key get`, con su letrero delante (y una
        # llave suelta en el letrero, por si acaso).
        rutas["de_kv"].write_text("\n ⛅️ wrangler 4.120.1 {beta}\n───────────────────\n"
                                  + json.dumps(un_status()) + "\n", encoding="utf-8")
        assert _correr(rutas)[0] == 0
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["la_vuelta_caida"]["origen"] == "cloudflare"
        assert s["alarmas"]["alarmas"][0]["texto"].startswith(TEXTO_DE_LAS_10_07)
        assert s["meta"]["generated_at"] == "2026-12-30T01:07:12"
        assert s["summary"] == un_status()["summary"]


def test_encendido_si_cloudflare_no_contesta_no_sube():
    """Sin panel en el arbol y sin el de Cloudflare (red, permiso, formato):
    NO se sube nada. Un minimo subido por un fallo de lectura pisaria el
    panel entero de la ultima vuelta buena, y las vueltas caidas siguientes
    partirian de el."""
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d:
        rutas = _preparar(d, status=False)
        assert _correr(rutas, antes=True)[0] == 0 and rutas["pide"].exists()
        rutas["de_kv"].parent.mkdir(parents=True, exist_ok=True)
        for respuesta in ("✘ [ERROR] A request to the Cloudflare API failed.\n",
                          "\n ⛅️ wrangler 4.120.1\n───────────\n", "", "{roto",
                          '{"otra": "cosa"}', "✘ [ERROR] failed [code: 10009]\n",
                          # Un panel cortado que dice «key not found» dentro.
                          '{"meta": {"nota": "key not found", "saldo": 10009'):
            rutas["de_kv"].write_text(respuesta, encoding="utf-8")
            antes = _foto(d)
            codigo, dice = _correr(rutas)
            assert codigo == 0 and "no se pudo leer el de Cloudflare" in dice, (respuesta, dice)
            assert not rutas["sube"].exists() and not rutas["arbol"].exists(), respuesta
            assert _foto(d) == antes, respuesta
        # Sin preguntar a Cloudflare (sin el fichero), tampoco.
        rutas["de_kv"].unlink()
        assert _correr(rutas)[0] == 0 and not rutas["sube"].exists()


def test_encendido_sin_nada_el_minimo():
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d:
        rutas = _preparar(d, status=False)
        # Cloudflare dice que no tiene la clave (lo que deja `wrangler kv key
        # get` con su letrero): solo entonces, el minimo.
        rutas["de_kv"].parent.mkdir(parents=True, exist_ok=True)
        rutas["de_kv"].write_text("\n ⛅️ wrangler 4.120.1\n───────────\nValue not found\n",
                                  encoding="utf-8")
        rutas["ultima_v10"].parent.mkdir(parents=True, exist_ok=True)
        rutas["ultima_v10"].write_text(json.dumps({"timestamp": "2026-12-30T00:07:12.5+00:00"}),
                                       encoding="utf-8")
        assert _correr(rutas)[0] == 0
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["la_vuelta_caida"]["origen"] == "minimo"
        assert s["meta"]["minimo"] is True and s["summary"] == {}
        # La hora de la ultima vuelta buena, de la foto de V10, en hora de
        # Madrid sin zona (como la escribe el panel).
        assert s["meta"]["generated_at"] == "2026-12-30T01:07:12", s["meta"]
        texto = s["alarmas"]["alarmas"][0]["texto"]
        assert texto.startswith("La vuelta de las 10:07 no pudo entrar en Biwenger (HTTP 403). "
                                "La última vuelta buena fue a las 01:07; sus datos no están "
                                "aquí"), texto
        assert s["gestor"]["n"] == 3 and rutas["sube"].exists()
        # La vuelta caida siguiente lee ESE minimo de Cloudflare: sigue sin
        # datos, y el texto no dice que los haya.
        minimo_de_kv = rutas["arbol"].read_text(encoding="utf-8")
        rutas["arbol"].unlink()
        rutas["de_kv"].write_text(" letrero\n" + minimo_de_kv, encoding="utf-8")
        assert _correr(rutas, ahora=_utc(2026, 12, 30, 10, 7, 40))[0] == 0
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        texto = s["alarmas"]["alarmas"][0]["texto"]
        assert s["la_vuelta_caida"]["origen"] == "cloudflare" and s["meta"]["minimo"] is True
        assert "Los datos son de la última vuelta buena" not in texto, texto
        assert "La última vuelta buena fue a las 01:07; sus datos no están aquí" in texto, texto
        assert len([a for a in s["alarmas"]["alarmas"] if a["tipo"] == "la_vuelta_caida"]) == 1
        # Sin la foto de V10 tampoco: lo dice, y la cabecera queda «sin dato».
        rutas["de_kv"].write_text("Value not found\n", encoding="utf-8")
        rutas["ultima_v10"].unlink()
        rutas["arbol"].unlink()
        _correr(rutas)
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["meta"]["generated_at"] is None
        assert "No hay aquí datos de la última vuelta buena" in s["alarmas"]["alarmas"][0]["texto"]


def test_las_frases_de_otro_dia():
    """Si la caida o la ultima vuelta buena son de otro dia: «desde el 29/12
    a las 01:07», «de la última vuelta buena, del 29/12 a las 01:07» y
    «fue el 29/12 a las 01:07» (no «desde las 29/12 a las...»)."""
    caida = una_caida(desde_utc="2026-12-29T00:07:20Z", seguidas=30)
    ahora = AHORA
    ayer = _utc(2026, 12, 29, 0, 7, 12)
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}):
        texto = M.el_texto(caida, ahora=ahora, ultima_buena=ayer, de_esta_vuelta=True)
        assert texto == ("La vuelta de las 10:07 no pudo entrar en Biwenger (HTTP 403). Los "
                         "datos son de la última vuelta buena, del 29/12 a las 01:07. Biwenger "
                         "dice: «Not allowed». Van 30 vueltas seguidas sin entrar, desde el "
                         "29/12 a las 01:07."), texto
        assert "desde las 29" not in texto and "a las 29" not in texto
        texto = M.el_texto(caida, ahora=ahora, ultima_buena=ayer, de_esta_vuelta=True,
                           minimo=True)
        assert "La última vuelta buena fue el 29/12 a las 01:07; sus datos" in texto, texto
        # El mismo dia, como siempre.
        texto = M.el_texto(una_caida(), ahora=ahora, ultima_buena=_utc(2026, 12, 30, 0, 7),
                           de_esta_vuelta=True, minimo=True)
        assert "La última vuelta buena fue a las 01:07; sus datos" in texto, texto
        assert texto.endswith("Van 10 vueltas seguidas sin entrar, desde las 01:07."), texto


def test_si_el_gestor_no_se_lee_quedan_las_entradas_de_la_base():
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d:
        rutas = _preparar(d)
        rutas["gestor_ruta"].write_text("no es json", encoding="utf-8")
        assert _correr(rutas)[0] == 0
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["gestor"] == un_status()["gestor"], s["gestor"]
        assert s["alarmas"]["alarmas"][0]["tipo"] == "la_vuelta_caida"
        # Sin fichero, lo mismo.
        rutas["gestor_ruta"].unlink()
        _escribir_status(rutas["arbol"])
        assert _correr(rutas)[0] == 0
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["gestor"] == un_status()["gestor"], s["gestor"]


def test_la_caida_de_otra_vuelta_dice_que_se_cayo_antes():
    """Si lo apuntado no es de esta vuelta (la verja o un secreto tumbaron
    la vuelta antes de V10) no se le echa la culpa al login."""
    base = ("La vuelta de las 10:07 se cayó antes de montar el panel (mira el "
            "registro de la vuelta en GitHub). Los datos son de la última "
            "vuelta buena, 01:07.")
    casos = (
        # El libro sigue en caida de otra vuelta reciente: se dice, con su
        # codigo y su cuenta (arreglo de la revision del 30/12: en plena
        # caida, una vuelta que cae antes de V10 no borra el 403 del panel).
        ({**VUELTA}, una_caida(vuelta="52599999999.1"),
         " La última vuelta que llegó a Biwenger (a las 10:07) no pudo entrar (HTTP 403)."
         " Biwenger dijo: «Not allowed». Van 10 vueltas seguidas sin entrar, desde las"
         " 01:07."),
        ({**VUELTA}, una_caida(estado="ok"), ""),
        ({**VUELTA}, None, ""),
        ({"GITHUB_RUN_ID": None}, una_caida(vuelta=None, hora_utc="2026-12-30T07:07:05Z"),
         " La última vuelta que llegó a Biwenger (a las 08:07) no pudo entrar (HTTP 403)."
         " Biwenger dijo: «Not allowed». Van 10 vueltas seguidas sin entrar, desde las"
         " 01:07."),
        # Una caida de hace mas de 6 h, o de antes de la ultima vuelta buena,
        # ya no se cuenta.
        ({**VUELTA}, una_caida(vuelta="52599999999.1", hora_utc="2026-12-30T03:07:00Z"), ""),
        ({**VUELTA}, una_caida(vuelta="52599999999.1", hora_utc="2026-12-29T23:07:00Z",
                               desde_utc="2026-12-29T22:07:00Z"), ""),
        # Sin codigo (sin respuesta), lo que se sabe.
        ({**VUELTA}, una_caida(vuelta="52599999999.1", codigo=None, mensaje="ConnectionError",
                               seguidas=1),
         " La última vuelta que llegó a Biwenger (a las 10:07) no pudo entrar (sin"
         " respuesta: ConnectionError)."),
    )
    for entorno, caida, cola in casos:
        with _Entorno(**{**LIMPIO, ENV: "1", **entorno}), tempfile.TemporaryDirectory() as d:
            rutas = _preparar(d, caida=caida if caida is not None else False)
            assert _correr(rutas)[0] == 0
            s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
            texto = s["alarmas"]["alarmas"][0]["texto"]
            assert texto == base + cola, (caida, texto)
            assert s["la_vuelta_caida"]["en_el_login"] is False
    # Fuera de Actions, la de hace 3 minutos si es de esta vuelta.
    with _Entorno(**{**LIMPIO, ENV: "1"}), tempfile.TemporaryDirectory() as d:
        rutas = _preparar(d, caida=una_caida(vuelta=None, seguidas=1))
        _correr(rutas)
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        texto = s["alarmas"]["alarmas"][0]["texto"]
        assert texto == TEXTO_DE_LAS_10_07 + " Biwenger dice: «Not allowed».", texto


# ------------------------------------------------------------------
# 5. EL LIBRO DE LA VUELTA CAIDA
# ------------------------------------------------------------------

def test_la_vuelta_caida_desde_y_seguidas():
    with tempfile.TemporaryDirectory() as d, _la_vuelta_de_verdad():
        ruta = Path(d) / "la_vuelta_caida.json"
        with _Entorno(**{**LIMPIO, ENV: "1", "GITHUB_RUN_ID": "100"}):
            f1 = M.apuntar_la_caida("login", 403, "Not allowed", ruta=ruta,
                                    ahora=_utc(2026, 12, 30, 0, 7, 20))
            assert f1["seguidas"] == 1 and f1["vuelta"] == "100.1"
            assert f1["hora_madrid"] == "2026-12-30T01:07:20+01:00"
            assert f1["hora_utc"] == f1["desde_utc"] == "2026-12-30T00:07:20Z"
            # La misma vuelta de GitHub, otra vez (el siguiente que llame al
            # login lo reintenta): no cuenta como otra vuelta.
            f1b = M.apuntar_la_caida("login", 403, "Not allowed", ruta=ruta,
                                     ahora=_utc(2026, 12, 30, 0, 8))
            assert f1b["seguidas"] == 1 and f1b["intentos_en_la_vuelta"] == 2
        for n, run in enumerate(("101", "102"), start=2):
            with _Entorno(**{**LIMPIO, ENV: "1", "GITHUB_RUN_ID": run}):
                f = M.apuntar_la_caida("login", 403, "Not allowed", ruta=ruta,
                                       ahora=_utc(2026, 12, 30, n, 7, 9))
                assert f["seguidas"] == n and f["desde_utc"] == "2026-12-30T00:07:20Z", f
        # Un reintento de la misma vuelta (otro intento) si cuenta.
        with _Entorno(**{**LIMPIO, ENV: "1", "GITHUB_RUN_ID": "102", "GITHUB_RUN_ATTEMPT": "2"}):
            f = M.apuntar_la_caida("login", 403, "Not allowed", ruta=ruta,
                                   ahora=_utc(2026, 12, 30, 2, 30))
            assert f["seguidas"] == 4 and f["vuelta"] == "102.2"
        guardado = json.loads(ruta.read_text(encoding="utf-8"))
        assert guardado == f
        with _Entorno(**{**LIMPIO, ENV: "1"}):
            ok = M.apuntar_que_entra(ruta=ruta, ahora=_utc(2026, 12, 30, 3, 7))
            assert ok["estado"] == "ok" and ok["ultima_caida"]["seguidas"] == 4
            assert ok["ultima_caida"]["desde_madrid"] == "2026-12-30T01:07:20+01:00"
            assert ok["ultima_caida"]["hasta_utc"] == "2026-12-30T02:30:00Z"
            antes = ruta.read_bytes()
            # Ya en ok: no se reescribe (seria un commit por vuelta).
            assert M.apuntar_que_entra(ruta=ruta, ahora=_utc(2026, 12, 30, 4, 7)) is None
            assert ruta.read_bytes() == antes
            # La siguiente caida empieza de cero.
            f = M.apuntar_la_caida("login", 500, "x", ruta=ruta, ahora=_utc(2026, 12, 31, 9))
            assert f["seguidas"] == 1 and f["desde_utc"] == "2026-12-31T09:00:00Z"
        # Sin caida apuntada, un login bueno no crea nada.
        with _Entorno(**{**LIMPIO, ENV: "1"}):
            otra = Path(d) / "otra" / "la_vuelta_caida.json"
            assert M.apuntar_que_entra(ruta=otra) is None and not otra.exists()


def test_una_caida_vieja_empieza_de_cero():
    """Un libro en `caida` de hace mas de 6 h (se apago el interruptor a
    media caida y se encendio dias despues) no se sigue contando."""
    with tempfile.TemporaryDirectory() as d, _la_vuelta_de_verdad():
        ruta = Path(d) / "la_vuelta_caida.json"
        with _Entorno(**{**LIMPIO, ENV: "1", "GITHUB_RUN_ID": "200"}):
            for horas, seguida in ((5.9, True), (6.0, True), (6.1, False), (72, False)):
                ruta.write_text(json.dumps(una_caida()), encoding="utf-8")
                ahora = _utc(2026, 12, 30, 9, 7, 5) + timedelta(hours=horas)
                f = M.apuntar_la_caida("login", 403, "Not allowed", ruta=ruta, ahora=ahora)
                if seguida:
                    assert f["seguidas"] == 11 and f["desde_utc"] == "2026-12-30T00:07:20Z", f
                else:
                    assert f["seguidas"] == 1 and f["desde_utc"] == f["hora_utc"], (horas, f)
                    assert f["intentos_en_la_vuelta"] == 1
            # Una caida sin hora que se lea, tambien de cero.
            ruta.write_text(json.dumps(una_caida(hora_utc="no")), encoding="utf-8")
            f = M.apuntar_la_caida("login", 403, "x", ruta=ruta, ahora=AHORA)
            assert f["seguidas"] == 1, f


# ------------------------------------------------------------------
# 5b. SOLO LA VUELTA DE VERDAD APUNTA (arreglo del 30/12)
# ------------------------------------------------------------------
#
#     La verja de produccion corre ANTES de V10, en el mismo arbol y con
#     los mismos interruptores. Su sonda `medir_un_ciclo` (por
#     `test_peticiones_v1`) hace un login de mentira que sale bien; con el
#     libro en `caida` lo ponia en `ok`, la verja salia roja («escribe en
#     los libros de Pepe») y V10 no corria. Ahora el libro solo lo toca la
#     vuelta de V10 (`esta_es_la_vuelta`, en su `__main__`), y la sonda,
#     por si acaso, lo lleva a su carpeta temporal.

LA_CAIDA_EN_EL_LIBRO = json.dumps(una_caida(), ensure_ascii=False, indent=2) + "\n"

# El que corta la red en la verja (`VERJA_SIN_RED`, con el `sitecustomize`
# de scripts/vigila_data). La sonda corre los colectores, y el del
# calendario de LaLiga sale a la web si la sesion de mentira no lo tapa: aqui
# nunca, ni dentro ni fuera de la verja.
VIGILA_DATA = RAIZ / "scripts" / "vigila_data"


@contextlib.contextmanager
def _sin_red_y_en(carpeta):
    """Corta la red de este proceso (solo deja la propia maquina, como el
    vigilante de la verja) y trabaja en `carpeta`, para que ninguna ruta
    relativa caiga en el `data/` de verdad. Luego lo deja todo como estaba."""
    import socket
    locales = {"127.0.0.1", "::1", "localhost", "0.0.0.0"}
    viejos = (socket.socket.connect, socket.socket.connect_ex, os.getcwd())

    def _corta(real):
        def g(self, direccion):
            if isinstance(direccion, tuple) and direccion and str(direccion[0]) not in locales:
                raise OSError(f"esta prueba no sale a la red ({direccion[0]})")
            return real(self, direccion)
        return g

    try:
        socket.socket.connect = _corta(viejos[0])
        socket.socket.connect_ex = _corta(viejos[1])
        os.chdir(carpeta)
        yield
    finally:
        os.chdir(viejos[2])
        socket.socket.connect, socket.socket.connect_ex = viejos[0], viejos[1]


def test_un_login_que_no_es_la_vuelta_no_toca_el_libro():
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d, \
            _la_vuelta_de_verdad(False):
        with _el_libro_en(Path(d) / "la_vuelta_caida.json") as libro:
            libro.write_text(LA_CAIDA_EN_EL_LIBRO, encoding="utf-8")
            antes = libro.read_bytes()
            error, _, _ = _login({"codigo": 200, "razon": "OK",
                                  "cuerpo": _cuerpo(token="token-de-mentira")})
            assert error is None and libro.read_bytes() == antes
            error, dice, _ = _login({"codigo": 403, "razon": "Forbidden",
                                     "cuerpo": _cuerpo(message="Not allowed")})
            assert type(error) is requests.exceptions.HTTPError
            assert dice == "Biwenger no deja entrar: HTTP 403 «Not allowed»\n", dice
            assert libro.read_bytes() == antes
            assert M.apuntar_que_entra() is None and M.apuntar_la_caida("login", 403, "x") is None
            assert libro.read_bytes() == antes
            libro.unlink()
            _login({"lanza": "conexion"})
            assert not libro.exists()
    # Nadie ha marcado este proceso (la verja corre cada guardia aparte).
    assert M.ES_LA_VUELTA is False


def test_solo_el_main_de_v10_marca_la_vuelta():
    """`esta_es_la_vuelta()` va en el bloque `if __name__ == "__main__"` de
    V10 (lo que corre `python -m src.v10_full_autonomous_live` en el YAML),
    antes de `main()`, y en ningun otro sitio: importar V10 no marca nada."""
    import ast
    v10 = RAIZ / "src" / "v10_full_autonomous_live.py"
    arbol = ast.parse(v10.read_text(encoding="utf-8"))
    bloques = [n for n in arbol.body if isinstance(n, ast.If)
               and "__main__" in ast.unparse(n.test)]
    assert len(bloques) == 1, len(bloques)
    dentro = ast.unparse(bloques[0])
    assert "esta_es_la_vuelta()" in dentro, dentro
    assert dentro.index("esta_es_la_vuelta()") < dentro.index("SystemExit(main())"), dentro
    fuera = ast.unparse(ast.Module(body=[n for n in arbol.body if n is not bloques[0]],
                                   type_ignores=[]))
    assert "esta_es_la_vuelta" not in fuera
    import re
    llamada = re.compile(r"esta_es_la_vuelta\s*\(")
    llaman = sorted(
        f.relative_to(RAIZ).as_posix()
        for carpeta in ("src", "scripts") for f in (RAIZ / carpeta).rglob("*.py")
        if llamada.search(f.read_text(encoding="utf-8", errors="ignore"))
        and not f.name.startswith("test_")
        and f.name != "el_panel_si_cae_la_vuelta.py")
    assert llaman == ["src/v10_full_autonomous_live.py"], llaman
    # Y marcar no lee ni escribe nada: solo la marca.
    with _la_vuelta_de_verdad(False):
        M.esta_es_la_vuelta()
        assert M.ES_LA_VUELTA is True
    assert M.ES_LA_VUELTA is False


def test_la_sonda_de_la_verja_no_toca_el_libro():
    """Encendido, con el libro en `caida` y AUNQUE el proceso estuviera
    marcado como la vuelta, `medir_un_ciclo` (la sonda de
    `test_peticiones_v1`) deja el libro igual byte a byte: lo lleva a su
    carpeta temporal y luego lo devuelve."""
    from scripts.contar_peticiones_del_ciclo import medir_un_ciclo
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d, \
            tempfile.TemporaryDirectory() as fuera, _la_vuelta_de_verdad():
        with _el_libro_en(Path(d) / "la_vuelta_caida.json") as libro:
            libro.write_text(LA_CAIDA_EN_EL_LIBRO, encoding="utf-8")
            antes = libro.read_bytes()
            with contextlib.redirect_stdout(io.StringIO()), _sin_red_y_en(fuera):
                medido = medir_un_ciclo()
            assert medido["total"] > 0, medido
            assert libro.read_bytes() == antes
            assert M.LA_VUELTA_CAIDA == libro, M.LA_VUELTA_CAIDA
            assert _foto(d) == {"la_vuelta_caida.json": hashlib.sha256(antes).hexdigest()}


def test_la_verja_de_produccion_no_toca_el_libro():
    """Como en produccion: `test_peticiones_v1` corrido como lo corre la
    verja (`python -m`, un proceso aparte, sin marcar), encendido y con el
    libro en `caida` en su ruta relativa de verdad (data/telemetry/, aqui
    bajo una carpeta temporal que hace de raiz). Sale verde y el libro
    queda igual byte a byte."""
    with tempfile.TemporaryDirectory() as d:
        libro = Path(d) / M.LA_VUELTA_CAIDA
        libro.parent.mkdir(parents=True)
        libro.write_text(LA_CAIDA_EN_EL_LIBRO, encoding="utf-8")
        antes = libro.read_bytes()
        # Como la verja: sin proxies, con su vigilante que corta la red
        # (`VERJA_SIN_RED` y su `sitecustomize` delante en PYTHONPATH), el
        # vigilante de data/ puesto (`BORDALAS_VIGILA_DATA`: lo que el hijo
        # escriba lo dice en su stderr, que aqui se mira, porque la verja
        # solo ve el de esta prueba) y la raiz del repo para los imports.
        entorno = {k: v for k, v in os.environ.items()
                   if k not in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                                "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY",
                                "http_proxy", "https_proxy", "all_proxy")}
        entorno.update({ENV: "1", "VERJA_SIN_RED": "1", "BORDALAS_VIGILA_DATA": "1",
                        "PYTHONPATH": os.pathsep.join((str(VIGILA_DATA), str(RAIZ)))})
        r = subprocess.run([sys.executable, "-m", "src.analysis.test_peticiones_v1"], cwd=d,
                           env=entorno, capture_output=True, text=True, timeout=300)
        assert r.returncode == 0, (r.returncode, r.stdout[-2000:], r.stderr[-2000:])
        assert libro.read_bytes() == antes
        # Y el hijo no ha escrito en el data/ de verdad (el del repo): el
        # vigilante lo diria con su marca.
        de_verdad = str(RAIZ.resolve() / "data") + os.sep
        escritos = [linea.split("VIGILANTE-ESCRIBE:", 1)[1].strip()
                    for linea in r.stderr.splitlines() if "VIGILANTE-ESCRIBE:" in linea]
        assert not [e for e in escritos
                    if os.path.realpath(e).startswith(de_verdad)], escritos


# ------------------------------------------------------------------
# 6. NUNCA FALLA
# ------------------------------------------------------------------

def test_nunca_falla():
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d:
        rutas = _preparar(d)
        viejo = M.el_panel

        def revienta(*a, **k):
            raise ZeroDivisionError("de mentira")

        try:
            M.el_panel = revienta
            codigo, dice = _correr(rutas)
        finally:
            M.el_panel = viejo
        assert codigo == 0 and "no se pudo (ZeroDivisionError" in dice, dice
        assert not rutas["sube"].exists(), "sin panel nuevo no se sube"
        assert json.loads(rutas["arbol"].read_text(encoding="utf-8")) == un_status()
        # Basura por todas partes: un panel que es una lista, un libro roto
        # y un panel del gestor ilegible. Sale 0; sin respuesta de
        # Cloudflare no sube nada, y con «no lo tengo» monta el minimo.
        rutas["arbol"].write_text("[1, 2]", encoding="utf-8")
        rutas["caida_ruta"].write_text("{roto", encoding="utf-8")
        rutas["gestor_ruta"].write_text("no es json", encoding="utf-8")
        assert _correr(rutas)[0] == 0
        assert rutas["arbol"].read_text(encoding="utf-8") == "[1, 2]"
        assert not rutas["sube"].exists()
        rutas["de_kv"].parent.mkdir(parents=True, exist_ok=True)
        rutas["de_kv"].write_text("Value not found", encoding="utf-8")
        assert _correr(rutas)[0] == 0
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["la_vuelta_caida"]["origen"] == "minimo"
        assert s["gestor"]["ok"] is False and s["alarmas"]["urgentes"] == 1
        # Apuntar en un sitio imposible (una carpeta): None, sin lanzar y
        # sin dejar el fichero a medias.
        carpeta = Path(d) / "una_carpeta"
        carpeta.mkdir()
        with contextlib.redirect_stdout(io.StringIO()), _la_vuelta_de_verdad():
            assert M.apuntar_la_caida("login", 403, "x", ruta=carpeta) is None
        assert carpeta.is_dir() and not (Path(d) / "una_carpeta.tmp").exists()
        # `main`, con lo que reviente dentro, 0.
        viejo_correr = M.correr
        try:
            M.correr = revienta
            assert M.main(["--antes"]) == 0 and M.main([]) == 0
        finally:
            M.correr = viejo_correr
    # Y apagado, con lo que sea, 0 (sin tocar nada: no hay rutas de prueba).
    with _Entorno(**{**LIMPIO, ENV: None}):
        assert M.main(["--lo-que-sea"]) == 0 and M.main(["--antes"]) == 0


# ------------------------------------------------------------------
# 7. LA LINEA DEL LOGIN, SIN CREDENCIALES
# ------------------------------------------------------------------

def _login(estado):
    """El login contra un Biwenger de mentira: (excepcion, salida, llamadas)."""
    llamadas = []
    salida = io.StringIO()
    with _biwenger_de_mentira(estado, llamadas), contextlib.redirect_stdout(salida):
        c = C.BiwengerClient()
        try:
            c.login()
            error = None
        except BaseException as e:   # noqa: BLE001
            error = e
    return error, salida.getvalue(), llamadas


def _cuerpo(**datos):
    return json.dumps(datos).encode()


def test_la_linea_del_login_no_lleva_credenciales():
    for v in (None, "1"):
        with _Entorno(**{**LIMPIO, ENV: v}), tempfile.TemporaryDirectory() as d, \
                _la_vuelta_de_verdad():
            with _el_libro_en(Path(d) / "la_vuelta_caida.json"):
                error, dice, llamadas = _login({"codigo": 403, "razon": "Forbidden",
                                                "cuerpo": _cuerpo(status=403, message="Not allowed")})
                # La de siempre: HTTPError de requests, con su texto.
                assert type(error) is requests.exceptions.HTTPError, error
                assert str(error) == ("403 Client Error: Forbidden for url: "
                                      "https://biwenger.as.com/api/v2/auth/login")
                assert dice == "Biwenger no deja entrar: HTTP 403 «Not allowed»\n", dice
                # Lo que se mando si llevaba las credenciales (el espia lo ve)...
                assert llamadas[0][3] == {"email": USUARIO, "password": CLAVE}
                # ...y lo que se dice no.
                mensaje = f"No: {USUARIO} con {CLAVE} y otro@correo.es " + "z" * 400
                error, dice, _ = _login({"codigo": 401, "razon": "Unauthorized",
                                         "cuerpo": _cuerpo(message=mensaje)})
                assert type(error) is requests.exceptions.HTTPError
                assert USUARIO not in dice and CLAVE not in dice and "@" not in dice, dice
                assert "pepe.de.mentira" not in dice and "correo.es" not in dice, dice
                linea = dice.strip()
                assert linea.startswith("Biwenger no deja entrar: HTTP 401 «No: *** con *** y *** ")
                interior = linea[linea.index("«") + 1:linea.rindex("»")]
                assert len(interior) == 200, len(interior)
                # Sin JSON, la razon HTTP; sin razon, «sin mensaje».
                _, dice, _ = _login({"codigo": 503, "razon": "Service Unavailable",
                                     "cuerpo": b"<html>no</html>"})
                assert dice == "Biwenger no deja entrar: HTTP 503 «Service Unavailable»\n", dice
                _, dice, _ = _login({"codigo": 500, "razon": None, "cuerpo": b""})
                assert dice == "Biwenger no deja entrar: HTTP 500 «sin mensaje»\n", dice
                # Un login bueno no dice nada nuevo.
                error, dice, _ = _login({"codigo": 200, "razon": "OK",
                                         "cuerpo": _cuerpo(token="token-de-mentira")})
                assert error is None and dice == "", (error, dice)
                # El libro (encendido) tampoco lleva credenciales.
                libro = Path(d) / "la_vuelta_caida.json"
                if v is None:
                    assert not libro.exists()
                else:
                    texto = libro.read_text(encoding="utf-8")
                    assert USUARIO not in texto and CLAVE not in texto
                    assert "token-de-mentira" not in texto


def test_la_contraseña_se_tacha_aunque_sea_corta_o_con_espacios():
    """Se tacha sobre el texto crudo, antes de juntar los espacios, otra
    vez con los espacios juntados, y sea cual sea su largo."""
    casos = (
        # (contraseña, lo que devuelve Biwenger)
        ("k9", "La clave k9 no vale"),
        ("ab  cd\tef", "La clave ab  cd\tef no vale"),
        ("ab  cd\tef", "La clave ab cd ef no vale"),
        ("x  y", "Usa x  y otra vez"),
    )
    for clave, mensaje in casos:
        for v in (None, "1"):
            with _Entorno(**{**LIMPIO, ENV: v, "BIWENGER_PASSWORD": clave}), \
                    tempfile.TemporaryDirectory() as d, _la_vuelta_de_verdad():
                with _el_libro_en(Path(d) / "la_vuelta_caida.json") as libro:
                    error, dice, llamadas = _login({"codigo": 401, "razon": "Unauthorized",
                                                    "cuerpo": _cuerpo(message=mensaje)})
                    assert type(error) is requests.exceptions.HTTPError
                    assert llamadas[0][3]["password"] == clave
                    junta = " ".join(clave.split())
                    assert clave not in dice and junta not in dice, (clave, dice)
                    assert "***" in dice, dice
                    if v:
                        texto = json.loads(libro.read_text(encoding="utf-8"))["mensaje"]
                        assert clave not in texto and junta not in texto, texto
    # Directo: el mas largo primero (uno dentro de otro) y sin vacios.
    assert C._tachado("u=pepe1234 p=pepe", ("pepe", "pepe1234", "", None)) == "u=*** p=***"


def test_el_login_apunta_la_caida_sin_tapar_la_excepcion():
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d, \
            _la_vuelta_de_verdad():
        with _el_libro_en(Path(d) / "la_vuelta_caida.json") as libro:
            error, _, _ = _login({"codigo": 403, "razon": "Forbidden",
                                  "cuerpo": _cuerpo(status=403, message="Not allowed")})
            assert type(error) is requests.exceptions.HTTPError
            f = json.loads(libro.read_text(encoding="utf-8"))
            assert (f["estado"], f["paso"], f["codigo"], f["mensaje"], f["seguidas"]) == \
                ("caida", "login", 403, "Not allowed", 1), f
            assert f["vuelta"] == "52600000001.1"
            # Sin red: se apunta sin codigo y sube la misma excepcion.
            libro.unlink()
            error, dice, _ = _login({"lanza": "conexion"})
            assert type(error) is requests.ConnectionError and str(error) == "de mentira"
            f = json.loads(libro.read_text(encoding="utf-8"))
            assert (f["codigo"], f["mensaje"]) == (None, "ConnectionError"), f
            assert dice == "", dice
            # Si apuntar revienta, la excepcion que sube es la de Biwenger.
            viejo = M.apuntar_la_caida

            def revienta(*a, **k):
                raise ZeroDivisionError("de mentira")

            try:
                M.apuntar_la_caida = revienta
                error, dice, _ = _login({"codigo": 403, "razon": "Forbidden",
                                         "cuerpo": _cuerpo(message="Not allowed")})
                assert type(error) is requests.exceptions.HTTPError, error
                assert "Biwenger no deja entrar: HTTP 403" in dice
                error, _, _ = _login({"lanza": "tiempo"})
                assert type(error) is requests.Timeout, error
            finally:
                M.apuntar_la_caida = viejo
            # Un 429 que no cede no es una vuelta caida (V10 se retira con 0
            # y el job sale verde): sube la misma excepcion y no se apunta.
            antes = libro.read_bytes()
            viejo_contador = P.CONTADOR
            try:
                P.CONTADOR = P.Contador()
                error, dice, llamadas = _login({"codigo": 429, "razon": "Too Many Requests",
                                                "cuerpo": b""})
            finally:
                P.CONTADOR = viejo_contador
            assert type(error) is P.LimiteDePeticiones, error
            assert len(llamadas) == P.REINTENTOS_429 + 1, llamadas
            assert libro.read_bytes() == antes
            # Un login bueno solo (el token) ya NO lo pone en ok: entrar es
            # login, cuenta y liga (arreglo de la revision del 30/12).
            antes = libro.read_bytes()
            error, _, _ = _login({"codigo": 200, "razon": "OK",
                                  "cuerpo": _cuerpo(token="token-de-mentira")})
            assert error is None
            assert libro.read_bytes() == antes
            # Login, cuenta y liga buenos: ok.
            error, _, _ = _entrar({"/auth/login": BUEN_LOGIN, "/account": BUENA_CUENTA})
            assert error is None, error
            f = json.loads(libro.read_text(encoding="utf-8"))
            assert f["estado"] == "ok" and f["ultima_caida"]["mensaje"] == "ConnectionError", f


LIGA_DE_MENTIRA = "2165477"
BUEN_LOGIN = {"codigo": 200, "razon": "OK", "cuerpo": _cuerpo(token="token-de-mentira")}
BUENA_CUENTA = {"codigo": 200, "razon": "OK", "cuerpo": _cuerpo(status=200, data={
    "leagues": [{"id": int(LIGA_DE_MENTIRA), "name": "Liga de mentira", "user": {"id": 5}}]})}
CUENTA_CERRADA = {"codigo": 403, "razon": "Forbidden",
                  "cuerpo": _cuerpo(status=403, message="Not allowed")}


@contextlib.contextmanager
def _biwenger_por_url(estados, llamadas):
    """Como `_biwenger_de_mentira`, pero cada URL contesta lo suyo (por el
    final de la ruta); lo que no esta, 404."""
    viejo, viejo_sleep = requests.Session.request, P.time.sleep

    def falso(self, method, url, **kw):
        llamadas.append([method, url, sorted(kw), kw.get("json")])
        for final, estado in estados.items():
            if url.split("?")[0].endswith(final):
                if "lanza" in estado:
                    raise (requests.ConnectionError if estado["lanza"] == "conexion"
                           else requests.Timeout)("de mentira")
                return la_respuesta(estado, url)
        return la_respuesta({"codigo": 404, "razon": "Not Found", "cuerpo": b""}, url)

    try:
        requests.Session.request = falso
        P.time.sleep = lambda s: None
        yield
    finally:
        requests.Session.request, P.time.sleep = viejo, viejo_sleep


def _entrar(estados):
    """Login y `select_league` (lo que hace `cliente_del_ciclo`) contra un
    Biwenger que contesta por URL: (excepcion, salida, llamadas)."""
    llamadas = []
    salida = io.StringIO()
    with _biwenger_por_url(estados, llamadas), contextlib.redirect_stdout(salida), \
            _Entorno(BIWENGER_LEAGUE_ID=LIGA_DE_MENTIRA):
        c = C.BiwengerClient()
        try:
            c.login()
            c.select_league()
            error = None
        except BaseException as e:   # noqa: BLE001
            error = e
    return error, salida.getvalue(), llamadas


@contextlib.contextmanager
def _el_reloj_del_libro_en(fijo):
    """El cliente apunta sin pasar la hora (`M._utc()` mira el reloj de
    verdad). Aqui esa hora es `fijo`: si no, la caida fija del libro
    (30/12 09:07 UTC) pasaria a vieja a las 6 h y la prueba cambiaria de
    color con el reloj. Luego lo deja como estaba."""
    real = M._utc
    M._utc = lambda t=None: real(fijo if t is None else t)
    try:
        yield
    finally:
        M._utc = real


def test_entrar_es_login_y_cuenta():
    """Si Biwenger deja hacer login pero cierra GET /account, la vuelta cae
    igual: se dice la misma linea, se apunta la caida (paso «cuenta») y el
    libro NO se pone en ok. Que se entra se apunta al final de
    `select_league`, con la liga elegida."""
    # Una hora despues de la caida del libro, en la misma vuelta de GitHub.
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d, \
            _la_vuelta_de_verdad(), _el_reloj_del_libro_en(_utc(2026, 12, 30, 10, 7, 5)):
        with _el_libro_en(Path(d) / "la_vuelta_caida.json") as libro:
            libro.write_text(LA_CAIDA_EN_EL_LIBRO, encoding="utf-8")
            error, dice, llamadas = _entrar({"/auth/login": BUEN_LOGIN,
                                             "/account": CUENTA_CERRADA})
            assert type(error) is requests.exceptions.HTTPError, error
            assert str(error).startswith("403 Client Error: Forbidden for url: "), error
            assert dice == "Biwenger no deja entrar: HTTP 403 «Not allowed»\n", dice
            assert [ll[1].rsplit("/", 1)[-1] for ll in llamadas] == ["login", "account"]
            f = json.loads(libro.read_text(encoding="utf-8"))
            assert (f["estado"], f["paso"], f["codigo"], f["mensaje"]) == \
                ("caida", "cuenta", 403, "Not allowed"), f
            # La misma vuelta de GitHub que la caida del libro: no cuenta otra.
            assert f["seguidas"] == 10 and f["intentos_en_la_vuelta"] == 2, f
            # Sin respuesta en la cuenta: el nombre del error, sin linea.
            libro.unlink()
            error, dice, _ = _entrar({"/auth/login": BUEN_LOGIN, "/account": {"lanza": "tiempo"}})
            assert type(error) is requests.Timeout and dice == "", (error, dice)
            f = json.loads(libro.read_text(encoding="utf-8"))
            assert (f["paso"], f["codigo"], f["mensaje"]) == ("cuenta", None, "Timeout"), f
            # Todo bueno: ok, con la ultima caida dentro.
            error, dice, _ = _entrar({"/auth/login": BUEN_LOGIN, "/account": BUENA_CUENTA})
            assert error is None and dice == "", (error, dice)
            f = json.loads(libro.read_text(encoding="utf-8"))
            assert f["estado"] == "ok" and f["ultima_caida"]["paso"] == "cuenta", f
            # Si la liga no esta en la cuenta, no se ha entrado: no se pone ok.
            libro.write_text(LA_CAIDA_EN_EL_LIBRO, encoding="utf-8")
            antes = libro.read_bytes()
            otra = {**BUENA_CUENTA, "cuerpo": _cuerpo(status=200, data={
                "leagues": [{"id": 1, "name": "Otra", "user": {"id": 5}}]})}
            error, _, _ = _entrar({"/auth/login": BUEN_LOGIN, "/account": otra})
            assert type(error) is RuntimeError and libro.read_bytes() == antes, error
    # Apagado: la misma excepcion, la misma linea (solo el texto del log) y
    # ni un fichero.
    for v in (None, "0"):
        with _Entorno(**{**LIMPIO, ENV: v, **VUELTA}), tempfile.TemporaryDirectory() as d, \
                _la_vuelta_de_verdad():
            with _el_libro_en(Path(d) / "la_vuelta_caida.json"):
                error, dice, llamadas = _entrar({"/auth/login": BUEN_LOGIN,
                                                 "/account": CUENTA_CERRADA})
                assert type(error) is requests.exceptions.HTTPError, error
                assert dice == "Biwenger no deja entrar: HTTP 403 «Not allowed»\n", dice
                assert len(llamadas) == 2
                error, _, _ = _entrar({"/auth/login": BUEN_LOGIN, "/account": BUENA_CUENTA})
                assert error is None
            assert _foto(d) == {}, _foto(d)


def test_si_se_enciende_con_la_caida_en_marcha():
    """Encendido el 31/12 con el 403 desde el 30/12 01:07: el libro empieza a
    contar en la primera vuelta con el interruptor. El aviso no dice «desde
    las 10:07» como si la caida empezara ahi (choca con la ultima vuelta
    buena, del 30/12 00:17): dice que no entra desde la ultima vuelta buena
    y desde cuando cuenta el aviso."""
    with tempfile.TemporaryDirectory() as d, _la_vuelta_de_verdad():
        ruta = Path(d) / "la_vuelta_caida.json"
        with _Entorno(**{**LIMPIO, ENV: "1", "GITHUB_RUN_ID": "1"}):
            M.apuntar_la_caida("login", 403, "Not allowed", ruta=ruta,
                               ahora=_utc(2026, 12, 31, 9, 7))
        with _Entorno(**{**LIMPIO, ENV: "1", "GITHUB_RUN_ID": "2"}):
            M.apuntar_la_caida("login", 403, "Not allowed", ruta=ruta,
                               ahora=_utc(2026, 12, 31, 10, 7))
            caida = json.loads(ruta.read_text(encoding="utf-8"))
            assert caida["seguidas"] == 2
            base = {"meta": {"generated_at": "2026-12-30T00:17:35"}}
            ultima = M.la_ultima_buena(base)
            s = M.el_panel(base, caida=caida, ahora=_utc(2026, 12, 31, 10, 7, 30), gestor={},
                           origen="arbol", ultima_buena=ultima)
        texto = s["la_vuelta_caida"]["texto"]
        assert texto == ("La vuelta de las 11:07 no pudo entrar en Biwenger (HTTP 403). Los datos "
                         "son de la última vuelta buena, del 30/12 a las 00:17. Biwenger dice: "
                         "«Not allowed». No entra desde la última vuelta buena (este aviso "
                         "cuenta desde las 10:07: 2 vueltas seguidas)."), texto
        assert "Van 2 vueltas seguidas sin entrar" not in texto
        # Con una sola vuelta contada, lo mismo en singular.
        texto = M.el_texto({**caida, "seguidas": 1, "desde_utc": caida["hora_utc"]},
                           ahora=_utc(2026, 12, 31, 10, 7, 30), ultima_buena=ultima,
                           de_esta_vuelta=True)
        assert texto.endswith("(este aviso cuenta desde las 11:07: 1 vuelta)."), texto
        # Si el libro vio el principio (la ultima buena, una vuelta antes que
        # `desde`), la cuenta de siempre.
        texto = M.el_texto(caida, ahora=_utc(2026, 12, 31, 10, 7, 30),
                           ultima_buena=_utc(2026, 12, 31, 8, 7), de_esta_vuelta=True)
        assert texto.endswith("Van 2 vueltas seguidas sin entrar, desde las 10:07."), texto
        # La frontera: 3,5 h entre la ultima buena y `desde`, la de siempre;
        # un minuto mas, la otra.
        desde = _utc(2026, 12, 31, 9, 7)
        for antes, dice in ((timedelta(hours=3.5), "Van 2 vueltas seguidas"),
                            (timedelta(hours=3.5, minutes=1), "No entra desde la última")):
            texto = M.el_texto(caida, ahora=_utc(2026, 12, 31, 10, 7, 30),
                               ultima_buena=desde - antes, de_esta_vuelta=True)
            assert dice in texto, (antes, texto)


# ------------------------------------------------------------------
# 8. EL PASO DEL YAML
# ------------------------------------------------------------------

def _paso(texto: str, nombre: str) -> str:
    """El texto de un paso `- name: <nombre>` hasta el siguiente paso."""
    lineas = texto.splitlines()
    for i, linea in enumerate(lineas):
        if linea.strip() == f"- name: {nombre}":
            fin = i + 1
            while fin < len(lineas) and not lineas[fin].strip().startswith("- name:"):
                fin += 1
            return "\n".join(lineas[i:fin])
    raise AssertionError(f"no hay paso «{nombre}»")


def _la_subida(paso: str) -> str:
    """Las lineas del `npx ... kv key put ... --remote` de un paso."""
    lineas = paso.splitlines()
    i = next(n for n, l in enumerate(lineas) if "kv key put" in l)
    j = next(n for n in range(i, len(lineas)) if lineas[n].strip() == "--remote")
    return "\n".join(l.strip() for l in lineas[i:j + 1])


def _el_cuerpo(paso: str) -> str:
    """El `run: |` de un paso, sin la sangria."""
    lineas = paso.splitlines()
    i = next(n for n, l in enumerate(lineas) if l.strip() == "run: |")
    cuerpo = [l for l in lineas[i + 1:] if not l.strip().startswith("#")]
    while cuerpo and not cuerpo[-1].strip():
        cuerpo.pop()
    return textwrap.dedent("\n".join(cuerpo)) + "\n"


def test_el_paso_del_yaml():
    yaml = YAML.read_text(encoding="utf-8")
    nombre = "El panel si cae la vuelta"
    paso = _paso(yaml, nombre)
    # Justo despues de V10: el siguiente paso de V10 es este.
    v10 = yaml.index("- name: Run Bordalas V10 PRODUCTION")
    siguiente = yaml.index("- name:", v10 + 10)
    assert yaml[siguiente:].startswith(f"- name: {nombre}\n"), yaml[siguiente:siguiente + 60]
    assert yaml.index(f"- name: {nombre}") < yaml.index("- name: Build Sala de Operaciones telemetry")
    assert "if: ${{ failure() }}" in paso, paso
    assert "continue-on-error: true" in paso, paso
    # Con tope: un wrangler colgado no se come el job ni «Guardar los libros».
    assert "timeout-minutes: 4" in paso, paso
    assert "python -m src.telemetry.el_panel_si_cae_la_vuelta --antes || true" in paso
    assert "python -m src.telemetry.el_panel_si_cae_la_vuelta || true" in paso
    # La subida, letra a letra la de «Update Cloudflare dashboard».
    assert _la_subida(paso) == _la_subida(_paso(yaml, "Update Cloudflare dashboard"))
    # Las banderas y el fichero de Cloudflare son los del modulo, se borran
    # antes, y cada wrangler va detras de su bandera.
    pide, sube, de_kv = (M.PIDE.as_posix(), M.SUBE.as_posix(), M.LA_DE_KV.as_posix())
    cuerpo = _el_cuerpo(paso)
    assert cuerpo.index("rm -f") < cuerpo.index("python -m")
    borrado = cuerpo[cuerpo.index("rm -f"):cuerpo.index("python -m")]
    assert pide in borrado and sube in borrado and de_kv in borrado, borrado
    assert f"if [ -f {pide} ]; then" in cuerpo and f"> {de_kv} || true" in cuerpo
    assert cuerpo.index(f"if [ -f {pide} ]") < cuerpo.index("kv key get") < cuerpo.index(
        "python -m src.telemetry.el_panel_si_cae_la_vuelta || true") < cuerpo.index(
        f"if [ -f {sube} ]") < cuerpo.index("kv key put")
    assert f'--path "{M.EL_PANEL.as_posix()}"' in paso
    # El comentario del paso, en español y sin nombrar el interruptor.
    comentario = yaml[:yaml.index(f"- name: {nombre}")].rsplit("- name: Run Bordalas V10", 1)[1]
    assert "EL PANEL SI CAE LA VUELTA" in comentario and "Nunca rompe la vuelta" in comentario
    assert "BORDALAS_" not in comentario and "BORDALAS_" not in paso


def _correr_el_paso(cwd, encendido, npx_de_kv=None):
    """El cuerpo del paso con bash -eo pipefail (como Actions), el python
    de esta prueba y un `npx` de mentira que solo apunta lo que le piden.
    Devuelve las llamadas a npx."""
    paso = _paso(YAML.read_text(encoding="utf-8"), "El panel si cae la vuelta")
    cuerpo = _el_cuerpo(paso)
    npx_log = Path(cwd) / "npx.log"
    preambulo = textwrap.dedent(f"""\
        python() {{ "{sys.executable}" "$@"; }}
        npx() {{
          echo "$*" >> "{npx_log}"
          case "$*" in
            *"kv key get"*) printf ' letrero de wrangler\\n'; cat "{npx_de_kv or '/dev/null'}" ;;
          esac
        }}
        """)
    entorno = {k: v for k, v in os.environ.items() if k not in (ENV, "GITHUB_RUN_ID")}
    entorno["PYTHONPATH"] = str(RAIZ)
    if encendido:
        entorno[ENV] = "1"
    r = subprocess.run(["bash", "-eo", "pipefail", "-c", preambulo + cuerpo], cwd=cwd,
                       env=entorno, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, (r.returncode, r.stdout[-2000:], r.stderr[-2000:])
    llamadas = npx_log.read_text(encoding="utf-8").splitlines() if npx_log.exists() else []
    npx_log.unlink(missing_ok=True)
    return llamadas


def test_el_paso_del_yaml_de_verdad():
    with tempfile.TemporaryDirectory() as d:
        rutas = _rutas(d)
        # APAGADO: nada de nada, haya o no panel en el arbol.
        assert _correr_el_paso(d, False) == []
        assert _foto(d) == {}, _foto(d)
        _escribir_status(rutas["arbol"])
        antes = _foto(d)
        assert _correr_el_paso(d, False) == []
        assert _foto(d) == antes
        # ENCENDIDO, con panel en el arbol: no lee Cloudflare, sube una vez.
        llamadas = _correr_el_paso(d, True)
        assert len(llamadas) == 1 and "kv key put status.json" in llamadas[0], llamadas
        assert f"--path {M.EL_PANEL.as_posix()}" in llamadas[0], llamadas
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["alarmas"]["alarmas"][0]["tipo"] == "la_vuelta_caida"
        assert s["la_vuelta_caida"]["origen"] == "arbol"
        # ENCENDIDO, sin panel: lee el de Cloudflare (con letrero) y sube.
        rutas["arbol"].unlink()
        kv = Path(d) / "kv.json"
        kv.write_text(json.dumps(un_status()), encoding="utf-8")
        llamadas = _correr_el_paso(d, True, npx_de_kv=kv)
        assert len(llamadas) == 2, llamadas
        assert "kv key get status.json" in llamadas[0] and "kv key put" in llamadas[1], llamadas
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["la_vuelta_caida"]["origen"] == "cloudflare"
        assert s["meta"]["generated_at"] == "2026-12-30T01:07:12"
        # ENCENDIDO, sin panel y Cloudflare no contesta (solo el letrero):
        # lo pide, pero no sube nada.
        rutas["arbol"].unlink()
        llamadas = _correr_el_paso(d, True)
        assert len(llamadas) == 1 and "kv key get status.json" in llamadas[0], llamadas
        assert not rutas["arbol"].exists() and not rutas["sube"].exists()
        # Y apagado otra vez: borra sus banderas viejas, si las hubiera, y
        # no sube nada.
        rutas["sube"].write_text("1\n", encoding="utf-8")
        assert rutas["sube"].exists()
        assert _correr_el_paso(d, False) == []
        assert not rutas["sube"].exists() and not rutas["pide"].exists()


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]


def main() -> None:
    if "--huella" in sys.argv:
        with _Entorno(**LIMPIO), tempfile.TemporaryDirectory() as d:
            with _el_libro_en(Path(d) / "la_vuelta_caida.json"):
                print(f"{tuple(sys.version_info[:2])} requests={requests.__version__} "
                      f"{la_huella()}")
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
