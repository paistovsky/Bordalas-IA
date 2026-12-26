"""
CONSERVAR SE RESPETA (23/12/2026, V5)

EL HUECO (medido el 22/12)

    La orden del gestor (`config/la_orden_del_gestor.json`) tiene dos
    listas para los jugadores de la plantilla:

        proteger    nadie los publica ni los vende
        conservar   titulares que no se venden sin aviso previo; el
                    canal para venderlos tras el aviso es la propia
                    orden (`vender_si_ficha` y `viajes`)

    `conservar` casi no protegia:

    - LA LIQUIDEZ DEL MOTOR VIEJO (`decision_orchestrator`,
      LIQUIDITY_MAINTENANCE y SOLVENCY_LIQUIDITY -> LIST_FOR_LIQUIDITY)
      publica `to_list[0]`, y la cola solo pierde a los de
      `la_orden_del_gestor.protegidos()` (`los_que_se_pueden_publicar`).
      En el ensayo del 22/12 (la orden sin los temporales en
      `proteger`) habria publicado al portero titular, en `conservar`,
      por 6.590.000.
    - EL ESCRITOR (`write_client.accept_offer` ->
      `la_orden_en_el_escritor.lo_que_frena`) deja pasar la oferta del
      Computer por un conservado venga de quien venga: solo frena la de
      un manager y la contraoferta.

    Por eso la orden lleva a 15 de 16 en `proteger`, y `proteger` cierra
    tambien el canal bueno (`vender_si_ficha`).

QUE HACE, ENCENDIDO

    Los conservados son los de `la_orden_del_gestor.conservados()`:
    `conservar`, `proteger` y `fichar` de la orden viva y valida (la
    misma funcion, no una copia). Con la orden apagada, caducada o que
    no vale, vacio: no se frena nada.

    1. LA LIQUIDEZ DEL MOTOR VIEJO.
       a) `los_que_se_pueden_publicar` saca de la cola tambien a los
          conservados (`los_que_no_publica_la_liquidez`), con el motivo
          CONSERVADO_POR_LA_ORDEN_DEL_GESTOR (el de `proteger` sigue con
          el suyo). Las dos publicaciones de liquidez leen esa cola.
       b) La cobranza del plan (`offers_to_collect`) salta la oferta de
          un conservado ANTES de elegir (`fuera_los_conservados`): el
          ejecutor ya la frenaba DESPUES (BLOCKED_PROTECTED_PLAYER) y la
          vuelta del motor viejo se quedaba sin accion, vuelta tras
          vuelta, en cuanto un conservado no estuviera en `proteger`.
          A quien se salta queda en `no_se_cobran_por_conservar`.

    2. EL ESCRITOR (`guardar`, desde `accept_offer` con `execute=True`,
       despues de la guarda de la orden en el escritor y ANTES del
       ensayo). Sin permiso, no se acepta ninguna oferta que pida a un
       conservado (`requestedPlayers` y `player` de la oferta FRESCA de
       `/market`, como `la_orden_en_el_escritor`), sea del Computer o de
       un manager. Frenada: no sale nada hacia Biwenger y el ensayo no
       la apunta. El escritor devuelve lo de siempre con `sent` False y
       `success` False, y ademas `status` BLOQUEADA_POR_LA_ORDEN,
       `blocked` CONSERVADO_POR_LA_ORDEN_DEL_GESTOR (el mismo codigo que
       la guarda de la orden en el escritor: los llamadores ya lo saben
       leer), `guardia` CONSERVAR_SE_RESPETA, `reason`, `de_la_orden`,
       `pedidos` y `de_un_manager`.

       EL PERMISO (`permiso_de_conservar`, parametro nuevo de
       `accept_offer`). Lo da UN sitio, `la_orden_del_gestor.ejecutar`,
       y solo a ACEPTAR_OFERTA_DEL_COMPUTER (`el_permiso`):

           EL_CIERRE   la accion lleva `cierre: True` Y `para_el_0:
                       True`. `cierre` solo lo pone el cierre de la
                       jornada (la misma marca con la que el modo seguro
                       deja pasar su reparacion de caja, `_de_caja`);
                       `para_el_0`, el cierre en la venta de un
                       conservado, y True solo si la eligio para llegar a
                       0 (revision del 23/12: el colchon de 1 M de EL
                       CIERRE DEJA EL COLCHON no es razon para vender a
                       un conservado sin aviso).
           LA_ORDEN    `ejecutar(..., de_la_orden)` a True, que solo pasa
                       `la_orden_del_gestor.correr`: `vender_si_ficha` y
                       `viajes`, el canal para vender a un conservado
                       tras el aviso.

       Con permiso: lo de siempre, sin GET (la guarda de la orden en el
       escritor sigue mirando `proteger` y la oferta de un manager).

       POR QUE NO LA PILA. El embudo (`el_embudo.el_origen`) saca el
       origen de la pila, y sirve para apuntarlo: una heuristica (nombres
       de modulo y funcion, `__main__` con `python -m`, un tope de
       marcos, las pasarelas) que el propio embudo usa solo para el
       libro y nunca para decidir. Convertirla en la llave de vender
       haria que renombrar una funcion o envolverla dejara al cierre sin
       poder cuadrar la caja (o diera la llave a quien no es). La marca
       explicita va con la accion, no depende de como se arranque el
       proceso y se prueba con una busqueda de texto: solo el cierre marca
       sus acciones con `cierre` a True y solo `correr` de la orden pasa
       `de_la_orden` a True.

       Sin poder ver la oferta (el GET falla, no da 200, la oferta no
       esta o no pide a nadie que se sepa leer): la escritura sigue como
       siempre y lleva `conservar_sin_ver` con el motivo. Las guardias
       de cada llamador (abajo) siguen ahi.

       UNA SOLA LECTURA (revision del 23/12). La guarda de la orden en
       el escritor (en produccion) y esta leen la oferta del MISMO GET
       de `/market` (`la_orden_en_el_escritor.una_lectura`, que
       `accept_offer` pasa a las dos): lo hace la primera que lo
       necesita y la otra lo reutiliza. Asi, encendido, una aceptacion
       sin permiso hace un GET y no dos, y las dos guardas ven la misma
       oferta. Si ninguna lo necesita, ningun GET.

    3. LOS DEMAS ESCRITORES QUE PUBLICAN O ACEPTAN (revisados uno a uno)

       Miran `conservar` (con el interruptor):

       - LA RONDA (`la_ronda_de_la_manana.correr`): vende su propio
         libro y no cambia, salvo para el conservado de su libro (Ciss,
         Guido, Isi y Guridi entraron por ella): su SALIDA no lo acepta
         ni lo publica (`decidir(no_se_vende=...)`), y el colchon de la
         cartera ya no lo cuenta como liquido al 92 % (`el_colchon` y
         `cabe_en_el_colchon`, la del motor viejo): solo lo podria vender
         el cierre, y la ronda no puede pujar a credito de el. Sus
         `protegidos` (el freno de compra y la traza del libro de la
         ronda) no cambian: un conservado que ya no es nuestro se puede
         volver a comprar.
       - EL CIERRE DE LA JORNADA (`el_cierre_de_la_jornada`, con el
         permiso EL_CIERRE): a un conservado lo vende solo para llegar a
         0 (`decidir(conservados=...)`), nunca para el colchon de 1 M, y
         la regla de la cartera (en rojo, el once sin el inventario de la
         ronda) no lo saca del once. LAS DOS PASADAS (V6, revision de la
         V5): primero vende lo de siempre SIN los conservados (ultimos
         recursos incluidos); solo si aun falta para 0, el minimo de
         conservados que lo cubre: los del banquillo y, si no llegan, el
         de la cartera que esta en el once (del cierre o el escrito); a
         menos de 20 h, tambien el relevo conservado. Con ellos dentro, lo
         de la primera pasada que sobra no se vende. A 40 h o mas del
         primer partido no vende a ningun conservado (ni marca
         `para_el_0`): la caja en rojo puede ser de pujas especulativas que
         el propio cierre retira a menos de 40 h; el plan dice a cuales
         venderia (`la_segunda_pasada`), y ya cuenta con ellos: lo de la
         primera pasada que a menos de 40 h sobraria no lo vende antes,
         y el de la cartera se publica (sin aceptar su oferta). Lo que
         cubriria a menos de 20 h el relevo que no es conservado no lo
         cubre un conservado. Un titular del once escrito que
         puede jugar y no es de la cartera no lo vende nunca (como
         siempre). Y si el que sale de un cambio vivo de la mejora es
         conservado (el escritor le frena la venta a la mejora), sale de
         `no_vender`, como en el modo seguro: lo puede vender el cierre
         si falta para llegar a 0 (`conservar_no_vender` en el plan).
       - LOS CHOLLOS (`los_chollos.correr`): igual con el suyo: el
         conservado sale del libro que ve la reventa
         (`sin_los_conservados`); el libro que se guarda no cambia.
       - LA MEJORA DEL ONCE (`la_mejora_del_once.correr`, apagada en
         produccion): un conservado no puede ser el que SALE de un
         cambio nuevo (`con_los_conservados` sobre sus `protegidos`). Si
         no, ficharia al que entra y el escritor le frenaria la venta
         del que sale: la caja sin lo que iba a cobrar.
       - LA ROTACION (`la_rotacion.correr`, apagada): lo mismo; el
         conservado cuenta como `no_rotar`.

       No cambian, y por que:

       - LA ORDEN (`vender_si_ficha`, `viajes`): es el canal (permiso
         LA_ORDEN).
       - EL PARTE VENDE: ya salta a los conservados
         (`el_parte_vende`, `conservados`).
       - LAS DOS ACEPTACIONES DEL MOTOR VIEJO (ACCEPT_RECOVERY_OFFER,
         ACCEPT_CLUSTER_BEFORE_EXPIRY): ya saltan a los conservados en
         el ejecutor, y el escritor frena ahora tambien la oferta por
         varios.
       - COMPETITIVE V2 y V10 RAISE_COUNTER/CANCEL_COUNTER: ofertas de
         managers y contraofertas; ya las frenan la orden en los
         managers y la orden en el escritor.
       - LA RENOVACION (RENEW_MARKET_LISTING del motor viejo y la de la
         ventana, `renovar_executor`): mantiene viva CUALQUIER
         publicacion nuestra que no este en `proteger` (EL PROTEGIDO NO
         GASTA LA VUELTA solo quita a los protegidos). Encendido, las
         nuevas de un conservado solo las ponen el cierre (a 64 h) y la
         orden. Pero una que ya existia al encender, de la ronda o de la
         liquidez, el motor viejo la seguiria renovando con la escritura
         de su vuelta, y su oferta solo la podrian cobrar el cierre o la
         orden: el 23/12 es Ciss (publicado por la ronda el 21/12, con
         su oferta del Computer; hoy no se renueva porque esta en
         `proteger`). No se toca en el codigo porque no esta medido que
         el cierre no necesite esa renovacion para cobrar en sus ultimas
         horas (su publicacion dura 48 h y la pone a 64 h). Retirarlas es
         el paso 2 de AL ENCENDERLO: a mano, del dueño, y opcional.
       - V10.6 EXIT_LISTING (`live_sale_executor`): apagado en produccion
         por `BORDALAS_SIN_COMPRA_V10`. Si se volviera a encender
         publicaria a un conservado (como a Roberto con CUT_LOSS), pero
         nadie podria aceptar su oferta sin permiso: una escritura
         perdida por vuelta, no una venta. Pendiente si se enciende.
       - EL ESCAPARATE: solo publica viajes del carril (apagado).
       - `salida_executor.cobrar` (viajes del carril, sin llamador en
         produccion) y `live_solvency_recovery` (a mano): no traen
         permiso; el escritor les frena un conservado y lo dicen.

QUE NO HACE

    No toca la contraoferta (`counter_offer`: es de la orden en el
    escritor), ni publicar fuera de la liquidez del motor viejo y de los
    libros de la ronda y los chollos, ni retirar, ni rechazar, ni pujar,
    ni el once. No mira `no_rotar` ni `no_pujar`. No decide a quien
    vender: solo quien NO puede.

    Un cambio vivo de la mejora o una pareja viva de la rotacion cuyo
    que sale ya estaba en `conservar` antes de encender esto: el
    escritor frena su venta (no traen permiso). El de la mejora sale de
    `no_vender` del cierre, que lo vende si falta para llegar a 0; si
    no, el gestor lo vende por la orden. El de la rotacion (apagada) no
    estaba en `no_vender`: el cierre lo ve como a cualquier suplente.

    El selector de ACCEPT_CLUSTER_BEFORE_EXPIRY
    (`select_emergency_accept_offer`) sigue sin saltar a los
    conservados antes de elegir (el ejecutor rechaza despues, como en
    main): solo pesa en una crisis de solvencia.

EL INTERRUPTOR

    `BORDALAS_CONSERVAR_SE_RESPETA`. Nace APAGADO. Se lee en UN sitio
    (`activo`, al llamarse) y vale encendido con lo mismo que el paso 0,
    el tablon y el panel dan por encendido (`el_paso_0.ENCENDIDO`).
    Apagado: `guardar` devuelve None sin red y sin leer la orden,
    `el_permiso` da `{}` (la llamada al escritor es la de siempre),
    `los_conservados` y `los_que_no_publica_la_liquidez` vacios (la ronda
    y el cierre, la llamada de siempre), `fuera_los_conservados` None,
    `con_los_conservados` y `sin_los_conservados` devuelven el mismo
    objeto que reciben: todo es main byte a byte. Nunca lanza. Al
    importarse no hace nada.

AL ENCENDERLO

    1. En UN commit, sobre el ultimo main: la linea del interruptor a "1"
       en el YAML de produccion y `python scripts/run_validation_gate.py
       --paso-0` en ESE arbol, lo ultimo; el YAML y `config/paso_0.json`
       por nombre (nunca `add -A`, nunca `data/`). La prueba de este
       modulo que mira el YAML (`ENV not in yaml`) pasa a mirar que este
       puesto, en el mismo commit.
    2. OPCIONAL, A MANO, DEL DUEÑO: retirar del mercado las
       publicaciones ya hechas de los conservados que no sean del cierre
       ni de la orden (la lista, `python scripts/conservar_se_respeta.py`,
       apartado 4; el 23/12, Ciss, publicado por la ronda; Isi y Guido no
       lo estan). Si se quedan, el motor viejo las sigue renovando (arriba,
       LA RENOVACION) y su oferta solo la pueden cobrar el cierre (para
       llegar a 0) o la orden: no se venden sin permiso. Lo mismo cada vez
       que el gestor deje en `conservar`, sin `proteger`, a uno que este en
       venta.
    3. Despues, el gestor puede sacar de `proteger` a los que solo deben
       estar en `conservar`. Ojo: la mejora del once (apagada) ya no
       podra cambiar a un conservado (la nota del 12/10 sobre Roberto y
       la del 08/11 sobre Juan Iglesias dejan de valer): para venderlo,
       `vender_si_ficha`. Y el cierre de la jornada los puede vender sin
       aviso SOLO para llegar a 0 al empezar la jornada, y solo si sin
       ellos no se llega y a menos de 40 h del primer partido (LAS DOS
       PASADAS): del banquillo y, si no basta, el de la cartera del once;
       nunca para el colchon de 1 M ni a un titular del once escrito que
       pueda jugar y no sea de la cartera.
    4. La medida: `python scripts/conservar_se_respeta.py` (fecha a
       fecha, con la orden vigente cada dia: lo que habria frenado, las
       ventas de los conservados de entonces y quien las hizo, las
       ofertas y los conservados en venta ahora).
"""

