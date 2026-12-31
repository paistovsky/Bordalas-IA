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

    2. EL FRENO. Si Biwenger contesta 403 o 429, al login o a cualquier
       otra peticion, Pepe deja de llamarle en lo que queda de proceso: una
       sola linea en el log, «Biwenger frena: HTTP 403 «Not allowed» en
       POST /auth/login. Pepe no le vuelve a llamar en lo que queda de
       vuelta.» (el mensaje tachado como el de «Biwenger no deja entrar»:
       sin email, contraseña ni token), y cada llamada de despues falla en
       el acto con `BiwengerFrena`, sin salir a la red y sin reintentos.
       `cliente_del_ciclo()` (y con el, cada escritor nuevo) tambien falla
       en el acto: no se intenta entrar otra vez.

         · Un 403 devuelve su respuesta a quien llamo, asi que el login (o
           la lectura) lanza la MISMA excepcion que sin esto, con su linea
           de «Biwenger no deja entrar» y, con su interruptor, la vuelta
           caida apuntada (V7). Solo se añade el freno.
         · Un 429 ya no se reintenta (sin esto: cuatro reintentos con 1 + 2
           + 4 + 8 s de espera): el freno lanza en el acto
           `BiwengerFrenaPorElLimite`, que tambien es `LimiteDePeticiones`,
           asi que V10 se retira con 0 como siempre que el 429 no cede, y
           la vuelta caida (V7) no lo apunta.

    3. UN 401, UN LOGIN MAS. Si una peticion que no es el login contesta
       401 (el token caducado a mitad de vuelta), se entra otra vez UNA
       sola vez por proceso y, si era una lectura (GET), se repite una
       vez. Una escritura que contesta 401 NO se repite (la regla de
       `peticiones._una_lectura`: repetir un POST podria pujar o vender dos
       veces): devuelve su 401 y la siguiente ya sale con el token nuevo.
       Si al volver a entrar Biwenger frena (403/429), manda el freno.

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
    verdad antes que el reintento del 429: cuenta los logins, frena con
    403/429 y entra otra vez con 401. El freno y la cuenta son del proceso
    (un proceso es una vuelta: el workflow arranca uno por vuelta).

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
    llamar».

AL ENCENDERLO

    La linea en el `env` del YAML, el paso 0 (`python
    scripts/run_validation_gate.py --paso-0`) y, en el mismo commit, dar
    la vuelta a `test_nace_apagado_no_va_en_el_yaml` de
    src/analysis/test_un_solo_login_v1.py (pasa a
    `test_encendido_va_en_el_yaml`, assert ENV in yaml). Los comentarios
    del YAML no lo nombran mientras este apagado.
"""

from __future__ import annotations

import os

from src.biwenger.peticiones import LimiteDePeticiones


ENV = "BORDALAS_UN_SOLO_LOGIN"


# Los codigos con los que Biwenger dice «basta»: 403 (no deja) y 429
# (demasiadas). Con cualquiera de los dos, el freno.
FRENAN = frozenset({403, 429})

# El token ya no vale: se puede entrar otra vez, una vez.
PIDE_ENTRAR = 401

# Cuantas veces por proceso se vuelve a entrar por un 401.
OTRA_VEZ = 1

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
    """Biwenger ha contestado 403 o 429 en este proceso: Pepe no le vuelve
    a llamar hasta la siguiente vuelta."""


class BiwengerFrenaPorElLimite(BiwengerFrena, LimiteDePeticiones):
    """El freno por un 429. Tambien es `LimiteDePeticiones`: V10 se retira
    con 0, como cuando el 429 no cede."""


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
        f"de vuelta."
    )


def la_linea_de_los_logins() -> str:
    return f"Logins en esta vuelta: {logins()}"


def _el_error() -> BiwengerFrena:
    freno = _LA_VUELTA.get("freno") or {}
    codigo = freno.get("codigo")
    texto = (
        f"Biwenger ha frenado a Pepe en esta vuelta (HTTP {codigo} en "
        f"{freno.get('donde') or '?'}): no se le vuelve a llamar hasta la "
        f"siguiente vuelta."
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


def _lo_que_contesta(cliente, metodo, url, args, kwargs, real, respuesta,
                     es_login, puede_otra_vez):
    codigo = _codigo(respuesta)

    if codigo in FRENAN:
        _frenar(codigo, metodo, url, respuesta, cliente)
        if codigo == 429:
            raise _el_error()
        return respuesta

    if (codigo == PIDE_ENTRAR and puede_otra_vez and not es_login
            and int(_LA_VUELTA.get("otra_vez") or 0) < OTRA_VEZ):
        return _entrar_otra_vez(cliente, metodo, url, args, kwargs, real, respuesta)

    return respuesta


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
    Solo si la de abajo esta puesta. Nunca lanza."""

    try:
        sesion = cliente.session
        if not getattr(sesion, "_bordalas_un_solo_login", False):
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
