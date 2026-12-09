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
           vuelta por medio) y antes de la ronda; si no, con la renovada,
           en la vuelta de las 07:15, como las de su relevo. Asi cuenta
           Remiro a las 23:07 del miercoles: su `desde` (00:00) llega
           antes de que caduque su oferta (07:00).
       Y solo si la orden las venderia de verdad: el jugador sigue en la
       plantilla (lo cobrado en esta vuelta ya esta en la caja), no es
       intocable, no es el ultimo recurso (`si_saldo_negativo`), todos
       sus relevos estan sanos ('ok' o 'warned' en el catalogo de la
       foto: EL PARTE DEL RELEVO de la orden) y, sin `si_esta` general,
       todos los de la lista tienen el suyo (si no, la orden no vende a
       ninguno). Las de su relevo van a su fichaje; las que ya se venden,
       a los fichajes vivos en el orden de la lista. El credito de cada
       fichaje nunca pasa de su puja, y una venta cuenta una sola vez.
       El cierre resta ese credito de la puja (si ya tenia el de
       `la_pagan_sus_ventas`, se queda el mayor). Una puja que pagan las
       ventas de la orden ya no hace vender a nadie, y menos a un
       `conservar`; lo que no cubren sigue contando entero.
    2. LA RONDA (`para_la_ronda`, `las_pujas_de_la_vuelta`). v10 le pasa
       las `hechas` de la orden de esta vuelta. Cada PUJAR con exito (o
       enviada sin saber si entro) cuenta como puja viva por su importe y
       sustituye la que hubiera por ese jugador; cada CANCELAR_PUJA con
       exito la quita. Con eso hacen sus cuentas el colchon de la
       cartera, la caja libre de `solo_con_caja`, el hueco y el freno de
       PUJA_VIVA.

QUE NO HACE

    No escribe en Biwenger, ni en `data/`, ni en la orden. No vende ni
    puja: solo cambia lo que el cierre y la ronda ven al contar la caja.
    No cuenta como entrada una venta que no paga a ningun fichaje con puja
    viva (sin puja viva, al empezar la ronda solo vale lo cobrado), ni la
    del ultimo recurso, ni una oferta por debajo del suelo. En MODO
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
# vueltas son a los :07 de cada hora: con 3 h queda al menos una vuelta
# que puede escribir antes de que caduque la oferta.
HORAS_ANTES_DEL_RESET = 3

# Una vuelta por hora: lo que pasa su `desde` se cobra, como tarde, en la
# vuelta siguiente.
VUELTA = timedelta(hours=1)

# La vuelta de despues del reset (las 07:15) es la primera que cobra la
# oferta que el Computer renueva en el reset.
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
    `HORAS_ANTES_DEL_RESET` o mas antes del reset y una vuelta antes de la
    ronda. Si no, o si espera al reset, con la oferta renovada en la
    vuelta de las 07:15: el reset a `MARGEN_TRAS_EL_RESET` o mas del
    inicio y su `desde`, si lo tiene, no despues de esa vuelta. Pura;
    con basura, None.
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
                    and t0 + VUELTA <= inicio):
                return t0 + VUELTA
        cobra = reset + VUELTA_DEL_RESET
        if desde is not None and desde > cobra:
            return None
        if inicio - reset < timedelta(hours=MARGEN_TRAS_EL_RESET):
            return None
        return cobra
    except Exception:                               # noqa: BLE001
        return None


def el_credito(orden, pujas, plantilla, ofertas, estados, ahora, horas) -> dict:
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
            cobra = cuando_se_cobra(ahora=ahora, reset=reset, inicio=inicio, desde=desde,
                                    tras_el_reset=bool(faltan))
            if cobra is None:
                _fuera("no se cobraria antes de que empiece la ronda")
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


def para_el_cierre(orden, pujas, plantilla, ofertas, estados, ahora, horas):
    """
    `el_credito` para `el_cierre_de_la_jornada.correr`, o None si no toca:
    el interruptor quitado (lo de siempre), la orden apagada, caducada o
    que no vale, o el modo seguro puesto (el escritor frena las ventas de
    la orden y las vende el cierre). Nunca lanza.
    """
    try:
        if not activa():
            return None
        from src.actions.la_orden_del_gestor import activa as orden_activa, validar
        from src.biwenger.write_client import modo_seguro

        if not orden_activa() or validar(orden, ahora) is not None or modo_seguro():
            return None
        return el_credito(orden, pujas, plantilla, ofertas, estados, ahora, horas)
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
    retiro en esta vuelta encima. Un PUJAR con exito, o enviado sin saber
    si entro, cuenta como puja viva por su importe (sin `offer_id`) y
    sustituye la que hubiera; un CANCELAR_PUJA con exito la quita (si no
    se sabe, se queda: cuenta de mas, nunca de menos). No toca
    `nuestras_pujas`. `visto` = {"pujas": {player_id: importe},
    "canceladas": [player_id]}. Con basura, las de la foto tal cual.
    """
    base = _dict(nuestras_pujas)
    try:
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
                entro = exito is True or (h.get("enviada") and exito is None)
                if entro and importe > 0:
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
