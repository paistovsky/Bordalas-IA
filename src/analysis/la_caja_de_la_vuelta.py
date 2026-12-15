"""
LA CAJA DE LA VUELTA: un libro de caja entre procesos (05/12/2026, hito 6
de la revision de arquitectura del 04/12). EN SOMBRA: solo apunta.

POR QUE EXISTE

    Cada paso de la vuelta horaria es un proceso `python -m` aparte (V10, la
    mejora del once, el cierre, el parte, la rotacion) y cada uno cuenta la
    caja a su manera. Son ocho maneras (mapa 1 de la revision):

        el cierre     saldo - pujas al 100 % + lo cobrado (el_cierre:457)
        la mejora     + ventas pendientes, inventario al 95 %, pujas de la
                      ronda y los chollos al 7 %, deuda de 1 M a 64 h
                      (la_mejora_del_once:1972, 2175)
        la ronda      + 92 % del valor de la cartera (la_ronda:654)
        la rotacion   + 95 % de las salidas que cobran antes (la_rotacion:221)
        los chollos   solo la caja a menos de 72 h (los_chollos:61)
        la orden      + el credito de sus ventas (la_orden:790)
        motor viejo   15/40/60 % y MAX_SAFE_DEBT (speculation_engine:42-50)
        la cesta      min(presupuesto, 3 x saldo)

    Medido en los logs de la vuelta: el 02/12 a las 13:00 la mejora decia
    -7.632.151 y el cierre 5.398.249; a las 18:00 la mejora +1.445.626 y la
    rotacion -8.021.651. Hasta 13,0 M de diferencia en la misma vuelta, sobre
    el mismo saldo.

QUE ES

    Un libro por vuelta en `data/trading/la_caja_de_la_vuelta.json`. Con
    `BORDALAS_LA_CAJA_DE_LA_VUELTA` lo abre `autopilot.run_cycle` ANTES de
    su primera escritura (la puja del motor viejo, la respuesta de la parte
    competitiva), con la foto de antes de escribir; asi esas escrituras
    pasan por el embudo con la caja de ESTA vuelta y su sombra se mide.
    V10 lo vuelve a abrir tras `run_cycle`: si ya estaba abierto y tiene
    apuntes, se queda la foto PRIMERA con ellos (la de despues ya trae lo
    cobrado, y contarlo otra vez daria una caja mayor que la real); sin
    apuntes, o si no se pudo abrir antes, se queda la foto de despues.
    Una re-ejecucion del workflow es otra vuelta (`vuelta_de_ahora`).
    Lleva:

        la foto     saldo, pujas vivas, cobros seguros (HOY SIN FUENTE:
                    siempre []) y probables
        los plazos  el primer partido de cada ronda que viene
        los apuntes cada paso puede añadir su RESERVA (antes de escribir)
                    o su RESULTADO (despues); el embudo del escritor
                    (`src/biwenger/el_embudo.py`) lo hace solo

    Y una sola cifra:

        caja_peor(d) = saldo
                       - pujas vivas (contando que se ganan todas)
                       - reservas de esta vuelta
                       + cobros seguros antes de d

    Por jugador: una puja de esta vuelta por uno que ya tenia puja viva la
    SUSTITUYE (Biwenger deja una por jugador); una reserva sin resultado
    (el proceso cayo a mitad) cuenta por la mayor de las dos; una fallida no
    cuenta. Una cancelacion con exito quita la puja. Una oferta aceptada con
    exito es cobro seguro desde ese momento (el dinero entra al aceptar).

LOS PLAZOS

    El primer partido de cada RONDA de Biwenger. Las rondas salen del
    calendario (`matchday_calendar_engine`: las jornadas, sus partidos y sus
    horas) con la misma regla que `la_proxima_jornada` y
    `el_calendario_de_puntos`: la ventana principal de una jornada son los
    partidos a 3 dias o menos de la mediana; lo de fuera (adelantados y
    aplazados) son rondas propias.

    PERO un partido suelto de una jornada YA EMPEZADA no es plazo (E56,
    22/10: la parte 3 de la J6 conto con el once y la caja de la parte 2;
    Pollo17, en rojo al saque, cobro igual). n = 1, asi que no se olvida: se
    marca (`suelto_sin_plazo`) y el embudo apunta la caja que habria en el
    para medirlo. Hoy es el Rayo-Athletic de la J8 (mie 09/12): no es plazo.
    El adelantado que abre su jornada si lo es (la J23 del 02/12), y una
    parte de varios partidos tambien (la J6 del 15/09: Luismi la perdio en
    rojo).

EN SOMBRA

    Nada de aqui decide ni frena. El embudo apunta si una puja dejaria la
    caja_peor del proximo plazo por debajo de `KAPPA` (1 M, el colchon de
    la pizarra) — lo que bloquearia — y la deja pasar.

LO QUE NO HACE

    No sabe cuando se resuelve cada puja: las cuenta todas como ganadas
    antes del plazo (el peor caso, como el cierre). No pone probabilidad a
    los cobros probables (las ofertas vivas del Computer): se guardan con
    `prob: None` hasta que se midan.

    Los COBROS SEGUROS no tienen fuente todavia: `la_foto` los acepta,
    pero V10 y `run_cycle` abren la caja sin ellos, asi que en produccion
    la foto lleva `cobros_seguros: []` y el termino "+ cobros seguros
    antes de d" vale 0. Lo cobrado en la vuelta (una oferta aceptada por el
    embudo) si cuenta, como RESULTADO.

DISCO

    Las funciones puras no tocan nada. `abrir`, `apuntar` y `leer` si: el
    fichero se escribe entero en un temporal y se renombra (`os.replace`)
    con un cerrojo (`fcntl.flock`; `msvcrt` en Windows) que tambien guarda el
    libro de las escrituras. Todas aceptan `ruta`, y ninguna lanza: perder un
    apunte no puede tumbar una vuelta.
"""

