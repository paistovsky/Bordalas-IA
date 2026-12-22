"""
EL ONCE PESA LA TITULARIDAD (16/12/2026). Un interruptor, nace APAGADO:

    `BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD`

Y SOLO EN EL ONCE QUE SE ESCRIBE

    Lo lee `lineup_monitor.build_lineup_monitor_state`, que es el once que
    acaba en SAVE_LINEUP, y se lo pasa a `build_lineup`. Nadie mas lo pide:
    la valoracion, `calidad_medida`, las ventas, el cierre, la mejora y el
    panel de plantilla ven la vara de siempre.

COMO ENTRA HOY LA PROBABILIDAD DE SER TITULAR (el caso del 15/12, J17)

    `lineup_engine.weekly_expected_value`:

        participacion = P + (1 - P) x banquillo[escalon]
        vara          = participacion x calidad x factor de linea

    con P el % de FF entre 100, `banquillo` la tabla puesta a ojo el 18/08
    (Dios 0,70, Clave 0,50, Importante 0,35, Rotacion 0,20, Revulsivo
    0,45, Reserva 0,08) y `calidad` los puntos por partido JUGADO
    (`calidad_medida`, encogidos hacia la temporada pasada con K=5) entre
    6. El score del once es vara x 1.000.000 + 3.000 por fuente + P% x 100
    + la base (puntos de la pasada + precio en M + 20/-500 + 10) + 5 si
    juega en casa + penaltis. Fuera de la vara todo suma unos miles: decide
    la vara. Y el Dios lleva +10.000.000 aparte.

    Por que Cabrera (Clave, 40 %) le ganaba a Javi (Importante, 80 %):

        Cabrera  0,40 + 0,60 x 0,50 = 0,70  x 4,99/6 x 0,787 = 0,459
        Javi     0,80 + 0,20 x 0,35 = 0,87  x 3,80/6 x 0,787 = 0,434

    El 60 % en que Cabrera no sale de titular se cuenta como un 50 % de
    entrar desde el banquillo, y esa entrada vale lo mismo que un partido
    entero de los suyos (4,99 por partido, hechos casi todos de titular).
    Con eso, 40 % de titular vale casi lo que 80 %.

LO QUE SE MIDIO (16/12/2026, con PUNTOS REALES)

    En la liga (J10-J16, foto de FF de la mañana del primer saque, 2.555
    jugador-ronda con 3 partidos o mas), lo cobrado frente a lo que espera
    la vara: un Clave entre 25 y 45 % jugo el 20 % de las veces (n=10) y
    cobro el 17 % de lo esperado; un Importante, el 58 % y el 92 %. De
    55 % para arriba todos los escalones cobran mas de lo esperado (x1,1
    a x1,7). OJO: mezclando escalones, lo cobrado entre lo esperado NO
    sube con P (x1,25 hacia el 33 %, x1,0 hacia el 95 %): Rotacion,
    Revulsivo y Reserva con P baja cobran MAS de lo esperado (su calidad
    ya lleva sus minutos de suplente). La pifia esta en el escalon alto
    con P baja, que es justo el que pelea un sitio en el once. Por eso se
    juzga por DECISIONES (quien entra en el once y que puntos hace), no
    por niveles.

    Variantes medidas (con las piezas de la prueba de la casa, J10-J16, el
    once de cada ronda con puntos reales):

        P x titular + (1-P) x suplente, con lo que vale la entrada desde
        el banquillo medido en la liga: 0,99 de un partido de los suyos.
        Es la vara de hoy: no cambia ningun once.
        La tabla de banquillo medida por escalon: no cambia ninguno de los
        nuestros; en las parejas de la liga pierde (-0,60 por decision).
        Solo la titularidad (sin banquillo): no cambia ninguno de los
        nuestros.
        La de hoy por P^k: k=0,5 y k=1 cambian el de la J13 (+1).

    Nuestro once J10-J16 (la prueba de la casa; el de hoy es el que se
    escribio en las 7):

                  J10 J11 J12 J13 J14 J15 J16  total
        hoy        39  74  47  80  50  47  43   380
        x P^0,5    39  74  47  81  50  47  43   381   (+1, ninguna pierde)
        a toro pasado (lo maximo posible):      383

    Bootstrap por ronda de la diferencia: [+0, +3]. Lo demas, de apoyo:
    los 7 rivales en J14-J16 (21 plantilla-ronda con la misma foto) +4
    (la peor -5, Manzagool en la J16, la mejor +5); 21.000 plantillas al
    azar de la liga, +0,16 pts por plantilla y ronda [+0,04, +0,27]; las
    parejas de la liga que ordena distinto, +0,78 pts por decision
    [+0,56, +1,02]. La tarde (J14-J16): ningun once cambia.

    Por eso el exponente es 0,5 y no 1: los dos ganan lo mismo en el
    nuestro, pero con 1 el de las plantillas al azar no sale del cero por
    abajo [-0,04, +0,38], y en la J17 sentaria ademas a Ivan (50 %) por
    Marc Santos con un 4-4-2.

LA REGLA

    Con el interruptor, la participacion se multiplica por P^EXPONENTE
    (raiz de P): 95 % x0,975, 80 % x0,894, 50 % x0,707, 40 % x0,632. Con
    calidad >= 0 la vara nunca sube, al 100 % es la misma y el orden por P
    se mantiene. (Con calidad negativa, que la hay, la vara se acerca a 0:
    lo mismo que apagado, ahi menos participacion ordena mas arriba.) En la
    J17: Cabrera 0,459 -> 0,290 y Javi 0,434 -> 0,388; entra Javi y el
    dibujo sigue siendo el 3-5-2.

    EL 0 % (revision del 16/12/2026)

        Con la marca de EL CERO DE FF (0 % de una pagina de la jornada que
        se alinea) sigue con su 0,05 medido (pesado como un 5 %: ver EL
        SUELO DEL PESO, abajo). SIN la marca (pagina de otra
        jornada, o sin jornada legible, o EL CERO apagado) va con la vara
        en uso en su P, que es 0: igual que apagado va con la de siempre
        en su P (la tabla de banquillo). Asi queda donde lo pone apagado:
        detras de cualquiera de su escalon con P > 0, y por delante de
        quien no tiene pronostico (`suelo_sin_pronostico`). Con EL CERO en
        juego (como en produccion) ya no va a 0: pesa como un 5 %, con su
        tabla (tercera mirada, abajo).

        Antes de la revision ese 0 % se dejaba con la tabla, y como a los
        demas se les multiplicaba por raiz de P, un Clave al 0 % viejo
        (0,50) adelantaba a uno al 40 % de esta jornada (0,70 x 0,632 =
        0,44): el orden al reves que apagado. Paso en tableros de verdad
        (Cabrera el 04/12, Ramon y Dani Lorenzo el 07/12, Abde y Ramon el
        12/12, de 10 a 26 en la liga). Lo otro que se miro, dejar la vara
        de siempre a TODO dato de otra jornada, no lo arregla (el 0 % viejo
        se queda en 0,50) y pone a cualquier dato viejo por delante de uno
        de esta jornada (un 70 % viejo, 0,85, delante de un 80 %, 0,80).
        El dato viejo es lo mejor que hay (`futbolfantasy_provider`, LA
        JORNADA DE CADA PAGINA: error 11,0 contra 16,7), y se lee con la
        misma vara que los demas.

        LO QUE CUESTA (repetido con los 140 tableros de verdad del 04/12
        al 16/12, la vara de produccion y el interruptor): cambia el once
        en DOS vueltas mas que antes de la revision, las de las 23:11 del
        04/12 y la 01:13 del 05/12, con las 20 paginas aun de la J15:
        Cabrera (0 % de la confirmada de la J15) fuera y Ramon (40 %)
        dentro, 4-4-2. Es la decision que el parche del cero (05/12) no
        quiso tomar con el 0,05. Desde las 08:12 del 05/12, con las paginas
        de la J16, el once vuelve a ser el de apagado, y el de la J16
        (5-3-2 con Cabrera) fue el mejor a toro pasado. La prueba hacia
        atras (foto de la mañana del saque) no cambia: 380 contra 381.

    EL SUELO DEL PESO (segunda revision, 17/12/2026)

        Con EL CERO DE FF en juego (`el_cero_de_ff`, como en produccion),
        el 0 % con la marca se quedaba con su 0,05 entero mientras a los
        demas se les multiplicaba por raiz de P. Un Reserva al 5 % (0,126 x
        0,224 = 0,028) quedaba DETRAS de un 0 % de su escalon (0,05), y en
        el once del 15/12 con Javi lesionado y Cabrera (Clave) al 0 % de
        esta jornada, Cabrera (0,0328) le quitaba el tercer central a Marc
        Santos (Reserva, 5 %: 0,0127); apagado, al reves (0,0567). Era
        empezar con quien FF dice que no sale (juega el 5,1 %) por delante
        de uno al 5 %, y el orden contrario al de apagado que esta regla
        promete.

        Ahora el 0 % con la marca pesa como lo que juega, un 5 %
        (`PARTICIPACION_AL_CERO_DE_FF`): 0,05 x raiz de 0,05 = 0,011. Y
        nadie con P > 0 pesa menos: su P en el peso es max(P; 0,05). Hasta
        el 5 % el peso es el mismo para todos (x0,224), asi que entre el 0
        % con la marca y cualquiera hasta el 5 %, de su escalon o de otro,
        el orden es el de apagado; de ahi para arriba, raiz de P como
        antes. Sin el cero en juego, lo de antes. La prueba hacia atras
        (380 contra 381, rivales 1.057 contra 1.061) y la repeticion de los
        199 tableros de verdad del 23/11 al 16/12 salen iguales: ningun
        once cambia.

        LOS DOS CEROS (tercera mirada, 18/12/2026). Con el suelo, el 0 %
        SIN la marca seguia a 0 mientras el de esta jornada pesaba 0,05 x
        0,224: un Clave al 0 % de una pagina vieja (apagado 0,50) quedaba
        DETRAS de uno al 0 % de esta jornada (apagado 0,05), el orden al
        reves que apagado. En el once del 15/12 con Marc Santos lesionado,
        Cabrera (0 % de esta jornada, 0,0073) le quitaba el tercer central
        a Kike Salas (0 % de la J16, 0); apagado, Kike (0,3547 contra
        0,0328). Las paginas viejas al 0 % conviven con las nuevas
        mientras FF actualiza equipo a equipo (ver EL 0 %, arriba).

        Ahora, con el suelo, el 0 % sin la marca pesa tambien como un 5 %,
        con su tabla: 0,50 x 0,224 = 0,112 un Clave, detras de uno de su
        escalon al 1 % (0,113) y al 40 % (0,44). La regla con el suelo
        queda en una linea: la vara de apagado por max(P; 0,05)^k, para
        todos los que tienen P. Hasta el 5 % (los dos 0 % incluidos) el
        orden es el de apagado con cualquier escalon y calidad; con
        calidad > 0, nadie adelanta a quien apagado va delante con una P
        mayor o igual que la suya. Con calidad negativa (puntos por partido
        < 0) acercar a 0 favorece al de menos P, con el cero o sin el: un
        Descarte al 0 % de esta jornada (-0,5) adelanta a uno al 20 %
        (-0,1), como uno al 5 % (-0,5) al del 20 % sin el cero; apagado, al
        reves. Repetido el 18/12: la prueba hacia atras sale igual (380
        contra 381, rivales 1.057 contra 1.061) y los 140 tableros de
        verdad del 04/12 al 16/12 (los de EL 0 %, con la marca de cada
        pagina) dan los mismos onces que antes de esta mirada.

    La regla del Dios no cambia (su bono va aparte). La tabla de banquillo
    y la escalera NO se tocan.

Apagado, el monitor llama a `build_lineup` como siempre (ni se pasa el
argumento) y la vara es la de siempre, byte a byte. Nunca lanza: si no se
puede saber, apagado.
"""

from __future__ import annotations

import os


ENV = "BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD"          # APAGADO

ENCENDIDO = frozenset({"1", "true", "si", "yes"})

# El exponente de P (raiz de P). Ver el docstring: medido, no a ojo.
EXPONENTE = 0.5


def activa() -> bool:
    """`BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD`, leido al llamarse. Nunca
    lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in ENCENDIDO
    except Exception:                               # noqa: BLE001
        return False


def argumentos_del_once() -> dict:
    """
    Lo que el once que se escribe le pasa a `build_lineup`. Vacio apagado:
    la llamada de siempre. Nunca lanza.
    """

    try:
        return {"pesa_la_titularidad": True} if activa() else {}

    except Exception:                               # noqa: BLE001
        return {}
