"""
LA CAJA VE LA ORDEN (09/12/2026, V3)

POR QUE EXISTE

    El 09/12 el gestor escribio la orden de Pepelu: `fichar` 12221 a
    4.519.900, pagado con dos ventas de `vender_si_ficha` con su propio
    `si_esta`: Remiro (7003, `si_esta` 11, David Soria, que ya es
    nuestro; `desde` el jue 10/12 a las 00:00) y Dani Lorenzo (41418,
    `si_esta` 12221, el propio Pepelu). Dos escepticos encontraron dos
    cajas ciegas:

    1. EL CIERRE DE LA JORNADA cuenta la caja como saldo menos TODAS las
       pujas vivas enteras (`el_cierre_de_la_jornada.la_caja` y
       `decidir`) y solo descuenta lo que pagan las ventas de la orden con
       `la_pagan_sus_ventas` y un `si_esta` GENERAL igual al fichaje
       (`la_orden_del_gestor.el_credito_de_sus_ventas`). Con un `si_esta`
       por jugador el credito es 0: con 1.848.449 de saldo veia
       -2.671.451 y vendia al Computer a Boye (fuera de su once, oferta
       de 4.554.700) y despues a Ramon, dos `conservar`, antes de que se
       resolviera la subasta. Las ventas de la orden ya la pagaban
       (2.640.000 + 1.438.900). El 09/12 se tapo a mano con `proteger`.
    2. LA RONDA DE LA MAÑANA corre en la misma vuelta de v10 despues de
       la orden (y de los chollos), con la foto del principio de la
       vuelta: no ve la puja que la orden acaba de poner, y su colchon
       (saldo - pujas vivas) se la salta. Podia pujar por otro con la
       caja ya comprometida y romper la regla de caja.

LA REGLA

    1. EL CIERRE (`el_credito`, `para_el_cierre`). Por cada `fichar` de
       la orden con puja viva (de la foto o de esta vuelta) de hasta lo
       escrito y que aun no es nuestro, cuentan como pagadas las ventas
       de `vender_si_ficha` que la orden HARA antes de que empiece la
       ronda, por la oferta viva del Computer, si llega a su `suelo`:
         - LAS DE SU RELEVO: el unico relevo que falta (su `si_esta` o el
           general) es ESE fichaje. Se cobran en la vuelta de despues del
           reset que resuelve la puja (las 07:15), con la oferta que el
           Computer renueva en ese reset para lo publicado (la misma
           suposicion que `la_pagan_sus_ventas`). Solo si ese reset cae a
           `MARGEN_TRAS_EL_RESET` (2 h) o mas del inicio de la ronda y su
           `desde` no es posterior a esa vuelta.
         - LAS QUE YA SE VENDEN: todos sus relevos ya son nuestros; la
           orden las cobra en cuanto pasa su `desde`. Con la oferta de hoy
           si su `desde` (o ahora) cae a `HORAS_ANTES_DEL_RESET` (3 h) o
           mas antes del reset (antes de la zona de silencio, con una
           vuelta por medio) y a `VUELTAS_ANTES_DE_LA_RONDA` (2) vueltas
           o mas del inicio de la ronda; si no, con la renovada, en la
           vuelta de las 07:15, como las de su relevo. Asi cuenta Remiro a
           las 23:07 del miercoles: su `desde` (00:00) llega antes de que
           caduque su oferta (07:00).
           LAS DOS VUELTAS (revision del 12/12). Con una sola, un `desde`
           justo antes de la ronda (las 20:00 de una ronda de las 21:00,
           con la puja aun viva: un aplazado o una puja a mano) daba
           credito en todas las vueltas de antes y dejaba la ronda en
           manos de la de las 20:07: si GitHub la pierde, llega tarde o se
           cuelga, la ronda empieza con la puja sin cubrir, y apagado el
           cierre ya habria vendido en cualquiera de las de antes. Con
           dos, si la primera no la cobra, la segunda aun puede, y si
           falla, su cierre lo ve (`_ya_pudo`) y vende como siempre. Las
           de la renovada ya tenian dos (las 07:15 y las 08:07, con
           `MARGEN_TRAS_EL_RESET` de 2 h).
           LO QUE CUESTA. En la penultima vuelta antes de la ronda (las
           19:07 de una ronda de las 21:00) ya no hay credito con la
           oferta de hoy, ni siquiera si la orden mando el ACEPTAR en esa
           vuelta sin saber si entro (`exito` None): sin credito, el
           cierre vende como siempre (a Boye, por ejemplo) y, si el
           ACEPTAR si entro, salen los dos. Es lo mismo que hace apagado
           en esa vuelta, nunca peor; se prefiere vender de mas a empezar
           la ronda con la puja sin cubrir.
       Y solo si la orden las venderia de verdad: el jugador sigue en la
       plantilla (lo cobrado en esta vuelta ya esta en la caja), no es
       intocable, no esta en `proteger` ni en `fichar` (con LA ORDEN EN
       EL ESCRITOR el escritor no acepta ninguna oferta por el, tampoco
       la del Computer; se mira aunque ese interruptor este quitado:
       mejor de menos), no es el ultimo recurso (`si_saldo_negativo`),
       todos sus relevos estan sanos ('ok' o 'warned' en el catalogo de
       la foto: EL PARTE DEL RELEVO de la orden), sin `si_esta` general
       todos los de la lista tienen el suyo (si no, la orden no vende a
       ninguno) y la orden sigue viva cuando se cobra (`caduca` despues
       de esa vuelta). Las de su relevo van a su fichaje; las que ya se
       venden, a los fichajes vivos en el orden de la lista. El credito
       de cada fichaje nunca pasa de su puja, y una venta cuenta una sola
       vez.
       LA VENTA QUE LA ORDEN YA PUDO HACER (revision del 09/12). El
       cierre corre en la misma vuelta DESPUES de la orden (en v10). Si
       el `desde` de una de las que ya se venden (o ninguno) ya habia
       pasado cuando corrio la orden (su propia hora, `corrio`, que la
       orden apunta con este interruptor; sin ella, la del estado de v10
       de esta vuelta, que se sella al acabar la vuelta; sin ninguna, la
       del cierre) y sigue en la plantilla, la orden
       pudo cobrarla y no la cobro: frenada, fallida o sin intentarlo.
       Esa no cuenta (ni con la oferta de hoy ni con la renovada), salvo
       que la orden la mandara en esta vuelta sin saber si entro
       (`enviada` y `exito` None: quiza ya esta cobrada). Si no, una
       venta que falla cada hora daba credito cada hora y dejaba al
       cierre solo la ultima vuelta antes de la ronda. Sin credito, el
       cierre vende como siempre.
       El cierre resta ese credito de la puja (si ya tenia el de
       `la_pagan_sus_ventas`, se queda el mayor). Una puja que pagan las
       ventas de la orden ya no hace vender a nadie, y menos a un
       `conservar`; lo que no cubren sigue contando entero.
    2. LA RONDA (`para_la_ronda`, `las_pujas_de_la_vuelta`). v10 le pasa
       las `hechas` de la orden de esta vuelta. Cada PUJAR que Biwenger
       pudo tomar (con exito, enviada sin saber si entro o que revento al
       mandarse: `la_hucha._quiza_entro`, mejor de mas) cuenta como puja
       viva por su importe y sustituye la que hubiera por ese jugador;
       cada CANCELAR_PUJA con exito la quita. Con eso hacen sus cuentas
       el colchon de la cartera, la caja libre de `solo_con_caja`, el
       hueco y el freno de PUJA_VIVA (y la cartera dice cuantas conto).

QUE NO HACE

    No escribe en Biwenger, ni en `data/`, ni en la orden. No vende ni
    puja: solo cambia lo que el cierre y la ronda ven al contar la caja.
    No cuenta como entrada una venta que no paga a ningun fichaje con puja
    viva (sin puja viva, al empezar la ronda solo vale lo cobrado), ni la
    del ultimo recurso, ni una oferta por debajo del suelo. Una puja
    subida a mano por encima de lo escrito (`puja`) no recibe credito,
    ni siquiera hasta lo escrito: todo o nada, a proposito (los suelos
    se calcularon para lo escrito). Tampoco cuenta la venta que llega
    DESPUES de que se resuelva la puja (sin puja viva no hay credito):
    si el jueves a las 07:15 Pepelu ya es nuestro y la oferta renovada
    de Dani aun no esta en la foto, el cierre puede vender a otro como
    siempre (pendiente). En MODO
    SEGURO (`BORDALAS_MODO_SEGURO`) el cierre no recibe credito: el
    escritor frena las ventas de la orden y las vende el propio cierre. A
    la ronda no le pasa lo que pujan los chollos ni lo que retira la
    revision de pujas en la misma vuelta (pendiente), y no toca
    `maximumBid`.

    Nace APAGADO: `BORDALAS_LA_CAJA_VE_LA_ORDEN`. Apagado, el cierre y la
    ronda son los de siempre byte a byte: ni una clave nueva en sus
    salidas, ni en `el_cierre.json`, ni en el estado de v10. Nunca lanza.
"""

