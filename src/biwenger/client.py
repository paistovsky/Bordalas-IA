import json
import os
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


# ============================================================
# UN SOLO CLIENTE POR VUELTA
# ============================================================
#
#     Cada colector construía el suyo y hacía su propio login.
#     Dos colectores = dos `POST /auth/login` y dos
#     `GET /account` por vuelta, para la misma sesión.
#
#     Un proceso es exactamente un ciclo -el workflow arranca
#     uno por vuelta-, así que cachear el cliente aquí no cruza
#     ciclos: cuando el proceso muere, la sesión muere con él.
_CLIENTE_DEL_CICLO: dict = {}


# ============================================================
# PEPE CON NOMBRE PROPIO (30/12/2026, orden del dueño)
# ============================================================
#
#     Desde la noche del 29 al 30/12 (la vuelta de las 00:17 entro,
#     la de la 01:07 ya no), Biwenger contesta 403 «Not allowed» a
#     todo lo que llega con el nombre por defecto de la libreria
#     (`python-requests/x.y`), tambien al catalogo publico. No es la
#     cuenta ni GitHub: desde otro servidor, la misma peticion vacia
#     de login con ese nombre da 403 y con otro nombre da 401
#     («E-mail o contraseña no válidos»), que es la respuesta normal.
#
#     Pepe se presenta con su propio nombre: dice lo que es, un
#     programa llamado Pepe. NO se hace pasar por un navegador ni por
#     la app (ni Mozilla, ni Chrome, ni la cabecera de la app). Todas
#     las llamadas a Biwenger salen de `BiwengerClient.session`, asi
#     que basta con ponerlo aqui. Si Biwenger cerrara tambien este
#     nombre, NO se cambia por uno de navegador: se le dice al dueño.
NOMBRE_DE_PEPE = "Pepe/1.0"


def cliente_del_ciclo() -> "BiwengerClient":
    """
    El cliente de esta vuelta, con sesión ya iniciada.

    Nunca devuelve uno a medio autenticar: si el login falla, la
    excepción sube y no se cachea nada, para que el siguiente
    que llame lo vuelva a intentar en vez de heredar un cliente
    roto.
    """

    # UN SOLO LOGIN (31/12/2026, V8): con su interruptor, si Biwenger ya ha
    # frenado a Pepe en este proceso (403 o 429), falla en el acto con el
    # error del freno: ni se intenta entrar otra vez ni se da el cliente
    # (frenado) a quien lo pide. Apagado, nada. Ver
    # `src/biwenger/un_solo_login.py`.
    _un_solo_login("si_frena_que_pare")

    if "value" not in _CLIENTE_DEL_CICLO:

        nuevo = BiwengerClient()
        nuevo.login()
        liga = nuevo.select_league()
        print(f"Liga: {liga.get('name')} ({nuevo.league_id}); en la cuenta: "
              f"{[(l.get('name'), l.get('id')) for l in getattr(nuevo, 'leagues', [])]}")

        _CLIENTE_DEL_CICLO["value"] = nuevo

    return _CLIENTE_DEL_CICLO["value"]


# LAS LIGAS (22/10/2026): en la que juega Pepe, por su id. La de El
# Chiringuito, si no se dice otra cosa.
LIGA_POR_DEFECTO = 2165477
LAS_LIGAS = Path(__file__).parents[2] / "config" / "las_ligas.json"


def la_liga_que_juega(ruta=None, entorno=None) -> int:
    """
    El id de la liga en la que juega Pepe: `BIWENGER_LEAGUE_ID` si está
    (manda, para cambiar de liga desde el workflow), si no la `activa` de
    `config/las_ligas.json`, y si no se puede leer, El Chiringuito. Nunca
    lanza.
    """

    try:
        valor = (os.environ if entorno is None else entorno).get("BIWENGER_LEAGUE_ID")
        if valor and str(valor).strip().isdigit():
            return int(str(valor).strip())
    except Exception:                               # noqa: BLE001
        pass
    try:
        datos = json.loads(Path(ruta or LAS_LIGAS).read_text())
        activa = datos.get("activa")
        if isinstance(activa, int) and not isinstance(activa, bool):
            return activa
        if isinstance(activa, str) and activa.strip().isdigit():
            return int(activa.strip())
    except Exception:                               # noqa: BLE001
        pass
    return LIGA_POR_DEFECTO


