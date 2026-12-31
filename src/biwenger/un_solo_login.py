"""
UN SOLO LOGIN (31/12/2026, V8). Nace APAGADO.

LO QUE PASO

    El 30/12 Biwenger cerro la puerta a Pepe 21 horas: desde la vuelta de
    la 01:07 de Madrid hasta la de las 22:07 todas cayeron en el login con
    403 «Not allowed». Cuantas mas veces entra Pepe al dia, mas se parece a
    lo que Biwenger quiere cortar.

    Y entraba mas de lo necesario. Cada `BiwengerWriteClient()`
    (src/biwenger/write_client.py) crea su propio `BiwengerClient()` y hace
    su login y dos GET /account (uno suyo y otro dentro de
    `select_league`), mientras los colectores ya comparten
    `cliente_del_ciclo()` (src/biwenger/client.py). Contado en los
    registros de produccion (la linea «Peticiones a Biwenger en este
    ciclo» de cada vuelta, del 26 al 29/12): el proceso de V10 hizo 23, 27,
    25 y 26 logins en 23, 23, 21 y 23 vueltas. Una vuelta tranquila entra
    una vez; la de la ronda de la mañana, tres (y 5 GET /account). Aparte,
    el paso del panel (`build_dashboard`, otro proceso) entra una vez en
    cada vuelta, con o sin esto.

QUE HACE (con `BORDALAS_UN_SOLO_LOGIN`, que nace APAGADO)

    1. UN SOLO LOGIN POR PROCESO. `BiwengerWriteClient()` usa el cliente
       de la vuelta (`cliente_del_ciclo()`) en vez de crear otro: la misma
       sesion (ya envuelta por `peticiones.envolver`), el mismo token y la
       liga ya elegida (`select_league` no se repite). La version de la
       cuenta (la cabecera X-Version) sale de la cuenta que ya leyo
       `select_league` (`cliente.account`), sin otro GET /account, y se
       pone en la sesion compartida como la ponia cada escritor en la suya
       (asi que las lecturas de despues tambien la llevan, como ya la
       llevaban las lecturas de los escritores). El ensayo y el modo
       seguro no cambian: deciden dentro de cada escritura, no en el
       login. `reset_cliente_del_ciclo` sigue tirando el cliente cacheado
       (el escritor que ya tenia uno se queda con el suyo); no suelta el
       freno ni pone la cuenta a cero: los dos son del proceso.

    2. EL FRENO. Si Biwenger contesta 403, al login o a cualquier otra
       peticion, Pepe deja de llamarle en lo que queda de ESTE PROCESO, a
       la primera: una sola linea en el log, «Biwenger frena: HTTP 403
       «Not allowed» en POST /auth/login. Pepe no le vuelve a llamar en lo
       que queda de este proceso.» (el mensaje tachado como el de
       «Biwenger no deja entrar»: sin email, contraseña ni token), y cada
       llamada de despues falla en el acto con `BiwengerFrena`, sin salir
       a la red y sin reintentos. `cliente_del_ciclo()` (y con el, cada
       escritor nuevo) tambien falla en el acto: no se intenta entrar otra
       vez.

       UN 429 NO FRENA A LA PRIMERA (V8.1, revision final del 31/12). Un
       429 se aguanta UNA vez: una espera corta (la que pida `Retry-After`,
       con tope de `TOPE_DE_LA_ESPERA`, 5 s; sin cabecera, 1 s, la primera
       espera de la base) y la MISMA peticion una vez mas (tambien un POST:
       un 429 dice que Biwenger no la hizo, y la base tambien lo repite).
       Si esa vuelve a dar 429, el freno, como arriba, con su linea
       «Biwenger frena: HTTP 429 ...». La espera y los 429 se anotan en el
       contador de peticiones (`anota_limite`), y la peticion repetida
       tambien se cuenta. Sin esto, un 429 pasajero en la reposicion de una
       puja (la orden cancela la vieja y vuelve a pujar) dejaba al jugador
       sin ninguna, y en el paso del panel tumbaba «Build Sala de
       Operaciones telemetry». La base aguanta mas: sin `Retry-After`, un
       429 que dura mas de 1 s (con el, hasta 5 s) frena aqui; la base
       aguanta 15 s (cuatro reintentos con 1 + 2 + 4 + 8 s de espera).

       EL FRENO ES DEL PROCESO, NO DE LA HORA (arreglo de la revision del
       31/12). La vuelta de V10 es un proceso; el panel
       (`build_dashboard`) y los pasos sueltos de despues (la mejora del
       once, el cierre, el parte, la rotacion) son otros, cada uno empieza
       sin freno y entra por su cuenta si le toca. Lo que decide si esos
       pasos corren es la salida de V10:

         · Un 403 devuelve su respuesta a quien llamo, asi que el login (o
           la lectura) lanza la MISMA excepcion que sin esto, con su linea
           de «Biwenger no deja entrar» y, con su interruptor, la vuelta
           caida apuntada (V7). Solo se añade el freno. Si el 403 lo
           aguanta un `try` (el perfil de un rival, una puja del bucle de
           la subasta), la siguiente llamada sin `try` lanza
           `BiwengerFrena` hasta `main()` de V10, que lo aparta (arreglo de
           la revision del 31/12): bloque claro sin traceback, el recuento
           publicado, lo que la cesta dejo, y SALE 1 a proposito, como
           cuando Biwenger no deja entrar (que con o sin esto sale 1): el
           paso queda en rojo, corre «El panel si cae la vuelta» y GitHub
           se salta los pasos de despues, que volverian a entrar en
           Biwenger justo despues de un «no».
         · Un 429 se espera y se repite una vez (sin esto: cuatro
           reintentos con 1 + 2 + 4 + 8 s de espera). Si el repetido entra,
           la vuelta sigue como si nada. Si vuelve a dar 429, el freno lanza
           `BiwengerFrenaPorElLimite`, que tambien es `LimiteDePeticiones`,
           asi que V10 se retira con 0 como siempre que el 429 no cede (el
           job sigue en verde y los pasos de despues entran cada uno), y la
           vuelta caida (V7) no lo apunta. Los dos 429 se anotan en el
           contador de peticiones (`anota_limite`, el primero con su
           espera), asi que la vuelta sigue diciendo «Limitadas por
           Biwenger: N» y el registro de la vuelta lleva su `rate_limited`.
         · En el panel (`build_dashboard_state`, otro proceso) solo se
           aparta el freno del 429 (V8.2, decision del gestor). Si
           `BiwengerFrenaPorElLimite` le cae al tablon
           (`collect_board_history`), el panel no se cae: sigue con el
           tablon ya guardado y la foto, sin red y sin escribir libros con
           datos rotos (el id propio sale de la foto; si ni ahi esta, la
           jornada no se anota esa vuelta; la inteligencia de rivales no se
           reescribe y, si no hay una buena guardada, la que lleva el
           status va marcada `del_freno`, V8.3), y la nota «Biwenger
           frena: ...» va en el status (`meta.biwenger_frena`) y en el log
           de Actions; el panel web no la pinta. El freno del 403
           (`BiwengerFrena` a secas) NO se aparta, y CUALQUIER 403 PARA EL
           PANEL (V8.3, decision del gestor). Lo exacto (comprobado con
           `build_dashboard.main` entero en la revision de la V8.3): un 403
           al entrar (POST /auth/login, GET /account), en el tablon o en lo
           que va con el (GET /league de los managers, los perfiles GET
           /user/{id}, las finanzas) tumba el panel ahi mismo, SIN escribir
           el status (el del perfil tambien: su `try` lo aguanta, pero la
           lectura siguiente, las finanzas, se encuentra el freno). Solo el
           403 del saldo fresco (GET /market de `_saldo_fresco`) deja que
           el panel termine: `build_dashboard.main` escribe el status con
           la nota (`meta.biwenger_frena`) y DESPUES sale con 1. Un 429 dos
           veces sale 0 (arriba). Con el paso en rojo GitHub se salta TODOS
           los de despues: la mejora, el cierre, el parte y la rotacion
           (que volverian a entrar en Biwenger justo despues de un «no»), y
           tambien «El informe de la manana» y «Update Cloudflare
           dashboard» (este solo tiene `continue-on-error`, no `if:
           always()`), asi que el panel no se sube a Cloudflare y el dueño
           ve la ultima vuelta buena SIN aviso. «El panel si cae la
           vuelta» no corre (va ANTES del panel). Con el job en rojo
           `actions/cache` no guarda la cache del estado de esa vuelta (y
           en ella V10 pudo haber pujado o vendido). La nota solo queda en
           el log de Actions y, si el status se llego a escribir, en el
           artefacto de diagnostico. Apagado no hay freno y nada cambia.
         · En la orden (`la_orden_del_gestor.ejecutar`, camino
           'sustituye'), si el freno ya esta puesto cuando tocaria cancelar
           la puja vieja, no se cancela: la vieja sigue viva y la hecha
           lleva `la_vieja_sigue` con el motivo. Tambien la lleva si se
           intento cancelar la vieja y no se pudo, y la nueva no entro
           (V8.2). Si la vieja ya se cancelo (o el DELETE dio 404: ya no
           estaba, V8.3) y la nueva no entra con el freno puesto (un 403,
           o un 429 dos veces), la hecha lleva `sin_puja`: el jugador se
           queda sin puja hasta la vuelta siguiente.

    3. UN 401, UN LOGIN MAS. Si una peticion que no es el login contesta
       401 (el token caducado a mitad de vuelta), se entra otra vez UNA
       sola vez por proceso y, si era una lectura (GET), se repite una
       vez. Una escritura que contesta 401 NO se repite (la regla de
       `peticiones._una_lectura`: repetir un POST podria pujar o vender dos
       veces): devuelve su 401 y la siguiente ya sale con el token nuevo.
       Si al volver a entrar Biwenger frena (un 403, o un 429 que no cede
       a su espera), manda el freno.

    4. LA CUENTA. Al acabar la vuelta (el bloque `__main__` de
       src/v10_full_autonomous_live.py, tambien si la vuelta cae), una
       linea: «Logins en esta vuelta: N». Cuenta los POST /auth/login que
       salieron de verdad en este proceso.

    5. EL NOMBRE EN LA VISTA PREVIA. `get_headers_preview` del escritor
       enseña tambien el User-Agent que se manda («Pepe/1.0»). La vista
       previa va dentro de lo que devuelve cada escritura (y de lo que se
       apunta de ella), asi que va detras del interruptor.

COMO VA POR DENTRO

    Dos capas en la sesion de cada `BiwengerClient` que se crea con el
    interruptor puesto (`por_debajo` y `por_encima`, desde su
    constructor), alrededor de `peticiones.envolver`:

        por_encima  ->  envolver (contador + 429)  ->  por_debajo  ->  requests

    `por_encima` mira el freno ANTES de contar: una llamada frenada no
    sale ni se cuenta como peticion. `por_debajo` ve cada respuesta de
    verdad antes que el reintento del 429 de `envolver`: cuenta los
    logins, frena con 403, aguanta un 429 una vez (espera y repite; al
    segundo seguido, frena) y entra otra vez con 401; el reintento de
    `envolver` ya no ve ningun 429. El freno y la cuenta son del proceso
    (la vuelta de V10 es uno; cada paso suelto del workflow, otro).
    `por_encima` solo se pone si el interruptor esta puesto y la de abajo
    dejo su marca en la propia sesion (no vale un atributo que conteste
    cualquier objeto, como un `MagicMock` de las pruebas).

APAGADO = LA BASE

    Apagado no se instala ninguna capa: la sesion es la de siempre,
    `BiwengerWriteClient()` hace su login y sus dos GET /account,
    `cliente_del_ciclo()` no mira nada nuevo, la vista previa no cambia y
    no se imprime ninguna linea nueva. Mismas lecturas, escrituras,
    peticiones y salidas: la huella de la bateria de
    `test_un_solo_login_v1` (una vuelta de mentira con un colector, dos
    escritores y dos lecturas, en 16 escenarios con 403, 429 y 401 en el
    login, la cuenta, las lecturas y las escrituras: peticiones, cabeceras,
    cuerpos, resultados, excepciones, esperas y salida) es la de la base de
    la V8 (3fc9ab97). La unica diferencia apagado es de import: el cliente
    importa este modulo para preguntar si esta puesto.

NUNCA ROMPE LA VUELTA

    Instalar las capas, decir la cuenta y mirar el freno nunca lanzan. Lo
    unico que lanza es el freno, y es a proposito: es el «no le vuelvas a
    llamar». En V10 no sale como traceback: `main()` aparta los dos (el del
    429 con 0, el del 403 con 1; ver «EL FRENO»).

AL ENCENDERLO

    La linea en el `env` del YAML, el paso 0 (`python
    scripts/run_validation_gate.py --paso-0`) y, en el mismo commit, dar
    la vuelta a `test_nace_apagado_no_va_en_el_yaml` de
    src/analysis/test_un_solo_login_v1.py (pasa a
    `test_encendido_va_en_el_yaml`, assert ENV in yaml). Los comentarios
    del YAML no lo nombran mientras este apagado.

    Lo que cambia al encenderlo, en corto (V8.1, V8.2 y V8.3): un 403
    frena a la primera; un 429, al segundo seguido (una espera y un
    reintento de la misma peticion: sin `Retry-After`, un 429 que dura mas
    de 1 s, con el, hasta 5 s, frena aqui; la base aguanta cuatro
    reintentos y 15 s). Cualquier 403 para el panel: al entrar (login,
    GET /account), en el tablon o en lo que va con el (GET /league,
    perfiles GET /user/{id}, tambien el propio, finanzas), el panel se cae
    ahi SIN escribir el status; solo un 403 dentro de la lectura del saldo
    fresco (GET /market, o el login de nuevo tras un 401 ahi) deja escribir el
    status con la nota (`meta.biwenger_frena`), y luego sale con 1 (sin
    esto, ese paso quedaba en verde). Un 429 dos veces sale 0. Con el
    panel en rojo GitHub se salta los pasos de despues que no llevan
    `if: always()` («Guardar los libros», que si sube a git los libros de
    la vuelta, «Prune persisted state» y «Upload diagnostic log» si
    corren): la mejora,
    el cierre, el parte, la rotacion, el informe de la manana y la subida
    del panel a Cloudflare (el dueño ve la ultima vuelta buena, sin
    aviso); «El panel si cae la vuelta» no corre (va antes del panel), la
    cache del estado de esa vuelta no se guarda (y V10 pudo haber pujado
    o vendido en ella) y la nota solo queda en el log de Actions y, si el
    status se llego a escribir, en el artefacto de diagnostico. El freno
    del 429 repetido no para el panel: sigue con el tablon ya guardado y
    la foto, sin escribir libros rotos (la inteligencia de rivales montada
    con el freno va marcada en el status), y la nota va en el status
    (`meta.biwenger_frena`) y en el log de Actions, no en el panel web. La
    orden no cancela una puja vieja con el freno puesto, y si no pudo
    cancelarla lo dice (`la_vieja_sigue`); si la vieja ya no esta
    (cancelada, o el DELETE dio 404) y la nueva no entra con el freno
    puesto, lo dice (`sin_puja`). Con LA_ALARMA_DE_LA_RACHA, un 403 tras
    entrar no se ve como entrada (ver su modulo).

    Antes de encenderlo: decidir si el panel debe subirse a Cloudflare con
    la nota aunque el paso caiga (cambio en el YAML, aparte).
"""

