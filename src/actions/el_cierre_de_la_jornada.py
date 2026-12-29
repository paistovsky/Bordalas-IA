"""
EL CIERRE DE LA JORNADA (12/10/2026)

POR QUE EXISTE

    El dueño, 12/10: «tú fichas jugadores mejores cada día y gente que
    va a subir; luego, antes del inicio de jornada, se mira el
    calendario, se decide el mejor XI y se vende a los que falten para
    estar en positivo». Empezar una ronda con el saldo en rojo son 0
    puntos para el once ENTERO.

    Ese cierre no lo hace nadie (mapa de la solvencia del 12/10):

        · `solvency_clock` solo calcula y enseña (ESTE MODULO NO VENDE).
          El reloj estricto de v10 (v10_full_autonomous_live.py:341-355)
          no ve las pujas vivas: el 12/10 a las 14:07 decia SIN_DEUDA
          con 659.783 € de saldo mientras la orden tenia pujados
          3.777.000 + 4.989.000 y la ronda 1.101.000.
        · Cada vendedor (orquestador, orden, ronda, chollos, mejora)
          cuenta la caja a su manera y desde la foto de antes de la
          vuelta, y ninguno mira el calendario.
        · La plantilla es de 11 justos: vender a quien no toca deja un
          hueco en el once.

    Y el reloj de las ofertas es estrecho (J9: primer partido el
    viernes 16/10 a las 21:00; el plazo del dueño, T-6 h, las 14:45).
    Vender solo se puede aceptando una oferta del Computer, y esa
    oferta solo nace para quien se publico ANTES de un reset de las
    07:00 (nace a las 07:03-07:09 y vive hasta el siguiente). El ultimo
    reset antes de un partido de las 21:00 es el de las 07:00 de ese
    mismo dia, y la primera vuelta que puede cobrar es la de las 07:15.
    Por eso se PUBLICA pronto (desde `HORAS_CIERRE`) y se COBRA cuando
    hay oferta.

LA REGLA

    1. CUANDO, y EL PLAZO DE LA CAJA. La proxima ronda de Biwenger de
       CUALQUIER clase (`la_proxima_jornada`: un adelantado o un
       aplazado que va aparte es su propia ronda, con su propio control
       del saldo) empieza dentro de `HORAS_CIERRE` (64 h), no hay
       ninguna jugandose y se puede escribir (la zona de silencio de
       04:45-07:00 solo deja a las vueltas de 04:45, 04:50 y 07:15).
       Esa ronda es el PLAZO: si la proxima es un aplazado (la J6
       Levante-Athletic del 21/10), la caja tiene que estar en >= 0 a
       SU hora, aunque el once se elija para la siguiente principal.
       (Ese 0 es EL OBJETIVO: con `BORDALAS_EL_CIERRE_DEJA_EL_COLCHON`,
       `COLCHON_DEL_CIERRE`, 1.000.000; ver EL CIERRE DEJA EL COLCHON. Lo
       mismo en 2, 3 y 4.)
    2. EL ONCE, el de la proxima ronda PRINCIPAL (`principal` en
       `el_calendario_de_puntos.las_rondas`). Un aplazado ('Jornada 6
       (aplazada)') lo puntua Biwenger con el once que habia cuando
       empezo su jornada (la regla del dueño): no se elige once para el
       ni pesa en el xP. El xP de la ronda del once y el de quedarse (3
       rondas) salen SOLO de rondas principales. Con TODA la plantilla
       (lo de la ronda y los chollos tambien es plantilla): xP con el
       rival delante (`el_calendario_de_puntos.xp_jugador`, tasa
       encogida hacia su tramo y factores sede x rival). Formaciones,
       las de `lineup_engine.FORMATIONS`. Yamal (los intocables de la
       orden) entra siempre que este sano. Fuera los que no esten 'ok'
       o 'warned' y los que ya se van (su relevo de la orden o de la
       mejora ya esta dentro).
       Lo de la ronda o los chollos que entra en este once se ADOPTA:
       sale de sus libros (los mismos ficheros y el mismo formato que
       usa la adopcion de la mejora del once) y queda en el plan
       (`adoptados`). Si no, la ronda lo malvenderia a menos de 20 h y
       los chollos en cuanto cubriera su coste, y el once se quedaria
       corto despues de que el cierre vendiera al banquillo contando
       con el. PERO (13/10/2026) solo si la caja al empezar la ronda,
       tras las pujas retiradas y las ventas elegidas (4), queda en
       >= 0, y si el jugador esta TAMBIEN en el once escrito
       (`status.lineup.players`). Porque el adoptado ya no lo vende
       nadie (el cierre no vende a nadie de su once) y al titular
       escrito al que desplaza tampoco: con la caja en rojo, su coste se
       quedaba dentro y la ronda empezaba en rojo (0 puntos para el once
       entero). Si no se cumple, no se adopta (la ronda o los chollos lo
       siguen vendiendo como tenian pensado) y el plan dice por que
       (`no_adoptados`).
    3. LA CAJA al empezar la ronda del plazo = saldo - TODAS nuestras
       pujas vivas a su importe entero (cualquiera se puede ganar en el
       reset) - lo pujado con exito en esta vuelta + lo cobrado en esta
       vuelta. Nada mas: ni premio de la jornada ni ventas pendientes.
       Si da >= 0, solo se publica (5) y se para.
    4. EN ROJO. Primero la palanca barata: a menos de `HORAS_SIN_TIEMPO`
       (40 h) se retiran las pujas vivas de la ronda y de los chollos
       (se resolverian en el ultimo reset, sin tiempo de revender), la
       mas grande primero, hasta volver a >= 0. Nunca la de un
       protegido, la de un `fichar` de la orden ni la del libro de la
       mejora, aunque su clave siga en el libro de los chollos (la
       orden la sustituye en el mismo jugador y a menos de 40 h ya no
       la vuelve a poner). Si sigue en rojo, se vende: candidatos =
       plantilla - el once - Yamal (por su nombre, siempre, este como
       este la orden) - protegidos - los TITULARES DEL ONCE ESCRITO
       (`status.lineup.players`) salvo que esten 'injured' o
       'sanctioned' (fuera seguro: un 'doubt' del once no se vende
       nunca, aunque el once del cierre lo siente) - los que ya vende
       la orden (`vender_si_ficha`) o la mejora - lo vendido en esta
       vuelta. Los de la orden o la mejora son suyos SOLO mientras su
       relevo llega (13/10/2026): esta en la plantilla, tiene puja viva
       nuestra o (la orden) sigue en el mercado del Computer. Perdida
       la puja por el relevo, nadie los vende y vuelven a ser del
       cierre. Se elige lo que cubre el deficit (al 95 % de su valor)
       perdiendo menos puntos de quedarse (xP de las 3 proximas rondas
       principales): con hasta `EXACTO_HASTA` (15) candidatos, el
       minimo EXACTO (todos los subconjuntos; a igual perdida, el que
       menos se pasa); con mas, voraz por puntos por euro, luego se
       quita a quien sobre (y si uno solo cubre perdiendo menos, ese).
       Si ni todos cubren, se venden todos y FALTA con el importe (los
       cambios del once son cosa de la mejora: aqui no se vende a nadie
       del once).
    5. LAS ESCRITURAS. PONER_A_LA_VENTA a su valor a todo candidato que
       no este publicado, ni en la foto ni en esta vuelta (tampoco lo
       que acaba de publicar el escaparate: su precio es suyo). No saca
       a nadie del once y hace nacer la oferta del proximo reset.
       ACEPTAR_OFERTA_DEL_COMPUTER para los elegidos si la oferta llega
       al 90 % de su valor, o la que haya a menos de `HORAS_SOLVENCIA`
       (20 h; con el colchon, solo a los elegidos para llegar a 0 y
       mientras la caja siga por debajo de 0). Nunca a uno del once, ni
       a un titular escrito sano o en duda, ni a un protegido, ni a
       Yamal. Una escritura por jugador y vuelta.
    6. EL PLAN se publica en `data/trading/el_cierre.json` (la ronda del
       once, el plazo, el once, lo adoptado, a quien se vende, el
       deficit, lo que falta, las pujas retiradas y la hora), para que
       otros lo lean. Encendido, se publica SIEMPRE: fuera de la
       ventana y tambien si algo falla (activo False y el error), para
       que nadie lea uno viejo.

LA FASE DE LA J23 (12/12/2026, `la_fase_de_la_jornada`, nace APAGADA)

    Con `rollingLockout`, la parte 2 de la J23 (febrero) es una fase
    aparte («Jornada 23 (aplazada)») que se puntua con el once del 02/12,
    como el Rayo-Athletic de la J8. Sin el interruptor, la mediana la
    hacia la ronda PRINCIPAL de la J23: el once del cierre y el xP de
    quedarse salian de los partidos de esa fase, que no cambian por lo
    que se venda (los del Barça, Madrid, Atletico y Real Sociedad, que no
    la juegan, con su xP neutro, factor 1,0: no a 0). Con el, y ya jugada
    la parte 1, la fase es el PLAZO (1) y el once y las ventas son los de
    la J24 (2), igual que con la J8 (plazo, la J8 aplazada; once, la
    J16). Antes del primer partido de una parte 1 asi, nada cambia.

LOS `conservar`

    El modelo del dueño: «se vende a los que falten para estar en
    positivo» (12/10), y publicar no es vender: «podemos estar en
    negativo toda la semana mientras publiquemos a nuestros jugadores
    para tener liquido». Un `conservar` se publica como cualquiera y
    se le puede aceptar una oferta, pero SOLO si no es titular del once
    escrito (la regla de los titulares de 4; la orden, que vende como
    ultimo recurso, va por su cuenta). Lo que no se publica nunca son
    los protegidos (`proteger` y `fichar`) y Yamal.

EL RELEVO NO SE VENDE (01/11/2026, `BORDALAS_EL_RELEVO_NO_SE_VENDE`)

    Con el interruptor, el que ENTRA por un cambio vivo de la mejora del
    once (`la_mejora_del_once.el_relevo`, con la plantilla de la vuelta
    y solo con la mejora encendida) no se elige para cobrar: si se
    vendiera, la mejora soltaria el cambio y el que sale ya no se
    venderia (Ramon Enriquez por Unai Lopez, el mie 04/11, con la caja de
    la J12 en rojo). Se PUBLICA como cualquier suplente (publicar no es
    vender, y asi tiene oferta si hace falta el ultimo recurso).
    EL ULTIMO RECURSO (revision del 01/11): si a menos de
    `HORAS_SOLVENCIA` (20 h) aun FALTA despues de todos los candidatos y
    del ultimo recurso de LA CARTERA, el relevo pasa a candidato como
    cualquier suplente (`ultimo_recurso_relevo`): sin oferta del Computer
    para el que sale, con la oferta bajo su suelo o con la mejora parada,
    perder el cambio cuesta menos que empezar la ronda en rojo. El plan
    lo dice (`el_relevo`: motivo, a quien, por que y el ultimo recurso;
    sin libro que leer o con la mejora apagada, nadie, como siempre).
    Apagado, el cierre de siempre byte a byte.

LA CAJA VE LA ORDEN (09/12/2026, V3, `BORDALAS_LA_CAJA_VE_LA_ORDEN`)

    Con el interruptor, la puja viva de un `fichar` de la orden cuenta
    solo por lo que NO pagan las ventas de `vender_si_ficha` que la orden
    hara antes de la ronda (`la_caja_ve_la_orden.el_credito`): las que
    esperan a ese fichaje (su `si_esta` o el general) y las que ya se
    venden porque su relevo es nuestro, por su oferta viva del Computer
    si llega al suelo y se cobra a tiempo. Sin esto, con un `si_esta`
    por jugador (Pepelu, 09/12) el credito era 0 y el cierre vendia a dos
    `conservar` de fuera de su once (Boye y Ramon) para pagar una puja
    que ya pagaban Remiro y Dani Lorenzo. Una venta que la orden ya pudo
    hacer en esta vuelta (corre antes, en v10) y no hizo no cuenta: el
    cierre la cubre como siempre. El plan lo dice
    (`la_caja_ve_la_orden`: credito, ventas y las que no cuentan).
    Apagado, el cierre de siempre byte a byte.

EL CIERRE DEJA EL COLCHON (12/12/2026, `BORDALAS_EL_CIERRE_DEJA_EL_COLCHON`,
nace APAGADO)

    La regla de la casa: al primer partido de la ronda, la caja (saldo
    menos las pujas vivas) en >= 1.000.000, no en >= 0. Con la cartera y
    la ronda encendidas, la ronda compra a credito hasta el jueves 21:07
    antes de una ronda del sabado y sus relojes de venta no corren: el
    que cuadra la caja es el cierre, y la dejaba justo por encima de 0
    (la J17: por debajo de 1 M en 4 de cada 10 simulaciones). Con el
    interruptor, `correr` pasa `objetivo=COLCHON_DEL_CIERRE` a `decidir`,
    y el objetivo manda donde antes mandaba el 0:

        · a menos de 40 h se retiran las pujas de la ronda y los chollos
          hasta llegar al objetivo (4): hasta 0, la mayor primero, como
          siempre; desde 0, la mas pequeña que sola llega al objetivo (si
          ninguna llega sola, la mayor, y otra vez);
        · el deficit es objetivo - caja tras retirar. Lo que se vende:
          PRIMERO lo de siempre para llegar a 0, con sus ultimos recursos
          (`vender_hasta_0`, lo mismo que elige el cierre con 0); el
          colchon AÑADE, del resto, lo que falte hasta el objetivo, y nunca
          quita nada de eso (revision: elegir de una vez para todo el
          deficit podia dejar fuera la venta con oferta que llega a 0 y
          empezar la ronda en rojo). Con la cartera, todo deficit saca lo
          de la ronda del once del cierre, y lo del once escrito es el
          ultimo recurso tambien para el colchon; el relevo de la mejora,
          solo para llegar a 0;
        · se adopta solo con la caja YA en el objetivo (2);
        · a menos de 20 h, la oferta que haya solo a los elegidos para
          llegar a 0, que se escriben primero, y solo mientras la caja,
          con lo que se cobra en esta vuelta desde el 90 %, siga por
          debajo de 0; los que estan solo por el colchon, desde el 90 %:
          nunca se malvende a nadie solo para el colchon (5);
        · los motivos: EN_POSITIVO (o RETIRANDO_PUJAS) solo con la caja en
          el objetivo; BAJO_EL_COLCHON entre 0 y el objetivo, ahora o con
          todo lo vendible; FALTA, si ni todo llega a 0; EN_ROJO_SE_VENDE,
          en rojo y las ventas llegan al objetivo. `falta` es lo que queda
          para el objetivo (para 0: `falta` - `objetivo`).

    La salida de `decidir` y el plan llevan `objetivo`. EL SEGURO: si con
    el objetivo `decidir` da ERROR (un fallo del camino nuevo), `correr`
    decide otra vez con 0, el cierre de siempre, y el plan lo dice
    (`objetivo_caido` y `error_con_el_objetivo`): un fallo no puede dejar
    la ventana sin cierre. No cuenta el premio de la jornada que llega
    antes de la ronda (como siempre). Apagado, el cierre de siempre byte a
    byte: ni el argumento ni la clave.

CONSERVAR SE RESPETA (23/12/2026, V5; LAS DOS PASADAS, V6)

    Con `src/analysis/conservar_se_respeta.py` encendido (`conservados`
    de `decidir`: `conservar`, `proteger` y `fichar` de la orden viva), un
    conservado solo se vende para llegar a 0 (su venta lleva `para_el_0`,
    que es lo que el escritor le pide al cierre), nunca para el colchon.
    Revision de la V5 (dos hallazgos medios, arreglados antes de sacar a
    nadie de `proteger`): el conservado de la cartera alineado no se vendia
    ni para llegar a 0, y `para_el_0` podia elegir conservados aunque con
    los demas bastara. Ahora el cierre vende en DOS PASADAS:

        1. La de siempre (banquillo, el ultimo recurso de la cartera y, a
           menos de 20 h, el del relevo) SIN los conservados.
        2. Solo si aun falta para llegar a 0: el minimo de conservados que
           lo cubre, por niveles (los del banquillo; si no llegan, los de
           la cartera que estan en el once del cierre o en el escrito; a
           menos de 20 h, los relevos conservados, tambien el de la cartera
           que es relevo). Con ellos dentro, lo de la primera pasada se
           vuelve a elegir para lo que quede: lo que sobre no se vende. Si
           se vende a uno del once del cierre, el once se rehace sin el
           (`sin_los_conservados_vendidos`) y lo que entra en el, relevos
           apartados incluidos, no se publica.

    A `HORAS_SIN_TIEMPO` (40 h) o mas no se vende a ningun conservado (ni
    se marca `para_el_0`): la caja en rojo puede ser de pujas especulativas
    que el propio cierre retira a menos de 40 h. El plan lo dice
    (`la_segunda_pasada`: lo que falta sin los conservados, a cuales se
    vende o se venderia y por que). Los conservados del banquillo se
    publican como siempre (publicar no es vender). Sin conservados
    (apagado), el cierre de siempre letra a letra.

    Revision de la V6 (un hallazgo bloqueante y cinco menores, arreglados
    antes de sacar a nadie de `proteger`):

        - A 40 h o mas la primera pasada tambien se vuelve a elegir
          contando con los conservados que se venderian a menos de 40 h, y
          el colchon cuenta lo que cobrarian como ya cubierto (y no elige a
          quien entraria en el once rehecho sin ellos). Antes, la primera
          vuelta en rojo (la ventana abre a 64 h) vendia todo lo que no es
          conservado, ultimo recurso de la cartera incluido (un titular del
          once escrito), y a menos de 40 h se vendia ademas al conservado:
          encadenar las vueltas vendia mas que decidir una sola a 30 h.
        - A 40 h o mas, el conservado de la cartera que se venderia se
          publica ya (`se_publican`; sin elegirlo ni aceptar su oferta), para
          que tenga los resets que quedan para recibir oferta.
        - EL RELEVO PRIMERO: a 20 h o mas, lo que cubriria a menos de 20 h
          el relevo que no es conservado no lo cubre un conservado; si lo
          cubre todo, no se vende a ninguno (`relevo_primero`).
        - Si ni con todos los conservados se llega a 0, el plan lo dice
          ("todos los que se pueden, y aun faltan").

    LO QUE NO CUBRE, CON RELEVOS (revision de la V6 juntada, 26/12/2026):
    entre 20 y 40 h, si aun falta, la segunda pasada vende "todos los que
    se pueden" del banquillo y de la cartera de conservar sin esperar al
    nivel de los relevos (que solo cuentan a menos de 20 h). Si uno de esos
    conservados es de la cartera y esta en el once, al rehacer el once
    entra un relevo como titular, y a menos de 20 h ya no se puede vender:
    encadenando las vueltas de 64 h a 1 h se puede acabar en rojo donde la
    decision directa a 1 h llega a 0 (caso 712 de la revision: -1.728.682
    frente a 0). Sin relevos no pasa: nunca vende mas que la decision
    directa ni acaba en rojo pudiendo vender. Hoy `relevos` llega vacio a
    `decidir` (sale de `la_mejora_del_once.el_relevo`, que pide la mejora
    del once y su relevo encendidos, y ninguno lo esta). CONDICION: no
    encender la mejora del once (con su relevo) junto con conservar se
    respeta hasta arreglarlo. Arreglo posible: entre 20 y 40 h, con
    relevos por vender, vender solo los conservados que elegiria el
    conjunto minimo de menos de 20 h (banquillo + cartera + relevos) y no
    vender al conservado de la cartera que esta en el once si eso vuelve
    titular a un relevo vendible; con su prueba (el caso 712 encadenado
    tiene que acabar con caja >= 0).

QUE NO HACE

    No compra, no sube pujas, no pone el once (SAVE_LINEUP es del
    orquestador) y no vende a nadie del once: si el banquillo no llega,
    lo dice (FALTA) y lo arregla la mejora o el dueño. Sin once escrito
    en el panel, el que esta en duda (o sin estado) tampoco se vende.

    El adoptado de la ronda o los chollos (en su once) sale de sus
    libros, pero SIGUE PUBLICADO: Biwenger no tiene «quitar de la venta»
    en el cliente de escritura. La ronda y los chollos ya no lo venden;
    los vendedores del orquestador que no leen `el_cierre.json`, si
    podrian aceptar su oferta (el mismo hueco que la adopcion de la
    mejora del once). Con la caja proyectada en rojo, o fuera del once
    escrito, no se adopta a nadie (2).

    No cuenta como entrada el premio de la jornada ni lo que daran las
    ventas de la orden o de la mejora: al empezar la ronda solo vale
    lo cobrado.

    Lo escrito antes en la vuelta lo ve casi todo: las escrituras del
    orquestador y del competitivo refrescan la foto
    (`autopilot.refresh_snapshot`), las de compra y salida de v10 se
    verifican con otra foto antes de la orden, el carril, los chollos y
    la ronda, y las `hechas` de la orden, la ronda y los chollos, las
    pujas del carril, las retiradas y lo que publico el escaparate
    estan en el estado de v10. Lo que la mejora del once pujo, cobro y
    publico en esta vuelta sale de SU fichero de la vuelta
    (`VUELTA_MEJORA`: {run_id, generated_at, hechas}, 13/10/2026) y
    cuenta como las `hechas` de v10, solo si es de ESTA vuelta (el
    mismo `GITHUB_RUN_ID`; si falta alguno de los dos, escrito a
    `VUELTA_VIEJA_MINUTOS` o menos de ahora). El libro de la mejora ya
    no da pujas: una puja perdida en el reset no cuenta nunca. Lo que
    puede faltar lo trae la foto de la vuelta siguiente: una puja de la
    subasta del reset sin foto de verificacion detras.

    Corre DESPUES del panel (necesita la titularidad y el once
    escrito), como paso propio del workflow y DESPUES de la mejora del
    once (lo que pujo y cobro sale de su fichero de la vuelta, y su
    libro ya esta limpio de pujas perdidas):
    `python -m src.actions.el_cierre_de_la_jornada`. Nace APAGADO:
    `BORDALAS_EL_CIERRE_DE_LA_JORNADA`. Nunca lanza.
"""

