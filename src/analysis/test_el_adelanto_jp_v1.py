"""
EL ADELANTO DE JORNADA PERFECTA (05/12/2026, V2, en sombra).

QUE SE COMPRUEBA

    1. El lector (`src/intelligence/jornada_perfecta_mercado.py`) con un
       trozo del HTML de verdad de https://www.jornadaperfecta.com/mercado/,
       descargado una vez el sab 05/12/2026 a las 11:02 (UTC) y recortado a
       ocho filas de `marketCaching`, copiadas y decodificadas: leidas como
       JSON son iguales a las de la pagina, pero cinco no son los mismos
       bytes (alli las tildes van escritas «\\u00e9»; aqui, «é»): Galilea, Boye,
       Hinojo, Guevara, Camello, Roberto Fernandez, Moscardo y Zabiri. Sin
       datos de ninguna persona que no sea un futbolista.
    2. Como mucho una peticion por vuelta, salga bien o mal; la cache con su
       hora; y la peticion misma (codigo, redireccion fuera de JP, tope de
       tamaño, tope de RELOJ con una pagina que gotea y con una peticion que
       no vuelve) con un `requests.get` falso: NINGUNA prueba sale a la red.
    3. La comparacion con la foto del 05/12 (su sello, sin zona, es hora de
       Madrid: Biwenger a las 08:12 de Madrid, 07:12 UTC): Boye «doubt» en
       JP y «ok» en Biwenger (URGENTE, es nuestro), Roberto con «Golpe en la
       rodilla» (AVISO), y nada en los que coinciden (Zabiri apercibido en
       los dos, Juan Iglesias...). Y los casos fabricados: la sancion que
       Biwenger aun no pone, el alta de JP, el ambito.
    4. El libro: abre, cambia, alcanza (con las horas por delante, minimo y
       maximo, y la hora de Biwenger sacada de la cache del reset o de la
       foto leida como hora de Madrid, y de cual de las dos salio), JP lo
       retira, caduca; las abiertas se rehacen del libro si se pierde su
       fichero; una lectura de JP vieja no abre ni cierra nada.
    5. Nunca lanza, con cualquier basura.
    6. El interruptor: apagado, `dashboard_state` no añade nada ni llama a
       nadie; encendido, publica `adelanto_jp`. Su frase de QUE_HACE, el
       libro en `LIBROS` (y que `guardar_los_libros` lo sube), las caches
       clasificadas, el registro en la verja y que ningun motor (once,
       compras, ventas) lo lee.

    No lee `data/`, no sale a la red y no mira el reloj: la hora se pasa (y
    la zona del sello de la foto, Madrid, tambien; una prueba cambia la del
    proceso con `TZ` y la deja como estaba).
"""

from __future__ import annotations

import ast
import json
import os
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).parents[2]
sys.path.insert(0, str(RAIZ))

from src.intelligence import el_adelanto_jp as A                    # noqa: E402
from src.intelligence import jornada_perfecta_mercado as M          # noqa: E402

ENV = "BORDALAS_EL_ADELANTO_JP"


# ============================================================
# EL HTML DE VERDAD, RECORTADO (05/12/2026 11:02 UTC)
# ============================================================

FILAS_0512 = r"""[
{"playerId":"4","playerUrl":"galilea","name":"Galilea","real_name":"","position":"defensa","altPositions":[],"remote_player":"4070","price":"400000","max_price":"1390000","min_price":"240000","lastMarkets":{"1":-10000,"2":-10000,"3":-20000,"5":-40000,"10":-90000,"14":-130000,"30":-260000},"url":"galilea","teamId":"14","team":"Málaga","teamUrl":"malaga","remote_team":"65","available":"0","penalized":"0","injured":"0","warned":"0","doubt":"0","other":"0","tip":"muyRecomendable","tip_desc":"No cuenta por lesión","status":"check","icon":"tick","desc":"Disponible","racha":"0"},
{"playerId":"1980","playerUrl":"boye","name":"Boyé","real_name":"Boyé","position":"delantero","altPositions":[],"remote_player":"12494","price":"4830000","max_price":"5490000","min_price":"1950000","lastMarkets":{"1":10000,"2":20000,"3":30000,"5":50000,"10":190000,"14":330000,"30":-500000},"url":"boye","teamId":"3","team":"Alavés","teamUrl":"alaves","remote_team":"91","available":"0","penalized":"0","injured":"0","warned":"0","doubt":"1","other":"0","tip":"muyRecomendable","tip_desc":"","status":"doubt","icon":"duda","desc":"molestias musculares","racha":"11"},
{"playerId":"2754","playerUrl":"hinojo","name":"Hinojo","real_name":"","position":"defensa","altPositions":["mediocentro"],"remote_player":"14466","price":"990000","max_price":"2340000","min_price":"150000","lastMarkets":{"1":-30000,"2":-20000,"3":-10000,"5":0,"10":50000,"14":30000,"30":-30000},"url":"hinojo","teamId":"10","team":"Espanyol","teamUrl":"espanyol","remote_team":"7","available":"0","penalized":"0","injured":"0","warned":"0","doubt":"1","other":"0","tip":"muyRecomendable","tip_desc":"","status":"doubt","icon":"duda","desc":"molestias sin determinar","racha":"3"},
{"playerId":"6227","playerUrl":"guevara","name":"Guevara","real_name":"Guevara","position":"mediocentro","altPositions":[],"remote_player":"17369","price":"160000","max_price":"160000","min_price":"160000","lastMarkets":{"1":0,"2":0,"3":0,"5":0,"10":0,"14":0,"30":0},"url":"guevara","teamId":"3","team":"Alavés","teamUrl":"alaves","remote_team":"91","available":"0","penalized":"0","injured":"0","warned":"0","doubt":"0","other":"0","tip":"muyRecomendable","tip_desc":"","status":"check","icon":"tick","desc":"Disponible","racha":"2"},
{"playerId":"6233","playerUrl":"camello","name":"Camello","real_name":"Camello","position":"delantero","altPositions":[],"remote_player":"17756","price":"8040000","max_price":"13320000","min_price":"2060000","lastMarkets":{"1":-50000,"2":-160000,"3":-300000,"5":-650000,"10":-1330000,"14":-2130000,"30":-3940000},"url":"camello","teamId":"106","team":"Rayo Vallecano","teamUrl":"rayo-vallecano","remote_team":"70","available":"0","penalized":"1","injured":"0","warned":"0","doubt":"0","other":"0","tip":"muyRecomendable","tip_desc":"","status":"penalized","icon":"tarjeta","desc":"Sancionado","racha":"3"},
{"playerId":"154716","playerUrl":"roberto-fernandez","name":"Roberto Fernández","real_name":"","position":"delantero","altPositions":[],"remote_player":"35678","price":"6840000","max_price":"9120000","min_price":"2200000","lastMarkets":{"1":40000,"2":60000,"3":80000,"5":130000,"10":390000,"14":630000,"30":-90000},"url":"roberto-fernandez","teamId":"10","team":"Espanyol","teamUrl":"espanyol","remote_team":"7","available":"1","penalized":"0","injured":"0","warned":"0","doubt":"0","other":"0","tip":"muyRecomendable","tip_desc":"","status":"available","icon":"disponible","desc":"Golpe en la rodilla","racha":"7"},
{"playerId":"158058","playerUrl":"moscardo","name":"Moscardo","real_name":"","position":"mediocentro","altPositions":[],"remote_player":"42412","price":"310000","max_price":"1260000","min_price":"310000","lastMarkets":{"1":-10000,"2":-10000,"3":-20000,"5":-30000,"10":-30000,"14":-30000,"30":-50000},"url":"moscardo","teamId":"10","team":"Espanyol","teamUrl":"espanyol","remote_team":"7","available":"0","penalized":"0","injured":"1","warned":"0","doubt":"0","other":"0","tip":"muyRecomendable","tip_desc":"","status":"injured","icon":"lesion","desc":"Lesión de rodilla","racha":"3"},
{"playerId":"158123","playerUrl":"zabiri","name":"Zabiri","real_name":"","position":"delantero","altPositions":[],"remote_player":"42610","price":"11690000","max_price":"11690000","min_price":"360000","lastMarkets":{"1":170000,"2":340000,"3":510000,"5":940000,"10":1970000,"14":2570000,"30":3640000},"url":"zabiri","teamId":"878","team":"Racing","teamUrl":"racing","remote_team":"812","available":"0","penalized":"0","injured":"0","warned":"1","doubt":"0","other":"0","tip":"muyRecomendable","tip_desc":"","status":"warned","icon":"apercibido","desc":"Apercibido","racha":"14"}
]"""