def reset_cliente_del_ciclo() -> None:
    """Para las pruebas y para quien ejecute varios ciclos.

    UN SOLO LOGIN (31/12/2026, V8): con su interruptor, el escritor que ya
    tenia el cliente de la vuelta se queda con el suyo, y el freno y la
    cuenta de logins NO se tocan: son del proceso."""

    _CLIENTE_DEL_CICLO.clear()


# ============================================================
# UN SOLO LOGIN (31/12/2026, V8)
# ============================================================
#
#     Con `BORDALAS_UN_SOLO_LOGIN` (nace APAGADO), el escritor usa el
#     cliente de la vuelta (un solo login por proceso) y, si Biwenger
#     contesta 403 (a la primera) o 429 (al segundo seguido: el primero se
#     espera, como mucho 5 s, y se repite una vez; V8.1), Pepe deja de
#     llamarle en lo que queda de este proceso («Biwenger frena: HTTP ...»,
#     una linea; los pasos sueltos del workflow son otros procesos y entran
#     cada uno). Todo vive en
#     `src/biwenger/un_solo_login.py`, que es el unico que lee el
#     interruptor; aqui solo se le llama. Apagado, cada llamada vuelve sin
#     hacer nada: ni una capa en la sesion, ni una linea, ni una peticion.

def _un_solo_login(que: str, *argumentos) -> None:
    """Llama a `un_solo_login.<que>(*argumentos)`. Si el modulo no se
    pudiera importar, nada (lo de siempre). El freno SI sube: es su
    trabajo."""

    try:
        from src.biwenger import un_solo_login as _modulo
    except Exception:                               # noqa: BLE001
        return

    getattr(_modulo, que)(*argumentos)


# ============================================================
# BIWENGER NO DEJA ENTRAR (30/12/2026)
# ============================================================
#
#     Desde las 00:07 UTC del 30/12 cada vuelta cae en `login()` con
#     «403 Client Error: Forbidden» a secas, y el registro no decia que
#     habia contestado Biwenger ({"status":403,"message":"Not allowed"}).
#     Ahora, antes de lanzar la MISMA excepcion de siempre, una linea:
#
#         Biwenger no deja entrar: HTTP 403 «Not allowed»
#
#     SIN INTERRUPTOR porque solo cambia el texto del log: el mismo tipo
#     de excepcion, el mismo efecto y el mismo codigo de salida (la huella
#     de `test_el_panel_si_cae_la_vuelta_v1`). Nunca el email, la
#     contraseña ni el token: el registro de Actions de un repo publico lo
#     lee cualquiera. Si Biwenger los devolviera en el mensaje se tachan,
#     y cualquier email tambien; el mensaje, como mucho 200 caracteres.
#
#     Apuntar la caida (data/telemetry/la_vuelta_caida.json) va aparte,
#     detras de su interruptor, y solo en la vuelta de V10 (un login de
#     una prueba o de una sonda no lo toca):
#     `src/telemetry/el_panel_si_cae_la_vuelta.py`.
#
#     ENTRAR ES LOGIN Y CUENTA (arreglo de la revision del 30/12). El
#     login con token no basta: si Biwenger deja hacer login pero cierra
#     GET /account (la cuenta, que pide `select_league`), la vuelta cae
#     igual. Asi que `get_account` dice lo mismo que el login cuando
#     Biwenger no contesta bien (la linea y, con su interruptor, la caida
#     con el paso «cuenta»), y que se entra (`apuntar_que_entra`) se apunta
#     al final de `select_league`, con la liga ya elegida, y no en el login.

MAX_MENSAJE_DE_BIWENGER = 200


def _tachado(texto, secretos=()) -> str:
    """Una linea, sin los secretos, sin emails y como mucho 200
    caracteres (se tacha antes de cortar). Nunca lanza.

    Los secretos se tachan sobre el texto CRUDO, antes de juntar los
    espacios (una contraseña con dos espacios o un tabulador ya no se
    pareceria a la del mensaje juntado), y despues otra vez con sus
    espacios juntados. Cualquier secreto que no este vacio, sea cual sea
    su largo, y el mas largo primero (por si uno va dentro de otro)."""

    try:
        validos = sorted(
            {s for s in (secretos or ()) if isinstance(s, str) and s},
            key=len, reverse=True,
        )
        crudo = str(texto)
        for secreto in validos:
            crudo = crudo.replace(secreto, "***")
        linea = " ".join(crudo.split())
        for secreto in validos:
            junto = " ".join(secreto.split())
            if junto:
                linea = linea.replace(junto, "***")
        from src.telemetry.el_panel_si_cae_la_vuelta import limpio

        return (limpio(linea) or "")[:MAX_MENSAJE_DE_BIWENGER]
    except Exception:                               # noqa: BLE001
        return "sin mensaje"