from __future__ import annotations

import json
import os

from datetime import datetime, timezone
from pathlib import Path


ENV = "BORDALAS_EL_CIERRE_DE_LA_JORNADA"
RAIZ = Path(__file__).parents[2]
PLAN = RAIZ / "data" / "trading" / "el_cierre.json"

# Lo que hizo la mejora del once en ESTA vuelta (13/10/2026): lo escribe
# ella al acabar, encendida, siempre (= `la_mejora_del_once.VUELTA_MEJORA`):
# {"run_id": GITHUB_RUN_ID, "generated_at": ISO UTC, "hechas": [...]}.
VUELTA_MEJORA = RAIZ / "data" / "trading" / "la_mejora_vuelta.json"

# Sin run_id que casar, la vuelta de la mejora vale si se escribio a
# 45 min o menos de ahora (= `la_mejora_del_once.VUELTA_VIEJA_MINUTOS`).
VUELTA_VIEJA_MINUTOS = 45

# Desde cuando se cierra: 64 h, las mismas que `HORAS_CON_DEUDA` de la
# mejora del once. Para un partido del viernes a las 21:00 es el martes
# a las 05:00: la primera vuelta que escribe es la de las 07:15 del
# martes, y lo publicado entonces recibe oferta en los resets del
# miercoles, jueves y viernes (tres oportunidades de cobrar).
HORAS_CIERRE = 64

# A menos de 40 h toda puja viva se resuelve en el ultimo reset antes
# del partido (las 40 h de `la_orden_del_gestor.HORAS_SIN_FICHAR`): lo
# que se gane ahi no recibe oferta hasta despues del partido.
HORAS_SIN_TIEMPO = 40

# A menos de 20 h, en rojo, se acepta la oferta que haya (las de la
# ronda y la mejora: `HORAS_SOLVENCIA`). Las 07:15 del viernes de un
# partido a las 21:00 caen a 13,75 h.
HORAS_SOLVENCIA = 20

VENTA = 0.95                    # lo que se espera de la oferta del Computer
SUELO = 0.90                    # lo minimo que se acepta antes de las 20 h

# EL CIERRE DEJA EL COLCHON (12/12/2026, nace APAGADO). La regla de la
# casa: al primer partido de la ronda, la caja (saldo - pujas vivas) en
# >= 1.000.000, no en >= 0. Con el interruptor, `correr` le pasa a
# `decidir` este objetivo; quitado, 0 y la llamada de siempre.
ENV_COLCHON = "BORDALAS_EL_CIERRE_DEJA_EL_COLCHON"
COLCHON_DEL_CIERRE = 1_000_000

HORIZONTE_DE_QUEDARSE = 3       # rondas PRINCIPALES que pesan para quedarse a alguien
SANOS = frozenset({"ok", "warned"})
INTOCABLES = frozenset({"yamal", "lamine yamal"})   # = la_orden_del_gestor.INTOCABLES

# Un titular del once escrito solo se puede vender si esta fuera seguro.
# 'doubt' no lo esta: puede jugar, y venderlo deja el once en 10.
FUERA_SEGURO = frozenset({"injured", "sanctioned"})

# Hasta 15 candidatos se busca el reparto exacto (2^15 = 32.768
# combinaciones, nada); con mas, el voraz.
EXACTO_HASTA = 15

# Las rondas que se piden al calendario para sacar de ellas las 3
# principales: entre medias puede haber adelantados y aplazados.
RONDAS_A_MIRAR = 12

# Copia de `lineup_engine.FORMATIONS` por si no se puede importar.
_FORMACIONES = {
    "3-4-3": {1: 1, 2: 3, 3: 4, 4: 3},
    "3-5-2": {1: 1, 2: 3, 3: 5, 4: 2},
    "4-3-3": {1: 1, 2: 4, 3: 3, 4: 3},
    "4-4-2": {1: 1, 2: 4, 3: 4, 4: 2},
    "4-5-1": {1: 1, 2: 4, 3: 5, 4: 1},
    "5-3-2": {1: 1, 2: 5, 3: 3, 4: 2},
    "5-4-1": {1: 1, 2: 5, 3: 4, 4: 1},
}


def activa() -> bool:
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {"1", "true", "si", "yes"}
    except Exception:                               # noqa: BLE001
        return False


def el_colchon_activo() -> bool:
    """`BORDALAS_EL_CIERRE_DEJA_EL_COLCHON`, leido al llamarse, como
    `activa`. Nunca lanza."""
    try:
        return str(os.environ.get(ENV_COLCHON, "")).strip().lower() in {"1", "true", "si", "yes"}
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
        if isinstance(x, dict):
            x = list(x.values())
        return [f for f in (x or []) if isinstance(f, dict)]
    except Exception:                               # noqa: BLE001
        return []


def _ids(x) -> set:
    try:
        return {i for i in (_int(v) for v in (x or [])) if i is not None}
    except Exception:                               # noqa: BLE001
        return set()


def _nombre(ficha) -> str:
    try:
        return str(_dict(ficha).get("name") or "").strip().lower()
    except Exception:                               # noqa: BLE001
        return ""


def _importe(puja) -> int:
    """El importe de una puja: `{"amount"}` o el numero suelto."""
    if isinstance(puja, dict):
        return _int(puja.get("amount"), 0) or 0
    return _int(puja, 0) or 0


def _formaciones() -> dict:
    try:
        from src.analysis.lineup_engine import FORMATIONS

        if isinstance(FORMATIONS, dict) and FORMATIONS:
            return FORMATIONS
    except Exception:                               # noqa: BLE001
        pass
    return _FORMACIONES


# ============================================================
# 1. CUANDO
# ============================================================

def _la_fase() -> dict:
    """LA FASE DE LA J23 (12/12/2026): lo que se le pasa a `contexto`
    (`la_fase_de_la_jornada.argumentos`). Vacio apagada o si no se puede
    saber. Nunca lanza."""
    try:
        from src.analysis.la_fase_de_la_jornada import argumentos

        return dict(argumentos())
    except Exception:                               # noqa: BLE001
        return {}


def la_ventana(ahora, calendario=None) -> dict:
    """
    `{"horas", "en_curso", "puede_escribir"}` para `ahora`: horas al
    inicio de la proxima ronda (`la_proxima_jornada`), si hay una
    jugandose y si la zona de silencio deja escribir. `calendario` es un
    dict ya leido o una ruta (por defecto el de los chollos). Sin
    saberlo: horas None, en curso True, sin escribir. Nunca lanza.
    """

    ventana = {"horas": None, "en_curso": True, "puede_escribir": False}
    try:
        from src.actions.los_chollos import CALENDARIO, _puede_escribir
        from src.analysis.la_proxima_jornada import (
            horas_al_proximo_cierre, jornada_en_curso,
        )

        ruta = CALENDARIO if calendario is None else calendario
        horas = horas_al_proximo_cierre(ahora, ruta)
        ventana["horas"] = None if horas is None or isinstance(horas, bool) else float(horas)
        ventana["en_curso"] = bool(jornada_en_curso(ahora, ruta))
        ventana["puede_escribir"] = bool(_puede_escribir(ahora))
    except Exception:                               # noqa: BLE001
        pass
    return ventana


def por_que_no(horas, en_curso, puede_escribir):
    """None si el cierre toca en esta vuelta. Si no, el motivo. Sin
    horas es SIN_CALENDARIO aunque `en_curso` diga True (`la_ventana`
    y `jornada_en_curso` lo dicen por precaucion cuando no hay rondas)."""
    try:
        if not puede_escribir:
            return "ZONA_DE_SILENCIO"
        horas = _num(horas)
        if horas is None:
            return "SIN_CALENDARIO"
        if en_curso:
            return "JORNADA_EN_CURSO"
        if horas > HORAS_CIERRE or horas <= 0:
            return "FUERA_DE_LA_VENTANA"
        return None
    except Exception:                               # noqa: BLE001
        return "SIN_CALENDARIO"


# ============================================================
# 2. EL ONCE
# ============================================================

