"""
LA RONDA DE LA MAÑANA (12/10/2026)

POR QUE EXISTE

    Lo pidió el dueño el 12/10: «cada día, revisar quiénes están nuevos
    en el mercado, leer sus noticias y pujar por todos los que se pueda
    si van a subir». Es lo que hacen Pollo17 y Luismi (E28: ~2-2,5 M a
    la semana): compran al Computer a quien SUBE (E1), tiran de la
    deuda entre jornadas y se lo revenden al Computer a los pocos días,
    liquidando antes de cada jornada. A Pepe la reventa le cabe en la
    caja libre, y la caja libre casi nunca llega: no lo hacemos nunca.

LA REGLA

    1. A quién: del Computer, no nuestro, sin puja nuestra, no vetado ni
       protegido por el gestor, estado «ok» (las noticias solo como
       guardia, E4: ni lesionados, ni dudas, ni sancionados, ni lo que no
       se sepa), subiendo de verdad (`priceIncrement` de al menos la
       `la_subida_minima` de su tramo de precio, E1 y la medida del 12/10:
       un tic de +10.000 no basta) y que juega y puntúa (3 partidos o más
       y 3 puntos por partido o más). Primero el que más sube en
       proporción a su precio.
    2. Cuánto: precio + 1 % redondeado a miles (E9: sin pelear la
       subasta). Como mucho `TOPE_POR_VIAJE` por jugador; todo lo de la
       ronda (pujas vivas + lo comprado, a lo pagado) como mucho
       `TOPE_TOTAL` (sin tope: «se ejecuta toda la deuda»); y nunca más
       que `maximumBid` - `RESERVA` (que ya descuenta las pujas vivas).
    3. Cuándo: en CADA vuelta (el dueño, 12/10: «revisión cada ciclo,
       que para eso está 24/7») salvo en la zona de silencio, y solo si
       la jornada está a `HORAS_SIN_COMPRAR` o más. Sin calendario, no
       compra.
    4. Salida (solo lo del libro y lo que tenemos): se publica a su valor;
       se acepta la oferta del Computer con beneficio (pagado + 1 %); el
       primer día que baja (E3), a pagado - 2 %; a menos de
       `HORAS_LIQUIDAR` de la jornada, a pagado - 7 %; a menos de
       `HORAS_SOLVENCIA`, lo que ofrezca (en rojo al empezar la jornada
       se hacen 0 puntos). Con una ronda jugándose
       (`la_proxima_jornada.jornada_en_curso`) no se acepta ninguna
       oferta, solo se publica: el que se vende con su partido por jugar
       deja de puntuar para nosotros. Las horas a la jornada cuentan
       hasta el próximo cierre de Biwenger, aplazados incluidos (el
       Levante-Athletic de la J6, el 21/10).

QUE NO HACE

    No compra a rivales (salvo, con `ENV_PUERTA`, a los que piden su
    valor: ver LA PUERTA), no sube pujas, no vende a nadie que no haya
    comprado ella (lo apunta en `LIBRO`) ni a un protegido del gestor.

    Con `ENV_CARTERA` (LA CARTERA, 16/10) cambian 2, 3 y 4: puja para
    ganar a los que suben, cerca de la jornada compra solo con caja, y
    aguanta lo que sube en vez de revenderlo antes de la jornada.

    Con `ENV_SOLO_LO_QUE_PAGA` (LA RONDA, SOLO LO QUE PAGA, 28/10)
    cambian 1 y 2 para los del Computer: solo el que pide menos de 1 M,
    sube hoy el 2 % o más y a 64 h o más de la jornada, a la prima de la
    cartera. A los managers y la salida, igual.

    Con `ENV_NO_PISA_EL_CIERRE` (LA RONDA NO PISA EL CIERRE, 16/12)
    cambia 3: la puja que se resolveria dentro de las 64 h del cierre
    solo se pone si deja la caja en el objetivo del cierre.

    Con `ENV_SEGUNDA` (LA PUJA SEGUN LA SEGUNDA, 23/12) cambia 2 para los
    del Computer: la puja de siempre es el maximo y la puja rival esperada
    (`src/gestor/la_segunda_puja.py`) decide no pujar; con
    `ENV_SEGUNDA_BAJA`, tambien lo minimo o por encima de su p75. Con
    `ENV_SEGUNDA_EN_SOMBRA`, solo lo apunta.

    Nace APAGADA: `BORDALAS_LA_RONDA_DE_LA_MANANA`. Nunca lanza.
"""

from __future__ import annotations

import json
import math
import os

from datetime import datetime, timezone
from pathlib import Path

from src.actions.los_chollos import (
    CALENDARIO, MINUTOS_ULTIMA_VUELTA, _int, _puede_escribir, horas_a_la_jornada,
)


ENV = "BORDALAS_LA_RONDA_DE_LA_MANANA"
RAIZ = Path(__file__).parents[2]
LIBRO = RAIZ / "data" / "trading" / "la_ronda.json"

TOPE_POR_VIAJE = 3_000_000
TOPE_TOTAL = None                # el dueño (12/10): «se ejecuta toda la deuda»; manda maximumBid - RESERVA
RESERVA = 1_000_000             # lo que se deja sin tocar de `maximumBid`
HORAS_SIN_COMPRAR = 40           # lo comprado tiene que recibir al menos una oferta del Computer (en el reset) antes de la jornada
HORAS_LIQUIDAR = 36
HORAS_SOLVENCIA = 20
SUBE = 1.01                     # la puja (E9) y el beneficio mínimo
BAJA = 0.98                     # el primer día que baja (E3)
LIQUIDA = 0.93                  # cerca de la jornada
PUNTOS_POR_PARTIDO = 3.0
PARTIDOS_MINIMOS = 3

# LA SUBIDA MÍNIMA (12/10/2026). Medido sobre
# data/autopilot/price_history.json (n = 7.286 días-jugador, 398 jugadores,
# 55 días, estable en las dos mitades): de 1 M para arriba, un solo tic de
# +10.000 sigue subiendo solo el 70,5 % de las veces (n = 1.154) y a 7
# días la mediana es -0,95 %; +20.000 sigue el 90,5 % (+1,9 %), +30-50 mil
# el 97,4 %. Dentro de cada tramo de precio, el tercio de abajo por % de
# subida sigue el 77-82 % y el de arriba el 96-100 %: los cortes por
# tramo son de esa misma medida. Se sigue ordenando por sube/precio (E1,
# n = 191 viajes; E28).
#   (hasta este precio, sin incluir; % del precio; mínimo en euros)
TRAMOS_DE_SUBIDA = (
    (1_000_000, 0.031, 0),
    (3_000_000, 0.011, 20_000),
    (6_000_000, 0.005, 20_000),
    (None, 0.0045, 20_000),
)


def activa() -> bool:
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# LA PUERTA, A PRECIO DE MERCADO (16/10/2026)
#
#     El dueño, 16/10 noche: «Pollo nos sigue ganando pujas… sigue
#     distanciándose en patrimonio… ponlo en marcha ya». Lo que sube ese
#     día no estaba en el Computer: estaba en las listas de los managers
#     (Álvaro Núñez +3,7 %/día pidiendo 1.080.000 por 1.070.000 de valor;
#     Freeman +4 %/día pidiendo 1.992.000 por 2.000.000). La puerta se
#     cerró en septiembre con datos (EL-PUESTO-DE-MANDO: pedían +14,5 % de
#     media y salía -13,2 %); el ÚNICO grupo en verde era el de los que
#     piden su valor (+-3 %: n=10, +2,6 %). Se abre solo para ese grupo:
#     piden como mucho su valor + `PRIMA_DEL_MANAGER`, y pasan las mismas
#     reglas de la ronda (sube de verdad, está bien, juega). La puja va a
#     nombre del vendedor (`vendedor`); el resto, igual que con el
#     Computer. Nace APAGADA: `ENV_PUERTA`.
#
#     17/10 (laboratorio verificado): solo si piden como mucho su valor
#     + 2 % (si sube y pide <= 2 %: +9,2 % de media con la salida de la
#     cartera, n=36; pidiendo 10-20 %, -14,9 %). Y cada oferta se apunta
#     en `LIBRO_PUERTA`: se gane o no (eso lo dice el libro de pujas), hay
#     que saber cuantas acepta cada manager antes de darla por buena.
ENV_PUERTA = "BORDALAS_LA_PUERTA_A_PRECIO_DE_MERCADO"
PRIMA_DEL_MANAGER = 0.02
LIBRO_PUERTA = RAIZ / "data" / "trading" / "la_puerta.jsonl"


