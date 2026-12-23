"""
LA MEJORA DEL ONCE (12/10/2026)

POR QUE EXISTE

    El dueño, 12/10: «2 días que te he preguntado, 2 días que había
    jugadores en el mercado que eran interesantes para mejorar el XI o
    subían de precio y Pepe no ha hecho nada… Se compra, se ejecuta toda
    la deuda, se aguanta y se vende más caro o se mejora el XI. Revisión
    cada ciclo, que para eso está 24/7». Y: «no se trata de ejecutar mis
    órdenes al pie de la letra, se trata de que entiendas cómo funciona
    el juego».

    Hasta hoy la mejora del once la decidía `scripts/el_fichaje_del_dia.py`
    una vez al día, fuera de Pepe, y con la caja en positivo SIN deuda: el
    12/10 tiró a Iván Romero (por Jutglà, +1,7 puntos por jornada) por
    520.000 € y a Gerard Martín (por Diego Rico, +2,3) por 3,8 M. Los dos
    los tuvo que señalar el dueño.

LA REGLA

    Puntos esperados = puntos por partido x titularidad (la vara E16/E23).

    1. En CADA vuelta fuera de la zona de silencio y con la jornada a
       `HORAS_SIN_COMPRAR` o más (el relevo tiene que llegar en un reset y
       el que sale cobrar la oferta del Computer en el siguiente).
    2. Cambios de uno por uno y de la misma posición (el once no pierde
       su forma): entra uno del Computer de hoy (sano, 3+ partidos, 60 %+
       de titularidad) o uno que ya compró la ronda o los chollos (se lo
       queda el once y deja de revenderse: «se aguanta… o se mejora el
       XI»); sale un titular que no sea intocable ni protegido.
    3. Se busca la COMBINACIÓN (hasta `MAXIMO_POR_VUELTA` cambios) que más
       puntos suma, con al menos `GANANCIA_MINIMA`. Vale meter un cambio
       que pierde un poco de puntos si da caja para otro que gana más
       (cambiar caro por barato para fichar mejor).
    4. La caja, CON deuda: saldo - pujas vivas (las de la ronda y los
       chollos se venden solas) + lo que darán las ventas pendientes y el
       inventario de la ronda (al 95 % de su valor) + lo que dan los que
       salen (al 95 %) - lo que cuestan los que entran (precio + 1 %, E9).
       Tiene que quedar >= - `DEUDA_TOLERADA` si la jornada está a
       `HORAS_CON_DEUDA` o más (dos resets para arreglarlo), y >= 0 si no.
       Y las pujas, dentro de `maximumBid` - `RESERVA`.
    4b. Si la caja de la jornada YA no llega (pujas de la orden, compras
       con deuda) y faltan menos de `HORAS_DEFICIT`: se elige la
       combinación que la devuelve al mínimo perdiendo menos puntos, aunque
       pierda (vender caro y fichar barato antes que quedarse en rojo, que
       son 0 puntos). Antes de esa hora se espera: el premio de la jornada
       recién jugada entra en la caja sin hacer nada.
    5. Salida: el que sale se publica cuando su relevo está dentro, y se
       acepta la oferta del Computer desde el 90 % de su valor; a menos de
       `HORAS_SOLVENCIA` de la jornada y en rojo, la que haya. Si la puja
       se pierde, el que iba a salir se queda.

EL CALENDARIO (12/10/2026, `BORDALAS_EL_CALENDARIO_EN_LA_MEJORA`)

    El dueño, 12/10: «antes de la jornada se mira el calendario… si
    Roberto Fernández… juega en casa del Barça, Atleti y Real Madrid,
    sabes que va a puntuar mal, es mejor venderle y poner a otro
    delantero con mejor calendario; generalmente es mejor tener
    jugadores de los equipos de arriba».

    Con el interruptor puesto, los puntos por jornada de CADA lado de
    cada cambio (el titular que sale, el del Computer que entra y el del
    inventario que se adopta) son el xP de las próximas
    `RONDAS_DEL_CALENDARIO` rondas / esas rondas, de
    `src/analysis/el_calendario_de_puntos.py`: tasa ENCOGIDA hacia la
    media de su posición en el tramo de su equipo (k = 3; un 3 de 3
    partidos no es un 9 de verdad) x la MISMA titularidad de siempre x
    sede (1,06 / 0,94; el portero 1,0) x rival (0,90 top-6, 1,04 el
    resto). Laboratorio del 12/10, n = 564 jugador-partido. Un equipo
    que no juega en una ronda cuenta NEUTRO, nunca cero.

    Es un DESEMPATE: el factor por partido va de 0,846 a 1,102, así que
    para un delantero de 5 puntos el calendario mueve ~1 punto por
    jornada. `GANANCIA_MINIMA` sigue en puntos por jornada. Y una
    guardia explícita: un cambio que con el `esperado` de siempre
    (`sin_calendario`) pierde más de `MARGEN_DEL_CALENDARIO` por jornada
    no se hace, por bueno que lo pinten el calendario y el tramo; uno
    que solo financia (pierde a propósito para dar caja) no puede
    perder con el `esperado` más que `PEOR_FINANCIACION`, como apagado.
    Un jugador mucho mejor nunca se vende por un calendario.

    OJO, EL ENCOGIMIENTO TAMBIÉN MUEVE (k = 3 es juicio, no medida): con
    8 partidos el previo pesa un 27 %. Con el panel del 12/10 14:07,
    Yamal pasa de 10,57 a 8,68 puntos por jornada y Hugo Duro de 1,35 a
    1,78; Roberto Fernández de 6,97 a 5,96 (factor 0,977).

    LAS RONDAS, SOLO LAS PRINCIPALES (la regla del dueño): un adelantado
    o un aplazado (el Levante-Athletic de la J6, el 21/10) lo puntúa
    Biwenger con el once que había al empezar SU jornada. No es una
    ronda que se pueda planear: las tres son las tres próximas ventanas
    principales (`proximas_rondas(..., solo_principales=True)`).

    El contexto (ids, duros, tramos, rondas) se monta UNA vez por vuelta
    en `correr`. Sin clasificación o sin calendario, el `esperado` de
    siempre, y el plan lo dice (`plan["calendario"]`). Cada cambio lleva
    en el plan el xP y el factor medio de cada lado, y con qué vara se
    midió (`medida`): si a un lado le falta el xP, los DOS lados van con
    el `esperado` (nunca uno encogido contra otro crudo).

    Nace APAGADO. Apagado, todo es byte a byte lo de antes.

TRES ARREGLOS QUE VAN SIEMPRE (12/10/2026, el análisis del calendario)

    1. La titularidad de LOS NUESTROS sale de `roster.players` (la
       plantilla entera), no solo de `lineup.players`: `todaLaLiga` no
       la trae nunca, y adoptar a uno de la ronda o los chollos que no
       estaba en el once no funcionaba nunca. Quién puede SALIR sigue
       siendo el once. Y al de la ronda o los chollos se le pide LO
       MISMO que al del Computer para entrar: sano, `PARTIDOS_MINIMOS`
       partidos y `TITULARIDAD_MINIMA` de titularidad (los chollos
       compran sin mirar los minutos: un 12 en un partido con un 40 %
       no es un titular).
    2. EL PARTE DEL RELEVO (la misma regla que `la_orden_del_gestor`):
       para COBRAR al que sale, el que entra tiene que estar 'ok' o
       'warned' (catálogo de la foto o `todaLaLiga`). Publicar siempre
       se puede. En rojo y a menos de `HORAS_ROJO` de la jornada se
       cobra igual: un hueco cuesta un jugador; el rojo, el once entero.
    3. La caja cuenta lo que ESTA vuelta ya hizo (la foto es de antes):
       las pujas que ya puso, las de la orden enteras y las de la ronda
       y los chollos al 7 % (se revenden solas), y lo cobrado al
       Computer entra; el vendido ya no cuenta como venta pendiente ni
       como inventario, ni puede salir otra vez, ni es de la plantilla
       para los cambios vivos (ni el que sale se cobra otra vez, ni se
       cobra al que sale si el que se vendió es su relevo). Solo si el
       estado de la vuelta es DE ESTA vuelta: con más de
       `VUELTA_VIEJA_MINUTOS` (o sin hora), no se cuenta nada de él.

SIN FANTASMAS EN LA CAJA (13/10/2026)

    La orden del gestor no cambia sola (vive hasta el 30/11): vendidos
    Jutglà y Rico, se seguían contando como venta pendiente en cada
    vuelta (+3,1 M que ya estaban en el saldo); perdida la puja por su
    relevo, se contaba una venta que no llega nunca y se restaba una
    puja que ya no existe, y los dos quedaban quietos para siempre.
    Ahora (`las_ventas_de_la_orden`, `la_caja_de_la_jornada`): la venta
    de la orden cuenta si el que sale aún es nuestro y su relevo está
    dentro o con puja viva; la de la mejora, si el que sale aún es
    nuestro y el que entra está dentro o con puja viva (lo que `decidir`
    suelta, ahora antes de la caja); un `fichar` sin puja se resta solo
    si sigue en el mercado del Computer. Y el que la orden vende queda
    quieto (`pendientes`) solo si su relevo está dentro, con puja viva o
    aún en el mercado.

    Al final de cada vuelta encendida escribe `VUELTA_MEJORA` (run_id,
    hora, las `hechas`): el cierre de la jornada corre después.

LA JORNADA DE CADA PAGINA (25/10/2026, `BORDALAS_LA_JORNADA_DE_CADA_PAGINA`)

    El 24/10 Sergi Cardona salia al 0 % con el tablero en la J11: era la
    "Alineacion confirmada J10" de su pagina de FF, no un pronostico. Un
    0 % aqui es un hueco, y un hueco se salta SOLO SI SUBE. Con el
    interruptor, el tablero marca cada ficha que sale de una pagina de
    otra jornada; la que es una CONFIRMADA (11 al 100 %, el resto al 0 %)
    no vale para decidir: el titular sano no sale, y el del Computer o
    el del inventario no entra (`las_de_otra_jornada`,
    `decidir(de_otra_jornada=...)`). Ver el bloque junto a
    `la_jornada_de_cada_pagina_activa`. Nace APAGADO.

LA MEJORA A LA SALIDA (28/10/2026, `BORDALAS_LA_MEJORA_A_LA_SALIDA`)

    Laboratorio del 27/10 (n = 688): el del Computer que no sube en el
    reset de hoy casi nadie lo disputa (4 %) y la puja rival mediana es lo
    que pide. Con el interruptor y LA PUJA EN 9.900 puesta, la puja por el
    que no sube (`priceIncrement` sabido y <= 0) es lo que pide en 9.900
    (`en_9900(precio)`), nunca por debajo; el que sube, el que no se sabe
    y LA PUJA FUERTE, como siempre. La caja del cambio cuenta esa misma
    puja. Ver el bloque junto a `la_mejora_a_la_salida_activa`. Nace
    APAGADO.

EL RELEVO NO SE VENDE (01/11/2026, `BORDALAS_EL_RELEVO_NO_SE_VENDE`)

    Si otro vende al que ENTRA por un cambio antes de que se venda el
    que sale, este modulo suelta el cambio y el que sale ya no se vende
    (Ramon Enriquez por Unai Lopez, la caja de la J12). Con el
    interruptor, `el_relevo` da los que entran por un cambio vivo de
    este libro, leido como lo lee `decidir` (y solo con este modulo
    encendido), y el cierre de la jornada (salvo como ultimo recurso, a
    menos de 20 h y con la caja aun en rojo), el parte vende, las dos
    aceptaciones del motor viejo y el ejecutor competitivo no los
    venden. Aqui no cambia nada. Ver el bloque junto a
    `el_relevo_no_se_vende_activo`. Nace APAGADO.

LA PRIMA QUE GANA (03/11/2026, `BORDALAS_LA_PRIMA_QUE_GANA`)

    Laboratorio del 02/11 22:30: en las 33 subastas disputadas del
    Computer que ganaron los rivales en 30 dias, el ganador pago +11,5 %
    de mediana sobre lo que pedia (p75 +18,3 %); de nuestras 7 disputadas
    perdidas, con +12 % habriamos ganado 6. Con el interruptor, por el del
    Computer que SUBE hoy (o del que no se sabe) y pide de 1 a 8 M, en un
    cambio que suma 0,5 puntos por jornada o mas, a 64 h o mas de la
    jornada, la mejora puja `en_9900(precio x 1,12)` (x 1,18 si el cambio
    suma 1 punto por jornada o mas), nunca por debajo de la de siempre, y
    solo si, ganado ese cambio, la caja de la jornada queda >= 0; si no,
    la de siempre. Donde toca la prima, manda sobre LA PUJA FUERTE; donde
    no, la puja fuerte sigue como siempre. Ver el bloque junto a
    `la_prima_que_gana_activa` (tambien COMO SE ENCIENDE). Nace APAGADO.

LA ORDEN MANDA EN EL CAMBIO (03/11/2026, `BORDALAS_LA_ORDEN_MANDA_EN_EL_CAMBIO`)

    El 03/11 la mejora pujo por Adrian Nino y apunto «entra Adrian, sale
    Boye»; el dueno dijo Roberto. Si la orden del gestor ficha a Adrian
    (su puja sustituye a la de la mejora) y vende por el a otro
    (`vender_si_ficha` Roberto), la mejora guardaba su cambio (la puja
    por Adrian seguia viva): al llegar Adrian se vendian Roberto Y Boye, y
    la caja de la jornada contaba las dos ventas contra una sola puja.
    Con el interruptor, si el que entra por un cambio del libro esta en
    `fichar` de la orden viva Y la orden vende a alguien por el
    (`vender_si_ficha` con ese `si_esta`), el cambio es de la orden: la
    mejora lo suelta en su SALIDA (el que iba a salir vuelve a ser uno
    mas), su caja no cuenta esa venta, no lo vuelve a apuntar mientras
    este en `fichar` y lo dice (`LA_ORDEN_MANDA: suelta ...`). Si la
    orden ficha sin vender a nadie por el, el cambio sigue siendo de la
    mejora. Ver el bloque junto a `la_orden_manda` (tambien COMO SE
    ENCIENDE). Nace APAGADO.

QUE NO HACE

    No toca a Yamal (salvo su llave de lesión), ni a los `proteger` de la
    orden del gestor, ni a nadie que la orden ya esté fichando o
    vendiendo. No sube pujas ni compra a rivales.

    No mira el calendario sin su interruptor, ni para cobrar (al cobrar
    solo manda el parte del relevo). No descuenta las pujas que esta
    vuelta retiró (`CANCELAR_PUJA`): la caja sale más prudente, nunca
    más optimista.

    Corre DESPUÉS del panel (necesita su titularidad), como paso propio
    del workflow: `python -m src.actions.la_mejora_del_once`.
    Nace APAGADA: `BORDALAS_LA_MEJORA_DEL_ONCE`. Nunca lanza.
"""

from __future__ import annotations

import json
import os

from datetime import datetime, timedelta, timezone
from itertools import combinations
from pathlib import Path


ENV = "BORDALAS_LA_MEJORA_DEL_ONCE"
ENV_CALENDARIO = "BORDALAS_EL_CALENDARIO_EN_LA_MEJORA"     # nace APAGADO
ENV_PUJA_FUERTE = "BORDALAS_LA_MEJORA_PUJA_FUERTE"          # nace APAGADO
ENV_SOLO_SI_SUBE = "BORDALAS_LA_MEJORA_SOLO_SI_SUBE"        # nace APAGADO
ENV_PUJA_EN_9900 = "BORDALAS_LA_PUJA_EN_9900"               # nace APAGADO
ENV_LA_JORNADA_DE_CADA_PAGINA = "BORDALAS_LA_JORNADA_DE_CADA_PAGINA"   # nace APAGADO
ENV_A_LA_SALIDA = "BORDALAS_LA_MEJORA_A_LA_SALIDA"          # nace APAGADO
ENV_EL_RELEVO = "BORDALAS_EL_RELEVO_NO_SE_VENDE"            # nace APAGADO
ENV_LA_PRIMA_QUE_GANA = "BORDALAS_LA_PRIMA_QUE_GANA"        # nace APAGADO
ENV_LA_ORDEN_MANDA = "BORDALAS_LA_ORDEN_MANDA_EN_EL_CAMBIO"   # nace APAGADO
RAIZ = Path(__file__).parents[2]
LIBRO = RAIZ / "data" / "trading" / "la_mejora.json"
# El tablero de FF (`futbolfantasy_provider.BOARD_FILE`), para LA JORNADA
# DE CADA PAGINA (25/10/2026): solo se lee con su interruptor.
TABLERO_FF = RAIZ / "data" / "intelligence" / "futbolfantasy_board.json"
# Lo que hizo la mejora en ESTA vuelta (13/10/2026), para el cierre de la
# jornada, que corre después: {"run_id", "generated_at", "hechas"}.
VUELTA_MEJORA = RAIZ / "data" / "trading" / "la_mejora_vuelta.json"
STATUS = RAIZ / "dashboard" / "data" / "status.json"
V10 = RAIZ / "data" / "trading" / "v10_full_autonomous_status.json"

GANANCIA_MINIMA = 0.5            # puntos por jornada, la combinación entera
PEOR_FINANCIACION = -1.5         # lo más que se pierde en un cambio que da caja
MAXIMO_POR_VUELTA = 3
TITULARIDAD_MINIMA = 60
PARTIDOS_MINIMOS = 3
HORAS_SIN_COMPRAR = 40
HORAS_CON_DEUDA = 64
HORAS_DEFICIT = 88               # en rojo, desde aquí se cambia caro por barato
HORAS_SOLVENCIA = 20
DEUDA_TOLERADA = 1_000_000
RESERVA = 1_000_000
SUBE = 1.01                      # la puja (E9)
VENTA = 0.95                     # lo que se espera de la oferta del Computer
SUELO = 0.90                     # lo mínimo que se acepta por el que sale
CANDIDATOS = 25                  # de cada lista, para la combinación

# El horizonte del calendario: tres rondas (el de `el_calendario_de_puntos`,
# HORIZONTE = 3). Se divide entre las rondas que cuenta: puntos por jornada.
# Solo las PRINCIPALES: un aplazado se puntúa con el once de su jornada.
RONDAS_DEL_CALENDARIO = 3

# Lo más que el calendario (y el encogimiento) pueden darle la vuelta a la
# vara de siempre: un cambio que con el `esperado` pierde más de esto por
# jornada no se hace por el calendario. El laboratorio: en tres rondas el
# calendario vale ~1,3 puntos por partido en los extremos; el ejemplo del
# dueño es entre delanteros parecidos.
MARGEN_DEL_CALENDARIO = 0.5

# El estado de la vuelta (`v10_full_autonomous_status.json`) más viejo
# que esto respecto a `ahora` es de OTRA vuelta (con un 429 la v10 no lo
# escribe y se queda el de la anterior): no se cuenta.
VUELTA_VIEJA_MINUTOS = 45