def el_mejor_once(jugadores, intocables=INTOCABLES) -> dict:
    """
    El mejor once de `jugadores` ([{id, name, position, xp}], ya solo
    los que pueden jugar). Por formacion, los de mas xP de cada puesto;
    gana la que llena mas huecos y, a igual, la que suma mas xP (y a
    igual, la primera de la lista). Los intocables entran primero en su
    puesto. Pura; con basura, el once vacio.
    """

    vacio = {"formacion": None, "ids": [], "puntos": 0.0, "lleno": 0}
    try:
        intocables = {str(n).strip().lower() for n in (intocables or ())}
        por_puesto: dict = {}
        for j in _lista(jugadores):
            pid = _int(j.get("id"))
            puesto = _int(j.get("position"))
            if pid is None or puesto not in (1, 2, 3, 4):
                continue
            xp = _num(j.get("xp"), 0.0) or 0.0
            forzado = _nombre(j) in intocables
            por_puesto.setdefault(puesto, []).append((not forzado, -xp, pid, xp))
        for lista in por_puesto.values():
            lista.sort()

        mejor, clave_mejor = vacio, None
        for indice, (nombre, huecos) in enumerate(_formaciones().items()):
            ids, puntos, lleno = [], 0.0, 0
            for puesto, n in huecos.items():
                for _, _, pid, xp in por_puesto.get(_int(puesto), [])[:max(_int(n, 0) or 0, 0)]:
                    ids.append(pid)
                    puntos += xp
                    lleno += 1
            clave = (lleno, round(puntos, 9), -indice)
            if clave_mejor is None or clave > clave_mejor:
                clave_mejor = clave
                mejor = {"formacion": nombre, "ids": ids, "puntos": round(puntos, 3),
                         "lleno": lleno}
        return mejor
    except Exception:                               # noqa: BLE001
        return vacio


# ============================================================
# 3. LA CAJA
# ============================================================

def la_caja(saldo, pujas=None, vendidos=None) -> int:
    """
    La caja al empezar la ronda: saldo - todas nuestras pujas vivas a su
    importe entero + lo cobrado en esta vuelta. `pujas` es
    `{player_id: {"amount"}}` (o el importe suelto), ya con lo pujado y
    lo retirado en esta vuelta; `vendidos`, `{player_id: importe}`.
    """
    try:
        caja = _int(saldo, 0) or 0
        caja -= sum(_importe(p) for p in _dict(pujas).values())
        caja += sum(_int(v, 0) or 0 for v in _dict(vendidos).values())
        return caja
    except Exception:                               # noqa: BLE001
        return _int(saldo, 0) or 0


# ============================================================
# 4. A QUIEN SE VENDE
# ============================================================

def _el_minimo_exacto(vendibles, deficit) -> list:
    """
    De `vendibles` (ya limpios y ordenados), el subconjunto que cubre
    `deficit` perdiendo menos puntos de quedarse; a igual perdida, el
    que menos se pasa del deficit; luego el de menos jugadores. Mira
    las 2^n combinaciones (n <= `EXACTO_HASTA`), cada una sumando a la
    de antes un solo jugador. [] si ninguna cubre.
    """
    n = len(vendibles)
    cobros = [c["cobro"] for c in vendibles]
    perdidas = [c["quedarse"] for c in vendibles]
    sumas, pierde = [0] * (1 << n), [0.0] * (1 << n)
    mejor, clave_mejor = 0, None
    for mascara in range(1, 1 << n):
        bajo = mascara & -mascara
        i = bajo.bit_length() - 1
        antes = mascara ^ bajo
        sumas[mascara] = sumas[antes] + cobros[i]
        pierde[mascara] = pierde[antes] + perdidas[i]
        if sumas[mascara] < deficit:
            continue
        clave = (round(pierde[mascara], 9), sumas[mascara] - deficit,
                 bin(mascara).count("1"), mascara)
        if clave_mejor is None or clave < clave_mejor:
            mejor, clave_mejor = mascara, clave
    return [c for i, c in enumerate(vendibles) if mejor >> i & 1]


def a_quien_vender(candidatos, deficit) -> tuple:
    """
    `(elegidos, falta)`. De `candidatos` ([{id, cobro, quedarse}]: lo que
    se espera cobrar y los puntos que se pierden), los que cubren
    `deficit` perdiendo menos puntos.

    Con hasta `EXACTO_HASTA` candidatos, el minimo EXACTO: de todas las
    combinaciones que cubren, la que menos puntos pierde y, a igual, la
    que menos se pasa del deficit. Con mas, el voraz: primero el que
    menos puntos pierde por euro (a igual, el que menos pierde y el que
    mas cobra), hasta cubrir; luego se quita, del que mas pierde al que
    menos, a quien no haga falta; y si un solo jugador cubre perdiendo
    menos que todo eso, solo el. Si ni todos cubren, todos y `falta` =
    lo que queda. Pura; con basura, ([], deficit).
    """

    try:
        deficit = _int(deficit, 0) or 0
        if deficit <= 0:
            return [], 0
        vendibles = []
        for c in _lista(candidatos):
            cobro = _int(c.get("cobro"), 0) or 0
            if _int(c.get("id")) is None or cobro <= 0:
                continue
            quedarse = max(_num(c.get("quedarse"), 0.0) or 0.0, 0.0)
            vendibles.append({**c, "id": _int(c.get("id")), "cobro": cobro,
                              "quedarse": quedarse})
        vendibles.sort(key=lambda c: (c["quedarse"] / c["cobro"], c["quedarse"],
                                      -c["cobro"], c["id"]))

        total = sum(c["cobro"] for c in vendibles)
        if total < deficit:
            return vendibles, deficit - total
        if len(vendibles) <= EXACTO_HASTA:
            return _el_minimo_exacto(vendibles, deficit), 0

        elegidos, suma = [], 0
        for c in vendibles:
            if suma >= deficit:
                break
            elegidos.append(c)
            suma += c["cobro"]
        if suma < deficit:
            return elegidos, deficit - suma

        for c in sorted(elegidos, key=lambda c: (-c["quedarse"], c["cobro"], c["id"])):
            if suma - c["cobro"] >= deficit:
                elegidos.remove(c)
                suma -= c["cobro"]

        # El voraz por euro falla con un deficit pequeño: con 200.000 €
        # que cubrir se lleva al de menos puntos POR EURO (4 M, 1,85
        # puntos) aunque uno de 500.000 € y 0,92 puntos baste solo. Si
        # un solo jugador cubre perdiendo menos, ese.
        solos = [c for c in vendibles if c["cobro"] >= deficit]
        if solos:
            solo = min(solos, key=lambda c: (c["quedarse"], c["cobro"], c["id"]))
            if solo["quedarse"] < sum(c["quedarse"] for c in elegidos):
                return [solo], 0
        return elegidos, 0
    except Exception:                               # noqa: BLE001
        return [], _int(deficit, 0) or 0


def _la_segunda_pasada(*, falta, horas, banquillo=(), de_la_cartera=(), relevos=(),
                       relevos_libres=(), en_el_once=frozenset()) -> dict:
    """
    CONSERVAR SE RESPETA, LA SEGUNDA PASADA (V6). Para `decidir`, solo con
    conservados y si tras la primera pasada (la de siempre, sin ellos) aun
    `falta` para llegar a 0. Pura.

    El minimo de conservados que cubre `falta` (`a_quien_vender`), por
    niveles, como la primera pasada: primero los del `banquillo`; si no
    llegan, tambien los `de_la_cartera` (los de la ronda que la regla de la
    cartera no saco del once por ser conservados: en el once del cierre o en
    el escrito); y si aun no llegan, a menos de `HORAS_SOLVENCIA`, los
    `relevos` conservados (tambien el de la cartera que es relevo). Cada
    nivel, solo si el de antes no basta.

    EL RELEVO PRIMERO (revision de la V6). A `HORAS_SOLVENCIA` o mas, los
    `relevos_libres` (los relevos apartados que no son conservados) aun no
    se pueden vender, pero a menos de 20 h son el ultimo recurso de la
    primera pasada: lo que ellos cubran no lo cubre un conservado. Si lo
    cubren todo, no se vende a ninguno y el plan lo dice. Si solo cubren una
    parte y para el resto haria falta uno `en_el_once` (el once del cierre),
    no se cuenta con ellos: venderlo rehace el once y el relevo puede entrar.

    A `HORAS_SIN_TIEMPO` (40 h) o mas no se vende a ninguno (`vende`
    False): la caja en rojo puede ser de pujas especulativas que el propio
    cierre retira a menos de 40 h, y `para_el_0` es solo para cuando de
    verdad hace falta. El plan dice a quien se venderia (`por_elegir`: con
    ellos `decidir` vuelve a elegir la primera pasada, para no vender ya lo
    que entonces sobraria) y los de la cartera de entre ellos se publican ya
    (`por_publicar`: publicar no es vender, y asi tienen los resets que
    quedan para recibir oferta).

        {"vende", "elegidos", "por_elegir", "puestos", "por_publicar",
         "falta", "plan"}

    `elegidos`, los conservados a vender (vacio si no `vende`);
    `por_elegir`, los que se venden o se venderian; `puestos`, los de la
    cartera y los relevos que pasan a candidatos (solo si `vende`);
    `falta`, lo que queda para 0 tras el relevo y los conservados. Nunca
    lanza: si algo falla, no se vende a ninguno.
    """
    try:
        falta = max(_int(falta, 0) or 0, 0)
        horas = _num(horas)
        a_tiempo = horas is not None and horas < HORAS_SIN_TIEMPO
        con_relevo = horas is not None and horas < HORAS_SOLVENCIA
        libres = [] if con_relevo else [c for c in _lista(relevos_libres)
                                         if isinstance(c, dict) and _int(c.get("id")) is not None]
        del_relevo = sum(max(_int(c.get("cobro"), 0) or 0, 0) for c in libres)
        para_ellos = max(falta - del_relevo, 0)
        de_la_cartera = _lista(de_la_cartera)
        niveles = [("banquillo", _lista(banquillo)), ("cartera", de_la_cartera)]
        if con_relevo:
            niveles.append(("relevos", _lista(relevos)))

        def _por_niveles(cubrir):
            pool, usados, elegidos, queda = [], [], [], cubrir
            for nombre, nivel in niveles:
                if not nivel or queda <= 0:
                    continue
                pool = pool + nivel
                usados.append(nombre)
                elegidos, queda = a_quien_vender(pool, cubrir)
            return elegidos, queda, usados

        elegidos, queda, usados = _por_niveles(para_ellos)
        del_once = _ids(en_el_once) if not isinstance(en_el_once, (str, dict)) else set()
        if del_relevo and para_ellos and any(c["id"] in del_once for c in elegidos):
            libres, del_relevo, para_ellos = [], 0, falta
            elegidos, queda, usados = _por_niveles(para_ellos)
        vende = a_tiempo and bool(elegidos)
        ids = sorted(c["id"] for c in elegidos)
        ids_relevo = sorted(_ids(c.get("id") for c in libres))
        de_la_cartera_ids = _ids(c.get("id") for c in de_la_cartera)
        por_publicar = [] if vende else [c for c in elegidos if c["id"] in de_la_cartera_ids]
        cabeza = f"sin los de conservar faltan {falta} para llegar a 0"
        if del_relevo and not para_ellos:
            motivo = (f"{cabeza} y lo cubre el relevo {ids_relevo}, que se vende a menos de "
                      f"{HORAS_SOLVENCIA} h: no se vende a ningun conservado")
        elif vende and queda > 0:
            motivo = (f"{cabeza}: se vende a los conservados {ids}, todos los que se "
                      f"pueden, y aun faltan {queda}")
        elif vende:
            motivo = f"{cabeza}: se vende a los conservados {ids}, el minimo que lo cubre"
        elif not elegidos:
            motivo = f"{cabeza} y no hay conservado que se pueda vender"
        else:
            motivo = (f"{cabeza}, pero a {HORAS_SIN_TIEMPO} h o mas no se vende a ningun "
                      "conservado (las pujas especulativas las retira el cierre a menos de "
                      f"{HORAS_SIN_TIEMPO} h): si entonces aun falta, {ids}"
                      + (f", y aun faltarian {queda}" if queda > 0 else "")
                      + ("; lo de la primera pasada que entonces sobraria no se vende ya"))
            if por_publicar:
                motivo += (f"; se publican ya {sorted(c['id'] for c in por_publicar)} "
                           "(publicar no es vender)")
        if del_relevo and para_ellos:
            motivo += (f" (el relevo {ids_relevo} cubre {min(del_relevo, falta)} a menos de "
                       f"{HORAS_SOLVENCIA} h)")
        relevos_luego = [] if con_relevo else sorted(_ids(c.get("id") for c in _lista(relevos)))
        if relevos_luego and queda > 0:
            motivo += (f"; a menos de {HORAS_SOLVENCIA} h, tambien los relevos conservados "
                       f"{relevos_luego}")
        puestos = []
        if vende:
            extra = {"cartera", "relevos"} & set(usados)
            puestos = [c for nombre, nivel in niveles if nombre in extra for c in nivel]
        plan = {
            "falta_sin_conservados": falta,
            "conservados": ids,
            "niveles": usados,
            "falta_con_conservados": queda,
            "se_venden": vende,
            "motivo": motivo,
        }
        if del_relevo:
            plan["relevo_primero"] = ids_relevo
            plan["lo_cubre_el_relevo"] = min(del_relevo, falta)
        if por_publicar:
            plan["se_publican"] = sorted(c["id"] for c in por_publicar)
        return {
            "vende": vende,
            "elegidos": list(elegidos) if vende else [],
            "por_elegir": list(elegidos),
            "puestos": puestos,
            "por_publicar": por_publicar,
            "falta": queda,
            "plan": plan,
        }
    except Exception as error:                      # noqa: BLE001
        return {"vende": False, "elegidos": [], "por_elegir": [], "puestos": [],
                "por_publicar": [], "falta": _int(falta, 0) or 0,
                "plan": {"motivo": f"ERROR: {type(error).__name__}: {error}",
                         "se_venden": False}}


# ============================================================
# 5. LA DECISION (pura)
# ============================================================

def _xp(ctx, ficha, n) -> float:
    """xP de las `n` proximas rondas; 0 si no se sabe (sin tasa o sin
    titularidad: no suma al once ni pesa para quedarse)."""
    try:
        from src.analysis.el_calendario_de_puntos import xp_jugador

        xp = xp_jugador(ctx, ficha, ficha.get("starter_probability"), n)
        return float(xp) if xp is not None else 0.0
    except Exception:                               # noqa: BLE001
        return 0.0


def _la_ronda(r) -> dict | None:
    if not isinstance(r, dict):
        return None
    return {"label": r.get("label"), "start": r.get("start"),
            "principal": bool(r.get("principal"))}