def lo_que_dice_biwenger(response, secretos=()) -> tuple:
    """`(codigo, mensaje)` de una respuesta: el codigo HTTP y el `message`
    de su JSON (si no lo trae, la razon HTTP), ya tachado. Nunca lanza."""

    try:
        codigo = int(getattr(response, "status_code", None))
    except (TypeError, ValueError):
        codigo = None

    mensaje = None

    try:
        datos = response.json()
        if isinstance(datos, dict) and isinstance(datos.get("message"), str):
            mensaje = datos["message"].strip() or None
    except Exception:                               # noqa: BLE001
        mensaje = None

    if not mensaje:
        razon = getattr(response, "reason", None)
        mensaje = razon if isinstance(razon, str) and razon.strip() else "sin mensaje"

    return codigo, _tachado(mensaje, secretos)


def la_linea_de_no_deja_entrar(codigo, mensaje) -> str:
    return (
        f"Biwenger no deja entrar: HTTP "
        f"{codigo if codigo is not None else '?'} «{mensaje}»"
    )


def _es_el_limite(error) -> bool:
    """Si es el 429 que no cede (`LimiteDePeticiones`). Nunca lanza."""

    try:
        from src.biwenger.peticiones import LimiteDePeticiones

        return isinstance(error, LimiteDePeticiones)
    except Exception:                               # noqa: BLE001
        return False


def _apuntar_la_caida(paso, codigo, mensaje) -> None:
    """Detras de BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA (lo lee su modulo;
    apagado, o fuera de la vuelta de V10, no hace nada). Nunca lanza."""

    try:
        from src.telemetry import el_panel_si_cae_la_vuelta as _caida

        _caida.apuntar_la_caida(paso, codigo, mensaje)
    except Exception:                               # noqa: BLE001
        pass


def _no_deja_entrar(paso, error, response=None, secretos=()) -> None:
    """Cuando Biwenger no contesta bien en un paso de entrar: con
    respuesta, la linea «Biwenger no deja entrar» y la caida con su codigo y
    su mensaje; sin respuesta (red, tiempo), la caida con el nombre del
    error. Un 429 que no cede no es una vuelta caida: nada. Nunca lanza."""

    try:
        if _es_el_limite(error):
            return

        if response is None:
            _apuntar_la_caida(paso, None, type(error).__name__)
            return

        codigo, mensaje = lo_que_dice_biwenger(response, secretos)

        try:
            print(la_linea_de_no_deja_entrar(codigo, mensaje))
        except Exception:                           # noqa: BLE001
            pass

        _apuntar_la_caida(paso, codigo, mensaje)
    except Exception:                               # noqa: BLE001
        pass


def _apuntar_que_entra() -> None:
    """Lo mismo, despues de entrar de verdad (login, cuenta y liga: el final
    de `select_league`). Nunca lanza."""

    try:
        from src.telemetry import el_panel_si_cae_la_vuelta as _caida

        _caida.apuntar_que_entra()
    except Exception:                               # noqa: BLE001
        pass