from __future__ import annotations

import json
import os

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path


ENV = "BORDALAS_LA_CAJA_DE_LA_VUELTA"

VERSION = 1

DIRECTORIO = Path("data") / "trading"

# La caja de la vuelta en curso (se pisa en cada vuelta).
RUTA = DIRECTORIO / "la_caja_de_la_vuelta.json"

# Una linea por vuelta cerrada: la caja de la vuelta anterior, entera,
# cuando la siguiente abre la suya.
LIBRO = DIRECTORIO / "libro_de_la_caja.jsonl"

# Una linea por escritura (la escribe el embudo).
ESCRITURAS = DIRECTORIO / "escrituras.jsonl"

# El colchon de la pizarra: 1 M al primer partido de cada ronda.
KAPPA = 1_000_000

# Un partido suelto: una ronda de UN partido de una jornada ya empezada
# (E56, n = 1). Dos aplazados juntos no se han visto: cuentan como plazo.
PARTIDOS_DE_UN_SUELTO = 1

# Las rondas que se guardan en la caja: las que vienen (y la que se juega).
RONDAS_QUE_SE_GUARDAN = 8

# Un estado mas viejo que esto es de otra vuelta (el mismo que
# `la_mejora_del_once.VUELTA_VIEJA_MINUTOS`).
VUELTA_VIEJA_MINUTOS = 45

# Lo que se mira del libro de las escrituras al abrir: las ultimas.
ESCRITURAS_QUE_SE_MIRAN = 200

RESERVA = "RESERVA"
RESULTADO = "RESULTADO"

_SIN_PASAR = object()