def decidir(
    *, plantilla, ctx, horas, en_curso=False, puede_escribir=True, saldo,
    pujas=None, vendidos=None, ofertas=None, en_venta=frozenset(),
    especulativas=frozenset(), intocables=INTOCABLES, protegidos=frozenset(),
    no_vender=frozenset(), se_van=frozenset(), once_escrito=frozenset(),
    no_retirar=frozenset(), inventario=frozenset(), cartera=False,
    relevos=frozenset(), sin_cobrar=0, objetivo=0, conservados=frozenset(),
) -> dict:
    """
    Que hace el cierre en esta vuelta. Pura: ni red, ni disco, ni reloj.

        plantilla      [{id, name, position, team_id, points, played,
                         price, status, starter_probability}] TODA la
                       plantilla (sin lo vendido en esta vuelta)
        ctx            `el_calendario_de_puntos.contexto` (rondas, duros,
                       tramos, ids). Sus rondas, de CUALQUIER clase: la
                       primera es el plazo de la caja; el once y el xP
                       salen solo de las principales
        horas          horas al inicio de la proxima ronda (cualquiera)
        saldo          el saldo de la foto de la vuelta
        pujas          {player_id: {"offer_id", "amount"}} nuestras pujas
                       vivas, ya con lo pujado y retirado en esta vuelta
                       (lo de esta vuelta, con offer_id None)
        vendidos       {player_id: importe} cobrado en esta vuelta
        ofertas        {player_id: {"offer_id", "amount"}} del Computer
        en_venta       publicados (la foto, esta vuelta y el escaparate)
        especulativas  los de los libros de la ronda y los chollos
        protegidos     `proteger` y `fichar` de la orden: ni se publican
                       ni se les retira la puja
        no_vender      los que vende la orden (`vender_si_ficha`) o la
                       mejora: suyos, no se tocan (en modo seguro,
                       `correr` lo pasa vacio: esas ventas las frena el
                       escritor y la caja la cuadra el cierre)
        se_van         los de `no_vender` cuyo relevo ya esta dentro, y
                       los que salen de una pareja ganada de la rotacion:
                       tampoco juegan
        once_escrito   los titulares del once que hay escrito
                       (`status.lineup.players`): no se venden ni se
                       publican salvo que esten fuera seguro
        no_retirar     pujas que no son del cierre (los `fichar` de la
                       orden, las del libro de la mejora)
        inventario     lo de la ronda y los chollos que es nuestro: si
                       entra en el once, se adopta (`adoptar`) solo con
                       la caja proyectada en >= 0 y si esta tambien en
                       `once_escrito`; si no, `no_adoptados` y por que
        cartera        LA CARTERA de la ronda (16/10/2026): la ronda ya no
                       vende antes de la jornada lo que sube; en rojo, lo
                       del `inventario` no entra en el once y se puede
                       vender como cualquier suplente
        relevos        EL RELEVO NO SE VENDE (01/11/2026): los que entran
                       por un cambio vivo de la mejora del once. Se
                       publican como cualquier suplente pero no se eligen
                       para cobrar; solo a menos de `HORAS_SOLVENCIA` y si
                       aun falta tras todos los demas (y el ultimo recurso
                       de la cartera) pasan a candidatos
                       (`ultimo_recurso_relevo`). Vacio (apagado), lo de
                       siempre: ni una clave nueva en la salida
        sin_cobrar     LA CAJA VE LA ORDEN (09/12/2026): lo que ya se resto
                       de las pujas de la orden por ventas suyas aun sin
                       cobrar. Vale para no vender, no para adoptar: la
                       adopcion pide la caja en >= 0 SIN contarlo. 0
                       (apagado), lo de siempre
        objetivo       EL CIERRE DEJA EL COLCHON (12/12/2026): la caja a la
                       que se apunta al empezar la ronda del plazo
                       (`COLCHON_DEL_CIERRE` con el interruptor). Manda
                       donde hoy manda el 0: retirar pujas, el deficit, la
                       adopcion y el motivo (BAJO_EL_COLCHON entre 0 y el
                       objetivo). Lo elegido para llegar a 0 es lo de
                       siempre (`vender_hasta_0`) y el colchon lo amplia,
                       nunca lo cambia; a cualquier precio, solo eso. Con
                       0, lo de siempre letra a letra: ni la clave
                       `objetivo` ni `vender_hasta_0` en la salida
        conservados    CONSERVAR SE RESPETA (23/12/2026,
                       `src/analysis/conservar_se_respeta.py`): los de
                       `conservar` de la orden con su interruptor (vacio
                       apagado). Solo para llegar a 0 (`para_el_0`), nunca
                       para el colchon, y la regla de la cartera no los saca
                       del once. LAS DOS PASADAS (V6): primero la de siempre
                       sin ellos; solo si aun falta para 0, el minimo de
                       conservados que lo cubre (banquillo; si no llega, los
                       de la cartera del once del cierre o del escrito; a
                       menos de 20 h, los relevos), y lo de la primera pasada
                       se vuelve a elegir para lo que quede. A 40 h o mas,
                       ninguno (`la_segunda_pasada` dice a cuales se
                       venderia), pero la primera pasada y el colchon ya
                       cuentan con ellos y los de la cartera se publican. Lo
                       que cubre el relevo que no es conservado a menos de
                       20 h no lo cubre un conservado. Su venta lleva
                       `para_el_0` (el escritor
                       solo la deja pasar con eso). La adopcion no cambia.
                       Vacio, lo de siempre letra a letra: ni la clave
                       `para_el_0` ni `conservados_solo_para_el_0` ni
                       `la_segunda_pasada` en la salida
    """

    salida = {
        "activo": False, "motivo": None, "horas": None, "ronda": None, "plazo": None,
        "once": {"formacion": None, "ids": [], "puntos": 0.0, "lleno": 0, "jugadores": []},
        "caja": None, "caja_tras_cancelar": None, "deficit": 0, "cancelar": [],
        "vender": [], "falta": 0, "candidatos": [], "acciones": [], "adoptar": [],
        "no_adoptados": [], "caja_proyectada": None, "titulares_que_no_se_venden": [],
    }
    try:
        # EL CIERRE DEJA EL COLCHON: 0 (o basura, o negativo), lo de siempre.
        objetivo = max(_int(objetivo, 0) or 0, 0)
        if objetivo:
            salida["objetivo"] = objetivo
        salida["horas"] = _num(horas)
        motivo = por_que_no(horas, en_curso, puede_escribir)
        if motivo:
            salida["motivo"] = motivo
            return salida
        horas = _num(horas)
        saldo = _int(saldo)
        if saldo is None:
            salida["motivo"] = "SIN_SALDO"
            return salida

        # Las rondas: la primera, de la clase que sea, es el plazo de la
        # caja. El once es el de la primera PRINCIPAL y el xP (de la ronda
        # y el de quedarse) sale solo de las principales: un aplazado se
        # puntua con el once de cuando empezo su jornada.
        ctx = _dict(ctx)
        rondas = [r for r in (ctx.get("rondas") or []) if isinstance(r, dict)]
        principales = [r for r in rondas if r.get("principal")]
        ctx = {**ctx, "rondas": principales}
        salida["plazo"] = _la_ronda(rondas[0]) if rondas else None
        salida["ronda"] = _la_ronda(principales[0]) if principales else None

        # Yamal, por su nombre, nunca se publica ni se vende, este como
        # este la orden (apagada, caducada o con `yamal_por_lesion`).
        intocables = {str(n).strip().lower() for n in (intocables or ())}
        nunca = intocables | set(INTOCABLES)
        protegidos, no_vender, se_van = _ids(protegidos), _ids(no_vender), _ids(se_van)
        once_escrito, inventario = _ids(once_escrito), _ids(inventario)
        # CONSERVAR SE RESPETA: lo de la cartera que se puede sacar del once
        # o vender como ultimo recurso, sin los conservados. Vacio, el
        # inventario de siempre.
        conservados = _ids(conservados)
        de_la_cartera = inventario - conservados
        if conservados:
            salida["conservados_solo_para_el_0"] = sorted(conservados)
        especulativas = _ids(especulativas) - protegidos - _ids(no_retirar)
        relevos = _ids(relevos)
        vendidos = {_int(k): v for k, v in _dict(vendidos).items() if _int(k) is not None}
        ofertas = {_int(k): v for k, v in _dict(ofertas).items()
                   if _int(k) is not None and isinstance(v, dict)}
        en_venta = _ids(en_venta)
        pujas = {_int(k): v for k, v in _dict(pujas).items() if _int(k) is not None}

        # La plantilla, una ficha por jugador, sin lo ya vendido.
        fichas, vistos = [], set()
        for f in _lista(plantilla):
            pid = _int(f.get("id"))
            if pid is None or pid in vistos or pid in vendidos:
                continue
            vistos.add(pid)
            fichas.append({**f, "id": pid,
                           "xp": _xp(ctx, f, 1),
                           "quedarse": _xp(ctx, f, HORIZONTE_DE_QUEDARSE),
                           "valor": _int(f.get("price"), 0) or 0})

        # 2. EL ONCE de la ronda principal.
        pueden = [f for f in fichas
                  if str(f.get("status") or "").strip().lower() in SANOS
                  and f["id"] not in se_van]
        once = el_mejor_once(pueden, intocables)
        xi = set(once["ids"])
        por_id = {f["id"]: f for f in fichas}
        salida["once"] = {**once, "jugadores": [
            {"id": pid, "name": por_id[pid].get("name"),
             "position": por_id[pid].get("position"), "xp": round(por_id[pid]["xp"], 3)}
            for pid in once["ids"] if pid in por_id
        ]}

        # 3. LA CAJA.
        caja = la_caja(saldo, pujas, vendidos)
        salida["caja"] = caja

        # 4. La palanca barata: retirar lo especulativo que ya no da tiempo.
        # EL CIERRE DEJA EL COLCHON: hasta el objetivo, no hasta 0.
        acciones, cancelar, caja_tras = [], [], caja
        if caja < objetivo and horas < HORAS_SIN_TIEMPO:
            vivas = sorted(
                ((_importe(p), pid, _int(_dict(p).get("offer_id")))
                 for pid, p in pujas.items() if pid in especulativas),
                key=lambda t: (-t[0], t[1]),
            )

            def _retirar(importe, pid, offer_id):
                nonlocal caja_tras
                cancelar.append(pid)
                # Con 0, la caja antes de esta siempre esta en rojo.
                donde = (f"en rojo a {horas:.1f} h" if caja_tras < 0 else
                         f"bajo el colchon de {objetivo} a {horas:.1f} h")
                caja_tras += importe
                acciones.append({
                    "accion": "CANCELAR_PUJA", "player_id": pid, "offer_id": offer_id,
                    "importe": importe, "cierre": True,
                    "motivo": (f"{donde}: se resolveria en el ultimo "
                               "reset, sin tiempo de revenderlo"),
                })

            # Hasta 0, la mayor primero (lo de siempre; con 0, todo el bucle).
            for importe, pid, offer_id in vivas:
                if caja_tras >= objetivo:
                    break
                if objetivo and caja_tras >= 0:
                    break
                if not offer_id or importe <= 0:
                    continue
                _retirar(importe, pid, offer_id)
            # EL CIERRE DEJA EL COLCHON (revision): ya en >= 0, lo que se
            # retira es solo por el colchon: la mas pequeña que sola llega al
            # objetivo; si ninguna llega sola, la mayor, y otra vez. No se
            # retira una puja de 3 M si basta la de 0,2 M.
            if objetivo:
                quedan = [t for t in vivas if t[1] not in cancelar and t[2] and t[0] > 0]
                while quedan and 0 <= caja_tras < objetivo:
                    llegan = [t for t in quedan if caja_tras + t[0] >= objetivo]
                    t = min(llegan, key=lambda t: (t[0], t[1])) if llegan else quedan[0]
                    quedan.remove(t)
                    _retirar(*t)
        salida["cancelar"] = cancelar
        salida["caja_tras_cancelar"] = caja_tras
        deficit = max(0, objetivo - caja_tras)
        salida["deficit"] = deficit

        # LA CARTERA (16/10/2026). Sin ella, el de la ronda que entra en el
        # once y no se adopta lo vende su libro antes de la jornada. Con
        # ella, la ronda lo aguanta mientras sube: en rojo, el once se hace
        # sin el inventario y el inventario pasa a candidato (si no, nadie
        # lo venderia y la jornada empezaria en rojo).
        if cartera and deficit > 0 and (xi & de_la_cartera):
            once = el_mejor_once([f for f in pueden if f["id"] not in de_la_cartera],
                                 intocables)
            xi = set(once["ids"])
            salida["once"] = {**once, "sin_la_cartera": True, "jugadores": [
                {"id": pid, "name": por_id[pid].get("name"),
                 "position": por_id[pid].get("position"),
                 "xp": round(por_id[pid]["xp"], 3)}
                for pid in once["ids"] if pid in por_id
            ]}

        # Los candidatos: fuera del once, ni Yamal, ni protegidos, ni lo
        # que vende otro, ni un titular del once escrito que pueda jugar.
        # EL RELEVO NO SE VENDE (01/11/2026): el que entra por un cambio
        # vivo de la mejora, aparte (se publica, no se elige).
        candidatos, titulares, aparte = [], [], []
        for f in fichas:
            pid = f["id"]
            if (pid in xi or _nombre(f) in nunca or pid in protegidos
                    or pid in no_vender):
                continue
            estado = str(f.get("status") or "").strip().lower()
            if pid in once_escrito and estado not in FUERA_SEGURO:
                titulares.append(pid)
                continue
            # Sin once escrito en el panel no se sabe quien es titular: el
            # que esta en duda (o sin estado) puede serlo, y no se vende.
            if not once_escrito and estado not in FUERA_SEGURO | {"ok", "warned"}:
                titulares.append(pid)
                continue
            if pid in relevos:
                aparte.append({"id": pid, "name": f.get("name"), "valor": f["valor"],
                               "cobro": int(f["valor"] * VENTA),
                               "quedarse": round(f["quedarse"], 3), "relevo": True})
                continue
            candidatos.append({"id": pid, "name": f.get("name"), "valor": f["valor"],
                               "cobro": int(f["valor"] * VENTA),
                               "quedarse": round(f["quedarse"], 3)})
        salida["titulares_que_no_se_venden"] = sorted(titulares)

        # CONSERVAR SE RESPETA, LAS DOS PASADAS (V6). La primera pasada es la
        # de siempre, ultimos recursos incluidos, sin los conservados: salen
        # de los candidatos y de los relevos apartados y esperan a la
        # segunda (`_la_segunda_pasada`, abajo). Sin conservados, nada de esto.
        de_conservar, de_conservar_aparte, antes_de_la_primera = [], [], None
        if conservados:
            de_conservar = [c for c in candidatos if c["id"] in conservados]
            candidatos = [c for c in candidatos if c["id"] not in conservados]
            de_conservar_aparte = [c for c in aparte if c["id"] in conservados]
            aparte = [c for c in aparte if c["id"] not in conservados]
            antes_de_la_primera = (list(candidatos), list(titulares), list(aparte))

        # EL CIERRE DEJA EL COLCHON (revision): primero, lo de siempre, para
        # llegar a 0 (`hasta_0`; con 0, el deficit de siempre y este bloque
        # letra a letra, ultimos recursos incluidos). Despues, el colchon
        # AÑADE a eso, nunca lo cambia: elegir para el deficit entero de una
        # vez podia dejar fuera la venta barata con oferta que llega a 0 y
        # elegir a otro sin oferta (la ronda empezaria en rojo).
        hasta_0 = max(0, -caja_tras)
        elegidos, falta = a_quien_vender(candidatos, hasta_0)

        # LA CARTERA, EL ULTIMO RECURSO (revision del 16/10/2026). Si aun
        # falta, lo de la cartera que el panel alineo (once escrito) pasa a
        # candidato: la ronda lo aguanta mientras sube y nadie mas lo vende.
        # Un hueco cuesta un jugador; empezar en rojo, el once entero.
        def _ultimo_recurso_de_la_cartera():
            nonlocal candidatos, titulares
            extra = []
            for pid in titulares:
                f = por_id.get(pid)
                if pid in de_la_cartera and f is not None:
                    extra.append({"id": pid, "name": f.get("name"), "valor": f["valor"],
                                  "cobro": int(f["valor"] * VENTA),
                                  "quedarse": round(f["quedarse"], 3)})
            if extra:
                ids = {c["id"] for c in extra}
                candidatos = candidatos + extra
                titulares = [t for t in titulares if t not in ids]
                salida["titulares_que_no_se_venden"] = sorted(titulares)
                salida["ultimo_recurso"] = sorted(set(salida.get("ultimo_recurso") or ())
                                                  | ids)
            return bool(extra)

        if cartera and falta > 0:
            if _ultimo_recurso_de_la_cartera():
                elegidos, falta = a_quien_vender(candidatos, hasta_0)

        # EL RELEVO, EL ULTIMO RECURSO (revision del 01/11/2026). Guardar al
        # que entra por un cambio de la mejora no puede dejar la ronda en
        # rojo: si a menos de `HORAS_SOLVENCIA` aun falta (el que sale sin
        # oferta, bajo su suelo, o la mejora parada), el relevo pasa a
        # candidato como cualquier suplente. Perder el cambio cuesta menos
        # que empezar la ronda en rojo (0 puntos el once entero). Con el
        # colchon, igual: solo para llegar a 0, nunca para el colchon.
        # (CONSERVAR SE RESPETA: los relevos apartados son tambien los
        # conservados; sin conservados, `de_conservar_aparte` esta vacio.)
        de_relevo = {c["id"] for c in aparte + de_conservar_aparte}
        if relevos:
            salida["relevos_aparte"] = sorted(c["id"] for c in aparte + de_conservar_aparte)
        if aparte and falta > 0 and horas < HORAS_SOLVENCIA:
            candidatos = candidatos + aparte
            salida["ultimo_recurso_relevo"] = sorted(c["id"] for c in aparte)
            aparte = []
            elegidos, falta = a_quien_vender(candidatos, hasta_0)

        # CONSERVAR SE RESPETA, LA SEGUNDA PASADA (V6). Un conservado solo
        # entra si, tras la primera, aun falta para llegar a 0; se elige el
        # minimo de conservados que cubre lo que falta (primero los del
        # banquillo; si no llegan, los de la cartera que estan en el once
        # del cierre o en el escrito; a menos de `HORAS_SOLVENCIA`, los
        # relevos) y, con ellos ya dentro, lo de la primera pasada se vuelve
        # a elegir para lo que quede (lo que sobre no se vende). A
        # `HORAS_SIN_TIEMPO` o mas no se elige a ningun conservado (ni lleva
        # `para_el_0`): las pujas especulativas que hoy dejan la caja en rojo
        # las retira el propio cierre a menos de 40 h. El plan dice a quien
        # venderia (`la_segunda_pasada`). Sin conservados, ni se mira.
        #     (Revision de la V6: a 40 h o mas la primera pasada tambien se
        #     vuelve a elegir contando con los conservados que se venderian
        #     a menos de 40 h, y el colchon los cuenta como ya cubiertos: si
        #     no, la primera vuelta en rojo, a 64 h, vendia todo lo que no es
        #     conservado, ultimo recurso de la cartera incluido, y a menos de
        #     40 h se vendia ademas al conservado. Lo que cubre el relevo que
        #     no es conservado a menos de 20 h no lo cubre un conservado.)
        aplazado, el_once_de_luego = 0, set()
        if conservados and falta > 0:
            # Los de la cartera que la regla de la cartera no saco del once
            # por ser conservados: en el once del cierre o en el escrito.
            # Nunca un protegido, Yamal ni lo que vende otro. El que ademas
            # es relevo va con los relevos: solo a menos de `HORAS_SOLVENCIA`.
            de_la_cartera_conservados = [
                {"id": pid, "name": por_id[pid].get("name"), "valor": por_id[pid]["valor"],
                 "cobro": int(por_id[pid]["valor"] * VENTA),
                 "quedarse": round(por_id[pid]["quedarse"], 3),
                 **({"relevo": True} if pid in relevos else {})}
                for pid in sorted((xi | set(titulares)) & inventario & conservados)
                if pid in por_id and pid not in protegidos and pid not in no_vender
                and _nombre(por_id[pid]) not in nunca
            ] if cartera else []
            segunda = _la_segunda_pasada(
                falta=falta, horas=horas, banquillo=de_conservar,
                de_la_cartera=[c for c in de_la_cartera_conservados if not c.get("relevo")],
                relevos=de_conservar_aparte + [c for c in de_la_cartera_conservados
                                               if c.get("relevo")],
                relevos_libres=aparte, en_el_once=xi)
            salida["la_segunda_pasada"] = segunda["plan"]
            por_elegir = list(segunda["por_elegir"])
            if por_elegir:
                # Lo de la primera pasada, otra vez, para lo que no cubren
                # los conservados (los que se venden ahora o, a 40 h o mas,
                # los que se venderian), con los mismos ultimos recursos y
                # solo si aun hacen falta: lo que sobre no se vende.
                candidatos, titulares, aparte = (list(x) for x in antes_de_la_primera)
                salida["titulares_que_no_se_venden"] = sorted(titulares)
                salida.pop("ultimo_recurso", None)
                salida.pop("ultimo_recurso_relevo", None)
                necesita = max(0, hasta_0 - sum(c["cobro"] for c in por_elegir))
                elegidos, falta = a_quien_vender(candidatos, necesita)
                if cartera and falta > 0:
                    if _ultimo_recurso_de_la_cartera():
                        elegidos, falta = a_quien_vender(candidatos, necesita)
                if aparte and falta > 0 and horas < HORAS_SOLVENCIA:
                    candidatos = candidatos + aparte
                    salida["ultimo_recurso_relevo"] = sorted(c["id"] for c in aparte)
                    aparte = []
                    elegidos, falta = a_quien_vender(candidatos, necesita)
            if por_elegir and not segunda["vende"]:
                # A 40 h o mas: ni se venden ni llevan `para_el_0`, pero lo que
                # cobrarian ya no se pide a la primera pasada ni al colchon
                # (`aplazado`), y los de la cartera se publican ya (publicar
                # no es vender: el escritor frena cualquier aceptacion sin
                # `para_el_0`), para que tengan oferta a menos de 40 h.
                aplazado = sum(c["cobro"] for c in por_elegir)
                candidatos = candidatos + list(segunda["por_publicar"])
                # Si entre ellos hay uno del once del cierre, a menos de 40 h
                # el once se rehara sin el (abajo): lo que entonces entre en
                # el no se vende ahora para el colchon.
                if {c["id"] for c in por_elegir} & xi:
                    fuera = set(de_la_cartera) | {c["id"] for c in elegidos + por_elegir}
                    el_once_de_luego = set(el_mejor_once(
                        [f for f in pueden if f["id"] not in fuera], intocables)["ids"])
            if segunda["vende"]:
                elegidos = list(elegidos) + list(segunda["elegidos"])
                # Los de la cartera y los relevos conservados que la segunda
                # pasada pone a la venta pasan a candidatos (se publican).
                puestos = {c["id"] for c in segunda["puestos"]}
                candidatos = candidatos + list(segunda["puestos"])
                titulares = [t for t in titulares if t not in puestos]
                de_conservar_aparte = [c for c in de_conservar_aparte if c["id"] not in puestos]
                relevos_puestos = {c["id"] for c in segunda["puestos"] if c.get("relevo")}
                if relevos_puestos:
                    salida["ultimo_recurso_relevo"] = sorted(
                        set(salida.get("ultimo_recurso_relevo") or ()) | relevos_puestos)
                salida["titulares_que_no_se_venden"] = sorted(titulares)
                # Si se vende a uno del once del cierre (solo puede ser uno de
                # la cartera), el once se rehace sin lo que se vende y, como
                # con la regla de la cartera, sin lo de la cartera que no es
                # conservado; lo que entra en el ya no se publica, tampoco un
                # relevo apartado.
                del_once = {c["id"] for c in segunda["elegidos"]} & xi
                if del_once:
                    vendidos_ya = {c["id"] for c in elegidos}
                    sin_la_cartera = bool(salida["once"].get("sin_la_cartera"))
                    fuera = set(de_la_cartera) | vendidos_ya
                    once = el_mejor_once([f for f in pueden if f["id"] not in fuera],
                                         intocables)
                    xi = set(once["ids"])
                    salida["once"] = {
                        **once,
                        **({"sin_la_cartera": True} if sin_la_cartera else {}),
                        "sin_los_conservados_vendidos": sorted(del_once),
                        "jugadores": [
                            {"id": pid, "name": por_id[pid].get("name"),
                             "position": por_id[pid].get("position"),
                             "xp": round(por_id[pid]["xp"], 3)}
                            for pid in once["ids"] if pid in por_id
                        ]}
                    de_conservar = [c for c in de_conservar if c["id"] not in xi]
                    aparte = [c for c in aparte if c["id"] not in xi]
                    de_conservar_aparte = [c for c in de_conservar_aparte if c["id"] not in xi]
                    if "relevos_aparte" in salida:
                        salida["relevos_aparte"] = [p for p in salida["relevos_aparte"]
                                                    if p not in xi]
                # Nada del once se publica sin venderse (como siempre).
                vendidos_ya = {c["id"] for c in elegidos}
                candidatos = [c for c in candidatos
                              if c["id"] not in xi or c["id"] in vendidos_ya]
        # Los conservados del banquillo se publican como siempre (publicar no
        # es vender); los relevos conservados que no se ponen a la venta,
        # apartados.
        if conservados:
            candidatos = candidatos + de_conservar
            aparte = aparte + de_conservar_aparte

        # EL COLCHON, ENCIMA. Lo elegido para llegar a 0 se queda; del resto
        # (sin los relevos) se elige lo que aun pide el colchon. Con la
        # cartera, si el banquillo no llega, lo de la ronda del once escrito
        # es tambien aqui el ultimo recurso. `falta` es lo que queda para el
        # objetivo (para 0: `falta` - `objetivo`). (CONSERVAR SE RESPETA: a
        # 40 h o mas, lo que cobrarian los conservados de la segunda pasada,
        # `aplazado`, cuenta como ya cubierto, y no se elige a quien entraria
        # en el once rehecho sin ellos, `el_once_de_luego`; sin conservados,
        # 0 y vacio.)
        para_el_0 = {c["id"] for c in elegidos}
        if objetivo:
            salida["vender_hasta_0"] = [c["id"] for c in elegidos]
            ya = sum(c["cobro"] for c in elegidos) + aplazado

            def _el_colchon():
                # CONSERVAR SE RESPETA: un conservado, nunca para el colchon.
                libres = [c for c in candidatos
                          if c["id"] not in para_el_0 and c["id"] not in de_relevo
                          and c["id"] not in conservados and c["id"] not in el_once_de_luego]
                return a_quien_vender(libres, deficit - ya)

            mas, falta = _el_colchon()
            if cartera and falta > 0 and _ultimo_recurso_de_la_cartera():
                mas, falta = _el_colchon()
            elegidos = list(elegidos) + list(mas)
        vender = {c["id"] for c in elegidos}
        salida["vender"] = [c["id"] for c in elegidos]
        salida["falta"] = falta
        salida["candidatos"] = [{**c, "elegido": c["id"] in vender}
                                for c in candidatos + aparte]

        # LA ADOPCION (13/10/2026), despues de la caja y las ventas. El
        # adoptado sale de los libros de la ronda y los chollos (ya no lo
        # venden) y el cierre no vende a nadie de su once; si el once
        # escrito sigue con el titular al que desplaza, tampoco se vende a
        # ese: su coste se queda en la caja. Solo con la caja al empezar la
        # ronda (tras retirar pujas y con las ventas elegidas cobradas) en
        # >= 0 y con el jugador tambien en el once escrito. Si no, la
        # ronda o los chollos lo siguen vendiendo como tenian pensado.
        #     (Tercera revision: las ventas elegidas aun no se han cobrado
        #     -se aceptan desde el 90 %, a menos de 20 h a lo que sea, y
        #     los precios se mueven en cada reset-, y adoptar no tiene
        #     vuelta atras. Se adopta solo con la caja YA en positivo.)
        proyectada = caja_tras + sum(c["cobro"] for c in elegidos)
        salida["caja_proyectada"] = proyectada
        adoptar, no_adoptados = [], []
        # LA CAJA VE LA ORDEN: lo que la orden aun no ha cobrado no cuenta
        # para adoptar (0 apagado: la caja de siempre).
        caja_cobrada = caja_tras - max(_int(sin_cobrar, 0) or 0, 0)
        for pid in sorted(xi & inventario):
            # EL CIERRE DEJA EL COLCHON: se adopta con la caja YA en el
            # objetivo (0 apagado: lo de siempre).
            if caja_cobrada < 0:
                no_adoptados.append({"player_id": pid, "motivo": (
                    f"la caja al empezar la ronda esta en {caja_cobrada} sin contar lo que "
                    "aun no se ha cobrado: su libro lo sigue vendiendo")})
            elif caja_cobrada < objetivo:
                no_adoptados.append({"player_id": pid, "motivo": (
                    f"la caja al empezar la ronda esta en {caja_cobrada} sin contar lo que "
                    f"aun no se ha cobrado, por debajo del colchon de {objetivo}: su libro "
                    "lo sigue vendiendo")})
            elif pid not in once_escrito:
                no_adoptados.append({"player_id": pid, "motivo": (
                    "no esta en el once escrito: su libro lo sigue vendiendo")})
            else:
                adoptar.append(pid)
        salida["adoptar"] = adoptar
        salida["no_adoptados"] = no_adoptados

        # 5. LAS ESCRITURAS: una por jugador. Cobrar a los elegidos;
        # publicar a todo candidato que no lo este (tambien al relevo
        # apartado: publicar no es vender, y asi tiene oferta si llega el
        # ultimo recurso).
        ventas = []
        # EL CIERRE DEJA EL COLCHON: a menos de `HORAS_SOLVENCIA`, la oferta
        # que haya solo para los elegidos para llegar a 0 (`para_el_0`, que
        # van primero) y solo mientras la caja siga por debajo de 0 contando
        # lo que se cobra en esta vuelta desde el 90 %; los que estan solo
        # por el colchon, siempre desde el 90 %: nunca a cualquier precio
        # solo para el colchon. Con 0 no se mira: lo de siempre.
        caja_vendiendo = caja_tras
        if objetivo:
            for c in candidatos + aparte:
                oferta = _dict(ofertas.get(c["id"]))
                importe = _int(oferta.get("amount"), 0) or 0
                if (c["id"] in vender and importe > 0 and importe >= int(c["valor"] * SUELO)
                        and _int(oferta.get("offer_id"))):
                    caja_vendiendo += importe
            orden = lambda c: (c["id"] not in vender, c["id"] not in para_el_0,  # noqa: E731
                               c["id"])
        else:
            orden = lambda c: (c["id"] not in vender, c["id"])                   # noqa: E731
        for c in sorted(candidatos + aparte, key=orden):
            pid, valor = c["id"], c["valor"]
            oferta = ofertas.get(pid)
            if pid in vender and oferta:
                importe = _int(oferta.get("amount"), 0) or 0
                if not objetivo:
                    suelo = 0 if horas < HORAS_SOLVENCIA else int(valor * SUELO)
                else:
                    suelo = int(valor * SUELO)
                    if (horas < HORAS_SOLVENCIA and importe < suelo and caja_vendiendo < 0
                            and pid in para_el_0):
                        suelo = 0
                if importe > 0 and importe >= suelo and _int(oferta.get("offer_id")):
                    if objetivo and importe < int(valor * SUELO):
                        caja_vendiendo += importe
                    ventas.append({
                        "accion": "ACEPTAR_OFERTA_DEL_COMPUTER", "player_id": pid,
                        "nombre": c.get("name"), "offer_id": _int(oferta.get("offer_id")),
                        "importe": importe, "suelo": suelo, "valor": valor, "cierre": True,
                        # CONSERVAR SE RESPETA: la venta de un conservado
                        # dice si es para llegar a 0 (el permiso del
                        # escritor lo pide). Sin conservados, ni la clave.
                        **({"para_el_0": pid in para_el_0} if pid in conservados else {}),
                    })
                    continue
            if pid not in en_venta and valor > 0:
                ventas.append({
                    "accion": "PONER_A_LA_VENTA", "player_id": pid, "nombre": c.get("name"),
                    "precio": valor, "elegido": pid in vender, "cierre": True,
                })
            elif pid in vender:
                ventas.append({
                    "accion": "NADA", "player_id": pid, "nombre": c.get("name"),
                    "cierre": True,
                    "motivo": ("publicado; esperando una oferta del Computer de al "
                               f"menos el {int(SUELO * 100)} % de su valor"),
                })
        acciones.extend(ventas)
        salida["acciones"] = acciones
        salida["activo"] = True
        # EL CIERRE DEJA EL COLCHON: EN_POSITIVO solo con la caja ya en el
        # objetivo; FALTA, si ni todo llega a 0 (`falta` es lo que queda
        # para el objetivo); BAJO_EL_COLCHON, entre 0 y el objetivo (ahora,
        # o con todo lo que se puede vender). Con 0, los de siempre.
        if caja_tras >= objetivo:
            salida["motivo"] = "EN_POSITIVO" if not cancelar else "EN_POSITIVO_RETIRANDO_PUJAS"
        elif falta > objetivo:
            salida["motivo"] = "FALTA"
        elif caja_tras >= 0 or falta:
            salida["motivo"] = "BAJO_EL_COLCHON"
        else:
            salida["motivo"] = "EN_ROJO_SE_VENDE"
        return salida
    except Exception as error:                      # noqa: BLE001
        salida["activo"] = False
        salida["acciones"] = []
        salida["adoptar"] = []
        salida["motivo"] = f"ERROR: {type(error).__name__}: {error}"
        return salida