# EL PARTE DEL RELEVO: los mismos que `la_orden_del_gestor.SANOS` y
# `HORAS_ROJO` (12/10/2026). 'warned' (apercibido) juega.
SANOS = frozenset({"ok", "warned"})
HORAS_ROJO = 24

# Lo que cuenta en la caja una puja que se revende sola (ronda, chollos).
SE_REVENDE = 0.07


def activa() -> bool:
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# LA PUJA FUERTE (13/10/2026). El reset del 13/10: las tres pujas a
# precio + 1 % (E9), perdidas -Ivan Romero y Moi Gomez para Pollo17,
# Gerard Martin para Luismi_Haz-; el libro: 59 ganadas y 14 perdidas, nos
# ganan por 200.000 de mediana. E9 es para revender (el margen manda);
# para el ONCE manda el punto: 1 punto por jornada son ~30.000 EUR de
# premio por cada jornada que queda (29), y lo pagado de mas vuelve en
# buena parte en el valor del jugador. Con el interruptor, la puja de un
# cambio que MEJORA (>= `GANANCIA_MINIMA`) sube `PRIMA_POR_PUNTO` por punto
# por jornada, hasta `PRIMA_MAXIMA` encima del +1 %: +2,25 pts -> +10 %.
# Los que solo financian siguen a +1 %. La caja del cambio cuenta la puja
# de verdad. Nace APAGADA.
PRIMA_POR_PUNTO = 0.04
PRIMA_MAXIMA = 0.12


# SOLO SI SUBE (17/10/2026, laboratorio de la revalorización). La mejora
# no miraba el precio: el 14/10 metió a Luismi Cruz (3.252.000) tras 16
# días seguidos bajando. Verificado (price_history, 18/08-16/10): el que
# no sube hoy sube mañana el 2,4 % de las veces (551/23.301); en la lista
# del Computer, del 17/09 al 08/10, pierde -5,9 % de mediana a 7 días
# (n=369, igual en las dos mitades); las 34 compras de Pepe así, -4,44 M.
# Con el interruptor, el que entra del Computer tiene que subir hoy al
# menos la subida mínima de su tramo (la de la ronda). Única excepción:
# tapar un hueco de verdad (el que sale lesionado, sancionado o con menos
# de `TITULARIDAD_HUECO` de titularidad); ahí, a precio + 1 % como siempre.
TITULARIDAD_HUECO = 50
FUERA_DEL_ONCE = {"injured", "sanctioned"}