class BiwengerClient:
    """Cliente básico para interactuar con la API de Biwenger."""

    BASE_URL = "https://biwenger.as.com/api/v2"

    def __init__(self) -> None:
        load_dotenv()

        self.username = os.getenv("BIWENGER_USERNAME")
        self.password = os.getenv("BIWENGER_PASSWORD")

        if not self.username or not self.password:
            raise RuntimeError(
                "No se han encontrado BIWENGER_USERNAME "
                "y/o BIWENGER_PASSWORD en .env"
            )

        self.token: str | None = None
        self.league_id: int | None = None
        self.user_id: int | None = None

        # La liga elegida, guardada. Sin esto, quien comparte el
        # cliente tendria que volver a pedir `/account` solo
        # para tenerla — que es justo la peticion que se acaba de
        # quitar.
        self.league: dict[str, Any] | None = None

        self.session = requests.Session()

        # UN SOLO LOGIN (31/12/2026, V8): con su interruptor, la capa que ve
        # cada respuesta de verdad (cuenta los logins, frena con un 403, con
        # un 429 espera y repite una vez y frena al segundo seguido, V8.1, y
        # entra otra vez con un 401) va DEBAJO del contador y del reintento
        # del 429; la que corta las llamadas frenadas, ENCIMA (despues de
        # `envolver`). Apagado, las dos no hacen nada y nunca lanzan.
        _un_solo_login("por_debajo", self)

        # CONTAR Y AGUANTAR (27/09/2026)
        #
        #     Cada peticion queda anotada por endpoint, y un 429
        #     se reintenta con espera creciente en vez de tumbar
        #     el ciclo. No cambia ninguna llamada: le pone un
        #     contador delante y un reintento detras.
        #
        #     Va aqui, en el constructor, para que valga para
        #     TODO el que use este cliente -incluidos los
        #     colectores, que llaman a `client.session.get`
        #     directamente- y no solo para los metodos de esta
        #     clase.
        from src.biwenger.peticiones import envolver

        envolver(self.session)

        _un_solo_login("por_encima", self)

        self.session.headers.update(
            {
                "Content-Type": "application/json",
                "Accept": "application/json, text/plain, */*",
                "X-Lang": "es",
                # PEPE CON NOMBRE PROPIO (30/12/2026, orden del dueño).
                # Ver `NOMBRE_DE_PEPE`.
                "User-Agent": NOMBRE_DE_PEPE,
            }
        )

    # --------------------------------------------------
    # AUTENTICACIÓN
    # --------------------------------------------------

    def login(self) -> None:
        """Inicia sesión y obtiene el token de Biwenger."""

        try:
            response = self.session.post(
                f"{self.BASE_URL}/auth/login",
                json={
                    "email": self.username,
                    "password": self.password,
                },
            )
        except Exception as error:
            # Sin respuesta (red, tiempo): se apunta, si su interruptor
            # esta puesto, y sube la misma excepcion. Un 429 que no cede
            # no es una vuelta caida (V10 se retira con 0 y el job sale
            # verde): no se apunta.
            if not _es_el_limite(error):
                _apuntar_la_caida("login", None, type(error).__name__)
            raise

        try:
            response.raise_for_status()
        except Exception:
            # BIWENGER NO DEJA ENTRAR (30/12/2026): la linea y, detras de
            # su interruptor, la vuelta caida. Luego, la misma excepcion.
            codigo, mensaje = lo_que_dice_biwenger(
                response, (self.username, self.password)
            )
            try:
                print(la_linea_de_no_deja_entrar(codigo, mensaje))
            except Exception:                       # noqa: BLE001
                pass
            _apuntar_la_caida("login", codigo, mensaje)
            raise

        data = response.json()

        if "token" not in data:
            raise RuntimeError("Biwenger no ha devuelto un token.")

        self.token = data["token"]

        self.session.headers.update(
            {
                "Authorization": f"Bearer {self.token}",
            }
        )

    # --------------------------------------------------
    # CUENTA / LIGA
    # --------------------------------------------------

    def get_account(self) -> dict[str, Any]:
        """Obtiene la información de la cuenta."""

        self._check_login()

        try:
            response = self.session.get(
                f"{self.BASE_URL}/account"
            )
        except Exception as error:
            # ENTRAR ES LOGIN Y CUENTA (30/12/2026): sin respuesta, se
            # apunta (con su interruptor) y sube la misma excepcion.
            _no_deja_entrar("cuenta", error)
            raise

        try:
            response.raise_for_status()
        except Exception as error:
            # La linea y, detras de su interruptor, la vuelta caida. Luego,
            # la misma excepcion.
            _no_deja_entrar(
                "cuenta", error, response, (self.username, self.password)
            )
            raise

        data = response.json()

        if data.get("status") != 200:
            raise RuntimeError(
                f"Error obteniendo cuenta: {data}"
            )

        return data["data"]

    def select_league(self) -> dict[str, Any]:
        """
        Selecciona la liga en la que juega Pepe.

        LA LIGA, POR SU ID (22/10/2026). Antes era la PRIMERA de la cuenta
        (`leagues[0]`). El dueño se apuntó sin querer a una segunda liga
        ('Reto el clásico'): si Biwenger la pusiera delante, Pepe pujaría y
        vendería en la liga equivocada (con la puja por Boyé viva). Ahora:
        la de `BIWENGER_LEAGUE_ID` si está o la `activa` de
        `config/las_ligas.json`; si esa liga no está en la cuenta, se para
        (RuntimeError): nunca juega en otra.

        OJO: CAMBIAR DE LIGA AUN NO SE PUEDE. Los libros de data/ y la orden
        no llevan liga (revision del 22/10): una vuelta en otra liga
        borraría o mezclaría los de El Chiringuito. La verja se para si se
        intenta (`test_las_ligas_v1`) hasta que los libros vayan por liga.
        """

        account = self.get_account()

        # LA CUENTA, GUARDADA (13/09/2026)
        #
        #     Esta llamada ya se hacia para elegir liga y de ella
        #     solo se usaba `leagues`: el resto se tiraba.
        #
        #     Dentro viene `account.dailyStreak`, la racha diaria
        #     —un 0-5 que vale 250.000 EUR al llegar a cinco—.
        #     Guardarla aqui la deja disponible SIN UNA PETICION
        #     MAS: el dueño autorizo una, y no hace falta.
        self.account = account

        leagues = account.get("leagues", [])

        if not leagues:
            raise RuntimeError(
                "La cuenta no tiene ninguna liga."
            )

        self.leagues = [
            {"id": l.get("id"), "name": l.get("name")}
            for l in leagues if isinstance(l, dict)
        ]

        objetivo = la_liga_que_juega()
        league = next(
            (l for l in leagues
             if isinstance(l, dict) and str(l.get("id")) == str(objetivo)),
            None,
        )

        if league is None:
            raise RuntimeError(
                f"La liga {objetivo} no esta en la cuenta "
                f"({self.leagues}): no se juega en otra."
            )

        self.league = league
        self.league_id = league["id"]
        self.user_id = league["user"]["id"]

        self.session.headers.update(
            {
                "X-League": str(self.league_id),
                "X-User": str(self.user_id),
            }
        )

        # ENTRAR ES LOGIN Y CUENTA (30/12/2026): se ha entrado de verdad
        # (token, cuenta y liga). Detras de su interruptor; nunca lanza.
        _apuntar_que_entra()

        return league

    # --------------------------------------------------
    # PLANTILLA
    # --------------------------------------------------

    def get_my_player_ids(self) -> list[int]:
        """Obtiene los IDs de los jugadores de nuestra plantilla."""

        self._check_login()

        response = self.session.get(
            f"{self.BASE_URL}/user",
            params={
                "fields": "players(id,owner)"
            },
        )

        response.raise_for_status()

        data = response.json()

        players = data.get("data", {}).get("players", [])

        return [
            int(player["id"])
            for player in players
        ]

    # --------------------------------------------------
    # CATÁLOGO
    # --------------------------------------------------

    def get_player_catalog(self) -> dict[str, Any]:
        """Obtiene el catálogo completo de jugadores de LaLiga."""

        self._check_login()

        response = self.session.get(
            f"{self.BASE_URL}/competitions/la-liga/data",
            params={
                "lang": "es",
                "score": 5,
            },
        )

        response.raise_for_status()

        data = response.json()

        return data["data"]["players"]

    # --------------------------------------------------
    # MI EQUIPO
    # --------------------------------------------------

    def get_my_team(
        self,
        catalog: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Obtiene información completa de nuestros jugadores.

        EL CATÁLOGO SE PUEDE PASAR (07/09/2026)

            Quien ya lo tenga que lo pase: son 500 KB y una
            petición. `collect_league_snapshot` lo pedía aquí
            dentro y otra vez tres líneas después, con los
            mismos parámetros, en la misma vuelta.

            Sin argumento el comportamiento es el de siempre.
        """

        player_ids = self.get_my_player_ids()

        if catalog is None:
            catalog = self.get_player_catalog()

        team = []

        for player_id in player_ids:
            player = catalog.get(str(player_id))

            if player is not None:
                team.append(player)

        return team

    # --------------------------------------------------
    # MERCADO
    # --------------------------------------------------

    def get_market(self) -> dict[str, Any]:
        """Obtiene el mercado actual de la liga."""

        self._check_login()

        response = self.session.get(
            f"{self.BASE_URL}/market"
        )

        response.raise_for_status()

        data = response.json()

        return data["data"]

    # --------------------------------------------------
    # UTILIDADES
    # --------------------------------------------------

    def _check_login(self) -> None:
        """Comprueba que existe una sesión autenticada."""

        if self.token is None:
            raise RuntimeError(
                "El cliente no está autenticado. "
                "Ejecuta login() primero."
            )