# ============================================================
# 6. DE LOS FICHEROS DE LA VUELTA A LO QUE `decidir` ENTIENDE
# ============================================================

def _la_cartera() -> bool:
    """`la_ronda_de_la_manana.la_cartera_activa`, sin lanzar nunca."""
    try:
        from src.actions.la_ronda_de_la_manana import la_cartera_activa
        return la_cartera_activa()
    except Exception:                               # noqa: BLE001
        return False


def _los_conservados(orden_ruta=None, ahora=None) -> frozenset:
    """CONSERVAR SE RESPETA (23/12/2026): `conservar_se_respeta.los_conservados`
    (los de `conservar`, `proteger` y `fichar` de la orden, con su
    interruptor); vacio apagado, sin leer la orden. Nunca lanza."""
    try:
        from src.analysis.conservar_se_respeta import los_conservados
        return frozenset(los_conservados(orden_ruta, ahora))
    except Exception:                               # noqa: BLE001
        return frozenset()


def lo_de_esta_vuelta(v10) -> dict:
    """
    Lo que esta vuelta ya escribio antes del cierre, del estado de v10
    (`data/trading/v10_full_autonomous_status.json`): las `hechas` con
    exito de la orden, la ronda y los chollos, las `retiradas` de la
    revision de pujas, las pujas del carril y lo que publico el
    escaparate (`escaparate.listed`: su precio es suyo y es una
    escritura de esta vuelta; el cierre no lo vuelve a publicar). La
    foto es de ANTES de todo eso.

        pujas       {player_id: importe} pujado
        canceladas  {player_id} retirado
        vendidos    {player_id: importe} cobrado
        listados    {player_id} publicado

    Nunca lanza.
    """

    vuelta = {"pujas": {}, "canceladas": set(), "vendidos": {}, "listados": set()}
    try:
        for clave, bloque in _dict(v10).items():
            if not isinstance(bloque, dict):
                continue
            for h in _lista(bloque.get("hechas")):
                if not h.get("exito"):
                    continue
                pid = _int(h.get("player_id"))
                if pid is None:
                    continue
                accion = h.get("accion")
                if accion == "PUJAR":
                    vuelta["pujas"][pid] = _int(h.get("importe"), 0) or 0
                    vuelta["canceladas"].discard(pid)
                elif accion == "CANCELAR_PUJA":
                    vuelta["canceladas"].add(pid)
                    vuelta["pujas"].pop(pid, None)
                elif accion == "ACEPTAR_OFERTA_DEL_COMPUTER":
                    vuelta["vendidos"][pid] = _int(h.get("importe"), 0) or 0
                elif accion == "PONER_A_LA_VENTA":
                    vuelta["listados"].add(pid)
            for r in _lista(bloque.get("retiradas")):
                pid = _int(r.get("player_id"))
                if r.get("exito") and pid is not None:
                    vuelta["canceladas"].add(pid)
                    vuelta["pujas"].pop(pid, None)
            if clave == "carril":
                for b in _lista(bloque.get("bids")):
                    pid = _int(b.get("player_id"))
                    if pid is not None and b.get("sent") and b.get("success") is not False:
                        vuelta["pujas"][pid] = _int(b.get("amount"), 0) or 0
            if clave == "escaparate":
                # En ensayo tampoco: lo que el escaparate quiere publicar
                # lleva su precio, y el cierre no se lo pisa.
                # Solo lo que de verdad se envio: con el escaparate
                # apagado (ESCAPARATE_APAGADO=1) la fila llega en seco
                # (sent False) y no hay precio que respetar.
                for fila in _lista(bloque.get("listed")):
                    pid = _int(fila.get("player_id"))
                    if (pid is not None and fila.get("sent")
                            and fila.get("success") is not False):
                        vuelta["listados"].add(pid)
    except Exception:                               # noqa: BLE001
        pass
    return vuelta