def _pagina(filas: str = FILAS_0512, sincronizacion: str = "11:59") -> str:
    """La forma de la pagina de verdad: el script con marketCaching va
    delante del documento, y la «Proxima sincronizacion» mucho despues."""

    return (
        '<!DOCTYPE HTML><script type="39c07861ea09107600c32db2-text/javascript">'
        "const marketCaching=" + filas.replace("\n", "") + ";</script>\n"
        '<!DOCTYPE HTML>\n<html lang="es">\n<head>\n    <base href="/"/>\n'
        '    <meta charset="utf-8"/>\n</head>\n<body>\n'
        '<div class="row-jp center">\n'
        f"    <small><i>Próxima sincronización {sincronizacion}h</i></small>\n"
        "</div>\n</body>\n</html>\n"
    )


PAGINA_0512 = _pagina()

# La hora de la descarga y la de la foto de Biwenger de ese dia. El sello
# de la foto lo escribe `league_collector` con `datetime.now().isoformat()`,
# SIN ZONA, en un job con `TZ: Europe/Madrid`: son las 08:12 de MADRID, las
# 07:12 UTC (el status.json de esa vuelta: `snapshot_20261205_081215` con
# `cycle.timestamp` 2026-12-05T07:12:35+00:00).
DESCARGA = datetime(2026, 12, 5, 11, 2, tzinfo=timezone.utc)
FOTO_0512 = "2026-12-05T08:12:43"
FOTO_0512_UTC = "2026-12-05T07:12:43+00:00"

# La zona del sello de la foto, fija en las pruebas (la verja no puede
# depender del TZ de la maquina que la corre).
MADRID = A.MADRID

PUEDE_CAMBIAR_LA_ZONA = hasattr(time, "tzset")

BOYE, ROBERTO, YAMAL, IGLESIAS = 12494, 35678, 26271, 23840
GALILEA, HINOJO, GUEVARA, CAMELLO, MOSCARDO, ZABIRI = 4070, 14466, 17369, 17756, 42412, 42610


def _jugador(pid, nombre, status="ok", info=None):
    j = {"id": pid, "name": nombre, "status": status}
    if info is not None:
        j["statusInfo"] = info
    return j


def _foto(estados: dict | None = None, *, my_team=(BOYE, ROBERTO, YAMAL, IGLESIAS),
          mercado=(GUEVARA, MOSCARDO, CAMELLO), timestamp=FOTO_0512) -> dict:
    """La foto del 05/12 08:12 de Madrid (07:12 UTC; el `timestamp`, sin
    zona, como lo escribe el colector): el estado de Biwenger de nuestros cuatro
    (Boye y Roberto ok, Yamal lesionado, Juan Iglesias apercibido, como en
    el status.json de esa vuelta). Los del mercado y los demas estados son
    FABRICADOS para los casos."""

    base = {
        BOYE: _jugador(BOYE, "Boyé"),
        ROBERTO: _jugador(ROBERTO, "Roberto Fernández"),
        YAMAL: _jugador(YAMAL, "Yamal", "injured"),
        IGLESIAS: _jugador(IGLESIAS, "Juan Iglesias", "warned"),
        GALILEA: _jugador(GALILEA, "Galilea", "injured"),
        HINOJO: _jugador(HINOJO, "Hinojo", "doubt"),
        GUEVARA: _jugador(GUEVARA, "Guevara"),
        CAMELLO: _jugador(CAMELLO, "Camello", "sanctioned"),
        MOSCARDO: _jugador(MOSCARDO, "Moscardo"),
        ZABIRI: _jugador(ZABIRI, "Zabiri", "warned"),
    }
    for pid, estado in (estados or {}).items():
        base[pid] = {**base[pid], "status": estado}
    catalogo = {str(pid): j for pid, j in base.items()}
    return {
        "timestamp": timestamp,
        "my_team": [catalogo[str(pid)] for pid in my_team],
        "market": {"sales": [
            {"player": {"id": pid}, "price": 1, "user": None} for pid in mercado
        ]},
        "catalog": {"data": {"players": catalogo}},
    }


class _Entorno:
    """Pone (o quita, con None) variables de entorno y las deja como
    estaban."""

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

    def __exit__(self, *exc):
        for k, v in self.antes.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        return False


class _ZonaDelProceso:
    """Pone `TZ` y llama a `time.tzset()`; al salir, deja la de antes (como
    en test_el_once_se_apunta_despues_v1)."""

    def __init__(self, zona):
        self.zona = zona

    def __enter__(self):
        self.antes = os.environ.get("TZ")
        os.environ["TZ"] = self.zona
        time.tzset()
        return self

    def __exit__(self, *exc):
        if self.antes is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = self.antes
        time.tzset()
        return False


class _Red:
    """Un `pedir` falso: cuenta las peticiones y devuelve lo que se le diga
    (o lanza)."""

    def __init__(self, pagina=PAGINA_0512, falla=None):
        self.pagina = pagina
        self.falla = falla
        self.veces = 0

    def __call__(self, url):
        assert url == M.URL, url
        self.veces += 1
        if self.falla:
            raise self.falla
        return self.pagina


class _Carpeta:
    """Todas las rutas de una vuelta, en una carpeta temporal.

    OJO: aqui no se escribe nada. El censo de escritores
    (`los_libros.escritos_por_el_codigo`) sigue las escrituras por el NOMBRE
    de la funcion, y un `__init__` que escribe en un atributo de `self` se
    cruza con todos los `super().__init__(...)` del repositorio. La orden se
    escribe en `_la_carpeta`, y el metodo de la vuelta lleva un nombre que
    no tiene nadie mas."""

    def __init__(self, d):
        self.d = Path(d)
        self.libro = self.d / "el_adelanto_jp.jsonl"
        self.estado = self.d / "el_adelanto_jp_abiertas.json"
        self.cache_jp = self.d / "jp_mercado.json"
        self.cache_biwenger = self.d / "cache_biwenger.json"
        self.orden = self.d / "la_orden_del_gestor.json"
        self.objetivos = self.d / "los_objetivos.json"

    def una_vuelta_del_adelanto(self, foto, ahora, red, **mas):
        # El sello de la foto, como hora de Madrid (la del job), salvo que
        # la prueba pida otra cosa (`zona=None`: la local del proceso).
        mas.setdefault("zona", MADRID)
        return A.la_vuelta(
            foto, ahora=ahora, libro=self.libro, estado=self.estado, cache_jp=self.cache_jp,
            cache_biwenger=self.cache_biwenger, orden=self.orden, objetivos=self.objetivos,
            pedir=red, **mas,
        )

    def lineas(self):
        if not self.libro.exists():
            return []
        return [json.loads(l) for l in self.libro.read_text(encoding="utf-8").splitlines()]


def _la_carpeta(d) -> _Carpeta:
    """La carpeta, con la orden del gestor de la prueba: Zabiri a fichar."""

    carpeta = _Carpeta(d)
    orden = {"fichar": [{"player_id": ZABIRI, "nombre": "Zabiri"}]}
    carpeta.orden.write_text(json.dumps(orden), encoding="utf-8")
    return carpeta


# ============================================================
# 1. EL LECTOR, CON EL HTML DE VERDAD
# ============================================================

