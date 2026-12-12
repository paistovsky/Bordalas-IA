"""
LA PRUEBA DE LA MEJORA (05/12/2026, hito 7; V3 el 09/12). SOLO LECTURA.

Prueba hacia atras, con PUNTOS REALES, de la mejora nueva en sombra
(`src/gestor/mejora_sombra.py`): dia a dia del mercado, con el escaparate
del Computer de ESE dia, ¿que habria comprado, a que precio, la habria
ganado frente al ganador real, y cuantos puntos habria dado por cada
millon? Y lo mismo de lo que de verdad compro el sistema viejo.

    CRITERIO DE ENCENDIDO (el del hito 7, no circular), las cuatro:
      1. mas puntos por M que lo viejo, con PUNTOS REALES y EN EL MISMO
         HORIZONTE (los mismos dias de mercado y las mismas N rondas
         principales tras el reset de cada compra, `--rondas`, 3 por
         defecto);
      2. con al menos `MUESTRA_MINIMA` compras de la nueva con su horizonte
         entero (con una sola, la comparacion es ruido);
      3. 0 violaciones de caja al decidir (las reglas de la casa con lo que
         se sabia esa mañana, contadas aparte con la linea de la caja). OJO:
         esa cuenta aparte usa los MISMOS puntos y las MISMAS horas de cobro
         que la que decide (`mejora_sombra.violaciones`): solo prueba que
         las sumas cuadran, no que no falte una fase ni que una venta lleve
         bien su hora. Eso lo mira la 4;
      4. 0 rondas o fases que la sombra habria hecho empezar EN ROJO
         (saldo - pujas < 0: esa ronda no puntua) con la caja DE VERDAD de
         la bitacora a esa hora y TODAS las rondas de la ventana
         (`la_caja_en_cada_ronda`): cuenta la que de verdad empezaba en 0 o
         mas y con la sombra en rojo, tuviera o no el colchon de 1 M. Las
         que solo habria dejado por debajo del colchon (la de verdad lo
         tenia) se cuentan aparte y no deciden (al decidir si se exige el
         colchon, con lo que se sabia). Es independiente de la decision en
         el corte (mira cada ronda y fase de la ventana, no solo las que
         la decision vio dentro de su horizonte o de `las_que_vienen`) y
         en la hora de cobro de cada venta: la suma con la MAS TARDIA de la
         que dio la decision y la de su propia regla
         (`el_cobro_por_su_regla`, escrita aqui aparte, con el reset que
         resuelve la puja sacado de su mañana y no de la decision), asi
         que una venta que la decision cuenta antes de tiempo no le pasa.
         Lo que no prueba: una fase que `las_rondas` y `marcar_las_fases`
         no traen (las rondas salen de las mismas que usa la decision:
         falta en las dos); una ronda sin fila de la bitacora en las 6 h
         de antes de su saque (no se mira; se dice cuantas,
         `rondas_sin_caja_mirada`); y el cobro con una oferta viva del
         Computer (OFERTA_DEL_COMPUTER), porque no hay ofertas guardadas
         de esos dias y la prueba no pasa ninguna (`ofertas={}`).

POR QUE EL MISMO HORIZONTE (arreglo de la V3)

    En la V2 cada compra se medía hasta la ultima foto de cierre: las del
    sistema viejo de octubre sumaban 4-6 rondas y las de la sombra de
    noviembre y diciembre 1-3. Mas rondas son mas puntos por el mismo
    millon: 4,55 frente a 0,73 no comparaba nada. Ahora las dos se miden
    con las mismas N rondas tras su reset y en los mismos dias de mercado
    (los que la sombra pudo simular: los que tienen bitacora del saldo);
    la compra que aun no tiene sus N rondas cerradas no cuenta en ninguna.
    El MISMO horizonte es el mismo NUMERO de rondas tras cada compra, no
    las mismas jornadas del calendario: cada compra cuenta las suyas (en
    la prueba del 09/12, las viejas J11-J13, J12-J14 o J13-J15 segun su
    dia; la de la sombra, J13-J15). Las dos se tratan igual; si se
    quisieran las mismas jornadas, habria que cambiar `los_puntos_en`.
    Se pinta tambien con 1, 2, ... N rondas y, aparte, lo de la V2 (hasta
    la ultima foto), marcado como horizontes distintos.

LOS DATOS (no escribe nada: lee y pinta)

    data/trading/libro_del_escaparate.jsonl         el escaparate de cada dia
    data/intelligence/puntos_por_jornada.jsonl      fotos de cierre (puntos,
                                                    partidos y precio)
    data/intelligence/la_titularidad_del_dia.jsonl  FF y parte de cada mañana
    data/intelligence/marcador.json                 nuestro once y plantilla
                                                    de cada ronda
    data/rival_intelligence/board_events.json       quien gano cada subasta
    data/autopilot/price_history.json               si subio en el reset
    data/trading/bid_outcome_ledger.json            nuestras pujas
    data/solvency/bitacora_del_saldo.jsonl          el saldo de cada hora
    --status        un status.json (equipo y posicion de cada jugador, y la
                    clasificacion de LaLiga para el calendario)
    --calendario    data/calendar/laliga_calendar.json (no esta en git)

COMO SE SIMULA CADA DIA D (sin fuga de futuro)

    - El once: el de la ronda que se juega despues de D (el marcador), con
      los cambios que la sombra ya hubiera ganado antes (el que entra
      ocupa el sitio del que sale).
    - Lo nuestro: puntos y partidos de la ultima foto de cierre antes de D;
      el FF y el parte, los de la mañana de D. Lo del Computer, el
      escaparate de D.
    - El xP: el del gestor, con las medias de la ultima foto de cierre y
      las 3 rondas principales despues de D.
    - La puja: el modelo con las subastas de ANTES de D, y su ajuste con
      nuestras pujas de antes de D (desde el 20/10).
    - La caja, con las reglas de la casa (`mejora_sombra.comprobar_la_caja`):
      el saldo menos lo comprometido de la bitacora en la mañana de D, mas
      lo que la sombra ya le hubiera cambiado (sus pujas, y las ventas ya
      cobradas); las ventas suyas aun sin cobrar entran como cobros con su
      hora. Las fases salen del calendario entero. NO se deshacen las
      compras del sistema viejo (la caja de verdad ya las lleva): la sombra
      sale con menos caja de la que habria tenido. La venta del sustituido,
      al 95 % de su precio y en el reset SIGUIENTE al de la compra (no hay
      ofertas del Computer guardadas de esos dias).
    - Los protegidos: el `proteger` de `config/los_objetivos.json` (el de
      hoy: el fichero no guarda su historia), con su `hasta` mirado en la
      mañana de cada dia, como en la vuelta (`los_protegidos`). La orden
      de cada dia no se guarda: sus protegidos no entran. Yamal no sale
      nunca (el suelo de `proponer`). Hasta el 12/12 la prueba no pasaba
      ninguno y vendia a quien la vuelta nunca venderia (Marc Santos el
      06/12). Si ese `proteger` no se lee entero
      (`mejora_sombra.el_proteger_se_lee`: no es una lista, viene vacia o
      una fila no trae su jugador), la prueba no simula ningun dia y lo
      dice (`motivo` SIN_DATOS: objetivos), como la vuelta, que con el no
      propone nada: probar con solo el suelo de Yamal seria probar otra
      cosa.
    - ¿La habria ganado? Si su puja pasa a la mejor puja rival del tablon
      en esa subasta (la nuestra no cuenta). Si nadie mas pujo, si.
    - Los puntos: los de las N rondas principales que empiezan despues del
      reset en que se resuelve (la foto de cierre de la ultima menos la de
      la ronda anterior a la primera), tanto del que entra como del que
      sale. Los del jugador, este o no en el once (una aproximacion: se le
      supone titular nuestro).
    - La caja en cada ronda: al empezar cada ronda y fase de la ventana, la
      caja de verdad (la ultima fila de la bitacora antes del saque) mas lo
      que la sombra le habria cambiado a esa hora (sus pujas vivas o
      pagadas, y sus ventas ya cobradas, cada una desde la mas tardia de su
      hora de la decision y la de `el_cobro_por_su_regla`). Rompe EN_ROJO si
      la de verdad empezaba en 0 o mas y con la sombra en rojo, con o sin
      colchon (revision del 12/12: con 0,8 M de verdad en un plazo y -1,3 M
      de la sombra no se contaba, porque solo se miraba el umbral de 1 M);
      rompe SIN_COLCHON si la de verdad tenia el colchon de 1 M (al abrir
      la jornada) y con la sombra queda entre 0 y 1 M. Es el peor caso: lo
      viejo siguio comprando con la caja que tenia, sin saber de la sombra.

LO VIEJO: las compras al Computer que de verdad ganamos en el tablon con
escaparate en la ventana, en los MISMOS dias que la sombra simulo, con los
mismos puntos y por M.

USO (el status y el calendario son artefactos: con `python3 -I`, desde una
carpeta vacia)

    python3 -I scripts/la_prueba_de_la_mejora.py --repo RUTA_DEL_REPO \\
        --status RUTA/status.json --calendario RUTA/laliga_calendar.json \\
        [--desde 2026-10-20] [--hasta 2026-12-08] [--rondas 3] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys

from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ_DEL_CODIGO = Path(__file__).resolve().parents[1]
if str(RAIZ_DEL_CODIGO) not in sys.path:
    sys.path.insert(0, str(RAIZ_DEL_CODIGO))

from src.gestor import mejora_sombra as M   # noqa: E402
from src.gestor import puja as P            # noqa: E402
from src.gestor import xp as X              # noqa: E402

YO = P.NOSOTROS


def _leer(ruta, defecto):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return defecto


def _jsonl(ruta):
    filas = []
    try:
        for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
            if linea.strip():
                try:
                    filas.append(json.loads(linea))
                except ValueError:
                    pass
    except OSError:
        pass
    return filas


def _hora(texto):
    try:
        t = datetime.fromisoformat(str(texto).replace(" ", "T").replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _madrid():
    from zoneinfo import ZoneInfo

    return ZoneInfo("Europe/Madrid")


def _manana_de(dia):
    """Las 08:30 de Madrid de un dia de mercado: la vuelta que mira el
    escaparate recien salido."""
    d = datetime.fromisoformat(dia)
    return datetime(d.year, d.month, d.day, 8, 30, tzinfo=_madrid()).astimezone(timezone.utc)


# ============================================================
# LOS DATOS
# ============================================================

def leer_todo(repo, status_ruta, calendario_ruta) -> dict:
    d = Path(repo) / "data"
    status = _leer(status_ruta, {}) if status_ruta else {}
    return {
        "escaparates": _jsonl(d / "trading" / "libro_del_escaparate.jsonl"),
        "cierres": _jsonl(d / "intelligence" / "puntos_por_jornada.jsonl"),
        "titularidad": {f.get("dia"): f for f in _jsonl(d / "intelligence" / "la_titularidad_del_dia.jsonl")},
        "marcador": (_leer(d / "intelligence" / "marcador.json", {}) or {}).get("jornadas") or {},
        "tablon": _leer(d / "rival_intelligence" / "board_events.json", []),
        "precios": (_leer(d / "autopilot" / "price_history.json", {}) or {}).get("players") or {},
        "pujas": _leer(d / "trading" / "bid_outcome_ledger.json", {"bids": {}}),
        "saldo": _jsonl(d / "solvency" / "bitacora_del_saldo.jsonl"),
        "status": status,
        "calendario": _leer(calendario_ruta, {}) if calendario_ruta else {},
        "objetivos": _leer(RAIZ_DEL_CODIGO / "config" / "los_objetivos.json", {}),
    }


def los_cierres(filas):
    """[(cerrada_en, jornada, players)] en orden."""
    salida = []
    for f in filas:
        t = _hora(f.get("cerrada_en"))
        if t is not None and isinstance(f.get("players"), dict):
            salida.append((t, f.get("jornada"), f["players"]))
    return sorted(salida, key=lambda x: x[0])


def el_once_de(marcador, cuando):
    """(once, plantilla, posiciones) de la ronda que se juega despues de
    `cuando` (la primera con `visto` posterior; si no, la ultima)."""
    filas = []
    for v in marcador.values():
        t = _hora(v.get("visto"))
        if t is not None and (v.get("mi_once") or {}).get("players"):
            filas.append((t, v))
    filas.sort(key=lambda x: x[0])
    elegida = next((v for t, v in filas if t >= cuando), filas[-1][1] if filas else {})
    posiciones = {p.get("id"): p.get("position") for p in elegida.get("plantilla") or []}
    return (list((elegida.get("mi_once") or {}).get("players") or []),
            set(posiciones), posiciones)


def la_fila_de_la_bitacora(filas, cuando):
    """La ultima fila de la bitacora del saldo antes de `cuando` (o None)."""
    mejor = None
    for f in filas:
        t = _hora(f.get("at"))
        if t is not None and t <= cuando:
            mejor = f
    return mejor


def la_caja_de_la_bitacora(filas, cuando):
    """(base, maximo) de la ultima fila de la bitacora antes de `cuando`:
    saldo - pujas comprometidas."""
    mejor = la_fila_de_la_bitacora(filas, cuando)
    if mejor is None:
        return None, None
    return ((mejor.get("balance") or 0) - (mejor.get("committed") or 0),
            mejor.get("maximum_bid"))


def los_puntos_despues(cierres, rondas, resuelve, pid):
    """
    LO DE LA V2: (puntos, rondas) del jugador en las rondas PRINCIPALES que
    empiezan despues de `resuelve`, hasta la ultima foto de cierre. Cada
    compra con su horizonte: solo se pinta aparte, como horizontes
    distintos. None si no hay ninguna ronda cerrada despues.
    """
    primera = None
    for r in rondas:
        ini = _hora(r.get("start"))
        if r.get("principal") and ini is not None and ini > resuelve:
            primera = r.get("matchday")
            break
    if primera is None:
        return None, 0
    por_jornada = {j: pl for _, j, pl in cierres}
    ultima = max(por_jornada) if por_jornada else None
    if ultima is None or ultima < primera or (primera - 1) not in por_jornada:
        return None, 0
    antes = por_jornada[primera - 1].get(str(pid))
    despues = por_jornada[ultima].get(str(pid))
    if not antes or not despues:
        return None, 0
    return despues[0] - antes[0], ultima - primera + 1


def los_puntos_en(cierres, rondas, resuelve, pid, n):
    """
    EL MISMO HORIZONTE: (puntos, [jornadas]) del jugador en las `n` rondas
    PRINCIPALES que empiezan despues de `resuelve`: la foto de cierre de la
    ultima de ellas menos la de la ronda principal de justo antes de la
    primera. (None, []) si falta alguna (no estan las `n` cerradas) o el
    jugador no sale en las dos fotos.
    """
    principales = sorted((r for r in rondas
                          if r.get("principal") and _hora(r.get("start")) is not None),
                         key=lambda r: _hora(r.get("start")))
    despues = [r for r in principales if _hora(r["start"]) > resuelve]
    if n < 1 or len(despues) < n:
        return None, []
    elegidas = despues[:n]
    previas = [r for r in principales if _hora(r["start"]) < _hora(elegidas[0]["start"])]
    if not previas:
        return None, []
    por_jornada = {j: pl for _, j, pl in cierres}
    antes = por_jornada.get(previas[-1].get("matchday"))
    al_final = por_jornada.get(elegidas[-1].get("matchday"))
    if not antes or not al_final:
        return None, []
    a, b = antes.get(str(pid)), al_final.get(str(pid))
    if not a or not b:
        return None, []
    return b[0] - a[0], [r.get("matchday") for r in elegidas]


def los_puntos_por_horizonte(cierres, rondas, resuelve, pid, hasta) -> dict:
    """{n: puntos o None} para n = 1 .. `hasta`."""
    return {n: los_puntos_en(cierres, rondas, resuelve, pid, n)[0] for n in range(1, hasta + 1)}


def lo_que_cambia_la_sombra(propuestas, cuando) -> int:
    """
    Lo que la sombra le habria cambiado a saldo - pujas vivas en `cuando`:
    cada puja que propuso cuenta desde su mañana (es una puja viva) hasta
    su reset; si la gano, para siempre (pagada), y si la perdio, vuelve.
    Cada venta del sustituido entra desde su cobro.
    """
    efecto = 0
    for p in propuestas:
        if p["ahora"] > cuando:
            continue
        if p["ganada"] or cuando < p["resuelve"]:
            efecto -= p["puja"]
        if p["ganada"] and p.get("cobra") is not None and p["cobra"] < cuando:
            efecto += p["venta"]
    return efecto


# La regla del cobro de la venta del sustituido, escrita AQUI, aparte de
# `mejora_sombra` (revision del 12/12): una ronda sigue en juego hasta 3 h
# despues de su ultimo saque, y el Computer solo compra en el reset de las
# 07:00 de Madrid. Si la decision se equivoca de hora, esta no se equivoca
# con ella.
HORAS_TRAS_EL_ULTIMO_SAQUE = 3


def _el_reset_despues(t):
    """Las primeras 07:00 de Madrid ESTRICTAMENTE despues de `t`, en UTC.
    Sin `mejora_sombra` ni `puja`: es la cuenta aparte."""
    madrid = _madrid()
    local = t.astimezone(madrid)
    reset = datetime(local.year, local.month, local.day, 7, 0, tzinfo=madrid)
    if reset <= local:
        otro = local.date() + timedelta(days=1)
        reset = datetime(otro.year, otro.month, otro.day, 7, 0, tzinfo=madrid)
    return reset.astimezone(timezone.utc)


def la_puja_se_resuelve(propuesta):
    """El reset que resuelve la puja por su propia regla: las primeras
    07:00 de Madrid despues de su mañana (`ahora`), sin el `resuelve` que
    dio la decision (revision del 12/12). None si no se puede saber.
    Nunca lanza."""
    try:
        ahora = propuesta.get("ahora")
        ahora = ahora if isinstance(ahora, datetime) else _hora(ahora)
        if ahora is None:
            return None
        if ahora.tzinfo is None:
            ahora = ahora.replace(tzinfo=timezone.utc)
        return _el_reset_despues(ahora)
    except Exception:                               # noqa: BLE001
        return None


def el_cobro_por_su_regla(propuesta, rondas):
    """
    LA HORA DE COBRO DE LA VENTA DEL SUSTITUIDO POR SU PROPIA REGLA, sin la
    que dio la decision (`mejora_sombra.cuando_se_cobra`) y sin su
    `resuelve`: sin ofertas guardadas, el sustituido se pone a la venta en
    el reset que resuelve la puja (`la_puja_se_resuelve`, de su mañana)
    o, si a esa hora hay una ronda de `rondas` en juego (de su primer
    saque a `HORAS_TRAS_EL_ULTIMO_SAQUE` despues del ultimo), al acabar
    esa ronda; el Computer ofrece por el en el reset SIGUIENTE. None si no
    se puede saber. Nunca lanza.
    """
    try:
        resuelve = la_puja_se_resuelve(propuesta)
        if resuelve is None:
            return None
        momento = resuelve
        for r in rondas or []:
            ini = _hora(r.get("inicio"))
            if ini is None:
                continue
            final = (_hora(r.get("fin")) or ini) + timedelta(hours=HORAS_TRAS_EL_ULTIMO_SAQUE)
            if ini <= resuelve <= final:
                momento = max(momento, final)
        return _el_reset_despues(momento)
    except Exception:                               # noqa: BLE001
        return None


def la_hora_de_la_cuenta_aparte(propuesta, rondas):
    """La hora con que `la_caja_en_cada_ronda` suma la venta: la MAS TARDIA
    de la que dio la decision (`cobra`) y la de `el_cobro_por_su_regla`.
    Si falta alguna de las dos, no se suma nunca (mejor de menos)."""
    decision = _hora(propuesta.get("cobra"))
    regla = el_cobro_por_su_regla(propuesta, rondas)
    if decision is None or regla is None:
        return None
    return max(decision, regla)


def las_ventas_antes_de_su_hora(propuestas, rondas) -> list:
    """Las ventas ganadas que la decision cuenta ANTES de su propia regla:
    [{ahora, cobra, por_su_regla}]. La cuenta 4 ya las suma tarde; esto
    solo lo dice."""
    salida = []
    for p in propuestas:
        if not p.get("ganada") or p.get("cobra") is None:
            continue
        regla = el_cobro_por_su_regla(p, rondas)
        decision = _hora(p.get("cobra"))
        if regla is not None and decision is not None and decision < regla:
            salida.append({"ahora": p.get("ahora"), "cobra": decision, "por_su_regla": regla})
    return salida


def la_caja_en_cada_ronda(saldo, propuestas, rondas, desde, hasta,
                          frescura=timedelta(hours=6)) -> list:
    """
    LA CAJA DE VERDAD EN CADA RONDA (la comprobacion de despues, que no
    usa lo que la sombra creia): al empezar cada ronda y fase de `rondas`
    entre `desde` y `hasta`, la caja de la bitacora (la ultima fila, de
    `frescura` o menos antes del saque) mas `lo_que_cambia_la_sombra`, con
    la regla de la casa: 0 en una fase o un suelto, 1 M al abrir la
    jornada.

    Cada venta del sustituido entra desde `la_hora_de_la_cuenta_aparte`
    (la mas tardia de la de la decision y la de su propia regla): una
    venta que la decision cuenta antes de tiempo aqui no tapa la ronda. Y
    cada puja perdida sigue viva hasta el mas tardio de su `resuelve` y el
    de `la_puja_se_resuelve`.

    Una ronda sin fila de la bitacora de `frescura` o menos antes de su
    saque no sale aqui (no se sabe su caja de verdad): las cuenta
    `las_rondas_sin_caja`.

    `rompe`: la sombra rompe una regla que la de verdad cumplia. EN_ROJO,
    si la de verdad empezaba en 0 o mas y con la sombra en rojo, TENGA O
    NO EL COLCHON (revision del 12/12: en un plazo con 0,8 M de verdad y
    -1,3 M de la sombra, la ronda empezaba en rojo y no se contaba, porque
    solo se comparaba con el umbral de 1 M). SIN_COLCHON, si la de verdad
    tenia el umbral y con la sombra queda entre 0 y el umbral. La que ya
    empezaba en rojo de verdad no la rompe la sombra.
    """
    aparte = [{**p, "cobra": la_hora_de_la_cuenta_aparte(p, rondas),
               "resuelve": max([t for t in (p.get("resuelve"), la_puja_se_resuelve(p))
                                if t is not None], default=None)}
              for p in propuestas]
    salida = []
    for r in rondas:
        ini = _hora(r.get("inicio"))
        if ini is None or ini < desde or ini > hasta:
            continue
        fila = la_fila_de_la_bitacora(saldo, ini)
        if fila is None or ini - _hora(fila.get("at")) > frescura:
            continue
        real = (fila.get("balance") or 0) - (fila.get("committed") or 0)
        efecto = lo_que_cambia_la_sombra(aparte, ini)
        umbral = M.EN_ROJO if r.get("fase") else M.KAPPA
        con = real + efecto
        en_rojo = real >= M.EN_ROJO and con < M.EN_ROJO
        sin_colchon = real >= umbral and M.EN_ROJO <= con < umbral
        salida.append({
            "cuando": r.get("inicio"), "jornada": r.get("jornada"),
            "que": ("SUELTO" if r.get("suelto_sin_plazo") else "FASE") if r.get("fase") else "PLAZO",
            "real": real, "sombra": efecto, "con_la_sombra": con, "umbral": umbral,
            "rompe": en_rojo or sin_colchon,
            "regla": None if con >= umbral else ("EN_ROJO" if con < M.EN_ROJO else "SIN_COLCHON"),
        })
    return salida


def las_rondas_sin_caja(saldo, rondas, desde, hasta, frescura=timedelta(hours=6)) -> list:
    """Las rondas y fases de la ventana que `la_caja_en_cada_ronda` no
    puede mirar: sin fila de la bitacora de `frescura` o menos antes de su
    saque. [{cuando, jornada}]. No deciden; se dicen, para que un hueco de
    la bitacora no pase por «0 rondas en rojo»."""
    salida = []
    for r in rondas:
        ini = _hora(r.get("inicio"))
        if ini is None or ini < desde or ini > hasta:
            continue
        fila = la_fila_de_la_bitacora(saldo, ini)
        if fila is None or ini - _hora(fila.get("at")) > frescura:
            salida.append({"cuando": r.get("inicio"), "jornada": r.get("jornada")})
    return salida


# ============================================================
# LA SIMULACION
# ============================================================

def simular(datos, desde, hasta, rondas=3) -> dict:
    from src.analysis import la_caja_de_la_vuelta as C
    from src.analysis.el_calendario_de_puntos import las_rondas as rondas_de_puntos

    status = datos["status"]
    liga_hoy = {p.get("id"): p for p in (status.get("todaLaLiga") or {}).get("players") or []}
    clasificacion = ((status.get("league_center") or {}).get("laliga") or {}).get("standings")
    calendario = datos["calendario"]
    todas = C.las_rondas(calendario)
    rondas_caja = M.marcar_las_fases(todas, todas)
    rondas_pts = rondas_de_puntos(calendario)
    cierres = los_cierres(datos["cierres"])
    objetivos = M.los_objetivos(datos["objetivos"])
    # Como la vuelta (`mejora_sombra.correr`): sin un `proteger` que se lea
    # entero no se sabe a quien guardar y no se propone nada. Aqui, ningun
    # dia; el `motivo` lo dice.
    motivo = None if M.el_proteger_se_lee(datos["objetivos"]) else "SIN_DATOS: objetivos"

    ordenados = [(t, pl) for t, _, pl in cierres]

    def forma_de(pid, dia, ficha):
        reset = P.el_reset(dia)
        antes = [pl for t, pl in ordenados if reset is not None and t < reset]
        return X.forma(X.la_serie(pid, antes, ficha.get("points"), ficha.get("played")))

    subastas = P.las_subastas(datos["escaparates"], datos["tablon"], precios=datos["precios"],
                              forma_de=forma_de)
    por_subasta = {(s["dia"], s["pid"]): s for s in subastas}
    nombres = {}
    for v in datos["marcador"].values():
        nombres.update({int(k): n for k, n in (v.get("nombres") or {}).items()
                        if str(k).isdigit()})

    propuestas = []        # las pujas de la sombra: {ahora, resuelve, puja, ganada, venta, cobra}
    hechos = []            # cambios ganados por la sombra: (dia, entra, sale)
    filas = []
    violaciones = 0
    dias = []
    cortados = []          # cumplian el criterio y no cabian en la caja
    for esc in sorted(datos["escaparates"], key=lambda f: f.get("dia_de_mercado") or ""):
        dia = esc.get("dia_de_mercado")
        if motivo or not dia or dia < desde or (hasta and dia > hasta):
            continue
        ahora = _manana_de(dia)
        antes = [pl for t, pl in ordenados if t < ahora]
        if not antes:
            continue
        ultimo = antes[-1]
        tit = datos["titularidad"].get(dia) or {}
        ff_del_dia = tit.get("ff") or {}
        partes = tit.get("biwenger") or {}

        once_ids, plantilla, posiciones = el_once_de(datos["marcador"], ahora)
        for _, entra, sale in hechos:
            once_ids = [entra if x == sale else x for x in once_ids]
            plantilla = (plantilla - {sale}) | {entra}

        def ficha_nuestra(pid):
            fila = ultimo.get(str(pid)) or [None, None, None]
            hoy = liga_hoy.get(pid) or {}
            ff = (ff_del_dia.get(str(pid)) or [None])[0]
            return {"id": pid, "name": hoy.get("name"),
                    "position": posiciones.get(pid) or hoy.get("position"),
                    "team_id": hoy.get("team_id"), "points": fila[0], "played": fila[1],
                    "price": fila[2], "status": partes.get(str(pid)) or "ok",
                    "starter_probability": ff}

        once = [ficha_nuestra(p) for p in once_ids]
        mercado = []
        liga = {}
        for p in esc.get("players") or []:
            pid = p.get("id")
            hoy = liga_hoy.get(pid) or {}
            s = por_subasta.get((dia, pid)) or {}
            sube = s.get("sube")
            ficha = {**p, "team_id": hoy.get("team_id"),
                     "status": partes.get(str(pid)) or "ok",
                     "price_increment": None if sube is None else (1 if sube else 0)}
            mercado.append(ficha)
            liga[pid] = ficha
        for f in once:
            liga[f["id"]] = {k: v for k, v in f.items() if k != "starter_probability"}

        fichas_de_la_foto = [
            {"position": (liga_hoy.get(int(k)) or {}).get("position"), "points": v[0],
             "played": v[1], "price": v[2], "team_id": (liga_hoy.get(int(k)) or {}).get("team_id")}
            for k, v in ultimo.items() if isinstance(v, list) and len(v) >= 3]
        ctx = X.contexto(fichas_de_la_foto, calendario, clasificacion, ahora)

        libro = {"bids": {k: v for k, v in (datos["pujas"].get("bids") or {}).items()
                          if (P.dia_de_mercado(v.get("placed_at")) or "9") < dia}}
        modelo = P.con_el_ajuste(P.entrenar(subastas, hasta=dia),
                                 P.calibracion(subastas, libro, desde=P.DESDE_EL_AJUSTE))

        base, maximo = la_caja_de_la_bitacora(datos["saldo"], ahora)
        if base is None:
            continue
        # Lo que la sombra ya le hubiera cambiado a la caja, y sus ventas
        # aun sin cobrar (con su hora: el reset siguiente al de su compra).
        base += lo_que_cambia_la_sombra(propuestas, ahora)
        cobros = [{"cuando": p["cobra"], "importe": p["venta"]} for p in propuestas
                  if p["ganada"] and p.get("cobra") is not None and p["cobra"] >= ahora]
        caja = M.la_caja_del_plan(base, C.las_que_vienen(rondas_caja, ahora), ahora,
                                  fuente="LA_BITACORA", maximo_de_puja=maximo, cobros=cobros)
        # Los protegidos de los objetivos, con su `hasta` mirado esta
        # mañana, como en la vuelta (sin la orden: la de cada dia no se
        # guarda). Hasta el 12/12 iba `set()` y se vendia a un protegido.
        plan = M.proponer(once=once, mercado=mercado, liga=liga, ctx=ctx, modelo=modelo,
                          caja=caja, objetivos=objetivos, cierres=antes,
                          protegidos=M.los_protegidos(objetivos, {}, ahora), vetados=set(),
                          ya_pujados=set(), plantilla=plantilla, ofertas={}, probabilidades={})
        violaciones += len(plan["violaciones"])
        dias.append(dia)
        for d in plan["descartados"]:
            if d.get("motivo") == "NO_CABE_EN_LA_CAJA":
                cortados.append({"dia": dia, "entra": d.get("nombre"), "puja": d.get("puja"),
                                 "caja": base, "por_que": (d.get("por_que") or [None])[0]})
        resuelve = _hora(caja["resuelve"])
        for c in plan["cambios"]:
            s = por_subasta.get((dia, c["entra"])) or {}
            rival = P.la_rival(s) if s else None
            ganada = rival is None or c["prima"] > rival
            pts_e, jornadas = los_puntos_en(cierres, rondas_pts, resuelve, c["entra"], rondas)
            pts_s, _ = los_puntos_en(cierres, rondas_pts, resuelve, c["sale"], rondas)
            v2_e, v2_r = los_puntos_despues(cierres, rondas_pts, resuelve, c["entra"])
            fila = {"dia": dia, "entra": c["entra_nombre"] or c["entra"],
                    "sale": c["sale_nombre"] or nombres.get(c["sale"]) or c["sale"],
                    "posicion": c["posicion"], "precio": c["precio"], "puja": c["puja"],
                    "prima": c["prima"], "p_ganar": c["p_ganar"],
                    "rival": None if rival is None else round(rival, 4),
                    "ganador_real": (s.get("pujas") or [[None]])[0][0] if s.get("pujas") else None,
                    "ganada": ganada, "ganancia_xp": c["ganancia_por_ronda"],
                    "forma_entra": c["forma_entra"], "forma_sale": c["forma_sale"],
                    "puntos_entra": pts_e, "puntos_sale": pts_s, "jornadas": jornadas,
                    "puntos_por_horizonte": los_puntos_por_horizonte(
                        cierres, rondas_pts, resuelve, c["entra"], rondas),
                    "puntos_sale_por_horizonte": los_puntos_por_horizonte(
                        cierres, rondas_pts, resuelve, c["sale"], rondas),
                    "v2_puntos_hasta_la_ultima_foto": v2_e, "v2_rondas": v2_r,
                    "venta": c["venta"], "cobra": c["cobra"]}
            filas.append(fila)
            propuestas.append({"ahora": ahora, "resuelve": resuelve, "puja": c["puja"],
                               "ganada": ganada, "venta": c["venta"], "cobra": _hora(c["cobra"])})
            if ganada:
                hechos.append((dia, c["entra"], c["sale"]))

    en_cada_ronda = []
    sin_caja = []
    if dias:
        ultima_fila = max((_hora(f.get("at")) for f in datos["saldo"] if _hora(f.get("at"))),
                          default=None)
        if ultima_fila is not None:
            en_cada_ronda = la_caja_en_cada_ronda(datos["saldo"], propuestas, rondas_caja,
                                                  _manana_de(dias[0]), ultima_fila)
            sin_caja = las_rondas_sin_caja(datos["saldo"], rondas_caja,
                                           _manana_de(dias[0]), ultima_fila)
    return {"motivo": motivo, "filas": filas, "violaciones": violaciones, "hechos": len(hechos),
            "dias": len(dias), "primer_dia": dias[0] if dias else None,
            "ultimo_dia": dias[-1] if dias else None, "rondas": rondas,
            "cortados_por_la_caja": cortados, "caja_en_cada_ronda": en_cada_ronda,
            "rondas_sin_caja": sin_caja,
            "ventas_antes_de_su_hora": las_ventas_antes_de_su_hora(propuestas, rondas_caja),
            "lo_viejo": lo_viejo(datos, set(dias), cierres, rondas_pts, rondas)}


def lo_viejo(datos, dias, cierres, rondas_pts, rondas=3) -> list:
    """Las compras al Computer que de verdad ganamos (tablon) en los dias
    de mercado `dias` (los que la sombra simulo: la misma ventana), con
    escaparate: su importe y sus puntos en el mismo horizonte."""
    con_escaparate = {f.get("dia_de_mercado") for f in datos["escaparates"]}
    intencion = {}
    for v in (datos["pujas"].get("bids") or {}).values():
        intencion[(P.dia_de_mercado(v.get("placed_at")), v.get("player_id"))] = (
            v.get("intent") or v.get("target_source"))
    salida = []
    for (dia, pid), pujas in P.las_compras(datos["tablon"]).items():
        if dia not in dias or dia not in con_escaparate or not pujas or pujas[0][0] != YO:
            continue
        resuelve = P.el_reset((datetime.fromisoformat(dia) + timedelta(days=1)).date().isoformat())
        pts, jornadas = los_puntos_en(cierres, rondas_pts, resuelve, pid, rondas)
        v2, v2_r = los_puntos_despues(cierres, rondas_pts, resuelve, pid)
        salida.append({"dia": dia, "pid": pid, "importe": pujas[0][1], "puntos": pts,
                       "jornadas": jornadas,
                       "puntos_por_horizonte": los_puntos_por_horizonte(
                           cierres, rondas_pts, resuelve, pid, rondas),
                       "v2_puntos_hasta_la_ultima_foto": v2, "v2_rondas": v2_r,
                       "intencion": intencion.get((dia, pid))})
    return sorted(salida, key=lambda f: f["dia"])


# ============================================================
# EL INFORME
# ============================================================

MUESTRA_MINIMA = 3         # compras de la nueva con su horizonte entero


def _por_m(puntos, pagado_m):
    return None if not pagado_m else round(puntos / pagado_m, 2)


def en_el_mismo_horizonte(r, n) -> dict:
    """
    La comparacion de la nueva y lo viejo con `n` rondas tras cada compra,
    en los mismos dias: solo las compras (ganadas) con sus `n` rondas
    cerradas. Puntos brutos del que entra en las dos; de la nueva, ademas,
    los netos sobre el sustituido.
    """
    nuevas = [f for f in r["filas"] if f["ganada"]
              and (f.get("puntos_por_horizonte") or {}).get(n) is not None]
    viejas = [f for f in r["lo_viejo"] if (f.get("puntos_por_horizonte") or {}).get(n) is not None]
    pagado_n = sum(f["puja"] for f in nuevas) / 1e6
    puntos_n = sum(f["puntos_por_horizonte"][n] for f in nuevas)
    netos_n = sum(f["puntos_por_horizonte"][n]
                  - ((f.get("puntos_sale_por_horizonte") or {}).get(n) or 0) for f in nuevas)
    pagado_v = sum(f["importe"] for f in viejas) / 1e6
    puntos_v = sum(f["puntos_por_horizonte"][n] for f in viejas)
    pm_n, pm_v = _por_m(puntos_n, pagado_n), _por_m(puntos_v, pagado_v)
    return {
        "rondas": n,
        "nueva": {"compras": len(nuevas), "pagado_M": round(pagado_n, 2), "puntos": puntos_n,
                  "puntos_netos_sobre_el_sustituido": netos_n, "puntos_por_M": pm_n,
                  "dias": [f["dia"] for f in nuevas]},
        "vieja": {"compras": len(viejas), "pagado_M": round(pagado_v, 2), "puntos": puntos_v,
                  "puntos_por_M": pm_v, "dias": [f["dia"] for f in viejas]},
        "diferencia_puntos_por_M": (None if pm_n is None or pm_v is None
                                    else round(pm_n - pm_v, 2)),
    }


def con_horizontes_distintos(r) -> dict:
    """LO DE LA V2, solo para pintarlo: cada compra hasta la ultima foto
    de cierre (cada una con sus rondas). NO es una comparacion."""
    nuevas = [f for f in r["filas"] if f["ganada"]
              and f.get("v2_puntos_hasta_la_ultima_foto") is not None]
    viejas = [f for f in r["lo_viejo"] if f.get("v2_puntos_hasta_la_ultima_foto") is not None]

    def lado(filas, importe):
        pagado = sum(f[importe] for f in filas) / 1e6
        puntos = sum(f["v2_puntos_hasta_la_ultima_foto"] for f in filas)
        rondas = [f["v2_rondas"] for f in filas]
        return {"compras": len(filas), "puntos_por_M": _por_m(puntos, pagado),
                "rondas_de_media": round(sum(rondas) / len(rondas), 1) if rondas else None}

    return {"nueva": lado(nuevas, "puja"), "vieja": lado(viejas, "importe")}


def resumen(r) -> dict:
    n = r.get("rondas") or 3
    ganadas = [f for f in r["filas"] if f["ganada"]]
    tabla = [en_el_mismo_horizonte(r, k) for k in range(1, n + 1)]
    decide = tabla[-1]
    rompe = [f for f in r.get("caja_en_cada_ronda") or [] if f["rompe"]]
    en_rojo = [f for f in rompe if f["regla"] == "EN_ROJO"]
    pm_n, pm_v = decide["nueva"]["puntos_por_M"], decide["vieja"]["puntos_por_M"]
    partes = {
        "gana_en_puntos_por_M": pm_n is not None and pm_v is not None and pm_n > pm_v,
        "muestra_suficiente": decide["nueva"]["compras"] >= MUESTRA_MINIMA,
        "0_violaciones_al_decidir": r["violaciones"] == 0,
        "0_rondas_en_rojo_por_la_sombra": not en_rojo,
    }
    return {
        "motivo": r.get("motivo"),
        "dias": r.get("dias"), "ventana": [r.get("primer_dia"), r.get("ultimo_dia")],
        "horizonte_rondas": n,
        "propuestas": len(r["filas"]), "ganadas": len(ganadas),
        "perdidas": len(r["filas"]) - len(ganadas),
        "cortados_por_la_caja": len(r.get("cortados_por_la_caja") or []),
        "nueva_compras": decide["nueva"]["compras"], "nueva_pagado_M": decide["nueva"]["pagado_M"],
        "nueva_puntos": decide["nueva"]["puntos"],
        "nueva_puntos_netos_sobre_el_sustituido":
            decide["nueva"]["puntos_netos_sobre_el_sustituido"],
        "nueva_puntos_por_M": pm_n,
        "vieja_compras": decide["vieja"]["compras"], "vieja_pagado_M": decide["vieja"]["pagado_M"],
        "vieja_puntos": decide["vieja"]["puntos"], "vieja_puntos_por_M": pm_v,
        "diferencia_puntos_por_M": decide["diferencia_puntos_por_M"],
        "por_horizonte": tabla,
        "horizontes_distintos_v2": con_horizontes_distintos(r),
        "violaciones_al_decidir": r["violaciones"],
        "rondas_con_caja_mirada": len(r.get("caja_en_cada_ronda") or []),
        # Las de la ventana sin fila fresca de la bitacora: la cuenta 4 no
        # las ve (no deciden; se dicen).
        "rondas_sin_caja_mirada": len(r.get("rondas_sin_caja") or []),
        "rondas_en_rojo_por_la_sombra": len(en_rojo),
        "rondas_sin_colchon_por_la_sombra": len(rompe) - len(en_rojo),
        # Las ventas que la decision cuenta antes que su propia regla: la
        # cuenta 4 ya las suma tarde; aqui solo se dice cuantas (deberia
        # ser 0: las dos reglas son la misma, escrita dos veces).
        "ventas_contadas_antes_de_su_hora": len(r.get("ventas_antes_de_su_hora") or []),
        "partes_del_criterio": partes,
        "cumple": all(partes.values()),
    }


def _m(x):
    return "-" if x is None else f"{x:,}"


def pintar(r, s) -> None:
    n = s["horizonte_rondas"]
    print("=" * 100)
    print("LA PRUEBA DE LA MEJORA (hacia atras, con PUNTOS REALES y la caja de la casa)")
    print("=" * 100)
    if r.get("motivo"):
        print(f"  NO SE SIMULA: {r['motivo']} (el `proteger` de config/los_objetivos.json no se "
              f"lee entero; la vuelta tampoco propondria nada)")
        print()
    for f in r["filas"]:
        print(f"  {f['dia']}  entra {f['entra']!s:<20} (pos {f['posicion']}) sale {f['sale']}: "
              f"puja {f['puja']:,} ({f['prima']:+.1%}, P {f['p_ganar']}) rival "
              f"{'-' if f['rival'] is None else format(f['rival'], '+.1%')} -> "
              f"{'GANADA' if f['ganada'] else 'perdida'}; xP {f['ganancia_xp']:+} /ronda; "
              f"puntos en {n} rondas {f['puntos_entra']} (sale {f['puntos_sale']}) "
              f"J{f['jornadas']}; venta {f['venta']:,} desde {f['cobra']}")
    print()
    print("  CUMPLIAN EL CRITERIO Y NO CABIAN EN LA CAJA (reglas de la casa):")
    for f in r.get("cortados_por_la_caja") or []:
        print(f"    {f['dia']}  {f['entra']}  puja {f['puja']:,}  caja {f['caja']:,}  {f['por_que']}")
    print()
    print(f"  LO VIEJO (compras al Computer ganadas en los mismos dias), puntos en {n} rondas:")
    for f in r["lo_viejo"]:
        print(f"    {f['dia']}  {f['pid']}  {f['importe']:,}  puntos {f['puntos']} "
              f"J{f['jornadas']}  ({f['intencion']})")
    print()
    print("  LA CAJA DE VERDAD AL EMPEZAR CADA RONDA, CON LO QUE HABRIA HECHO LA SOMBRA:")
    for f in r.get("caja_en_cada_ronda") or []:
        if f["sombra"] or f["rompe"]:
            print(f"    {f['cuando'][:16]}  J{f['jornada']} {f['que']:<6} real {_m(f['real']):>11}"
                  f"  sombra {_m(f['sombra']):>11}  queda {_m(f['con_la_sombra']):>11}"
                  f"  (>= {_m(f['umbral'])})  {'ROMPE ' + f['regla'] if f['rompe'] else ''}")
    for f in r.get("rondas_sin_caja") or []:
        print(f"    {str(f['cuando'])[:16]}  J{f['jornada']} SIN FILA DE LA BITACORA: no se mira")
    for f in r.get("ventas_antes_de_su_hora") or []:
        print(f"    VENTA CONTADA ANTES DE SU HORA: la del {f['ahora']}, la decision la cobra "
              f"{f['cobra']} y su regla {f['por_su_regla']} (la cuenta 4 usa la tardia)")
    print()
    print(f"  LA COMPARACION, EN EL MISMO HORIZONTE: los mismos dias de mercado "
          f"({s['ventana'][0]} .. {s['ventana'][1]}, los que la sombra simulo)")
    print("  y las mismas N rondas principales tras el reset de cada compra; solo las compras")
    print("  con sus N rondas cerradas. Puntos brutos del que entra.")
    print(f"    {'N':>3}  {'nueva: compras':>14} {'pagado M':>9} {'puntos':>7} {'pts/M':>6}"
          f"   {'vieja: compras':>14} {'pagado M':>9} {'puntos':>7} {'pts/M':>6}   nueva - vieja")
    for t in s["por_horizonte"]:
        a, b = t["nueva"], t["vieja"]
        marca = "*" if t["rondas"] == n else " "
        print(f"    {t['rondas']:>2}{marca}  {a['compras']:>14} {a['pagado_M']:>9} {a['puntos']:>7} "
              f"{_m(a['puntos_por_M']):>6}   {b['compras']:>14} {b['pagado_M']:>9} {b['puntos']:>7} "
              f"{_m(b['puntos_por_M']):>6}   {_m(t['diferencia_puntos_por_M'])}")
    print(f"    (* el que decide: --rondas {n})")
    v2 = s["horizontes_distintos_v2"]
    print(f"  Lo de la V2, cada compra hasta la ultima foto (HORIZONTES DISTINTOS, no se compara): "
          f"nueva {_m(v2['nueva']['puntos_por_M'])} pts/M en {_m(v2['nueva']['rondas_de_media'])} "
          f"rondas de media; vieja {_m(v2['vieja']['puntos_por_M'])} pts/M en "
          f"{_m(v2['vieja']['rondas_de_media'])}.")
    print()
    for k, v in s.items():
        if k in ("por_horizonte", "horizontes_distintos_v2", "partes_del_criterio"):
            continue
        print(f"  {k:40s} {v}")
    print()
    print("  CRITERIO DE ENCENDIDO: " + ("CUMPLE" if s["cumple"] else "NO CUMPLE"))
    for k, v in s["partes_del_criterio"].items():
        print(f"    {'si' if v else 'NO'}  {k}")


def main(argv=None) -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--repo", default=str(RAIZ_DEL_CODIGO))
    a.add_argument("--status", required=True)
    a.add_argument("--calendario", required=True)
    a.add_argument("--desde", default="2026-10-20")
    a.add_argument("--hasta", default=None, help="ultimo dia de mercado (sin el: todos)")
    a.add_argument("--rondas", type=int, default=3,
                   help="el horizonte: rondas principales tras cada compra (las dos igual)")
    a.add_argument("--json", action="store_true")
    args = a.parse_args(argv)
    datos = leer_todo(args.repo, args.status, args.calendario)
    r = simular(datos, args.desde, args.hasta, rondas=max(1, args.rondas))
    s = resumen(r)
    if args.json:
        print(json.dumps({"resumen": s, **r}, ensure_ascii=False, indent=1, default=str))
    else:
        pintar(r, s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
