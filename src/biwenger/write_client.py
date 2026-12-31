from typing import Any

from src.biwenger.client import BiwengerClient

# EL EMBUDO DE LAS ESCRITURAS (05/12/2026, hito 6, EN SOMBRA): con
# `BORDALAS_LA_VUELTA_CON_TURNO`, cinco escrituras (pujar, aceptar, publicar,
# el once y cancelar) se apuntan con su origen en
# `data/trading/escrituras.jsonl` y en la caja de la vuelta. Solo apunta.
# Apagado, cada metodo es el de siempre. Si el embudo no se pudiera importar,
# los metodos se quedan sin el: el escritor no depende de el.
try:
    from src.biwenger.el_embudo import por_el_embudo
except Exception:                                   # noqa: BLE001
    por_el_embudo = lambda metodo: (lambda funcion: funcion)    # noqa: E731


# Centinela: distingue "no me pasaron cuerpo" de "el cuerpo es None".
_UNSET = object()


# UN SOLO LOGIN (31/12/2026, V8): con `BORDALAS_UN_SOLO_LOGIN` (nace
# APAGADO), el escritor usa el cliente de la vuelta (`cliente_del_ciclo()`)
# en vez de crear el suyo con su login, y la vista previa de las cabeceras
# enseña el User-Agent. El interruptor lo lee solo
# `src/biwenger/un_solo_login.py`; si no se pudiera importar, lo de siempre.
def _un_solo_login_activo() -> bool:
    """Si el escritor va con el cliente de la vuelta. Nunca lanza."""

    try:
        from src.biwenger.un_solo_login import lo_usa_el_escritor

        return bool(lo_usa_el_escritor())
    except Exception:                               # noqa: BLE001
        return False


# EL ENSAYO (27/09/2026)
#
#     Un Pepe entero que lee Biwenger de verdad y no escribe NADA.
#     Todas las escrituras del proyecto pasan por los metodos de esta
#     clase (auditoria del 26/09, seccion C; eran siete, la racha del
#     28/09 es la octava), y todos salen por la misma puerta:
#     `if not execute`. Con `BORDALAS_ENSAYO=1`
#     esa puerta se cierra tambien con execute=True, y lo que se habria
#     enviado se apunta en `ESCRITURAS_DEL_ENSAYO` para revisarlo.
#
#     Lo usa `.github/workflows/bordalas-ensayo.yml`, el entorno de
#     pruebas. En produccion no esta puesto: sin el, nada cambia.
ENSAYO_ENV = "BORDALAS_ENSAYO"

ESCRITURAS_DEL_ENSAYO = "data/ensayo/escrituras_no_enviadas.jsonl"


def en_ensayo() -> bool:
    """Si esta vuelta es un ensayo. Nunca lanza."""

    try:
        import os

        return str(
            os.environ.get(ENSAYO_ENV, "")
        ).strip().lower() in {"1", "true", "si", "yes"}

    except Exception:                               # noqa: BLE001
        # Si no se puede leer, se trata como ensayo: el lado seguro de
        # no saber es no escribir.
        return True


# EL MODO SEGURO (05/12/2026, hito 3: «la vuelta no se cae ni se queda
# ciega»)
#
#     Para la vuelta que corre con la verja de CI en rojo, en curso o
#     sin check: Pepe sigue cuidando lo que no se puede dejar caer y no
#     arriesga dinero nuevo. NO es el ensayo:
#
#         · el ensayo corta TODAS las escrituras, el once incluido
#           (`save_lineup`), y devuelve `sent: False` con `success`
#           True o sin `success`: los motores lo apuntan como hecho y
#           el estado de la vuelta queda falso. Sirve para el workflow
#           de ensayo, que no guarda nada; en la vuelta real no.
#         · el modo seguro DEJA PASAR el once de 11 (`LINEUP`), las
#           cancelaciones de pujas (`CANCEL_BID`), el cobro de la racha
#           (`REDEEM_DAILY_STREAK`: solo cobra) y las ventas que el
#           llamador marca como REPARACION DE CAJA con el parametro
#           explicito `reparacion_de_caja=True` (aceptar oferta y
#           publicar). Y BLOQUEA el resto: pujas (`BID`), contraofertas,
#           rechazos de oferta y las ventas o publicaciones sin esa
#           marca. Lo bloqueado devuelve `sent: False`, `success: False`
#           y `blocked: "MODO_SEGURO"`: ningun motor lo cuenta como
#           hecho (todos miran `success`/`exito`).
#
#     Solo con `execute=True`: un DRY-RUN sigue siendo un DRY-RUN.
#     Apagado (lo de hoy), no cambia nada: ni una peticion, ni una
#     linea, ni un campo de la respuesta.
MODO_SEGURO_ENV = "BORDALAS_MODO_SEGURO"

MOTIVO_MODO_SEGURO = "MODO_SEGURO"