def test_el_html_de_verdad_se_lee_entero():
    leido = M.extraer(PAGINA_0512)
    assert leido["error"] is None, leido["error"]
    assert leido["proxima_sincronizacion"] == "11:59"
    por_id = {f["id"]: f for f in leido["jugadores"]}
    assert sorted(por_id) == sorted([GALILEA, BOYE, HINOJO, GUEVARA, CAMELLO, ROBERTO, MOSCARDO,
                                     ZABIRI])
    assert por_id[BOYE] == {
        "id": BOYE, "nombre": "Boyé", "equipo": "Alavés", "posicion": "delantero",
        "estado": "doubt", "desc": "molestias musculares", "precio": 4830000, "slug": "boye",
    }, por_id[BOYE]
    assert por_id[ROBERTO]["estado"] == "available"
    assert por_id[ROBERTO]["desc"] == "Golpe en la rodilla"
    assert por_id[MOSCARDO]["desc"] == "Lesión de rodilla"
    assert por_id[ZABIRI]["estado"] == "warned" and por_id[ZABIRI]["desc"] == "Apercibido"
    assert por_id[CAMELLO]["estado"] == "penalized"
    assert por_id[GALILEA]["equipo"] == "Málaga" and por_id[GALILEA]["precio"] == 400000


def test_el_lector_aguanta_lo_raro():
    # Un «];» dentro de un texto de JP no corta el JSON.
    filas = json.loads(FILAS_0512)
    filas[1]["desc"] = "molestias]; const x=[1];"
    leido = M.extraer(_pagina(json.dumps(filas)))
    assert leido["error"] is None
    assert {f["id"]: f for f in leido["jugadores"]}[BOYE]["desc"] == "molestias]; const x=[1];"

    # Sin marketCaching, vacia, no lista, sin ids, basura: error y sin lanzar.
    for html, trozo in (
        ("<html>nada</html>", "no se encontro"),
        ("", "vacia"),
        (None, "vacia"),
        ("const marketCaching={};", "no es una lista"),
        ("const marketCaching=[{\"name\":\"x\"}, 3, null];", "sin ningun id"),
        ("const marketCaching=[{rota", "no es JSON"),
    ):
        leido = M.extraer(html)
        assert leido["jugadores"] == [] and trozo in (leido["error"] or ""), (html, leido)

    # Textos largos y con caracteres de control se recortan y se limpian;
    # un id repetido cuenta una vez; un precio que no es numero es None.
    raro = [
        {"remote_player": "7", "name": "A\x00B\nC", "desc": "x" * 900, "status": "DOUBT",
         "price": "mucho"},
        {"remote_player": 7, "name": "repetido"},
        {"remote_player": True, "name": "bool no es id"},
        {"remote_player": "-3", "name": "negativo"},
    ]
    leido = M.extraer("var marketCaching = " + json.dumps(raro) + ";")
    assert len(leido["jugadores"]) == 1, leido
    fila = leido["jugadores"][0]
    assert fila["nombre"] == "A B C" and len(fila["desc"]) == 200
    assert fila["estado"] == "doubt" and fila["precio"] is None


# ============================================================
# 2. UNA PETICION POR VUELTA, Y LA CACHE
# ============================================================

def test_una_peticion_por_vuelta_y_la_cache():
    with tempfile.TemporaryDirectory() as d:
        cache = Path(d) / "jp_mercado.json"
        red = _Red()

        primera = M.leer_el_mercado(ahora=DESCARGA, ruta=cache, pedir=red)
        assert red.veces == 1 and primera["pidio"] and primera["fuente"] == "red"
        assert primera["ok"] and primera["n"] == 8 and primera["edad_horas"] == 0.0
        assert primera["leido_en"] == "2026-12-05T11:02:00+00:00"
        assert primera["proxima_sincronizacion"] == "11:59"
        guardada = json.loads(cache.read_text(encoding="utf-8"))
        assert guardada["leido_en"] == guardada["pedido_en"] == "2026-12-05T11:02:00+00:00"
        assert guardada["n"] == 8 and guardada["fuente"] == M.URL

        # A los 29 minutos no se pide: la cache, con su edad.
        segunda = M.leer_el_mercado(ahora=DESCARGA + timedelta(minutes=29), ruta=cache, pedir=red)
        assert red.veces == 1 and not segunda["pidio"] and segunda["fuente"] == "cache"
        assert segunda["edad_horas"] == 0.48 and segunda["jugadores"][BOYE]["estado"] == "doubt"

        # A los 30, si.
        M.leer_el_mercado(ahora=DESCARGA + timedelta(minutes=30), ruta=cache, pedir=red)
        assert red.veces == 2

        # `refrescar=False` no pide nunca.
        M.leer_el_mercado(ahora=DESCARGA + timedelta(hours=5), ruta=cache, pedir=red, refrescar=False)
        assert red.veces == 2

        # Un reloj que vuelve atras no deja a JP sin pedir para siempre.
        M.leer_el_mercado(ahora=DESCARGA - timedelta(days=1), ruta=cache, pedir=red)
        assert red.veces == 3


def test_si_la_red_falla_sigue_la_ultima_buena_y_no_reintenta():
    with tempfile.TemporaryDirectory() as d:
        cache = Path(d) / "jp_mercado.json"
        M.leer_el_mercado(ahora=DESCARGA, ruta=cache, pedir=_Red())

        rota = _Red(falla=RuntimeError("HTTP 403"))
        una_hora = DESCARGA + timedelta(hours=1)
        salida = M.leer_el_mercado(ahora=una_hora, ruta=cache, pedir=rota)
        assert rota.veces == 1 and salida["pidio"]
        assert salida["ok"] and salida["fuente"] == "cache" and salida["n"] == 8
        assert "HTTP 403" in salida["error"] and salida["edad_horas"] == 1.0
        assert salida["leido_en"] == "2026-12-05T11:02:00+00:00"
        assert salida["pedido_en"] == "2026-12-05T12:02:00+00:00"

        # El fallo tambien cuenta como la peticion de la vuelta.
        otra = M.leer_el_mercado(ahora=una_hora + timedelta(minutes=10), ruta=cache, pedir=rota)
        assert rota.veces == 1 and "HTTP 403" in otra["error"]

        # Una pagina sin marketCaching es un fallo, no una lectura vacia.
        sin = _Red(pagina="<html>Cloudflare</html>")
        salida = M.leer_el_mercado(ahora=una_hora + timedelta(hours=1), ruta=cache, pedir=sin)
        assert sin.veces == 1 and salida["n"] == 8 and "marketCaching" in salida["error"]

    with tempfile.TemporaryDirectory() as d:
        # Sin cache y sin red: vacio, sin lanzar.
        salida = M.leer_el_mercado(ahora=DESCARGA, ruta=Path(d) / "jp.json",
                        pedir=_Red(falla=OSError("sin red")))
        assert not salida["ok"] and salida["fuente"] == "ninguna" and salida["n"] == 0
        assert "sin red" in salida["error"]

        # Una cache rota o tocada a mano se ignora fila a fila.
        cache = Path(d) / "rota.json"
        cache.write_text("{no es json", encoding="utf-8")
        assert M.leer_el_mercado(ahora=DESCARGA, ruta=cache, refrescar=False)["n"] == 0
        cache.write_text(json.dumps({"leido_en": "2026-12-05T11:00:00+00:00", "pedido_en": "x",
                                     "jugadores": [{"id": "5", "estado": "DOUBT"}, {"id": "no"},
                                                   "basura", {"id": 0}]}), encoding="utf-8")
        salida = M.leer_el_mercado(ahora=DESCARGA, ruta=cache, refrescar=False)
        assert salida["n"] == 1 and salida["jugadores"][5]["estado"] == "doubt"


class _Respuesta:
    def __init__(self, codigo=200, url=M.URL, cuerpo=b"", trozo=65536):
        self.status_code = codigo
        self.url = url
        self.cuerpo = cuerpo
        self.trozo = trozo

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def iter_content(self, chunk_size=1):
        self.chunk_size = chunk_size
        for i in range(0, len(self.cuerpo), self.trozo):
            yield self.cuerpo[i:i + self.trozo]


class _Reloj:
    """Un `time.monotonic` falso: solo avanza cuando se le dice."""

    def __init__(self, t=1000.0):
        self.t = t

    def __call__(self):
        return self.t


class _Goteo:
    """El `raw` de una respuesta que gotea: cada `read1` trae pocos bytes y
    se lleva `segundos` del reloj falso (nunca 10 s callada, asi que el
    tiempo de espera de `requests`, que es ENTRE bytes, no salta nunca).
    No se acaba: solo la para el tope de reloj."""

    def __init__(self, reloj, segundos=3.0, bytes_por_trozo=600):
        self.reloj = reloj
        self.segundos = segundos
        self.bytes_por_trozo = bytes_por_trozo
        self.lecturas = 0
        self.decode_content = None

    def read1(self, amt=None, decode_content=None):
        self.lecturas += 1
        self.decode_content = decode_content
        self.reloj.t += self.segundos
        return b"x" * min(self.bytes_por_trozo, amt or self.bytes_por_trozo)