def la_puerta_abierta() -> bool:
    try:
        return str(os.environ.get(ENV_PUERTA, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def los_de_managers(de_managers, fichas, veto=frozenset()) -> tuple:
    """
    De lo que venden los managers, lo que piden a su precio de mercado
    (como mucho su valor + `PRIMA_DEL_MANAGER`): ({pid: lo que piden},
    {pid: vendedor}). El valor es el de la ficha del catálogo; sin valor
    o sin vendedor, fuera. Pura. Nunca lanza.
    """

    piden, vendedores = {}, {}
    try:
        for pid, v in (de_managers or {}).items():
            pid = _int(pid)
            if pid is None or pid in (veto or ()) or not isinstance(v, dict):
                continue
            pide = _int(v.get("precio"), 0) or 0
            valor = _int((fichas.get(pid) or {}).get("price"), 0) or 0
            vendedor = _int(v.get("vendedor"))
            if pide <= 0 or valor <= 0 or vendedor is None:
                continue
            if pide > valor * (1 + PRIMA_DEL_MANAGER):
                continue
            piden[pid] = pide
            vendedores[pid] = vendedor
    except Exception:                               # noqa: BLE001
        return {}, {}
    return piden, vendedores


# LA CARTERA (16/10/2026)
#
#     El dueño, 16/10 noche: «Hazlo ya. Que se revaloricen, la misma
#     estrategia que ellos». Medido sobre el tablón (10/08 a 16/10, 855
#     eventos): Pollo17 pasó de 52,9 M a 103,3 M y +46,1 M son la subida de
#     precio de una plantilla de ~20 jugadores que compra cuando suben y
#     AGUANTA (sus viajes de más de 7 días: n=32, +18,68 M, el 86 %; los de
#     3 días o menos, +1,03 M). Pepe, revendiendo antes de cada jornada:
#     n=42, -2,84 M. Y las subastas de los que suben tienen rival: la liga
#     las gana a +8,1 % de mediana (+7,2 % si sube 0,5-2 %, +10,4 % si 2-4 %,
#     +20,9 % si más), Pollo17 a +7,4 %; a +1 % perdimos las 20.
#
#     Con `ENV_CARTERA` la ronda:
#       1. AGUANTA mientras sube (`priceIncrement` > 0): publicado, para
#          que llegue la oferta del Computer, pero no se cobra. El primer
#          día que no sube se vende a lo que ofrezca el Computer desde el
#          97 % de su valor (simulado sobre todas las señales: +4,8 % de
#          mediana por viaje frente a +1,9 % revendiendo antes de la
#          jornada; Pollo17 vende en un día de bajada en 47 de 64). Sin
#          liquidar por la jornada: la caja de la jornada la cuadra
#          `el_cierre_de_la_jornada`, que vende lo justo de lo que no juega.
#       2. PUJA PARA GANAR en el Computer, con la prima de su TRAMO DE
#          PRECIO (`PRIMAS_DE_LA_CARTERA`), la que se recupera en las
#          subastas reales al alza (verificado, n=108, 21/08-16/10): por
#          debajo de 1 M, +12 % da +6,3 % a 7 días; de 1 a 3 M, +4 % da
#          +2,5 % (+8 % ya da -0,6 % y +10 %, -2,8 %); de 3 M para arriba
#          ni +4 % se recupera, y la ronda no pasa de `TOPE_POR_VIAJE`.
#          Terminada en 9.900 (`TERMINACION`; Pollo17 termina en 7.000:
#          79 de sus 85 ganadas). A los managers, lo que piden + 1 % (no
#          es subasta).
#       3. Cerca de la jornada (menos de `HORAS_SIN_COMPRAR`) no compra,
#          como siempre: lo que se gana en el último reset no se puede
#          vender antes de empezarla (revisión del 16/10: comprar ahí «con
#          caja» gastaba dos veces la caja que los chollos ya habían
#          pujado en la misma vuelta).
#       4. Como mucho `MAXIMO_EN_PLANTILLA` entre plantilla y pujas vivas;
#          la prima nunca saca de `TOPE_POR_VIAJE` a quien cabe a + 1 %.
#       5. EL COLCHÓN (revisión del 16/10): la deuda no la limita
#          `maximumBid` (13-17 M) sino lo que se puede devolver antes de la
#          jornada. Cada puja tiene que caber en: saldo - TODAS las pujas
#          vivas + `LIQUIDA_CARTERA` x (valor de lo que la ronda tiene y de
#          lo que puja) >= 0. Si hubiera que venderlo todo al 92 % de su
#          valor, se empieza la jornada en positivo.
#       6. La prima solo a `HORAS_PRIMA` o más de la jornada: lo que se
#          gana después de eso se revende al día siguiente (sin tiempo de
#          que la subida pague la prima); ahí, precio + 1 %.
#     Nace APAGADA: `ENV_CARTERA`.
ENV_CARTERA = "BORDALAS_LA_CARTERA"
MAXIMO_EN_PLANTILLA = 20
LIQUIDA_CARTERA = 0.92          # a lo que se cuenta lo de la cartera si hubiera que venderlo ya
HORAS_PRIMA = 64
# LA TERMINACIÓN (17/10, laboratorio verificado): en 9.900, no en 9.000.
# De las 186 pujas rivales más altas ninguna acaba entre 9.901 y 9.999, y
# 12 de 404 visibles acaban entre 9.001 y 9.900 (Manzagool 9.180/9.190,
# DiosMande 9.009/9.099). En las 109 subastas al alza con rival: con el
# precio exacto se ganan 6, con 9.900 se ganan 24.
TERMINACION = 9_900
VENDE_SI_BAJA = 0.97
#   (hasta este precio, sin incluir; prima sobre el precio)
PRIMAS_DE_LA_CARTERA = (
    (1_000_000, 0.12),
    (3_000_000, 0.04),
    (None, 0.01),
)

# LAS PRIMAS MEDIDAS (24/11/2026, laboratorio del martes)
#
#     Repeticion de las 123 subastas del Computer de jugadores que SUBIAN
#     (69 dias de mercado, 17/09-21/11; el escaparate de cada dia, el
#     libro de lo nuevo de cada reset, board_events y price_history), con la
#     venta de la cartera (aguanta mientras sube, vende el primer dia que
#     no sube) y ganando solo si la puja supera a la del rival que se lo
#     llevo. Beneficio total por tramo y prima:
#
#         <1 M  (26):  +1 % 2,93 M | +4 % 4,00 | +6 % 4,48 | +9 % 4,28 | +12 % 3,89
#         1-3 M (43):  +1 % 2,57 M | +4 % 1,11 | +6 % 0,17 | +9 % -0,53 | +12 % 0,04
#         >=3 M (54):  +1 % 2,44 M | +4 % 0,84 | +6 % -2,02 | +9 % -4,66
#
#     Los disputados no compensan: quien paga mas por ellos pierde. Con
#     `ENV_PRIMAS_MEDIDAS` la cartera (y la rotacion, que usa la misma
#     funcion) puja +6 % por debajo de 1 M y +1 % en el resto, en vez de
#     +12 % / +4 % / +1 %. Todo lo demas igual (la prima solo a
#     `HORAS_PRIMA` o mas de la jornada, en 9.900, tope por viaje).
#     Nace APAGADA.
ENV_PRIMAS_MEDIDAS = "BORDALAS_LAS_PRIMAS_MEDIDAS"
PRIMAS_MEDIDAS = (
    (1_000_000, 0.06),
    (3_000_000, 0.01),
    (None, 0.01),
)


def las_primas_medidas_activas() -> bool:
    try:
        return str(os.environ.get(ENV_PRIMAS_MEDIDAS, "")).strip().lower() in {
            "1", "true", "si", "sí", "yes", "on"}
    except Exception:                               # noqa: BLE001
        return False


def las_primas():
    """La tabla de primas por tramo de precio: la medida con
    `ENV_PRIMAS_MEDIDAS`, la de siempre sin el. Nunca lanza."""
    try:
        return PRIMAS_MEDIDAS if las_primas_medidas_activas() else PRIMAS_DE_LA_CARTERA
    except Exception:                               # noqa: BLE001
        return PRIMAS_DE_LA_CARTERA


def la_cartera_activa() -> bool:
    try:
        return str(os.environ.get(ENV_CARTERA, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# CUALQUIER SUBIDA (02/12/2026, plan del patrimonio con dos escepticos)
#
#     El tramo de 1-3 M que sube es donde la liga gana dinero (compras al
#     Computer que subian, desde el 01/10: +17,1 M sobre 74 M, +23 %) y
#     los rivales se llevaron 32 de los 40 jugadores-dia; la ronda gano 4.
#     Simulacion de cartera sobre el historico (04/10-02/12, 300 sorteos
#     de ofertas U(0,95-1,05)): quitar la subida minima por tramo es lo que
#     mas pesa (A +2,8 -> +4,6 M); los escepticos la recortan a +0,02 a
#     +0,07 M/semana en produccion (dos operaciones, Loureiro y Drkusic,
#     hacen el 70 %), pero el SIGNO aguanta en las dos mitades, sin esas
#     dos y con las pujas rivales un 1 % mas altas. Por encima de 3 M la
#     subida minima SI acierta (los frenados le dejaron -8,0 M al rival):
#     ahi no se toca.
#
#     Con `ENV_CUALQUIER_SUBIDA`, en `decidir`:
#       1. Por debajo de `TOPE_POR_VIAJE` (por el valor de hoy) basta con
#          que suba (`priceIncrement` > 0). De 3 M para arriba, la
#          subida minima de siempre. Todo lo demas igual: estado ok,
#          juega, tope, colchon, hueco, 40 h, primas.
#       2. EL RESET EN RONDA PARTIDA (el esceptico del riesgo, 02/12;
#          acotada el 03/12): no se puja si el reset de las 07:00 que
#          resuelve la puja cae dentro de una ronda PARTIDA en juego
#          (adelantados o aplazados): la liga las juega con
#          `rollingLockout` (01/12) y no se sabe cuando mira Biwenger la
#          caja. En una ronda ENTERA si se puja, como siempre: Biwenger
#          mira la caja al primer partido, 51 de 108 pujas del libro de
#          pujas se resolvieron con una ronda en juego sin castigo, y los
#          rivales compran sobre todo de sabado a lunes. En duda (None),
#          no se puja. Vale para TODAS las compras de la ronda con el
#          interruptor.
#       3. SOLO CON CAJA (03/12, el esceptico del encendido acelerado):
#          si la proxima ronda es PARTIDA (la J8 aplazada del mie 09/12) o
#          falta menos de `HORAS_PRIMA` (64 h) para la proxima, la ronda
#          solo puja lo que paga la caja: saldo - todas las pujas vivas -
#          lo pujado en esta vuelta >= la puja. Asi lo comprado de sabado a
#          lunes antes de un aplazado no hay que venderlo en las 43 h que
#          quedan tras la jornada (el cierre no vende con una ronda en
#          juego), y entre 40 y 64 h el cierre no vende para pagar pujas
#          que podria retirar (el choque 1). Lejos de una ronda entera, el
#          colchon de siempre. Sin saber si es partida, solo con caja.
#     `la_subida_minima` no se toca: la usan la mejora y la subasta.
#     Nace APAGADA.
ENV_CUALQUIER_SUBIDA = "BORDALAS_CUALQUIER_SUBIDA"
PARTIDOS_DE_UNA_RONDA = 5       # menos, o aparte: una ronda partida (como en la rotacion)


def cualquier_subida_activa() -> bool:
    try:
        return str(os.environ.get(ENV_CUALQUIER_SUBIDA, "")).strip().lower() in {
            "1", "true", "si", "sí", "yes", "on"}
    except Exception:                               # noqa: BLE001
        return False


def el_reset_cae_en_ronda(ahora, calendario=None):
    """
    True si el proximo reset de las 07:00 de Madrid (el que resuelve una
    puja de ahora) cae dentro de una ronda PARTIDA en juego: una de
    adelantados o aplazados (`aparte`, o con menos de
    `PARTIDOS_DE_UNA_RONDA` partidos), del primer partido a 3 h despues
    del ultimo. Son las que la liga juega con `rollingLockout` (01/12) y
    no sabemos cuando mira Biwenger la caja. False si cae fuera de ronda o
    dentro de una ronda ENTERA (03/12/2026: ahi Biwenger mira la caja al
    primer partido; los rivales cierran en rojo a mitad de ronda sin
    castigo -Luismi 77 de 93 dias- y es cuando mas compran: el 60 % de los
    viajes de Luismi se compran de sabado a lunes). None si no se puede
    saber. Nunca lanza.
    """
    try:
        from src.actions.la_rotacion import los_resets
        from src.analysis.la_proxima_jornada import MARGEN_FINAL, las_rondas

        if not isinstance(ahora, datetime):
            return None
        _, proximo = los_resets(ahora)
        # `ahora`: LA FASE DE LA J23 (12/12/2026); apagada, se ignora.
        rondas = las_rondas(calendario if calendario is not None else CALENDARIO, ahora)
        if not rondas:
            return None
        for r in rondas:
            if r["inicio"] <= proximo <= r["fin"] + MARGEN_FINAL:
                if r.get("aparte") or (_int(r.get("partidos"), 0) or 0) < PARTIDOS_DE_UNA_RONDA:
                    return True
        return False
    except Exception:                               # noqa: BLE001
        return None


def la_proxima_ronda_es_partida(ahora, calendario=None):
    """
    True si la proxima ronda que no ha empezado (la que pone el plazo de
    la caja) es PARTIDA: de adelantados o aplazados (`aparte`, o con menos
    de `PARTIDOS_DE_UNA_RONDA` partidos). False si es una ronda entera.
    None si no se puede saber. Nunca lanza.
    """
    try:
        from src.analysis.la_proxima_jornada import las_rondas

        if not isinstance(ahora, datetime):
            return None
        # `ahora`: LA FASE DE LA J23 (12/12/2026); apagada, se ignora.
        rondas = las_rondas(calendario if calendario is not None else CALENDARIO, ahora)
        futuras = sorted((r for r in rondas if r["inicio"] > ahora), key=lambda r: r["inicio"])
        if not futuras:
            return None
        r = futuras[0]
        return bool(r.get("aparte") or (_int(r.get("partidos"), 0) or 0) < PARTIDOS_DE_UNA_RONDA)
    except Exception:                               # noqa: BLE001
        return None


def la_caja_libre(saldo, nuestras_pujas):
    """
    Lo que paga la caja sin vender a nadie: saldo - todas nuestras pujas
    vivas (las de `nuestras_pujas` que son un dict con `amount`). None sin
    saldo o con basura. La usan SOLO CON CAJA y LA RONDA NO PISA EL
    CIERRE: un solo calculo. Pura. Nunca lanza.
    """
    try:
        return None if _int(saldo) is None else _int(saldo) - sum(
            _int((p or {}).get("amount"), 0) or 0 for p in (nuestras_pujas or {}).values()
            if isinstance(p, dict))
    except Exception:                               # noqa: BLE001
        return None


# LA RONDA NO PISA EL CIERRE (16/12/2026, V4; nace APAGADA)
#
#     El mie 16/12 a las 07:26 (78,6 h de la J17) la ronda pujo 1.429.900
#     por Ruibal: en su foto el saldo era -3.347.451 y, tras vender a
#     Cabrera en la misma vuelta, 1.508.549. La puja se resolvia el jue
#     17/12 a las 07:00, a 55 h del primer partido: DENTRO de las 64 h del
#     cierre (`el_cierre_de_la_jornada.HORAS_CIERRE`), con saldo - pujas en
#     78.649, por debajo del millon que deja el cierre con
#     `el_cierre_de_la_jornada.ENV_COLCHON`. Ganada, el cierre habria vendido
#     a un titular (Isi) para volver al millon. El gestor la quito a mano
#     (no_pujar). La ronda miraba la hora de la PUJA (`HORAS_SIN_COMPRAR`,
#     `HORAS_PRIMA`); lo que pisa al cierre es la hora en que se RESUELVE.
#
#     Con `ENV_NO_PISA_EL_CIERRE`, en `decidir`:
#       1. LA HORA QUE MANDA es la del proximo reset de las 07:00 de Madrid
#          (`la_rotacion.los_resets`), el que resuelve una puja de ahora.
#          Si cae a `HORAS_CIERRE` (64 h) o menos del primer partido de la
#          primera ronda que empieza despues (`la_ventana_del_cierre`, con
#          las rondas de `la_proxima_jornada.las_rondas`, las del cierre:
#          una jornada entera, un adelantado, un aplazado o una fase), la
#          puja esta DENTRO de la ventana del cierre.
#       2. DENTRO, solo se puja si la caja queda en el objetivo del cierre:
#          saldo - todas las pujas vivas - lo pujado en esta vuelta - esta
#          puja >= `el_objetivo_del_cierre` (`COLCHON_DEL_CIERRE`, 1 M, con
#          el colchon del cierre puesto; 0 sin el). Sin saldo, no se puja.
#          LO PUJADO EN ESTA VUELTA (segunda revision, 17/12/2026) es lo de
#          la ronda en este `decidir` y lo que pujaron ANTES en la misma
#          vuelta la cesta del reset, el BUY de V10, el carril, la orden del
#          gestor y los chollos (`lo_pujado_antes_de_la_ronda`, que v10 le
#          pasa a `correr`): la foto es la del principio de la vuelta y no lo
#          trae. Antes solo se contaba lo de la ronda. Rehecho en la
#          revision para la vuelta de las 04:50 del jue 17/12 (55 h a la
#          J17): con 2,5 M de caja, si los chollos pujaban 1,4 M, la ronda
#          seguia viendo 2,5 M y pujaba 1,43 M mas; ganadas las dos, la caja
#          del cierre quedaba en -330.000. La orden, si ya la cuenta LA CAJA
#          VE LA ORDEN (en las pujas vivas), no se cuenta dos veces.
#          TERCERA MIRADA (18/12/2026): la cesta, por jugador y solo lo que
#          no este ya en las pujas vivas (con LA SUBASTA EN EL COLCHON ya va
#          en la foto de la ronda y se contaba dos veces: con 3 M, la cesta
#          a 400.000 y la ronda a 1.569.900 la caja quedaba en 1.030.100 y
#          la ronda veia 630.100 y no pujaba), y contando tambien lo que
#          revento al mandarse (un timeout pudo entrar). Y la puja del motor
#          viejo (`run_cycle`, AUTOPILOT o COMPETITIVE), por la foto de
#          `post_action` (la de la hucha), de la misma manera.
#       3. Sin reloj (sin calendario, sin reset, sin ronda por delante o
#          con basura), no se compra.
#       4. FUERA de la ventana, nada cambia.
#     La salida lo dice (`no_pisa_el_cierre`: reset, horas, objetivo, caja,
#     frenadas y una frase) y, si por esto no se hace nada, el motivo de la
#     ronda es `NO_PISA_EL_CIERRE`. En el libro de la ronda el freno de cada
#     frenado es `NO_PISA_EL_CIERRE` (sin reloj, el corte
#     `NO_PISA_SIN_RELOJ`).
#
#     COMO CONVIVE CON LO QUE YA HABIA (sin reglas dobles)
#       · `HORAS_SIN_COMPRAR` (40 h desde AHORA): igual; a menos de 40 h la
#         ronda no compra. Esto mira el tramo de 40 a ~88 h, el de las pujas
#         que se resuelven ya dentro de las 64 h.
#       · `HORAS_PRIMA` (64 h desde AHORA): cuanto se puja no cambia; esto
#         solo deja o no deja poner la puja.
#       · SOLO CON CAJA (regla 3 de `ENV_CUALQUIER_SUBIDA`, apagada en
#         produccion): la misma caja (`la_caja_libre`), pero con la hora de
#         AHORA y objetivo 0. Con los dos puestos va primero SOLO CON CAJA
#         (su freno se ve igual que hoy) y despues esto, que ademas pide el
#         objetivo del cierre; su clausula de la ronda partida sigue siendo
#         solo suya.
#       · EL COLCHON de la cartera (saldo - pujas + 92 % de la cartera >= 0)
#         sigue detras, igual.
#
#     LO QUE NO CUBRE: las pujas a credito que se resuelven FUERA de la
#     ventana pasan igual (a proposito). Asi entraron Guido (163) e Isi
#     (5069), ganadas el 12/12 a 175 h de la J17, y Ciss (24326), el 15/12 a
#     103 h: 8.299.700 que dejaron el saldo en -3.347.451 y obligaron a
#     vender a Cabrera (11800, titular) el 16/12. Con esto puesto se habria
#     vendido igual. Contra eso estan el colchon del cierre y los limites de
#     la cartera (`scripts/la_ronda_no_pisa_el_cierre.py`, `a_credito_fuera`).
#     Apagado, `correr` no le pasa nada a `decidir` y todo es lo de antes
#     byte a byte.
#
#     LA J18 (revision del 26/12/2026), lo mismo con fechas: primer partido
#     el sab 02/01 a las 14:00. Lo que puje la ronda desde el reset del mar
#     29/12 hasta el del mie 30/12 (07:00) se resuelve en ese reset del 30/12,
#     a 79 h: FUERA, pasa a credito igual (con LA CARTERA cada puja solo
#     gasta del colchon puja - `LIQUIDA_CARTERA` x valor; con el hueco de 3 y
#     `TOPE_POR_VIAJE`, hasta unos 9 M). Se resuelve 15 h antes de que abra
#     la ventana del cierre (mie 30/12 22:00), y el cierre solo tiene las
#     ofertas de los resets del 31/12, el 01/01 y el 02/01 para cuadrarlo.
#     Encenderlo el 29/12 NO protege la J18 de ese dia: la primera puja que
#     esto puede frenar es la que se pone despues del reset del 30/12 (se
#     resuelve el 31/12, a 55 h). Medido en el arbol de la V6 (revision del
#     26/12, saldo 1.479.549, LA CARTERA, hueco de 3): el 29/12 la ronda
#     puede pujar unos 6,6 M (tres pujas) sin que nada la frene; ganadas,
#     el saldo queda en unos -4,85 M tras el reset del 30/12.
#     Pedir la caja tambien a la puja que se resuelve en el ultimo reset
#     antes de la ventana (`HORAS_CIERRE` + 24, 88 h) seria una pieza
#     aparte, con su revision y su prueba (el borde de 88 h y el 29/12 ->
#     30/12 a 79 h): cambia como puja la ronda un dia mas en cada jornada.
#     HASTA ENTONCES, EL FRENO DEL 29/12 ES A MANO (mirar lo que puje la
#     ronda no es un freno): ese dia la orden del gestor pone en `no_pujar`
#     lo que puje la ronda (o, tras el reset de las 07:00, los del mercado
#     del Computer de ese dia): la orden retira la puja viva en la vuelta
#     siguiente (CANCELAR_PUJA, como con Ruibal el 16/12) y la ronda no
#     puja a los vetados (`vetados()` en `correr`). Tiene que estar hecho
#     antes del reset del mie 30/12 a las 07:00, y se quita el 30/12.
#
#     LA CAJA ES LA DE LA FOTO (limite conocido, del lado prudente): la caja
#     del cierre sale de la foto del principio de la vuelta. Las pujas que se
#     retiran en esa misma vuelta antes de la ronda no devuelven caja: las
#     de la revision de las pujas vivas (`BORDALAS_REVISA_LAS_PUJAS_VIVAS`)
#     y las que cancela la orden mientras LA CAJA VE LA ORDEN siga apagado.
#     La ronda puede frenar una puja que cabia; no deja pasar por esto una
#     que no cabe. Arreglo posible, en otra version: pasar a `correr` las
#     retiradas de la revision (como `de_esta_vuelta`) y quitarlas de
#     `nuestras_pujas` solo para `la_caja_libre`.
#
#     AL ENCENDERLO (nace apagado; esto es para el commit que lo encienda):
#       1. En UN commit, sobre el ultimo main: la linea
#          `BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE: "1"` en el YAML de
#          produccion y, en `test_la_ronda_no_pisa_el_cierre_v1`,
#          `test_nace_apagado_no_va_en_el_yaml` pasa a
#          `test_encendido_va_en_el_yaml` con `assert ENV in yaml` (como el
#          colchon del cierre en `test_el_cierre_deja_el_colchon_v1`). La
#          verja corre en cada vuelta de produccion ANTES de V10 y del
#          cierre, y su paso no lleva `continue-on-error`: si solo cambia el
#          YAML, sale roja y la vuelta no corre ni V10, ni el cierre, ni el
#          once. El comentario de la linea en el YAML nombra el interruptor
#          (como el del colchon): si no, su marcha atras («quitar esta
#          linea») deja la prueba roja y para la vuelta de la misma manera
#          (la trampa que tenia la sombra de la puja segun la segunda hasta
#          la revision de la V6).
#       2. En ESE arbol (el YAML y la prueba ya cambiados): la verja entera
#          SIN `--con` (`--con` no lo caza: no toca el YAML) y, lo ultimo,
#          `python scripts/run_validation_gate.py --paso-0`, con
#          `config/paso_0.json` en el mismo commit. Cualquier paso 0 anterior
#          a la V6 que ya lo liste entre los probados no vale: ni el del
#          23/12 (10:32) ni el del 26/12 (11:54) que hay hoy en
#          `config/paso_0.json`, hecho en main antes de juntar la V6, que
#          cambio esta ronda (la otra pasada, `frena` en `apuntar_la_ronda`,
#          `_no_se_vende(ahora)`). La guardia del paso 0 solo mira el nombre.
#       3. El YAML, la prueba y `config/paso_0.json`, por nombre (nunca
#          `add -A`, nunca `data/`).
ENV_NO_PISA_EL_CIERRE = "BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE"


def no_pisa_el_cierre_activo() -> bool:
    try:
        return str(os.environ.get(ENV_NO_PISA_EL_CIERRE, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def la_ventana_del_cierre(ahora, calendario=None) -> dict:
    """
    Donde se RESUELVE una puja puesta `ahora`, frente a la ventana del
    cierre:

        reset   el proximo reset de las 07:00 de Madrid (ISO, UTC)
        ronda   la primera ronda que empieza despues de ese reset
                ({"jornada", "inicio" ISO, "aparte"})
        horas   del reset al primer partido de esa ronda
        dentro  True si 0 < horas <= `HORAS_CIERRE`; False si no; None
                si no se sabe (sin calendario, sin ronda por delante,
                basura)

    `calendario`: un dict ya leido o una ruta (por defecto el de los
    chollos). Nunca lanza.
    """
    salida = {"reset": None, "ronda": None, "horas": None, "dentro": None}
    try:
        from src.actions.el_cierre_de_la_jornada import HORAS_CIERRE
        from src.actions.la_rotacion import los_resets
        from src.analysis.la_proxima_jornada import las_rondas

        if not isinstance(ahora, datetime):
            return salida
        _, reset = los_resets(ahora)
        salida["reset"] = reset.isoformat()
        # `ahora`: LA FASE DE LA J23 (12/12/2026); apagada, se ignora.
        rondas = las_rondas(calendario if calendario is not None else CALENDARIO, ahora)
        futuras = sorted((r for r in rondas if r["inicio"] > reset), key=lambda r: r["inicio"])
        if not futuras:
            return salida
        r = futuras[0]
        horas = (r["inicio"] - reset).total_seconds() / 3600
        salida["ronda"] = {"jornada": r.get("jornada"), "inicio": r["inicio"].isoformat(),
                           "aparte": bool(r.get("aparte"))}
        salida["horas"] = round(horas, 2)
        salida["dentro"] = bool(0 < horas <= HORAS_CIERRE)
        return salida
    except Exception:                               # noqa: BLE001
        return {"reset": None, "ronda": None, "horas": None, "dentro": None}


def el_objetivo_del_cierre() -> int:
    """
    La caja que persigue el cierre al primer partido: `COLCHON_DEL_CIERRE`
    con `el_cierre_de_la_jornada.ENV_COLCHON` puesto, 0 sin el (se lee al
    llamarse, en el cierre). Si no se puede saber, el millon (lo prudente).
    Nunca lanza.
    """
    try:
        from src.actions.el_cierre_de_la_jornada import COLCHON_DEL_CIERRE, el_colchon_activo

        return int(COLCHON_DEL_CIERRE) if el_colchon_activo() else 0
    except Exception:                               # noqa: BLE001
        return 1_000_000                            # = el_cierre_de_la_jornada.COLCHON_DEL_CIERRE


def lo_pujado_antes_de_la_ronda(*, subasta=None, buy=None, carril=None,
                                orden=None, chollos=None) -> dict:
    """
    LA RONDA NO PISA EL CIERRE, LO DE ESTA VUELTA (segunda revision,
    17/12/2026). Lo que `v10_full_autonomous_live` le pasa a `correr`: lo
    que ya pujaron en esta vuelta, antes de la ronda, la cesta del reset
    (`subasta`), el BUY de V10 (`buy`, solo el que escribio), el carril, la
    orden del gestor y los chollos (sus `hechas`). Se cuenta como lo cuenta
    la hucha (`la_hucha.lo_pujado_en`, `lo_pujado_por_el_carril`,
    `lo_pujado_por_el_buy`): cada puja que pudo entrar, menos la que
    sustituye.

    Apagado, {} (la llamada de siempre). Encendido,
    {"lo_pujado_antes": {"orden": int, "otros": int, "cesta": {jugador:
    importe}}}: la orden aparte, porque con LA CAJA VE LA ORDEN ya va en las
    pujas vivas; y la cesta por jugador (tercera mirada, 18/12/2026),
    porque con LA SUBASTA EN EL COLCHON ya va en la foto de la ronda como
    puja viva nuestra (`v10._reservar_lo_pujado`): `correr` solo cuenta de
    cada jugador lo que no esta ya en las pujas vivas (`_lo_de_antes`). De
    la cesta cuenta lo que salio en `sent` y lo que revento al mandarse
    (`failed`, con el importe del plan, `bids`): un timeout despues del POST
    pudo entrar, como cuentan `la_hucha._quiza_entro` y
    `la_subasta_en_el_colchon.la_reserva`. Una por jugador, la mayor
    (Biwenger deja una); la que no trae jugador legible, entera en
    `otros`. Nunca lanza: lo que no se puede leer cuenta 0.
    """
    try:
        if not no_pisa_el_cierre_activo():
            return {}
    except Exception:                               # noqa: BLE001
        return {}

    def _seguro(cuenta):
        try:
            return max(0, int(cuenta() or 0))
        except Exception:                           # noqa: BLE001
            return 0

    def _la_cesta():
        cesta, sin_jugador = {}, 0
        s = subasta if isinstance(subasta, dict) else {}

        def _apuntar(pid, importe):
            nonlocal sin_jugador
            pid, importe = _int(pid), max(0, _int(importe, 0) or 0)
            if importe <= 0:
                return
            if pid is None:
                sin_jugador += importe
            else:
                cesta[pid] = max(cesta.get(pid, 0), importe)

        for e in s.get("sent") or []:
            if isinstance(e, dict) and e.get("sent"):
                _apuntar(e.get("id"), e.get("amount"))
        del_plan = {}
        for b in s.get("bids") or []:
            pid = _int(b.get("id")) if isinstance(b, dict) else None
            if pid is not None:
                del_plan[pid] = max(del_plan.get(pid, 0), _int(b.get("bid"), 0) or 0)
        for f in s.get("failed") or []:
            pid = _int(f.get("id")) if isinstance(f, dict) else None
            if pid in del_plan and f.get("error"):
                _apuntar(pid, del_plan[pid])
        return cesta, sin_jugador

    try:
        cesta, sin_jugador = _la_cesta()
    except Exception:                               # noqa: BLE001
        cesta, sin_jugador = {}, 0

    try:
        from src.analysis.la_hucha import (
            lo_pujado_en, lo_pujado_por_el_buy, lo_pujado_por_el_carril,
        )
    except Exception:                               # noqa: BLE001
        return {"lo_pujado_antes": {"orden": 0, "otros": sin_jugador, "cesta": cesta}}

    def _hechas(paso):
        return (paso or {}).get("hechas") if isinstance(paso, dict) else None

    otros = (sin_jugador
             + _seguro(lambda: lo_pujado_por_el_buy(buy))
             + _seguro(lambda: lo_pujado_por_el_carril(carril))
             + _seguro(lambda: lo_pujado_en(_hechas(chollos))))
    return {"lo_pujado_antes": {"orden": _seguro(lambda: lo_pujado_en(_hechas(orden))),
                                "otros": otros, "cesta": cesta}}


def _lo_del_motor_viejo(cycle, yo, antes) -> dict:
    """
    LA RONDA NO PISA EL CIERRE, EL MOTOR VIEJO (tercera mirada,
    18/12/2026). Lo que pujo en esta vuelta el ciclo principal (`run_cycle`,
    la escritura de AUTOPILOT o COMPETITIVE): si escribio,
    `cycle["post_action"]["snapshot"]` es la foto de despues (la que usa la
    hucha, `v10._la_foto_de_la_hucha`). {jugador: importe} de las pujas
    vivas nuestras de esa foto que no estan en `antes` (las de la foto de la
    ronda) o estan mas altas. Sin `post_action`, {}. Nunca lanza: con
    basura, {}.
    """
    try:
        post = cycle.get("post_action") if isinstance(cycle, dict) else None
        foto = post.get("snapshot") if isinstance(post, dict) else None
        if not isinstance(foto, dict) or yo is None:
            return {}
        from src.actions.la_orden_del_gestor import leer_la_foto

        def _importe(fila):
            return max(0, _int(fila.get("amount"), 0) or 0) if isinstance(fila, dict) else 0

        antes = antes if isinstance(antes, dict) else {}
        salida = {}
        for pid, fila in (leer_la_foto(foto, yo).get("nuestras_pujas") or {}).items():
            if _int(pid) is not None and _importe(fila) > _importe(antes.get(pid)):
                salida[_int(pid)] = _importe(fila)
        return salida
    except Exception:                               # noqa: BLE001
        return {}


def _lo_de_antes(lo_pujado_antes, orden_vista, vivas=None, del_motor_viejo=None) -> int:
    """Lo pujado antes en la vuelta que va a la caja del cierre: los otros
    y la orden, salvo que la orden ya vaya en las pujas vivas (LA CAJA VE LA
    ORDEN); y de cada jugador de la cesta y del motor viejo (tercera mirada,
    18/12/2026; la mayor si estan los dos) solo lo que pasa de lo que ya
    tiene en `vivas`, las pujas vivas que la caja del cierre ya descuenta:
    con LA SUBASTA EN EL COLCHON la cesta ya va en la foto de la ronda, y
    sin el, si la cesta sube una puja nuestra, Biwenger cambia una por
    otra. Nunca lanza: con basura, 0 (lo que se pudo leer, se cuenta)."""
    total = 0
    try:
        if isinstance(lo_pujado_antes, dict):
            total = max(0, _int(lo_pujado_antes.get("otros"), 0) or 0)
            if not orden_vista:
                total += max(0, _int(lo_pujado_antes.get("orden"), 0) or 0)
    except Exception:                               # noqa: BLE001
        total = 0
    try:
        por_jugador = {}
        cesta = lo_pujado_antes.get("cesta") if isinstance(lo_pujado_antes, dict) else None
        for fuente in (cesta, del_motor_viejo):
            for pid, importe in (fuente.items() if isinstance(fuente, dict) else ()):
                pid, importe = _int(pid), max(0, _int(importe, 0) or 0)
                if pid is not None and importe > 0:
                    por_jugador[pid] = max(por_jugador.get(pid, 0), importe)
        vivas = vivas if isinstance(vivas, dict) else {}
        encima = 0
        for pid, importe in por_jugador.items():
            fila = vivas.get(pid)
            ya = max(0, _int(fila.get("amount"), 0) or 0) if isinstance(fila, dict) else 0
            encima += max(0, importe - ya)
        total += encima
    except Exception:                               # noqa: BLE001
        pass
    return total


def _euros_cortos(x) -> str:
    try:
        return f"{int(x):,}".replace(",", ".")
    except Exception:                               # noqa: BLE001
        return "?"


def el_resumen_de_no_pisar(no_pisa) -> dict:
    """
    Lo que `correr` deja en la salida (`no_pisa_el_cierre`) con lo que
    `decidir` anoto: el reset, las horas, la ronda, el objetivo, la caja,
    las frenadas, un `motivo` (CORTE_PREVIO, FRENADA, SIN_RELOJ,
    DENTRO_CON_CAJA o FUERA_DE_LA_VENTANA) y una `frase` para el panel.
    CORTE_PREVIO (segunda revision, 17/12/2026): `decidir` se corto antes
    de mirar la caja del cierre (cerca de la jornada, zona de silencio, sin
    hueco...), y la frase lo dice en vez de prometer una cuenta que no se
    hizo. Nunca lanza.
    """
    salida = {"activa": True, "motivo": "SIN_RELOJ", "frase": None}
    try:
        no_pisa = no_pisa if isinstance(no_pisa, dict) else {}
        frenadas = [f for f in (no_pisa.get("frenadas") or []) if isinstance(f, dict)]
        ronda = no_pisa.get("ronda") if isinstance(no_pisa.get("ronda"), dict) else {}
        objetivo = _int(no_pisa.get("objetivo"), 0) or 0
        salida.update({
            "reset": no_pisa.get("reset"), "ronda": ronda or None,
            "horas": no_pisa.get("horas"), "dentro": no_pisa.get("dentro"),
            "objetivo": objetivo, "caja": _int(no_pisa.get("caja")),
            "frenadas": frenadas, "cortada": bool(no_pisa.get("cortada")),
            "pujado_antes": _int(no_pisa.get("pujado_antes")),
        })
        cuando = "el proximo reset"
        try:
            from zoneinfo import ZoneInfo

            hora = datetime.fromisoformat(str(no_pisa.get("reset"))).astimezone(
                ZoneInfo("Europe/Madrid"))
            dias = ("lun", "mar", "mie", "jue", "vie", "sab", "dom")
            cuando = f"el {dias[hora.weekday()]} {hora:%d/%m} a las {hora:%H:%M}"
        except Exception:                           # noqa: BLE001
            pass
        nombre = f"la J{ronda.get('jornada')}" if ronda.get("jornada") is not None else "la proxima ronda"
        horas = no_pisa.get("horas")
        dentro = no_pisa.get("dentro")
        corte_previo = no_pisa.get("corte_previo")
        if corte_previo and not no_pisa.get("mirada"):
            salida["motivo"] = "CORTE_PREVIO"
            salida["corte"] = str(corte_previo)
            salida["frase"] = (f"La ronda no llego a mirar la caja del cierre: se corto antes "
                               f"({corte_previo}), como sin este interruptor.")
        elif dentro is not True and dentro is not False:
            salida["motivo"] = "SIN_RELOJ"
            salida["frase"] = ("La ronda no puja: no se sabe si la puja se resolveria "
                               "dentro de las 64 h del cierre (sin calendario o sin reset).")
        elif frenadas:
            salida["motivo"] = "FRENADA"
            peor = min((_int(f.get("caja_tras")) for f in frenadas
                        if _int(f.get("caja_tras")) is not None), default=None)
            salida["frase"] = (
                f"La ronda no puja por {len(frenadas)} jugador"
                f"{'es' if len(frenadas) != 1 else ''}: la puja se resolveria {cuando}, "
                f"a {horas} h del primer partido de {nombre} (dentro de las 64 h del "
                f"cierre), y dejaria la caja (saldo - pujas vivas - lo pujado en la vuelta) en "
                f"{_euros_cortos(peor) if peor is not None else 'nada (sin saldo)'}, por "
                f"debajo de {_euros_cortos(objetivo)}.")
        elif dentro:
            salida["motivo"] = "DENTRO_CON_CAJA"
            salida["frase"] = (
                f"La puja se resolveria {cuando}, a {horas} h de {nombre} (dentro de las "
                f"64 h del cierre): la ronda solo puja si la caja queda en "
                f"{_euros_cortos(objetivo)} o mas.")
        else:
            salida["motivo"] = "FUERA_DE_LA_VENTANA"
            salida["frase"] = (
                f"La puja se resolveria {cuando}, a {horas} h de {nombre}: fuera de las "
                f"64 h del cierre, nada cambia.")
    except Exception:                               # noqa: BLE001
        pass
    return salida


# LA PUJA SEGUN LA SEGUNDA (23/12/2026, V5; nace APAGADA)
#
#     La semana del 16 al 23/12 la ronda perdio todas las disputadas muy por
#     debajo de los rivales (Castrin: 2.669.900 frente a 3.107.000, 3.025.000
#     y 2.990.000; Kochorashvili 1.679.900 frente a 2.107.000; Drkusic
#     1.299.900 frente a 2.107.000; Rudiger 3.000.053 frente a 3.821.000).
#     El libro de pujas: 85 ganadas y 45 perdidas, nos ganan por 171.000 de
#     mediana. La prima del tramo no mira si habra rival ni cuanto pujara.
#
#     Con `ENV_SEGUNDA`, en `decidir`, a cada jugador del Computer que cabe
#     en `TOPE_POR_VIAJE` (a los de los managers, la puerta, como siempre),
#     la puja de la regla de siempre (+1 %, la prima de la cartera, solo lo
#     que paga; ya con su tope) es el MAXIMO, y `src/gestor/la_segunda_puja.py`
#     estima con el escaparate y el tablon la puja rival mas alta (p20, p50,
#     p75) de los parecidos (precio, subida, puntos por partido, posicion):
#       1. Si con el maximo se ganaria menos de 1 de cada 5 (el p20 rival
#          llega al maximo), NO se puja: el freno es
#          `SEGUNDA_PUJA_POR_ENCIMA` y el credito queda libre. Solo si la
#          puja de siempre pasaba todos los topes (si no, el freno es el del
#          tope, como siempre). Con mas opciones se puja: una puja perdida
#          no cuesta nada.
#       2. Si no se espera rival (P < 0,5), lo minimo de la ronda: precio
#          + 1 % terminado en 9.900 (`en_9900(la_puja)`), sin prima de mas.
#       3. Si no, la primera puja en 9.900 por encima del p75 rival, hasta
#          el maximo.
#       4. Sin datos (menos de 8 subastas parecidas efectivas, sin libros,
#          cualquier fallo), la puja de siempre.
#     Por jugador nunca puja mas que la regla de siempre. Como puja menos, o
#     no puja, en la misma vuelta pueden caber jugadores que hoy frenan los
#     topes: los topes, el colchon, la hucha y la caja son los mismos.
#
#     LO MEDIDO (`scripts/la_prueba_de_la_segunda_puja.py`, ver LO MEDIDO en
#     el estimador): de nuestras pujas desde el 20/10, 28 las habria hecho
#     la ronda; con SU maximo, la ronda de siempre y la regla ganan las
#     mismas 11 al mismo precio (con rival esperado el p75 pasa casi
#     siempre de la prima de la cartera). Lo unico que cambia de verdad es
#     NO pujar 7 que se perdieron todas (15,9 M de credito sin atar), sin
#     dejar ninguna ganada. Los ahorros grandes de pujas de otros motores
#     (Fofana a 7.309.900; Guridi a 1.019.900, cuando la ronda pujo
#     969.900) no son de este interruptor.
#
#     LA SOMBRA (`ENV_SEGUNDA_EN_SOMBRA`, nace APAGADA): `correr` estima y
#     `decidir` decide igual, pero no cambia nada: ni la puja ni el freno
#     ni el motivo. El libro de la ronda apunta la decision de cada
#     candidato (`segunda` en su fila) y la salida la cuenta con `sombra`.
#     Con las dos, manda `ENV_SEGUNDA`.
#
#     PARA ENCENDERLA: una semana con la sombra y
#     `python scripts/la_prueba_de_la_segunda_puja.py --sombra`, que cruza
#     el libro de la ronda con el tablon del reset: (1) las que no se
#     habrian pujado, cuantas se perdieron igual (credito libre) y cuantas
#     se ganaron (dejadas); (2) las que se habrian pujado mas bajo, cuantas
#     habrian ganado igual y lo ahorrado; (3) en que parte la mejor rival
#     quedo por debajo del p20, p50 y p75 apuntados.
#
#     EL CRITERIO (26/12/2026, V6; `la_segunda_puja.el_criterio_de_encendido`):
#     solo cuentan los candidatos que la de siempre pujaba (freno PUJA; con
#     el interruptor, tambien SEGUNDA_PUJA_POR_ENCIMA; con la otra pasada,
#     exactamente los que puja la de siempre): a los que freno otra cosa y
#     la regla tampoco puja no se les pujaba con regla ni sin ella. Se
#     enciende si deja 0 ganadas, con al menos `MINIMO_QUE_CUENTAN`
#     resueltos y `MINIMO_POR_RAMA` casos de NO pujar, y sin candidatos
#     que solo caben con la regla (`nuevas_que_caben`: compras de mas que
#     el criterio no mide). El de bajar la puja, solo con `MINIMO_POR_RAMA`
#     casos de la rama que BAJA (si no, ENCENDER_SOLO_NO_PUJAR). El libro
#     apunta la vuelta en que cambia la segunda de cada candidato, o lo que
#     cuenta de ella (ver EL LIBRO DE LA RONDA), para medirla.
#
#     LA GUARDIA DEL 9.900 (26/12/2026, V6; ver `decidir_la_puja`): lo que
#     propone la regla termina siempre en 9.900, no baja de lo que pide el
#     Computer ni del minimo y no pasa del maximo. Si no cabe ninguna en
#     9.900 (a menos de 64 h la de siempre es precio + 1 % sin 9.900), la de
#     siempre (`SIN_9900`).
#
#     BAJAR LA PUJA, APARTE (26/12/2026, V6; `ENV_SEGUNDA_BAJA`, nace
#     APAGADO): con LAS PRIMAS MEDIDAS el minimo y el maximo solo se separan
#     por debajo de 1 M a 64 h o mas de la jornada (de 1 M para arriba la
#     prima es +1 %, lo mismo que el minimo), y hacia atras la regla no pujo
#     menos que la de siempre ni una vez: lo medido es NO pujar. Sin este
#     segundo interruptor, `_la_segunda` deja el importe en el maximo
#     (guarda lo que habria propuesto en `propuesta`): la puja segun la
#     segunda solo decide no pujar. En sombra, lo mismo: la sombra mide lo
#     que haria el interruptor tal como esta puesto.
#
#     LA OTRA PASADA (26/12/2026, V6; `la_otra_pasada`): con la segunda (o
#     su sombra), `correr` repite `decidir` con la otra regla, sin traza y
#     sin ejecutar nada: en sombra, con la de verdad; encendida, sin ella.
#     Asi se sabe que candidatos puja una y no la otra: los que solo caben
#     con la regla (la puja rebajada o el credito que deja libre un
#     NO_PUJAR) y los que la regla queria pujar y otro le quito el credito.
#     Cada decision y cada fila del libro lo llevan (`de_siempre`,
#     `con_la_regla`) y la semana de sombra lo cruza con el tablon.
#
#     La salida lo cuenta (`la_puja_segun_la_segunda`): cada decision con
#     su final en la vuelta (`PUJA` o el freno), las no pujadas (solo las
#     que la puja de siempre habria pasado por todos los topes) y lo
#     ahorrado (solo en las pujas que se ponen). Apagadas las dos, `correr`
#     no lee nada ni le pasa nada a `decidir`: todo es lo de antes byte a
#     byte.
ENV_SEGUNDA = "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA"
ENV_SEGUNDA_EN_SOMBRA = "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_EN_SOMBRA"
ENV_SEGUNDA_BAJA = "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_BAJA_LA_PUJA"
FRENO_SEGUNDA = "SEGUNDA_PUJA_POR_ENCIMA"


def la_puja_segun_la_segunda_activa() -> bool:
    try:
        return str(os.environ.get(ENV_SEGUNDA, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def la_puja_segun_la_segunda_en_sombra() -> bool:
    try:
        return str(os.environ.get(ENV_SEGUNDA_EN_SOMBRA, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def la_puja_segun_la_segunda_baja_la_puja() -> bool:
    """BAJAR LA PUJA (`ENV_SEGUNDA_BAJA`): con la segunda (o su sombra), la
    regla puede pujar menos que la de siempre. Apagado, solo decide no
    pujar."""
    try:
        return str(os.environ.get(ENV_SEGUNDA_BAJA, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def la_segunda_de_la_vuelta(ahora=None, subastas=None, sombra=False) -> dict:
    """
    Lo que `correr` le pasa a `decidir` con `ENV_SEGUNDA` (o, con
    `sombra`, con `ENV_SEGUNDA_EN_SOMBRA`): {"estimar": funcion(pid,
    precio, ficha) -> estimacion o None, "decisiones": [], "subastas":
    cuantas, "sombra": bool}. Las subastas son las de `subastas` o, sin
    pasarlas, las del disco (`la_segunda_puja.las_subastas_del_disco`),
    leidas la primera vez que se estima (si ningun jugador del Computer
    llega a la puja, no se lee nada y `subastas` queda en 0); la
    estimacion solo usa las de ANTES del dia de mercado de `ahora`. Nunca
    lanza: sin libros, la funcion devuelve None (la puja de siempre).
    """
    salida = {"estimar": lambda *a, **k: None, "decisiones": [], "subastas": 0,
              "sombra": bool(sombra)}
    try:
        from src.gestor import la_segunda_puja as _segunda

        dia = _segunda.dia_de_mercado(ahora) if ahora is not None else None
    except Exception:                               # noqa: BLE001
        return salida
    guardadas = {}

    def _muestra():
        if "muestra" not in guardadas:
            try:
                guardadas["muestra"] = (list(subastas) if subastas is not None
                                        else _segunda.las_subastas_del_disco())
            except Exception:                       # noqa: BLE001
                guardadas["muestra"] = []
            salida["subastas"] = len(guardadas["muestra"])
        return guardadas["muestra"]

    def _estimar(pid, precio, ficha):
        try:
            f = ficha if isinstance(ficha, dict) else {}
            partidos = (_int(f.get("playedHome"), 0) or 0) + (_int(f.get("playedAway"), 0) or 0)
            return _segunda.estimar(
                _muestra(), precio=_int(f.get("price")) or precio,
                sube=_int(f.get("priceIncrement")), puntos=_int(f.get("points")),
                partidos=partidos or None, posicion=_int(f.get("position")),
                hasta=dia, hoy=dia)
        except Exception:                           # noqa: BLE001
            return None

    salida["estimar"] = _estimar
    if subastas is not None:
        _muestra()
    return salida


def _en_sombra(segunda_puja) -> bool:
    try:
        return isinstance(segunda_puja, dict) and bool(segunda_puja.get("sombra"))
    except Exception:                               # noqa: BLE001
        return False


def _la_segunda(segunda_puja, pid, precio, ficha, maximo, apuntes=None) -> dict:
    """LA PUJA SEGUN LA SEGUNDA: la decision para un jugador del Computer
    (`la_segunda_puja.decidir_la_puja` con la puja de siempre de maximo y
    precio + 1 % terminado en 9.900 de minimo, sin pasar del maximo),
    apuntada en `segunda_puja["decisiones"]` (y en `apuntes[pid]`, para
    que `decidir` le ponga su `final`). Nunca lanza: con cualquier fallo
    (tambien si la decision sale SIN_DATOS), la puja de siempre.

    BAJAR LA PUJA, APARTE (26/12/2026): sin `segunda_puja["baja_la_puja"]`
    (`ENV_SEGUNDA_BAJA`, lo pone `correr`), una decision de pujar menos que
    el maximo puja el maximo y guarda lo que proponia en `propuesta`: solo
    queda la rama de no pujar."""
    decision = {"accion": "PUJAR", "importe": maximo, "regla": "SIN_DATOS"}
    try:
        from src.gestor.la_segunda_puja import REGLA_SIN_DATOS, decidir_la_puja

        f = ficha if isinstance(ficha, dict) else {}
        estimar = segunda_puja.get("estimar") if isinstance(segunda_puja, dict) else None
        estimacion = estimar(pid, precio, f) if callable(estimar) else None
        minimo = min(maximo, en_9900(la_puja(precio)))
        # Lo que pide el Computer (`precio`, el del mercado): la guardia del
        # 9.900 nunca baja de ahi. La base de los multiplos, la ficha.
        decision = decidir_la_puja(estimacion, precio=_int(f.get("price")) or precio,
                                   maximo=maximo, minimo=minimo, pide=precio)
        if decision.get("regla") == REGLA_SIN_DATOS or (
                decision.get("accion") == "PUJAR" and not _int(decision.get("importe"))):
            decision = {**decision, "accion": "PUJAR", "importe": maximo,
                        "regla": REGLA_SIN_DATOS}
        # BAJAR LA PUJA, APARTE: sin su interruptor, la rama que baja no
        # se pone (lo que proponia queda en `propuesta`).
        baja = isinstance(segunda_puja, dict) and segunda_puja.get("baja_la_puja") is True
        if (not baja and decision.get("accion") == "PUJAR"
                and (_int(decision.get("importe")) or maximo) < maximo):
            decision = {**decision, "importe": maximo,
                        "propuesta": _int(decision.get("importe")),
                        "frase": (f"{decision.get('frase') or ''} Sin bajar la puja: el maximo "
                                  + f"({maximo:,}).".replace(",", ".")).strip()}
        decision["estimacion"] = estimacion
    except Exception:                               # noqa: BLE001
        decision = {"accion": "PUJAR", "importe": maximo, "regla": "SIN_DATOS"}
    try:
        if isinstance(segunda_puja, dict):
            apunte = {
                "player_id": pid, "precio": _int(precio), "maximo": _int(maximo),
                "accion": decision.get("accion"), "importe": _int(decision.get("importe")),
                "regla": decision.get("regla"), "p_rival": decision.get("p_rival"),
                "rival_p20": decision.get("rival_p20"),
                "rival_p50": decision.get("rival_p50"), "rival_p75": decision.get("rival_p75"),
                "frase": decision.get("frase"), "final": None,
                **({"propuesta": decision["propuesta"]} if "propuesta" in decision else {})}
            segunda_puja.setdefault("decisiones", []).append(apunte)
            if isinstance(apuntes, dict):
                apuntes[pid] = apunte
    except Exception:                               # noqa: BLE001
        pass
    return decision


def el_resumen_de_la_segunda(segunda_puja) -> dict:
    """
    Lo que `correr` deja en la salida (`la_puja_segun_la_segunda`): las
    subastas de la muestra, cada decision (con su `final` en la vuelta:
    `PUJA` o el freno que la paro), cuantas no se pujaron y lo ahorrado
    sobre la puja de siempre.

        encendida  `no_pujadas`: las que la regla dejo sin pujar y la puja
                   de siempre habria pasado por todos los topes (final
                   `SEGUNDA_PUJA_POR_ENCIMA`); `ahorro`: maximo - importe de
                   las pujas que se pusieron
        en sombra  lo mismo sobre lo que paso de verdad: `no_pujadas`, las
                   que se pujaron y la regla no habria pujado; `ahorro`, lo
                   que la regla habria pujado de menos en las que se
                   pujaron

    SOLO CUENTA LO QUE LA RONDA PUJABA (26/12/2026, V6): `cuentan`, las
    decisiones que la de siempre pujaba (final `PUJA`, o
    `SEGUNDA_PUJA_POR_ENCIMA` con el interruptor; con LA OTRA PASADA,
    exactamente las que puja la de siempre: `de_siempre`); `mas_bajas`, las
    de esas que la regla puja por debajo de la de siempre (la rama que
    BAJA la puja); `fuera`, {final: cuantas} de las demas que la regla
    tampoco puja (otro freno las paraba con regla o sin ella: no cuentan
    para nada). `criterio`: como se decide encenderla
    (`la_segunda_puja.CRITERIO_DE_ENCENDIDO`).

    LAS QUE SOLO CABEN CON LA REGLA (26/12/2026): `nuevas_que_caben`,
    cuantos candidatos frena hoy un tope y la regla si pujaria. Con la otra
    pasada, exactas (`con_la_regla_tambien`: [{player_id, importe}], lo que
    la regla puja ademas; con la puja rebajada o con el credito que deja
    libre un NO_PUJAR); sin ella, en sombra, las decisiones con final de un
    tope de credito (`la_segunda_puja.FRENOS_DE_TOPE`) en las que la regla
    puja menos que la de siempre. `desplazadas`: los que la de siempre puja
    y la regla tambien queria pujar, pero otro le quito el credito (solo
    con la otra pasada).

    Nunca lanza.
    """
    salida = {"activa": True, "sombra": False, "subastas": 0, "decisiones": [],
              "no_pujadas": 0, "ahorro": 0, "cuentan": 0, "mas_bajas": 0, "fuera": {},
              "nuevas_que_caben": 0, "con_la_regla_tambien": [], "desplazadas": [],
              "criterio": None}
    try:
        from src.gestor.la_segunda_puja import CRITERIO_DE_ENCENDIDO, es_nueva_que_cabe

        s = segunda_puja if isinstance(segunda_puja, dict) else {}
        sombra = _en_sombra(s)
        decisiones = [d for d in (s.get("decisiones") or []) if isinstance(d, dict)]
        salida["activa"], salida["sombra"] = not sombra, sombra
        salida["subastas"] = _int(s.get("subastas"), 0) or 0
        salida["decisiones"] = decisiones
        if sombra:
            salida["no_pujadas"] = sum(1 for d in decisiones
                                       if d.get("accion") != "PUJAR" and d.get("final") == "PUJA")
        else:
            salida["no_pujadas"] = sum(1 for d in decisiones if d.get("final") == FRENO_SEGUNDA)
        salida["ahorro"] = sum(max(0, (_int(d.get("maximo"), 0) or 0) - (_int(d.get("importe"), 0) or 0))
                               for d in decisiones
                               if d.get("accion") == "PUJAR" and d.get("final") == "PUJA")
        # Con la otra pasada (`la_otra_pasada`), lo exacto; sin ella, por el final.
        exacta = isinstance(s.get("con_la_regla_tambien"), list)
        cuentan, fuera, nuevas = [], {}, []
        for d in decisiones:
            if exacta:
                cuenta = bool(d.get("de_siempre"))
                nueva = not cuenta and _int(d.get("con_la_regla")) is not None
            else:
                cuenta = d.get("final") == "PUJA" or (not sombra and d.get("final") == FRENO_SEGUNDA)
                nueva = (not cuenta and sombra and es_nueva_que_cabe(
                    d.get("final"), d.get("accion"), d.get("importe"), d.get("maximo")))
            if cuenta:
                cuentan.append(d)
            elif nueva:
                nuevas.append(d)
            else:
                fuera[str(d.get("final"))] = fuera.get(str(d.get("final")), 0) + 1
        salida["cuentan"], salida["fuera"] = len(cuentan), fuera
        salida["mas_bajas"] = sum(
            1 for d in cuentan if d.get("accion") == "PUJAR" and _int(d.get("importe")) is not None
            and _int(d.get("maximo")) is not None and _int(d["importe"]) < _int(d["maximo"])
            and (not exacta or _int(d.get("con_la_regla")) is not None))
        if exacta:
            salida["con_la_regla_tambien"] = [x for x in s["con_la_regla_tambien"]
                                              if isinstance(x, dict)]
            salida["desplazadas"] = list(s.get("desplazadas") or [])
            salida["nuevas_que_caben"] = len(salida["con_la_regla_tambien"])
        else:
            salida["nuevas_que_caben"] = len(nuevas)
        salida["criterio"] = CRITERIO_DE_ENCENDIDO
    except Exception:                               # noqa: BLE001
        pass
    return salida


def la_otra_pasada(argumentos, acciones, segunda_puja, no_pisa_antes=None, traza=None):
    """
    LA OTRA PASADA (26/12/2026, V6): `decidir` otra vez con los mismos
    `argumentos` (los de la vuelta) y la otra regla, sin traza y sin
    ejecutar nada: en sombra, con la regla de verdad (lo que haria el
    interruptor encendido, con `baja_la_puja` como este); encendida, sin
    ella (lo de siempre). La caja del cierre sale de `no_pisa_antes` (una
    copia de antes de la primera pasada: `decidir` la va gastando).
    Compara las pujas de las dos con las de esta vuelta (`acciones`):

        {"de_siempre": {pid: importe}, "con_la_regla": {pid: importe},
         "nuevas": {pid: importe}, "desplazadas": [pid]}

    `nuevas`, las que la regla puja y la de siempre no (caben con la puja
    rebajada o con el credito que deja libre un NO_PUJAR: compras de mas);
    `desplazadas`, las que la de siempre puja y la regla, que tambien las
    queria pujar, no (otra le quito el credito). Lo apunta:

        en `segunda_puja`   `con_la_regla_tambien` ([{player_id, importe}])
                            y `desplazadas`
        en cada decision    `de_siempre` (la de siempre lo puja) y
                            `con_la_regla` (lo que puja la regla, o None)
        en la traza         lo mismo en cada fila con `segunda` o que solo
                            puja la regla (el libro de la ronda)

    Solo con la segunda o su sombra (`correr` no la llama apagada). None
    si algo falla, sin apuntar nada. Nunca lanza.
    """
    try:
        import copy

        if not isinstance(segunda_puja, dict) or not isinstance(argumentos, dict):
            return None
        sombra = _en_sombra(segunda_puja)
        otra = {**argumentos, "traza": None,
                "segunda_puja": ({**segunda_puja, "sombra": False, "decisiones": []}
                                 if sombra else None)}
        if "no_pisa_el_cierre" in otra:
            otra["no_pisa_el_cierre"] = copy.deepcopy(no_pisa_antes)
        segundas = decidir(**otra)

        def _pujas(lista):
            return {_int(a.get("player_id")): _int(a.get("importe")) for a in lista or []
                    if isinstance(a, dict) and a.get("accion") == "PUJAR"}

        regla, siempre = ((_pujas(segundas), _pujas(acciones)) if sombra
                          else (_pujas(acciones), _pujas(segundas)))
        decididas = {_int(d.get("player_id")): d for d in (segunda_puja.get("decisiones") or [])
                     if isinstance(d, dict)}
        nuevas = {p: i for p, i in regla.items() if p not in siempre}
        desplazadas = sorted(p for p in siempre if p not in regla and p in decididas
                             and decididas[p].get("accion") == "PUJAR")
        for pid, d in decididas.items():
            d["de_siempre"] = pid in siempre
            d["con_la_regla"] = regla.get(pid)
        if isinstance(traza, dict):
            for fila in traza.get("mercado") or []:
                pid = _int(fila.get("id")) if isinstance(fila, dict) else None
                if pid is not None and ("segunda" in fila or pid in nuevas):
                    fila["de_siempre"] = pid in siempre
                    fila["con_la_regla"] = regla.get(pid)
        segunda_puja["con_la_regla_tambien"] = [{"player_id": p, "importe": i}
                                                for p, i in sorted(nuevas.items())]
        segunda_puja["desplazadas"] = desplazadas
        return {"de_siempre": siempre, "con_la_regla": regla, "nuevas": nuevas,
                "desplazadas": desplazadas}
    except Exception:                               # noqa: BLE001
        return None


# EL LIBRO DE LA RONDA (02/12/2026, el esceptico de los datos)
#
#     La ronda no deja rastro de lo que decide: solo `la_ronda.json` (lo
#     comprado). Repitiendo `decidir` con el estado de cada dia a las 07:15,
#     17 veces habria pujado y solo hay 10 pujas reales (Ndukwe y Marcos
#     Alonso, ~+0,88 M con las primas de hoy). Sin saber que freno mordio
#     en cada vuelta no se puede arreglar. Con `ENV_LIBRO_DE_LA_RONDA`,
#     `correr` apunta en `LIBRO_DE_LA_RONDA` una linea por vuelta en la que
#     cambia algo (la primera del dia de mercado, o la que puja): el corte
#     (si no llego a mirar el mercado), el colchon, el hueco, lo
#     disponible y, por cada jugador del mercado, el freno que lo dejo
#     fuera o la puja. Solo anota: ninguna decision lo lee. Nace APAGADO.
#
#     LA VUELTA EN QUE CAMBIA LA SEGUNDA (26/12/2026, V6): con LA PUJA
#     SEGUN LA SEGUNDA o su sombra (solo entonces las filas traen
#     `segunda`), tambien se apunta la vuelta en que la segunda de algun
#     candidato no es la ultima apuntada ese dia (o es la primera): la linea
#     lleva `ciclo` (`GITHUB_RUN_ID`) y `segunda_cambia` (los jugadores cuya
#     segunda cambio), y `at` dice la hora. Asi la semana de sombra sabe en
#     que vuelta cambio la estimacion y cual valia cuando se pujo. Lo que
#     se compara es lo que la semana de sombra mide: la segunda, el freno
#     si es PUJA o SEGUNDA_PUJA_POR_ENCIMA (encendida, la vuelta en que un
#     candidato pasa a no pujarse se apunta aunque su segunda no cambie y
#     nadie puje) y lo de la otra pasada (`de_siempre`, `con_la_regla`).
#     Sin las dos, nada de esto: las mismas lineas que antes, byte a byte.
ENV_LIBRO_DE_LA_RONDA = "BORDALAS_EL_LIBRO_DE_LA_RONDA"
LIBRO_DE_LA_RONDA = RAIZ / "data" / "trading" / "libro_de_la_ronda.jsonl"


def el_libro_de_la_ronda_activo() -> bool:
    try:
        return str(os.environ.get(ENV_LIBRO_DE_LA_RONDA, "")).strip().lower() in {
            "1", "true", "si", "sí", "yes", "on"}
    except Exception:                               # noqa: BLE001
        return False


def _la_huella_de_la_segunda(fila):
    """
    Lo que la semana de sombra mide de una fila del mercado del libro, en
    texto (para compararlo con lo de otra vuelta), o None si no trae
    `segunda` ni la regla la puja sola: su `segunda`, su freno si es uno
    de los que cuentan (PUJA o SEGUNDA_PUJA_POR_ENCIMA; otro freno, None)
    y lo de la otra pasada (`de_siempre`, `con_la_regla`). Asi un
    candidato que pasa de COLCHON a SEGUNDA_PUJA_POR_ENCIMA con la misma
    segunda tambien cambia (26/12/2026).
    """
    try:
        if not isinstance(fila, dict):
            return None
        seg = fila.get("segunda")
        if not isinstance(seg, dict) and fila.get("con_la_regla") is None:
            return None
        from src.gestor.la_segunda_puja import FRENOS_QUE_CUENTAN

        freno = fila.get("freno")
        return json.dumps({"segunda": seg if isinstance(seg, dict) else None,
                           "freno": freno if freno in FRENOS_QUE_CUENTAN else None,
                           "de_siempre": fila.get("de_siempre"),
                           "con_la_regla": fila.get("con_la_regla")},
                          sort_keys=True, ensure_ascii=False, default=str)
    except Exception:                               # noqa: BLE001
        return None


def las_segundas_del_dia(ruta, dia, cola=1_048_576) -> dict:
    """
    LA VUELTA EN QUE CAMBIA LA SEGUNDA (26/12/2026): {player_id: lo que
    cuenta de su segunda en texto (`_la_huella_de_la_segunda`: la
    `segunda`, el freno si es PUJA o SEGUNDA_PUJA_POR_ENCIMA y lo de la
    otra pasada)} de la ultima linea del dia de mercado `dia` en que salio
    cada jugador con `segunda`, leyendo la cola del libro (`cola` bytes: un
    dia entero de lineas cabe de sobra; si no cupiera, el que no se ve
    cuenta como nuevo y se apunta una linea de mas). Sin libro, {}. Nunca
    lanza.
    """
    salida = {}
    try:
        with Path(ruta).open("rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - int(cola)))
            lineas = fh.read().decode("utf-8", "ignore").splitlines()
        for linea in lineas:
            try:
                fila = json.loads(linea)
            except Exception:                       # noqa: BLE001
                continue
            if not isinstance(fila, dict) or fila.get("dia") != dia:
                continue
            for m in fila.get("mercado") or []:
                texto = _la_huella_de_la_segunda(m)
                pid = _int(m.get("id")) if isinstance(m, dict) else None
                if texto is not None and pid is not None:
                    salida[pid] = texto
    except Exception:                               # noqa: BLE001
        return salida
    return salida


def los_cambios_de_la_segunda(traza, antes) -> list:
    """Los jugadores de la traza con `segunda` cuya huella
    (`_la_huella_de_la_segunda`: la segunda, el freno si cuenta y lo de la
    otra pasada) es distinta de la ultima apuntada hoy (`antes`, de
    `las_segundas_del_dia`) o que hoy aun no la tenian, en orden. Sin
    `segunda` en la traza, []. Nunca lanza."""
    salida = []
    try:
        for m in (traza or {}).get("mercado") or []:
            texto = _la_huella_de_la_segunda(m)
            pid = _int(m.get("id")) if isinstance(m, dict) else None
            if texto is not None and pid is not None and (antes or {}).get(pid) != texto:
                salida.append(pid)
    except Exception:                               # noqa: BLE001
        return salida
    return sorted(set(salida))


def apuntar_la_ronda(traza, acciones, ahora, ruta=None) -> bool:
    """
    Apunta `traza` (lo que `decidir` relleno) en el libro si es la primera
    vuelta del dia de mercado, si la ronda puja en esta o si LA RONDA NO
    PISA EL CIERRE frena a alguien en esta (freno `NO_PISA_EL_CIERRE` en
    `mercado`). True si escribio.

    Lo frenado (26/12/2026): sin esto, de las vueltas siguientes a la
    primera del dia solo quedaba `v10_full_autonomous_status.json`, que se
    pisa cada vuelta, y no se podia medir que y cuantas veces freno. El
    freno solo sale en las vueltas cuya puja se resolveria dentro de la
    ventana del cierre (unas 38 h por jornada, unas 40 lineas como mucho).
    Apagado ese interruptor, ninguna fila lo trae: lo de siempre.

    LA VUELTA EN QUE CAMBIA LA SEGUNDA (26/12/2026): si las filas traen
    `segunda` (LA PUJA SEGUN LA SEGUNDA o su sombra), tambien si lo que
    cuenta de la de algun candidato no es lo ultimo apuntado hoy: la
    `segunda`, su freno si es PUJA o SEGUNDA_PUJA_POR_ENCIMA (el que pasa
    de COLCHON a SEGUNDA_PUJA_POR_ENCIMA con la misma segunda se apunta) y
    lo de la otra pasada; entonces la linea lleva `ciclo` (`GITHUB_RUN_ID`,
    None fuera de CI) y `segunda_cambia`. Sin `segunda` en ninguna fila, lo
    de siempre byte a byte. Nunca lanza.
    """
    try:
        if not isinstance(traza, dict) or ahora is None:
            return False
        from src.actions.la_rotacion import el_dia_de_mercado

        dia = el_dia_de_mercado(ahora).isoformat()
        puja = any((a or {}).get("accion") == "PUJAR" for a in acciones or [])
        try:
            frena = any(isinstance(m, dict) and m.get("freno") == "NO_PISA_EL_CIERRE"
                        for m in (traza.get("mercado") or []))
        except Exception:                           # noqa: BLE001
            frena = False
        ruta = Path(ruta or LIBRO_DE_LA_RONDA)
        ultimo_dia = None
        try:
            with ruta.open("rb") as fh:
                fh.seek(0, 2)
                fh.seek(max(0, fh.tell() - 65_536))
                lineas = [x for x in fh.read().decode("utf-8", "ignore").splitlines() if x.strip()]
            if lineas:
                ultimo_dia = (json.loads(lineas[-1]) or {}).get("dia")
        except Exception:                           # noqa: BLE001
            ultimo_dia = None
        # LA VUELTA EN QUE CAMBIA LA SEGUNDA: solo si alguna fila la trae.
        # Con un `mercado` que no se puede recorrer, sin segunda: la primera
        # vuelta del dia se apunta igual (lo de siempre).
        try:
            con_segunda = any(_la_huella_de_la_segunda(m) is not None
                              for m in (traza.get("mercado") or []))
        except Exception:                           # noqa: BLE001
            con_segunda = False
        cambia = (los_cambios_de_la_segunda(traza, las_segundas_del_dia(ruta, dia))
                  if con_segunda else [])
        if not puja and not frena and ultimo_dia == dia and not cambia:
            return False
        de_la_segunda = ({"ciclo": os.environ.get("GITHUB_RUN_ID") or None,
                          "segunda_cambia": cambia} if con_segunda else {})
        fila = {"at": ahora.isoformat(), "dia": dia, "puja": puja, **de_la_segunda, **traza}
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with ruta.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(fila, ensure_ascii=False, default=str) + "\n")
        return True
    except Exception:                               # noqa: BLE001
        return False


def los_que_aguanta(libro_ruta=None) -> set:
    """
    Los del libro de la ronda mientras LA CARTERA está encendida: ni el
    motor viejo (solvencia, aceptar antes de caducar) ni nadie más que la
    ronda y el cierre los venden. Vacío si está apagada. Nunca lanza.
    """

    try:
        if not la_cartera_activa():
            return set()
        return {p for p in (_int(k) for k in leer_libro(libro_ruta)) if p is not None}
    except Exception:                               # noqa: BLE001
        return set()


def la_puja_de_la_cartera(precio, sube=None) -> int:
    """
    Lo que se puja en el Computer por uno que sube: precio + la prima de
    su tramo de precio, bajado a la decena de mil y terminado en 9.900;
    nunca menos que `la_puja`. Con basura, `la_puja`. Nunca lanza.
    """

    try:
        precio = _int(precio, 0) or 0
        if precio <= 0:
            return la_puja(precio)
        tabla = las_primas()
        prima = tabla[-1][1]
        for hasta, p in tabla:
            if hasta is None or precio < hasta:
                prima = p
                break
        puja = int(precio * (1 + prima)) // 10_000 * 10_000 + TERMINACION
        return max(puja, la_puja(precio))
    except Exception:                               # noqa: BLE001
        return la_puja(precio)


def el_suelo_de_la_cartera(pagado, incremento, valor):
    """
    Lo mínimo que se acepta del Computer por uno de la cartera; None si
    sube (se aguanta). Pura. Nunca lanza (con basura, None: se aguanta).
    """

    try:
        sube = _int(incremento)
        if sube is None or sube > 0:
            return None
        valor = _int(valor, 0) or 0
        if valor <= 0:
            return None
        return int(valor * VENDE_SI_BAJA)
    except Exception:                               # noqa: BLE001
        return None


# LA RONDA, SOLO LO QUE PAGA (28/10/2026)
#
#     Laboratorio del 27/10 y su escéptico («ADOPTAR, MÁS ESTRECHO»):
#     sobre 780 días-anuncio del Computer (17/09 a 26/10), revender al
#     que sube menos del 2 % de su valor deja <= 0 a 7 días en las dos
#     mitades y a cualquier prima (R1a, al precio que pide: -0,36 M en 22
#     días-anuncio; R1b pierde con todas las primas). Del que sube el 2 %
#     o más, solo paga el +12 % por debajo de 1 M; por encima, nada. Y a
#     + 1 % por uno que sube el 4 % o más no se gana casi nunca (0 de 13).
#
#     El 28/10 a las 07:19 (a 61,7 h de la J11: sin prima) la ronda pujó
#     + 1 % por Fortuño (1,83 M, +7 %) y por Nacho Pérez (830.000,
#     +5,1 %): casi sin opciones de ganar, y con las dos ganadas la J11
#     empezaba en -1.267.025 (el gestor retiró la de Fortuño con
#     `no_pujar`).
#
#     Con `ENV_SOLO_LO_QUE_PAGA`, a los del Computer (a los managers, la
#     puerta, como hoy) la ronda solo puja si (`lo_que_paga`):
#       a) pide menos de `PRECIO_QUE_PAGA` (1 M);
#       b) sube hoy al menos `SUBIDA_QUE_PAGA` (2 %) de su valor de hoy
#          (la ficha; si no, lo que pide);
#       c) faltan `HORAS_PRIMA` (64) o más para la jornada.
#     Y entonces a `la_puja_de_la_cartera` (+12 %, en 9.900), con la
#     cartera o sin ella. Las demás guardias siguen (estado, juega, la
#     subida mínima, el colchón, el hueco, los topes, protegidos, pujas
#     vivas, silencio, `HORAS_SIN_COMPRAR`); la salida no cambia.
#     Volver a medirlo en 3-4 semanas (mediados de noviembre). Nace
#     APAGADO; apagado, `decidir` es la de antes byte a byte.
ENV_SOLO_LO_QUE_PAGA = "BORDALAS_LA_RONDA_SOLO_LO_QUE_PAGA"
PRECIO_QUE_PAGA = 1_000_000     # lo que pide, sin incluir
SUBIDA_QUE_PAGA = 0.02          # `priceIncrement` sobre su valor de hoy


def la_ronda_solo_lo_que_paga_activa() -> bool:
    try:
        return str(os.environ.get(ENV_SOLO_LO_QUE_PAGA, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def lo_que_paga(precio, sube, ficha, horas_jornada) -> bool:
    """
    ¿Paga pujar por este del Computer? Pide menos de `PRECIO_QUE_PAGA`,
    sube hoy (`priceIncrement`) al menos `SUBIDA_QUE_PAGA` de su valor
    de hoy (la ficha; si no, lo que pide) y faltan `HORAS_PRIMA` o más
    para la jornada. Con basura o sin calendario, no. Pura. Nunca lanza.
    """

    try:
        precio = _int(precio, 0) or 0
        sube = _int(sube, 0) or 0
        if precio <= 0 or precio >= PRECIO_QUE_PAGA or sube <= 0:
            return False
        if horas_jornada is None or not horas_jornada >= HORAS_PRIMA:
            return False
        ficha = ficha if isinstance(ficha, dict) else {}
        valor = _int(ficha.get("price")) or precio
        if valor <= 0:
            return False
        return sube >= math.ceil(round(valor * SUBIDA_QUE_PAGA, 6))
    except Exception:                               # noqa: BLE001
        return False


# UN SOLO COLCHÓN (17/10/2026). El motor viejo (AUTOPILOT V3,
# ACQUISITION_BOARD, XI_UPGRADE) pujó 1.778.494 por Manu Sánchez con la
# caja en -432.317: su presupuesto autoriza deuda hasta `MAX_SAFE_DEBT` y
# no ve las pujas de la ronda, los chollos ni la mejora. Con la cartera
# encendida, lo que puja el motor viejo pasa por EL COLCHÓN de la ronda,
# y cuenta entero: no entra en el libro, así que la cartera no lo
# liquida. Nace APAGADO: `ENV_UN_SOLO_COLCHON` (y sin la cartera no hace
# nada).
ENV_UN_SOLO_COLCHON = "BORDALAS_UN_SOLO_COLCHON"


def un_solo_colchon_activo() -> bool:
    try:
        return la_cartera_activa() and str(
            os.environ.get(ENV_UN_SOLO_COLCHON, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# EL MOTOR VIEJO, SOLO SI SUBE (17/10/2026, laboratorio de rivales). Lo que
# pujo esa rama desde el 21/08 por jugadores que bajaban el dia de la puja
# dejo -716.045 (Ibanez, Ruben Garcia, Blanco); lo que subia, +1.180.507
# (n=7, poco). Su freno de precio exime la via del once. Con esto, puja
# solo por el que sube de verdad (`la_mejora_del_once.sube_de_verdad`, la
# misma vara que la mejora). Nace APAGADO.
ENV_MOTOR_VIEJO_SOLO_SI_SUBE = "BORDALAS_EL_MOTOR_VIEJO_SOLO_SI_SUBE"


def el_motor_viejo_solo_si_sube_activo() -> bool:
    try:
        return str(os.environ.get(ENV_MOTOR_VIEJO_SOLO_SI_SUBE, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def sube_en_la_foto(snapshot, player_id) -> bool:
    """
    ¿Sube de verdad hoy, segun el catalogo de la foto? Sin ficha o sin
    dato, no. Nunca lanza.
    """

    try:
        from src.actions.la_mejora_del_once import sube_de_verdad

        catalogo = ((((snapshot or {}).get("catalog") or {}).get("data") or {})
                    .get("players")) or {}
        if isinstance(catalogo, list):
            catalogo = {str((f or {}).get("id")): f for f in catalogo if isinstance(f, dict)}
        ficha = catalogo.get(str(_int(player_id)))
        return isinstance(ficha, dict) and sube_de_verdad(ficha)
    except Exception:                               # noqa: BLE001
        return False


def la_puerta_de_sube(snapshot, player_id) -> str | None:
    """
    La puerta del motor viejo: None si deja pujar; `SPECULATION_NO_SUBE`
    si `ENV_MOTOR_VIEJO_SOLO_SI_SUBE` esta encendido y el jugador no sube
    de verdad en la foto (sin dato, no sube). Apagado, siempre None.
    Nunca lanza.
    """

    try:
        if not el_motor_viejo_solo_si_sube_activo():
            return None
        return None if sube_en_la_foto(snapshot, player_id) else "SPECULATION_NO_SUBE"
    except Exception:                               # noqa: BLE001
        return "SPECULATION_NO_SUBE"


def el_colchon(saldo, nuestras_pujas, libro, plantilla, fichas):
    """
    Saldo - TODAS las pujas vivas + `LIQUIDA_CARTERA` x el valor de lo de
    la ronda (en plantilla o con puja viva). None sin saldo. Pura.
    """

    if _int(saldo) is None:
        return None
    nuestras_pujas = nuestras_pujas or {}
    plantilla = plantilla or ()
    colchon = _int(saldo) - sum(
        _int((p or {}).get("amount"), 0) or 0 for p in nuestras_pujas.values())
    for pid in (libro or {}):
        pid = _int(pid)
        if pid in plantilla or pid in nuestras_pujas:
            colchon += LIQUIDA_CARTERA * (_int((fichas.get(pid) or {}).get("price"), 0) or 0)
    return colchon


def cabe_en_el_colchon(snapshot, player_id, importe, libro_ruta=None,
                       ahora: datetime | None = None) -> dict:
    """
    Para el motor viejo: ¿cabe esta puja en el colchón de la cartera?
    Cuenta entera (colchón - importe >= 0); si ya pujábamos por él, la
    puja vieja deja de contar (la nueva la sustituye). Sin saldo o con
    basura, no cabe. `ahora`, el reloj del llamador para la orden de
    CONSERVAR SE RESPETA (None, la hora de la maquina). Nunca lanza.
    """

    salida = {"cabe": False, "colchon": None, "importe": _int(importe, 0) or 0}
    try:
        from src.actions.la_orden_del_gestor import _pid, leer_la_foto

        s = snapshot or {}
        foto = leer_la_foto(s, _pid((s.get("league") or {}).get("user")))
        catalogo = (((s.get("catalog") or {}).get("data") or {}).get("players")) or {}
        if isinstance(catalogo, list):
            catalogo = {(f or {}).get("id"): f for f in catalogo if isinstance(f, dict)}
        fichas = {}
        for k, f in catalogo.items():
            if _int(k) is not None and isinstance(f, dict):
                fichas[_int(k)] = f
        for pid, precio in (foto.get("precios") or {}).items():
            fichas.setdefault(pid, {"price": precio})
        pujas = {p: v for p, v in (foto.get("nuestras_pujas") or {}).items()
                 if p != _int(player_id)}
        libro = leer_libro(libro_ruta)
        # CONSERVAR SE RESPETA (23/12/2026): el colchon de la cartera, sin
        # los conservados de su libro (la ronda ya no los vende). Apagado,
        # el libro entero.
        no_se_vende = _no_se_vende(ahora).get("no_se_vende")
        if no_se_vende and isinstance(libro, dict):
            libro = {k: v for k, v in libro.items() if _int(k) not in no_se_vende}
        colchon = el_colchon(foto.get("saldo"), pujas, libro,
                             foto.get("plantilla"), fichas)
        if colchon is None:
            return salida
        salida["colchon"] = int(colchon)
        salida["cabe"] = salida["importe"] > 0 and colchon - salida["importe"] >= 0
        return salida
    except Exception:                               # noqa: BLE001
        return salida


def en_9900(importe) -> int:
    """
    El primer importe que termina en 9.900 y no baja de `importe` (el
    laboratorio del 17/10: ninguna de las 186 pujas rivales mas altas
    acaba entre 9.901 y 9.999). Con basura, `importe` tal cual. Pura.
    """
    try:
        base = int(importe)
        r = base // 10_000 * 10_000 + 9_900
        return r if r >= base else r + 10_000
    except Exception:                               # noqa: BLE001
        return importe


def apuntar_la_puerta(hechas, vendedores, piden, fichas, ruta=None, ahora=None) -> int:
    """
    Apunta en `LIBRO_PUERTA` cada oferta a un manager que salio bien
    (`exito`). Devuelve cuantas. Nunca lanza.
    """
    try:
        filas = []
        cuando = (ahora or datetime.now(timezone.utc)).isoformat()
        for h in hechas or []:
            pid = _int(h.get("player_id"))
            if h.get("accion") != "PUJAR" or not h.get("exito") or pid not in (vendedores or {}):
                continue
            f = (fichas or {}).get(pid) or {}
            filas.append({"at": cuando, "player_id": pid, "vendedor": vendedores[pid],
                          "pide": (piden or {}).get(pid), "valor": _int(f.get("price")),
                          "sube": _int(f.get("priceIncrement")), "oferta": _int(h.get("importe"))})
        if filas:
            ruta = Path(ruta or LIBRO_PUERTA)
            ruta.parent.mkdir(parents=True, exist_ok=True)
            with ruta.open("a", encoding="utf-8") as fh:
                for f in filas:
                    fh.write(json.dumps(f, ensure_ascii=False) + "\n")
        return len(filas)
    except Exception:                               # noqa: BLE001
        return 0


def la_puja(precio: int) -> int:
    """Precio + 1 %, redondeado a miles (E9)."""
    return int(round(precio * SUBE, -3))


def la_subida_minima(precio) -> int | None:
    """
    Lo mínimo que tiene que subir hoy (`priceIncrement`) un jugador de
    este precio para que la ronda puje: el % de su tramo, y nunca menos
    de 20.000 € de 1 M para arriba (`TRAMOS_DE_SUBIDA`). None si no hay
    precio (sin precio no se puja).
    """
    try:
        precio = _int(precio, 0) or 0
        if precio <= 0:
            return None
        for hasta, pct, minimo in TRAMOS_DE_SUBIDA:
            if hasta is None or precio < hasta:
                return max(int(minimo), math.ceil(round(precio * pct, 6)))
        return None
    except Exception:                               # noqa: BLE001
        return None


def el_suelo(pagado: int, incremento, horas_jornada) -> int:
    """Lo mínimo que se acepta del Computer por un jugador de la ronda."""
    suelo = SUBE
    if (_int(incremento, 0) or 0) < 0:
        suelo = min(suelo, BAJA)
    # Sin calendario se trata como cerca (liquidar), pero no a cualquier precio.
    if horas_jornada is None or horas_jornada < HORAS_LIQUIDAR:
        suelo = min(suelo, LIQUIDA)
    if horas_jornada is not None and horas_jornada < HORAS_SOLVENCIA:
        return 0
    return int(pagado * suelo)


def juega(ficha: dict) -> bool:
    """3 partidos o más y 3 puntos por partido o más."""
    partidos = (_int(ficha.get("playedHome"), 0) or 0) + (_int(ficha.get("playedAway"), 0) or 0)
    if partidos < PARTIDOS_MINIMOS:
        return False
    return (_int(ficha.get("points"), 0) or 0) / partidos >= PUNTOS_POR_PARTIDO


def el_freno(pid, precio, ficha, plantilla, nuestras_pujas, protegidos,
             cualquier_subida=False):
    """
    El freno que deja fuera de la ronda a un jugador del mercado, o None
    si es candidato: los que suben de verdad, estan bien y juegan. La
    subida minima va por el valor de hoy (la ficha; si no, lo que pide).
    Con `cualquier_subida` (`ENV_CUALQUIER_SUBIDA`), por debajo de
    `TOPE_POR_VIAJE` basta con que suba. Pura.
    """
    ficha = ficha or {}
    if not precio:
        return "SIN_PRECIO"
    if pid in plantilla:
        return "PLANTILLA"
    if pid in nuestras_pujas:
        return "PUJA_VIVA"
    if pid in protegidos:
        return "PROTEGIDO"
    if str(ficha.get("status") or "").lower() != "ok":
        return "ESTADO"
    sube = _int(ficha.get("priceIncrement"), 0) or 0
    valor = _int(ficha.get("price")) or precio
    minima = la_subida_minima(valor)
    if sube <= 0:
        return "NO_SUBE"
    if minima is None:
        return "SIN_PRECIO"
    if sube < minima and not (cualquier_subida and valor < TOPE_POR_VIAJE):
        return "SUBIDA_MINIMA"
    if not juega(ficha):
        return "NO_JUEGA"
    return None


def _anotar(traza, **campos) -> None:
    """EL LIBRO DE LA RONDA: mete `campos` en la traza. Nunca lanza."""
    try:
        if isinstance(traza, dict):
            traza.update(campos)
    except Exception:                               # noqa: BLE001
        pass


def _anotar_el_mercado(traza, mercado, fichas, plantilla, nuestras_pujas,
                       protegidos, cualquier_subida) -> dict:
    """
    EL LIBRO DE LA RONDA: por cada jugador del mercado, su precio, valor,
    subida y el freno de `el_freno` ("CANDIDATO" si pasa). Devuelve
    {pid: fila} para ir apuntando lo que pasa despues. Nunca lanza.
    """
    filas = {}
    try:
        if not isinstance(traza, dict):
            return filas
        lista = traza.setdefault("mercado", [])
        for pid, precio in (mercado or {}).items():
            ficha = (fichas or {}).get(pid) or {}
            freno = el_freno(pid, precio, ficha, plantilla, nuestras_pujas,
                             protegidos, cualquier_subida)
            fila = {"id": pid, "precio": _int(precio), "valor": _int(ficha.get("price")),
                    "sube": _int(ficha.get("priceIncrement")), "freno": freno or "CANDIDATO"}
            lista.append(fila)
            filas[pid] = fila
    except Exception:                               # noqa: BLE001
        pass
    return filas


def _anotar_freno(filas, pid, freno, puja=None) -> None:
    try:
        if pid in filas:
            filas[pid]["freno"] = freno
            if puja is not None:
                filas[pid]["puja"] = puja
    except Exception:                               # noqa: BLE001
        pass


def _anotar_la_segunda(filas, pid, decision) -> None:
    """LA PUJA SEGUN LA SEGUNDA: la decision en la fila del libro de la
    ronda (solo con el interruptor o su sombra). Nunca lanza."""
    try:
        if pid in filas and isinstance(decision, dict):
            filas[pid]["segunda"] = {
                k: decision.get(k) for k in ("accion", "regla", "maximo", "importe", "p_rival",
                                             "rival_p20", "rival_p50", "rival_p75")}
            # Sin bajar la puja, lo que la regla proponia (ver `_la_segunda`).
            if "propuesta" in decision:
                filas[pid]["segunda"]["propuesta"] = decision.get("propuesta")
    except Exception:                               # noqa: BLE001
        pass


def decidir(
    *, mercado, fichas, nuestras_pujas, plantilla, ofertas_del_computer,
    en_venta, maximo_de_puja, minutos_al_reset, horas_jornada, libro,
    protegidos=frozenset(), puede_escribir=True, en_curso=False,
    cartera=False, de_managers=frozenset(), saldo=None,
    solo_lo_que_paga=False, hucha=None,
    cualquier_subida=False, reset_en_ronda=None, traza=None,
    solo_con_caja=False, no_pisa_el_cierre=None, segunda_puja=None,
    no_se_vende=frozenset(),
) -> list:
    """Qué hace la ronda en esta vuelta. Pura.

        fichas   {player_id: ficha del catálogo} (price, priceIncrement,
                 status, points, playedHome, playedAway)
        libro    {"player_id": lo pagado} de lo comprado por la ronda
        en_curso hay una ronda de Biwenger jugándose: no se acepta
                 ninguna oferta (publicar sí)
        cartera  LA CARTERA (`ENV_CARTERA`): aguanta lo que sube y puja
                 para ganar
        de_managers  los del `mercado` que vende un manager (la puerta):
                 a esos, lo que piden + 1 %
        saldo    el de la foto: con la cartera, sin saldo no se compra
        solo_lo_que_paga  LA RONDA, SOLO LO QUE PAGA
                 (`ENV_SOLO_LO_QUE_PAGA`): a los del Computer, solo
                 `lo_que_paga` y a `la_puja_de_la_cartera`
        hucha    LA HUCHA (02/11/2026, `src/analysis/la_hucha.py`):
                 activa, `disponible` sale de `maximo_para_gastar`
                 (`maximumBid` menos lo apartado) y cada puja tiene que
                 caber entera en lo libre, que va gastando (la ronda no
                 empareja ventas: sin credito). El colchon de la cartera
                 no basta: su 92 % pagaria con el dinero de la hucha. Las
                 salidas (aceptar, publicar) no cambian. None o no
                 activa: lo de siempre.
        cualquier_subida  CUALQUIER SUBIDA (`ENV_CUALQUIER_SUBIDA`): por
                 debajo de `TOPE_POR_VIAJE` basta con que suba, y no se
                 compra si `reset_en_ronda` no es False
        reset_en_ronda  el reset que resuelve la puja cae en una ronda
                 partida en juego (`el_reset_cae_en_ronda`; None: no se
                 sabe)
        traza    EL LIBRO DE LA RONDA (`ENV_LIBRO_DE_LA_RONDA`): un dict
                 que `decidir` rellena con lo que decide (solo anota)
        solo_con_caja  con `cualquier_subida`: cada puja tiene que caber
                 en saldo - todas las pujas vivas - lo pujado en esta
                 vuelta (sin saldo, no se puja). Sin `cualquier_subida`,
                 no cuenta
        no_pisa_el_cierre  LA RONDA NO PISA EL CIERRE
                 (`ENV_NO_PISA_EL_CIERRE`): None, lo de siempre. Si no,
                 un dict con `dentro` (`la_ventana_del_cierre`) y
                 `objetivo` (`el_objetivo_del_cierre`): con `dentro`
                 True cada puja tiene que dejar `la_caja_libre` - lo
                 pujado en esta vuelta - la puja >= objetivo; con None
                 (o basura) no se compra; con False, nada cambia.
                 `decidir` anota en el mismo dict `caja`, `frenadas` y
                 `cortada`
        segunda_puja  LA PUJA SEGUN LA SEGUNDA (`ENV_SEGUNDA`): None, lo
                 de siempre. Si no, `la_segunda_de_la_vuelta`: a cada uno
                 del Computer que cabe en `TOPE_POR_VIAJE`, la puja de
                 siempre es el maximo y `_la_segunda` decide no pujar (con
                 el maximo se ganaria menos de 1 de cada 5; solo si el
                 maximo pasaba todos los topes), lo minimo (sin rival) o
                 por encima del p75 rival hasta el maximo. `decidir` apunta
                 cada decision en `segunda_puja["decisiones"]` con su
                 `final` (`PUJA` o el freno). Con `sombra` True
                 (`ENV_SEGUNDA_EN_SOMBRA`) decide y apunta igual, pero
                 puja lo de siempre: las acciones no cambian
        no_se_vende  CONSERVAR SE RESPETA (23/12/2026,
                 `src/analysis/conservar_se_respeta.py`): los de
                 `conservar` de la orden, con su interruptor. Solo la
                 SALIDA (paso 4) los salta: ni se acepta su oferta ni se
                 publican; y no cuentan en el colchon de la cartera (solo
                 los podria vender el cierre). El freno de compra y la
                 traza no los miran (no son `protegidos`). Vacio, lo de
                 siempre
    """

    acciones = []
    protegidos = set(protegidos or ())
    no_se_vende = set(no_se_vende or ())
    anota = isinstance(traza, dict)
    if anota:
        try:
            _anotar(traza, corte=None, mercado=[], saldo=_int(saldo),
                    maximo_de_puja=_int(maximo_de_puja),
                    horas_jornada=(None if horas_jornada is None
                                   else round(float(horas_jornada), 2)),
                    cualquier_subida=bool(cualquier_subida),
                    reset_en_ronda=reset_en_ronda)
        except Exception:                           # noqa: BLE001
            pass

    def _cortar(corte, **extra):
        if anota:
            _anotar(traza, corte=corte, **extra)
            _anotar_el_mercado(traza, mercado, fichas, plantilla, nuestras_pujas,
                               protegidos, cualquier_subida)
        # LA RONDA NO PISA EL CIERRE (segunda revision, 17/12/2026): si se
        # corta antes de mirar la caja del cierre, que el resumen lo sepa.
        # Apagado (None), ni se mira.
        if isinstance(no_pisa_el_cierre, dict) and not no_pisa_el_cierre.get("mirada"):
            no_pisa_el_cierre["corte_previo"] = corte
        return acciones

    # 4. SALIR de lo comprado por la ronda.
    for pid, pagado in (libro or {}).items():
        pid, pagado = _int(pid), _int(pagado, 0) or 0
        if (pid not in plantilla or pid in protegidos or pid in no_se_vende
                or pagado <= 0):
            continue
        ficha = fichas.get(pid) or {}
        if cartera:
            # LA CARTERA: mientras sube, se aguanta (suelo None); la caja
            # de la jornada no la cuadra la ronda sino el cierre.
            suelo = el_suelo_de_la_cartera(
                pagado, ficha.get("priceIncrement"), ficha.get("price"))
        else:
            suelo = el_suelo(pagado, ficha.get("priceIncrement"), horas_jornada)
        oferta = ofertas_del_computer.get(pid)
        if (suelo is not None and oferta and not en_curso
                and (_int(oferta.get("amount"), 0) or 0) >= suelo):
            acciones.append({
                "accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": pid,
                "offer_id": _int(oferta.get("offer_id")),
                "importe": _int(oferta.get("amount")), "pagado": pagado,
                "suelo": suelo, "ronda": True,
            })
        elif pid not in en_venta and _int(ficha.get("price")):
            acciones.append({
                "accion": "PONER_A_LA_VENTA", "player_id": pid,
                "precio": _int(ficha.get("price")), "ronda": True,
            })

    # 3. EN CADA VUELTA (el dueño, 12/10: «revisión cada ciclo, que para
    # eso está 24/7»), salvo en la zona de silencio, y lejos de la jornada.
    if (
        not puede_escribir
        or horas_jornada is None
        or horas_jornada < HORAS_SIN_COMPRAR
    ):
        return _cortar("NO_PUEDE_ESCRIBIR" if not puede_escribir
                       else "SIN_CALENDARIO" if horas_jornada is None
                       else "CERCA_DE_LA_JORNADA")

    # CUALQUIER SUBIDA: el reset que resuelve la puja, fuera de una ronda
    # en juego (en duda, no se compra).
    if cualquier_subida and reset_en_ronda is not False:
        return _cortar("RESET_EN_RONDA_PARTIDA" if reset_en_ronda else "RESET_SIN_SABER")

    # LA CARTERA: como mucho `MAXIMO_EN_PLANTILLA` entre plantilla y pujas,
    # y EL COLCHÓN: saldo - todas las pujas vivas + lo que daría vender ya
    # lo de la ronda (lo que tiene y lo que puja) al `LIQUIDA_CARTERA`.
    hueco = colchon = None
    if cartera:
        hueco = MAXIMO_EN_PLANTILLA - len(plantilla or ()) - len(nuestras_pujas or {})
        if hueco <= 0 or _int(saldo) is None:
            return _cortar("SIN_HUECO" if hueco <= 0 else "SIN_SALDO", hueco=hueco)
        # CONSERVAR SE RESPETA: un conservado de su libro ya no lo vende la
        # ronda; no cuenta como liquido. Vacio, el libro entero.
        colchon = el_colchon(saldo, nuestras_pujas,
                             ({k: v for k, v in (libro or {}).items()
                               if _int(k) not in no_se_vende} if no_se_vende else libro),
                             plantilla, fichas)
        if colchon <= 0:
            return _cortar("COLCHON_AGOTADO", hueco=hueco, colchon=colchon)

    # LA RONDA NO PISA EL CIERRE (16/12/2026): con el interruptor, la puja
    # que se resolveria dentro de las 64 h del cierre solo con la caja en
    # su objetivo (abajo); sin saber donde cae, no se compra. Apagado
    # (None), ni se mira.
    pisa = caja_del_cierre = None
    objetivo_del_cierre = 0
    if no_pisa_el_cierre is not None:
        dentro = (no_pisa_el_cierre.get("dentro")
                  if isinstance(no_pisa_el_cierre, dict) else None)
        if isinstance(no_pisa_el_cierre, dict):
            objetivo_del_cierre = max(0, _int(no_pisa_el_cierre.get("objetivo"), 0) or 0)
            caja_del_cierre = la_caja_libre(saldo, nuestras_pujas)
            # Lo que ya pujaron antes en esta vuelta los otros (segunda
            # revision, 17/12/2026): `correr` lo pone en `pujado_antes`.
            if caja_del_cierre is not None:
                caja_del_cierre -= max(0, _int(no_pisa_el_cierre.get("pujado_antes"), 0) or 0)
            no_pisa_el_cierre.update(caja=caja_del_cierre, frenadas=[], cortada=False,
                                     mirada=True)
            no_pisa_el_cierre.pop("corte_previo", None)
        if anota:
            _anotar(traza, no_pisa_el_cierre={
                "dentro": dentro if dentro is True or dentro is False else None,
                "horas": (no_pisa_el_cierre.get("horas")
                          if isinstance(no_pisa_el_cierre, dict) else None),
                "objetivo": objetivo_del_cierre, "caja": caja_del_cierre,
                # Lo pujado antes en la vuelta, solo si `correr` lo puso.
                **({"pujado_antes": _int(no_pisa_el_cierre.get("pujado_antes"))}
                   if isinstance(no_pisa_el_cierre, dict)
                   and "pujado_antes" in no_pisa_el_cierre else {})})
        if dentro is not True and dentro is not False:
            if isinstance(no_pisa_el_cierre, dict):
                no_pisa_el_cierre["cortada"] = True
            return _cortar("NO_PISA_SIN_RELOJ")
        if dentro:
            pisa = no_pisa_el_cierre

    # 2. Lo que ya lleva la ronda: pujas vivas + lo comprado, a lo pagado.
    expuesto = 0
    for pid, pagado in (libro or {}).items():
        pid = _int(pid)
        if pid in nuestras_pujas:
            expuesto += _int(nuestras_pujas[pid].get("amount"), 0) or 0
        elif pid in plantilla:
            expuesto += _int(pagado, 0) or 0
    disponible = (_int(maximo_de_puja, 0) or 0) - RESERVA
    libre_de_la_hucha = None
    if hucha is not None:
        from src.analysis import la_hucha as _la_hucha

        if _la_hucha.esta_activa(hucha):
            libre_de_la_hucha = _la_hucha.lo_libre(hucha)
            disponible = min(disponible,
                             (_int(hucha.get("maximo_para_gastar"), 0) or 0) - RESERVA)

    # 1. Los que suben de verdad, están bien y juegan (`el_freno`); el que
    # más sube (en proporción a su precio) primero.
    filas = {}
    if anota:
        _anotar(traza, hueco=hueco, colchon=colchon, disponible=disponible,
                expuesto=expuesto)
        filas = _anotar_el_mercado(traza, mercado, fichas, plantilla, nuestras_pujas,
                                   protegidos, cualquier_subida)
    candidatos = []
    for pid, precio in mercado.items():
        ficha = fichas.get(pid) or {}
        if el_freno(pid, precio, ficha, plantilla, nuestras_pujas, protegidos,
                    cualquier_subida) is not None:
            continue
        sube = _int(ficha.get("priceIncrement"), 0) or 0
        candidatos.append((sube / precio, pid, precio, sube))

    # SOLO CON CAJA (03/12/2026): lo que paga la caja sin vender a nadie.
    caja_libre = None
    solo_con_caja = bool(solo_con_caja and cualquier_subida)
    if solo_con_caja:
        caja_libre = la_caja_libre(saldo, nuestras_pujas)
        if anota:
            _anotar(traza, solo_con_caja=True, caja_libre=caja_libre)

    tope = TOPE_POR_VIAJE
    # LA PUJA SEGUN LA SEGUNDA: la decision de cada uno, para ponerle su
    # final en esta vuelta (la puja o el freno). Apagada, vacio.
    sombra = _en_sombra(segunda_puja)
    apuntes = {}

    def _frena(pid, freno, puja=None):
        _anotar_freno(filas, pid, freno, puja)
        try:
            if pid in apuntes:
                apuntes[pid]["final"] = freno
        except Exception:                           # noqa: BLE001
            pass

    for _, pid, precio, sube in sorted(candidatos, reverse=True):
        puja = la_puja(precio)
        if solo_lo_que_paga and pid not in de_managers:
            # LA RONDA, SOLO LO QUE PAGA (28/10): del Computer, solo el de
            # menos de 1 M que sube el 2 % y lejos de la jornada, a la
            # prima de la cartera. Los topes y el colchón, abajo, igual.
            if not lo_que_paga(precio, sube, fichas.get(pid), horas_jornada):
                _anotar_freno(filas, pid, "SOLO_LO_QUE_PAGA")
                continue
            puja = la_puja_de_la_cartera(precio, sube)
        elif (cartera and pid not in de_managers and puja <= tope
                and horas_jornada >= HORAS_PRIMA):
            # La prima nunca deja fuera a uno que cabe a precio + 1 %.
            puja = min(la_puja_de_la_cartera(precio, sube), tope)
        # LA PUJA SEGUN LA SEGUNDA (23/12/2026): con el interruptor, la puja
        # de arriba es el maximo y la segunda puja esperada decide (nunca
        # mas). Al que no cabe en el tope por viaje ni se le mira: lo frena
        # el tope, como siempre. Si no se puja, la de siempre pasa antes los
        # mismos topes de abajo (si alguno la frena, ese es su freno). En
        # sombra decide y apunta, pero la puja es la de siempre. Apagado
        # (None), ni se mira.
        no_pujar = False
        if segunda_puja is not None and pid not in de_managers and puja <= tope:
            decision = _la_segunda(segunda_puja, pid, precio, fichas.get(pid), puja,
                                   apuntes=apuntes)
            _anotar_la_segunda(filas, pid, decision)
            if not sombra:
                if decision.get("accion") != "PUJAR":
                    no_pujar = True
                else:
                    puja = min(puja, _int(decision.get("importe")) or puja)
        if puja > tope or (TOPE_TOTAL is not None and expuesto + puja > TOPE_TOTAL) or puja > disponible:
            _frena(pid, "TOPE_POR_VIAJE" if puja > tope else
                   "DISPONIBLE" if puja > disponible else "TOPE_TOTAL", puja)
            continue
        if libre_de_la_hucha is not None and puja > libre_de_la_hucha:
            _frena(pid, "HUCHA", puja)
            continue
        if hueco is not None and hueco <= 0:
            break
        if solo_con_caja and (caja_libre is None or caja_libre - puja < 0):
            _frena(pid, "SOLO_CON_CAJA", puja)
            continue
        # LA RONDA NO PISA EL CIERRE: se resuelve dentro de las 64 h del
        # cierre; solo si la caja se queda en su objetivo.
        if pisa is not None and (caja_del_cierre is None
                                 or caja_del_cierre - puja < objetivo_del_cierre):
            _frena(pid, "NO_PISA_EL_CIERRE", puja)
            pisa["frenadas"].append({
                "player_id": pid, "puja": puja,
                "caja_tras": None if caja_del_cierre is None else caja_del_cierre - puja})
            continue
        coste = None
        if colchon is not None:
            valor = _int((fichas.get(pid) or {}).get("price"), 0) or precio
            coste = puja - LIQUIDA_CARTERA * valor
            if colchon - coste < 0:
                _frena(pid, "COLCHON", puja)
                continue
        # LA PUJA SEGUN LA SEGUNDA: la de siempre cabia en todo, y no se
        # puja (se esperaba perder): el credito queda libre.
        if no_pujar:
            _frena(pid, FRENO_SEGUNDA, puja)
            continue
        if coste is not None:
            colchon -= coste
        expuesto += puja
        disponible -= puja
        if solo_con_caja and caja_libre is not None:
            caja_libre -= puja
        if pisa is not None and caja_del_cierre is not None:
            caja_del_cierre -= puja
        if libre_de_la_hucha is not None:
            libre_de_la_hucha -= puja
        if hueco is not None:
            hueco -= 1
        acciones.append({
            "accion": "PUJAR", "player_id": pid, "importe": puja,
            "pide": precio, "sube": sube, "sustituye": None, "ronda": True,
        })
        _frena(pid, "PUJA", puja)

    # LA PUJA SEGUN LA SEGUNDA: las decididas que no llego a mirar los
    # topes (se acabo el hueco).
    for apunte in apuntes.values():
        try:
            if apunte.get("final") is None:
                apunte["final"] = "HUECO"
        except Exception:                           # noqa: BLE001
            pass
    if anota:
        # Los candidatos que no llego a mirar: se acabo el hueco.
        for fila in filas.values():
            if fila.get("freno") == "CANDIDATO":
                fila["freno"] = "HUECO"
        _anotar(traza, colchon_tras=colchon, hueco_tras=hueco)
    return acciones


def limpiar_el_libro(libro, foto, snapshot, yo=None) -> dict:
    """
    El libro sin lo que ni es nuestro ni tiene puja viva (una puja perdida,
    o el manager que retiro al jugador: Freeman y Alvaro Nunez seguian
    apuntados el 17/10 sin ser nada nuestro). Solo con una foto fiable:
    plantilla con alguien, las ofertas del mercado leidas y `yo` conocido
    (sin el, nuestras pujas no se reconocen); si no, el libro tal cual
    (una foto rota no borra lo que la cartera aguanta). Pura.
    """

    libro = dict(libro or {})
    try:
        ofertas = ((snapshot or {}).get("market") or {}).get("offers")
        if yo is None or not foto.get("plantilla") or not isinstance(ofertas, list):
            return libro
        return {k: v for k, v in libro.items()
                if _int(k) in foto["plantilla"] or _int(k) in (foto.get("nuestras_pujas") or {})}
    except Exception:                               # noqa: BLE001
        return libro


def leer_libro(ruta: Path | str | None = None) -> dict:
    try:
        return json.loads(Path(ruta or LIBRO).read_text())
    except Exception:                               # noqa: BLE001
        return {}


def _no_se_vende(ahora: datetime | None = None) -> dict:
    """CONSERVAR SE RESPETA (23/12/2026): `{"no_se_vende": ...}` con los de
    `conservar` de la orden (`conservar_se_respeta.los_conservados`), para
    que la salida de la ronda no acepte ni publique a un conservado de su
    libro y el colchon no lo cuente como liquido. Solo eso: los
    `protegidos` de la ronda (freno de compra y traza) no cambian.
    `ahora`, el reloj del llamador (la vuelta): con el se mira si la orden
    ha caducado; None, la hora de la maquina, como `la_orden_del_gestor`
    (V6: antes la leia siempre por su cuenta). Apagado, o sin conservados,
    `{}`: la llamada de siempre. Ver `src/analysis/conservar_se_respeta.py`.
    Nunca lanza."""
    try:
        from src.analysis.conservar_se_respeta import los_conservados

        conservados = set(los_conservados(ahora=ahora))
        return {"no_se_vende": conservados} if conservados else {}
    except Exception:                               # noqa: BLE001
        return {}


def correr(cycle, minutos_al_reset, escritor_factory=None,
           ahora: datetime | None = None, libro_ruta=None, hucha=None,
           de_esta_vuelta=None, lo_pujado_antes=None) -> dict:
    """La ronda, en esta vuelta. Nunca lanza.

    LA HUCHA (02/11/2026): con `BORDALAS_LA_HUCHA`, `decidir` recibe la
    que pasa la vuelta de v10 (`hucha`) o, sin pasarla, la de la foto.
    Apagada, como siempre.

    LA CAJA VE LA ORDEN (09/12/2026, V3): con
    `BORDALAS_LA_CAJA_VE_LA_ORDEN`, `de_esta_vuelta` son las `hechas` de
    la orden de esta vuelta (las pasa v10): lo que pujo cuenta como puja
    viva y lo que retiro deja de contar en el colchon, la caja libre, el
    hueco y el freno (`la_caja_ve_la_orden.las_pujas_de_la_vuelta`); la
    salida lo dice (`la_caja_ve_la_orden`). Sin el interruptor, o sin
    `de_esta_vuelta`, las pujas de la foto, como siempre.

    LA RONDA NO PISA EL CIERRE, LO DE ESTA VUELTA (segunda revision,
    17/12/2026): con su interruptor, `lo_pujado_antes`
    (`lo_pujado_antes_de_la_ronda`, lo pasa v10) es lo que ya pujaron en
    esta vuelta la cesta, el BUY de V10, el carril, la orden y los chollos;
    la caja del cierre lo descuenta (la orden, solo si LA CAJA VE LA ORDEN no
    la ha metido ya en las pujas vivas). Tercera mirada (18/12/2026): de la
    cesta y de la puja del motor viejo (`cycle["post_action"]`), solo lo que
    no esta ya en esas pujas vivas (`_lo_de_antes`). Apagado, ni se mira."""

    salida = {"activa": activa(), "motivo": None, "acciones": [], "hechas": []}

    try:
        if not salida["activa"]:
            salida["motivo"] = "APAGADA"
            return salida

        from src.actions.la_orden_del_gestor import (
            _pid, ejecutar, leer_la_foto, protegidos, vetados,
        )
        from src.analysis.la_proxima_jornada import jornada_en_curso

        ahora = ahora or datetime.now(timezone.utc)
        snapshot = (cycle or {}).get("snapshot") or {}
        yo = _pid((snapshot.get("league") or {}).get("user"))
        foto = leer_la_foto(snapshot, yo)

        catalogo = (((snapshot.get("catalog") or {}).get("data") or {}).get("players")) or {}
        fichas = {}
        for k, f in catalogo.items():
            pid = _int(k)
            if pid is not None and isinstance(f, dict):
                fichas[pid] = f

        veto = vetados()
        mercado = {p: v for p, v in foto["mercado"].items() if p not in veto}

        # LA PUERTA (16/10/2026): con el interruptor, los de los managers
        # que piden su valor entran al mismo mercado (lo que piden hace de
        # precio) y se apunta a quién se le puja.
        vendedores, piden = {}, {}
        if la_puerta_abierta():
            piden, vendedores = los_de_managers(
                foto.get("de_managers"), fichas, veto)
            for pid, pide in piden.items():
                mercado.setdefault(pid, pide)
            salida["puerta"] = {"abierta": True, "a_precio_de_mercado": sorted(piden)}

        libro = leer_libro(libro_ruta)
        con_la_hucha = {}
        from src.analysis import la_hucha as _la_hucha

        if _la_hucha.activa():
            h = hucha if isinstance(hucha, dict) else _la_hucha.de_la_foto(foto, ahora=ahora)
            if _la_hucha.esta_activa(h):
                con_la_hucha["hucha"] = h
                salida["hucha"] = _la_hucha.el_resumen(h)
        # CUALQUIER SUBIDA y EL LIBRO DE LA RONDA (02/12/2026): apagados,
        # ni se mira el reset ni se anota nada (lo de siempre).
        extra = {}
        horas = horas_a_la_jornada(ahora)
        if cualquier_subida_activa():
            extra["cualquier_subida"] = True
            extra["reset_en_ronda"] = el_reset_cae_en_ronda(ahora)
            partida = la_proxima_ronda_es_partida(ahora)
            extra["solo_con_caja"] = (partida is not False or horas is None
                                      or horas < HORAS_PRIMA)
            salida["cualquier_subida"] = {"activa": True,
                                          "reset_en_ronda": extra["reset_en_ronda"],
                                          "proxima_partida": partida,
                                          "solo_con_caja": extra["solo_con_caja"]}
        traza = {} if el_libro_de_la_ronda_activo() else None
        if traza is not None:
            extra["traza"] = traza
        # LA RONDA NO PISA EL CIERRE (16/12/2026): apagada, ni se mira el
        # reset ni se le pasa nada a `decidir` (lo de siempre).
        no_pisa = None
        if no_pisa_el_cierre_activo():
            no_pisa = {**la_ventana_del_cierre(ahora), "objetivo": el_objetivo_del_cierre()}
            extra["no_pisa_el_cierre"] = no_pisa
        # LA PUJA SEGUN LA SEGUNDA (23/12/2026): apagada (y sin su sombra),
        # ni se leen los libros ni se le pasa nada a `decidir` (lo de
        # siempre). En sombra, `decidir` decide y apunta, y puja lo de
        # siempre.
        segunda = None
        if la_puja_segun_la_segunda_activa():
            segunda = la_segunda_de_la_vuelta(ahora)
        elif la_puja_segun_la_segunda_en_sombra():
            segunda = la_segunda_de_la_vuelta(ahora, sombra=True)
        if segunda is not None:
            # BAJAR LA PUJA, APARTE (26/12/2026): sin su interruptor, la
            # regla (y su sombra) solo decide no pujar.
            segunda["baja_la_puja"] = la_puja_segun_la_segunda_baja_la_puja()
            extra["segunda_puja"] = segunda
        # LA CAJA VE LA ORDEN (09/12/2026, V3): la foto es de antes de la
        # orden; lo que pujo y retiro en esta vuelta, encima (tambien en las
        # `pujas_vivas` que dice la cartera). Quitado (o sin
        # `de_esta_vuelta`), las de la foto.
        nuestras_pujas = foto["nuestras_pujas"]
        orden_vista = False
        if de_esta_vuelta is not None:
            from src.actions import la_caja_ve_la_orden as _caja_ve

            if _caja_ve.activa():
                nuestras_pujas, visto = _caja_ve.las_pujas_de_la_vuelta(
                    nuestras_pujas, de_esta_vuelta)
                # Las pujas de la orden ya van en las vivas: no se cuentan
                # otra vez en lo pujado antes (si no entro ninguna, la orden
                # cuenta alli: 0 si no pujo).
                orden_vista = bool(visto.get("pujas"))
                salida["la_caja_ve_la_orden"] = {
                    "activa": True,
                    "pujas": {str(k): v for k, v in visto["pujas"].items()},
                    "canceladas": list(visto["canceladas"]),
                }
        # LA RONDA NO PISA EL CIERRE, LO DE ESTA VUELTA (segunda revision,
        # 17/12/2026): lo que pujaron antes en la vuelta, a la caja del cierre.
        # La cesta y el motor viejo (tercera mirada, 18/12/2026), solo lo
        # que no esta ya en las pujas vivas que la caja descuenta.
        if no_pisa is not None:
            no_pisa["pujado_antes"] = _lo_de_antes(
                lo_pujado_antes, orden_vista, nuestras_pujas,
                del_motor_viejo=_lo_del_motor_viejo(cycle, yo, foto["nuestras_pujas"]))
        # CONSERVAR SE RESPETA (23/12/2026): apagado, `{}` (lo de siempre).
        # Con el reloj de la vuelta (V6).
        con_los_conservados = _no_se_vende(ahora)
        if con_los_conservados:
            de_su_libro = sorted(
                p for p in (_int(k) for k in (libro or {}))
                if p in con_los_conservados["no_se_vende"] and p in foto["plantilla"])
            if de_su_libro:
                salida["conservar_no_se_vende"] = de_su_libro
        argumentos = dict(
            mercado=mercado, fichas=fichas,
            nuestras_pujas=nuestras_pujas, plantilla=foto["plantilla"],
            ofertas_del_computer=foto["ofertas_del_computer"],
            en_venta=foto["en_venta"], maximo_de_puja=foto["maximo_de_puja"],
            minutos_al_reset=minutos_al_reset,
            horas_jornada=horas, libro=libro,
            protegidos=protegidos(), puede_escribir=_puede_escribir(ahora),
            en_curso=jornada_en_curso(ahora, CALENDARIO),
            cartera=la_cartera_activa(), de_managers=frozenset(vendedores),
            saldo=foto.get("saldo"),
            solo_lo_que_paga=la_ronda_solo_lo_que_paga_activa(),
            **con_la_hucha, **extra, **con_los_conservados,
        )
        # LA OTRA PASADA (26/12/2026): la caja del cierre de antes de
        # decidir, para repetir `decidir` con la otra regla. Apagada la
        # segunda (y su sombra), ni se copia.
        no_pisa_antes = None
        if segunda is not None and no_pisa is not None:
            import copy

            no_pisa_antes = copy.deepcopy(no_pisa)
        acciones = decidir(**argumentos)
        # LA OTRA PASADA: con la segunda o su sombra, `decidir` otra vez
        # con la otra regla (sin traza ni escritor): que candidatos puja una
        # y no la otra, en las decisiones y en el libro. Apagada, nada.
        if segunda is not None:
            la_otra_pasada(argumentos, acciones, segunda, no_pisa_antes=no_pisa_antes,
                           traza=traza)
        # Solo con una foto fiable (la misma regla que `limpiar_el_libro`:
        # `yo` conocido, plantilla con alguien y las ofertas del mercado
        # leidas). La verja corre en cada vuelta de produccion con los
        # interruptores puestos, y sus pruebas llaman a `correr` con fotos
        # vacias y sin `libro_ruta`: sin esto, cada hora apuntaban una
        # linea de mentira en el libro de verdad, y como solo se apunta la
        # primera vuelta del dia, tapaban la de la vuelta real (03/12).
        if traza is not None:
            fiable = (yo is not None and bool(foto.get("plantilla"))
                      and isinstance((snapshot.get("market") or {}).get("offers"), list))
            salida["libro_de_la_ronda"] = fiable and apuntar_la_ronda(
                traza, acciones, ahora,
                ruta=(Path(libro_ruta).parent / "libro_de_la_ronda.jsonl") if libro_ruta else None)
        if la_cartera_activa():
            salida["cartera"] = {"activa": True, "saldo": foto.get("saldo"),
                                 "en_plantilla": len(foto["plantilla"]),
                                 "pujas_vivas": len(nuestras_pujas)}
        for a in acciones:
            pid = _int(a.get("player_id"))
            if a.get("accion") == "PUJAR" and pid in vendedores:
                a["vendedor"] = vendedores[pid]
        salida["acciones"] = acciones
        if no_pisa is not None:
            salida["no_pisa_el_cierre"] = el_resumen_de_no_pisar(no_pisa)
        if segunda is not None:
            salida["la_puja_segun_la_segunda"] = el_resumen_de_la_segunda(segunda)

        if not acciones:
            salida["motivo"] = "NADA_QUE_HACER"
            # LA RONDA NO PISA EL CIERRE: si no se hace nada porque esto
            # freno una puja (o no habia reloj), que el motivo lo diga.
            if no_pisa is not None and (no_pisa.get("cortada") or no_pisa.get("frenadas")):
                salida["motivo"] = "NO_PISA_EL_CIERRE"
            # LA PUJA SEGUN LA SEGUNDA: si no se puja porque se esperaba
            # perder (y la de siempre pasaba los topes), que el motivo lo
            # diga. En sombra, el motivo de siempre.
            elif (segunda is not None and not _en_sombra(segunda)
                  and salida["la_puja_segun_la_segunda"]["no_pujadas"]):
                salida["motivo"] = FRENO_SEGUNDA
            # Tambien sin nada que hacer se limpia el libro (17/10/2026):
            # antes solo se limpiaba al ejecutar, y lo que la ronda no
            # pudo comprar se quedaba apuntado como suyo.
            limpio = limpiar_el_libro(libro, foto, snapshot, yo)
            if limpio != libro:
                try:
                    ruta = Path(libro_ruta or LIBRO)
                    ruta.parent.mkdir(parents=True, exist_ok=True)
                    ruta.write_text(json.dumps(limpio, indent=2) + "\n")
                    salida["libro_limpiado"] = sorted(set(libro) - set(limpio))
                except Exception:                   # noqa: BLE001
                    pass
            return salida

        if escritor_factory is None:
            from src.biwenger.write_client import BiwengerWriteClient

            escritor_factory = BiwengerWriteClient

        hechas = ejecutar(acciones, escritor_factory())
        salida["hechas"] = hechas
        if vendedores:
            salida["puerta_apuntadas"] = apuntar_la_puerta(
                hechas, vendedores, piden, fichas, ahora=ahora,
                ruta=(Path(libro_ruta).parent / "la_puerta.jsonl") if libro_ruta else None)

        # El libro, como el de los chollos: lo pujado queda apuntado para
        # revenderlo si se gana; lo vendido sale; lo que ni es nuestro ni
        # tiene puja viva se limpia solo.
        libro = limpiar_el_libro(libro, foto, snapshot, yo)
        for h in hechas:
            pid = str(h.get("player_id"))
            if h.get("accion") == "PUJAR" and h.get("exito"):
                libro[pid] = h.get("importe")
            elif h.get("accion") == "ACEPTAR_OFERTA_DEL_COMPUTER" and h.get("exito"):
                libro.pop(pid, None)
        try:
            ruta = Path(libro_ruta or LIBRO)
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_text(json.dumps(libro, indent=2) + "\n")
        except Exception:                           # noqa: BLE001
            pass

        salida["motivo"] = "EJECUTADA"

    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"ERROR: {type(error).__name__}: {error}"

    return salida