def las_pujas_vivas(foto, vuelta) -> dict:
    """
    Nuestras pujas al empezar la ronda: las de la foto, con lo pujado y
    lo retirado en esta vuelta encima (`vuelta`: lo de v10 y lo de la
    mejora del once, de su fichero de la vuelta). Lo de esta vuelta va
    sin `offer_id`: no se sabe y no se retira.

    El libro de la mejora ya no se mira (13/10/2026): lo que no esta en
    la foto ni en la plantilla es, casi siempre, una puja PERDIDA en el
    reset que la mejora aun no habia soltado, y contarla vendia al
    banquillo por un dinero que no se debe. Nunca lanza.
    """
    try:
        foto, vuelta = _dict(foto), _dict(vuelta)
        pujas = {}
        for pid, p in _dict(foto.get("nuestras_pujas")).items():
            if _int(pid) is not None:
                pujas[_int(pid)] = {"offer_id": _int(_dict(p).get("offer_id")),
                                    "amount": _importe(p)}
        for pid, importe in _dict(vuelta.get("pujas")).items():
            pujas[_int(pid)] = {"offer_id": None, "amount": _int(importe, 0) or 0}
        for pid in vuelta.get("canceladas") or ():
            pujas.pop(_int(pid), None)
        return pujas
    except Exception:                               # noqa: BLE001
        return {}


def la_vuelta_de_la_mejora(datos, ahora, run_id=None) -> tuple:
    """
    `(hechas, descartado)`: las `hechas` de la mejora del once en ESTA
    vuelta, de su fichero (`VUELTA_MEJORA`: {run_id, generated_at,
    hechas}), y None; o `([], motivo)` si no son de esta vuelta.

    Valen si su `run_id` es el de esta vuelta (`GITHUB_RUN_ID`); si
    falta alguno de los dos, si su `generated_at` esta a
    `VUELTA_VIEJA_MINUTOS` o menos de `ahora`. Las de otra vuelta ya
    estan en la foto (o se perdieron en el reset): contarlas otra vez
    restaria pujas que no existen y sumaria cobros que ya estan en el
    saldo. Pura, nunca lanza.
    """
    try:
        if not isinstance(datos, dict) or not datos:
            return [], "no hay vuelta de la mejora"
        suyo = datos.get("run_id")
        if run_id and suyo:
            if str(suyo) != str(run_id):
                return [], f"la vuelta de la mejora es de otra vuelta (run {suyo}, esta {run_id})"
            return _lista(datos.get("hechas")), None
        sello = datos.get("generated_at")
        if not sello:
            return [], "la vuelta de la mejora no trae hora"
        cuando = datetime.fromisoformat(str(sello).replace("Z", "+00:00"))
        if cuando.tzinfo is None:
            cuando = cuando.replace(tzinfo=timezone.utc)
        if ahora.tzinfo is None:
            ahora = ahora.replace(tzinfo=timezone.utc)
        minutos = (ahora - cuando).total_seconds() / 60
        if abs(minutos) > VUELTA_VIEJA_MINUTOS:
            return [], (f"la vuelta de la mejora es de hace {int(minutos)} min "
                        "(de otra vuelta)")
        return _lista(datos.get("hechas")), None
    except Exception as error:                      # noqa: BLE001
        return [], f"la vuelta de la mejora no se puede fechar: {type(error).__name__}"


def las_fichas(status, ids, estados=None, precios=None) -> list:
    """
    Una ficha por jugador de `ids` para `decidir`, de lo que haya: la
    plantilla del panel (`roster.players`: titularidad, estado, precio),
    `todaLaLiga.players` (equipo, puntos, partidos) y el escaparate del
    dia (titularidad de lo recien comprado). El estado, el del catalogo
    de la foto si lo trae; el precio, el de la foto. Nunca lanza.
    """
    try:
        status = _dict(status)
        roster = {_int(p.get("id")): p for p in _lista(_dict(status.get("roster")).get("players"))}
        liga = {_int(p.get("id")): p for p in _lista(_dict(status.get("todaLaLiga")).get("players"))}
        escaparate = {_int(p.get("id")): p for p in
                      _lista(_dict(status.get("libro_del_escaparate")).get("players"))}
        clasificacion = _dict(_dict(status.get("league_center")).get("laliga")).get("standings")
        estados, precios = _dict(estados), _dict(precios)

        def _casar(nombre):
            try:
                from src.analysis.el_calendario_de_puntos import casar_equipos

                return casar_equipos([nombre], clasificacion).get(nombre) if nombre else None
            except Exception:                       # noqa: BLE001
                return None

        fichas = []
        for pid in sorted(_ids(ids)):
            r, l, e = roster.get(pid) or {}, liga.get(pid) or {}, escaparate.get(pid) or {}
            jugados = l.get("played")
            if jugados is None and (r.get("played_home") is not None or r.get("played_away") is not None):
                jugados = (_int(r.get("played_home"), 0) or 0) + (_int(r.get("played_away"), 0) or 0)
            if jugados is None:
                jugados = e.get("played")
            puntos = next((x.get("points") for x in (l, r, e) if x.get("points") is not None), None)
            prob = next((x.get("starter_probability") for x in (r, e, l)
                         if x.get("starter_probability") is not None), None)
            estado = estados.get(pid) or r.get("status") or l.get("status") or e.get("status")
            fichas.append({
                "id": pid,
                "name": r.get("name") or l.get("name") or e.get("name"),
                "position": r.get("position") or l.get("position") or e.get("position"),
                "team_id": _int(l.get("team_id")) or _int(r.get("team_id")) or _casar(r.get("team_name")),
                "points": puntos, "played": jugados, "starter_probability": prob,
                "price": _int(precios.get(pid)) or _int(r.get("price")) or _int(l.get("price"))
                or _int(e.get("price")),
                "status": estado,
            })
        return fichas
    except Exception:                               # noqa: BLE001
        return []


def la_orden(orden, plantilla, ahora, pujas=None, mercado=None) -> dict:
    """
    Lo que pesa de la orden del gestor, si esta viva (encendida, sin
    caducar, valida): sus intocables y a quien vende (`vender_si_ficha`),
    con los que ya se van (su relevo esta dentro). Apagada o muerta,
    Yamal sigue intocable y no vende a nadie.

    SOLO MIENTRAS SU RELEVO LLEGA (13/10/2026): un `vender_si_ficha` es de
    la orden (`vende`) si su relevo (su `si_esta` y el general, si lo
    hay: la orden pide los dos) esta en la plantilla, tiene puja viva
    nuestra (`pujas`: las de la foto y las de esta vuelta) o sigue en el
    mercado del Computer (`mercado`: la orden puede volver a pujar; vacio
    o sin pasar es no saberlo, y vale). Perdida la puja por el relevo ante
    un rival, la orden no lo vende nunca (vive hasta el 30/11): dejarlo
    en `no_vender` lo congelaba. Sin relevo, la orden no lo vende. Nunca
    lanza.
    """
    salida = {"intocables": INTOCABLES, "vende": set(), "se_van": set()}
    try:
        from src.actions.la_orden_del_gestor import _intocables, activa as orden_activa, validar

        if not orden_activa() or validar(orden, ahora) is not None:
            return salida
        salida["intocables"] = _intocables(orden)
        plantilla = _ids(plantilla)
        pujas = _ids(pujas.keys() if isinstance(pujas, dict) else pujas)
        mercado = _ids(mercado.keys() if isinstance(mercado, dict) else mercado)

        def _llega(relevo):
            return relevo in plantilla or relevo in pujas or not mercado or relevo in mercado

        venta = _dict(orden.get("vender_si_ficha"))
        general = _int(venta.get("si_esta"))
        for j in _lista(venta.get("jugadores")):
            pid = _int(j.get("player_id"))
            if pid is None:
                continue
            relevos = {r for r in (general, _int(j.get("si_esta"))) if r is not None}
            if not relevos or not all(_llega(r) for r in relevos):
                continue
            salida["vende"].add(pid)
            if all(r in plantilla for r in relevos):
                salida["se_van"].add(pid)
    except Exception:                               # noqa: BLE001
        pass
    return salida


def la_mejora(libro_mejora, plantilla, pujas=None) -> dict:
    """Los que salen por la mejora del once (`sale` de su libro), y los
    que ya se van (el que entra ya esta en la plantilla). Con `pujas`
    (nuestras pujas vivas, 13/10/2026), el cambio cuenta solo si el que
    entra esta en la plantilla o tiene puja viva: el de una puja perdida
    no es de nadie. Nunca lanza."""
    salida = {"vende": set(), "se_van": set()}
    try:
        plantilla = _ids(plantilla)
        vivas = None if pujas is None else _ids(
            pujas.keys() if isinstance(pujas, dict) else pujas)
        for entra, c in _dict(libro_mejora).items():
            sale = _int(_dict(c).get("sale"))
            if sale is None:
                continue
            if vivas is not None and _int(entra) not in plantilla and _int(entra) not in vivas:
                continue
            salida["vende"].add(sale)
            if _int(entra) in plantilla:
                salida["se_van"].add(sale)
    except Exception:                               # noqa: BLE001
        pass
    return salida


# ============================================================
# EL PASO DEL WORKFLOW
# ============================================================

def _leer(ruta, defecto):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception:                               # noqa: BLE001
        return defecto


def publicar(plan, ruta=None) -> bool:
    """Escribe el plan en `ruta` (por defecto `PLAN`). Nunca lanza."""
    try:
        destino = Path(ruta or PLAN)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(plan, indent=2, ensure_ascii=False, default=str) + "\n",
                           encoding="utf-8")
        return True
    except Exception:                               # noqa: BLE001
        return False