class _RespuestaQueGotea(_Respuesta):
    def __init__(self, raw):
        super().__init__()
        self.raw = raw

    def iter_content(self, chunk_size=1):
        raise AssertionError("con `raw.read1` no se usa iter_content (espera a llenar el trozo)")


def test_la_peticion_sin_red():
    """`_pedir` con un `requests.get` falso: cabeceras, tiempo corto, codigo,
    redireccion fuera de JP y tope de tamaño."""

    import requests

    original = requests.get
    vistas = []

    def falso(respuesta):
        def get(url, **kwargs):
            vistas.append((url, kwargs))
            return respuesta
        return get

    try:
        respuesta = _Respuesta(cuerpo=PAGINA_0512.encode("utf-8"))
        requests.get = falso(respuesta)
        assert M._pedir(M.URL) == PAGINA_0512
        url, kwargs = vistas[-1]
        assert url == M.URL and kwargs["stream"] is True
        assert kwargs["timeout"] == (M.SEGUNDOS_CONECTAR, M.SEGUNDOS_SIN_BYTES)
        assert kwargs["timeout"][0] <= 5 and kwargs["timeout"][1] <= 10
        assert kwargs["headers"]["User-Agent"] == "Mozilla/5.0"
        # Sin `raw.read1`, trozos pequeños (no 64 KB, que esperan a llenarse).
        assert respuesta.chunk_size == 8192

        for respuesta, trozo in (
            (_Respuesta(codigo=403), "HTTP 403"),
            (_Respuesta(url="https://otra.example/mercado/"), "fuera de JP"),
            (_Respuesta(cuerpo=b"x" * (M.TOPE_BYTES + 10), trozo=1_000_000), "bytes"),
        ):
            requests.get = falso(respuesta)
            try:
                M._pedir(M.URL)
            except RuntimeError as error:
                assert trozo in str(error), (trozo, error)
            else:
                raise AssertionError(f"tenia que fallar: {trozo}")

        # Y por `leer`, que no lanza.
        requests.get = falso(_Respuesta(codigo=503))
        with tempfile.TemporaryDirectory() as d:
            salida = M.leer_el_mercado(ahora=DESCARGA, ruta=Path(d) / "jp.json")
            assert not salida["ok"] and "HTTP 503" in salida["error"]
    finally:
        requests.get = original


def test_una_pagina_que_gotea_se_corta_a_los_20_s():
    """Revision del 05/12: con `iter_content(65536)` el reloj solo se miraba
    al llenar 64 KB, y una pagina que gotea (nunca 10 s callada) alargaba la
    descarga sin tope (medido: 33 s a 2.000 B/s, 109 s a 600 B/s). Ahora se
    lee con `raw.read1` (lo que haya llegado) y el reloj se mira tras cada
    trozo."""

    import requests

    original = requests.get
    vistas = []
    reloj = _Reloj()
    goteo = _Goteo(reloj, segundos=3.0)

    def get(url, **kwargs):
        vistas.append(kwargs)
        return _RespuestaQueGotea(goteo)

    try:
        requests.get = get
        limite = reloj() + M.SEGUNDOS_EN_TOTAL
        try:
            M._descargar(M.URL, limite, reloj=reloj)
        except TimeoutError as error:
            assert f"{M.SEGUNDOS_EN_TOTAL} s" in str(error), error
        else:
            raise AssertionError("una pagina que gotea tenia que cortarse")
        # 3 s por trozo: el 7.º pasa de los 20 s y ahi se corta, no al
        # llenar 64 KB (que a 600 B por trozo serian 110 trozos, 330 s).
        assert goteo.lecturas == 7, goteo.lecturas
        assert reloj() - (limite - M.SEGUNDOS_EN_TOTAL) == 21.0
        assert goteo.decode_content is True
        # Ninguna espera del socket pasa de lo que queda de reloj.
        assert vistas[-1]["timeout"] == (M.SEGUNDOS_CONECTAR, M.SEGUNDOS_SIN_BYTES)

        # Con poco reloj por delante, las esperas del socket se acortan.
        reloj.t = 5000.0
        goteo.lecturas = 0
        try:
            M._descargar(M.URL, reloj() + 6.0, reloj=reloj)
        except TimeoutError:
            pass
        assert vistas[-1]["timeout"] == (M.SEGUNDOS_CONECTAR, 6.0), vistas[-1]
        assert goteo.lecturas == 2

        # Y sin reloj, ni se pide.
        antes = len(vistas)
        try:
            M._descargar(M.URL, reloj() - 1, reloj=reloj)
        except TimeoutError:
            pass
        else:
            raise AssertionError("sin reloj tenia que cortarse")
        assert len(vistas) == antes
    finally:
        requests.get = original


def test_la_vuelta_no_espera_a_jp_mas_del_tope():
    """El tope es de RELOJ para la vuelta: si la peticion no vuelve
    (resolviendo el nombre, conectando o leyendo), `_pedir` deja de
    esperarla a los `segundos` y lanza `TimeoutError`, que `leer_el_mercado`
    recoge como un fallo mas. Aqui el `requests.get` falso se queda colgado
    hasta que la prueba lo suelta."""

    import requests

    original = requests.get
    suelta = threading.Event()
    entro = threading.Event()

    def colgado(url, **kwargs):
        entro.set()
        suelta.wait(30)
        raise RuntimeError("soltado por la prueba")

    def colgados():
        return [h for h in threading.enumerate() if h.name == "jp-mercado" and h.is_alive()]

    try:
        requests.get = colgado
        try:
            M._pedir(M.URL, segundos=0.3)
        except TimeoutError as error:
            assert "tope de reloj" in str(error), error
        else:
            raise AssertionError("tenia que cortarse por reloj")
        # `_pedir` volvio con la peticion aun colgada (la prueba no la ha
        # soltado): no espero a que acabase. Sin el tope, habria esperado
        # los 30 s del `wait` y fallado con «soltado por la prueba».
        assert entro.is_set() and not suelta.is_set()
        assert colgados() and all(h.daemon for h in colgados())

        # Por `leer_el_mercado`: no lanza, y queda como el intento de la
        # vuelta (no se reintenta hasta dentro de 30 min).
        with tempfile.TemporaryDirectory() as d:
            ruta = Path(d) / "jp.json"
            original_pedir = M._pedir
            try:
                M._pedir = lambda url: original_pedir(url, segundos=0.3)
                salida = M.leer_el_mercado(ahora=DESCARGA, ruta=ruta)
            finally:
                M._pedir = original_pedir
            assert not salida["ok"] and salida["pidio"]
            assert "TimeoutError" in salida["error"], salida["error"]
            assert json.loads(ruta.read_text(encoding="utf-8"))["pedido_en"] == \
                "2026-12-05T11:02:00+00:00"

        # Un fallo dentro del hilo llega tal cual a quien llama.
        suelta.set()
        requests.get = lambda url, **kwargs: _Respuesta(codigo=404)
        try:
            M._pedir(M.URL, segundos=5)
        except RuntimeError as error:
            assert "HTTP 404" in str(error)
        else:
            raise AssertionError("tenia que fallar con el 404")
    finally:
        suelta.set()
        requests.get = original


# ============================================================
# 3. LA COMPARACION CON LA FOTO DEL 05/12
# ============================================================