def activa() -> bool:
    """Si V10 abre la caja. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def vuelta_de_ahora() -> str | None:
    """El `GITHUB_RUN_ID` de esta vuelta (todos los pasos lo comparten).
    None fuera de Actions.

    Una RE-EJECUCION del workflow (`GITHUB_RUN_ATTEMPT` 2 o mas) es otra
    vuelta, `<run_id>.<intento>`: trae el mismo `GITHUB_RUN_ID` y la cache
    de ese run (la clave es `bordalas-state-<run_id>`), con la caja del
    primer intento dentro. Si contara como la misma, se quedaria la foto de
    hace horas. El primer intento es el `GITHUB_RUN_ID` a secas. Nunca
    lanza."""
    try:
        valor = str(os.environ.get("GITHUB_RUN_ID") or "").strip()
        if not valor:
            return None
        intento = str(os.environ.get("GITHUB_RUN_ATTEMPT") or "").strip()
        if intento and intento != "1":
            return f"{valor}.{intento}"
        return valor
    except Exception:                               # noqa: BLE001
        return None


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


def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _lista(x) -> list:
    return x if isinstance(x, list) else []


def _hora(valor) -> datetime | None:
    """ISO (o datetime) a datetime con zona. Sin zona, UTC."""
    if valor is None:
        return None
    try:
        t = valor if isinstance(valor, datetime) else datetime.fromisoformat(
            str(valor).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return t


def _ahora(ahora=None) -> datetime:
    return _hora(ahora) or datetime.now(timezone.utc)


def _iso(t) -> str | None:
    t = _hora(t)
    return t.isoformat() if t else None


def _clave(pid) -> str | None:
    """Las claves de jugador, siempre texto (el JSON no tiene otras)."""
    n = _int(pid)
    return str(n) if n is not None else None


# ============================================================
# 1. LOS PLAZOS (puro)
# ============================================================

def _partidos(calendario) -> list:
    """Los partidos del calendario: `matches`, o los de cada `matchdays`."""
    d = _dict(calendario)
    partidos = [m for m in _lista(d.get("matches")) if isinstance(m, dict)]
    if not partidos:
        for j in _lista(d.get("matchdays")):
            for m in _lista(_dict(j).get("matches")):
                if isinstance(m, dict):
                    partidos.append({"matchday": _dict(j).get("matchday"), **m})
    return partidos


def las_rondas(calendario) -> list:
    """
    Las rondas a la Biwenger, por su primer partido:

        [{jornada, inicio, fin, partidos, clase, es_plazo, suelto_sin_plazo}]

    `clase`: PRINCIPAL (la ventana de su jornada), ADELANTADA o APLAZADA.
    Las jornadas y sus horas las da `matchday_calendar_engine`
    (`build_matchdays`, `parse_datetime`); la ventana es la de
    `la_proxima_jornada.VENTANA` (3 dias de la mediana). `es_plazo`: la
    primera ronda de su jornada siempre; las siguientes, salvo un partido
    suelto (E56). Horas en ISO. [] si no se entiende. Pura.
    """
    try:
        from src.analysis.la_proxima_jornada import VENTANA
        from src.analysis.matchday_calendar_engine import build_matchdays, parse_datetime

        validos = []
        for m in _partidos(calendario):
            if _int(m.get("matchday")) is None or parse_datetime(m.get("kickoff")) is None:
                continue
            validos.append({**m, "matchday": _int(m.get("matchday"))})

        rondas = []
        for jornada in build_matchdays(validos):
            horas = sorted(parse_datetime(p.get("kickoff")) for p in jornada.get("matches") or [])
            if not horas:
                continue
            mediana = horas[(len(horas) - 1) // 2]
            grupos = [("PRINCIPAL", [h for h in horas if abs(h - mediana) <= VENTANA])]
            for clase, lado in (("ADELANTADA", [h for h in horas if h < mediana - VENTANA]),
                                ("APLAZADA", [h for h in horas if h > mediana + VENTANA])):
                grupo: list = []
                for h in lado:
                    if grupo and h - grupo[0] > VENTANA:
                        grupos.append((clase, grupo))
                        grupo = []
                    grupo.append(h)
                if grupo:
                    grupos.append((clase, grupo))
            suyas = sorted(((c, g) for c, g in grupos if g), key=lambda x: x[1][0])
            for orden, (clase, grupo) in enumerate(suyas):
                suelto = orden > 0 and len(grupo) <= PARTIDOS_DE_UN_SUELTO
                rondas.append({
                    "jornada": jornada.get("matchday"),
                    "inicio": grupo[0].isoformat(),
                    "fin": grupo[-1].isoformat(),
                    "partidos": len(grupo),
                    "clase": clase,
                    "es_plazo": not suelto,
                    "suelto_sin_plazo": suelto,
                })
        rondas.sort(key=lambda r: (_hora(r["inicio"]), r["jornada"]))
        return rondas
    except Exception:                               # noqa: BLE001
        return []


def las_que_vienen(rondas, ahora=None, n=RONDAS_QUE_SE_GUARDAN) -> list:
    """Las `n` rondas que no han acabado (la que se juega y las que vienen).
    Pura."""
    try:
        ahora = _ahora(ahora)
        vivas = [r for r in _lista(rondas)
                 if isinstance(r, dict) and _hora(r.get("fin")) and _hora(r.get("fin")) >= ahora]
        return vivas[:n]
    except Exception:                               # noqa: BLE001
        return []


def el_proximo_plazo(plazos, ahora=None) -> dict | None:
    """La primera ronda con `es_plazo` que aun no ha empezado. Pura."""
    try:
        ahora = _ahora(ahora)
        for r in _lista(plazos):
            if isinstance(r, dict) and r.get("es_plazo") and _hora(r.get("inicio")) \
                    and _hora(r.get("inicio")) > ahora:
                return r
        return None
    except Exception:                               # noqa: BLE001
        return None


def los_sueltos_antes(plazos, ahora=None, hasta=None) -> list:
    """Los partidos sueltos (sin plazo) que empiezan entre `ahora` y `hasta`
    (el proximo plazo): los que se marcan para medir E56. Pura."""
    try:
        ahora = _ahora(ahora)
        hasta = _hora(hasta)
        salida = []
        for r in _lista(plazos):
            inicio = _hora(_dict(r).get("inicio"))
            if not r.get("suelto_sin_plazo") or inicio is None or inicio <= ahora:
                continue
            if hasta is not None and inicio >= hasta:
                continue
            salida.append(r)
        return salida
    except Exception:                               # noqa: BLE001
        return []


# ============================================================
# 2. LA FOTO (pura)
# ============================================================

def la_foto(snapshot, yo=None, *, cobros_seguros=None) -> dict | None:
    """
    La foto de la cuenta para la caja, desde la foto de Biwenger de la
    vuelta (la que lee `la_orden_del_gestor.leer_la_foto`):

        saldo            market.status.balance
        maximo_de_puja   market.status.maximumBid
        pujas_vivas      {jugador: {offer_id, amount}} nuestras, en espera
        cobros_seguros   [{importe, cuando, que}]: los que se pasen (el
                         dinero de una oferta aceptada entra al aceptar: ya
                         esta en el saldo)
        cobros_probables [{player_id, offer_id, importe, hasta, prob}]: las
                         ofertas vivas del Computer por los nuestros, sin
                         probabilidad medida

    `yo` es nuestro usuario; sin pasarlo, el de `league.user` de la foto.
    None si no hay saldo o no se sabe quien somos. Pura.
    """
    try:
        from src.actions.la_orden_del_gestor import _pid, leer_la_foto

        s = _dict(snapshot)
        if yo is None:
            yo = _pid(_dict(s.get("league")).get("user"))
        if yo is None:
            return None
        leida = leer_la_foto(s, yo)
        if leida.get("saldo") is None:
            return None
        pujas = {}
        for pid, fila in _dict(leida.get("nuestras_pujas")).items():
            clave = _clave(pid)
            if clave is not None:
                pujas[clave] = {"offer_id": _int(_dict(fila).get("offer_id")),
                                "amount": _int(_dict(fila).get("amount"), 0) or 0}
        probables = []
        for pid, fila in sorted(_dict(leida.get("ofertas_del_computer")).items(),
                                key=lambda x: str(x[0])):
            probables.append({"player_id": _int(pid),
                              "offer_id": _int(_dict(fila).get("offer_id")),
                              "importe": _int(_dict(fila).get("amount"), 0) or 0,
                              "hasta": None, "prob": None})
        seguros = []
        for c in _lista(cobros_seguros):
            importe = _int(_dict(c).get("importe"))
            if importe:
                seguros.append({"importe": importe, "cuando": _iso(_dict(c).get("cuando")),
                                "que": _dict(c).get("que")})
        return {
            "saldo": _int(leida.get("saldo")),
            "maximo_de_puja": _int(leida.get("maximo_de_puja")),
            "pujas_vivas": pujas,
            "cobros_seguros": seguros,
            "cobros_probables": probables,
        }
    except Exception:                               # noqa: BLE001
        return None


def nueva_caja(foto, plazos, *, vuelta=None, ahora=None, de_donde=None) -> dict:
    """La caja de una vuelta recien abierta, sin apuntes. Pura."""
    return {
        "version": VERSION,
        "vuelta": vuelta,
        "abierta_en": _ahora(ahora).isoformat(),
        "kappa": KAPPA,
        "foto": foto,
        "de_donde": de_donde,
        "plazos": las_que_vienen(plazos, ahora),
        "apuntes": [],
        "antes_de_abrir": [],
    }


# ============================================================
# 3. LA CUENTA (pura)
# ============================================================

def _estados(apuntes) -> dict:
    """{id de reserva: True/False} segun su resultado; sin resultado, no
    esta (pendiente)."""
    estados = {}
    for a in apuntes:
        if a.get("tipo") == RESULTADO and a.get("reserva"):
            estados[str(a["reserva"])] = bool(a.get("exito"))
    return estados


def jugador_de_la_oferta(caja, offer_id, donde) -> str | None:
    """El jugador de una oferta de la foto (`pujas_vivas` o
    `cobros_probables`)."""
    if offer_id is None:
        return None
    foto = _dict(_dict(caja).get("foto"))
    if donde == "pujas":
        for pid, fila in _dict(foto.get("pujas_vivas")).items():
            if _int(_dict(fila).get("offer_id")) == offer_id:
                return str(pid)
    else:
        for fila in _lista(foto.get("cobros_probables")):
            if _int(_dict(fila).get("offer_id")) == offer_id:
                return _clave(_dict(fila).get("player_id"))
    return None


def el_desglose(caja, d=None) -> dict | None:
    """
    La cuenta de `caja_peor(d)` por partes:

        saldo, pujas (por jugador, ya con lo de esta vuelta), reservas sin
        jugador, cobrado en la vuelta, cobros seguros antes de `d`, y la
        caja_peor. None si la caja no tiene foto con saldo. Pura.
    """
    try:
        caja = _dict(caja)
        foto = _dict(caja.get("foto"))
        saldo = _int(foto.get("saldo"))
        if saldo is None:
            return None
        # {jugador: (importe, offer_id)}: la de la foto lleva su oferta; la
        # que puso esta vuelta, None (no se sabe su id).
        pujas = {str(k): (_int(_dict(v).get("amount"), 0) or 0, _int(_dict(v).get("offer_id")))
                 for k, v in _dict(foto.get("pujas_vivas")).items()}
        # Las reservas sin resultado (el proceso cayo, o aun escribe): el
        # peor caso, la mayor por jugador, y no las quita una cancelacion.
        pendientes_por_jugador: dict = {}
        apuntes = [a for a in _lista(caja.get("apuntes")) if isinstance(a, dict)]
        estados = _estados(apuntes)
        sin_jugador = 0
        cobrado = 0
        pendientes = 0
        for a in apuntes:
            tipo, metodo = a.get("tipo"), a.get("metodo")
            importe = _int(a.get("importe"), 0) or 0
            jugador = _clave(a.get("jugador"))
            if tipo == RESERVA:
                estado = estados.get(str(a.get("id")))
                if estado is False:
                    continue
                if estado is None:
                    pendientes += 1
                if jugador is None:
                    sin_jugador += importe
                elif estado:
                    pujas[jugador] = (importe, None)
                else:
                    pendientes_por_jugador[jugador] = max(
                        pendientes_por_jugador.get(jugador, 0), importe)
            elif tipo == RESULTADO and a.get("exito"):
                if metodo == "cancel_bid":
                    # Se quita la puja de ESA oferta (la de la foto). La
                    # orden puja la nueva y despues retira la vieja: la
                    # nueva se queda.
                    oferta = _int(a.get("offer_id"))
                    for quien, (_, suya) in list(pujas.items()):
                        if suya is not None and (suya == oferta or (
                                oferta is None and quien == jugador)):
                            pujas.pop(quien, None)
                elif metodo == "accept_offer":
                    cobrado += importe
        for quien, importe in pendientes_por_jugador.items():
            pujas[quien] = (max(pujas.get(quien, (0, None))[0], importe),
                            pujas.get(quien, (0, None))[1])
        pujas = {quien: importe for quien, (importe, _) in pujas.items()}
        seguros = 0
        hasta = _hora(d)
        for c in _lista(foto.get("cobros_seguros")):
            cuando = _hora(_dict(c).get("cuando"))
            if cuando is None or (hasta is not None and cuando <= hasta):
                seguros += _int(_dict(c).get("importe"), 0) or 0
        pujado = sum(pujas.values())
        return {
            "saldo": saldo,
            "pujas": pujado,
            "por_jugador": dict(sorted(pujas.items())),
            "reservas_sin_jugador": sin_jugador,
            "reservas_pendientes": pendientes,
            "cobrado_en_la_vuelta": cobrado,
            "cobros_seguros": seguros,
            "caja_peor": saldo - pujado - sin_jugador + cobrado + seguros,
        }
    except Exception:                               # noqa: BLE001
        return None


def caja_peor(caja, d=None) -> int | None:
    """saldo - pujas vivas (todas ganadas) - reservas de esta vuelta +
    cobros seguros antes de `d`. None sin foto. Pura."""
    desglose = el_desglose(caja, d)
    return desglose["caja_peor"] if desglose else None


def con_apunte(caja, apunte) -> dict:
    """La caja con un apunte mas al final (numerado). Pura: no toca la de
    entrada."""
    caja = dict(_dict(caja))
    apuntes = list(_lista(caja.get("apuntes")))
    apuntes.append({**_dict(apunte), "n": len(apuntes) + 1})
    caja["apuntes"] = apuntes
    return caja


def lo_que_bloquearia(caja, jugador, importe, ahora=None) -> dict:
    """
    La sombra de una puja: la caja_peor del proximo plazo antes y despues
    de reservar `importe` por `jugador` (si ya tenia puja, la sustituye), y
    si quedaria por debajo de `KAPPA` — lo que bloquearia cuando se
    encienda —. Sin plazo conocido, se mira ahora (sin cobros futuros).
    Los sueltos (E56) que caen antes del plazo se marcan con la caja que
    habria en ellos. Pura, nunca lanza.
    """
    salida = {"plazo": None, "jornada": None, "caja_peor": None, "despues": None,
              "kappa": KAPPA, "bloquearia": None, "motivo": None, "sueltos": []}
    try:
        ahora = _ahora(ahora)
        plazos = _dict(caja).get("plazos")
        plazo = el_proximo_plazo(plazos, ahora)
        d = plazo.get("inicio") if plazo else None
        if plazo:
            salida["plazo"], salida["jornada"] = d, plazo.get("jornada")
        else:
            salida["motivo"] = "SIN_PLAZO_CONOCIDO"
        antes = caja_peor(caja, d)
        if antes is None:
            salida["motivo"] = "SIN_FOTO"
            return salida
        con = con_apunte(caja, {"tipo": RESERVA, "id": "__sombra__", "metodo": "place_bid",
                                "jugador": _clave(jugador), "importe": _int(importe, 0) or 0})
        despues = caja_peor(con, d)
        salida.update(caja_peor=antes, despues=despues, bloquearia=despues < KAPPA)
        for r in los_sueltos_antes(plazos, ahora, d):
            salida["sueltos"].append({"jornada": r.get("jornada"), "inicio": r.get("inicio"),
                                      "caja_peor": caja_peor(con, r.get("inicio"))})
        return salida
    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"ERROR: {type(error).__name__}"
        return salida


def es_de_esta_vuelta(caja, vuelta=_SIN_PASAR, ahora=None) -> bool:
    """
    Si la caja es de ESTA vuelta: con `GITHUB_RUN_ID` en los dos, el mismo;
    si no, abierta hace `VUELTA_VIEJA_MINUTOS` o menos. Una caja de otra
    vuelta (V10 cayo antes de abrir la suya) no se usa. Pura.
    """
    try:
        caja = _dict(caja)
        if not caja.get("foto"):
            return False
        vuelta = vuelta_de_ahora() if vuelta is _SIN_PASAR else vuelta
        suya = caja.get("vuelta")
        if vuelta and suya:
            return str(vuelta) == str(suya)
        abierta = _hora(caja.get("abierta_en"))
        if abierta is None:
            return False
        ahora = _ahora(ahora)
        return ahora - timedelta(minutes=VUELTA_VIEJA_MINUTOS) <= abierta <= ahora + timedelta(minutes=5)
    except Exception:                               # noqa: BLE001
        return False


def el_resumen(caja, ahora=None) -> dict:
    """Lo que se guarda de una caja al cerrarla (y lo que imprime V10).
    Pura."""
    try:
        caja = _dict(caja)
        ahora = _ahora(ahora)
        plazo = el_proximo_plazo(caja.get("plazos"), _hora(caja.get("abierta_en")) or ahora)
        d = plazo.get("inicio") if plazo else None
        foto = _dict(caja.get("foto"))
        apuntes = _lista(caja.get("apuntes"))
        estados = _estados(apuntes)
        return {
            "vuelta": caja.get("vuelta"),
            "abierta_en": caja.get("abierta_en"),
            "saldo": _int(foto.get("saldo")),
            "pujas_de_la_foto": sum(_int(_dict(v).get("amount"), 0) or 0
                                    for v in _dict(foto.get("pujas_vivas")).values()),
            "plazo": d,
            "jornada": plazo.get("jornada") if plazo else None,
            "caja_peor": caja_peor(caja, d),
            "desglose": el_desglose(caja, d),
            "apuntes": len(apuntes),
            "reservas_sin_resultado": sum(
                1 for a in apuntes if isinstance(a, dict) and a.get("tipo") == RESERVA
                and str(a.get("id")) not in estados),
        }
    except Exception as error:                      # noqa: BLE001
        return {"error": f"{type(error).__name__}"}


def _saldo_y_pujas(foto) -> dict:
    """{saldo, pujas} de una foto: lo que se apunta de una reapertura.
    Pura, nunca lanza."""
    try:
        foto = _dict(foto)
        return {"saldo": _int(foto.get("saldo")),
                "pujas": sum(_int(_dict(v).get("amount"), 0) or 0
                             for v in _dict(foto.get("pujas_vivas")).values())}
    except Exception:                               # noqa: BLE001
        return {"saldo": None, "pujas": None}


def lo_que_se_archiva(caja) -> dict:
    """
    La caja que va al libro al cerrarse, sin lo que se puede rehacer: sin
    los plazos (salen del calendario), sin `antes_de_abrir` (estan en el
    libro de las escrituras) y sin los cobros probables (solo informan).
    Asi una vuelta sin escrituras ocupa medio KB y no 3-5 KB: 24 al dia. Con
    esto `caja_peor` y `cuadrar_con_la_bitacora` dan lo mismo. Pura.
    """
    caja = _dict(caja)
    foto = _dict(caja.get("foto"))
    return {
        "vuelta": caja.get("vuelta"),
        "abierta_en": caja.get("abierta_en"),
        "de_donde": caja.get("de_donde"),
        "foto": {k: foto.get(k) for k in ("saldo", "maximo_de_puja", "pujas_vivas",
                                          "cobros_seguros")},
        "apuntes": _lista(caja.get("apuntes")),
        "reaperturas": _lista(caja.get("reaperturas")),
    }


def caja_de_la_bitacora(fila) -> int | None:
    """La caja de una fila de `bitacora_del_saldo.jsonl`: saldo - lo
    comprometido en pujas. La misma cuenta que `caja_peor` sin apuntes ni
    cobros. Pura."""
    fila = _dict(fila)
    saldo = _int(fila.get("balance"))
    if saldo is None:
        return None
    return saldo - (_int(fila.get("committed"), 0) or 0)


def cuadrar_con_la_bitacora(caja, filas) -> dict:
    """
    La caja de la foto (sin apuntes) contra la fila de la bitacora del
    saldo mas cercana a su apertura (a 30 min o menos). Pura.

        {cuadra, diferencia, caja, bitacora, fila_at}
    """
    salida = {"cuadra": None, "diferencia": None, "caja": None, "bitacora": None,
              "fila_at": None}
    try:
        caja = _dict(caja)
        abierta = _hora(caja.get("abierta_en"))
        sin_apuntes = {**caja, "apuntes": []}
        salida["caja"] = caja_peor(sin_apuntes, None)
        if abierta is None or salida["caja"] is None:
            return salida
        mejor, distancia = None, None
        for fila in _lista(filas):
            cuando = _hora(_dict(fila).get("at"))
            if cuando is None:
                continue
            lejos = abs((cuando - abierta).total_seconds())
            if lejos <= 1800 and (distancia is None or lejos < distancia):
                mejor, distancia = fila, lejos
        if mejor is None:
            return salida
        salida["bitacora"] = caja_de_la_bitacora(mejor)
        salida["fila_at"] = mejor.get("at")
        if salida["bitacora"] is not None:
            salida["diferencia"] = salida["caja"] - salida["bitacora"]
            salida["cuadra"] = salida["diferencia"] == 0
        return salida
    except Exception:                               # noqa: BLE001
        return salida


# ============================================================
# 4. EL DISCO
# ============================================================

@contextmanager
def _cerrojo(ruta):
    """
    Cerrojo exclusivo entre procesos sobre `<ruta>.lock`. Con `fcntl`
    (Linux, el runner) `flock`; en Windows, `msvcrt.locking`; sin ninguno,
    sin cerrojo (y se dice en el apunte). Si no se puede ni abrir, sigue sin
    cerrojo: perder la exclusion es menos grave que perder el apunte.
    """
    fd = None
    modo = None
    try:
        cerrojo = Path(str(ruta) + ".lock")
        cerrojo.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(str(cerrojo), os.O_RDWR | os.O_CREAT, 0o644)
        try:
            import fcntl

            fcntl.flock(fd, fcntl.LOCK_EX)
            modo = "flock"
        except ImportError:
            try:
                import msvcrt

                for _ in range(600):
                    try:
                        msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
                        modo = "msvcrt"
                        break
                    except OSError:
                        continue
            except ImportError:
                modo = None
    except Exception:                               # noqa: BLE001
        modo = None
    try:
        yield modo
    finally:
        if fd is not None:
            try:
                if modo == "flock":
                    import fcntl

                    fcntl.flock(fd, fcntl.LOCK_UN)
                elif modo == "msvcrt":
                    import msvcrt

                    os.lseek(fd, 0, 0)
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            except Exception:                       # noqa: BLE001
                pass
            try:
                os.close(fd)
            except Exception:                       # noqa: BLE001
                pass


def _guardar(ruta, caja) -> None:
    """Entera a un temporal y `os.replace`: quien lee ve la de antes o la
    de despues, nunca media. Lanza: lo llaman funciones que capturan."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(".json.tmp")
    with open(temporal, "w", encoding="utf-8") as fichero:
        json.dump(caja, fichero, ensure_ascii=False, indent=1, default=str)
        fichero.flush()
        try:
            os.fsync(fichero.fileno())
        except OSError:
            pass
    os.replace(temporal, ruta)