def adoptar(ids, libros, rutas, escribir) -> list:
    """
    Saca de los libros de la ronda y los chollos a los de `ids` (lo de
    su inventario que el cierre mete en su once), como la adopcion de
    la mejora del once: los mismos ficheros y el mismo formato
    (`json.dumps(libro, indent=2)`). Asi la ronda no lo malvende a
    menos de 20 h ni los chollos lo venden al cubrir su coste.

        libros    {"ronda", "chollos"} ya leidos (se tocan en sitio)
        rutas     {"ronda", "chollos"} donde se escriben
        escribir  {"ronda": bool, "chollos": bool}: solo se escribe el
                  libro que se leyo de su fichero (o cuya ruta se dio)

    Devuelve [{player_id, libro, importe, escrito}]. Nunca lanza.
    """
    adoptados = []
    try:
        ids, libros, rutas, escribir = _ids(ids), _dict(libros), _dict(rutas), _dict(escribir)
        for nombre in ("ronda", "chollos"):
            libro = libros.get(nombre)
            if not isinstance(libro, dict):
                continue
            quitar = [k for k in list(libro) if _int(k) in ids]
            if not quitar:
                continue
            fila = [{"player_id": _int(k), "libro": nombre, "importe": libro.pop(k)}
                    for k in quitar]
            escrito = False
            if escribir.get(nombre) and rutas.get(nombre):
                try:
                    Path(rutas[nombre]).write_text(json.dumps(libro, indent=2) + "\n")
                    escrito = True
                except Exception:                   # noqa: BLE001
                    escrito = False
            adoptados.extend({**a, "escrito": escrito} for a in fila)
    except Exception:                               # noqa: BLE001
        pass
    return adoptados


def _el_plan(d, ventana, ahora, hechas=(), adoptados=(), mejora_descartada=None) -> dict:
    try:
        d, ventana = _dict(d), _dict(ventana)
        try:
            generado = ahora.isoformat()
        except Exception:                           # noqa: BLE001
            generado = None
        return {
            "version": 2,
            "activo": bool(d.get("activo")),
            "motivo": d.get("motivo"),
            "ronda": d.get("ronda"),
            "plazo": d.get("plazo"),
            "horas": d.get("horas") if d.get("horas") is not None else ventana.get("horas"),
            "formacion": _dict(d.get("once")).get("formacion"),
            "xi": list(_dict(d.get("once")).get("ids") or []),
            "adoptados": [{"player_id": a.get("player_id"), "libro": a.get("libro"),
                           "escrito": a.get("escrito")} for a in _lista(adoptados)],
            "no_adoptados": [{"player_id": a.get("player_id"), "motivo": a.get("motivo")}
                             for a in _lista(d.get("no_adoptados"))],
            "titulares_que_no_se_venden": list(d.get("titulares_que_no_se_venden") or []),
            "vender": list(d.get("vender") or []),
            "cancelar": list(d.get("cancelar") or []),
            "caja": d.get("caja"),
            "caja_tras_cancelar": d.get("caja_tras_cancelar"),
            "caja_proyectada": d.get("caja_proyectada"),
            "deficit": d.get("deficit") or 0,
            "falta": d.get("falta") or 0,
            # EL CIERRE DEJA EL COLCHON: la caja a la que se apunta. Con 0,
            # ni la clave.
            **({"objetivo": d.get("objetivo")} if d.get("objetivo") else {}),
            # CONSERVAR SE RESPETA, LAS DOS PASADAS (V6): si sin los conservados
            # no se llegaba a 0, a cuales se vende (o se venderia a menos de
            # 40 h). Sin conservados, o si no hizo falta, ni la clave.
            **({"la_segunda_pasada": d.get("la_segunda_pasada")}
               if d.get("la_segunda_pasada") else {}),
            "hechas": [{"accion": h.get("accion"), "player_id": h.get("player_id"),
                        "exito": h.get("exito")} for h in _lista(hechas)],
            "vuelta_mejora_descartada": mejora_descartada,
            "generated_at": generado,
        }
    except Exception as error:                      # noqa: BLE001
        return {"version": 2, "activo": False,
                "motivo": f"ERROR: {type(error).__name__}: {error}", "generated_at": None}


def correr(status=None, snapshot=None, v10=None, libros=None, calendario=None,
           orden_ruta=None, escritor_factory=None, ahora: datetime | None = None,
           plan_ruta=None, libros_rutas=None) -> dict:
    """
    El cierre, en esta vuelta. Nunca lanza.

    Lo que no se pasa se lee de produccion: `status` del panel, la
    ultima `data/snapshot_*.json`, el estado de v10, los libros de la
    ronda, los chollos y la mejora y lo que la mejora hizo en esta
    vuelta (`libros` = {"ronda", "chollos", "mejora", "vuelta_mejora"},
    leidos de `libros_rutas` o de sus ficheros de siempre; la vuelta de
    la mejora, de `VUELTA_MEJORA`), el calendario de los chollos y la
    orden del gestor. Las parejas de la rotacion, de su libro de
    produccion solo si no se pasan ni `libros` ni `libros_rutas` (si no,
    de `libros["rotacion"]` o `libros_rutas["rotacion"]`, o ninguna). La
    adopcion
    escribe el libro donde se leyo: si `libros` llega ya leido, solo en
    la ruta que diga `libros_rutas`. Apagado, no lee ni escribe nada.
    Encendido, publica el plan siempre, tambien si algo falla (activo
    False y el error).
    """

    salida = {"activa": activa(), "motivo": None, "acciones": [], "hechas": [],
              "plan": None, "decision": None}
    ventana = {}

    try:
        if not salida["activa"]:
            salida["motivo"] = "APAGADA"
            return salida

        salida["adoptados"] = []
        ahora = ahora or datetime.now(timezone.utc)
        # EL CIERRE DEJA EL COLCHON (12/12/2026): con el interruptor, la caja
        # se cuadra a `COLCHON_DEL_CIERRE`; quitado, ni el argumento (la
        # llamada de siempre) ni la clave en el plan.
        con_el_objetivo = {"objetivo": COLCHON_DEL_CIERRE} if el_colchon_activo() else {}

        from src.actions.la_orden_del_gestor import (
            _pid, ejecutar, leer_la_foto, leer_la_orden, leer_los_estados, protegidos,
        )
        from src.actions.los_chollos import CALENDARIO, LIBRO as LIBRO_CHOLLOS
        from src.actions.la_ronda_de_la_manana import LIBRO as LIBRO_RONDA
        from src.actions.la_mejora_del_once import (
            LIBRO as LIBRO_MEJORA, STATUS, V10, _la_ultima_foto,
        )
        from src.analysis.el_calendario_de_puntos import contexto

        calendario = calendario if isinstance(calendario, dict) else _leer(
            CALENDARIO if calendario is None else calendario, {})

        ventana = la_ventana(ahora, calendario)
        motivo = por_que_no(ventana["horas"], ventana["en_curso"], ventana["puede_escribir"])
        if motivo:
            salida["motivo"] = motivo
            salida["plan"] = _el_plan({"motivo": motivo, **con_el_objetivo}, ventana, ahora)
            publicar(salida["plan"], plan_ruta)
            return salida

        status = status if status is not None else _leer(STATUS, {})
        snapshot = snapshot if snapshot is not None else _la_ultima_foto()
        v10 = v10 if v10 is not None else _leer(V10, {})
        dadas = _dict(libros_rutas)
        rutas = {"ronda": dadas.get("ronda") or LIBRO_RONDA,
                 "chollos": dadas.get("chollos") or LIBRO_CHOLLOS,
                 "mejora": dadas.get("mejora") or LIBRO_MEJORA,
                 "vuelta_mejora": dadas.get("vuelta_mejora") or VUELTA_MEJORA}
        de_produccion = libros is None
        if libros is None:
            libros = {k: _leer(ruta, {}) for k, ruta in rutas.items()}
            escribir = {k: True for k in rutas}
        else:
            escribir = {k: bool(dadas.get(k)) for k in rutas}
        libros = _dict(libros)

        yo = _pid(_dict(_dict(snapshot).get("league")).get("user"))
        if yo is None:
            salida["motivo"] = "SIN_SABER_QUIEN_SOY"
            salida["plan"] = _el_plan({"motivo": salida["motivo"], **con_el_objetivo},
                                      ventana, ahora)
            publicar(salida["plan"], plan_ruta)
            return salida
        foto = leer_la_foto(snapshot, yo)
        # Solo lo de ESTA vuelta: con un 429 la cache trae el estado de la
        # anterior, y sus cobros (ya en el saldo) contarian dos veces. La
        # misma prueba que la mejora del once (run_id; si no, la hora).
        from src.actions.la_mejora_del_once import es_de_esta_vuelta

        run_id = os.environ.get("GITHUB_RUN_ID")
        salida["v10_descartado"] = es_de_esta_vuelta(v10, ahora, run_id)
        # La mejora del once corre ANTES (13/10/2026): lo que pujo, cobro y
        # publico en esta vuelta, de su fichero, como un bloque mas de v10
        # y detras de todos (escribio despues). Solo si es de esta vuelta.
        hechas_mejora, salida["vuelta_mejora_descartada"] = la_vuelta_de_la_mejora(
            libros.get("vuelta_mejora"), ahora, run_id)
        de_la_vuelta = {} if salida["v10_descartado"] else dict(_dict(v10))
        de_la_vuelta.pop("la_mejora_del_once", None)
        de_la_vuelta["la_mejora_del_once"] = {"hechas": hechas_mejora}
        vuelta = lo_de_esta_vuelta(de_la_vuelta)

        roster = _lista(_dict(_dict(status).get("roster")).get("players"))
        plantilla = set(foto["plantilla"]) or _ids(p.get("id") for p in roster)
        plantilla -= set(vuelta["vendidos"])
        once_escrito = _ids(p.get("id") for p in
                            _lista(_dict(_dict(status).get("lineup")).get("players")))
        pujas = las_pujas_vivas(foto, vuelta)

        orden = _dict(leer_la_orden(orden_ruta))
        de_la_orden = la_orden(orden, plantilla, ahora, pujas, foto.get("mercado"))
        # LA CAJA VE LA ORDEN (09/12/2026, V3; `la_caja_ve_la_orden`): con el
        # interruptor, lo que pagan las ventas de `vender_si_ficha` que la
        # orden hara antes de la ronda (por su relevo, o porque su relevo ya
        # es nuestro) sale de la puja viva de su `fichar`, tambien con un
        # `si_esta` por jugador. Se calcula con las pujas enteras, antes de
        # LA PAGAN SUS VENTAS; abajo se resta sin contar dos veces. Lo que
        # la orden ya pudo cobrar en esta vuelta (en v10, antes que el
        # cierre) y no cobro no cuenta: se mira en sus `hechas` del estado
        # de v10 de esta vuelta. Quitado, None y nada cambia.
        try:
            from src.actions import la_caja_ve_la_orden as _caja_ve

            ve_la_orden = _caja_ve.para_el_cierre(
                orden, pujas, plantilla, foto.get("ofertas_del_computer"),
                leer_los_estados(snapshot), ahora, ventana.get("horas"),
                de_esta_vuelta=_caja_ve.la_vuelta_de_la_orden(de_la_vuelta),
            ) if _caja_ve.activa() else None
        except Exception:                           # noqa: BLE001
            _caja_ve, ve_la_orden = None, None
        # LA PAGAN SUS VENTAS (22/10/2026, revision adversarial): la puja
        # viva de un `fichar` con `la_pagan_sus_ventas` la pagan las ofertas
        # vivas de los que salen por el (la orden las cobra en la vuelta de
        # despues del reset). Para la caja del cierre cuenta solo lo que no
        # cubren; si no, el cierre veia -5,98 M con la puja por Boye y
        # vendia a Cardona (banquillo, `conservar`) para pagar lo ya pagado.
        # Solo con la orden viva (la que cobra el viernes) y con el saldo
        # de despues de lo cobrado en esta vuelta (segunda revision).
        try:
            from src.actions.la_orden_del_gestor import (
                activa as orden_activa, el_credito_de_sus_ventas, validar,
            )

            credito = {}
            if orden_activa() and validar(orden, ahora) is None and foto.get("saldo") is not None:
                credito = el_credito_de_sus_ventas(
                    orden, pujas, foto["saldo"] + sum(_dict(vuelta["vendidos"]).values()),
                    plantilla, foto.get("ofertas_del_computer"), ahora, ventana.get("horas"))
            for fid, menos in credito.items():
                if fid in pujas and menos > 0:
                    pujas[fid] = {**_dict(pujas[fid]),
                                  "amount": max(0, _importe(pujas[fid]) - menos)}
            if credito:
                salida["credito_de_sus_ventas"] = credito
        except Exception:                           # noqa: BLE001
            pass
        # Lo restado aqui aun no se ha cobrado: cuenta para no vender, pero no
        # para adoptar (`decidir(sin_cobrar=...)`: se adopta con la caja YA
        # en positivo). Quitado, ni el argumento.
        con_lo_sin_cobrar = {}
        if ve_la_orden is not None and _caja_ve is not None:
            ve_la_orden["restado"] = _caja_ve.descontar(
                pujas, ve_la_orden.get("credito"), salida.get("credito_de_sus_ventas"))
            salida["la_caja_ve_la_orden"] = ve_la_orden
            con_lo_sin_cobrar["sin_cobrar"] = sum(ve_la_orden["restado"].values())
        de_la_mejora = la_mejora(libros.get("mejora"), plantilla, pujas)
        # EL RELEVO NO SE VENDE (01/11/2026, `la_mejora_del_once.el_relevo`):
        # el que ENTRA por un cambio vivo de la mejora no se elige para
        # cobrar (`decidir(relevos=...)`: se publica, y solo a menos de
        # `HORAS_SOLVENCIA` y con la caja aun en rojo pasa a candidato, el
        # ultimo recurso). Si se vendiera, la mejora soltaria el cambio y
        # el que sale ya no se venderia: Ramon Enriquez por Unai Lopez, el
        # mie 04/11. Con la plantilla de esta vuelta: con el que sale ya
        # vendido, el relevo es uno mas. El libro, el mismo que
        # `libros["mejora"]`: de su fichero en produccion (asi se sabe si
        # no se puede leer y el plan lo dice), el dado si no (sin el,
        # ninguno, como `la_mejora`: quien da los libros no lee los de
        # produccion). Con la mejora apagada, ninguno (nadie venderia al
        # que sale). Apagado, nadie y sin abrir nada: el cierre de siempre.
        from src.actions.la_mejora_del_once import el_relevo

        if de_produccion:
            relevo = el_relevo(ruta=rutas["mejora"], plantilla=plantilla)
        else:
            dado = libros.get("mejora")
            relevo = el_relevo({} if dado is None else dado, plantilla=plantilla)
        if relevo["activo"]:
            salida["el_relevo"] = {"motivo": relevo["motivo"],
                                   "no_se_venden": sorted(relevo["entran"]),
                                   "detalle": relevo["detalle"]}
        # LA ROTACION (17/10/2026): el que sale de una pareja ganada (su
        # relevo ya esta dentro) tampoco juega; fuera del once del cierre
        # (si sobra, lo puede vender: es lo que quiere la rotacion).
        # Apagada, nadie. Con `libros` dados (las guardias), solo el de
        # `libros["rotacion"]`; con `libros_rutas`, solo el de su ruta
        # (quien mueve los libros no lee el de produccion).
        from src.actions.la_rotacion import las_parejas_abiertas

        if not de_produccion:
            de_la_rotacion = las_parejas_abiertas(libro=_dict(libros.get("rotacion")))
        elif dadas and not dadas.get("rotacion"):
            de_la_rotacion = las_parejas_abiertas(libro={})
        else:
            de_la_rotacion = las_parejas_abiertas(dadas.get("rotacion"))
        de_la_ronda_y_los_chollos = (_ids(_dict(libros.get("ronda")).keys())
                                     | _ids(_dict(libros.get("chollos")).keys()))
        # Las pujas que no son del cierre aunque la clave siga en el libro
        # de los chollos: los `fichar` de la orden (este o no viva) y las
        # de la mejora.
        no_retirar = (_ids(f.get("player_id") for f in _lista(orden.get("fichar")))
                      | _ids(_dict(libros.get("mejora")).keys()))

        no_vender = de_la_orden["vende"] | de_la_mejora["vende"]
        # EL MODO SEGURO (05/12/2026, hito 3, revision). Con
        # `BORDALAS_MODO_SEGURO` el escritor frena las ventas de la orden
        # (`vender_si_ficha`) y de la mejora (el que sale): no llevan la
        # marca de reparacion de caja. Si el cierre siguiera sin tocarlas
        # (`no_vender`), nadie venderia al que sale y la ronda podria
        # empezar en rojo (0 puntos para todo el once): con la plantilla
        # de 13, al cierre casi no le queda a quien vender. En modo
        # seguro las vende el cierre, que solo vende lo que falta para la
        # caja y con su marca (`cierre: True`). `se_van` no cambia: el
        # que sale sigue fuera del once. Apagado, `no_vender` de siempre.
        from src.biwenger.write_client import modo_seguro

        if modo_seguro() and no_vender:
            salida["modo_seguro_no_vender"] = sorted(no_vender)
            no_vender = set()

        # CONSERVAR SE RESPETA (23/12/2026, `src/analysis/conservar_se_respeta.py`).
        # Con su interruptor, los de `conservar` de la orden: el cierre los
        # vende solo para llegar a 0 (`decidir(conservados=...)`). Y el que
        # sale de un cambio vivo de la mejora siendo conservado: el escritor
        # frena la venta de la mejora (no trae permiso), asi que, como en
        # el modo seguro, sale de `no_vender` y lo puede vender el cierre
        # (solo para llegar a 0). Apagado, vacio y nada cambia.
        conservados = _los_conservados(orden_ruta, ahora)
        con_los_conservados = {"conservados": conservados} if conservados else {}
        de_la_mejora_conservados = set(de_la_mejora["vende"]) & set(conservados)
        if de_la_mejora_conservados & set(no_vender):
            salida["conservar_no_vender"] = sorted(de_la_mejora_conservados & set(no_vender))
            no_vender = set(no_vender) - de_la_mejora_conservados

        # Rondas de sobra: `decidir` se queda con las principales. LA FASE
        # DE LA J23 (12/12/2026, `la_fase_de_la_jornada`): encendida, la
        # parte 2 de la J23 es una fase aparte (su plazo de caja, sin once:
        # se puntua con el del 02/12) y el once es el de la J24. Apagada, la
        # llamada de siempre.
        ctx = contexto(status, calendario, ahora, RONDAS_A_MIRAR, **_la_fase())
        argumentos = dict(
            plantilla=las_fichas(status, plantilla, leer_los_estados(snapshot), foto["precios"]),
            ctx=ctx, horas=ventana["horas"], en_curso=ventana["en_curso"],
            puede_escribir=ventana["puede_escribir"], saldo=foto["saldo"],
            pujas=pujas,
            vendidos=vuelta["vendidos"], ofertas=foto["ofertas_del_computer"],
            en_venta=set(foto["en_venta"]) | vuelta["listados"],
            especulativas=de_la_ronda_y_los_chollos, intocables=de_la_orden["intocables"],
            protegidos=protegidos(orden_ruta, ahora),
            no_vender=no_vender,
            se_van=(de_la_orden["se_van"] | de_la_mejora["se_van"]
                    | de_la_rotacion["se_van"]),
            once_escrito=once_escrito, no_retirar=no_retirar,
            inventario=de_la_ronda_y_los_chollos & plantilla,
            cartera=_la_cartera(), relevos=relevo["entran"],
            **con_lo_sin_cobrar, **con_los_conservados,
        )
        d = decidir(**argumentos, **con_el_objetivo)
        # EL SEGURO DEL COLCHON (12/12/2026, revision): `decidir` convierte
        # cualquier fallo en ERROR y no hace nada. Un fallo del camino nuevo
        # no puede apagar el cierre de toda la ventana (la ronda empezaria en
        # rojo: 0 puntos para el once entero). Con el objetivo y ERROR, se
        # decide otra vez con 0, el de siempre, y el plan lo dice.
        if con_el_objetivo and str(d.get("motivo") or "").startswith("ERROR"):
            salida["objetivo_caido"] = True
            salida["error_con_el_objetivo"] = d.get("motivo")
            d = decidir(**argumentos)
        salida["decision"] = d
        if relevo["activo"] and d.get("ultimo_recurso_relevo"):
            salida["el_relevo"]["ultimo_recurso"] = list(d["ultimo_recurso_relevo"])
        salida["acciones"] = d["acciones"]

        # Lo de la ronda y los chollos que entra en el once, adoptado
        # antes de escribir nada en Biwenger.
        if d.get("activo") and d.get("adoptar"):
            salida["adoptados"] = adoptar(d["adoptar"], libros, rutas, escribir)

        escrituras = [a for a in d["acciones"] if a.get("accion") != "NADA"]
        if escrituras:
            if escritor_factory is None:
                from src.biwenger.write_client import BiwengerWriteClient

                escritor_factory = BiwengerWriteClient
            salida["hechas"] = ejecutar(escrituras, escritor_factory())

        salida["plan"] = _el_plan(d, ventana, ahora, salida["hechas"], salida["adoptados"],
                                  salida.get("vuelta_mejora_descartada"))
        if salida.get("credito_de_sus_ventas"):
            salida["plan"]["credito_de_sus_ventas"] = {
                str(k): v for k, v in salida["credito_de_sus_ventas"].items()}
        # LA CAJA VE LA ORDEN: lo que pagan las ventas de la orden, a quien y
        # por que no cuenta el resto. Quitado, ni la clave.
        if salida.get("la_caja_ve_la_orden") is not None:
            bloque = _dict(salida["la_caja_ve_la_orden"])
            salida["plan"]["la_caja_ve_la_orden"] = {
                "credito": {str(k): v for k, v in _dict(bloque.get("credito")).items()},
                "restado": {str(k): v for k, v in _dict(bloque.get("restado")).items()},
                "ventas": _lista(bloque.get("ventas")),
                "fuera": _lista(bloque.get("fuera")),
            }
        if salida.get("el_relevo"):
            salida["plan"]["el_relevo"] = dict(salida["el_relevo"])
        # EL MODO SEGURO: los de la orden y la mejora que el cierre podia
        # vender en esta vuelta. Apagado, ni la clave.
        if salida.get("modo_seguro_no_vender"):
            salida["plan"]["modo_seguro_no_vender"] = list(salida["modo_seguro_no_vender"])
        # CONSERVAR SE RESPETA: los conservados que el cierre solo vende para
        # llegar a 0, y los que salen de la mejora que puede vender el. Apagado,
        # ni las claves.
        if d.get("conservados_solo_para_el_0"):
            salida["plan"]["conservados_solo_para_el_0"] = list(
                d["conservados_solo_para_el_0"])
        if salida.get("conservar_no_vender"):
            salida["plan"]["conservar_no_vender"] = list(salida["conservar_no_vender"])
        # EL SEGURO DEL COLCHON: decidido con 0 porque el objetivo fallo.
        # Sin el seguro, ni la clave.
        if salida.get("objetivo_caido"):
            salida["plan"]["objetivo_caido"] = True
            salida["plan"]["error_con_el_objetivo"] = salida.get("error_con_el_objetivo")
        publicar(salida["plan"], plan_ruta)
        salida["motivo"] = d["motivo"]

    except Exception as error:                      # noqa: BLE001
        salida["motivo"] = f"ERROR: {type(error).__name__}: {error}"
        # Que no quede el plan de otra vuelta como si valiera.
        if salida["activa"]:
            salida["plan"] = _el_plan({"motivo": salida["motivo"], "activo": False},
                                      ventana, ahora, salida.get("hechas"),
                                      salida.get("adoptados"))
            publicar(salida["plan"], plan_ruta)

    return salida