def test_el_0512_boye_urgente_y_roberto_aviso():
    with tempfile.TemporaryDirectory() as d:
        c = _la_carpeta(d)
        parte = c.una_vuelta_del_adelanto(_foto(), DESCARGA, _Red())

        assert parte["ok"] and parte["jp"]["valido"] and parte["jp"]["fuente"] == "red"
        assert parte["jp"]["n"] == 8 and parte["jp"]["proxima_sincronizacion"] == "11:59"
        # La foto se pidio fresca (no hay cache del reset): su hora, que es
        # la de Madrid de su sello (08:12), o sea las 07:12 UTC.
        assert parte["biwenger"] == {"de": FOTO_0512_UTC, "de_la_cache": False}
        assert parte["vigilados"] == {"nuestro": 4, "objetivo": 1, "mercado": 3}

        por_id = {x["jugador_id"]: x for x in parte["divergencias"]}
        # Boye y Roberto (reales) y Moscardo (su estado de Biwenger es
        # fabricado: ok). Nada en Yamal (lesionado en los dos), Juan Iglesias
        # (sin fila de JP), Zabiri (apercibido en los dos: «warned» no es
        # lesion), Guevara (disponible en los dos), Camello (sancionado en
        # los dos), ni Galilea e Hinojo, que no estan en ningun ambito.
        assert sorted(por_id) == sorted([BOYE, ROBERTO, MOSCARDO]), por_id
        boye = por_id[BOYE]
        assert boye["gravedad"] == "urgente" and boye["sentido"] == "jp_avisa"
        assert boye["ambitos"] == ["nuestro"] and boye["estado_jp"] == "doubt"
        assert boye["estado_biwenger"] == "ok" and boye["desc_jp"] == "molestias musculares"
        assert boye["texto"] == (
            "Boyé (nuestro): JP lo da en duda («molestias musculares») y Biwenger sigue en ok, "
            "desde el 05/12 12:02."
        ), boye["texto"]
        roberto = por_id[ROBERTO]
        assert roberto["gravedad"] == "aviso" and roberto["estado_jp"] == "available"
        assert "«Golpe en la rodilla»" in roberto["texto"]
        assert por_id[MOSCARDO]["gravedad"] == "aviso" and por_id[MOSCARDO]["ambitos"] == ["mercado"]
        # El orden: urgentes primero.
        assert parte["divergencias"][0]["jugador_id"] == BOYE
        assert (parte["n"], parte["urgentes"], parte["avisos"], parte["altas"]) == (3, 1, 2, 0)

        lineas = c.lineas()
        assert [(l["evento"], l["jugador_id"]) for l in lineas] == [
            ("abre", BOYE), ("abre", ROBERTO), ("abre", MOSCARDO)]
        assert lineas[0]["jp_leido_en"] == "2026-12-05T11:02:00+00:00"
        assert lineas[0]["biwenger_de"] == FOTO_0512_UTC
        # Cada linea dice de donde salio la hora de Biwenger: de la foto.
        assert all(l["biwenger_de_la_cache"] is False for l in lineas)
        assert lineas[0]["hora_madrid"] == "05/12 12:02"
        assert {"jugador_id", "nombre", "estado_jp", "estado_biwenger", "desc_jp", "cuando"} <= set(
            lineas[0])

        # La vuelta siguiente, sin cambios: no se apunta nada nuevo.
        otra = c.una_vuelta_del_adelanto(_foto(), DESCARGA + timedelta(hours=1), _Red())
        assert len(c.lineas()) == 3 and otra["n"] == 3 and otra["eventos"] == []


def test_los_casos_fabricados():
    with tempfile.TemporaryDirectory() as d:
        c = _la_carpeta(d)
        # Camello apercibido en Biwenger y sancionado en JP: la sancion que
        # Biwenger aun no pone. Galilea en el mercado, lesionada en Biwenger
        # y disponible en JP: el alta de JP (info).
        foto = _foto({CAMELLO: "warned"}, mercado=(GUEVARA, CAMELLO, GALILEA))
        parte = c.una_vuelta_del_adelanto(foto, DESCARGA, _Red())
        por_id = {x["jugador_id"]: x for x in parte["divergencias"]}
        assert por_id[CAMELLO]["sentido"] == "jp_avisa" and por_id[CAMELLO]["gravedad"] == "aviso"
        assert por_id[GALILEA]["sentido"] == "jp_da_el_alta"
        assert por_id[GALILEA]["gravedad"] == "info" and parte["altas"] == 1
        assert por_id[GALILEA]["texto"].startswith("Galilea (mercado): JP lo da disponible y "
                                                   "Biwenger sigue lesionado")

    # Uno nuestro que tambien esta en el mercado lleva los dos ambitos; un
    # objetivo de la orden entra aunque no este en el mercado.
    with tempfile.TemporaryDirectory() as d:
        c = _la_carpeta(d)
        c.orden.write_text(json.dumps({"fichar": [{"player_id": HINOJO}]}), encoding="utf-8")
        c.objetivos.write_text(json.dumps({"objetivos": [{"player_id": MOSCARDO}],
                                           "proteger": [{"player_id": 1}]}), encoding="utf-8")
        foto = _foto({HINOJO: "ok"}, mercado=(BOYE,))
        parte = c.una_vuelta_del_adelanto(foto, DESCARGA, _Red())
        por_id = {x["jugador_id"]: x for x in parte["divergencias"]}
        assert por_id[BOYE]["ambitos"] == ["nuestro", "mercado"]
        assert por_id[HINOJO]["ambitos"] == ["objetivo"]
        assert por_id[MOSCARDO]["ambitos"] == ["objetivo"]
        assert parte["vigilados"]["objetivo"] == 2


# ============================================================
# 4. EL LIBRO: ALCANZA, RECTIFICA, CAMBIA, CADUCA
# ============================================================

def test_biwenger_alcanza_y_jp_rectifica():
    with tempfile.TemporaryDirectory() as d:
        c = _la_carpeta(d)
        c.una_vuelta_del_adelanto(_foto(), DESCARGA, _Red())

        # 13:02 UTC: Biwenger ya pone a Boye en duda (foto de las 14:00 de
        # Madrid, 13:00 UTC); JP retira el golpe de Roberto; Moscardo pasa
        # de «Lesion de rodilla» a otra nota.
        filas = json.loads(FILAS_0512)
        for f in filas:
            if f["remote_player"] == str(ROBERTO):
                f.update({"status": "check", "desc": "Disponible"})
            if f["remote_player"] == str(MOSCARDO):
                f["desc"] = "rotura del ligamento"
        ahora = DESCARGA + timedelta(hours=2)
        foto = _foto({BOYE: "doubt"}, timestamp="2026-12-05T14:00:00")
        parte = c.una_vuelta_del_adelanto(foto, ahora, _Red(pagina=_pagina(json.dumps(filas))))

        nuevas = c.lineas()[3:]
        assert [(l["evento"], l["jugador_id"]) for l in nuevas] == [
            ("alcanza", BOYE), ("jp_rectifica", ROBERTO), ("cambia", MOSCARDO)], nuevas
        alcanza = nuevas[0]
        assert alcanza["estado_biwenger"] == "doubt" and alcanza["desde"] == "2026-12-05T11:02:00+00:00"
        assert alcanza["jp_desde"] == "2026-12-05T11:02:00+00:00"
        # Biwenger seguia en ok a las 07:12 UTC (antes de que viesemos a
        # JP): el minimo es 0; a las 13:00 UTC ya lo decia: como mucho 1,97 h.
        assert alcanza["biwenger_sin_cambiar_hasta"] == FOTO_0512_UTC
        assert alcanza["biwenger_de"] == "2026-12-05T13:00:00+00:00"
        assert alcanza["biwenger_de_la_cache"] is False
        assert alcanza["biwenger_sin_cambiar_hasta_de_la_cache"] is False
        assert alcanza["horas_por_delante_minimo"] == 0.0
        assert alcanza["horas_por_delante_maximo"] == 1.97
        assert nuevas[1]["estado_jp"] == "check" and nuevas[1]["horas_abierta"] == 2.0
        assert nuevas[2]["desc_jp"] == "rotura del ligamento"

        assert [x["jugador_id"] for x in parte["divergencias"]] == [MOSCARDO]
        assert parte["medida"]["alcanzadas"] == 1 and parte["medida"]["rectificadas_por_jp"] == 1
        assert parte["medida"]["mediana_horas_maximo"] == 1.97
        assert parte["medida"]["ultimas_alcanzadas"][0]["nombre"] == "Boyé"
        assert {e["evento"] for e in parte["eventos"]} == {"alcanza", "jp_rectifica", "cambia"}


