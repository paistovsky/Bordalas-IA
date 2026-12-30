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
       le ponga su letrero delante; sin nada, uno minimo valido con la hora
       de la foto de V10. Una caida de otra vuelta no se da por el login.
    5. El libro de la vuelta caida: desde cuando y cuantas seguidas (una
       vuelta de GitHub cuenta una vez), `ok` al primer login bueno, sin
       reescribir lo que ya esta en `ok` ni crear nada si no hubo caida.
    6. Nunca falla: con lo que reviente dentro, sale 0 y lo dice.
    7. La linea del login no lleva credenciales (espia sobre `requests`):
       ni el email ni la contraseña ni un email que devuelva Biwenger, como
       mucho 200 caracteres, y la excepcion es la misma de siempre. Encendido,
       el libro tampoco las lleva, y si apuntar revienta la excepcion que
       sube sigue siendo la de Biwenger.
    8. El paso del YAML: justo despues de V10, con `if: failure()` y
       `continue-on-error`, el comando de subida copiado letra a letra del
       de «Update Cloudflare dashboard», y corrido de verdad con bash y un
       `npx` de mentira: apagado no deja nada ni llama a wrangler; encendido
       sube (y lee antes el de Cloudflare si no hay panel).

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
from datetime import datetime, timezone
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
LIMPIO = {ENV: None, "GITHUB_RUN_ID": None, "GITHUB_RUN_ATTEMPT": None,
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
        # Lo que deja `wrangler kv key get`, con su letrero delante.
        rutas["de_kv"].write_text("\n ⛅️ wrangler 4.120.1\n───────────────────\n"
                                  + json.dumps(un_status()) + "\n", encoding="utf-8")
        assert _correr(rutas)[0] == 0
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["la_vuelta_caida"]["origen"] == "cloudflare"
        assert s["alarmas"]["alarmas"][0]["texto"].startswith(TEXTO_DE_LAS_10_07)
        assert s["meta"]["generated_at"] == "2026-12-30T01:07:12"
        assert s["summary"] == un_status()["summary"]


def test_encendido_sin_nada_el_minimo():
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d:
        rutas = _preparar(d, status=False)
        # Cloudflare no contesto nada que sirva (un error de wrangler).
        rutas["de_kv"].parent.mkdir(parents=True, exist_ok=True)
        rutas["de_kv"].write_text("✘ [ERROR] A request to the Cloudflare API failed.\n",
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
        # Sin la foto de V10 tampoco: lo dice, y la cabecera queda «sin dato».
        rutas["ultima_v10"].unlink()
        rutas["arbol"].unlink()
        _correr(rutas)
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["meta"]["generated_at"] is None
        assert "No hay aquí datos de la última vuelta buena" in s["alarmas"]["alarmas"][0]["texto"]


def test_la_caida_de_otra_vuelta_dice_que_se_cayo_antes():
    """Si lo apuntado no es de esta vuelta (la verja o un secreto tumbaron
    la vuelta antes de V10) no se le echa la culpa al login."""
    casos = (
        ({**VUELTA}, una_caida(vuelta="52599999999.1")),
        ({**VUELTA}, una_caida(estado="ok")),
        ({**VUELTA}, None),
        ({"GITHUB_RUN_ID": None}, una_caida(vuelta=None, hora_utc="2026-12-30T07:07:05Z")),
    )
    for entorno, caida in casos:
        with _Entorno(**{**LIMPIO, ENV: "1", **entorno}), tempfile.TemporaryDirectory() as d:
            rutas = _preparar(d, caida=caida if caida is not None else False)
            assert _correr(rutas)[0] == 0
            s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
            texto = s["alarmas"]["alarmas"][0]["texto"]
            assert texto == ("La vuelta de las 10:07 se cayó antes de montar el panel (mira el "
                             "registro de la vuelta en GitHub). Los datos son de la última "
                             "vuelta buena, 01:07."), (caida, texto)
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
    with tempfile.TemporaryDirectory() as d:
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
        # y un panel del gestor ilegible. Sale 0 y monta el minimo.
        rutas["arbol"].write_text("[1, 2]", encoding="utf-8")
        rutas["caida_ruta"].write_text("{roto", encoding="utf-8")
        rutas["gestor_ruta"].write_text("no es json", encoding="utf-8")
        assert _correr(rutas)[0] == 0
        s = json.loads(rutas["arbol"].read_text(encoding="utf-8"))
        assert s["la_vuelta_caida"]["origen"] == "minimo"
        assert s["gestor"]["ok"] is False and s["alarmas"]["urgentes"] == 1
        # Apuntar en un sitio imposible (una carpeta): None, sin lanzar y
        # sin dejar el fichero a medias.
        carpeta = Path(d) / "una_carpeta"
        carpeta.mkdir()
        with contextlib.redirect_stdout(io.StringIO()):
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
        with _Entorno(**{**LIMPIO, ENV: v}), tempfile.TemporaryDirectory() as d:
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


def test_el_login_apunta_la_caida_sin_tapar_la_excepcion():
    with _Entorno(**{**LIMPIO, ENV: "1", **VUELTA}), tempfile.TemporaryDirectory() as d:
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
            # El primer login bueno lo pone en ok.
            error, _, _ = _login({"codigo": 200, "razon": "OK",
                                  "cuerpo": _cuerpo(token="token-de-mentira")})
            assert error is None
            f = json.loads(libro.read_text(encoding="utf-8"))
            assert f["estado"] == "ok" and f["ultima_caida"]["mensaje"] == "ConnectionError", f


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
        # Y apagado otra vez: borra sus banderas viejas, si las hubiera, y
        # no sube nada.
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