def _euros(x) -> str:
    try:
        return f"{int(x):,}".replace(",", ".")
    except Exception:                               # noqa: BLE001
        return str(x)


def el_parte(r) -> list:
    """Las lineas del plan, para leerlo en el log. Nunca lanza."""
    lineas = []
    try:
        r = _dict(r)
        d = _dict(r.get("decision"))
        plan = _dict(r.get("plan"))
        ronda = _dict(plan.get("ronda") or d.get("ronda"))
        plazo = _dict(plan.get("plazo") or d.get("plazo"))
        horas = plan.get("horas")
        # EL CIERRE DEJA EL COLCHON: la caja a la que se apunta (0 sin el).
        objetivo = _int(d.get("objetivo") or plan.get("objetivo"), 0) or 0
        lineas.append(f"  {r.get('motivo')}  once para {ronda.get('label')} ({ronda.get('start')})"
                      + (f"; caja en >= {_euros(objetivo) if objetivo else 0} para "
                         f"{plazo.get('label')} ({plazo.get('start')})"
                         if plazo and plazo.get("label") != ronda.get("label") else "")
                      + (f", a {float(horas):.1f} h" if _num(horas) is not None else ""))
        if r.get("objetivo_caido"):
            lineas.append(f"  EL SEGURO DEL COLCHON: con el objetivo, {r.get('error_con_el_objetivo')}; "
                          "decidido con la caja en >= 0, el cierre de siempre")
        if not d:
            return lineas
        once = _dict(d.get("once"))
        lineas.append(f"  Once {once.get('formacion')} ({once.get('lleno')}/11, "
                      f"{once.get('puntos')} xP de la ronda):")
        for j in _lista(once.get("jugadores")):
            lineas.append(f"      {str(j.get('name'))[:24]:<24} pos {j.get('position')}  "
                          f"xP {j.get('xp')}")
        for a in _lista(r.get("adoptados")):
            lineas.append(f"  Adoptado del libro de {a.get('libro')}: {a.get('player_id')}"
                          f"{'' if a.get('escrito') else ' (sin escribir el libro)'}")
        for a in _lista(d.get("no_adoptados")):
            lineas.append(f"  No se adopta a {a.get('player_id')}: {a.get('motivo')}")
        if r.get("vuelta_mejora_descartada"):
            lineas.append(f"  Sin la vuelta de la mejora: {r.get('vuelta_mejora_descartada')}")
        if d.get("titulares_que_no_se_venden"):
            lineas.append(f"  Titulares del once escrito que no se venden: "
                          f"{d.get('titulares_que_no_se_venden')}")
        relevo = _dict(r.get("el_relevo"))
        if relevo:
            lineas.append(f"  El relevo no se vende ({relevo.get('motivo')}): "
                          f"{relevo.get('no_se_venden') or 'nadie'}"
                          + (f"  ({relevo.get('detalle')})" if relevo.get("detalle") else ""))
            if relevo.get("ultimo_recurso"):
                lineas.append(f"  EL RELEVO, ULTIMO RECURSO (a menos de {HORAS_SOLVENCIA} h y "
                              f"aun en rojo): {relevo.get('ultimo_recurso')} pasa a candidato")
        lineas.append(f"  Caja al empezar la ronda: {_euros(d.get('caja'))}"
                      f"  (saldo - pujas vivas enteras + cobrado en la vuelta)")
        if objetivo:
            lineas.append(f"  El colchon: la caja tiene que quedar en >= {_euros(objetivo)} "
                          "al empezar la ronda, no en >= 0")
        for fid, menos in _dict(r.get("credito_de_sus_ventas")).items():
            lineas.append(f"  La puja por {fid} la pagan sus ventas (la orden): "
                          f"{_euros(menos)} fuera de la caja")
        if r.get("la_caja_ve_la_orden") is not None:
            from src.actions.la_caja_ve_la_orden import el_parte as _el_parte_de_la_orden

            lineas.extend(_el_parte_de_la_orden(r.get("la_caja_ve_la_orden")))
        segunda = _dict(d.get("la_segunda_pasada"))
        if segunda:
            # CONSERVAR SE RESPETA, LAS DOS PASADAS (V6).
            lineas.append(f"  Conservar, la segunda pasada: {segunda.get('motivo')}")
        if _dict(d.get("once")).get("sin_los_conservados_vendidos"):
            lineas.append(f"  El once, sin los conservados que se venden para llegar a 0: "
                          f"{_dict(d.get('once')).get('sin_los_conservados_vendidos')}")
        if d.get("cancelar"):
            lineas.append(f"  Retirar pujas especulativas: {d.get('cancelar')}"
                          f"  -> caja {_euros(d.get('caja_tras_cancelar'))}")
        if d.get("deficit"):
            lineas.append(f"  Deficit: {_euros(d.get('deficit'))}")
        for c in _lista(d.get("candidatos")):
            marca = "VENDER " if c.get("elegido") else (
                "relevo  " if c.get("relevo") else "publicar")
            lineas.append(f"      {marca} {str(c.get('name'))[:24]:<24} valor "
                          f"{_euros(c.get('valor'))}  cobro {_euros(c.get('cobro'))}  "
                          f"xP {HORIZONTE_DE_QUEDARSE} rondas {c.get('quedarse')}")
        falta = _int(d.get("falta"), 0) or 0
        if d.get("falta"):
            if objetivo and falta <= objetivo:
                # EL CIERRE DEJA EL COLCHON: llega a 0, no al colchon.
                lineas.append(f"  FALTA {_euros(falta)} para el colchon de {_euros(objetivo)}: "
                              "ni todo el banquillo llega, pero la caja queda en >= 0")
            else:
                lineas.append(f"  FALTA {_euros(d.get('falta'))}: ni todo el banquillo llega "
                              "(los cambios del once son de la mejora o del dueño)"
                              + (f"; {_euros(falta - objetivo)} para llegar a 0"
                                 if objetivo else ""))
            if d.get("relevos_aparte"):
                lineas.append(f"  Sin contar los relevos de la mejora {d.get('relevos_aparte')}: "
                              f"solo se venden a menos de {HORAS_SOLVENCIA} h si aun falta"
                              + (" para llegar a 0" if objetivo else ""))
        elif objetivo and d.get("motivo") == "BAJO_EL_COLCHON":
            # EL CIERRE DEJA EL COLCHON (revision): BAJO_EL_COLCHON sin
            # `falta`: lo elegido llega al colchon cuando se cobre.
            lineas.append(f"  Las ventas elegidas llegan al colchon de {_euros(objetivo)} "
                          "cuando se cobren")
        for a in _lista(r.get("acciones")):
            lineas.append(f"  -> {a.get('accion')} {a.get('player_id')} {a.get('nombre') or ''} "
                          f"{_euros(a.get('importe') or a.get('precio')) if (a.get('importe') or a.get('precio')) else ''}"
                          f"{(' (' + str(a.get('motivo')) + ')') if a.get('motivo') else ''}")
        for h in _lista(r.get("hechas")):
            lineas.append(f"  hecha {h.get('accion')} {h.get('player_id')} exito={h.get('exito')} "
                          f"http={h.get('http_status')} {h.get('error') or ''}")
    except Exception as error:                      # noqa: BLE001
        lineas.append(f"  (el parte no se pudo escribir: {type(error).__name__})")
    return lineas


def main() -> int:
    r = correr()
    print("=" * 100)
    print("EL CIERRE DE LA JORNADA")
    print("=" * 100)
    for linea in el_parte(r):
        print(linea)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