def test_la_hora_de_biwenger_sale_de_la_cache_del_reset():
    """Con el catalogo de la foto igual al de la cache del reset, el dato de
    Biwenger es de cuando se guardo la cache, no de la foto: el minimo no se
    infla."""

    with tempfile.TemporaryDirectory() as d:
        c = _la_carpeta(d)
        foto = _foto()
        reset = datetime(2026, 12, 5, 6, 5, tzinfo=timezone.utc)
        c.cache_biwenger.write_text(json.dumps({"catalogo": {
            "guardado_en": int(reset.timestamp()), "valor": foto["catalog"]}}), encoding="utf-8")
        parte = c.una_vuelta_del_adelanto(foto, DESCARGA, _Red())
        assert parte["biwenger"] == {"de": "2026-12-05T06:05:00+00:00", "de_la_cache": True}
        # Y el libro apunta que esa hora es la de la cache.
        assert {l["biwenger_de_la_cache"] for l in c.lineas()} == {True}

        # Un catalogo pedido fresco pero IGUAL al de la cache no se distingue
        # de la cache: se le da la hora de la cache, que es lo prudente (el
        # minimo sale mas corto, nunca mas largo).
        foto_igual = _foto(timestamp="2026-12-05T15:00:00")
        assert A.biwenger_de_la_foto(foto_igual, c.cache_biwenger, zona=MADRID) == (reset, True)

        # Vueltas con Biwenger fresco (otro catalogo: cambio un precio) y aun
        # en ok hasta las 16:00 UTC (17:00 de Madrid en el sello); a las
        # 18:00 UTC ya en duda.
        foto_16 = _foto(timestamp="2026-12-05T17:00:00")
        foto_16["catalog"]["data"]["players"][str(GALILEA)]["price"] = 390000
        c.una_vuelta_del_adelanto(foto_16, datetime(2026, 12, 5, 16, 2, tzinfo=timezone.utc), _Red())
        # A las 17:00 UTC vuelve el catalogo de la cache (06:05): la ultima
        # hora en ok no se va hacia atras.
        foto_17 = _foto(timestamp="2026-12-05T18:00:00")
        c.una_vuelta_del_adelanto(foto_17, datetime(2026, 12, 5, 17, 2, tzinfo=timezone.utc), _Red())
        foto_18 = _foto({BOYE: "doubt"}, timestamp="2026-12-05T19:00:00")
        c.una_vuelta_del_adelanto(foto_18, datetime(2026, 12, 5, 18, 2, tzinfo=timezone.utc), _Red())
        alcanza = [l for l in c.lineas() if l["evento"] == "alcanza"]
        assert len(alcanza) == 1 and alcanza[0]["jugador_id"] == BOYE
        assert alcanza[0]["biwenger_sin_cambiar_hasta"] == "2026-12-05T16:00:00+00:00"
        assert alcanza[0]["horas_por_delante_minimo"] == 4.97
        assert alcanza[0]["horas_por_delante_maximo"] == 6.97
        # La hora de «alcanza» y la de «sin cambiar» son de fotos frescas.
        assert alcanza[0]["biwenger_de"] == "2026-12-05T18:00:00+00:00"
        assert alcanza[0]["biwenger_de_la_cache"] is False
        assert alcanza[0]["biwenger_sin_cambiar_hasta_de_la_cache"] is False

        # Un catalogo distinto del de la cache es de la hora de la foto, que
        # es la de Madrid de su sello.
        assert A.biwenger_de_la_foto(_foto({BOYE: "doubt"}), c.cache_biwenger, zona=MADRID) == (
            datetime(2026, 12, 5, 7, 12, 43, tzinfo=timezone.utc), False)


def test_la_hora_de_la_foto_es_la_de_madrid():
    """
    Revision del 05/12. `league_collector` sella la foto con
    `datetime.now().isoformat()`, SIN ZONA, y el job corre con
    `TZ: Europe/Madrid`. Leido como UTC, el dato de Biwenger salia 1 h mas
    tarde en invierno (2 en verano), y las horas por delante de «alcanza»,
    lo que el libro existe para medir, salian infladas en eso.

    El caso: JP dice «duda» de Boye a las 11:07 UTC. La foto de las 12:03 de
    Madrid (11:03 UTC) lo tiene en ok; la de las 13:03 de Madrid (12:03 UTC),
    en duda. Lo verdadero: minimo 0 (Biwenger seguia igual 4 min ANTES de
    ver a JP) y maximo 0,93 h. Leido como UTC salian 0,93 y 1,93, y el «abre»
    llevaba un dato de Biwenger (12:03) posterior a la vuelta (11:07).
    """

    jp_lo_dice = datetime(2026, 12, 5, 11, 7, tzinfo=timezone.utc)
    foto_ok = "2026-12-05T12:03:00"
    foto_duda = "2026-12-05T13:03:00"

    def dos_vueltas(**mas):
        with tempfile.TemporaryDirectory() as d:
            c = _la_carpeta(d)
            primera = c.una_vuelta_del_adelanto(_foto(timestamp=foto_ok), jp_lo_dice, _Red(), **mas)
            c.una_vuelta_del_adelanto(_foto({BOYE: "doubt"}, timestamp=foto_duda),
                                      jp_lo_dice + timedelta(hours=1), _Red(), **mas)
            de_boye = [l for l in c.lineas() if l["jugador_id"] == BOYE]
            return primera, de_boye

    def lo_verdadero(primera, de_boye):
        assert primera["biwenger"] == {"de": "2026-12-05T11:03:00+00:00", "de_la_cache": False}
        assert not any("posterior a la vuelta" in s for s in primera["sin_mirar"])
        abre, alcanza = de_boye
        assert abre["evento"] == "abre" and alcanza["evento"] == "alcanza"
        assert abre["biwenger_de"] == "2026-12-05T11:03:00+00:00" <= abre["cuando"]
        assert alcanza["biwenger_sin_cambiar_hasta"] == "2026-12-05T11:03:00+00:00"
        assert alcanza["biwenger_de"] == "2026-12-05T12:03:00+00:00"
        assert alcanza["horas_por_delante_minimo"] == 0.0, alcanza
        assert alcanza["horas_por_delante_maximo"] == 0.93, alcanza

    # Con la zona fija (Madrid), como el resto de las pruebas.
    lo_verdadero(*dos_vueltas())

    # En verano son dos horas: la J9 (16/10, 18:09 de Madrid = 16:09 UTC).
    assert A.biwenger_de_la_foto({"timestamp": "2026-10-16T18:09:23"}, Path("/nonexistent/x.json"),
                                 zona=MADRID) == (datetime(2026, 10, 16, 16, 9, 23, tzinfo=timezone.utc),
                                                  False)
    # Un sello con zona se respeta tal cual.
    assert A.biwenger_de_la_foto({"timestamp": "2026-12-05T11:03:00+00:00"}, Path("/nonexistent/x.json"),
                                 zona=MADRID)[0] == datetime(2026, 12, 5, 11, 3, tzinfo=timezone.utc)

    if PUEDE_CAMBIAR_LA_ZONA:
        # Sin `zona`, la local del proceso: en el job, `TZ: Europe/Madrid`.
        with _ZonaDelProceso("Europe/Madrid"):
            lo_verdadero(*dos_vueltas(zona=None))

        # Un proceso sin el TZ del colector (en UTC) leeria el sello 1 h
        # tarde: un dato de Biwenger POSTERIOR a la vuelta no puede ser, asi
        # que se toma la hora de la vuelta y se dice. Las horas salen mas
        # cortas (1,0 h de maximo), nunca mas largas (1,93 h).
        with _ZonaDelProceso("UTC"):
            primera, de_boye = dos_vueltas(zona=None)
        assert primera["biwenger"]["de"] == "2026-12-05T11:07:00+00:00"
        assert any("posterior a la vuelta" in s for s in primera["sin_mirar"]), primera["sin_mirar"]
        alcanza = de_boye[-1]
        assert alcanza["horas_por_delante_minimo"] == 0.0
        assert alcanza["horas_por_delante_maximo"] == 1.0