from __future__ import annotations

import os

from datetime import datetime, timedelta, timezone


ENV = "BORDALAS_LA_CAJA_VE_LA_ORDEN"

# Las ventas de hoy: su `desde` (o ahora) tiene que caer 3 h o mas antes
# del reset de las 07:00. La zona de silencio empieza a las 04:45, y las
# vueltas son a los :07 de cada hora (salvo la de despues del reset, a
# las 07:15): con 3 h queda al menos una vuelta que puede escribir antes
# de que caduque la oferta.
HORAS_ANTES_DEL_RESET = 3

# Una vuelta por hora: lo que pasa su `desde` se cobra, como tarde, en la
# vuelta siguiente.
VUELTA = timedelta(hours=1)

# Las vueltas que tiene que haber entre el `desde` (o ahora) de una de las
# que ya se venden y el inicio de la ronda para darle credito con la oferta
# de hoy (revision del 12/12): la que la cobra y otra de repuesto. Con una
# sola, perder esa vuelta (un disparo que GitHub no lanza o una vuelta
# colgada) dejaba la ronda con la puja viva sin cubrir. Ver LA REGLA, 1.
VUELTAS_ANTES_DE_LA_RONDA = 2

# La vuelta de despues del reset (las 07:15, no a los :07 como las demas:
# la zona de silencio de 04:45-07:00 solo deja las de 04:45, 04:50 y
# 07:15, ver `el_cierre_de_la_jornada`) es la primera que cobra la oferta
# que el Computer renueva en el reset.
VUELTA_DEL_RESET = timedelta(minutes=15)