# Lo que pasa siempre en modo seguro.
PASAN_EN_MODO_SEGURO = frozenset(
    {"LINEUP", "CANCEL_BID", "REDEEM_DAILY_STREAK"}
)

# Las ventas que pasan SOLO si el llamador las marca como reparacion de
# caja (`reparacion_de_caja=True`).
VENTAS_DE_CAJA = frozenset({"ACCEPT_OFFER", "LIST_FOR_SALE"})


def modo_seguro() -> bool:
    """
    Si esta vuelta corre en modo seguro. Nunca lanza.

    Si no se puede leer el entorno, se trata como apagado: lo de
    siempre (el interruptor no puede cambiar nada estando ausente).
    """

    try:
        import os

        return str(
            os.environ.get(MODO_SEGURO_ENV, "")
        ).strip().lower() in {"1", "true", "si", "yes"}

    except Exception:                               # noqa: BLE001
        return False


def frenado_por_el_modo_seguro(resultado) -> bool:
    """Si ese resultado de escritura es un bloqueo del modo seguro. Nunca lanza."""

    try:
        return (
            isinstance(resultado, dict)
            and resultado.get("blocked") == MOTIVO_MODO_SEGURO
        )

    except Exception:                               # noqa: BLE001
        return False


def de_reparacion_de_caja(metodo) -> dict:
    """
    Los argumentos con los que un llamador marca una venta como
    reparacion de caja: `{"reparacion_de_caja": True}` si el modo
    seguro esta puesto y `metodo` acepta el parametro; `{}` si no.

    Asi, apagado, la llamada es EXACTAMENTE la de siempre (y los
    escritores de mentira de las pruebas, sin ese parametro, no se
    rompen). Nunca lanza.
    """

    try:
        if not modo_seguro():
            return {}

        import inspect

        parametros = inspect.signature(metodo).parameters

        if "reparacion_de_caja" in parametros or any(
            p.kind is inspect.Parameter.VAR_KEYWORD
            for p in parametros.values()
        ):
            return {"reparacion_de_caja": True}

        return {}

    except Exception:                               # noqa: BLE001
        return {}


def _bloqueo_del_modo_seguro(
    request: dict,
    execute: bool,
    reparacion_de_caja: bool = False,
) -> dict | None:
    """
    El resultado de NO HECHO si el modo seguro frena esta escritura;
    None si pasa (o si el modo esta apagado). Nunca lanza: con el
    modo puesto, si algo falla al decidir, se frena.
    """

    if not execute or not modo_seguro():
        return None

    operacion = None

    try:
        operacion = request.get("operation")

        if operacion in PASAN_EN_MODO_SEGURO:

            if operacion != "LINEUP":
                return None

            # El once, solo de 11 (la peticion ya lo exige al
            # construirse; se comprueba otra vez por si acaso).
            ids = (
                ((request.get("json") or {}).get("lineup") or {})
                .get("playersID")
                or []
            )

            if len(ids) == 11 and len(set(ids)) == 11:
                return None

        elif operacion in VENTAS_DE_CAJA and reparacion_de_caja is True:
            return None

    except Exception:                               # noqa: BLE001
        pass

    return {
        **(request if isinstance(request, dict) else {}),
        "sent": False,
        "success": False,
        "blocked": MOTIVO_MODO_SEGURO,
        "guardia": MOTIVO_MODO_SEGURO,
        "reason": (
            f"MODO_SEGURO: {operacion or 'escritura'} no se envia "
            "(la verja de CI no esta en verde). Solo pasan el once de "
            "11, las cancelaciones de pujas, la racha y las ventas de "
            "reparacion de caja."
        ),
    }