def test_las_abiertas_se_rehacen_del_libro():
    with tempfile.TemporaryDirectory() as d:
        c = _la_carpeta(d)
        c.una_vuelta_del_adelanto(_foto(), DESCARGA, _Red())
        c.estado.unlink()

        # Sin el fichero de abiertas, nada se vuelve a abrir.
        parte = c.una_vuelta_del_adelanto(_foto(), DESCARGA + timedelta(hours=1), _Red())
        assert len(c.lineas()) == 3 and parte["n"] == 3
        assert parte["abiertas_rehechas_del_libro"] is True

        # Y con el fichero roto, tampoco.
        c.estado.write_text("{roto", encoding="utf-8")
        c.una_vuelta_del_adelanto(_foto({BOYE: "injured"}), DESCARGA + timedelta(hours=2), _Red())
        assert [l["evento"] for l in c.lineas()[3:]] == ["alcanza"]

    rehechas = A.rehacer_las_abiertas([
        {"evento": "abre", "jugador_id": 1, "sentido": "jp_avisa", "cuando": "2026-12-01T10:00:00+00:00",
         "biwenger_de": "2026-12-01T09:00:00+00:00"},
        {"evento": "cambia", "jugador_id": 1, "sentido": "jp_avisa", "estado_jp": "injured",
         "biwenger_de": "2026-12-01T12:00:00+00:00"},
        {"evento": "abre", "jugador_id": 2, "sentido": "jp_avisa", "cuando": "x"},
        {"evento": "alcanza", "jugador_id": 2, "sentido": "jp_avisa"},
        {"evento": "abre", "jugador_id": "basura", "sentido": "jp_avisa"},
        "basura",
    ])
    assert list(rehechas) == ["1|jp_avisa"]
    assert rehechas["1|jp_avisa"]["estado_jp"] == "injured"
    assert rehechas["1|jp_avisa"]["biwenger_sin_cambiar_hasta"] == "2026-12-01T12:00:00+00:00"

    # Como en la vuelta, la ultima hora en que Biwenger seguia sin cambiar
    # no va hacia atras (un «cambia» con el catalogo de la cache del reset,
    # mas viejo), y se rehace de donde salio cada hora.
    rehechas = A.rehacer_las_abiertas([
        {"evento": "abre", "jugador_id": 1, "sentido": "jp_avisa", "cuando": "2026-12-01T10:00:00+00:00",
         "biwenger_de": "2026-12-01T09:00:00+00:00", "biwenger_de_la_cache": False},
        {"evento": "cambia", "jugador_id": 1, "sentido": "jp_avisa", "estado_jp": "doubt",
         "biwenger_de": "2026-12-01T06:05:00+00:00", "biwenger_de_la_cache": True},
    ])
    assert rehechas["1|jp_avisa"]["estado_jp"] == "doubt"
    assert rehechas["1|jp_avisa"]["biwenger_sin_cambiar_hasta"] == "2026-12-01T09:00:00+00:00"
    assert rehechas["1|jp_avisa"]["biwenger_sin_cambiar_hasta_de_la_cache"] is False
    assert rehechas["1|jp_avisa"]["biwenger_de_la_cache"] is False


def test_jp_viejo_no_abre_y_biwenger_cierra_igual():
    with tempfile.TemporaryDirectory() as d:
        c = _la_carpeta(d)
        c.una_vuelta_del_adelanto(_foto(), DESCARGA, _Red())

        # Una hora despues queda en la cache una lectura buena de JP en la
        # que Roberto YA sale «check/Disponible» (la vuelta que la bajo no
        # llego a comparar: se cayo despues de leer). Con ella, valida,
        # Roberto se daria por rectificado.
        filas = json.loads(FILAS_0512)
        for f in filas:
            if f["remote_player"] == str(ROBERTO):
                f.update({"status": "check", "desc": "Disponible"})
        buena = M.leer_el_mercado(ahora=DESCARGA + timedelta(hours=1), ruta=c.cache_jp,
                                  pedir=_Red(pagina=_pagina(json.dumps(filas))))
        assert buena["ok"] and buena["jugadores"][ROBERTO]["estado"] == "check"

        # Siete horas despues de esa lectura, la red falla: JP es viejo. No
        # se abre nada nuevo (Hinojo pasa a ser nuestro y JP lo tiene en
        # duda), pero Biwenger si cierra a Boye.
        rota = _Red(falla=RuntimeError("HTTP 403"))
        ahora = DESCARGA + timedelta(hours=8)
        foto = _foto({BOYE: "doubt", HINOJO: "ok"}, my_team=(BOYE, ROBERTO, HINOJO),
                     timestamp="2026-12-05T20:00:00")
        parte = c.una_vuelta_del_adelanto(foto, ahora, rota)
        assert not parte["jp"]["valido"] and parte["jp"]["edad_horas"] == 7.0
        assert rota.veces == 1
        assert any("no abre ni cierra" in s for s in parte["sin_mirar"])
        assert any("HTTP 403" in s for s in parte["sin_mirar"])
        assert [(l["evento"], l["jugador_id"]) for l in c.lineas()[3:]] == [("alcanza", BOYE)]
        # Y Roberto no se da por rectificado con un JP viejo, aunque ese JP
        # viejo ya lo de por disponible: ninguna linea jp_rectifica, y sigue
        # abierto.
        assert not [l for l in c.lineas() if l["evento"] == "jp_rectifica"]
        assert ROBERTO in {x["jugador_id"] for x in parte["divergencias"]}


def test_fuera_de_vista_se_sigue_y_caduca():
    with tempfile.TemporaryDirectory() as d:
        c = _la_carpeta(d)
        c.una_vuelta_del_adelanto(_foto(), DESCARGA, _Red())

        # Moscardo sale del mercado: no se enseña, pero se sigue midiendo.
        sin_mercado = _foto(mercado=())
        parte = c.una_vuelta_del_adelanto(sin_mercado, DESCARGA + timedelta(hours=1), _Red())
        assert MOSCARDO not in {x["jugador_id"] for x in parte["divergencias"]}
        assert parte["abiertas_fuera_de_vista"] == 1
        parte = c.una_vuelta_del_adelanto(_foto({MOSCARDO: "injured"}, mercado=()),
                         DESCARGA + timedelta(hours=2), _Red())
        assert [(l["evento"], l["jugador_id"]) for l in c.lineas()[3:]] == [("alcanza", MOSCARDO)]

        # A los 31 dias con JP diciendo lo mismo, caduca (y no se reabre en
        # la misma vuelta).
        parte = c.una_vuelta_del_adelanto(_foto(), DESCARGA + timedelta(days=31), _Red())
        caducan = [l for l in c.lineas() if l["evento"] == "caduca"]
        assert sorted(l["jugador_id"] for l in caducan) == [BOYE, ROBERTO]
        assert parte["n"] == 1 and parte["divergencias"][0]["jugador_id"] == MOSCARDO
        assert parte["medida"]["caducadas"] == 2


# ============================================================
# 5. NUNCA LANZA
# ============================================================

def test_nunca_lanza():
    basuras = (None, "", "x", 3, [], {}, {"catalog": "x"}, {"catalog": {"data": {"players": []}}},
               {"my_team": "x", "market": {"sales": "x"}, "timestamp": "no es hora"},
               {"my_team": [None, 3, {"id": "x"}], "market": {"sales": [None, {"player": "7"}]}})
    with tempfile.TemporaryDirectory() as d:
        c = _la_carpeta(d)
        for basura in basuras:
            parte = c.una_vuelta_del_adelanto(basura, DESCARGA, _Red(falla=ValueError("nada")))
            assert isinstance(parte, dict) and parte["n"] == 0, (basura, parte)
            assert parte["ok"] is False and parte["sin_mirar"]
        # Con la carpeta del libro imposible (un fichero donde va una carpeta).
        tapon = Path(d) / "tapon"
        tapon.write_text("x", encoding="utf-8")
        parte = A.la_vuelta(_foto(), ahora=DESCARGA, libro=tapon / "libro.jsonl",
                            estado=tapon / "estado.json", cache_jp=tapon / "jp.json",
                            cache_biwenger=tapon / "c.json", orden=tapon / "o.json",
                            objetivos=tapon / "x.json", pedir=_Red())
        assert parte["n"] == 3 and any("libro" in s for s in parte["sin_mirar"])

    for basura in (None, "x", 3, [], {}):
        A.comparar(basura, basura, basura, basura, ahora=basura, jp_leido_en=basura,
                   jp_valido=True, biwenger_de=basura)
        A.la_medida(basura)
        A.rehacer_las_abiertas(basura)
        A.los_ambitos(basura, basura)
        A.sentido(basura, basura)
        A.biwenger_de_la_foto(basura, Path("/nonexistent/x.json"))
        M.extraer(basura)
        M.fila(basura)
    # Y si revienta algo que no se esperaba, `la_vuelta` tampoco lanza.
    original = A._la_vuelta_del_adelanto

    def revienta(*args, **kwargs):
        raise MemoryError("sin memoria")

    try:
        A._la_vuelta_del_adelanto = revienta
        parte = A.la_vuelta(_foto(), ahora=DESCARGA)
        assert parte["ok"] is False and parte["n"] == 0 and "sin memoria" in parte["sin_mirar"][0]
    finally:
        A._la_vuelta_del_adelanto = original

    # Una abierta rota no tumba las demas.
    salida = A.comparar({}, {}, {}, {"a": "basura", "b": {"jugador_id": "x"},
                                     "c": {"jugador_id": 5, "sentido": "jp_avisa",
                                           "desde": "2026-12-05T10:00:00+00:00"}},
                        ahora=DESCARGA, jp_leido_en=None, jp_valido=False, biwenger_de=None)
    assert list(salida["abiertas"]) == ["c"] and salida["eventos"] == []