from __future__ import annotations

import os
import time

from src.biwenger.peticiones import LimiteDePeticiones


ENV = "BORDALAS_UN_SOLO_LOGIN"


# Los codigos con los que Biwenger dice «basta»: 403 (no deja) y 429
# (demasiadas). Con el 403, el freno a la primera; con el 429, al segundo
# seguido (V8.1: el primero se espera y se repite).
FRENAN = frozenset({403, 429})

# El token ya no vale: se puede entrar otra vez, una vez.
PIDE_ENTRAR = 401

# Cuantas veces por proceso se vuelve a entrar por un 401.
OTRA_VEZ = 1

# UN 429 NO FRENA A LA PRIMERA (V8.1): una espera y la misma peticion otra
# vez. La espera es la que pida `Retry-After`, como mucho esto; sin
# cabecera (o sin un numero que se lea), la primera espera de la base
# (`peticiones.ESPERA_BASE`, 1 s).
TOPE_DE_LA_ESPERA = 5.0
ESPERA_SIN_CABECERA = 1.0

LOS_METODOS = ("get", "post", "put", "delete")


# El estado del proceso: logins que salieron, logins de mas por un 401 y
# el freno (None, o {"codigo", "donde", "mensaje"}).
_LA_VUELTA: dict = {"logins": 0, "otra_vez": 0, "freno": None}