from __future__ import annotations

import os


ENV = "BORDALAS_CONSERVAR_SE_RESPETA"

# Lo que vale como encendido: lo mismo que `el_paso_0.ENCENDIDO`. Escrito
# aqui para no importar nada al leerlo; la prueba mira que sean iguales.
ENCENDIDO = frozenset({"1", "true", "si", "sí", "yes", "on"})

GUARDIA = "CONSERVAR_SE_RESPETA"

# El mismo codigo que `la_orden_en_el_escritor.BLOQUEO_CONSERVADO`: los
# llamadores del escritor ya saben leer un `blocked` y el embudo lo apunta
# como BLOQUEADA.
BLOQUEO = "CONSERVADO_POR_LA_ORDEN_DEL_GESTOR"

# El `status` de la respuesta del escritor cuando frena (el de la orden en
# el escritor).
ESTADO = "BLOQUEADA_POR_LA_ORDEN"

# El motivo de los que la liquidez del motor viejo no publica o no cobra.
MOTIVO_DE_LA_LIQUIDEZ = BLOQUEO

# El parametro de `write_client.accept_offer` y sus dos valores.
PERMISO = "permiso_de_conservar"
EL_CIERRE = "EL_CIERRE"
LA_ORDEN = "LA_ORDEN"
PERMISOS = frozenset({EL_CIERRE, LA_ORDEN})