def activa() -> bool:
    """El interruptor, leido al llamarse. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# ============================================================
# AYUDAS QUE NUNCA LANZAN
# ============================================================

def _int(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        return int(x)
    except (TypeError, ValueError, OverflowError):
        return defecto


def _num(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        salida = float(x)
    except (TypeError, ValueError, OverflowError):
        return defecto
    if salida != salida or salida in (float("inf"), float("-inf")):
        return defecto
    return salida


def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _lista(x) -> list:
    try:
        return [f for f in (x or []) if isinstance(f, dict)]
    except Exception:                               # noqa: BLE001
        return []


def _ids(x) -> set:
    try:
        if isinstance(x, dict):
            x = x.keys()
        return {i for i in (_int(v) for v in (x or [])) if i is not None}
    except Exception:                               # noqa: BLE001
        return set()


def _importe(x) -> int:
    """El importe de una puja u oferta: `{"amount"}` o el numero suelto."""
    if isinstance(x, dict):
        return _int(x.get("amount"), 0) or 0
    return _int(x, 0) or 0


def _por_id(x) -> dict:
    try:
        return {_int(k): v for k, v in _dict(x).items() if _int(k) is not None}
    except Exception:                               # noqa: BLE001
        return {}


# ============================================================
# 1. EL CIERRE
# ============================================================

def cuando_se_cobra(*, ahora, reset, inicio, desde=None, tras_el_reset=False):
    """
    La hora de la vuelta en que la orden cobra una venta antes de que
    empiece la ronda (`inicio`), o None si no llega.

        tras_el_reset  False: la venta ya se puede hacer (sus relevos son
                       nuestros); True: espera a la puja que resuelve el
                       `reset`

    Sin esperar al reset, con la oferta de hoy: su `desde` (o ahora) a
    `HORAS_ANTES_DEL_RESET` o mas antes del reset y a
    `VUELTAS_ANTES_DE_LA_RONDA` vueltas o mas del inicio (la que cobra y
    una de repuesto); se cobra en la primera. Si no, o si espera al reset,
    con la oferta renovada en la vuelta de las 07:15: el reset a
    `MARGEN_TRAS_EL_RESET` o mas del inicio y su `desde`, si lo tiene, no
    despues de esa vuelta. Pura; con basura, None.
    """
    try:
        from src.actions.la_orden_del_gestor import MARGEN_TRAS_EL_RESET

        if not all(isinstance(t, datetime) for t in (ahora, reset, inicio)):
            return None
        if desde is not None and not isinstance(desde, datetime):
            return None
        if not tras_el_reset:
            t0 = max(ahora, desde) if desde is not None else ahora
            if (t0 <= reset - timedelta(hours=HORAS_ANTES_DEL_RESET)
                    and t0 + VUELTAS_ANTES_DE_LA_RONDA * VUELTA <= inicio):
                return t0 + VUELTA
        cobra = reset + VUELTA_DEL_RESET
        if desde is not None and desde > cobra:
            return None
        if inicio - reset < timedelta(hours=MARGEN_TRAS_EL_RESET):
            return None
        return cobra
    except Exception:                               # noqa: BLE001
        return None


def _hora(x):
    """Un datetime con zona (UTC si no la trae), de un datetime o de un
    texto ISO (con `Z` tambien). None si no se puede. Nunca lanza."""
    try:
        if not isinstance(x, datetime):
            x = datetime.fromisoformat(str(x).replace("Z", "+00:00"))
        return x if x.tzinfo else x.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def la_vuelta_de_la_orden(de_la_vuelta) -> dict:
    """
    Lo que el cierre sabe de la orden de ESTA vuelta, del estado de v10
    que ya dio por bueno (`de_la_vuelta`; vacio si es de otra vuelta):
    `{"hechas": [las hechas de la orden], "hora": cuando corrio o None}`.

    `hora` es la de la propia orden (`corrio`, el `ahora` con que miro
    cada `desde`; la apunta con este interruptor puesto). Sin ella, la
    del estado de v10, que se sella al ACABAR la vuelta (despues de la
    orden, los chollos y la ronda): un `desde` que pasa entre la orden y
    ese sello se leia como «ya pudo y no lo cobro» (revision del 12/12).
    Nunca lanza.
    """
    try:
        de_la_vuelta = _dict(de_la_vuelta)
        orden = _dict(de_la_vuelta.get("orden_del_gestor"))
        hora = _hora(orden.get("corrio")) if orden.get("corrio") else None
        sello = de_la_vuelta.get("timestamp")
        if hora is None and sello:
            hora = _hora(sello)
        return {"hechas": _lista(orden.get("hechas")), "hora": hora}
    except Exception:                               # noqa: BLE001
        return {"hechas": [], "hora": None}


def _ya_pudo(pid, desde, ahora, de_esta_vuelta):
    """
    El motivo para no contar una de las que ya se venden si la orden ya
    pudo cobrarla en esta vuelta y no la cobro (ver LA REGLA, 1), o None
    si cuenta. Pudo si su `desde` (o ninguno) no es posterior a cuando
    corrio la orden (`la_vuelta_de_la_orden`: su `corrio` o la hora de v10
    de esta vuelta; sin ninguna, `ahora`).
    Cuenta solo si la orden la mando sin saber si entro (`enviada` y
    `exito` None). Fallida, frenada (`exito` False), reventada (sin
    enviar) o sin intentarlo: no cuenta. Nunca lanza (con basura, no
    cuenta).
    """
    try:
        vuelta = _dict(de_esta_vuelta)
        hora = _hora(vuelta.get("hora")) if vuelta.get("hora") else None
        corrio = min(hora, ahora) if hora is not None else ahora
        if desde is not None and desde > corrio:
            return None
        for h in _lista(vuelta.get("hechas")):
            if (h.get("accion") == "ACEPTAR_OFERTA_DEL_COMPUTER"
                    and _int(h.get("player_id")) == pid
                    and h.get("enviada") is True and h.get("exito") is None):
                return None
        return ("la orden ya pudo cobrarlo en esta vuelta y no lo cobro (frenada, "
                "fallida o sin intentarlo): no cuenta, el cierre vende como siempre")
    except Exception:                               # noqa: BLE001
        return "no se sabe si la orden ya pudo cobrarlo: no cuenta"


def _sin_credito_de_manager(linea) -> bool:
    """`la_orden_oferta_a_managers.no_tiene_credito`; False si falla."""
    try:
        from src.actions.la_orden_oferta_a_managers import no_tiene_credito

        return no_tiene_credito(linea)
    except Exception:                               # noqa: BLE001
        return False


def el_credito(orden, pujas, plantilla, ofertas, estados, ahora, horas, *,
               de_esta_vuelta=None) -> dict:
    """
    Lo que pagan las ventas de la orden de cada `fichar` con puja viva
    (ver LA REGLA, 1). Pura: ni red, ni disco, ni reloj.

        orden     la orden del gestor (ya leida; quien llama mira si vale)
        pujas     {player_id: {"offer_id", "amount"}} nuestras pujas vivas,
                  con las de esta vuelta
        plantilla {player_id} de los nuestros, sin lo vendido en la vuelta
        ofertas   {player_id: {"offer_id", "amount"}} del Computer
        estados   {player_id: status} del catalogo de la foto
        ahora     la hora de la vuelta; `horas`, las que faltan para la
                  proxima ronda de cualquier clase (el plazo de la caja)
        de_esta_vuelta  lo que hizo la orden en esta vuelta
                  (`la_vuelta_de_la_orden`); None = no se sabe: la venta
                  que la orden ya pudo hacer no cuenta

    Devuelve {"credito": {fichaje: euros}, "ventas": [{player_id, nombre,
    importe, suelo, como, para, cobra}], "fuera": [{player_id, nombre,
    motivo}]}. `como` es SU_RELEVO o YA_SE_VENDE. Con basura, todo vacio.
    """
    salida = {"credito": {}, "ventas": [], "fuera": []}
    try:
        from src.actions.la_orden_del_gestor import SANOS, _cuando, _el_proximo_reset, _intocables

        orden = _dict(orden)
        horas = _num(horas)
        if not isinstance(ahora, datetime) or horas is None:
            return salida
        if ahora.tzinfo is None:
            ahora = ahora.replace(tzinfo=timezone.utc)
        inicio = ahora + timedelta(hours=horas)
        reset = _el_proximo_reset(ahora)
        if reset is None:
            return salida

        plantilla = _ids(plantilla)
        pujas, ofertas, estados = _por_id(pujas), _por_id(ofertas), _por_id(estados)

        # Los fichajes vivos: puja viva de hasta lo escrito (una subida a
        # mano no tiene los suelos calculados para ella) y aun no nuestros.
        vivos = {}
        for f in _lista(orden.get("fichar")):
            fid = _int(f.get("player_id"))
            escrita = _int(f.get("puja"), 0) or 0
            if fid is None or fid in plantilla or fid not in pujas or fid in vivos:
                continue
            # LA ORDEN OFERTA A MANAGERS (31/12/2026, V8): con su
            # interruptor, la oferta a un manager no tiene credito de
            # `vender_si_ficha`. Apagado, no cambia nada.
            if _sin_credito_de_manager(f):
                continue
            importe = _importe(pujas.get(fid))
            if 0 < importe <= escrita:
                vivos[fid] = importe
        if not vivos:
            return salida

        venta = _dict(orden.get("vender_si_ficha"))
        general = _int(venta.get("si_esta"))
        jugadores = _lista(venta.get("jugadores"))
        if general is None and not all(_int(j.get("si_esta")) for j in jugadores):
            salida["fuera"].append({
                "player_id": None, "nombre": None,
                "motivo": ("sin si_esta general y no todos tienen el suyo: la orden "
                           "no vende a ninguno"),
            })
            return salida

        intocables = _intocables(orden)
        # Los que el escritor no deja vender (LA ORDEN EN EL ESCRITOR):
        # `proteger` y `fichar`, venga de quien venga la oferta.
        protegidos = _ids(x.get("player_id") for x in
                          _lista(orden.get("proteger")) + _lista(orden.get("fichar")))
        caduca = _cuando(orden.get("caduca"))
        de_su_relevo = {fid: 0 for fid in vivos}
        ya_se_venden, vistos = [], set()
        for j in jugadores:
            pid = _int(j.get("player_id"))
            nombre = str(j.get("nombre") or "").strip()
            if pid is None or pid in vistos:
                continue
            vistos.add(pid)

            def _fuera(motivo, pid=pid, nombre=nombre):
                salida["fuera"].append({"player_id": pid, "nombre": nombre or None,
                                        "motivo": motivo})

            if pid not in plantilla:
                _fuera("ya no esta en la plantilla")
                continue
            if nombre.lower() in intocables:
                _fuera("es intocable")
                continue
            if pid in protegidos:
                _fuera("esta en proteger o fichar: el escritor no acepta ofertas por el")
                continue
            if j.get("si_saldo_negativo"):
                _fuera("es el ultimo recurso (si_saldo_negativo)")
                continue
            relevos = {r for r in (general, _int(j.get("si_esta"))) if r is not None}
            faltan = relevos - plantilla
            if len(faltan) > 1 or (faltan and next(iter(faltan)) not in vivos):
                _fuera("su relevo no es un fichaje de la orden con puja viva")
                continue
            malos = sorted(r for r in relevos
                           if str(estados.get(r) or "").strip().lower() not in SANOS)
            if malos:
                _fuera(f"su relevo {malos} no esta sano en el catalogo: la orden no lo cobraria")
                continue
            suelo = _int(j.get("suelo"), 0) or 0
            oferta = _importe(ofertas.get(pid))
            if oferta <= 0 or oferta < suelo:
                _fuera("sin oferta del Computer que llegue a su suelo")
                continue
            desde = None
            if j.get("desde"):
                desde = _cuando(j.get("desde"))
                if desde is None:
                    _fuera("su desde no se puede leer")
                    continue
            if not faltan:
                motivo = _ya_pudo(pid, desde, ahora, de_esta_vuelta)
                if motivo:
                    _fuera(motivo)
                    continue
            cobra = cuando_se_cobra(ahora=ahora, reset=reset, inicio=inicio, desde=desde,
                                    tras_el_reset=bool(faltan))
            if cobra is None:
                _fuera("no se cobraria antes de que empiece la ronda")
                continue
            if caduca is not None and cobra >= caduca:
                _fuera("la orden caduca antes de la vuelta que lo cobraria")
                continue
            fila = {"player_id": pid, "nombre": nombre or None, "importe": oferta,
                    "suelo": suelo, "cobra": cobra.astimezone(timezone.utc).isoformat()}
            if faltan:
                fid = next(iter(faltan))
                de_su_relevo[fid] += oferta
                fila.update({"como": "SU_RELEVO", "para": fid})
            else:
                fila.update({"como": "YA_SE_VENDE", "para": None})
                ya_se_venden.append(fila)
            salida["ventas"].append(fila)

        # Primero lo de su relevo; lo que no cubre, de la bolsa de las que
        # ya se venden, fichaje a fichaje en el orden de la lista.
        bolsa = sum(f["importe"] for f in ya_se_venden)
        pagan = []
        for fid, importe in vivos.items():
            propio = min(importe, de_su_relevo.get(fid, 0))
            de_la_bolsa = min(importe - propio, bolsa)
            bolsa -= de_la_bolsa
            if de_la_bolsa > 0:
                pagan.append(fid)
            if propio + de_la_bolsa > 0:
                salida["credito"][fid] = propio + de_la_bolsa
        for fila in ya_se_venden:
            fila["para"] = list(pagan) or None
        return salida
    except Exception:                               # noqa: BLE001
        return {"credito": {}, "ventas": [], "fuera": []}


def para_el_cierre(orden, pujas, plantilla, ofertas, estados, ahora, horas, *,
                   de_esta_vuelta=None):
    """
    `el_credito` para `el_cierre_de_la_jornada.correr`, o None si no toca:
    el interruptor quitado (lo de siempre), la orden apagada, caducada o
    que no vale, o el modo seguro puesto (el escritor frena las ventas de
    la orden y las vende el cierre). `de_esta_vuelta`, lo que hizo la
    orden en esta vuelta (`la_vuelta_de_la_orden`). Nunca lanza.
    """
    try:
        if not activa():
            return None
        from src.actions.la_orden_del_gestor import activa as orden_activa, validar
        from src.biwenger.write_client import modo_seguro

        if not orden_activa() or validar(orden, ahora) is not None or modo_seguro():
            return None
        return el_credito(orden, pujas, plantilla, ofertas, estados, ahora, horas,
                          de_esta_vuelta=de_esta_vuelta)
    except Exception:                               # noqa: BLE001
        return None


def descontar(pujas, credito, ya_descontado=None) -> dict:
    """
    Resta de la puja de cada fichaje lo que pagan las ventas de la orden
    (`credito`, {fichaje: euros}), sin contar dos veces lo que ya resto
    `la_pagan_sus_ventas` (`ya_descontado`): en total, el mayor de los
    dos. Toca `pujas` en sitio y devuelve {fichaje: lo restado aqui}.
    Nunca lanza.
    """
    restado = {}
    try:
        ya = _por_id(ya_descontado)
        for fid, euros in _por_id(credito).items():
            if fid not in pujas:
                continue
            extra = max(0, (_int(euros, 0) or 0) - (_int(ya.get(fid), 0) or 0))
            if extra <= 0:
                continue
            antes = _importe(pujas[fid])
            pujas[fid] = {**_dict(pujas[fid]), "amount": max(0, antes - extra)}
            restado[fid] = antes - pujas[fid]["amount"]
    except Exception:                               # noqa: BLE001
        pass
    return restado


def el_parte(bloque) -> list:
    """Las lineas del credito para el parte del cierre. Nunca lanza."""
    lineas = []
    try:
        bloque = _dict(bloque)
        for fid, euros in _dict(bloque.get("credito")).items():
            lineas.append(f"  LA CAJA VE LA ORDEN: la puja por {fid} la pagan las ventas de "
                          f"la orden: {euros} fuera de la caja")
        for v in _lista(bloque.get("ventas")):
            lineas.append(f"      {v.get('como')} {v.get('player_id')} {v.get('nombre') or ''} "
                          f"{v.get('importe')} (suelo {v.get('suelo')}), se cobra {v.get('cobra')}")
        for v in _lista(bloque.get("fuera")):
            lineas.append(f"      no cuenta {v.get('player_id')} {v.get('nombre') or ''}: "
                          f"{v.get('motivo')}")
    except Exception as error:                      # noqa: BLE001
        lineas.append(f"  (la caja ve la orden: el parte no se pudo escribir: "
                      f"{type(error).__name__})")
    return lineas


# ============================================================
# 2. LA RONDA
# ============================================================

def para_la_ronda(orden_del_gestor) -> dict:
    """
    Lo que v10 le pasa a la ronda: `{"de_esta_vuelta": [hechas de la
    orden]}` con el interruptor puesto; `{}` quitado (la llamada de
    siempre). Nunca lanza.
    """
    try:
        if not activa():
            return {}
        return {"de_esta_vuelta": _lista(_dict(orden_del_gestor).get("hechas"))}
    except Exception:                               # noqa: BLE001
        return {}


def las_pujas_de_la_vuelta(nuestras_pujas, hechas) -> tuple:
    """
    `(pujas, visto)`: nuestras pujas de la foto con lo que la orden pujo y
    retiro en esta vuelta encima. Un PUJAR que Biwenger pudo tomar (con
    exito, enviado sin saber si entro, o que revento al mandarse: un
    timeout despues del POST; `la_hucha._quiza_entro`) cuenta como puja
    viva por su importe (sin `offer_id`) y sustituye la que hubiera; uno
    fallido (`exito` False) o en ensayo, no. Un CANCELAR_PUJA con exito
    la quita (si no se sabe, se queda). Cuenta de mas, nunca de menos.
    No toca `nuestras_pujas`. `visto` = {"pujas": {player_id: importe},
    "canceladas": [player_id]}. Con basura, las de la foto tal cual.
    """
    base = _dict(nuestras_pujas)
    try:
        from src.analysis.la_hucha import _quiza_entro

        pujas = dict(base)
        visto = {"pujas": {}, "canceladas": []}
        for h in _lista(hechas):
            pid = _int(h.get("player_id"))
            if pid is None:
                continue
            accion = h.get("accion")
            exito = h.get("exito")
            if accion == "PUJAR":
                importe = _int(h.get("importe"), 0) or 0
                if _quiza_entro(h) and importe > 0:
                    pujas[pid] = {"offer_id": None, "amount": importe}
                    visto["pujas"][pid] = importe
                    if pid in visto["canceladas"]:
                        visto["canceladas"].remove(pid)
            elif accion == "CANCELAR_PUJA" and exito is True:
                pujas.pop(pid, None)
                visto["pujas"].pop(pid, None)
                if pid not in visto["canceladas"]:
                    visto["canceladas"].append(pid)
        return pujas, visto
    except Exception:                               # noqa: BLE001
        return base, {"pujas": {}, "canceladas": []}
