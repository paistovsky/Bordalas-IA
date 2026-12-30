"""
PEPE CON NOMBRE PROPIO (30/12/2026, orden del dueño). Guardias de
`NOMBRE_DE_PEPE` en `src/biwenger/client.py`.

SINTOMA (30/12/2026)

    Desde la vuelta de la 01:07 del 30/12 (la de las 00:17 entro), todas
    fallan en el login: 403 «Not allowed». El dueño entra bien con su
    contraseña. Desde otro servidor (no GitHub), la misma peticion de
    login vacia contesta 403 «Not allowed» con el nombre por defecto de la
    libreria (`python-requests/x.y`) y 401 «E-mail o contraseña no
    válidos» (la respuesta normal) con otro nombre. El catalogo publico,
    igual: 403 con `python-requests`, 200 con otro nombre.

LO QUE SE FIJA

    1. Toda peticion de `BiwengerClient.session` sale con el nombre de
       Pepe: en el login, en la cuenta, y despues de que otros añadan sus
       cabeceras (Authorization, X-League, X-User, X-Version).
    2. Pepe dice lo que es: nunca el nombre por defecto de la libreria
       ni uno de navegador o de la app (Mozilla, Chrome, Safari,
       AppleWebKit, Gecko, Edge, Opera, Biwenger).

Sin red y sin credenciales de verdad: el adaptador HTTP es de mentira.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).parents[2]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import requests                                          # noqa: E402

import src.biwenger.client as C                           # noqa: E402


DE_NAVEGADOR = ("mozilla", "chrome", "safari", "applewebkit", "gecko",
                "edge", "opera", "biwenger", "python-requests")


class _Entorno:
    """Pone unas credenciales de mentira y lo deja todo como estaba."""

    def __init__(self, **valores):
        self.valores = valores
        self.antes = {}

    def __enter__(self):
        for k, v in self.valores.items():
            self.antes[k] = os.environ.get(k)
            os.environ[k] = v
        return self

    def __exit__(self, *_):
        for k, v in self.antes.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class _Adaptador(requests.adapters.HTTPAdapter):
    """Contesta sin salir a la red y guarda lo que se iba a mandar."""

    def __init__(self, enviadas, cuerpo):
        super().__init__()
        self.enviadas = enviadas
        self.cuerpo = cuerpo

    def send(self, request, **kwargs):              # noqa: D401
        self.enviadas.append(request)
        r = requests.Response()
        r.status_code = 200
        r._content = self.cuerpo(request.url).encode("utf-8")
        r.headers["Content-Type"] = "application/json"
        r.url = request.url
        r.request = request
        return r


def _cuerpo(url):
    if url.endswith("/auth/login"):
        return '{"token": "de-mentira"}'
    if url.endswith("/account"):
        return ('{"status": 200, "data": {"leagues": [{"id": 2165477, '
                '"name": "El Chiringuito", "user": {"id": 14175949}}], "dailyStreak": 1}}')
    return '{"status": 200, "data": {}}'


def _cliente(enviadas):
    with _Entorno(BIWENGER_USERNAME="nadie@ejemplo.invalid",
                  BIWENGER_PASSWORD="de-mentira", BIWENGER_LEAGUE_ID="2165477"):
        c = C.BiwengerClient()
    adaptador = _Adaptador(enviadas, _cuerpo)
    c.session.mount("https://", adaptador)
    c.session.mount("http://", adaptador)
    return c


def test_el_nombre_dice_lo_que_es():
    nombre = C.NOMBRE_DE_PEPE
    assert isinstance(nombre, str) and nombre.strip() == nombre and nombre, nombre
    assert nombre.lower().startswith("pepe"), nombre
    for palabra in DE_NAVEGADOR:
        assert palabra not in nombre.lower(), (palabra, nombre)


def test_todas_las_peticiones_salen_con_el_nombre_de_pepe():
    enviadas = []
    c = _cliente(enviadas)
    assert c.session.headers["User-Agent"] == C.NOMBRE_DE_PEPE

    c.login()
    with _Entorno(BIWENGER_LEAGUE_ID="2165477"):
        c.select_league()
    # Lo que añaden otros (write_client pone X-Version) no lo quita.
    c.session.headers.update({"X-Version": "999"})
    c.session.get(f"{c.BASE_URL}/competitions/la-liga/data",
                  params={"lang": "es", "score": 5})

    rutas = [p.url.split("?")[0].rsplit("/api/v2", 1)[-1] for p in enviadas]
    assert rutas[:2] == ["/auth/login", "/account"], rutas
    assert rutas[-1] == "/competitions/la-liga/data", rutas
    for p in enviadas:
        ua = p.headers.get("User-Agent")
        assert ua == C.NOMBRE_DE_PEPE, (p.url, ua)
        assert "python-requests" not in (ua or ""), (p.url, ua)


def test_un_cliente_nuevo_no_hereda_el_nombre_de_la_libreria():
    # La sesion nueva de `requests` trae `python-requests/x.y`: el
    # constructor lo cambia siempre, tambien si se crean varios (el de
    # escritura construye el suyo) y con la sesion ya envuelta por
    # `peticiones.envolver` (contador y reintento del 429).
    for _ in range(3):
        enviadas = []
        c = _cliente(enviadas)
        assert getattr(c.session, "_bordalas_envuelta", False)
        c.session.get(f"{c.BASE_URL}/market")
        assert [p.headers.get("User-Agent") for p in enviadas] == [C.NOMBRE_DE_PEPE]


TESTS = [
    test_el_nombre_dice_lo_que_es,
    test_todas_las_peticiones_salen_con_el_nombre_de_pepe,
    test_un_cliente_nuevo_no_hereda_el_nombre_de_la_libreria,
]


def main() -> None:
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