class BiwengerWriteClient:
    """
    Cliente de escritura de Bordalás IA.

    Todas las operaciones son DRY-RUN salvo que
    se utilice explícitamente execute=True.
    """

    SUCCESS_CODES = {
        200,
        201,
        204,
    }

    def __init__(self) -> None:
        # UN SOLO LOGIN (31/12/2026, V8): con su interruptor, el escritor no
        # crea su propio cliente (su login y sus dos GET /account): usa el
        # de la vuelta, `cliente_del_ciclo()`. Apagado, lo de siempre.
        if _un_solo_login_activo():
            self._con_el_cliente_de_la_vuelta()
            return

        self.client = BiwengerClient()

        self.client.login()

        account = self.client.get_account()

        self.version = account.get(
            "version"
        )

        league = self.client.select_league()

        self.league = league
        self.league_id = self.client.league_id
        self.user_id = self.client.user_id

        if self.version is not None:
            self.client.session.headers.update(
                {
                    "X-Version": str(
                        self.version
                    ),
                }
            )

    def _con_el_cliente_de_la_vuelta(self) -> None:
        """
        UN SOLO LOGIN (31/12/2026, V8). Lo mismo que el constructor de
        siempre, con el cliente de la vuelta:

            · el cliente: `cliente_del_ciclo()`, ya con token y liga (si
              Biwenger ha frenado a Pepe en este proceso, lanza el error
              del freno, sin salir a la red);
            · la version: la de la cuenta que ya leyo `select_league`
              (`cliente.account`), sin otro GET /account. Solo si ese
              cliente no la tuviera (no pasa: `select_league` la guarda
              siempre) se pide la cuenta una vez;
            · la liga, el id de la liga y el del usuario: los del cliente
              (`select_league` no se repite);
            · la cabecera X-Version, en la sesion compartida, como la ponia
              cada escritor en la suya.

        Ver `src/biwenger/un_solo_login.py`.
        """

        from src.biwenger import client as _cliente

        self.client = _cliente.cliente_del_ciclo()

        account = getattr(self.client, "account", None)

        if not isinstance(account, dict):
            account = self.client.get_account()

        self.version = account.get(
            "version"
        )

        league = getattr(self.client, "league", None)

        if not isinstance(league, dict):
            league = self.client.select_league()

        self.league = league
        self.league_id = self.client.league_id
        self.user_id = self.client.user_id

        if self.version is not None:
            self.client.session.headers.update(
                {
                    "X-Version": str(
                        self.version
                    ),
                }
            )

    def _en_ensayo(self, request: dict) -> bool:
        """
        En ensayo, apunta la escritura que se habria hecho y dice que
        no se envie. Fuera de ensayo, no hace nada. Nunca lanza: si no
        puede apuntar, igualmente no se envia.
        """

        if not en_ensayo():
            return False

        try:
            import json
            import os

            from datetime import datetime, timezone

            os.makedirs(
                os.path.dirname(ESCRITURAS_DEL_ENSAYO),
                exist_ok=True,
            )

            with open(
                ESCRITURAS_DEL_ENSAYO, "a", encoding="utf-8"
            ) as fichero:
                fichero.write(
                    json.dumps(
                        {
                            "at": datetime.now(timezone.utc).isoformat(),
                            "operation": request.get("operation"),
                            "method": request.get("method"),
                            "url": request.get("url"),
                            "json": request.get("json"),
                        },
                        ensure_ascii=False,
                        default=str,
                    )
                    + "\n"
                )

        except Exception:                           # noqa: BLE001
            pass

        return True

    # ==================================================
    # HEADERS / RESPUESTAS
    # ==================================================

    def get_headers_preview(
        self,
    ) -> dict:

        # UN SOLO LOGIN (31/12/2026, V8): con su interruptor, la vista
        # previa enseña tambien el User-Agent que se manda («Pepe/1.0»).
        # Va dentro de lo que devuelve cada escritura, asi que apagado es
        # la de siempre, letra a letra.
        if _un_solo_login_activo():
            return self._la_vista_previa_con_el_nombre()

        return {
            "Content-Type":
                "application/json",

            "Accept":
                "application/json, text/plain, */*",

            "X-Lang":
                "es",

            "X-Version":
                str(self.version),

            "X-League":
                str(self.league_id),

            "X-User":
                str(self.user_id),

            "Authorization":
                "*** OCULTO ***",
        }

    def _la_vista_previa_con_el_nombre(self) -> dict:
        """
        UN SOLO LOGIN (31/12/2026, V8): la vista previa de siempre con el
        User-Agent, despues de X-Lang. El que lleva la sesion de verdad; si
        no se puede leer, `NOMBRE_DE_PEPE`, que es el que pone el cliente
        (nunca uno de navegador). Lo demas, igual que la de siempre.
        """

        from src.biwenger.client import NOMBRE_DE_PEPE

        nombre = NOMBRE_DE_PEPE

        try:
            de_la_sesion = self.client.session.headers.get("User-Agent")

            if isinstance(de_la_sesion, str) and de_la_sesion.strip():
                nombre = de_la_sesion
        except Exception:                           # noqa: BLE001
            pass

        return {
            "Content-Type":
                "application/json",

            "Accept":
                "application/json, text/plain, */*",

            "X-Lang":
                "es",

            "User-Agent":
                nombre,

            "X-Version":
                str(self.version),

            "X-League":
                str(self.league_id),

            "X-User":
                str(self.user_id),

            "Authorization":
                "*** OCULTO ***",
        }

    def _is_success(
        self,
        status_code: int,
        payload: Any = _UNSET,
    ) -> bool:

        return self._evaluate_success(
            status_code,
            payload,
        )[0]

    def _evaluate_success(
        self,
        status_code: int,
        payload: Any = _UNSET,
    ) -> tuple[bool, str]:
        """
        Un codigo HTTP 200 NO significa que la operacion se haya
        hecho. La API de Biwenger devuelve el estado real dentro
        del cuerpo: el cliente de lectura ya lo valida asi
        (client.py -> if data.get("status") != 200: raise).

        Este cliente solo miraba el codigo HTTP, de modo que una
        respuesta 200 con {"status": 400, "message": "saldo
        insuficiente"} -o una pagina HTML de mantenimiento con
        codigo 200- se daba por buena. El sistema consumia la
        escritura del ciclo y persistia historial creyendo que
        habia operado.

        Devuelve (exito, motivo). El motivo viaja en la respuesta
        para poder diagnosticar sin adivinar.
        """

        if status_code not in self.SUCCESS_CODES:
            return (
                False,
                f"HTTP {status_code}",
            )

        # 204 No Content: no hay cuerpo que validar.
        if payload is None:
            return (
                True,
                "OK",
            )

        # Llamada antigua sin cuerpo: se mantiene el
        # comportamiento previo para no romper nada.
        if payload is _UNSET:
            return (
                True,
                "OK (cuerpo no verificado)",
            )

        if isinstance(payload, dict):

            inner = payload.get("status")

            if isinstance(inner, bool):
                # Algunas APIs usan status booleano.
                if not inner:
                    return (
                        False,
                        "cuerpo con status=false",
                    )

            elif isinstance(inner, int):
                if inner not in self.SUCCESS_CODES:
                    mensaje = (
                        payload.get("message")
                        or payload.get("error")
                        or ""
                    )
                    return (
                        False,
                        f"cuerpo con status={inner} {mensaje}".strip(),
                    )

            error = payload.get("error")

            if error:
                return (
                    False,
                    f"cuerpo con error: {error}",
                )

            return (
                True,
                "OK",
            )

        if isinstance(payload, str):

            texto = payload.strip()

            if not texto:
                return (
                    True,
                    "OK (cuerpo vacio)",
                )

            # Respuesta no-JSON con codigo de exito: tipicamente
            # un portal de WAF, un error de proxy o una pagina de
            # mantenimiento. No es una operacion confirmada.
            if texto.startswith("<"):
                return (
                    False,
                    "respuesta HTML, no JSON",
                )

            return (
                True,
                "OK (cuerpo de texto)",
            )

        return (
            True,
            "OK",
        )

    @staticmethod
    def _safe_response(
        response,
    ) -> Any:

        if response.status_code == 204:
            return None

        try:
            return response.json()

        except Exception:
            return response.text[:2000]

    # ==================================================
    # PUJAS
    # ==================================================

    def build_bid_request(
        self,
        player_id: int,
        amount: int,
        seller_user_id: int | None = None,
    ) -> dict[str, Any]:

        if amount <= 0:
            raise ValueError(
                "La puja debe ser mayor que 0."
            )

        endpoint = (
            f"{self.client.BASE_URL}/offers/"
        )

        payload = {
            "to":
                seller_user_id,

            "type":
                "purchase",

            "amount":
                amount,

            "requestedPlayers": [
                player_id
            ],
        }

        return {
            "operation":
                "BID",

            "method":
                "POST",

            "url":
                endpoint,

            "headers":
                self.get_headers_preview(),

            "json":
                payload,

            "execute":
                False,
        }

    @por_el_embudo("place_bid")
    def place_bid(
        self,
        player_id: int,
        amount: int,
        seller_user_id: int | None = None,
        execute: bool = False,
    ) -> dict:

        request = (
            self.build_bid_request(
                player_id=player_id,
                amount=amount,
                seller_user_id=
                    seller_user_id,
            )
        )

        # EL MODO SEGURO (05/12/2026): una puja nunca pasa. Apagado, None.
        frenada = _bloqueo_del_modo_seguro(request, execute)

        if frenada is not None:
            return frenada

        if not execute or self._en_ensayo(request):
            return {
                **request,
                "sent": False,
            }

        response = (
            self.client.session.post(
                request["url"],
                json=request["json"],
                timeout=30,
            )
        )

        body = (
            self._safe_response(
                response
            )
        )

        (
            success,
            success_detail,
        ) = self._evaluate_success(
            response.status_code,
            body,
        )

        return {
            **request,

            "sent":
                True,

            "http_status":
                response.status_code,

            "response":
                body,

            "success":
                success,

            "success_detail":
                success_detail,
        }


    # ==================================================
    # CONTRAOFERTA A OFERTA RECIBIDA
    # ==================================================

    def build_counter_offer_request(
        self,
        offer_id: int,
        amount: int,
    ) -> dict[str, Any]:
        """
        Contraoferta validada manualmente en Biwenger.

        POST /api/v2/offers

        Payload observado:
            {
                "type": "counterOffer",
                "to": <offer_id>,
                "amount": <importe>
            }

        `to` identifica la oferta concreta a la que respondemos.
        """

        if offer_id <= 0:
            raise ValueError(
                "El offer_id debe ser mayor que 0."
            )

        if amount <= 0:
            raise ValueError(
                "La contraoferta debe ser mayor que 0."
            )

        endpoint = (
            f"{self.client.BASE_URL}/offers"
        )

        payload = {
            "type":
                "counterOffer",

            "to":
                int(
                    offer_id
                ),

            "amount":
                int(
                    amount
                ),
        }

        return {
            "operation":
                "COUNTER_OFFER",

            "method":
                "POST",

            "url":
                endpoint,

            "headers":
                self.get_headers_preview(),

            "json":
                payload,

            "offer_id":
                int(
                    offer_id
                ),

            "amount":
                int(
                    amount
                ),

            "execute":
                False,
        }

    def counter_offer(
        self,
        offer_id: int,
        amount: int,
        execute: bool = False,
    ) -> dict:
        """
        Envia una contraoferta.

        DRY-RUN por defecto.
        """

        request = (
            self.build_counter_offer_request(
                offer_id=
                    offer_id,

                amount=
                    amount,
            )
        )

        # EL MODO SEGURO (05/12/2026): una contraoferta es vender a
        # precio especulativo, no pasa. Apagado, None.
        frenada_segura = _bloqueo_del_modo_seguro(request, execute)

        if frenada_segura is not None:
            return frenada_segura

        # LA ORDEN EN EL ESCRITOR (05/11/2026): con su interruptor, antes
        # del ensayo, se lee la oferta fresca y no se contraoferta la que
        # pide a uno de `proteger`, `fichar` o `conservar` de la orden del
        # gestor (una contraoferta aceptada por el rival tambien es
        # vender). Frenada: no sale nada. Sin poder ver la oferta: lo de
        # siempre, con `guardia_sin_ver`. Apagado, None: lo de siempre.
        frena = None

        if execute:
            try:
                from src.analysis.la_orden_en_el_escritor import guardar

                frena = guardar(self, "COUNTER_OFFER", offer_id)
            except Exception:                       # noqa: BLE001
                frena = None

            if isinstance(frena, dict) and frena.get("blocked"):
                return {
                    **request,
                    "sent": False,
                    "success": False,
                    **frena,
                }

        sin_ver = (
            {"guardia_sin_ver": frena["sin_ver"]}
            if isinstance(frena, dict) and frena.get("sin_ver")
            else {}
        )

        if not execute or self._en_ensayo(request):

            return {
                **request,

                "sent":
                    False,

                "success":
                    True,

                **sin_ver,
            }

        response = (
            self.client.session.post(
                request["url"],
                json=
                    request["json"],
                timeout=
                    30,
            )
        )

        body = (
            self._safe_response(
                response
            )
        )

        (
            success,
            success_detail,
        ) = self._evaluate_success(
            response.status_code,
            body,
        )

        return {
            **request,

            "sent":
                True,

            "http_status":
                response.status_code,

            "response":
                body,

            "success":
                success,

            "success_detail":
                success_detail,

            **sin_ver,
        }


    # ==================================================
    # CANCELAR PUJAS
    # ==================================================

    def build_cancel_bid_request(
        self,
        offer_id: int,
    ) -> dict[str, Any]:

        if offer_id <= 0:
            raise ValueError(
                "El offer_id debe ser mayor que 0."
            )

        endpoint = (
            f"{self.client.BASE_URL}"
            f"/offers/{offer_id}"
        )

        return {
            "operation":
                "CANCEL_BID",

            "method":
                "DELETE",

            "url":
                endpoint,

            "headers":
                self.get_headers_preview(),

            "offer_id":
                offer_id,

            "execute":
                False,
        }

    @por_el_embudo("cancel_bid")
    def cancel_bid(
        self,
        offer_id: int,
        execute: bool = False,
    ) -> dict:

        request = (
            self.build_cancel_bid_request(
                offer_id=offer_id,
            )
        )

        if not execute or self._en_ensayo(request):
            return {
                **request,

                "sent":
                    False,

                "success":
                    True,
            }

        response = (
            self.client.session.delete(
                request["url"],
                timeout=30,
            )
        )

        body = (
            self._safe_response(
                response
            )
        )

        (
            success,
            success_detail,
        ) = self._evaluate_success(
            response.status_code,
            body,
        )

        return {
            **request,

            "sent":
                True,

            "http_status":
                response.status_code,

            "response":
                body,

            "success":
                success,

            "success_detail":
                success_detail,
        }

    # ==================================================
    # ACEPTAR OFERTA RECIBIDA
    # ==================================================

    def build_accept_offer_request(
        self,
        offer_id: int,
    ) -> dict[str, Any]:
        """
        Acepta una oferta recibida.

        Endpoint validado manualmente en Biwenger:

        PUT /api/v2/offers/{offer_id}

        Payload:

            {"status": "accepted"}

        La respuesta esperada marca la oferta como:
            status = processed

        IMPORTANTE:
        offer_id es el ID de la oferta,
        no el ID del jugador.

        EL CUERPO QUE FALTABA (19/08/2026)

            Esta era la unica escritura del fichero que no
            mandaba cuerpo. Las otras cinco pasan
            `json=request["json"]`; esta hacia un PUT pelado a
            /offers/{id}, y Biwenger contestaba HTTP 500.

            Se vio en el dashboard: "ACCEPT RECOVERY OFFER
            apartada: ha fallado 4 veces seguidas (HTTP 500)".

            Llevaba asi desde que se escribio, y no se habia
            notado nunca porque nadie llamaba a esta rama: el
            camino de cobrar estaba desconectado del orquestador
            -las cinco paredes del 18/08- y se conecto ayer.

            El endpoint es el mismo que el de rechazar, que si
            manda {"status": "rejected"} y funciona. Lo unico
            que cambiaba entre aceptar y rechazar una oferta era
            justo la palabra que no se enviaba.
        """

        if offer_id <= 0:
            raise ValueError(
                "El offer_id debe ser mayor que 0."
            )

        endpoint = (
            f"{self.client.BASE_URL}"
            f"/offers/{offer_id}"
        )

        payload = {
            "status":
                "accepted",
        }

        return {
            "operation":
                "ACCEPT_OFFER",

            "method":
                "PUT",

            "url":
                endpoint,

            "headers":
                self.get_headers_preview(),

            "json":
                payload,

            "offer_id":
                offer_id,

            "execute":
                False,
        }

    @por_el_embudo("accept_offer")
    def accept_offer(
        self,
        offer_id: int,
        execute: bool = False,
        reparacion_de_caja: bool = False,
        permiso_de_conservar: str | None = None,
    ) -> dict:
        """
        Acepta una oferta recibida.

        DRY-RUN por defecto.

        `reparacion_de_caja`: solo cuenta con `BORDALAS_MODO_SEGURO`
        puesto (la venta pasa si es para volver a caja >= 0). Apagado,
        no cambia nada.

        `permiso_de_conservar`: solo cuenta con CONSERVAR SE RESPETA
        puesto (`src/analysis/conservar_se_respeta.py`): EL_CIERRE o
        LA_ORDEN, quien puede vender a un conservado; lo da solo
        `la_orden_del_gestor.ejecutar`. Apagado, no cambia nada.
        """

        request = (
            self.build_accept_offer_request(
                offer_id=offer_id,
            )
        )

        # EL MODO SEGURO (05/12/2026): vender solo para reparar la caja.
        # Apagado, None.
        frenada_segura = _bloqueo_del_modo_seguro(
            request, execute, reparacion_de_caja
        )

        if frenada_segura is not None:
            return frenada_segura

        # LA ORDEN EN EL ESCRITOR (05/11/2026): con su interruptor, antes
        # del ensayo, se lee la oferta fresca y no se acepta la que pide a
        # uno de `proteger` o `fichar` de la orden del gestor, ni la de un
        # MANAGER por uno de `conservar` (la del Computer si: es como se
        # vende de verdad). Frenada: no sale nada. Sin poder ver la
        # oferta: lo de siempre, con `guardia_sin_ver`. Apagado, None: lo
        # de siempre.
        #
        # UNA SOLA LECTURA (23/12/2026, CONSERVAR SE RESPETA): esta guarda
        # y la de conservar leen la oferta del MISMO GET de `/market`
        # (`una_lectura`): lo hace la primera que lo necesita y la otra lo
        # reutiliza. Si ninguna lo necesita, ningun GET, como siempre.
        frena = None
        lectura = None

        if execute:
            try:
                from src.analysis.la_orden_en_el_escritor import (
                    guardar, una_lectura,
                )

                lectura = una_lectura(self)
                frena = guardar(self, "ACCEPT_OFFER", offer_id, lectura=lectura)
            except Exception:                       # noqa: BLE001
                frena = None

            if isinstance(frena, dict) and frena.get("blocked"):
                return {
                    **request,
                    "sent": False,
                    "success": False,
                    **frena,
                }

        sin_ver = (
            {"guardia_sin_ver": frena["sin_ver"]}
            if isinstance(frena, dict) and frena.get("sin_ver")
            else {}
        )

        # CONSERVAR SE RESPETA (23/12/2026): con su interruptor, despues de
        # la guarda de la orden y antes del ensayo, no se acepta la oferta
        # que pide a uno de `conservar` de la orden del gestor (tampoco la
        # del Computer) salvo con permiso: el cierre de la jornada y la
        # orden (`la_orden_del_gestor.ejecutar`). Sin poder ver la oferta:
        # lo de siempre, con `conservar_sin_ver`. Apagado, None: lo de
        # siempre.
        if execute:
            try:
                from src.analysis.conservar_se_respeta import (
                    guardar as guardar_conservar,
                )

                conservar = guardar_conservar(
                    self, offer_id, permiso_de_conservar, lectura=lectura
                )
            except Exception:                       # noqa: BLE001
                conservar = None

            if isinstance(conservar, dict) and conservar.get("blocked"):
                return {
                    **request,
                    "sent": False,
                    "success": False,
                    **conservar,
                }

            if isinstance(conservar, dict) and conservar.get("sin_ver"):
                sin_ver = {
                    **sin_ver,
                    "conservar_sin_ver": conservar["sin_ver"],
                }

        if not execute or self._en_ensayo(request):
            return {
                **request,

                "sent":
                    False,

                "success":
                    True,

                **sin_ver,
            }

        response = (
            self.client.session.put(
                request["url"],
                json=request["json"],
                timeout=30,
            )
        )

        body = (
            self._safe_response(
                response
            )
        )

        (
            success,
            success_detail,
        ) = self._evaluate_success(
            response.status_code,
            body,
        )

        return {
            **request,

            "sent":
                True,

            "http_status":
                response.status_code,

            "response":
                body,

            "success":
                success,

            "success_detail":
                success_detail,

            **sin_ver,
        }

    # ==================================================
    # RECHAZAR OFERTA RECIBIDA
    # ==================================================

    def build_reject_offer_request(
        self,
        offer_id: int,
    ) -> dict[str, Any]:
        """
        Rechaza una oferta recibida.

        Endpoint validado manualmente en Biwenger:

            PUT /api/v2/offers/{offer_id}

        Payload:

            {"status": "rejected"}

        IMPORTANTE:
        offer_id es el ID de la oferta,
        no el ID del jugador.
        """

        if offer_id <= 0:
            raise ValueError(
                "El offer_id debe ser mayor que 0."
            )

        endpoint = (
            f"{self.client.BASE_URL}"
            f"/offers/{offer_id}"
        )

        payload = {
            "status":
                "rejected",
        }

        return {
            "operation":
                "REJECT_OFFER",

            "method":
                "PUT",

            "url":
                endpoint,

            "headers":
                self.get_headers_preview(),

            "json":
                payload,

            "offer_id":
                offer_id,

            "execute":
                False,
        }

    def reject_offer(
        self,
        offer_id: int,
        execute: bool = False,
    ) -> dict:
        """
        Rechaza una oferta recibida.

        DRY-RUN por defecto.
        """

        request = (
            self.build_reject_offer_request(
                offer_id=offer_id,
            )
        )

        # EL MODO SEGURO (05/12/2026): rechazar no hace falta (una oferta
        # sin contestar no vende nada) y tirarla podria quitarle a la
        # reparacion de caja la oferta que necesita. No pasa. Apagado,
        # None.
        frenada = _bloqueo_del_modo_seguro(request, execute)

        if frenada is not None:
            return frenada

        if not execute or self._en_ensayo(request):
            return {
                **request,

                "sent":
                    False,

                "success":
                    True,
            }

        response = (
            self.client.session.put(
                request["url"],
                json=request["json"],
                timeout=30,
            )
        )

        body = (
            self._safe_response(
                response
            )
        )

        (
            success,
            success_detail,
        ) = self._evaluate_success(
            response.status_code,
            body,
        )

        return {
            **request,

            "sent":
                True,

            "http_status":
                response.status_code,

            "response":
                body,

            "success":
                success,

            "success_detail":
                success_detail,
        }

    # ==================================================
    # MERCADO / VENTA
    # ==================================================

    def build_sale_request(
        self,
        player_id: int,
        price: int,
    ) -> dict[str, Any]:

        if price <= 0:
            raise ValueError(
                "El precio debe ser mayor que 0."
            )

        endpoint = (
            f"{self.client.BASE_URL}/market"
        )

        payload = {
            "type":
                "sell",

            "player":
                player_id,

            "price":
                price,
        }

        return {
            "operation":
                "LIST_FOR_SALE",

            "method":
                "POST",

            "url":
                endpoint,

            "headers":
                self.get_headers_preview(),

            "json":
                payload,

            "execute":
                False,
        }

    @por_el_embudo("list_player_for_sale")
    def list_player_for_sale(
        self,
        player_id: int,
        price: int,
        execute: bool = False,
        reparacion_de_caja: bool = False,
    ) -> dict:
        """
        Publica un jugador. DRY-RUN por defecto.

        `reparacion_de_caja`: solo cuenta con `BORDALAS_MODO_SEGURO`
        puesto (la publicacion pasa si es para volver a caja >= 0).
        Apagado, no cambia nada.
        """

        request = (
            self.build_sale_request(
                player_id=player_id,
                price=price,
            )
        )

        # EL MODO SEGURO (05/12/2026): publicar solo para reparar la
        # caja. Apagado, None. Los protegidos de la orden se frenan
        # igual despues.
        frenada_segura = _bloqueo_del_modo_seguro(
            request, execute, reparacion_de_caja
        )

        if frenada_segura is not None:
            return frenada_segura

        # LOS PROTEGIDOS DE LA ORDEN DEL GESTOR (29/09/2026)
        #
        #     Con el saldo en rojo, la liquidez publica a cualquiera en
        #     el orden de Biwenger, y lo publicado recibe oferta del
        #     Computer. Aqui, que es la unica puerta de publicar, se
        #     cierra para los que la orden protege (el fichaje y
        #     Yamal). Con la orden apagada o caducada, nada cambia.
        try:
            from src.actions.la_orden_del_gestor import protegidos

            if int(player_id) in protegidos():
                return {
                    **request,
                    "sent": False,
                    "success": False,
                    "blocked": "PROTEGIDO_POR_LA_ORDEN_DEL_GESTOR",
                }
        except Exception:                           # noqa: BLE001
            pass

        if not execute or self._en_ensayo(request):
            return {
                **request,
                "sent": False,
            }

        response = (
            self.client.session.post(
                request["url"],
                json=request["json"],
                timeout=30,
            )
        )

        body = (
            self._safe_response(
                response
            )
        )

        (
            success,
            success_detail,
        ) = self._evaluate_success(
            response.status_code,
            body,
        )

        return {
            **request,

            "sent":
                True,

            "http_status":
                response.status_code,

            "response":
                body,

            "success":
                success,

            "success_detail":
                success_detail,
        }

    # ==================================================
    # ALINEACIÃ“N
    # ==================================================

    def build_lineup_request(
        self,
        player_ids: list[int],
        formation: str,
        reserve_ids: list[int] | None = None,
    ) -> dict[str, Any]:

        if len(player_ids) != 11:
            raise ValueError(
                "La alineación debe contener "
                "exactamente 11 jugadores."
            )

        if len(set(player_ids)) != 11:
            raise ValueError(
                "Hay jugadores duplicados."
            )

        if reserve_ids is None:
            reserve_ids = []

        endpoint = (
            f"{self.client.BASE_URL}/user"
        )

        params = {
            "fields":
                "*,lineup(date)",
        }

        payload = {
            "lineup": {
                "type":
                    formation,

                "playersID":
                    player_ids,

                "reservesID":
                    reserve_ids,
            }
        }

        return {
            "operation":
                "LINEUP",

            "method":
                "PUT",

            "url":
                endpoint,

            "params":
                params,

            "headers":
                self.get_headers_preview(),

            "json":
                payload,

            "execute":
                False,
        }

    @por_el_embudo("save_lineup")
    def save_lineup(
        self,
        player_ids: list[int],
        formation: str,
        reserve_ids: list[int] | None = None,
        execute: bool = False,
    ) -> dict:

        request = (
            self.build_lineup_request(
                player_ids=player_ids,
                formation=formation,
                reserve_ids=reserve_ids,
            )
        )

        # EL MODO SEGURO (05/12/2026): el once de 11 PASA siempre (es lo
        # que no se puede dejar caer). Apagado, None.
        frenada = _bloqueo_del_modo_seguro(request, execute)

        if frenada is not None:
            return frenada

        if not execute or self._en_ensayo(request):
            return {
                **request,
                "sent": False,
            }

        response = (
            self.client.session.put(
                request["url"],
                params=request["params"],
                json=request["json"],
                timeout=30,
            )
        )

        body = (
            self._safe_response(
                response
            )
        )

        (
            success,
            success_detail,
        ) = self._evaluate_success(
            response.status_code,
            body,
        )

        return {
            **request,

            "sent":
                True,

            "http_status":
                response.status_code,

            "response":
                body,

            "success":
                success,

            "success_detail":
                success_detail,
        }

    # ==================================================
    # COBRAR LA RACHA DIARIA (28/09/2026)
    # ==================================================
    #
    #     La octava escritura. 250.000 EUR al llegar a cinco dias
    #     seguidos. Es la misma llamada que hace el boton «Canjear»
    #     de la app de Biwenger (modulo de usuario, v631):
    #     POST /account/dailyStreak/redeem con {"league": <id>}.

    def build_redeem_streak_request(
        self,
        league_id: int,
    ) -> dict[str, Any]:

        if not league_id or int(league_id) <= 0:
            raise ValueError(
                "El league_id debe ser mayor que 0."
            )

        endpoint = (
            f"{self.client.BASE_URL}"
            f"/account/dailyStreak/redeem"
        )

        return {
            "operation":
                "REDEEM_DAILY_STREAK",

            "method":
                "POST",

            "url":
                endpoint,

            "headers":
                self.get_headers_preview(),

            "json":
                {"league": int(league_id)},

            "execute":
                False,
        }

    def redeem_daily_streak(
        self,
        league_id: int,
        execute: bool = False,
    ) -> dict:

        request = (
            self.build_redeem_streak_request(
                league_id=league_id,
            )
        )

        if not execute or self._en_ensayo(request):
            return {
                **request,
                "sent": False,
            }

        response = (
            self.client.session.post(
                request["url"],
                json=request["json"],
                timeout=30,
            )
        )

        body = (
            self._safe_response(
                response
            )
        )

        (
            success,
            success_detail,
        ) = self._evaluate_success(
            response.status_code,
            body,
        )

        return {
            **request,

            "sent":
                True,

            "http_status":
                response.status_code,

            "response":
                body,

            "success":
                success,

            "success_detail":
                success_detail,
        }