def la_mejora_solo_si_sube_activa() -> bool:
    """`BORDALAS_LA_MEJORA_SOLO_SI_SUBE`, leído como `activa`. Nunca lanza."""
    try:
        return str(os.environ.get(ENV_SOLO_SI_SUBE, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# LA JORNADA DE CADA PAGINA (25/10/2026)
#
# EL FALLO (24/10/2026). La titularidad de FF sale de la pagina de cada
# equipo, y una pagina no cambia de jornada cuando cambia el tablero: el
# equipo que ya jugo sigue mostrando su "Alineacion confirmada" (11 al
# 100 %, el resto al 0 %) hasta que FF publica la siguiente, y el que
# juega el lunes sigue con el pronostico de la jornada anterior. El panel
# del 24/10 a las 18:10 tenia a Sergi Cardona al 0 % (confirmada de la
# J10) con el tablero ya en la J11. Aqui un 0 % es un hueco
# (`TITULARIDAD_HUECO`): SOLO SI SUBE se salta y la mejora puja por
# cualquier defensa sano con un 60 % o mas. Y aunque no fuera hueco, el
# `esperado` (o el xP) del que sale vale 0 y el cambio sale gratis en
# puntos. El 24/10 a las 19:30 el log ya avisaba: «puede pujar sola desde
# el dom leyendo el 0 % de Cardona».
#
# Medido: ~21 % de las horas-equipo de la semana son de una pagina de otra
# jornada, todas entre el viernes a las 23:00 y el martes; y la mejora
# puede comprar todo el fin de semana (la jornada que cuenta es la
# siguiente, y `en_curso` solo frena las ventas). En octubre, 4 de las
# ultimas 15 pujas de la casa salieron dentro de esas ventanas (la ronda,
# el motor viejo y la orden; ninguna aun de la mejora).
#
# Con el interruptor (el MISMO que marca el tablero, en
# `futbolfantasy_provider`), la titularidad de una CONFIRMADA de otra
# jornada no vale para decidir (`las_de_otra_jornada`):
#
#     QUIEN SALE. El titular SANO ('ok' o 'warned', `SANOS`) marcado no
#     es candidato a salir en esta vuelta, ni como hueco ni como cambio.
#     Se espera a la pagina de la jornada que toca: de 3 a 13 horas
#     despues de un partido del fin de semana, el martes para los del
#     lunes; la mejora puede comprar hasta 40 horas antes del cierre (el
#     jueves a las 04:45 para un viernes). El lesionado o sancionado
#     sigue siendo hueco, como siempre, y el que esta en duda tambien
#     puede serlo: 'doubt' con un 0 % en la ultima confirmada suele ser
#     un hueco de verdad (no jugo con un golpe), y se mide como antes.
#
#     QUIEN ENTRA (revision del 25/10/2026). El del Computer o el del
#     inventario marcado no entra en esta vuelta: un 100 % de la
#     confirmada de la J10 pasa el 60 % y le pone un `esperado` que gana
#     a cualquier pronostico de verdad de la J11 (Chust y Unai Lopez el
#     24/10), y el +1 % de un hueco iria a el. Un 0 % viejo ya lo dejaba
#     fuera; ahora ademas se dice. Salen en
#     `plan["de_otra_jornada_entran"]`.
#
# SOLO LAS CONFIRMADAS (revision del 25/10/2026). La primera version
# congelaba toda pagina de otra jornada. Con las 20 paginas de verdad del
# 25/10 a las 08:15 y el tablero en la J11, eran 10 equipos (254 de las
# 511 filas de sus paginas): todas POSIBLES de la J10 de equipos que aun
# no habian jugado, ninguna confirmada. El 24/10 entre las 16:40 y las
# 17:21 UTC, 13 de 17 paginas, de las que solo 4 eran confirmadas
# (Espanyol, Racing, Valencia, Villarreal). Un pronostico de la jornada
# anterior es lo mejor que hay (error medio 11,0 contra 16,7, ver el
# proveedor) y se usa como siempre.
# Lo que no vale es la confirmada: 11 al 100 % y el resto al 0 %, sin
# nada de pronostico. Tambien la confirmada cuya jornada no se pudo leer
# (FF cambia la pagina, o sus marcas no coinciden): mientras la mejora
# puede comprar (40 horas o mas antes del cierre) una confirmada solo
# puede ser de un partido ya jugado o jugandose.
#
# SIN SILENCIOS. Si a menos de `AVISO_ANTES_DE_CERRAR` horas de dejar de
# comprar (`HORAS_SIN_COMPRAR`) sigue habiendo titulares congelados, el
# plan lo dice (`plan["de_otra_jornada_aviso"]`) y `main` lo grita: la
# ventana se cierra sin cambios para ellos. Y `correr` lee del tablero
# sus alarmas (`metadata.matchday_alarms`: la jornada del tablero no
# cuadra con ninguna pagina, o ninguna pagina dice la suya) y los
# equipos sin jornada legible (`metadata.pages_without_matchday`), y
# `main` los imprime.
#
# Lo que NO toca: el once, el cierre, el xP ni el panel: ven los mismos
# numeros. Sin la marca en el tablero (tablero de antes del interruptor,
# fichero que no esta), lo de siempre.
#
# Nace APAGADO. Apagado, `correr` ni abre el tablero y `decidir` es byte a
# byte lo de antes.
AVISO_ANTES_DE_CERRAR = 24


def la_jornada_de_cada_pagina_activa() -> bool:
    """`BORDALAS_LA_JORNADA_DE_CADA_PAGINA`, leido como `activa` (al
    llamarse). Nace APAGADO. Nunca lanza."""
    try:
        return str(os.environ.get(ENV_LA_JORNADA_DE_CADA_PAGINA, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def sube_de_verdad(ficha, precio=None) -> bool:
    """
    El de `ficha` (`todaLaLiga`: price, price_increment) sube hoy al menos
    la subida mínima de su tramo de precio (`la_ronda_de_la_manana.
    la_subida_minima`). Sin dato, no. Pura, nunca lanza.
    """
    try:
        from src.actions.la_ronda_de_la_manana import la_subida_minima
        f = ficha or {}
        sube = _int(f.get("price_increment"))
        if sube is None:
            sube = _int(f.get("priceIncrement"))
        minima = la_subida_minima(_int(f.get("price")) or _int(precio))
        return sube is not None and minima is not None and sube > 0 and sube >= minima
    except Exception:                               # noqa: BLE001
        return False


def la_puja_en_9900_activa() -> bool:
    """`BORDALAS_LA_PUJA_EN_9900` (17/10, laboratorio: la puja del once
    terminada en 9.900 gana los empates; ver `la_ronda_de_la_manana.
    en_9900`). Nunca lanza."""
    try:
        return str(os.environ.get(ENV_PUJA_EN_9900, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# LA MEJORA A LA SALIDA (28/10/2026, laboratorio del 27/10 + el esceptico)
#
# Con LA PUJA EN 9.900 la mejora puja por el del Computer
# `en_9900(precio + 1 %)`, suba o no. Medido sobre las subastas del
# Computer (n = 688): el que NO sube en el reset de hoy (`priceIncrement`
# <= 0) solo se lo disputa alguien el 4 % de las veces, y la puja rival
# mediana es +0,0 % (lo que pide). Lo que pide redondeado al primer
# ...9.900 (`en_9900(precio)`) gana el 98 % en la primera mitad y el
# 100 % en la segunda: probado fuera de muestra.
#
# Lo que se ahorra por compra: nada por debajo de 1 M (el +1 % cae en el
# mismo ...9.900), ~13.500 de 1 a 3 M y ~50.000 de 3 M para arriba. De
# 3 M para arriba se esperan ~2 puntos mas de pujas perdidas ante las de
# Pollo17 (lo que pide + 7.000 / + 27.000): aceptado.
#
# Con el interruptor, y SOLO con LA PUJA EN 9.900 puesta (sin ella, el
# +1 % a miles de siempre), la puja por el del Computer que no sube hoy
# es `en_9900(precio)`: nunca por debajo de lo que pide (`precio`, el del
# mercado) ni por encima de la de siempre. "No sube" es una subida
# SABIDA y <= 0 (`la_subida_de_hoy`): sin dato o con basura no se sabe, y
# va la de siempre. El que sube, aunque sea poco, como siempre. Con LA
# PUJA FUERTE (apagada en produccion) nada cambia: su vara compara contra
# la puja de siempre. Lo que ya es nuestro (adoptar) no puja.
#
# La puja nueva es la del que entra (`entran`): de ella salen el `coste`,
# la `caja` del cambio, lo que decide si cabe (`la_mejor_combinacion`),
# la `caja_despues`, el importe de la accion y lo que `correr` apunta en
# el libro. No hay otro sitio que la vuelva a calcular. El plan dice a
# quienes de los elegidos se puja asi (`plan["a_la_salida"]`, sus ids).
#
# Nace APAGADO. Apagado, `decidir` es byte a byte el de antes.

def la_mejora_a_la_salida_activa() -> bool:
    """`BORDALAS_LA_MEJORA_A_LA_SALIDA`, leido como `activa` (al
    llamarse). Nace APAGADO. Nunca lanza."""
    try:
        return str(os.environ.get(ENV_A_LA_SALIDA, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def la_subida_de_hoy(ficha) -> int | None:
    """Lo que sube hoy el de `ficha` (`price_increment` de `todaLaLiga`
    o, si falta o es basura, `priceIncrement` del catalogo), como
    entero. None si no se sabe (sin dato o con basura). Pura, nunca
    lanza."""
    try:
        if not isinstance(ficha, dict):
            return None
        for clave in ("price_increment", "priceIncrement"):
            sube = _int(ficha.get(clave))
            if sube is not None:
                return sube
        return None
    except Exception:                               # noqa: BLE001
        return None


def la_puja_a_la_salida(precio, ficha, de_siempre):
    """La puja por el del Computer con LA MEJORA A LA SALIDA: si `ficha`
    NO sube hoy (`la_subida_de_hoy` sabida y <= 0), lo que pide en 9.900
    (`en_9900(precio)`), nunca por debajo de `precio` ni por encima de
    `de_siempre`. Si sube, si no se sabe o con basura, `de_siempre`.
    Pura, nunca lanza."""
    try:
        sube = la_subida_de_hoy(ficha)
        if sube is None or sube > 0:
            return de_siempre
        from src.actions.la_ronda_de_la_manana import en_9900

        pide = _int(precio)
        if pide is None or pide <= 0:
            return de_siempre
        puja = en_9900(pide)
        if not isinstance(puja, int) or isinstance(puja, bool) or puja < pide:
            return de_siempre
        if isinstance(de_siempre, int) and not isinstance(de_siempre, bool):
            return min(puja, de_siempre)
        return puja
    except Exception:                               # noqa: BLE001
        return de_siempre


def la_puja_fuerte_activa() -> bool:
    """`BORDALAS_LA_MEJORA_PUJA_FUERTE`, leído como `activa`. Nunca lanza."""
    try:
        return str(os.environ.get(ENV_PUJA_FUERTE, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def la_puja_fuerte(precio, puntos) -> int:
    """Precio x (1 % + `PRIMA_POR_PUNTO` por punto, hasta `PRIMA_MAXIMA`),
    a miles. Con basura, la de siempre. Pura, nunca lanza."""
    try:
        prima = min(PRIMA_MAXIMA, PRIMA_POR_PUNTO * max(0.0, float(puntos)))
        return int(round(int(precio) * (SUBE + prima), -3))
    except Exception:                               # noqa: BLE001
        try:
            return la_puja(int(precio))
        except Exception:                           # noqa: BLE001
            return 0


def con_puja_fuerte(cambio: dict, precio) -> dict:
    """El cambio con la puja fuerte, si mejora y hay que pujar; si no, tal
    cual. La caja del cambio pasa a contar la puja nueva. Pura."""
    try:
        if (cambio.get("ya_es_nuestro") or not precio
                or cambio.get("puntos") is None or cambio["puntos"] < GANANCIA_MINIMA):
            return cambio
        puja = la_puja_fuerte(precio, cambio["puntos"])
        if puja <= (cambio.get("puja") or 0):
            return cambio
        return {**cambio, "caja": cambio["caja"] + (cambio.get("puja") or 0) - puja,
                "puja": puja, "prima": round(puja / int(precio) - 1, 4)}
    except Exception:                               # noqa: BLE001
        return cambio


# LA PRIMA QUE GANA (03/11/2026, laboratorio del 02/11 22:30 y la puja
# por Adrian Nino del 03/11)
#
# El tablon de 30 dias: en las 33 subastas disputadas del Computer que
# ganaron los rivales, el ganador pago +11,5 % de mediana sobre lo que
# pedia el Computer (p75 +18,3 %): +14,2 % por los titulares que suben de
# 1 a 3 M, +10,1 % de 3 a 8 M y +16 % por encima de 8 M. Contra los que
# suben fuerte, +10 % gana el 31 %, +12 % el 46 %, +14 % el 54 % y +18 %
# el 62 %. La mejora pujaba +1 % (o lo que pide en 9.900 por el que no
# sube) y de nuestras 7 disputadas perdidas, con +12 % habriamos ganado
# 6. El 03/11 pujo 4.429.900 (+1,1 %) por Adrian Nino, que subia 170.000
# al dia.
#
# Con el interruptor, la puja por el del Computer que SUBE hoy, o del que
# no se sabe (`la_subida_de_hoy` sin saber o > 0: la misma vara que LA
# MEJORA A LA SALIDA usa para el que no sube), y pide de `PRIMA_DESDE` a
# `PRIMA_HASTA` (los dos bordes dentro), es `en_9900(precio x 1,12)`, y
# `en_9900(precio x 1,18)` si el cambio suma `PUNTOS_DE_LA_PRIMA_FUERTE`
# o mas por jornada (`la_puja_de_la_prima`): nunca por debajo de lo que
# pide ni de la puja de siempre. Solo a `HORAS_DE_LA_PRIMA` o mas de la
# jornada (dos resets por delante para arreglar lo que salga mal), y solo
# en un cambio que mejora de verdad: `GANANCIA_MINIMA` (0,5) o mas por
# jornada. El cambio pequeno que entra para financiar a otro (de -1,5 a
# 0,5) va por su caja, no por el jugador: con prima daria menos caja a lo
# que de verdad mejora (revision del 03/11). Por debajo de 1 M, por
# encima de 8 M, el que no sube, el cambio pequeno, lo que ya es nuestro
# y a menos de 64 h: lo de siempre.
#
# La caja. Cada cambio que puede llevar la prima entra en la combinacion
# DOS veces: con la puja de siempre y con la prima (`con_la_prima`, que
# lleva `prima_que_gana` y su `caja` con la puja nueva), y
# `la_mejor_combinacion` elige una o ninguna. Con la prima, GANADO ese
# cambio, la caja de la jornada tiene que quedar >= 0, no solo >= el
# minimo, con lo peor del resto de la combinacion (los que dan caja,
# perdidos; los que la quitan, ganados: un cambio que da caja no paga la
# prima de otro). Las pujas, dentro de `maximumBid` disponible (ya sin
# las pujas vivas) y de lo libre de la hucha, como siempre. Si no cabe,
# ese cambio va con la puja de siempre. A igualdad de puntos gana la
# combinacion con mas primas y despues la que deja mas caja: la prima
# nunca hace perder un cambio. La puja elegida es la de todo: la `caja`
# del cambio, la `caja_despues`, el importe del PUJAR y lo que `correr`
# apunta en el libro. El plan dice a quien se puja con prima
# (`plan["prima_que_gana"]`: {id: prima}), a quien no le cupo
# (`plan["prima_que_no_cabe"]`: ids, solo si hay) y, si en esta vuelta
# la prima no podia pujar, por que (`plan["prima_que_gana_quieta"]`:
# no se escribe, fuera de la ventana de comprar, a menos de 64 h o el
# dia del jugador de la hucha). `main` lo dice siempre que esta
# encendida: un ensayo que no la ve actuar lo dice, no sale verde mudo.
#
# LA PUJA FUERTE (`BORDALAS_LA_MEJORA_PUJA_FUERTE`, apagada, queda como
# esta): la prima manda sobre ella SOLO donde toca la prima (nunca por
# debajo de la fuerte). Donde no toca (el que no sube, menos de 1 M, mas
# de 8 M, el cambio pequeno, a menos de 64 h) o no cabe, la fuerte puja
# como siempre (hasta +13 %, a miles) y sigue apagando LA MEJORA A LA
# SALIDA. Las dos juntas no estan medidas: la fuerte, fuera del YAML. Con
# LA MEJORA A LA SALIDA no se cruza (es para el que no sube). LA HUCHA:
# el dia de su jugador (`en_juego`), ninguna prima; lo libre y el
# deficit, como siempre.
#
# EL INTERRUPTOR se lee en UN sitio (`la_prima_que_gana_activa`, desde
# `correr`) y vale lo mismo que el paso 0, el tablon y el ensayo dan por
# encendido (`el_paso_0.ENCENDIDO`: "1", "true", "si", "sí", "yes",
# "on"): lo que el panel dice encendido, la mejora lo corre encendido.
#
# COMO SE ENCIENDE (revisiones del 03/11):
#   1. Un solo commit: `BORDALAS_LA_PRIMA_QUE_GANA: "1"` en el YAML, el
#      `config/paso_0.json` que deja `python scripts/run_validation_gate.py
#      --paso-0` sobre ese mismo arbol y la verja normal en 3.11 y 3.13.
#      Sin el paso 0, `test_el_paso_0_no_se_olvida_v1` pone roja la verja
#      de la vuelta y no corre nada. Un interruptor cada vez.
#   2. El ensayo, a 64 h o mas de la jornada y fuera de la zona de
#      silencio (04:45-07:00 de Madrid): vale solo si la mejora dice "con
#      la prima que gana" o "sin la prima que gana"; si dice "quieta", no
#      ha probado nada. Para la J12 (vie 06/11 21:00) la ventana acaba el
#      mie 04/11 a las 05:00; si no, en el paron (10-17/11).
#   3. Las pujas de la mejora ya vivas (+1 %) no suben: la mejora no
#      vuelve a pujar por quien ya tiene puja nuestra. Se dejan o se
#      retiran a mano para que la vuelta siguiente puje con la prima.
#   4. La caja >= 0 es la de la mejora (el que sale, al 95 %). Si se
#      vende peor o tarde, la jornada puede empezar algo en rojo y el
#      cierre vende; con el premio de la jornada, no.
#
# Nace APAGADO. Apagado, `decidir` y `la_mejor_combinacion` son byte a
# byte los de antes.
PRIMA_QUE_GANA = 12                 # % sobre lo que pide
PRIMA_QUE_GANA_FUERTE = 18          # % si el cambio suma >= PUNTOS_DE_LA_PRIMA_FUERTE
PUNTOS_DE_LA_PRIMA_FUERTE = 1.0     # puntos por jornada
PRIMA_DESDE = 1_000_000
PRIMA_HASTA = 8_000_000
HORAS_DE_LA_PRIMA = 64


# Lo que vale como encendido: lo mismo que `el_paso_0.ENCENDIDO` (el
# paso 0, el tablon, el panel y el ensayo). Escrito aqui para no importar
# nada al leerlo; `test_la_prima_que_gana_v1` mira que sean iguales.
ENCENDIDA = frozenset({"1", "true", "si", "sí", "yes", "on"})


def la_prima_que_gana_activa() -> bool:
    """`BORDALAS_LA_PRIMA_QUE_GANA`, leido como `activa` (al llamarse,
    solo desde `correr`). Encendida con lo que el paso 0 da por
    encendido (`ENCENDIDA`); cualquier otra cosa, apagada. Nace APAGADO.
    Nunca lanza."""
    try:
        return str(os.environ.get(ENV_LA_PRIMA_QUE_GANA, "")).strip().lower() in ENCENDIDA
    except Exception:                               # noqa: BLE001
        return False


def la_puja_de_la_prima(precio, puntos, de_siempre=None) -> int | None:
    """La puja de LA PRIMA QUE GANA por uno que pide `precio`:
    `en_9900(precio x 1,12)`, o `x 1,18` si `puntos` (por jornada) llega a
    `PUNTOS_DE_LA_PRIMA_FUERTE`; nunca por debajo de `precio` ni de
    `de_siempre`. None si `precio` no esta de `PRIMA_DESDE` a
    `PRIMA_HASTA` o es basura. En enteros (ni un euro de coma flotante).
    Pura, nunca lanza."""
    try:
        pide = _int(precio)
        if pide is None or not PRIMA_DESDE <= pide <= PRIMA_HASTA:
            return None
        try:
            fuerte = puntos is not None and float(puntos) >= PUNTOS_DE_LA_PRIMA_FUERTE
        except (TypeError, ValueError):
            fuerte = False
        pct = PRIMA_QUE_GANA_FUERTE if fuerte else PRIMA_QUE_GANA
        from src.actions.la_ronda_de_la_manana import en_9900

        puja = en_9900(-(-pide * (100 + pct) // 100))
        if not isinstance(puja, int) or isinstance(puja, bool):
            return None
        puja = max(puja, pide)
        siempre = _int(de_siempre)
        return puja if siempre is None else max(puja, siempre)
    except Exception:                               # noqa: BLE001
        return None


def con_la_prima(cambio, precio, ficha, horas_jornada) -> dict | None:
    """La otra cara de `cambio` con LA PRIMA QUE GANA, o None si no le
    toca: lo que ya es nuestro, sin puja, un cambio de menos de
    `GANANCIA_MINIMA` puntos por jornada (el que financia), el que no
    sube hoy (`ficha`, la de `todaLaLiga`: `la_subida_de_hoy` sabida y
    <= 0), lo que pide (`precio`) fuera de 1 a 8 M, a menos de
    `HORAS_DE_LA_PRIMA` de la jornada o una puja que no pasa de la de
    siempre. La nueva lleva su `puja`, su `caja` con esa puja,
    `prima_que_gana` (sobre lo que pide) y `puja_de_siempre`. Pura, nunca
    lanza."""
    try:
        if not isinstance(cambio, dict) or cambio.get("ya_es_nuestro"):
            return None
        if horas_jornada is None or not float(horas_jornada) >= HORAS_DE_LA_PRIMA:
            return None
        # Solo en el cambio que mejora de verdad: el que financia va por
        # su caja (revision del 03/11).
        puntos = cambio.get("puntos")
        if isinstance(puntos, bool) or not float(puntos) >= GANANCIA_MINIMA:
            return None
        sube = la_subida_de_hoy(ficha)
        if sube is not None and sube <= 0:
            return None
        de_siempre = _int(cambio.get("puja"))
        caja = _int(cambio.get("caja"))
        if de_siempre is None or de_siempre <= 0 or caja is None:
            return None
        puja = la_puja_de_la_prima(precio, cambio.get("puntos"), de_siempre)
        if puja is None or puja <= de_siempre:
            return None
        # La `prima` de LA PUJA FUERTE es la de la puja de siempre: aqui
        # manda la de la prima que gana.
        otra = {k: v for k, v in cambio.items() if k != "prima"}
        return {**otra, "caja": caja + de_siempre - puja, "puja": puja,
                "prima_que_gana": round(puja / _int(precio) - 1, 4),
                "puja_de_siempre": de_siempre}
    except Exception:                               # noqa: BLE001
        return None


def la_prima_quieta(puede_escribir, horas_jornada, hucha=None) -> str | None:
    """Por que LA PRIMA QUE GANA no puede pujar en esta vuelta, o None si
    puede: no se escribe (la zona de silencio), sin horas a la jornada,
    fuera de la ventana de comprar (`HORAS_SIN_COMPRAR`), a menos de
    `HORAS_DE_LA_PRIMA` o el dia del jugador de la hucha (`hucha` activa
    y `en_juego`). Solo para decirlo (`plan["prima_que_gana_quieta"]`);
    no decide nada. Pura, nunca lanza."""
    try:
        if not puede_escribir:
            return "no se escribe en esta vuelta (zona de silencio)"
        try:
            horas = float(horas_jornada)
        except (TypeError, ValueError):
            horas = None
        if horas is None or horas != horas:
            return "sin horas a la jornada"
        if horas < HORAS_SIN_COMPRAR:
            return (f"a {horas:.1f} h de la jornada: la mejora ya no compra "
                    f"(desde {HORAS_SIN_COMPRAR} h)")
        if horas < HORAS_DE_LA_PRIMA:
            return (f"a {horas:.1f} h de la jornada: la prima es a "
                    f"{HORAS_DE_LA_PRIMA} h o mas")
        if isinstance(hucha, dict) and hucha.get("en_juego"):
            from src.analysis import la_hucha as _la_hucha

            if _la_hucha.esta_activa(hucha):
                return "el dia del jugador de la hucha"
        return None
    except Exception:                               # noqa: BLE001
        return None


def el_calendario_activo() -> bool:
    """`BORDALAS_EL_CALENDARIO_EN_LA_MEJORA`, leído como `activa`. Nace
    APAGADO. Nunca lanza."""
    try:
        return str(os.environ.get(ENV_CALENDARIO, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


# EL RELEVO NO SE VENDE (01/11/2026, `BORDALAS_EL_RELEVO_NO_SE_VENDE`;
# el parte de la plantilla de las 19:10 y el laboratorio del 01/11)
#
# EL FALLO. Un cambio de este libro es «X entra por Y» ({X: {"sale": Y}}):
# Y se vende cuando X ya esta dentro. Si otro vende a X antes de que se
# venda Y, `decidir` suelta el cambio ("sin relevo, el que sale se
# queda") e Y NO se vende: la caja de la jornada se queda sin lo que iba a
# dar y la ronda puede empezar en rojo (0 puntos el once entero). Y nadie
# guardaba a X: el cierre lee este libro pero solo aparta a Y
# (`el_cierre_de_la_jornada.la_mejora`), y para los demas X es un
# suplente mas. El caso: Ramon Enriquez entra por Unai Lopez (adoptado de
# los chollos el 30/10). El mie 04/11 a las 07:15, con Ivan perdido y Unai
# sin vender (caja -1.990.776), el unico candidato del cierre era Ramon,
# con una oferta de 409.200 que pasa el 90 %; y el motor viejo podia
# aceptarla de madrugada (el cluster que caduca), porque Ramon no esta en
# `conservar`.
#
# LA REGLA. Con el interruptor, `el_relevo` da los que ENTRAN por un
# cambio vivo de este libro, y no los venden: el cierre de la jornada
# (se publican como cualquier suplente, publicar no es vender, pero no
# se eligen para cobrar salvo como ultimo recurso, ver abajo), el parte
# vende (`EL_RELEVO`), las dos aceptaciones del motor viejo
# (`autopilot_executor`: la oferta de solvencia y la de antes de caducar,
# junto a `_conservados`, `_aguanta` y `_rota`) y el ejecutor competitivo
# (`competitive_live_executor`: ni aceptar ni contraofertar la oferta de
# un rival por el). La rotacion ya no los
# tocaba (`los_que_otros_venden._de_la_mejora` trae las claves); la ronda
# y los chollos solo venden lo de sus libros, y la adopcion lo saca de
# ellos; la mejora no vende a sus `vivos`.
#
# VIVO, COMO LO LEE LA MEJORA (`decidir`, 5. SALIDA): la clave es el que
# entra y `sale` el que sale. Con `plantilla` (el cierre y el parte la
# saben), solo cuenta el cambio cuyo que sale y cuyo que entra son
# nuestros: con el que sale ya vendido el cambio esta hecho y el relevo
# vuelve a ser uno mas; el que entra con la puja aun viva no se puede
# vender. Sin `plantilla` (el motor viejo solo ve la oferta), todo el que
# entra del libro: la mejora lo limpia en su vuelta (corre despues del
# motor viejo), asi que el relevo de un cambio que ella acaba de cerrar
# queda guardado como mucho una vuelta mas. Del lado del plan.
#
# SIN LIBRO QUE LEER. Sin fichero no hay cambios vivos: nadie
# (`SIN_LIBRO`). Si no se puede leer o no es un libro, no se sabe quien
# entra: lo de main (nadie) y el motivo, para el log y el plan del cierre
# (`LIBRO_ILEGIBLE`, `NO_ES_UN_LIBRO`). No se guarda «a todos por si
# acaso»: la mejora lo lee igual (`_leer` da {}), suelta todos sus
# cambios en su vuelta y ya no vende a ninguno de los que salen; guardar
# al relevo de un cambio que ya no existe solo le quitaria al cierre lo
# que necesita para la caja. Un cambio cuya clave o cuyo `sale` no es un
# numero no existe para la mejora (lo suelta o no lo lee), y aqui
# tampoco.
#
# SOLO MIENTRAS LA MEJORA CORRE (revision del 01/11). Guardar al que
# entra solo tiene sentido si alguien va a vender al que sale, y ese es
# este modulo. Con `BORDALAS_LA_MEJORA_DEL_ONCE` apagado (su
# interruptor de parada) el libro se queda viejo y nadie vende al que
# sale: guardar tambien al que entra los congelaba a los dos (y al motor
# viejo, que no sabe la plantilla, para siempre). Asi que con la mejora
# apagada, nadie (`MEJORA_APAGADA`). Un ERROR de una vuelta de la mejora
# NO suelta la guardia: su fichero de la vuelta no trae el motivo, y una
# vuelta fallida suelta es justo el hueco del fallo (otro vende al que
# entra y la vuelta siguiente la mejora suelta el cambio); si la mejora
# falla siempre, a menos de `HORAS_SOLVENCIA` el cierre vende al que
# entra como ultimo recurso (`el_cierre_de_la_jornada.decidir`).
#
# EL ULTIMO RECURSO ES DEL CIERRE (revision del 01/11). Guardar al que
# entra no puede dejar la ronda en rojo: si a menos de 20 h aun falta
# caja y el que sale no se ha vendido (sin oferta del Computer, con la
# oferta bajo su suelo, o la mejora parada por EL PARTE DEL RELEVO o con
# el saldo en positivo y la caja en rojo por una puja viva), el cierre
# vende al que entra como vende cualquier suplente. Lo de main, pero a
# ultima hora y solo si hace falta.
#
# Nace APAGADO. Apagado, vacio y sin abrir nada: los cuatro enganches
# son main byte a byte (`test_el_relevo_no_se_vende_v1`, una huella por
# version de Python).

def el_relevo_no_se_vende_activo() -> bool:
    """`BORDALAS_EL_RELEVO_NO_SE_VENDE`, leido como `activa` (al
    llamarse). Es el UNICO sitio que lo lee: los enganches llaman a
    `el_relevo` o `los_que_entran`. Nace APAGADO. Nunca lanza."""
    try:
        return str(os.environ.get(ENV_EL_RELEVO, "")).strip().lower() in {
            "1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def el_relevo(libro=None, *, ruta=None, plantilla=None) -> dict:
    """
    EL RELEVO NO SE VENDE: los que entran por un cambio vivo del libro de
    la mejora (ver el bloque de arriba).

        libro      el libro ya leido ({entra: {"sale", ...}}); None: se
                   lee de `ruta` (por defecto `LIBRO`, al llamar)
        plantilla  los ids nuestros (sin lo vendido en esta vuelta): con
                   ella solo cuenta el cambio cuyo que sale y cuyo que
                   entra son nuestros; None, todo el que entra del libro

    `{"activo", "motivo", "entran": frozenset, "detalle"}`. `motivo`:
    APAGADO (y no se abre nada), MEJORA_APAGADA (la mejora del once
    apagada: nadie vende al que sale, asi que no se guarda al que entra;
    tampoco se abre nada), SIN_LIBRO, LIBRO_ILEGIBLE, NO_ES_UN_LIBRO,
    LEIDO o ERROR; sin LEIDO, `entran` vacio (lo de main). Nunca lanza.
    """
    salida = {"activo": False, "motivo": "APAGADO", "entran": frozenset(), "detalle": None}
    try:
        if not el_relevo_no_se_vende_activo():
            return salida
        salida["activo"] = True
        if not activa():
            salida["motivo"] = "MEJORA_APAGADA"
            salida["detalle"] = (f"{ENV} apagado: nadie vende al que sale, "
                                 "el que entra es uno mas")
            return salida
        if libro is None:
            camino = Path(LIBRO if ruta is None else ruta)
            try:
                texto = camino.read_text(encoding="utf-8")
            except FileNotFoundError:
                salida["motivo"] = "SIN_LIBRO"
                return salida
            except (OSError, ValueError) as error:
                salida["motivo"] = "LIBRO_ILEGIBLE"
                salida["detalle"] = f"{camino.name}: {type(error).__name__}: {error}"
                return salida
            try:
                libro = json.loads(texto)
            except ValueError as error:
                salida["motivo"] = "LIBRO_ILEGIBLE"
                salida["detalle"] = f"{camino.name}: {type(error).__name__}: {error}"
                return salida
        if not isinstance(libro, dict):
            salida["motivo"] = "NO_ES_UN_LIBRO"
            salida["detalle"] = f"un {type(libro).__name__}, no un dict"
            return salida

        def _id(x):
            try:
                return _int(x)
            except Exception:                       # noqa: BLE001
                return None

        nuestros = None
        if plantilla is not None:
            nuestros = {i for i in (_id(x) for x in plantilla) if i is not None}
        entran = set()
        for clave, cambio in libro.items():
            entra = _id(clave)
            sale = _id(cambio.get("sale")) if isinstance(cambio, dict) else None
            if entra is None or sale is None:
                continue
            if nuestros is not None and (entra not in nuestros or sale not in nuestros):
                continue
            entran.add(entra)
        salida["motivo"] = "LEIDO"
        salida["entran"] = frozenset(entran)
        return salida
    except Exception as error:                      # noqa: BLE001
        return {"activo": bool(salida.get("activo")), "motivo": "ERROR",
                "entran": frozenset(), "detalle": f"{type(error).__name__}: {error}"}


def los_que_entran(libro=None, *, ruta=None, plantilla=None) -> frozenset:
    """Solo los ids de `el_relevo`: lo que leen el motor viejo y quien no
    necesite el motivo. Apagado, vacio y sin abrir nada. Nunca lanza."""
    try:
        return el_relevo(libro, ruta=ruta, plantilla=plantilla)["entran"]
    except Exception:                               # noqa: BLE001
        return frozenset()


# LA ORDEN MANDA EN EL CAMBIO (03/11/2026, `BORDALAS_LA_ORDEN_MANDA_EN_EL_CAMBIO`;
# la supervision del 03/11 12:20 y la revision encendida de LA PRIMA QUE
# GANA)
#
# EL FALLO. Un cambio de este libro es «X entra por B» ({X: {"sale": B}}).
# Si el gestor coge a X con la orden (`fichar` X: su puja SUSTITUYE a la
# de la mejora, `la_orden_del_gestor.decidir`) y vende por el a OTRO
# (`vender_si_ficha` A con `si_esta` X), la mejora no soltaba su cambio:
# su SALIDA (5. de `decidir`) lo guarda mientras haya una puja viva por
# X, y la hay (la de la orden). Al llegar X se vendian A (la orden) y B
# (la mejora) por un solo fichaje; `la_caja_de_la_jornada` contaba las
# dos ventas contra la misma puja (la mejora podia gastar dinero que no
# existe); y el cierre, el parte, la rotacion y el motor viejo seguian
# viendo a B de salida por X. El 03/11 (Adrian Nino: la mejora por Boye,
# el dueno por Roberto) el gestor lo hizo en dos pasos: Adrian a
# `no_pujar` para que la mejora soltara el cambio, y `fichar` una vuelta
# despues.
#
# LA REGLA. Con el interruptor, el cambio {X: B} es de la orden si la
# orden VIVA (encendida, `BORDALAS_LA_ORDEN_DEL_GESTOR`, y valida a
# `ahora`, `la_orden_del_gestor.validar`: la que de verdad puja por X)
#
#     a) ficha a X (`fichar`), y
#     b) VENDE A ALGUIEN POR X: un jugador de `vender_si_ficha` que sigue
#        siendo nuestro (la plantilla de la foto, con lo que esta vuelta
#        ya cobro: la orden acaba de venderlo por X), cuyo relevo es X (el
#        `si_esta` general o el suyo: los que le pide
#        `las_ventas_de_la_orden`), que la orden de verdad vende (con
#        `si_esta` general, o sin el si todos llevan el suyo: lo de
#        `la_orden_del_gestor.decidir`) y que no es solo la red del
#        ultimo recurso (`si_saldo_negativo`: esa venta es por el rojo, no
#        por el fichaje).
#
# Si la orden ficha a X sin vender a nadie por el (solo sube o hace suya
# la puja de la mejora), el cambio sigue siendo de la mejora: B es la
# unica venta por X, como en main. (Revision ON del 03/11: soltarlo ahi
# dejaba la J12 en rojo, sin nadie que vender por X y sin candidatos para
# el cierre.) Cuando manda la orden:
#
#     - `decidir` lo suelta en su SALIDA (`soltar`) si X ya llego o su
#       puja sigue viva (perdida, se suelta como siempre, «puja
#       perdida»): B vuelve a ser uno mas (ni se publica ni se cobra por
#       X) y el plan lo dice (`plan["la_orden_manda"]`, con la linea
#       «LA_ORDEN_MANDA: suelta X por B», que `main` imprime). Soltar no
#       escribe en Biwenger: tambien en la zona de silencio y con la
#       jornada en curso;
#     - `la_caja_de_la_jornada` no cuenta la venta de B por X: por el
#       fichaje cuenta solo lo que vende la orden;
#     - la mejora no vuelve a apuntar a X mientras este en `fichar` (ya es
#       de `pendientes`: ni puja por el ni lo adopta);
#     - lo que lee el libro (el cierre, `la_mejora`; el relevo; la
#       rotacion y el motor viejo, `los_que_otros_venden`) ya no ve el
#       cambio desde que `correr` reescribe el libro en esa vuelta. El
#       cierre, el parte y la rotacion corren despues: la misma vuelta.
#       El motor viejo corre antes: lo ve una vuelta mas como mucho
#       (quien deba quedarse, a `proteger`).
#
# SIN FANTASMAS. Quitado `fichar` con la puja aun viva, X es uno mas: el
# libro ya no lo tiene, la mejora no puja por el (ya hay puja nuestra) y,
# si llega, no vende a nadie por el. Con la orden apagada, caducada, que
# no vale, que no ficha a X o que no vende a nadie por X, nada cambia: el
# cambio sigue siendo de la mejora, como siempre.
#
# NO SE DESHACE (revisiones del 03/11). Soltar es para siempre: si, con
# el cambio ya suelto y antes de que llegue X y salga el que vende la
# orden, la orden deja de mandar (caduca, una errata hace que no valga,
# se apaga la orden, o se quita `vender_si_ficha` o el que vende), nadie
# vende por X: ni la orden ni la mejora (en main, B). Entonces el cierre
# de la jornada vende lo que haga falta (puede ser el recien llegado). La
# REGLA DEL GESTOR con el interruptor encendido: mientras la puja por X
# este viva y hasta que salga el que vende la orden, la orden sigue
# valida (su `caduca`, por delante) y con su `vender_si_ficha` para X
# (`fichar` puede irse en cuanto X este dentro). Para cambiar a quien
# sale, otro `vender_si_ficha` con `si_esta` X (B incluido), no quitarlo.
# (La caja de la mejora cuenta la venta de una orden caducada:
# `las_ventas_de_la_orden` no mira si vale. Asi es en main.)
#
# QUIEN DECIDE «LA ORDEN MANDA»: `la_orden_manda`, una vez por vuelta,
# desde `correr`; la caja y `decidir` reciben lo que dice
# (`manda_la_orden`). El interruptor se lee en UN sitio
# (`la_orden_manda_activa`, solo desde `la_orden_manda`) y vale lo mismo
# que el paso 0, el tablon y el ensayo dan por encendido (`ENCENDIDA`).
#
# COMO SE ENCIENDE (revisiones del 03/11):
#   1. Un solo commit: `BORDALAS_LA_ORDEN_MANDA_EN_EL_CAMBIO: "1"` en el
#      YAML; el nombre de prueba «UNO_QUE_NO_EXISTE», que
#      `test_la_hucha_v1` y `test_la_prima_que_gana_v1` escriben entero
#      (el inventario lo cuenta como interruptor y el paso 0 lo apunta
#      como probado), armado como `PREFIJO + "UNO_QUE_NO_EXISTE"` ANTES
#      del paso 0; el `config/paso_0.json` que deja `python
#      scripts/run_validation_gate.py --paso-0` sobre ese mismo arbol; y
#      la verja normal en 3.11 y 3.13. Sin el paso 0,
#      `test_el_paso_0_no_se_olvida_v1` pone roja la verja (un
#      interruptor encendido sin probar); con el paso 0 antes de armar el
#      nombre, la pone roja el registro (dice haber probado uno que no
#      existe). Un interruptor cada vez.
#   2. Antes, la REGLA DEL GESTOR de NO SE DESHACE, en la bitacora y en
#      la orden. Encendido, `fichar` X sin `vender_si_ficha` para X deja
#      el cambio a la mejora (sale B); para que salga otro, `fichar` X y
#      `vender_si_ficha` {A, `si_esta` X}, en un solo paso.
#
# Nace APAGADO. Apagado, `la_orden_manda` da vacio sin mirar nada, y
# `decidir`, `la_caja_de_la_jornada` y `correr` son main byte a byte
# (`test_la_orden_manda_en_el_cambio_v1`, una huella por version de
# Python).

def la_orden_manda_activa() -> bool:
    """`BORDALAS_LA_ORDEN_MANDA_EN_EL_CAMBIO`, leido al llamarse y solo
    desde `la_orden_manda`. Encendido con lo que el paso 0 da por
    encendido (`ENCENDIDA`); cualquier otra cosa, apagado. Nace APAGADO.
    Nunca lanza."""
    try:
        return str(os.environ.get(ENV_LA_ORDEN_MANDA, "")).strip().lower() in ENCENDIDA
    except Exception:                               # noqa: BLE001
        return False


def la_orden_manda(orden, libro, ahora=None, *, plantilla=None) -> frozenset:
    """
    LA ORDEN MANDA EN EL CAMBIO: los que ENTRAN por un cambio de `libro`
    (sus claves, como enteros) que la orden del gestor esta fichando Y
    por los que vende a alguien: en `fichar` de `orden` y relevo (el
    `si_esta` general o el suyo) de un jugador de `vender_si_ficha` que
    sigue en `plantilla` (la de la foto, con lo cobrado en esta vuelta),
    que la orden vende (con `si_esta` general, o todos con el suyo) y que
    no es solo el ultimo recurso (`si_saldo_negativo`); con la orden
    encendida y valida a `ahora` (`la_orden_del_gestor.activa` y
    `validar`). Esos cambios son de la orden: la mejora los suelta y su
    caja no cuenta su venta (ver el bloque de arriba). Es el UNICO sitio
    que lo decide.

    Apagado, vacio sin mirar nada mas. Sin orden, sin libro, sin hora (un
    `datetime`; sin zona, UTC), sin plantilla, con la orden apagada,
    caducada o que no vale, si no vende a nadie por el que entra, o con
    basura: vacio (lo de siempre). Pura salvo el entorno (el interruptor
    y el de la orden). Nunca lanza.
    """
    try:
        if not la_orden_manda_activa():
            return frozenset()
        if not isinstance(orden, dict) or not isinstance(libro, dict) or not libro:
            return frozenset()
        if not isinstance(ahora, datetime) or plantilla is None:
            return frozenset()
        if ahora.tzinfo is None:
            ahora = ahora.replace(tzinfo=timezone.utc)
        nuestros = {_int(p) for p in plantilla} - {None}
        from src.actions import la_orden_del_gestor as _la_orden

        if not _la_orden.activa() or _la_orden.validar(orden, ahora) is not None:
            return frozenset()
        fichar = set()
        for f in orden.get("fichar") or []:
            pid = _int(f.get("player_id")) if isinstance(f, dict) else None
            if pid is not None:
                fichar.add(pid)
        # Por quien vende la orden: los relevos de los que vende de verdad
        # (lo de `la_orden_del_gestor.decidir`: con `si_esta` general, o
        # sin el si todos llevan el suyo; un 0 es no tenerlo).
        venta = orden.get("vender_si_ficha")
        venta = venta if isinstance(venta, dict) else {}
        jugadores = venta.get("jugadores")
        jugadores = ([j for j in jugadores if isinstance(j, dict)]
                     if isinstance(jugadores, list) else [])
        general = _int(venta.get("si_esta")) or None
        if general is None and not (jugadores and all(_int(j.get("si_esta"))
                                                      for j in jugadores)):
            return frozenset()
        vende_por = set()
        for j in jugadores:
            if _int(j.get("player_id")) not in nuestros or j.get("si_saldo_negativo"):
                continue
            vende_por |= {r for r in (general, _int(j.get("si_esta")) or None)
                          if r is not None}
        return frozenset(e for e in (_int(k) for k in libro)
                         if e is not None and e in fichar and e in vende_por)
    except Exception:                               # noqa: BLE001
        return frozenset()


def _el_cambio_cedido(entra, sale, cambio, liga) -> dict:
    """Lo que el plan dice de un cambio que la mejora suelta porque manda
    la orden: quien entra y quien sale (con su nombre de `liga`), la puja
    apuntada y la linea para el log. Pura, nunca lanza."""
    try:
        def _nombre(pid):
            ficha = (liga or {}).get(pid) if isinstance(liga, dict) else None
            nombre = ficha.get("name") if isinstance(ficha, dict) else None
            return str(nombre) if nombre else f"jugador {pid}"

        de_entra, de_sale = _nombre(entra), _nombre(sale)
        return {
            "entra": entra, "entra_nombre": de_entra, "sale": sale, "sale_nombre": de_sale,
            "puja": _int((cambio if isinstance(cambio, dict) else {}).get("puja")),
            "linea": (f"LA_ORDEN_MANDA: suelta {de_entra} ({entra}) por {de_sale} "
                      f"({sale}): lo ficha la orden del gestor, que vende a quien ella "
                      f"diga; {de_sale} ya no sale por el"),
        }
    except Exception:                               # noqa: BLE001
        return {"entra": entra, "sale": sale,
                "linea": f"LA_ORDEN_MANDA: suelta {entra} por {sale}"}


def _int(x, defecto=None):
    try:
        if x is None or isinstance(x, bool):
            return defecto
        return int(x)
    except (TypeError, ValueError):
        return defecto


def esperado(tasa, prob):
    """Puntos por jornada: puntos por partido x titularidad."""
    try:
        if tasa is None or prob is None:
            return None
        return float(tasa) * float(prob) / 100.0
    except (TypeError, ValueError):
        return None


def la_puja(precio: int) -> int:
    return int(round(precio * SUBE, -3))


# ============================================================
# EL CALENDARIO (12/10/2026): los puntos por jornada, con el rival
# ============================================================

def la_ficha(ficha_de_la_liga, pos=None, respaldo=None) -> dict:
    """
    Lo que `el_calendario_de_puntos.xp_jugador` necesita de un jugador:
    equipo (`todaLaLiga.team_id`), posición, puntos y partidos jugados.
    Puntos y partidos, los de `todaLaLiga`; si no los trae, los de
    `respaldo` (la ficha del escaparate). La posición, la del cambio
    (`pos`), que es la que casa entra con sale. Pura, nunca lanza.
    """
    try:
        lc = ficha_de_la_liga if isinstance(ficha_de_la_liga, dict) else {}
        ficha = {"team_id": lc.get("team_id"),
                 "position": pos if pos is not None else lc.get("position"),
                 "points": lc.get("points"), "played": lc.get("played")}
        if (ficha["points"] is None or ficha["played"] is None) and isinstance(respaldo, dict):
            ficha["points"], ficha["played"] = respaldo.get("points"), respaldo.get("played")
        return ficha
    except Exception:                               # noqa: BLE001
        return {}


def xp_por_jornada(ctx, ficha, prob):
    """
    Los puntos por jornada CON el calendario: `{"xp", "factor"}`.

        xp      el xP de las próximas `RONDAS_DEL_CALENDARIO` rondas
                (`xp_jugador`: tasa encogida hacia su tramo x `prob` x
                sede x rival) entre las rondas que cuenta (menos al final
                de la liga). Sin rondas por delante, `xp_horizonte` da el
                neutro: la tasa encogida x `prob`.
        factor  el factor medio por ronda (`factor_medio`): 1,0 neutro,
                0,846 tres veces fuera contra un duro, 1,102 en casa
                contra el resto.

    None si no se puede: contexto no disponible, sin titularidad o sin
    puntos y partidos (entonces manda el `esperado` de siempre). Solo
    cuentan las rondas PRINCIPALES (`las_rondas_que_cuentan`), venga
    de donde venga el contexto. Pura, nunca lanza.
    """
    try:
        if not isinstance(ctx, dict) or not ctx.get("available"):
            return None
        if not isinstance(ficha, dict) or prob is None:
            return None
        if ficha.get("points") is None or _int(ficha.get("played")) is None:
            return None
        from src.analysis.el_calendario_de_puntos import factor_medio, xp_jugador

        rondas = las_rondas_que_cuentan(ctx)
        cuantas = len(rondas) or RONDAS_DEL_CALENDARIO
        ctx = {**ctx, "rondas": rondas}
        xp = xp_jugador(ctx, ficha, prob, n=RONDAS_DEL_CALENDARIO)
        if xp is None:
            return None
        factor = factor_medio(ficha.get("team_id"), ficha.get("position"), rondas,
                              ctx.get("ids") or {}, ctx.get("duros") or set(),
                              n=RONDAS_DEL_CALENDARIO)
        return {"xp": float(xp) / cuantas, "factor": float(factor)}
    except Exception:                               # noqa: BLE001
        return None


def las_rondas_que_cuentan(ctx) -> list:
    """
    Las rondas del contexto con las que se valora a un jugador: las
    PRINCIPALES (la que no lo dice, también), las
    `RONDAS_DEL_CALENDARIO` primeras. Un aplazado o un adelantado se
    puntúa con el once de su jornada: no se planea (la regla del dueño,
    12/10/2026). Pura, nunca lanza.
    """
    try:
        rondas = ctx.get("rondas") if isinstance(ctx, dict) else None
        if not isinstance(rondas, (list, tuple)):
            return []
        return [r for r in rondas
                if isinstance(r, dict) and r.get("principal") is not False
                ][:RONDAS_DEL_CALENDARIO]
    except Exception:                               # noqa: BLE001
        return []


def no_vende_a_uno_mejor(cambio) -> bool:
    """
    LA GUARDIA DEL CALENDARIO: con el calendario, un cambio tiene que
    valer también con la vara de siempre (`sin_calendario`, el
    `esperado`):

        el que cuenta como mejora (`puntos` >= `GANANCIA_MINIMA`) no
        puede perder más de `MARGEN_DEL_CALENDARIO` por jornada con el
        `esperado`: el calendario y el tramo desempatan, no venden a
        uno claramente mejor;

        el que solo financia (pierde a propósito para dar caja) no
        puede perder con el `esperado` más que `PEOR_FINANCIACION`,
        lo mismo que apagado.

    Sin `sin_calendario` (sin calendario), vale. Pura, nunca lanza: con
    basura, no.
    """
    try:
        sin = cambio.get("sin_calendario")
        if sin is None:
            return True
        if cambio["puntos"] >= GANANCIA_MINIMA:
            return sin >= -MARGEN_DEL_CALENDARIO
        return sin >= PEOR_FINANCIACION
    except Exception:                               # noqa: BLE001
        return False


def el_plan_del_calendario(ctx) -> dict:
    """Lo que el plan cuenta del calendario: si se usó, por qué, qué
    rondas y quién es duro. Pura, nunca lanza."""
    try:
        ctx = ctx if isinstance(ctx, dict) else {}
        usado = bool(ctx.get("available"))
        salida = {"usado": usado,
                  "motivo": ctx.get("reason") or ("" if usado else "sin contexto del calendario")}
        if not usado:
            salida["motivo"] = f"sin calendario, el esperado de siempre: {salida['motivo']}"
        else:
            salida["rondas"] = [r.get("label") for r in las_rondas_que_cuentan(ctx)]
            salida["duros"] = sorted(d for d in (ctx.get("duros") or []) if d is not None)
        return salida
    except Exception as error:                      # noqa: BLE001
        return {"usado": False, "motivo": f"{type(error).__name__}: {error}"}


def la_mejor_combinacion(cambios: list, caja: int, minimo_de_caja: int,
                         disponible: int, deficit: bool = False, libre=None) -> list:
    """
    De los cambios posibles (cada uno con `entra`, `sale`, `puntos`,
    `caja`, `puja`), la combinación sin repetir jugador que más puntos
    suma con al menos `GANANCIA_MINIMA`, sin bajar la caja de
    `minimo_de_caja` ni pasar de `disponible` en pujas. A igualdad, la
    que deja más caja. Pura.

    Con `deficit` (la caja de la jornada ya no llega): vale una
    combinación que pierde puntos si es la que menos pierde de las que
    devuelven la caja a `minimo_de_caja` («fichar y luego ver con quién
    nos quedamos y vender para quedarnos en positivo», el dueño, 12/10).

    Con `libre` (LA HUCHA, 02/11/2026): lo que los cambios que no son ya
    nuestros sacan de la caja (`max(0, -caja)` de cada uno: su propia
    venta ya va en `caja`) no puede pasar de `libre`. Una combinacion que
    no saca nada (cambios con caja >= 0, adopciones, el deficit) pasa
    siempre, tambien con `libre` negativo (saldo por debajo de las pujas
    vivas: la hucha no guarda nada y no puede frenar lo que se paga
    solo); uno no paga a otro. None: lo de siempre.

    LA PRIMA QUE GANA (03/11/2026): un cambio con `prima_que_gana` es la
    otra cara de uno de siempre (`con_la_prima`: el mismo `entra` y
    `sale`, mas puja y menos caja). Las listas de candidatos salen de los
    de siempre, como antes, y a cada una de las mejoras (`GANANCIA_MINIMA`
    o mas; el que financia, nunca) se le suma su cara con prima; nunca
    van las dos juntas. Con prima, ganado ese cambio, la caja tiene que
    quedar >= 0 con lo peor del resto (los que dan caja, perdidos; lo que
    ya es nuestro, como es). A igualdad de puntos gana la que lleva mas
    primas, y despues la que deja mas caja. Un iterador (no una lista) no
    se mira antes: como en main.
    Sin ninguno con `prima_que_gana`: byte a byte lo de antes.
    """

    # Solo una lista (o tupla) se mira antes: un iterador se consumiria y
    # main lo recorre tal cual.
    hay_prima = isinstance(cambios, (list, tuple)) and any(
        isinstance(c, dict) and c.get("prima_que_gana") is not None for c in cambios)
    de_siempre = ([c for c in cambios if c.get("prima_que_gana") is None]
                  if hay_prima else cambios)
    mejoras = sorted((c for c in de_siempre if c["puntos"] >= GANANCIA_MINIMA),
                     key=lambda c: -c["puntos"])[:CANDIDATOS]
    financian = sorted((c for c in de_siempre
                        if PEOR_FINANCIACION <= c["puntos"] < GANANCIA_MINIMA and c["caja"] > 0),
                       key=lambda c: -c["caja"])[:CANDIDATOS]
    todos = mejoras + financian
    if hay_prima:
        # LA PRIMA QUE GANA: la cara con prima de cada candidato que mejora
        # de verdad (`GANANCIA_MINIMA` o mas); el que financia, nunca.
        en_juego = {(c["entra"], c["sale"]) for c in mejoras}
        todos = todos + [
            c for c in cambios
            if isinstance(c, dict) and c.get("prima_que_gana") is not None
            and (c["entra"], c["sale"]) in en_juego and c["puntos"] >= GANANCIA_MINIMA]

    mejor, clave = [], None
    for n in range(1, MAXIMO_POR_VUELTA + 1):
        for combo in combinations(todos, n):
            if not deficit and not any(c["puntos"] >= GANANCIA_MINIMA for c in combo):
                continue
            entran = {c["entra"] for c in combo}
            salen = {c["sale"] for c in combo}
            if len(entran) < n or len(salen) < n:
                continue
            puntos = sum(c["puntos"] for c in combo)
            if not deficit and puntos < GANANCIA_MINIMA:
                continue
            # EL PEOR CASO (14/10/2026): las pujas de la combinacion se
            # resuelven a la vez y cada una puede perderse. Un cambio que da
            # caja no puede pagar a otro que la quita: si se pierde el
            # primero y se gana el segundo, la jornada empieza en rojo (lo
            # del 14/10: Lemar por Exposito pagaba a Pablo Ramon por Diego
            # Rico). Fuera del rojo, los que dan caja no cuentan (como si se
            # perdieran) y los que la quitan, enteros. En rojo solo valen
            # cambios que dan caja (ni uno que la quite). Lo que ya es
            # nuestro (adoptar) no depende de nadie: cuenta como es.
            def _seguro(c):
                return c["caja"] if c.get("ya_es_nuestro") else min(0, c["caja"])
            if deficit:
                if any(c["caja"] < 0 and not c.get("ya_es_nuestro") for c in combo):
                    continue
                if caja + sum(c["caja"] for c in combo) < minimo_de_caja:
                    continue
            elif caja + sum(_seguro(c) for c in combo) < minimo_de_caja:
                continue
            if sum(c["puja"] for c in combo) > disponible:
                continue
            if libre is not None:
                saca = sum(max(0, -c["caja"]) for c in combo if not c.get("ya_es_nuestro"))
                if saca > 0 and saca > libre:
                    continue
            k = (round(puntos, 6), caja + sum(c["caja"] for c in combo))
            if hay_prima:
                # LA PRIMA QUE GANA: ganado el cambio con prima y lo peor
                # del resto, la caja de la jornada no baja de 0.
                primas = [c for c in combo if c.get("prima_que_gana") is not None]
                if primas:
                    peor = sum(_seguro(c) for c in combo)
                    if any(caja + peor - _seguro(p) + p["caja"] < 0 for p in primas):
                        continue
                k = (k[0], len(primas), k[1])
            if clave is None or k > clave:
                mejor, clave = list(combo), k
    return mejor


def decidir(
    *, once, liga, escaparate, foto, libro, inventario=frozenset(),
    pendientes=frozenset(), intocables=frozenset(), protegidos=frozenset(),
    ya_pujados=frozenset(), caja, horas_jornada, puede_escribir=True,
    en_curso=False, calendario_de_puntos=None, probabilidades=None,
    estados=None, vendidos=frozenset(), puja_fuerte=None, solo_si_sube=False,
    en_9900=False, de_otra_jornada=frozenset(), a_la_salida=False,
    hucha=None, prima_que_gana=False, manda_la_orden=frozenset(),
) -> dict:
    """
    Qué hace la mejora del once en esta vuelta. Pura.

        once        [{id, name, position, starter_probability, price}]
        liga        {id: {tasa, status, price, de_quien, position}}
        escaparate  [{id, name, position, price, points, played,
                      starter_probability}] (Computer, hoy)
        foto        la de `leer_la_foto` (plantilla, nuestras_pujas,
                    ofertas_del_computer, en_venta, maximo_de_puja, saldo)
        libro       {"entra": {"sale", "suelo", ...}} de los cambios vivos
        inventario  lo que tienen la ronda y los chollos en la plantilla
        caja        la caja de la jornada sin estos cambios (ver `la_caja`)
        en_curso    hay jornada jugándose: no se vende a nadie (el once de
                    la jornada es el de su inicio, pero el que se vende
                    deja de puntuar para nosotros)

    Lo del 12/10/2026 (`correr` lo pasa siempre; sin pasarlo, lo de antes):

        calendario_de_puntos  el `contexto` de `el_calendario_de_puntos`
                    (solo con `BORDALAS_EL_CALENDARIO_EN_LA_MEJORA`): los
                    puntos de cada lado son `xp_por_jornada`. None: el
                    `esperado` de siempre, byte a byte.
        probabilidades  {id: titularidad} de NUESTRA plantilla entera
                    (`roster.players`): manda sobre la del once y es la
                    única que tienen los del inventario fuera del once.
        estados     {id: status} (catálogo de la foto, `todaLaLiga`): EL
                    PARTE DEL RELEVO. Para cobrar al que sale, el que
                    entra 'ok' o 'warned'; si no, se publica pero no se
                    cobra, salvo en rojo a menos de `HORAS_ROJO`.
        vendidos    {id} que ESTA vuelta ya vendió (la foto es de antes):
                    ya no son de la plantilla. El cambio vivo cuyo `sale`
                    se vendió se suelta (ya vendido); el cuyo `entra` se
                    vendió, también (sin relevo, el que sale se queda).
        solo_si_sube  SOLO SI SUBE (17/10): del Computer solo entra el que
                    sube hoy de verdad (`sube_de_verdad`), salvo para tapar
                    un hueco (el que sale fuera o con poca titularidad)
        en_9900     LA PUJA EN 9.900 (17/10): la puja del que entra termina
                    en 9.900 (`la_ronda_de_la_manana.en_9900`)
        de_otra_jornada  LA JORNADA DE CADA PAGINA (25/10): {id} cuya
                    titularidad salio de una CONFIRMADA de FF de otra
                    jornada (`las_de_otra_jornada`), nuestros o no:
                      - el titular SANO ('ok', 'warned') que esta aqui no
                        es candidato a salir en esta vuelta: ni abre un
                        hueco (no se salta SOLO SI SUBE) ni pone precio a
                        un cambio con un `esperado` o un xP falsos. El
                        lesionado, el sancionado y el que esta en duda,
                        como siempre (pueden ser hueco). Salen en
                        `plan["de_otra_jornada"]` ({id, nombre,
                        titularidad});
                      - el del Computer o el del inventario que esta
                        aqui no entra: su 100 % (o su 0 %) no es de esta
                        jornada. Salen en `plan["de_otra_jornada_entran"]`
                        ({id, nombre, titularidad, ya_es_nuestro});
                      - con titulares congelados y a menos de
                        `AVISO_ANTES_DE_CERRAR` horas de
                        `HORAS_SIN_COMPRAR`, `plan["de_otra_jornada_aviso"]`
                        ({horas_para_cerrar, ids}): la ventana se cierra
                        sin poder cambiarlos.
                    Cada clave, solo si hay algo. Vacio (lo de siempre):
                    byte a byte lo de antes.
        a_la_salida  LA MEJORA A LA SALIDA (28/10): con `en_9900` y sin
                    `puja_fuerte`, la puja por el del Computer que no sube
                    hoy (`la_subida_de_hoy` sabida y <= 0) es lo que pide
                    en 9.900 (`la_puja_a_la_salida`); su caja la cuenta y
                    `plan["a_la_salida"]` dice a quienes de los elegidos
                    (ids). False (lo de siempre): byte a byte lo de antes.
        hucha       LA HUCHA (02/11/2026, `src/analysis/la_hucha.py`): la
                    de `correr`, con las pujas vivas del cierre (carril
                    incluido) y lo cobrado en la vuelta. Activa,
                    `disponible` baja lo apartado y la combinacion no
                    puede sacar de la caja mas de lo libre
                    (`la_mejor_combinacion(libre=...)`): solo pasan los
                    cambios que se pagan solos y lo que cabe en lo
                    libre. La caja, el minimo y el deficit siguen con el
                    saldo REAL (el deficit vende: la hucha nunca lo
                    enciende). El dia de su jugador (`en_juego`: en el
                    mercado o con nuestra puja viva) solo se adopta lo
                    que ya es nuestro: ninguna puja baja la puja maxima
                    que necesita la orden. El deficit tambien espera
                    hasta que la orden puja por el (`su_puja_viva`):
                    sus ventas llegarian tarde para Raphinha. Va en
                    `plan["hucha"]`. None o no activa: byte a byte lo de
                    antes.
        prima_que_gana  LA PRIMA QUE GANA (03/11/2026): a `HORAS_DE_LA_PRIMA`
                    o mas, cada cambio por uno del Computer que sube hoy
                    (o del que no se sabe) y pide de 1 a 8 M entra
                    tambien con la prima (`con_la_prima`) y la combinacion
                    elige: con prima solo si, ganado, la caja de la
                    jornada queda >= 0. Solo en cambios de
                    `GANANCIA_MINIMA` o mas. Manda sobre `puja_fuerte`
                    solo donde toca la prima. El dia del jugador de la
                    hucha, ninguna. Va en `plan["prima_que_gana"]` ({id:
                    prima}); si alguno elegido no la lleva porque no
                    cabe, `plan["prima_que_no_cabe"]`; si en esta vuelta
                    no podia pujar, por que
                    (`plan["prima_que_gana_quieta"]`, `la_prima_quieta`).
                    False (lo de siempre): byte a byte lo de antes.
        manda_la_orden  LA ORDEN MANDA EN EL CAMBIO (03/11/2026): {id} de
                    los que entran por un cambio del libro que la orden
                    viva esta fichando y por los que vende a alguien (lo
                    que da `la_orden_manda`). Esos cambios, con el que
                    entra dentro o con puja viva, se sueltan en la SALIDA
                    (el que iba a salir vuelve a ser uno mas) y van en
                    `plan["la_orden_manda"]` ({entra, sale, sus nombres,
                    puja, linea}), tambien en la zona de silencio; con la
                    puja perdida, se sueltan como siempre. Vacio (lo de
                    siempre): byte a byte lo de antes.
    """

    acciones, soltar, adoptar, frenadas = [], [], [], []
    cedidos = []
    plantilla = foto.get("plantilla") or set()
    if vendidos:
        plantilla = set(plantilla) - set(vendidos)
    ofertas = foto.get("ofertas_del_computer") or {}
    en_venta = foto.get("en_venta") or set()
    saldo = _int(foto.get("saldo"), 0) or 0

    # 5. SALIDA de los cambios vivos.
    saliendo = set()
    # La plantilla ya sin lo que esta vuelta vendió (`vendidos`).
    for k, c in (libro or {}).items():
        entra, sale = _int(k), _int(c.get("sale"))
        if sale not in plantilla:
            soltar.append(k)                         # ya vendido
            continue
        # LA ORDEN MANDA EN EL CAMBIO (03/11/2026): el que entra lo ficha
        # la orden viva y vende a otro por el; el cambio es suyo y el que
        # sale ya no sale por el (ver el bloque junto a `la_orden_manda`).
        # Con la puja perdida, abajo, como siempre. Vacio: lo de siempre.
        if manda_la_orden and entra in manda_la_orden and (
                entra in plantilla or entra in (foto.get("nuestras_pujas") or {})):
            soltar.append(k)
            cedidos.append(_el_cambio_cedido(entra, sale, c, liga))
            continue
        if entra not in plantilla:
            if entra not in (foto.get("nuestras_pujas") or {}):
                soltar.append(k)                     # puja perdida: se queda
            else:
                saliendo.add(sale)
            continue
        saliendo.add(sale)
        if en_curso:
            continue
        suelo = _int(c.get("suelo"), 0) or 0
        if horas_jornada is not None and horas_jornada < HORAS_SOLVENCIA and saldo < 0:
            suelo = 0
        oferta = ofertas.get(sale)
        cobra = bool(oferta and (_int(oferta.get("amount"), 0) or 0) >= suelo)
        # EL PARTE DEL RELEVO (12/10/2026, la regla de `la_orden_del_gestor`):
        # la plantilla es de 11 justos; si el que entra está lesionado o en
        # duda, cobrar al que sale deja un hueco en el once. Solo frena el
        # COBRO (publicar no saca a nadie y hace nacer la oferta); en rojo y
        # a menos de `HORAS_ROJO`, manda la caja.
        if cobra and estados is not None:
            parte = str(estados.get(entra) or "").strip().lower()
            en_rojo_y_cerca = (saldo < 0 and horas_jornada is not None
                               and horas_jornada < HORAS_ROJO)
            if parte not in SANOS and not en_rojo_y_cerca:
                cobra = False
                frenadas.append({
                    "guardia": "EL_PARTE_DEL_RELEVO", "player_id": sale,
                    "relevo": entra, "estado_del_relevo": parte or None,
                    "motivo": (f"el relevo ({entra}) no esta sano "
                               f"({parte or 'sin estado'}): no se cobra"),
                })
        if cobra:
            acciones.append({
                "accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": sale,
                "offer_id": _int(oferta.get("offer_id")),
                "importe": _int(oferta.get("amount")), "suelo": suelo,
                "relevo": entra, "mejora": True,
            })
        elif sale not in en_venta and _int((liga.get(sale) or {}).get("price")):
            acciones.append({
                "accion": "PONER_A_LA_VENTA", "player_id": sale,
                "precio": _int((liga.get(sale) or {}).get("price")),
                "relevo": entra, "mejora": True,
            })

    plan = {"caja": caja, "cambios": []}
    if calendario_de_puntos is not None:
        plan["calendario"] = el_plan_del_calendario(calendario_de_puntos)
    if frenadas:
        plan["frenadas"] = frenadas
    if cedidos:
        plan["la_orden_manda"] = cedidos
    if not puede_escribir or horas_jornada is None or horas_jornada < HORAS_SIN_COMPRAR:
        if prima_que_gana:
            # LA PRIMA QUE GANA: encendida y sin poder pujar, lo dice.
            quieta = la_prima_quieta(puede_escribir, horas_jornada)
            if quieta:
                plan["prima_que_gana_quieta"] = quieta
        return {"acciones": acciones, "soltar": soltar, "adoptar": adoptar, "plan": plan}

    # EL CALENDARIO: con contexto, los puntos de cada lado son el xP por
    # jornada; sin él (o sin datos de ese jugador), el `esperado`.
    ctx = calendario_de_puntos if (isinstance(calendario_de_puntos, dict)
                                   and calendario_de_puntos.get("available")) else None

    def _con_calendario(fila, ficha, prob):
        if ctx is None:
            return fila
        r = xp_por_jornada(ctx, ficha, prob)
        fila["plano"] = fila["esperado"]
        fila["xp_por_jornada"] = None if r is None else r["xp"]
        fila["xp"] = None if r is None else round(r["xp"], 2)
        fila["factor"] = None if r is None else round(r["factor"], 3)
        return fila

    def _titular(prob):
        # La titularidad mínima, como texto o número; con basura, no.
        try:
            return prob is not None and float(prob) >= TITULARIDAD_MINIMA
        except (TypeError, ValueError):
            return False

    def _prob_nuestra(pid, de_respaldo):
        prob = (probabilidades or {}).get(pid)
        return de_respaldo if prob is None else prob

    # 2. Quién puede salir: titulares, ni intocables ni protegidos, ni
    # los que ya salen o la orden vende.
    vivos = {_int(k) for k in (libro or {})}
    nuestros = []
    de_otra = []
    for p in once:
        pid = _int(p.get("id"))
        if (str(p.get("name") or "").strip().lower() in intocables or pid in protegidos
                or pid in saliendo or pid in pendientes or pid in vivos or pid in inventario):
            continue
        prob = _prob_nuestra(pid, p.get("starter_probability"))
        e = esperado((liga.get(pid) or {}).get("tasa"), prob)
        if e is None:
            continue
        valor = _int(p.get("price")) or _int((liga.get(pid) or {}).get("price"), 0) or 0
        estado = str((estados or {}).get(pid) or (liga.get(pid) or {}).get("status")
                     or "ok").strip().lower()
        # LA JORNADA DE CADA PAGINA (25/10/2026): su % es de la confirmada
        # de otra jornada (11 al 100 %, el resto al 0 %). Sano ('ok' o
        # 'warned'), no sale en esta vuelta: ni hueco ni cambio. El que
        # esta en duda, lesionado o sancionado, como siempre: con un 0 %
        # en la ultima confirmada, su hueco suele ser de verdad.
        if de_otra_jornada and pid in de_otra_jornada and estado in SANOS:
            de_otra.append({"id": pid, "nombre": p.get("name"), "titularidad": prob})
            continue
        try:
            hueco = estado in FUERA_DEL_ONCE or (prob is not None
                                                  and float(prob) < TITULARIDAD_HUECO)
        except (TypeError, ValueError):
            hueco = estado in FUERA_DEL_ONCE
        nuestros.append(_con_calendario(
            {"id": pid, "nombre": p.get("name"), "pos": p.get("position"),
             "esperado": e, "valor": valor, "hueco": hueco},
            la_ficha(liga.get(pid), p.get("position")), prob))

    # Quién puede entrar: el Computer de hoy, y lo que ya tienen la ronda
    # y los chollos (sin pujar: ya es nuestro).
    entran = []
    de_otra_entran = []
    # LA MEJORA A LA SALIDA (28/10/2026): solo sobre la puja en 9.900 y
    # sin la puja fuerte (ver el bloque junto a su interruptor).
    a_la_salida = bool(a_la_salida and en_9900 and not puja_fuerte)
    a_lo_que_piden = set()
    for c in escaparate or []:
        pid = _int(c.get("id"))
        lc = liga.get(pid) or {}
        if (pid in plantilla or pid in pendientes or pid in ya_pujados
                or pid in (foto.get("nuestras_pujas") or {})
                or lc.get("de_quien") not in (None, "computer")
                or str(lc.get("status") or "ok").lower() != "ok"
                or (_int(c.get("played"), 0) or 0) < PARTIDOS_MINIMOS):
            continue
        prob = c.get("starter_probability")
        # LA JORNADA DE CADA PAGINA (25/10/2026): su % es de la confirmada
        # de otra jornada. Un 100 % viejo pasa el 60 % y gana a cualquier
        # pronostico de verdad (Chust y Unai Lopez el 24/10): no entra en
        # esta vuelta.
        if de_otra_jornada and pid in de_otra_jornada:
            de_otra_entran.append({"id": pid, "nombre": c.get("name"), "titularidad": prob,
                                   "ya_es_nuestro": False})
            continue
        if prob is None or prob < TITULARIDAD_MINIMA:
            continue
        tasa = lc.get("tasa") or ((c.get("points") or 0) / c["played"])
        e = esperado(tasa, prob)
        # Lo que PIDE el Computer (E12: el precio del día en que salió).
        precio = _int((foto.get("mercado") or {}).get(pid)) or _int(c.get("price"), 0) or 0
        if foto.get("mercado") and pid not in foto["mercado"]:
            continue
        if e is None or not precio:
            continue
        puja = la_puja(precio)
        if en_9900:
            from src.actions.la_ronda_de_la_manana import en_9900 as _en_9900
            puja = _en_9900(puja)
        if a_la_salida:
            # El que no sube hoy, a lo que pide en 9.900. El `coste` (la
            # caja del cambio) es esta misma puja.
            de_siempre = puja
            puja = la_puja_a_la_salida(precio, lc, de_siempre)
            if puja != de_siempre:
                a_lo_que_piden.add(pid)
        entran.append(_con_calendario(
            {"id": pid, "nombre": c.get("name"), "pos": c.get("position"),
             "esperado": e, "puja": puja, "coste": puja,
             "ya_es_nuestro": False, "precio": precio,
             "sube": sube_de_verdad(lc, precio)},
            la_ficha(lc, c.get("position"), respaldo=c), prob))
    prob_once = {_int(p.get("id")): p.get("starter_probability") for p in once}
    for pid in inventario:
        lc = liga.get(pid) or {}
        if pid not in plantilla or str(lc.get("status") or "ok").lower() != "ok":
            continue
        # Lo MISMO que al del Computer: `PARTIDOS_MINIMOS` partidos (los de
        # `todaLaLiga`) y `TITULARIDAD_MINIMA`. Los chollos compran sin
        # mirar los minutos: un 12 en un partido con un 40 % de
        # titularidad no es un titular, y por él se vendía uno del once.
        if (_int(lc.get("played"), 0) or 0) < PARTIDOS_MINIMOS:
            continue
        # La titularidad de la plantilla entera (`roster.players`): el del
        # inventario casi nunca está en el once, y `todaLaLiga` no la trae.
        prob = _prob_nuestra(pid, prob_once.get(pid) or lc.get("starter_probability"))
        # LA JORNADA DE CADA PAGINA (25/10/2026): lo mismo que al del
        # Computer. Quedarselo con un 100 % viejo seria vender despues a
        # un titular con un pronostico de verdad.
        if de_otra_jornada and pid in de_otra_jornada:
            de_otra_entran.append({"id": pid, "nombre": lc.get("name"), "titularidad": prob,
                                   "ya_es_nuestro": True})
            continue
        if not _titular(prob):
            continue
        e = esperado(lc.get("tasa"), prob)
        valor = _int(lc.get("price"), 0) or 0
        if e is None or not valor:
            continue
        # Quedárselo cuesta lo que ya no da su reventa.
        entran.append(_con_calendario(
            {"id": pid, "nombre": lc.get("name"), "pos": lc.get("position"),
             "esperado": e, "puja": 0, "coste": int(valor * VENTA),
             "ya_es_nuestro": True},
            la_ficha(lc, lc.get("position")), prob))

    cambios = []
    sin_subir = 0
    for e in entran:
        for o in nuestros:
            if o["pos"] != e["pos"]:
                continue
            # SOLO SI SUBE: el del Computer que no sube solo tapa huecos.
            if (solo_si_sube and not e["ya_es_nuestro"] and not e.get("sube")
                    and not o.get("hueco")):
                sin_subir += 1
                continue
            # Con el calendario, el xP por jornada de los DOS lados; si a
            # uno le falta, el `esperado` de los dos (la misma vara).
            con_xp = (ctx is not None and e["xp_por_jornada"] is not None
                      and o["xp_por_jornada"] is not None)
            puntos = (e["xp_por_jornada"] - o["xp_por_jornada"] if con_xp
                      else e["esperado"] - o["esperado"])
            cambio = {
                "entra": e["id"], "entra_nombre": e["nombre"], "sale": o["id"],
                "sale_nombre": o["nombre"], "puntos": round(puntos, 2),
                "caja": int(o["valor"] * VENTA) - e["coste"], "puja": e["puja"],
                "suelo": int(o["valor"] * SUELO), "ya_es_nuestro": e["ya_es_nuestro"],
            }
            if ctx is not None:
                # Por qué: el xP de cada lado, su factor medio, lo que
                # habría dicho el `esperado` de siempre y con qué vara.
                cambio.update({
                    "xp_entra": e["xp"], "xp_sale": o["xp"],
                    "factor_entra": e["factor"], "factor_sale": o["factor"],
                    "sin_calendario": round(e["plano"] - o["plano"], 2),
                    "medida": "calendario" if con_xp else "esperado",
                })
            cambios.append(cambio)

    # LA GUARDIA DEL CALENDARIO: nunca vende a uno claramente mejor con la
    # vara de siempre (`no_vende_a_uno_mejor`).
    #     El frenado por el margen no se tira: se vuelve a medir con la
    #     vara de siempre (`puntos` = `sin_calendario`) y, si apagado
    #     valdria para financiar (en rojo, caro por barato), sigue
    #     valiendo para eso. Encendido nunca financia peor que apagado.
    frenados_por_el_margen = 0
    if ctx is not None:
        validos = []
        for c in cambios:
            if no_vende_a_uno_mejor(c):
                validos.append(c)
                continue
            frenados_por_el_margen += 1
            sin = c.get("sin_calendario")
            if sin is not None and sin >= PEOR_FINANCIACION:
                validos.append({**c, "puntos": sin, "medida": "esperado (frenado por el margen)"})
        cambios = validos

    # LA PUJA FUERTE (con su interruptor): la mejora de verdad puja mas
    # que +1 %, y su caja lo cuenta antes de elegir la combinacion.
    if puja_fuerte:
        precios = {e["id"]: e.get("precio") for e in entran}
        cambios = [con_puja_fuerte(c, precios.get(c["entra"])) for c in cambios]

    minimo = -DEUDA_TOLERADA if horas_jornada >= HORAS_CON_DEUDA else 0
    disponible = (_int(foto.get("maximo_de_puja"), 0) or 0) - RESERVA
    # En rojo, cambiar caro por barato solo a partir de `HORAS_DEFICIT`:
    # antes puede entrar el premio de la jornada que acaba de jugarse.
    deficit = caja < minimo and horas_jornada < HORAS_DEFICIT
    con_la_hucha, para_elegir = {}, cambios
    if hucha is not None:
        from src.analysis import la_hucha as _la_hucha

        if _la_hucha.esta_activa(hucha):
            disponible -= _int(hucha.get("apartado"), 0) or 0
            con_la_hucha["libre"] = _la_hucha.lo_libre(hucha)
            # EL DIA DE RAPHINHA: ni una puja (el deficit, solo con
            # nuestra puja por el ya viva).
            if hucha.get("en_juego") and not (deficit and hucha.get("su_puja_viva")):
                para_elegir = [c for c in cambios if c.get("ya_es_nuestro")]
    # LA PRIMA QUE GANA (con su interruptor): cada cambio por uno del
    # Computer que sube, de 1 a 8 M y a 64 h o mas, entra tambien con la
    # prima y la combinacion elige (ver el bloque junto a
    # `la_prima_que_gana_activa`). El dia del jugador de la hucha, ninguna.
    con_prima = []
    if prima_que_gana and not (con_la_hucha and hucha.get("en_juego")):
        lo_que_piden = {e["id"]: e.get("precio") for e in entran if not e["ya_es_nuestro"]}
        for c in para_elegir:
            if c.get("ya_es_nuestro") or c["entra"] not in lo_que_piden:
                continue
            otra = con_la_prima(c, lo_que_piden[c["entra"]], liga.get(c["entra"]),
                                horas_jornada)
            if otra is not None:
                con_prima.append(otra)
    elegidos = la_mejor_combinacion(para_elegir + con_prima if con_prima else para_elegir,
                                    caja, minimo, disponible, deficit=deficit, **con_la_hucha)
    plan = {"caja": caja, "minimo": minimo, "disponible": disponible, "deficit": deficit,
            "cambios": elegidos,
            "caja_despues": caja + sum(c["caja"] for c in elegidos)}
    if con_la_hucha:
        plan["hucha"] = {"apartado": _int(hucha.get("apartado"), 0) or 0,
                         "libre": con_la_hucha["libre"],
                         "saca_de_la_caja": sum(max(0, -c["caja"]) for c in elegidos
                                                if not c.get("ya_es_nuestro"))}
        if hucha.get("en_juego"):
            plan["hucha"]["en_juego"] = True
            plan["hucha"]["frenados"] = len(cambios) - len(para_elegir)
    if calendario_de_puntos is not None:
        plan["calendario"] = el_plan_del_calendario(calendario_de_puntos)
        if ctx is not None:
            plan["calendario"]["frenados_por_el_margen"] = frenados_por_el_margen
    if frenadas:
        plan["frenadas"] = frenadas
    if cedidos:
        plan["la_orden_manda"] = cedidos
    if solo_si_sube:
        plan["sin_subir"] = sin_subir
    if a_la_salida:
        # LA MEJORA A LA SALIDA: los elegidos que se pujan a lo que piden.
        plan["a_la_salida"] = [c["entra"] for c in elegidos
                               if c["entra"] in a_lo_que_piden and not c["ya_es_nuestro"]]
    if prima_que_gana:
        # LA PRIMA QUE GANA: a quien se puja con prima y a quien no le
        # cupo (tenia cara con prima y va con la de siempre).
        plan["prima_que_gana"] = {c["entra"]: c["prima_que_gana"] for c in elegidos
                                  if c.get("prima_que_gana") is not None}
        con_cara = {(c["entra"], c["sale"]) for c in con_prima}
        no_cabe = [c["entra"] for c in elegidos
                   if c.get("prima_que_gana") is None and (c["entra"], c["sale"]) in con_cara]
        if no_cabe:
            plan["prima_que_no_cabe"] = no_cabe
        quieta = la_prima_quieta(puede_escribir, horas_jornada,
                                 hucha if con_la_hucha else None)
        if quieta:
            plan["prima_que_gana_quieta"] = quieta
    if de_otra:
        plan["de_otra_jornada"] = de_otra
    if de_otra_entran:
        plan["de_otra_jornada_entran"] = de_otra_entran
    # SIN SILENCIOS: la ventana de comprar se cierra con titulares
    # congelados (un aplazado, un partido del lunes en una semana con
    # jornada entre semana, FF que publica tarde).
    if de_otra and horas_jornada < HORAS_SIN_COMPRAR + AVISO_ANTES_DE_CERRAR:
        plan["de_otra_jornada_aviso"] = {
            "horas_para_cerrar": round(horas_jornada - HORAS_SIN_COMPRAR, 1),
            "ids": [o["id"] for o in de_otra],
        }

    for c in elegidos:
        if c["ya_es_nuestro"]:
            adoptar.append(c)
        else:
            accion = {
                "accion": "PUJAR", "player_id": c["entra"], "importe": c["puja"],
                "sustituye": None, "sale": c["sale"], "suelo": c["suelo"],
                "puntos": c["puntos"], "mejora": True,
            }
            if c.get("prima_que_gana") is not None:
                accion["prima_que_gana"] = c["prima_que_gana"]
            acciones.append(accion)

    return {"acciones": acciones, "soltar": soltar, "adoptar": adoptar, "plan": plan}


def jornada_en_curso(ahora: datetime, ruta=None) -> bool:
    """
    Entre el primer partido de una ronda de Biwenger y 3 h después del
    último. Las rondas las da `la_proxima_jornada`: los partidos fuera de
    la ventana de su jornada (adelantados y aplazados) son rondas aparte.
    Antes se cortaba a 5 días del PRIMER partido, y con el adelantado de
    la J6 (03/09) el grueso del 15-17/09 no contaba como jornada en curso;
    el aplazado Levante-Athletic del 21/10 cuenta como la suya.
    """
    try:
        from src.actions.los_chollos import CALENDARIO
        from src.analysis.la_proxima_jornada import jornada_en_curso as _en_curso

        return bool(_en_curso(ahora, CALENDARIO if ruta is None else ruta))
    except Exception:                               # noqa: BLE001
        return True                                 # sin saberlo, no se vende


def la_caja(foto: dict, *, se_venden_solos=frozenset(), inventario_valor=0,
            ventas_pendientes=0, esta_vuelta=None) -> int:
    """
    La caja con la que se llega a la jornada si nada más cambia: saldo -
    pujas vivas (salvo las que se revenden solas: ronda y chollos, que
    cuentan a -7 %) + lo que darán el inventario de la ronda y las ventas
    pendientes (ya al 95 %).

    Con `esta_vuelta` (la de `lo_de_esta_vuelta`, 12/10/2026): la foto es
    de ANTES de la vuelta, así que las pujas que esta vuelta ya puso se
    suman a las vivas (la que sustituye a otra, en su lugar), las de la
    ronda y los chollos también al 7 %, y lo cobrado al Computer entra.
    Sin pasarlo, lo de antes.
    """

    saldo = _int(foto.get("saldo"), 0) or 0
    vivas = dict(foto.get("nuestras_pujas") or {})
    solos = set(se_venden_solos or ())
    cobrado = 0
    if esta_vuelta:
        for pid, importe in (esta_vuelta.get("pujas") or {}).items():
            vivas[pid] = {"amount": importe}
        solos |= set(esta_vuelta.get("solas") or ())
        cobrado = sum(_int(v, 0) or 0 for v in (esta_vuelta.get("cobros") or {}).values())
    pujas = 0
    for pid, p in vivas.items():
        importe = _int(p.get("amount"), 0) or 0
        pujas += int(importe * SE_REVENDE) if pid in solos else importe
    return saldo - pujas + int(inventario_valor) + int(ventas_pendientes) + cobrado


def es_de_esta_vuelta(v10, ahora, run_id=None) -> str | None:
    """
    None si el estado de la vuelta es de ESTA vuelta: si los dos traen el
    `run_id` de GitHub, tiene que ser el mismo (las vueltas de las 04:45
    y 04:50 van seguidas: a 5 minutos, la hora no las distingue); si no,
    su `timestamp` a `VUELTA_VIEJA_MINUTOS` o menos antes de `ahora` (uno
    posterior, también). Si no, el motivo para no contarlo.

    Con un 429 la v10 sale con 0 sin escribir su estado, y la caché
    devuelve el de la vuelta anterior: sus cobros (ya dentro del saldo
    nuevo) se sumarían otra vez a la caja y al saldo, y un saldo inflado
    apaga las reglas del rojo. Sin hora, no se sabe de qué vuelta es: no
    se cuenta. Pura, nunca lanza.
    """
    try:
        suyo = (v10 or {}).get("run_id") if isinstance(v10, dict) else None
        if run_id and suyo:
            if str(suyo) != str(run_id):
                return f"el estado de la vuelta es de otra vuelta (run {suyo}, esta {run_id})"
            return None
        sello = (v10 or {}).get("timestamp") if isinstance(v10, dict) else None
        if not sello:
            return "el estado de la vuelta no trae hora"
        cuando = datetime.fromisoformat(str(sello).replace("Z", "+00:00"))
        if cuando.tzinfo is None:
            cuando = cuando.replace(tzinfo=timezone.utc)
        if ahora.tzinfo is None:
            ahora = ahora.replace(tzinfo=timezone.utc)
        if cuando < ahora - timedelta(minutes=VUELTA_VIEJA_MINUTOS):
            minutos = int((ahora - cuando).total_seconds() // 60)
            return f"el estado de la vuelta es de hace {minutos} min (de otra vuelta)"
        return None
    except Exception as error:                      # noqa: BLE001
        return f"el estado de la vuelta no se puede fechar: {type(error).__name__}"


def lo_de_esta_vuelta(v10, ahora=None, run_id=None, cartera=False, vistas=None) -> dict:
    """
    Lo que ESTA vuelta ya hizo antes que la mejora (la foto es de antes),
    de los bloques `subasta`, `orden_del_gestor`, `chollos` y `ronda` de
    `v10_full_autonomous_status.json`, solo lo que salió bien (`exito`):

        ya_pujados  {id} pujados (no se vuelve a pujar por ellos)
        gastado     lo pujado, para `maximumBid` (como antes)
        pujas       {id: importe} de cada puja puesta (enviada con éxito)
        solas       {id} de las de la ronda y los chollos (se revenden
                    solas: cuentan al 7 % en la caja)
        cobros      {id: importe} de las ofertas del Computer aceptadas
        descartado  None, o por qué no se ha contado nada

    Con `ahora` (`correr` lo pasa siempre), solo si es de ESTA vuelta
    (`es_de_esta_vuelta`); si no, todo vacío y `descartado` dice por qué.

    El 12/10 la orden pujó 3.777.000 por Iván Romero y 4.989.000 por
    Gerard Martín y la ronda 1.101.000 por el 1462 en la misma vuelta: la
    caja de la mejora solo veía `maximumBid` bajar.

    LA CESTA (`subasta`, 02/11/2026). Solo está con el colchón de la
    cesta puesto (`la_subasta_en_el_colchon.el_bloque_de_la_vuelta`): lo
    que la cesta del reset pujó y lo que reservó, como pujas de la orden
    (cuentan enteras, no se revenden solas). La cesta va ANTES de la foto
    que se saca tras una escritura de v10, así que la foto del disco
    puede traerla ya: con `vistas` ({id: importe} de nuestras pujas en la
    foto), de cada una solo cuenta lo que la foto aún no trae (ni dos
    veces en `maximumBid` ni más baja de lo que hay); si la foto ya la
    trae entera, solo `ya_pujados`. Si después la orden, los chollos o
    la ronda pujan por el mismo, a `gastado` solo va lo que crece sobre
    la de la cesta (una puja por jugador). Las del libro que la foto no
    trae (`subasta.sin_foto`) solo van a `ya_pujados`: casi siempre son
    rechazadas o retiradas, y la caja de la mejora también decide
    ventas (los revisores, 02/11). Pura, nunca lanza.
    """
    salida = {"ya_pujados": set(), "gastado": 0, "pujas": {}, "solas": set(), "cobros": {},
              "canceladas": set(),
              "descartado": None}
    try:
        if ahora is not None:
            salida["descartado"] = es_de_esta_vuelta(v10, ahora, run_id)
            if salida["descartado"]:
                return salida
        # {id: lo comprometido tras la cesta}: si un bloque de despues
        # puja otra vez por el mismo, Biwenger deja una puja por jugador
        # y solo baja `maximumBid` lo que crece (solo hay cesta con su
        # colchon puesto).
        cesta = {}
        for bloque in ("subasta", "orden_del_gestor", "chollos", "ronda"):
            if bloque == "subasta":
                # Lo del libro que la foto no trae (`sin_foto`): no va en
                # `hechas` ni en la caja (casi siempre rechazada o
                # retirada), pero no se vuelve a pujar por ellos.
                for f in ((v10 or {}).get(bloque) or {}).get("sin_foto") or []:
                    q = _int(f.get("id")) if isinstance(f, dict) else None
                    if q is not None:
                        salida["ya_pujados"].add(q)
            for h in ((v10 or {}).get(bloque) or {}).get("hechas") or []:
                if not isinstance(h, dict) or not h.get("exito"):
                    continue
                pid = _int(h.get("player_id"))
                importe = _int(h.get("importe"), 0) or 0
                if bloque == "subasta":
                    if h.get("accion") != "PUJAR" or pid is None or importe <= 0:
                        continue
                    ya = _int((vistas or {}).get(pid), 0) or 0
                    salida["ya_pujados"].add(pid)
                    cesta[pid] = max(ya, importe)
                    if importe > ya:
                        salida["gastado"] += importe - ya
                        salida["pujas"][pid] = importe
                    continue
                if h.get("accion") == "PUJAR":
                    salida["ya_pujados"].add(pid)
                    if pid in cesta:
                        salida["gastado"] += max(0, importe - cesta[pid])
                        cesta[pid] = max(cesta[pid], importe)
                    else:
                        salida["gastado"] += importe
                    if pid is not None:
                        salida["pujas"][pid] = importe
                        # Con LA CARTERA (16/10) la ronda ya no revende
                        # sola: su puja cuenta entera, como la de la orden.
                        if bloque == "chollos" or (bloque == "ronda" and not cartera):
                            salida["solas"].add(pid)
                elif h.get("accion") == "ACEPTAR_OFERTA_DEL_COMPUTER" and pid is not None:
                    salida["cobros"][pid] = salida["cobros"].get(pid, 0) + importe
                elif h.get("accion") == "CANCELAR_PUJA" and pid is not None:
                    # (14/10: la orden retiro la de Pablo Ramon y la mejora
                    # la seguia restando de la foto, que es de antes.)
                    salida["canceladas"].add(pid)
                    salida["pujas"].pop(pid, None)
    except Exception:                               # noqa: BLE001
        pass
    return salida


def las_ventas_de_la_orden(orden, *, plantilla, pujadas, mercado=None) -> list:
    """
    Los `vender_si_ficha` de la orden que SIGUEN EN PIE (13/10/2026): el
    que sale aún es nuestro (`plantilla`, ya sin lo vendido en esta
    vuelta) y su relevo (su `si_esta` y el general, si lo hay: la orden
    pide los dos) está en la plantilla o tiene puja viva nuestra
    (`pujadas`: las de la foto y las de esta vuelta). Con `mercado` (el
    del Computer, para `pendientes`), vale también un relevo que sigue en
    él (la orden puede volver a pujar); un mercado vacío es no saberlo, y
    vale. Sin relevo, la orden no lo vende nunca.

    El 13/10: vendidos Jutglà y Rico, la orden los sigue listando hasta el
    30/11 y su venta se contaba otra vez en cada vuelta (+3,1 M que no
    existen); perdida la puja por Iván Romero, Jutglà no se vende nunca y
    se contaba igual. Pura, nunca lanza.
    """
    salida = []
    try:
        plantilla = set(plantilla or ())
        pujadas = set(pujadas or ())
        venta = (orden or {}).get("vender_si_ficha") or {}
        general = _int(venta.get("si_esta"))

        def _llega(relevo):
            return (relevo in plantilla or relevo in pujadas
                    or (mercado is not None and (not mercado or relevo in mercado)))

        for j in venta.get("jugadores") or []:
            if not isinstance(j, dict) or _int(j.get("player_id")) not in plantilla:
                continue
            relevos = {r for r in (general, _int(j.get("si_esta"))) if r is not None}
            if relevos and all(_llega(r) for r in relevos):
                salida.append(j)
    except Exception:                               # noqa: BLE001
        pass
    return salida


def la_caja_de_la_jornada(foto: dict, *, liga, orden, libro, solos, inventario,
                          esta_vuelta=None, manda_la_orden=frozenset()) -> int:
    """
    La caja de la jornada como la monta `correr`: `la_caja` con el
    inventario de la ronda y los chollos y las ventas pendientes (las de
    `vender_si_ficha` de la orden por su suelo / 0,90 y los que salen por
    la mejora, al 95 %), menos los `fichar` de la orden aún sin puja.

    Con `esta_vuelta`: lo vendido en esta vuelta YA es caja (entra por
    `cobros`) y no cuenta otra vez ni como venta pendiente ni como
    inventario; y un `fichar` que esta vuelta ya pujó cuenta por su puja,
    no dos veces. Sin pasarlo, lo de antes.

    SIN FANTASMAS (13/10/2026): una venta pendiente es solo la que sigue
    en pie. La de la orden, si el que sale aún es nuestro y su relevo está
    dentro o con puja viva (`las_ventas_de_la_orden`); la de la mejora, si
    el que sale aún es nuestro y el que entra está dentro o con puja viva
    (lo mismo que `decidir` suelta, ahora ANTES de la caja). Vendido en
    una vuelta anterior, su dinero ya está en el saldo. Y un `fichar` sin
    puja se resta solo si el jugador sigue en el mercado del Computer (la
    orden puede volver a pujar): perdido ante un rival, ya no se paga. Un
    mercado vacío es no saberlo: se resta, como antes. Pura.

    LA ORDEN MANDA EN EL CAMBIO (03/11/2026): `manda_la_orden` ({id} de
    `la_orden_manda`) son los que entran por un cambio del libro que la
    orden viva esta fichando y por los que vende a alguien. Ese cambio ya
    no es de la mejora: la venta del que salia por el no cuenta (por ese
    fichaje, solo lo que vende la orden). Vacio (sin pasarlo): lo de
    antes, byte a byte.
    """
    esta = esta_vuelta or {}
    vendidos = set(esta.get("cobros") or {})
    pujadas = set(foto.get("nuestras_pujas") or {}) | set(esta.get("pujas") or {})
    plantilla = set(foto.get("plantilla") or set()) - vendidos
    mercado = foto.get("mercado") or {}
    orden = orden or {}
    venta = las_ventas_de_la_orden(orden, plantilla=plantilla, pujadas=pujadas)

    # EL PEOR CASO (14/10/2026). Las pujas vivas se resuelven a la vez y
    # cada una puede ganarse o perderse. La venta del que sale solo llega
    # si se GANA la de su relevo; la puja se resta entera. Un cambio que da
    # caja (Lemar por Exposito: -3,77 M + 4,6 M) no puede pagar otro que la
    # quita (Pablo Ramon por Diego Rico: -1,46 M + 0,47 M): si se gana el
    # segundo y se pierde el primero, la J9 empezaba en -0,7 M. Asi que la
    # venta cuyo relevo aun no es nuestro cuenta, como mucho, lo que cuesta
    # su relevo: el cambio que da caja vale 0 (como si se perdiera) y el
    # que la quita, lo que quita (como si se ganara).
    pujas_vivas = {}
    for q, puja in (foto.get("nuestras_pujas") or {}).items():
        pujas_vivas[_int(q)] = _int((puja or {}).get("amount"), 0) or 0
    for q, importe in (esta.get("pujas") or {}).items():
        pujas_vivas[_int(q)] = _int(importe, 0) or 0

    def _hasta_su_relevo(cobro, relevos):
        por_llegar = [r for r in relevos if r is not None and r not in plantilla]
        if not por_llegar:
            return cobro
        return min(cobro, sum(pujas_vivas.get(r, 0) for r in por_llegar))

    general = _int(((orden or {}).get("vender_si_ficha") or {}).get("si_esta"))
    de_la_orden_euros = sum(
        _hasta_su_relevo(int(int((_int(j.get("suelo"), 0) or 0) / SUELO) * VENTA),
                         {general, _int(j.get("si_esta"))})
        for j in venta
    )
    # Un mismo jugador no se vende dos veces: si la orden ya cuenta su
    # venta, la del libro no suma (tercera revision: la orden vuelve a
    # pujar por un relevo perdido y la mejora ya lo habia cambiado).
    de_la_orden = {_int(j.get("player_id")) for j in venta}
    por_el_que_sale = {}
    for k, c in (libro or {}).items():
        sale, entra = _int(c.get("sale")), _int(k)
        # LA ORDEN MANDA EN EL CAMBIO: el cambio cuyo que entra ficha la
        # orden es de la orden; su venta, la que ella diga (arriba).
        if manda_la_orden and entra in manda_la_orden:
            continue
        if sale not in plantilla or sale in de_la_orden:
            continue
        if not (entra in plantilla or entra in pujadas):
            continue
        cobro = _hasta_su_relevo(
            int((_int((liga.get(sale) or {}).get("price"), 0) or 0) * VENTA), {entra})
        por_el_que_sale[sale] = max(por_el_que_sale.get(sale, 0), cobro)
    return la_caja(
        foto, se_venden_solos=solos,
        inventario_valor=int(sum(_int((liga.get(p) or {}).get("price"), 0) or 0
                                 for p in inventario if p not in vendidos) * VENTA),
        ventas_pendientes=de_la_orden_euros + sum(por_el_que_sale.values())
        - sum(_int(f.get("puja"), 0) or 0 for f in orden.get("fichar") or []
              if _int(f.get("player_id")) not in pujadas
              and _int(f.get("player_id")) not in plantilla
              and (not mercado or _int(f.get("player_id")) in mercado)),
        esta_vuelta=esta_vuelta,
    )


def las_probabilidades(status) -> dict:
    """
    {id: titularidad} de NUESTRA plantilla entera: `roster.players` (la
    plantilla, con `starter_probability`) y, si falta alguno, el de
    `lineup.players`. `todaLaLiga` no la trae nunca: sin esto, el de la
    ronda o los chollos que no está en el once no se podía adoptar. Pura,
    nunca lanza.
    """
    salida = {}
    try:
        for bloque in ("roster", "lineup"):
            for p in ((status or {}).get(bloque) or {}).get("players") or []:
                pid = _int((p or {}).get("id"))
                prob = (p or {}).get("starter_probability")
                if pid is not None and prob is not None and pid not in salida:
                    salida[pid] = prob
    except Exception:                               # noqa: BLE001
        pass
    return salida


def _el_tablero_de_ff(ruta) -> dict:
    """El tablero de FF: `ruta` (por defecto `TABLERO_FF`) o el tablero
    ya leido (un dict). Sin fichero o con basura, {}. Nunca lanza."""
    try:
        tablero = ruta if isinstance(ruta, dict) else _leer(ruta or TABLERO_FF, {})
        return tablero if isinstance(tablero, dict) else {}
    except Exception:                               # noqa: BLE001
        return {}


def las_de_otra_jornada(ruta=None) -> frozenset:
    """
    LA JORNADA DE CADA PAGINA (25/10/2026). Los ids de Biwenger cuya
    ficha del tablero de FF (`ruta`, por defecto `TABLERO_FF`, o el
    tablero ya leido) salio de una CONFIRMADA (`ff_page_lineup`
    exactamente "CONFIRMADA") que es:

        de OTRA jornada  `ff_de_otra_jornada` exactamente True, la marca
                         que pone `futbolfantasy_provider.
                         build_player_entry` con el interruptor; o
        de jornada que no se pudo leer  `ff_page_matchday` presente y
                         None (FF cambio la pagina, o sus marcas no
                         coinciden): mientras se puede comprar, una
                         confirmada solo es de un partido ya jugado.

    La POSIBLE de otra jornada NO esta aqui (revision del 25/10/2026):
    es un pronostico, lo mejor que hay hasta que llega el de la
    siguiente. Sin fichero, con basura o sin marcas (tablero de antes del
    interruptor), vacio: lo de siempre. Nunca lanza.
    """
    try:
        fichas = _el_tablero_de_ff(ruta).get("players")
        if not isinstance(fichas, list):
            return frozenset()
        salida = set()
        for ficha in fichas:
            if not isinstance(ficha, dict) or ficha.get("ff_page_lineup") != "CONFIRMADA":
                continue
            de_otra = ficha.get("ff_de_otra_jornada") is True
            sin_leer = "ff_page_matchday" in ficha and ficha.get("ff_page_matchday") is None
            if not (de_otra or sin_leer):
                continue
            pid = _int(ficha.get("player_id"))
            if pid is not None:
                salida.add(pid)
        return frozenset(salida)
    except Exception:                               # noqa: BLE001
        return frozenset()


def los_avisos_del_tablero(ruta=None) -> list:
    """
    LA JORNADA DE CADA PAGINA, SIN SILENCIOS (25/10/2026). Lo que el
    tablero de FF (`ruta`, por defecto `TABLERO_FF`, o el tablero ya
    leido) dice de la jornada de sus paginas y hay que ver:

        sus alarmas (`metadata.matchday_alarms`, del proveedor): la
            jornada del tablero no cuadra con ninguna pagina (un
            calendario caido la deja en 1), o ninguna pagina dice la
            suya (FF ha cambiado su pagina);
        los equipos cuya pagina no dice de que jornada es
            (`metadata.pages_without_matchday`): para ellos solo se
            frena la confirmada, la posible se usa tal cual.

    Una lista de textos, vacia si no hay nada (o sin tablero, o con
    basura). Nunca lanza.
    """
    try:
        meta = _el_tablero_de_ff(ruta).get("metadata")
        meta = meta if isinstance(meta, dict) else {}
        alarmas = meta.get("matchday_alarms")
        avisos = [str(a) for a in alarmas if a] if isinstance(alarmas, list) else []
        sin = meta.get("pages_without_matchday")
        if isinstance(sin, list) and sin:
            avisos.append("paginas de FF sin jornada legible: "
                          + ", ".join(str(e) for e in sin))
        return avisos
    except Exception:                               # noqa: BLE001
        return []


def los_estados(snapshot, liga) -> dict:
    """
    {id: status} para EL PARTE DEL RELEVO: el del catálogo de la foto de
    la vuelta (`la_orden_del_gestor.leer_los_estados`) y, si no lo trae,
    el de `todaLaLiga`. Pura, nunca lanza.
    """
    estados = {}
    try:
        for pid, ficha in (liga or {}).items():
            if isinstance(ficha, dict) and ficha.get("status") is not None:
                estados[pid] = ficha.get("status")
        from src.actions.la_orden_del_gestor import leer_los_estados

        for pid, estado in leer_los_estados(snapshot).items():
            if estado is not None:
                estados[pid] = estado
    except Exception:                               # noqa: BLE001
        pass
    return estados


def el_contexto(status, calendario, ahora) -> dict:
    """
    El `contexto` de `el_calendario_de_puntos`, UNA vez por vuelta, con
    las `RONDAS_DEL_CALENDARIO` próximas rondas PRINCIPALES (un aplazado
    se puntúa con el once de su jornada: no se planea). `calendario`: un
    dict ya leído, o la ruta (por defecto la de los chollos). Nunca
    lanza: si algo falla, un contexto no disponible con el motivo, y la
    mejora usa el `esperado`.
    """
    try:
        from src.analysis.el_calendario_de_puntos import contexto

        if not isinstance(calendario, dict):
            from src.actions.los_chollos import CALENDARIO

            calendario = _leer(CALENDARIO if calendario is None else calendario, {})
        # LA FASE DE LA J23 (12/12/2026, `la_fase_de_la_jornada`): encendida,
        # la parte 2 de la J23 no es principal (se puntua con el once del
        # 02/12) y no se planea. Apagada, la llamada de siempre.
        from src.analysis.la_fase_de_la_jornada import argumentos

        return contexto(status, calendario, ahora, n=RONDAS_DEL_CALENDARIO,
                        solo_principales=True, **argumentos())
    except Exception as error:                      # noqa: BLE001
        return {"available": False, "reason": f"{type(error).__name__}: {error}"}


# ============================================================
# EL PASO DEL WORKFLOW
# ============================================================

def _leer(ruta, defecto):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return defecto


def _la_ultima_foto():
    fotos = sorted((RAIZ / "data").glob("snapshot_*.json"))
    return _leer(fotos[-1], {}) if fotos else {}


def escribir_la_vuelta(hechas, ruta=None, ahora=None) -> bool:
    """
    LO QUE HIZO LA MEJORA EN ESTA VUELTA (13/10/2026), para el cierre de
    la jornada, que corre después y no lo ve en la foto (es de antes):

        {"run_id": GITHUB_RUN_ID, "generated_at": ISO UTC,
         "hechas": las de `ejecutar`, tal cual (lista vacía si nada)}

    `ruta`, por defecto `VUELTA_MEJORA`. True si se escribió. Nunca lanza.
    """
    try:
        cuando = ahora if isinstance(ahora, datetime) else datetime.now(timezone.utc)
        if cuando.tzinfo is None:
            cuando = cuando.replace(tzinfo=timezone.utc)
        datos = {"run_id": os.environ.get("GITHUB_RUN_ID"),
                 "generated_at": cuando.astimezone(timezone.utc).isoformat(),
                 "hechas": list(hechas) if isinstance(hechas, list) else []}
        ruta = Path(ruta or VUELTA_MEJORA)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False, default=str) + "\n",
                        encoding="utf-8")
        return True
    except Exception:                               # noqa: BLE001
        return False


def _con_los_conservados(ids, fuera):
    """CONSERVAR SE RESPETA (23/12/2026): los `protegidos` de la mejora mas
    los de `conservar` de la orden: un conservado no puede ser el que sale
    de un cambio nuevo (el escritor le frenaria la venta despues de fichar
    al que entra). `fuera["conservados"]` (las guardias) manda; si las
    guardias traen sus `protegidos` y no sus conservados, no se lee la orden
    de produccion. Apagado, `ids` tal cual. Ver
    `src/analysis/conservar_se_respeta.py`. Nunca lanza."""
    try:
        from src.analysis.conservar_se_respeta import con_los_conservados

        if "conservados" in fuera:
            return con_los_conservados(ids, conservados=fuera["conservados"] or ())
        if "protegidos" in fuera:
            return ids
        return con_los_conservados(ids)
    except Exception:                               # noqa: BLE001
        return ids


def correr(status=None, snapshot=None, v10=None, escritor_factory=None,
           ahora: datetime | None = None, libro_ruta=None, calendario=None,
           de_fuera=None, vuelta_ruta=None) -> dict:
    """
    La mejora del once, en esta vuelta. Nunca lanza.

        calendario  el de LaLiga (dict o ruta; por defecto el de los
                    chollos). Solo se lee con
                    `BORDALAS_EL_CALENDARIO_EN_LA_MEJORA`.
        de_fuera    para las guardias: lo que si no se lee de producción
                    (`orden`, `vetados`, `protegidos`, las rutas
                    `libro_ronda` y `libro_chollos`, `horas_jornada`,
                    `puede_escribir`, `en_curso`, `rotando`: los ids de
                    las parejas abiertas de la rotación;
                    `de_otra_jornada`: los ids con la titularidad de una
                    confirmada de otra jornada, y `avisos_de_ff`, lo que
                    el tablero avisa de sus paginas; solo con
                    `BORDALAS_LA_JORNADA_DE_CADA_PAGINA`, que ademas deja
                    los avisos en `salida["avisos_de_ff"]` si hay). Lo que
                    no trae, de producción, como siempre.
        vuelta_ruta dónde va `escribir_la_vuelta` (encendida, siempre,
                    también con error). Por defecto `VUELTA_MEJORA`; con
                    `libro_ruta` y sin esto, junto al libro (quien mueve
                    el libro no escribe en producción).
    """

    salida = {"activa": activa(), "motivo": None, "acciones": [], "hechas": [],
              "adoptados": [], "plan": None, "v10_descartado": None}

    try:
        if not salida["activa"]:
            salida["motivo"] = "APAGADA"
            return salida

        from src.actions.la_orden_del_gestor import (
            _intocables, _pid, ejecutar, leer_la_foto, leer_la_orden, protegidos,
            vetados,
        )
        from src.actions.los_chollos import (
            LIBRO as LIBRO_CHOLLOS, _puede_escribir, horas_a_la_jornada,
        )
        from src.actions.la_ronda_de_la_manana import LIBRO as LIBRO_RONDA

        fuera = de_fuera if isinstance(de_fuera, dict) else {}
        ahora = ahora or datetime.now(timezone.utc)
        status = status if status is not None else _leer(STATUS, {})
        snapshot = snapshot if snapshot is not None else _la_ultima_foto()
        v10 = v10 if v10 is not None else _leer(V10, {})

        yo = _pid((snapshot.get("league") or {}).get("user"))
        foto = leer_la_foto(snapshot, yo)

        # Lo que esta misma vuelta ya hizo (la foto es de antes): lo
        # pujado baja `maximumBid` y no se vuelve a pujar; lo pujado y lo
        # cobrado entran en la caja; lo vendido ya no sale otra vez. Solo
        # si el estado es de ESTA vuelta (con un 429 queda el de otra).
        from src.actions.la_ronda_de_la_manana import la_cartera_activa
        cartera = la_cartera_activa()
        # `vistas`: lo que la foto del disco ya trae, para no contar dos
        # veces la cesta si la foto es de despues (solo hay cesta con su
        # colchon puesto).
        esta_vuelta = lo_de_esta_vuelta(
            v10, ahora, os.environ.get("GITHUB_RUN_ID"), cartera=cartera,
            vistas={q: _int((p or {}).get("amount"), 0) or 0
                    for q, p in (foto.get("nuestras_pujas") or {}).items()})
        salida["v10_descartado"] = esta_vuelta["descartado"]
        ya_pujados = esta_vuelta["ya_pujados"]
        vendidos = set(esta_vuelta["cobros"])
        # Lo retirado en esta vuelta ya no es una puja viva (la foto es de
        # antes): ni se resta de la caja ni bloquea a nadie.
        foto["nuestras_pujas"] = {
            q: v for q, v in (foto.get("nuestras_pujas") or {}).items()
            if _int(q) not in esta_vuelta.get("canceladas", set())}
        foto["maximo_de_puja"] = ((_int(foto.get("maximo_de_puja"), 0) or 0)
                                  - esta_vuelta["gastado"])

        liga = {}
        for p in (status.get("todaLaLiga") or {}).get("players") or []:
            if _int(p.get("id")) is not None:
                liga[_int(p["id"])] = p
        once = (status.get("lineup") or {}).get("players") or []
        escaparate = (status.get("libro_del_escaparate") or {}).get("players") or []

        orden = (fuera["orden"] if "orden" in fuera else leer_la_orden()) or {}
        pendientes = {_int(f.get("player_id")) for f in orden.get("fichar") or []}
        # SIN FANTASMAS (13/10/2026): el que la orden vende y aún es
        # nuestro queda quieto solo mientras su relevo está dentro, con
        # puja viva o aún en el mercado del Computer. Perdido el relevo, la
        # orden no lo vende nunca y vuelve a poder cambiarse. El que ya no
        # es nuestro, como antes (no se vuelve a fichar).
        nuestros_ahora = set(foto["plantilla"]) - vendidos
        siguen = {_int(j.get("player_id")) for j in las_ventas_de_la_orden(
            orden, plantilla=nuestros_ahora,
            pujadas=set(foto.get("nuestras_pujas") or {}) | set(esta_vuelta["pujas"]),
            mercado=foto.get("mercado") or {})}
        venta = (orden.get("vender_si_ficha") or {}).get("jugadores") or []
        pendientes |= {_int(j.get("player_id")) for j in venta
                       if _int(j.get("player_id")) not in nuestros_ahora
                       or _int(j.get("player_id")) in siguen}
        # los `no_pujar` del gestor
        pendientes |= set(fuera["vetados"] if "vetados" in fuera else vetados())
        pendientes |= vendidos
        # LA ROTACION (17/10/2026): ni el que sale de una de sus parejas
        # abiertas (su relevo ya esta pujado o dentro: otro relevo seria
        # una segunda compra contando la misma venta) ni el que entra.
        # Apagada, nadie. Quien mueve el libro no lee el de produccion.
        if "rotando" in fuera:
            rotando = set(fuera["rotando"] or ())
        else:
            from src.actions.la_rotacion import LIBRO as LIBRO_ROTACION, las_parejas_abiertas

            abiertas = las_parejas_abiertas(
                Path(libro_ruta).with_name(LIBRO_ROTACION.name) if libro_ruta else None)
            rotando = abiertas["salen"] | abiertas["entran"]
        pendientes |= rotando

        ruta_ronda = fuera.get("libro_ronda") or LIBRO_RONDA
        ruta_chollos = fuera.get("libro_chollos") or LIBRO_CHOLLOS
        libro_ronda = _leer(ruta_ronda, {})
        libro_chollos = _leer(ruta_chollos, {})
        libros = {_int(k) for k in list(libro_ronda) + list(libro_chollos)}
        inventario = {p for p in libros if p in foto["plantilla"] and p not in vendidos}
        # LA CARTERA (16/10/2026): lo que puja la ronda ya no se revende
        # solo antes de la jornada; su puja viva cuenta entera. Lo que ya
        # es nuestro sigue contando como inventario: si hace falta, el
        # cierre lo vende antes de la jornada.
        solos = ({_int(k) for k in libro_chollos} if cartera else libros)

        libro = _leer(libro_ruta or LIBRO, {})
        # LA ORDEN MANDA EN EL CAMBIO (03/11/2026), solo con su interruptor:
        # los cambios del libro cuyo que entra ficha la orden viva y vende
        # a alguien por el. Se decide aqui, una vez por vuelta, y lo usan
        # la caja y `decidir`. Los suyos, los de la foto mas lo que esta
        # vuelta ya cobro (la orden acaba de vender por el que llega).
        # Apagado (o sin ninguno), ni se pasa: lo de siempre.
        manda = la_orden_manda(orden, libro, ahora,
                               plantilla=set(foto.get("plantilla") or ()) | vendidos)
        con_la_orden = {"manda_la_orden": manda} if manda else {}
        caja = la_caja_de_la_jornada(
            foto, liga=liga, orden=orden, libro=libro, solos=solos,
            inventario=inventario, esta_vuelta=esta_vuelta, **con_la_orden,
        )
        # El saldo de la foto, con lo ya cobrado en esta vuelta (para el
        # suelo en rojo y el parte del relevo).
        if esta_vuelta["cobros"]:
            foto["saldo"] = ((_int(foto.get("saldo"), 0) or 0)
                             + sum(esta_vuelta["cobros"].values()))

        # LA HUCHA (02/11/2026), solo con su interruptor: con el saldo de
        # la foto mas lo cobrado en la vuelta y las pujas vivas como las
        # cuenta el cierre (`las_pujas_vivas` con su `lo_de_esta_vuelta`,
        # que trae tambien el carril); `maximumBid`, el de arriba menos lo
        # del carril. Apagada, ni se lee.
        con_la_hucha = {}
        from src.analysis import la_hucha as _la_hucha

        if _la_hucha.activa():
            from src.actions.el_cierre_de_la_jornada import (
                las_pujas_vivas, lo_de_esta_vuelta as _lo_del_cierre,
            )

            de_v10 = {} if esta_vuelta["descartado"] else (v10 if isinstance(v10, dict) else {})
            vuelta_del_cierre = _lo_del_cierre(de_v10)
            del_carril = _la_hucha.lo_pujado_por_el_carril(de_v10.get("carril"))
            maximo_h = _int(foto.get("maximo_de_puja"))
            h = _la_hucha.de_la_foto(
                foto, pujas=las_pujas_vivas(foto, vuelta_del_cierre),
                maximo_de_puja=None if maximo_h is None else maximo_h - del_carril,
                ahora=ahora)
            if _la_hucha.esta_activa(h):
                con_la_hucha["hucha"] = h
                salida["hucha"] = _la_hucha.el_resumen(h)

        # EL CALENDARIO, una vez por vuelta y solo con su interruptor.
        ctx = el_contexto(status, calendario, ahora) if el_calendario_activo() else None

        # LA JORNADA DE CADA PAGINA (25/10/2026), solo con su interruptor:
        # los que tienen el % de una confirmada de FF de otra jornada, y
        # lo que el tablero avisa de sus paginas. En produccion, el
        # tablero que el paso de la v10 acaba de escribir (el panel salio
        # de el en el mismo job), leido una vez. Dado
        # (`de_fuera["de_otra_jornada"]`, y `de_fuera["avisos_de_ff"]`),
        # manda; con `libro_ruta`, el de junto al libro: quien mueve el
        # libro no lee el de produccion. Apagado, ni se abre.
        de_otra_jornada = frozenset()
        if la_jornada_de_cada_pagina_activa():
            if "de_otra_jornada" in fuera:
                de_otra_jornada = frozenset(
                    _int(x) for x in (fuera["de_otra_jornada"] or ()) if _int(x) is not None)
                avisos_de_ff = [str(a) for a in (fuera.get("avisos_de_ff") or ())]
            else:
                tablero_ff = _el_tablero_de_ff(
                    Path(libro_ruta).with_name(TABLERO_FF.name) if libro_ruta else None)
                de_otra_jornada = las_de_otra_jornada(tablero_ff)
                avisos_de_ff = los_avisos_del_tablero(tablero_ff)
            if avisos_de_ff:
                salida["avisos_de_ff"] = avisos_de_ff

        d = decidir(
            once=once, liga=liga, escaparate=escaparate, foto=foto, libro=libro,
            inventario=inventario, pendientes=pendientes,
            intocables=_intocables(orden),
            protegidos=_con_los_conservados(
                set(fuera["protegidos"] if "protegidos" in fuera else protegidos()), fuera),
            ya_pujados=ya_pujados, caja=caja,
            horas_jornada=(fuera["horas_jornada"] if "horas_jornada" in fuera
                           else horas_a_la_jornada(ahora)),
            puede_escribir=(fuera["puede_escribir"] if "puede_escribir" in fuera
                            else _puede_escribir(ahora)),
            en_curso=(fuera["en_curso"] if "en_curso" in fuera
                      else jornada_en_curso(ahora)),
            calendario_de_puntos=ctx, puja_fuerte=la_puja_fuerte_activa(),
            solo_si_sube=la_mejora_solo_si_sube_activa(),
            en_9900=la_puja_en_9900_activa(),
            a_la_salida=la_mejora_a_la_salida_activa(),
            probabilidades=las_probabilidades(status),
            estados=los_estados(snapshot, liga),
            vendidos=vendidos,
            de_otra_jornada=de_otra_jornada,
            prima_que_gana=la_prima_que_gana_activa(),
            **con_la_orden,
            **con_la_hucha,
        )
        salida["acciones"], salida["plan"] = d["acciones"], d["plan"]

        for k in d["soltar"]:
            libro.pop(k, None)
        for c in d["adoptar"]:
            libro[str(c["entra"])] = {"sale": c["sale"], "suelo": c["suelo"],
                                      "puntos": c["puntos"], "adoptado": True}
            libro_ronda.pop(str(c["entra"]), None)
            libro_chollos.pop(str(c["entra"]), None)
            salida["adoptados"].append(c)
        if d["adoptar"]:
            for ruta, datos in ((ruta_ronda, libro_ronda), (ruta_chollos, libro_chollos)):
                try:
                    Path(ruta).write_text(json.dumps(datos, indent=2) + "\n")
                except Exception:                   # noqa: BLE001
                    pass

        if d["acciones"]:
            if escritor_factory is None:
                from src.biwenger.write_client import BiwengerWriteClient

                escritor_factory = BiwengerWriteClient
            hechas = ejecutar(d["acciones"], escritor_factory())
            salida["hechas"] = hechas
            for h in hechas:
                if h.get("accion") == "PUJAR" and h.get("exito"):
                    libro[str(h["player_id"])] = {
                        "sale": h.get("sale"), "suelo": h.get("suelo"),
                        "puja": h.get("importe"), "puntos": h.get("puntos"),
                    }
                    # LA PRIMA QUE GANA: la puja ya es la de verdad; se
                    # apunta tambien su prima (solo encendida).
                    if h.get("prima_que_gana") is not None:
                        libro[str(h["player_id"])]["prima_que_gana"] = h["prima_que_gana"]

        try:
            ruta = Path(libro_ruta or LIBRO)
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_text(json.dumps(libro, indent=2) + "\n")
        except Exception:                           # noqa: BLE001
            pass

        salida["motivo"] = "EJECUTADA" if (d["acciones"] or d["adoptar"]) else "NADA_QUE_HACER"

    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"ERROR: {type(error).__name__}: {error}"

    # Encendida, SIEMPRE (también con error o sin nada hecho): lo que esta
    # vuelta mandó, para el cierre de la jornada.
    try:
        if salida["activa"]:
            if vuelta_ruta is None and libro_ruta is not None:
                vuelta_ruta = Path(libro_ruta).with_name(VUELTA_MEJORA.name)
            escribir_la_vuelta(salida["hechas"], vuelta_ruta, ahora)
    except Exception:                               # noqa: BLE001
        pass

    return salida


def main() -> int:
    r = correr()
    plan = r.get("plan") or {}
    print("=" * 100)
    print("LA MEJORA DEL ONCE")
    print("=" * 100)
    print(f"  {r.get('motivo')}  caja de la jornada {plan.get('caja')}  "
          f"minimo {plan.get('minimo')}  puja disponible {plan.get('disponible')}")
    calendario = plan.get("calendario")
    if calendario:
        print(f"  calendario: {'SI' if calendario.get('usado') else 'NO'}  "
              f"{calendario.get('rondas') or ''} {calendario.get('motivo') or ''}")
    for c in plan.get("cambios") or []:
        print(f"  {c['entra_nombre']} por {c['sale_nombre']}: {c['puntos']:+} pts por jornada, "
              f"caja {c['caja']:+,}{' (ya es nuestro)' if c['ya_es_nuestro'] else ''}")
        if "xp_entra" in c:
            print(f"      xP {c['xp_entra']} (x{c['factor_entra']}) por {c['xp_sale']} "
                  f"(x{c['factor_sale']}); sin calendario {c['sin_calendario']:+}; "
                  f"vara: {c.get('medida')}")
    if (calendario or {}).get("frenados_por_el_margen"):
        print(f"  frenados por el margen del calendario: {calendario['frenados_por_el_margen']}")
    if plan.get("sin_subir"):
        print(f"  frenados por no subir (solo si sube): {plan['sin_subir']}")
    if plan.get("a_la_salida"):
        print(f"  a lo que piden en 9.900 (no suben hoy): {plan['a_la_salida']}")
    if plan.get("prima_que_gana"):
        print(f"  con la prima que gana (sobre lo que piden): {plan['prima_que_gana']}")
    if plan.get("prima_que_no_cabe"):
        print(f"  sin la prima que gana, no cabe (la caja de la jornada quedaria en rojo, "
              f"la puja maxima, lo libre de la hucha o el deficit): "
              f"{plan['prima_que_no_cabe']}")
    if plan.get("prima_que_gana_quieta"):
        print(f"  la prima que gana (encendida), quieta en esta vuelta: "
              f"{plan['prima_que_gana_quieta']}")
    elif ("prima_que_gana" in plan and not plan["prima_que_gana"]
          and not plan.get("prima_que_no_cabe")):
        print("  la prima que gana (encendida): ningun cambio elegido la pide (por uno del "
              "Computer que sube, de 1 a 8 M y de 0,5 puntos o mas)")
    for o in plan.get("de_otra_jornada") or []:
        print(f"  no sale {o.get('nombre')} ({o.get('id')}): su {o.get('titularidad')} % "
              f"es de una confirmada de FF de otra jornada")
    for o in plan.get("de_otra_jornada_entran") or []:
        print(f"  no entra {o.get('nombre')} ({o.get('id')}): su {o.get('titularidad')} % "
              f"es de una confirmada de FF de otra jornada")
    aviso = plan.get("de_otra_jornada_aviso")
    if aviso:
        print(f"  AVISO: quedan {aviso.get('horas_para_cerrar')} h para dejar de comprar y "
              f"{len(aviso.get('ids') or [])} titulares siguen con la confirmada de otra "
              f"jornada: {aviso.get('ids')}")
    for a in r.get("avisos_de_ff") or []:
        print(f"  AVISO del tablero de FF: {a}")
    if r.get("v10_descartado"):
        print(f"  lo de esta vuelta, sin contar: {r['v10_descartado']}")
    for f in plan.get("frenadas") or []:
        print(f"  frenada {f.get('guardia')} {f.get('player_id')}: {f.get('motivo')}")
    for c in plan.get("la_orden_manda") or []:
        print(f"  {c.get('linea')}")
    for a in r.get("acciones") or []:
        print(f"  -> {a.get('accion')} {a.get('player_id')} {a.get('importe') or a.get('precio')}")
    for h in r.get("hechas") or []:
        print(f"  hecha {h.get('accion')} {h.get('player_id')} exito={h.get('exito')} "
              f"http={h.get('http_status')} {h.get('error') or ''}")
    # LA MEJORA NUEVA EN SOMBRA (05/12/2026, hito 7): despues de la de
    # siempre, propone sus cambios y los apunta en su libro; NUNCA escribe
    # en Biwenger. Apagada, vuelve sin leer nada (`src/gestor/mejora_sombra.py`).
    try:
        from src.gestor.mejora_sombra import en_la_vuelta

        en_la_vuelta()
    except Exception:                               # noqa: BLE001
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