# ============================================================
# 6. EL INTERRUPTOR Y SUS CABLES
# ============================================================

def test_el_interruptor_nace_apagado_y_con_frase():
    from src.telemetry.el_tablon import QUE_HACE

    assert A.ENV == ENV
    for valor in (None, "", "0", "no", "false", "off"):
        with _Entorno(**{ENV: valor}):
            assert not A.activo(), valor
    for valor in ("1", "true", "si", "yes", " SI "):
        with _Entorno(**{ENV: valor}):
            assert A.activo(), valor
    assert len(QUE_HACE.get(ENV) or "") > 40


def test_apagado_el_status_es_identico_y_encendido_publica():
    import copy

    from src.telemetry import dashboard_state as D

    llamadas = []
    original = A.la_vuelta

    def espia(snapshot, **kwargs):
        llamadas.append(snapshot)
        return {"ok": True, "n": 0, "divergencias": []}

    dashboard = {"meta": {"x": 1}, "roster": {"players": []}}
    antes = copy.deepcopy(dashboard)
    try:
        A.la_vuelta = espia
        with _Entorno(**{ENV: None}):
            assert D._publicar_el_adelanto_jp(dashboard, _foto()) == antes
            assert llamadas == [] and "adelanto_jp" not in dashboard
        with _Entorno(**{ENV: "1"}):
            salida = D._publicar_el_adelanto_jp(dashboard, _foto())
            assert len(llamadas) == 1 and salida["adelanto_jp"] == {
                "ok": True, "n": 0, "divergencias": []}

        def rota(snapshot, **kwargs):
            raise RuntimeError("se rompio")

        A.la_vuelta = rota
        with _Entorno(**{ENV: "1"}):
            salida = D._publicar_el_adelanto_jp({}, _foto())
            assert salida["adelanto_jp"]["ok"] is False
            assert "se rompio" in salida["adelanto_jp"]["sin_mirar"][0]
    finally:
        A.la_vuelta = original

    # Va al final del montaje, despues de la auditoria.
    import inspect

    fuente = inspect.getsource(D.build_dashboard_state)
    assert "dashboard = _publicar_el_adelanto_jp(dashboard, snapshot)" in fuente
    assert fuente.index("_publicar_el_adelanto_jp(") > fuente.index('dashboard["consistency"]')


def test_el_libro_se_guarda_y_las_caches_no():
    from src.estado.los_libros import LIBROS, NO_SON_LIBROS, existentes

    rutas = [l["ruta"] for l in LIBROS]
    assert A.LIBRO.as_posix() in rutas
    no_libros = [r for r, _ in NO_SON_LIBROS]
    assert M.CACHE.as_posix() in no_libros and A.ABIERTAS.as_posix() in no_libros

    # `guardar_los_libros.py` añade lo que dice `existentes`: con el libro en
    # el disco, entra; sin el (interruptor apagado), no.
    with tempfile.TemporaryDirectory() as d:
        assert A.LIBRO.as_posix() not in existentes(d)
        libro = Path(d) / A.LIBRO
        libro.parent.mkdir(parents=True)
        libro.write_text("{}\n", encoding="utf-8")
        assert A.LIBRO.as_posix() in existentes(d)

    # Y el .gitignore lo deja pasar (las caches no).
    gitignore = (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "!/" + A.LIBRO.as_posix() in gitignore
    assert "!/" + M.CACHE.as_posix() not in gitignore


def test_ningun_motor_lo_lee():
    """SIN efecto en el once ni en compras o ventas: fuera de sus pruebas,
    solo `dashboard_state` importa el adelanto, y solo el adelanto importa
    el lector."""

    quien = {"el_adelanto_jp": set(), "jornada_perfecta_mercado": set()}
    for carpeta in ("src", "scripts"):
        for fichero in (RAIZ / carpeta).rglob("*.py"):
            if fichero.name.startswith("test_"):
                continue
            try:
                arbol = ast.parse(fichero.read_text(encoding="utf-8", errors="replace"))
            except SyntaxError:
                continue
            relativo = fichero.relative_to(RAIZ).as_posix()
            for nodo in ast.walk(arbol):
                nombres = []
                if isinstance(nodo, ast.ImportFrom):
                    nombres = [nodo.module or ""] + [a.name for a in nodo.names]
                elif isinstance(nodo, ast.Import):
                    nombres = [a.name for a in nodo.names]
                for modulo in quien:
                    if any(n.split(".")[-1] == modulo for n in nombres):
                        quien[modulo].add(relativo)
    assert quien["el_adelanto_jp"] == {"src/telemetry/dashboard_state.py"}, quien
    # LAS ALARMAS (V3, arreglo b, 09/12/2026) leen la cache del lector por
    # una sola puerta, `las_alarmas.la_lectura_de_jp`, con `refrescar=False`
    # (nunca piden a JP) y solo para avisar: tampoco son un motor.
    assert quien["jornada_perfecta_mercado"] == {"src/intelligence/el_adelanto_jp.py",
                                                 "src/telemetry/las_alarmas.py"}, quien

    # Y en las alarmas, SOLO por esa puerta (revision del 09/12): el lector
    # se importa dentro de `la_lectura_de_jp` y en ningun otro sitio (nada
    # al importarse el modulo), y cada llamada a `leer_el_mercado` lleva
    # `refrescar=False`. Un import del lector en la cabecera de
    # `las_alarmas.py` ya no pasaria por aqui sin que se note.
    arbol = ast.parse((RAIZ / "src" / "telemetry" / "las_alarmas.py").read_text(encoding="utf-8"))
    dentro = {}
    for funcion in ast.walk(arbol):
        if isinstance(funcion, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for nodo in ast.walk(funcion):
                dentro.setdefault(id(nodo), funcion.name)
    imports, llamadas = [], []
    for nodo in ast.walk(arbol):
        nombres = []
        if isinstance(nodo, ast.ImportFrom):
            nombres = [nodo.module or ""] + [a.name for a in nodo.names]
        elif isinstance(nodo, ast.Import):
            nombres = [a.name for a in nodo.names]
        if any(n.split(".")[-1] == "jornada_perfecta_mercado" for n in nombres):
            imports.append(dentro.get(id(nodo)))
        if (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute)
                and nodo.func.attr == "leer_el_mercado"):
            refrescar = [k.value for k in nodo.keywords if k.arg == "refrescar"]
            llamadas.append((dentro.get(id(nodo)),
                             [isinstance(v, ast.Constant) and v.value is False for v in refrescar]))
    assert imports == ["la_lectura_de_jp"], imports
    assert llamadas == [("la_lectura_de_jp", [True])], llamadas


def test_esta_en_la_verja():
    from scripts.run_validation_gate import TESTS

    assert "src.analysis.test_el_adelanto_jp_v1" in TESTS


if __name__ == "__main__":
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for prueba in pruebas:
        prueba()
        print(f"ok  {prueba.__name__}")
    print(f"{len(pruebas)} pruebas en verde")