def _es_permiso(permiso) -> bool:
    """Si `permiso` es uno de los dos (un texto exacto). Lo demas (otro
    texto, un numero, una lista) no da permiso. Nunca lanza."""
    try:
        return isinstance(permiso, str) and permiso in PERMISOS
    except Exception:                               # noqa: BLE001
        return False


# La unica accion que lleva permiso: aceptar la oferta del Computer.
ACEPTAR = "ACEPTAR_OFERTA_DEL_COMPUTER"

MOTIVO = (
    "CONSERVAR_SE_RESPETA: la oferta pide a un jugador que la orden del "
    "gestor manda conservar; sin aviso previo no se vende. Solo lo pueden "
    "vender la orden (vender_si_ficha, viajes) y el cierre de la jornada. "
    "No ha salido nada hacia Biwenger."
)


def activo() -> bool:
    """`BORDALAS_CONSERVAR_SE_RESPETA`, leido al llamarse. Encendido con lo
    que el paso 0 da por encendido (`ENCENDIDO`); cualquier otra cosa,
    apagado. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


def _pid(valor):
    """Un id como entero; None si no lo es (ni un bool, ni un texto que no
    es un numero, ni cero o negativo)."""
    try:
        if valor is None or isinstance(valor, bool):
            return None
        pid = int(valor)
        return pid if pid > 0 else None
    except (TypeError, ValueError, OverflowError):
        return None


def _ids(xs) -> set:
    """Los ids de `xs` (uno a uno: el que no es un id se salta). Nunca
    lanza."""
    salida = set()
    try:
        for x in (xs or ()):
            p = _pid(x)
            if p is not None:
                salida.add(p)
    except Exception:                               # noqa: BLE001
        pass
    return salida


def _de_la_orden(ruta=None, ahora=None) -> frozenset:
    """`la_orden_del_gestor.conservados()` (`conservar`, `proteger` y
    `fichar` de la orden viva y valida), como ids. Vacio si la orden esta
    apagada, caducada, no vale o no se lee. Sin mirar el interruptor."""
    try:
        from src.actions.la_orden_del_gestor import conservados

        return frozenset(_ids(conservados(ruta, ahora)))
    except Exception:                               # noqa: BLE001
        return frozenset()


def los_conservados(ruta=None, ahora=None) -> frozenset:
    """Los conservados de la orden con el interruptor; vacio apagado (sin
    leer la orden). Lo usan la ronda (`_no_se_vende`) y el cierre
    (`_los_conservados`). Nunca lanza."""
    if not activo():
        return frozenset()
    return _de_la_orden(ruta, ahora)


# ============================================================
# 1. LA LIQUIDEZ DEL MOTOR VIEJO
# ============================================================

def los_que_no_publica_la_liquidez(ids_conservados=None, leer: bool = True) -> frozenset:
    """
    Para `decision_orchestrator.los_que_se_pueden_publicar`: los que la
    liquidez del motor viejo tampoco publica. Apagado, vacio (sin leer la
    orden). Encendido: `ids_conservados` si se pasa (las pruebas); si no,
    los conservados de la orden si `leer` (produccion: el llamador no paso
    sus protegidos), y vacio si no. Nunca lanza.
    """
    try:
        if not activo():
            return frozenset()
        if ids_conservados is not None:
            return frozenset(_ids(ids_conservados))
        return _de_la_orden() if leer else frozenset()
    except Exception:                               # noqa: BLE001
        return frozenset()


def fuera_los_conservados(items, ids_conservados=None) -> dict | None:
    """
    Para la cobranza del plan del motor viejo (`offers_to_collect`):
    `{"quedan", "fuera"}` con `items` (con `player_id`) sin los
    conservados, en el mismo orden; los quitados con su nombre y
    CONSERVADO_POR_LA_ORDEN_DEL_GESTOR. None apagado (nada cambia, sin
    leer la orden). Nunca lanza: si algo falla o `items` no es una lista
    de cosas, todo queda.
    """
    try:
        if not activo():
            return None
        vetados = (_ids(ids_conservados) if ids_conservados is not None
                   else set(_de_la_orden()))
        if isinstance(items, (str, bytes, bytearray, dict)):
            return {"quedan": items, "fuera": []}
        lista = list(items or [])
        if not vetados:
            return {"quedan": lista, "fuera": []}
        quedan, fuera = [], []
        for item in lista:
            pid = _pid(item.get("player_id")) if isinstance(item, dict) else None
            if pid is not None and pid in vetados:
                fuera.append({
                    "player_id": pid,
                    "name": item.get("name") or item.get("player_name"),
                    "motivo": MOTIVO_DE_LA_LIQUIDEZ,
                })
            else:
                quedan.append(item)
        return {"quedan": quedan, "fuera": fuera}
    except Exception:                               # noqa: BLE001
        return {"quedan": items, "fuera": []}


# ============================================================
# 2. EL ESCRITOR
# ============================================================

def _acepta_el_permiso(metodo) -> bool:
    """Si `metodo` (el `accept_offer` de un escritor) declara el permiso
    POR SU NOMBRE. Un `**kwargs` no cuenta: el permiso solo sirve al
    escritor de verdad (su guarda), y los escritores de mentira de las
    pruebas que apuntan lo que reciben siguen viendo la llamada de
    siempre."""
    try:
        import inspect

        return PERMISO in inspect.signature(metodo).parameters
    except Exception:                               # noqa: BLE001
        return False


def el_permiso(accion, metodo, de_la_orden: bool = False) -> dict:
    """
    Para `la_orden_del_gestor.ejecutar`, el UNICO sitio que da permiso:
    `{PERMISO: EL_CIERRE}` si la accion es del cierre de la jornada
    (`cierre: True`), `{PERMISO: LA_ORDEN}` si la escribe la orden
    (`de_la_orden`); solo para ACEPTAR_OFERTA_DEL_COMPUTER, solo
    encendido y solo si `metodo` declara el parametro (el escritor de
    verdad). Si no, `{}`: la llamada de siempre. Nunca lanza.
    """
    try:
        if not activo() or not isinstance(accion, dict) or accion.get("accion") != ACEPTAR:
            return {}
        if accion.get("cierre") is True:
            # El cierre, solo para llegar a 0 (`para_el_0`, que el cierre
            # pone en la venta de un conservado): nunca para el colchon.
            if accion.get("para_el_0") is not True:
                return {}
            permiso = EL_CIERRE
        elif de_la_orden is True:
            permiso = LA_ORDEN
        else:
            return {}
        return {PERMISO: permiso} if _acepta_el_permiso(metodo) else {}
    except Exception:                               # noqa: BLE001
        return {}


def lo_que_frena(oferta, conservados, permiso=None) -> dict | None:
    """
    Lo que frena de `oferta` (la de `la_orden_en_el_escritor.la_oferta`:
    `{"pedidos", "de_un_manager"}`). Pura. Con un permiso valido, nada.
    Sin el, los conservados que pide la oferta, venga de quien venga.
    `{"blocked", "de_la_orden"}` o None.
    """
    if _es_permiso(permiso) or not isinstance(oferta, dict):
        return None
    try:
        pedidos = _ids(oferta.get("pedidos"))
    except Exception:                               # noqa: BLE001
        pedidos = set()
    cons = pedidos & _ids(conservados)
    if not cons:
        return None
    return {"blocked": BLOQUEO, "de_la_orden": sorted(cons)}


def guardar(escritor, offer_id, permiso=None, lectura=None) -> dict | None:
    """
    Para `write_client.accept_offer`, con `execute=True`, antes del
    ensayo. `lectura`: la de `la_orden_en_el_escritor.una_lectura`, la
    MISMA que usa la guarda de la orden en el escritor: un solo GET de
    `/market` por aceptacion (si la otra ya leyo, aqui no se lee). None,
    el GET propio (`_el_mercado`).

        None                    apagado (sin red ni leer la orden), con
                                permiso (sin red), sin conservados en la
                                orden (sin red) o la oferta no pide a
                                ninguno.
        {"sin_ver": motivo}     no se pudo ver la oferta: se escribe como
                                siempre y la respuesta lo lleva.
        {"status", "reason", "guardia", "blocked", "de_la_orden",
         "pedidos", "de_un_manager"}
                                frenada: el escritor no envia nada.

    Nunca lanza: si algo falla, None (lo de siempre).
    """
    try:
        if not activo() or _es_permiso(permiso):
            return None
        conservados = _de_la_orden()
        if not conservados:
            return None
        from src.analysis.la_orden_en_el_escritor import (
            NO_ESTA, SIN_JUGADORES, _el_mercado, la_oferta,
        )

        mercado, sin_ver = lectura() if callable(lectura) else _el_mercado(escritor)
        if sin_ver:
            return {"sin_ver": sin_ver}
        oferta = la_oferta(mercado, offer_id)
        if oferta is None:
            return {"sin_ver": NO_ESTA}
        if not oferta.get("pedidos"):
            return {"sin_ver": SIN_JUGADORES}
        frena = lo_que_frena(oferta, conservados)
        if not frena:
            return None
        return {
            "status": ESTADO,
            "reason": MOTIVO,
            "guardia": GUARDIA,
            **frena,
            "pedidos": sorted(_ids(oferta.get("pedidos"))),
            "de_un_manager": bool(oferta.get("de_un_manager")),
        }
    except Exception:                               # noqa: BLE001
        return None


# ============================================================
# 3. LOS DEMAS ESCRITORES
# ============================================================

def con_los_conservados(ids, ruta=None, ahora=None, conservados=None):
    """
    `ids` (un conjunto de ids: los `protegidos` de la mejora, los
    `no_rotar` de la rotacion) mas los conservados de la
    orden (o `conservados`, si se pasan: las guardias), como `set`.
    Apagado, o sin conservados, `ids` tal cual (el MISMO objeto, sin leer
    la orden apagado). Nunca lanza.
    """
    try:
        if not activo():
            return ids
        extra = (_ids(conservados) if conservados is not None
                 else _de_la_orden(ruta, ahora))
        if not extra:
            return ids
        return set(ids or ()) | set(extra)
    except Exception:                               # noqa: BLE001
        return ids


def sin_los_conservados(libro, ruta=None, ahora=None):
    """
    `libro` (`{"player_id": lo pagado}`, el de los chollos) sin los
    conservados, para lo que ve la reventa. Apagado, o sin conservados en
    el libro, `libro` tal cual (el MISMO objeto). Nunca lanza.
    """
    try:
        if not activo() or not isinstance(libro, dict):
            return libro
        extra = _de_la_orden(ruta, ahora)
        if not extra:
            return libro
        quedan = {k: v for k, v in libro.items() if _pid(k) not in extra}
        return libro if len(quedan) == len(libro) else quedan
    except Exception:                               # noqa: BLE001
        return libro