def _apendar(ruta, fila) -> None:
    """Una linea JSON al final de `ruta`. Lanza (lo llaman funciones que
    capturan)."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "a", encoding="utf-8") as fichero:
        fichero.write(json.dumps(fila, ensure_ascii=False, default=str) + "\n")


def leer(ruta=None) -> dict | None:
    """La caja del disco; None si no hay o no se entiende. Nunca lanza."""
    try:
        datos = json.loads(Path(ruta or RUTA).read_text(encoding="utf-8"))
        return datos if isinstance(datos, dict) else None
    except Exception:                               # noqa: BLE001
        return None


def las_escrituras(ruta=None, vuelta=None, ultimas=ESCRITURAS_QUE_SE_MIRAN) -> list:
    """Las ultimas lineas del libro de las escrituras (de `vuelta` si se
    da). Nunca lanza."""
    try:
        lineas = Path(ruta or ESCRITURAS).read_text(encoding="utf-8").splitlines()[-ultimas:]
    except Exception:                               # noqa: BLE001
        return []
    salida = []
    for linea in lineas:
        try:
            fila = json.loads(linea)
        except Exception:                           # noqa: BLE001
            continue
        if isinstance(fila, dict) and (vuelta is None or str(fila.get("vuelta")) == str(vuelta)):
            salida.append(fila)
    return salida


def abrir(foto, plazos, *, vuelta=_SIN_PASAR, ahora=None, ruta=None, libro=None,
          escrituras=None, de_donde=None) -> dict | None:
    """
    Abre la caja de esta vuelta con la foto y los plazos, con el cerrojo.

    La que hubiera de OTRA vuelta se cierra: va entera, con su resumen, al
    `libro` (una linea).

    Si es de ESTA misma vuelta (`run_cycle` la abre antes de escribir y V10
    otra vez despues):

        con apuntes   se queda COMO ESTA: su foto, sus apuntes, su hora y
                      su `antes_de_abrir`. La foto nueva no se usa para
                      contar: ya refleja lo que la vuelta escribio, y los
                      apuntes se cuentan sobre la primera (un cobro
                      aceptado sumaria dos veces). `se_queda: LA_PRIMERA`.
        sin apuntes   se abre con la foto NUEVA: no hay nada que contar dos
                      veces, y la nueva trae lo que se escribio sin pasar
                      por el embudo (con `BORDALAS_LA_VUELTA_CON_TURNO`
                      apagado, la puja del motor viejo no deja apunte; con
                      la primera foto, la caja saldria mayor que la real).
                      `se_queda: LA_NUEVA`, y la primera, resumida.

    En los dos casos se renuevan los plazos (si los hay) y se apunta la
    reapertura en `reaperturas` (hora, de donde, saldo y pujas de la foto
    nueva, y cual se queda) para poder cuadrarla. Si la de esta vuelta no
    tenia foto, se abre con la nueva y sus apuntes.

    Las escrituras de esta vuelta que ya estan en el libro de las
    escrituras (las de antes de abrir) quedan en `antes_de_abrir`: no
    cuentan, porque la foto es de despues (si salieron bien, Biwenger ya
    las refleja). Devuelve la caja; None si no se pudo. Nunca lanza.
    """
    try:
        ruta = Path(ruta or RUTA)
        libro = Path(libro or LIBRO)
        escrituras = Path(escrituras or ESCRITURAS)
        vuelta = vuelta_de_ahora() if vuelta is _SIN_PASAR else vuelta
        ahora = _ahora(ahora)
        caja = nueva_caja(foto, plazos, vuelta=vuelta, ahora=ahora, de_donde=de_donde)
        if vuelta:
            caja["antes_de_abrir"] = las_escrituras(escrituras, vuelta)
        with _cerrojo(ruta) as modo:
            caja["cerrojo"] = modo
            vieja = leer(ruta)
            if vieja and vuelta and str(vieja.get("vuelta")) == str(vuelta):
                primera = _dict(vieja.get("foto"))
                apuntes = _lista(vieja.get("apuntes"))
                reapertura = {"at": ahora.isoformat(), "de_donde": de_donde,
                              **_saldo_y_pujas(foto)}
                if _int(primera.get("saldo")) is not None and apuntes:
                    caja = {**vieja, "cerrojo": modo,
                            "plazos": caja["plazos"] or _lista(vieja.get("plazos")),
                            "reaperturas": _lista(vieja.get("reaperturas")) + [{
                                **reapertura, "se_queda": "LA_PRIMERA"}]}
                elif _int(primera.get("saldo")) is not None:
                    caja["plazos"] = caja["plazos"] or _lista(vieja.get("plazos"))
                    caja["reaperturas"] = _lista(vieja.get("reaperturas")) + [{
                        **reapertura, "se_queda": "LA_NUEVA",
                        "primera": {"abierta_en": vieja.get("abierta_en"),
                                    "de_donde": vieja.get("de_donde"),
                                    **_saldo_y_pujas(primera)}}]
                else:
                    caja["apuntes"] = apuntes
            elif vieja:
                _apendar(libro, {**el_resumen(vieja, ahora), "cerrada_en": ahora.isoformat(),
                                 "caja": lo_que_se_archiva(vieja)})
            _guardar(ruta, caja)
        return caja
    except Exception:                               # noqa: BLE001
        return None


def apuntar(apunte, *, ruta=None, vuelta=_SIN_PASAR, ahora=None) -> dict | None:
    """
    Añade un apunte (RESERVA o RESULTADO) a la caja de ESTA vuelta, con el
    cerrojo: leer, añadir y guardar van juntos, asi que dos procesos a la
    vez no se pisan. Si la caja es de otra vuelta (o no hay), no se toca y
    devuelve None. Devuelve la caja con el apunte. Nunca lanza.
    """
    try:
        ruta = Path(ruta or RUTA)
        ahora = _ahora(ahora)
        with _cerrojo(ruta):
            caja = leer(ruta)
            if not es_de_esta_vuelta(caja, vuelta, ahora):
                return None
            caja = con_apunte(caja, {"at": ahora.isoformat(), "pid": os.getpid(),
                                     **_dict(apunte)})
            _guardar(ruta, caja)
        return caja
    except Exception:                               # noqa: BLE001
        return None


def reservar(importe, *, jugador=None, origen=None, motivo=None, ruta=None,
             vuelta=_SIN_PASAR, ahora=None) -> str | None:
    """Para un paso que aparta dinero sin escribir aun (la mejora antes de
    pujar): una RESERVA con su id. None si no hay caja de esta vuelta.
    Nunca lanza."""
    try:
        import uuid

        ident = uuid.uuid4().hex
        hecha = apuntar({"tipo": RESERVA, "id": ident, "metodo": None,
                         "jugador": _clave(jugador), "importe": _int(importe, 0) or 0,
                         "origen": origen, "motivo": motivo},
                        ruta=ruta, vuelta=vuelta, ahora=ahora)
        return ident if hecha else None
    except Exception:                               # noqa: BLE001
        return None


def soltar(reserva, *, exito=False, ruta=None, vuelta=_SIN_PASAR, ahora=None) -> dict | None:
    """El RESULTADO de una reserva de `reservar`: `exito` False la suelta.
    Nunca lanza."""
    return apuntar({"tipo": RESULTADO, "reserva": reserva, "metodo": None,
                    "exito": bool(exito)}, ruta=ruta, vuelta=vuelta, ahora=ahora)


# ============================================================
# 5. LO QUE LLAMAN `run_cycle` Y V10
# ============================================================

def _abrir_con(snapshot, de_donde, *, carpeta, calendario, ahora, vuelta) -> dict:
    """Lo comun de las dos aperturas (ya encendida). Nunca lanza."""
    salida = {"activa": True, "motivo": None, "resumen": None}
    try:
        foto = la_foto(snapshot)
        if foto is None:
            salida["motivo"] = "SIN_FOTO"
            return salida
        if calendario is None:
            from src.analysis.matchday_calendar_engine import load_calendar_cache

            calendario = load_calendar_cache()
        ahora = _ahora(ahora)
        carpeta = Path(carpeta) if carpeta is not None else DIRECTORIO
        caja = abrir(foto, las_rondas(calendario), vuelta=vuelta, ahora=ahora,
                     ruta=carpeta / RUTA.name, libro=carpeta / LIBRO.name,
                     escrituras=carpeta / ESCRITURAS.name, de_donde=de_donde)
        if caja is None:
            salida["motivo"] = "NO_SE_PUDO_GUARDAR"
            return salida
        salida["motivo"] = "ABIERTA"
        salida["resumen"] = el_resumen(caja, ahora)
        return salida
    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"ERROR: {type(error).__name__}: {error}"
        return salida


def abrir_antes_de_escribir(snapshot, *, carpeta=None, calendario=None, ahora=None,
                            vuelta=_SIN_PASAR) -> dict:
    """
    `autopilot.run_cycle`, justo antes de su primera escritura (la del
    motor viejo y la de la parte competitiva): abre la caja con la foto de
    ANTES de escribir (`snapshot`, la de `refresh_snapshot`). Asi esas
    escrituras pasan por el embudo con la caja de ESTA vuelta: su reserva,
    su resultado y su sombra quedan apuntados. `carpeta` es la de los
    ficheros (por defecto `data/trading`).

    Apagada: {"activa": False, "motivo": "APAGADA"} sin leer ni escribir
    nada. Encendida: {"activa": True, "motivo", "resumen"}. Nunca lanza.
    """
    if not activa():
        return {"activa": False, "motivo": "APAGADA", "resumen": None}
    return _abrir_con(_dict(snapshot), "antes_de_escribir", carpeta=carpeta,
                      calendario=calendario, ahora=ahora, vuelta=vuelta)


def abrir_desde_el_ciclo(cycle, *, carpeta=None, calendario=None, ahora=None,
                         vuelta=_SIN_PASAR) -> dict:
    """
    V10, tras `run_cycle`. Si `run_cycle` ya la abrio (lo normal), es la
    misma vuelta: con apuntes se queda la foto de antes de escribir con
    ellos; sin apuntes, la de ahora; y se apunta la reapertura (`abrir`).
    Si no se pudo abrir alli, se abre
    aqui con la foto de la vuelta (la de despues de la escritura del motor
    viejo si la hubo, `post_action`) y los plazos del calendario
    (`matchday_calendar_engine`). `carpeta` es la de los ficheros (por
    defecto `data/trading`).

    Apagada: {"activa": False, "motivo": "APAGADA"} sin leer ni escribir
    nada. Encendida: {"activa": True, "motivo", "resumen"}. Nunca lanza.
    """
    if not activa():
        return {"activa": False, "motivo": "APAGADA", "resumen": None}
    try:
        cycle = _dict(cycle)
        posterior = _dict(_dict(cycle.get("post_action")).get("snapshot"))
        snapshot = posterior or _dict(cycle.get("snapshot"))
    except Exception as error:                      # noqa: BLE001
        return {"activa": True, "motivo": f"ERROR: {type(error).__name__}: {error}",
                "resumen": None}
    return _abrir_con(snapshot, "post_action" if posterior else "snapshot",
                      carpeta=carpeta, calendario=calendario, ahora=ahora, vuelta=vuelta)


def la_frase(salida) -> str:
    """Una linea para el log de V10. Nunca lanza."""
    try:
        salida = _dict(salida)
        r = _dict(salida.get("resumen"))
        if salida.get("motivo") != "ABIERTA":
            return f"La caja de la vuelta: {salida.get('motivo')}"
        return (f"La caja de la vuelta: saldo {r.get('saldo')}, pujas {r.get('pujas_de_la_foto')}, "
                f"caja_peor {r.get('caja_peor')} al plazo {r.get('plazo')} "
                f"(J{r.get('jornada')})")
    except Exception:                               # noqa: BLE001
        return "La caja de la vuelta: ?"