def activo() -> bool:
    """Si el escritor usa el cliente de la vuelta y Biwenger frena. Nunca
    lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {
            "1", "true", "yes", "si", "sí", "on"}
    except Exception:                               # noqa: BLE001
        return False


def lo_usa_el_escritor() -> bool:
    """Lo que pregunta `write_client`: si el escritor va con el cliente de
    la vuelta. Es `activo()` con otro nombre porque `write_client` tambien
    importa `la_orden_en_el_escritor`, y su prueba
    (`test_la_orden_en_el_escritor_v1`) vigila que ahi no se llame a ningun
    `activo` (el de la orden lo llama solo su modulo). Nunca lanza."""
    return activo()


class BiwengerFrena(RuntimeError):
    """Biwenger ha contestado 403 (o 429 dos veces seguidas a la misma
    peticion) en este proceso: Pepe no le vuelve a llamar en lo que queda
    de este proceso. Si llega a `main()` de V10, la vuelta sale 1 (ver «EL
    FRENO» arriba)."""


class BiwengerFrenaPorElLimite(BiwengerFrena, LimiteDePeticiones):
    """El freno por el 429 (el segundo seguido, tras la espera y el
    reintento). Tambien es `LimiteDePeticiones`: V10 se retira con 0, como
    cuando el 429 no cede."""


def reiniciar() -> None:
    """Para las pruebas: la cuenta a cero y sin freno."""

    _LA_VUELTA.update({"logins": 0, "otra_vez": 0, "freno": None})


def logins() -> int:
    """Los POST /auth/login que han salido en este proceso (con el
    interruptor puesto al crear el cliente)."""

    return int(_LA_VUELTA.get("logins") or 0)


def el_freno() -> dict | None:
    """El freno puesto (una copia) o None."""

    freno = _LA_VUELTA.get("freno")
    return dict(freno) if isinstance(freno, dict) else None


def _endpoint(url) -> str:
    try:
        from src.biwenger.peticiones import _endpoint as endpoint

        return endpoint(url)
    except Exception:                               # noqa: BLE001
        return "?"


def _es_el_login(metodo, url) -> bool:
    try:
        return (str(metodo).lower() == "post"
                and str(url).split("?", 1)[0].rstrip("/").endswith("/auth/login"))
    except Exception:                               # noqa: BLE001
        return False


def _codigo(respuesta):
    try:
        return int(getattr(respuesta, "status_code", None))
    except (TypeError, ValueError):
        return None


def _secretos(cliente) -> tuple:
    return tuple(
        s for s in (getattr(cliente, "username", None),
                    getattr(cliente, "password", None),
                    getattr(cliente, "token", None))
        if isinstance(s, str) and s
    )


def la_linea_del_freno(codigo, mensaje, donde) -> str:
    return (
        f"Biwenger frena: HTTP {codigo if codigo is not None else '?'} "
        f"«{mensaje}» en {donde}. Pepe no le vuelve a llamar en lo que queda "
        f"de este proceso."
    )


def la_linea_de_los_logins() -> str:
    return f"Logins en esta vuelta: {logins()}"


def _el_error() -> BiwengerFrena:
    freno = _LA_VUELTA.get("freno") or {}
    codigo = freno.get("codigo")
    texto = (
        f"Biwenger ha frenado a Pepe en este proceso (HTTP {codigo} en "
        f"{freno.get('donde') or '?'}): no se le vuelve a llamar en lo que "
        f"queda de proceso."
    )
    if codigo == 429:
        return BiwengerFrenaPorElLimite(texto)
    return BiwengerFrena(texto)


def _frenar(codigo, metodo, url, respuesta, cliente) -> None:
    """Pone el freno (si no estaba) y dice su linea, una vez. Nunca
    lanza."""

    try:
        if _LA_VUELTA.get("freno") is not None:
            return

        donde = f"{str(metodo).upper()} {_endpoint(url)}"
        try:
            from src.biwenger.client import lo_que_dice_biwenger

            _, mensaje = lo_que_dice_biwenger(respuesta, _secretos(cliente))
        except Exception:                           # noqa: BLE001
            mensaje = "sin mensaje"

        _LA_VUELTA["freno"] = {"codigo": codigo, "donde": donde, "mensaje": mensaje}

        try:
            print(la_linea_del_freno(codigo, mensaje, donde))
        except Exception:                           # noqa: BLE001
            pass
    except Exception:                               # noqa: BLE001
        pass


def si_frena_que_pare() -> None:
    """Con el interruptor y el freno puesto, lanza el error del freno (para
    `cliente_del_ciclo`, antes de crear otro cliente). Si no, nada."""

    if activo() and _LA_VUELTA.get("freno") is not None:
        raise _el_error()


def la_espera_del_429(respuesta) -> float:
    """Los segundos que se espera antes de repetir una peticion que dio
    429: los de `Retry-After` (un numero de segundos mayor que 0), como
    mucho `TOPE_DE_LA_ESPERA`; si no viene o no se lee (una fecha, basura),
    `ESPERA_SIN_CABECERA`. Nunca lanza."""

    try:
        cabecera = (getattr(respuesta, "headers", None) or {}).get("Retry-After")
        if cabecera is not None:
            segundos = float(str(cabecera).strip())
            if segundos > 0:                        # NaN no pasa
                return min(segundos, TOPE_DE_LA_ESPERA)
    except Exception:                               # noqa: BLE001
        pass
    return ESPERA_SIN_CABECERA


def _lo_que_contesta(cliente, metodo, url, args, kwargs, real, respuesta,
                     es_login, puede_otra_vez, puede_esperar=True):
    codigo = _codigo(respuesta)

    if codigo == 429 and puede_esperar:
        # UN 429 NO FRENA A LA PRIMERA (V8.1): una espera y otra vez.
        return _esperar_y_otra_vez(cliente, metodo, url, args, kwargs, real,
                                   respuesta, es_login, puede_otra_vez)

    if codigo in FRENAN:
        _frenar(codigo, metodo, url, respuesta, cliente)
        if codigo == 429:
            # El 429 no llega a `envolver` (se lanza aqui debajo): se anota
            # aqui en el contador, una limitada sin espera (la del primer
            # 429 ya se anoto con la suya), para que la vuelta siga diciendo
            # «Limitadas por Biwenger: N» y el registro de la vuelta lleve
            # su `rate_limited` (arreglo de la revision del 31/12).
            _anota_el_limite()
            raise _el_error()
        return respuesta

    if (codigo == PIDE_ENTRAR and puede_otra_vez and not es_login
            and int(_LA_VUELTA.get("otra_vez") or 0) < OTRA_VEZ):
        return _entrar_otra_vez(cliente, metodo, url, args, kwargs, real, respuesta)

    return respuesta


def _anota_el_limite(esperado: float = 0) -> None:
    """Un 429 en el contador de peticiones del proceso, con la espera que
    se hizo por el (0 si no se espero). Nunca lanza."""

    try:
        from src.biwenger import peticiones

        peticiones.CONTADOR.anota_limite(esperado)
    except Exception:                               # noqa: BLE001
        pass


def _esperar_y_otra_vez(cliente, metodo, url, args, kwargs, real, respuesta,
                        es_login, puede_otra_vez):
    """UN 429 NO FRENA A LA PRIMERA (V8.1, revision final del 31/12). Una
    espera corta (`la_espera_del_429`), anotada en el contador, y la misma
    peticion otra vez (contada como peticion y, si es el login, como
    login). Lo que conteste se mira como cualquier respuesta, salvo que un
    segundo 429 ya no espera: frena."""

    espera = la_espera_del_429(respuesta)
    _anota_el_limite(espera)
    time.sleep(espera)

    if _LA_VUELTA.get("freno") is not None:
        raise _el_error()

    try:
        from src.biwenger import peticiones

        peticiones.CONTADOR.anota(metodo, url)
    except Exception:                               # noqa: BLE001
        pass

    if es_login:
        _LA_VUELTA["logins"] = int(_LA_VUELTA.get("logins") or 0) + 1

    otra = real(url, *args, **kwargs)
    return _lo_que_contesta(cliente, metodo, url, args, kwargs, real, otra,
                            es_login, puede_otra_vez, puede_esperar=False)


def _entrar_otra_vez(cliente, metodo, url, args, kwargs, real, respuesta):
    """Un 401 fuera del login: un login mas (uno por proceso) y, si era una
    lectura, se repite una vez. Una escritura no se repite."""

    _LA_VUELTA["otra_vez"] = int(_LA_VUELTA.get("otra_vez") or 0) + 1
    lectura = str(metodo).lower() == "get"

    try:
        print(
            f"Biwenger pide entrar otra vez (HTTP 401 en "
            f"{str(metodo).upper()} {_endpoint(url)}): un login mas en esta "
            f"vuelta; "
            + ("la lectura se repite una vez." if lectura
               else "la escritura no se repite.")
        )
    except Exception:                               # noqa: BLE001
        pass

    try:
        cliente.login()
    except Exception:                               # noqa: BLE001
        if _LA_VUELTA.get("freno") is not None:
            raise _el_error() from None
        return respuesta

    if not lectura:
        return respuesta

    try:
        from src.biwenger import peticiones

        peticiones.CONTADOR.anota(metodo, url)
    except Exception:                               # noqa: BLE001
        pass

    otra = real(url, *args, **kwargs)
    return _lo_que_contesta(cliente, metodo, url, args, kwargs, real, otra,
                            es_login=False, puede_otra_vez=False)


def _mira_lo_que_contesta(cliente, metodo, real):
    """La capa de abajo: entre `envolver` y `requests`."""

    def llamada(url, *args, **kwargs):
        if _LA_VUELTA.get("freno") is not None:
            raise _el_error()

        es_login = _es_el_login(metodo, url)
        if es_login:
            _LA_VUELTA["logins"] = int(_LA_VUELTA.get("logins") or 0) + 1

        respuesta = real(url, *args, **kwargs)
        return _lo_que_contesta(cliente, metodo, url, args, kwargs, real,
                                respuesta, es_login, puede_otra_vez=True)

    return llamada


def _si_frena_no_sale(envuelta):
    """La capa de arriba: por encima de `envolver`, para que una llamada
    frenada ni salga ni se cuente."""

    def llamada(url, *args, **kwargs):
        if _LA_VUELTA.get("freno") is not None:
            raise _el_error()
        return envuelta(url, *args, **kwargs)

    return llamada


def por_debajo(cliente) -> None:
    """Desde `BiwengerClient.__init__`, ANTES de `peticiones.envolver`.
    Apagado, nada. Nunca lanza."""

    try:
        if not activo():
            return

        sesion = cliente.session
        for metodo in LOS_METODOS:
            real = getattr(sesion, metodo, None)
            if real is None:
                continue
            setattr(sesion, metodo, _mira_lo_que_contesta(cliente, metodo, real))

        sesion._bordalas_un_solo_login = True
    except Exception:                               # noqa: BLE001
        pass


def por_encima(cliente) -> None:
    """Desde `BiwengerClient.__init__`, DESPUES de `peticiones.envolver`.
    Solo con el interruptor puesto y si la de abajo esta puesta EN ESTA
    SESION: su marca tiene que estar en el `__dict__` de la sesion y ser
    `True`. Con `getattr` a secas, una sesion que contesta a cualquier
    atributo (un `MagicMock` de las pruebas) pasaba por puesta y, apagado,
    se le envolvian get/post/put/delete (arreglo de la revision del 31/12).
    Nunca lanza."""

    try:
        if not activo():
            return

        sesion = cliente.session
        if getattr(sesion, "__dict__", {}).get("_bordalas_un_solo_login") is not True:
            return

        for metodo in LOS_METODOS:
            envuelta = getattr(sesion, metodo, None)
            if envuelta is None:
                continue
            setattr(sesion, metodo, _si_frena_no_sale(envuelta))
    except Exception:                               # noqa: BLE001
        pass


def decir_los_logins() -> None:
    """«Logins en esta vuelta: N», con el interruptor. Apagado, nada. Nunca
    lanza."""

    try:
        if activo():
            print(la_linea_de_los_logins())
    except Exception:                               # noqa: BLE001
        pass
