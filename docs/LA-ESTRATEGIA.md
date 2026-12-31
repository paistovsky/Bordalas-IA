# La estrategia para lo que queda de liga (jue 31/12/2026, 01:00)

Hecha con 5 medidas, 3 planes, un juez y un verificador en contra. Esta es
la versión con las correcciones del verificador. Las cifras marcadas como
«estimación» son cuentas propias, no datos de Biwenger.

## Dónde estamos

- Tras la J17: Pollo 1.002, Luismi 928, **Pepe 907**, Manzagool 840, Mex 804.
- Últimas 8 jornadas: Pollo 61,8 por jornada, Luismi 61,1, Manzagool 59,6,
  Mex 58,5 y Pepe 57,5.
- Quedan la J18 a la J38 y la parte 2 de la J23 (dom 07/02).
  - Ese día puntúa el once guardado del 02/12. Nosotros tenemos ahí 9
    jugadores por jugar (~45 pts) y Pollo unos 3. Estimación.
  - Los que ya no son nuestros siguen puntuando (medido en la J8).
  - Con eso, el hueco real con Pollo baja a ~65 y a Luismi le sacaríamos
    ~15. Estimación.
- El once ya saca el 98 % de lo que da la plantilla. Alinear mejor da como
  mucho +1 por jornada. **Lo que falla es la plantilla.**
  - En el medio perdemos 3,2 pts por jornada con Pollo y 8,3 con Luismi.
  - En el tercer defensa perdemos 3,0 con Pollo.
- Caja: 1,92 M. Patrimonio: 81 M, frente a 149 M de Pollo y 133 M de
  Luismi. No vamos a ganar con dinero: hay que pasar el dinero parado del
  banquillo a titulares que puntúen.

## El objetivo

| Mejora por jornada | P(1.º) | P(top 2) |
|---|---|---|
| Sin mejorar | ~1 % | 16–66 %, y hasta un 36 % de acabar 4.º o peor |
| +4 | 13–17 % | 62–94 % |
| +7 (~65 por jornada) | 45–50 % | — |

Fuente: Monte Carlo de la remontada (mc_r.py). Los rangos van de la forma
de las últimas 8 jornadas a la de toda la temporada.

- **Realista: ser 2.º.** Hace falta mejorar unos +4 por jornada.
- **Máximo: ser 1.º.** Hace falta llegar a +7, o que Pollo afloje.
- Cuatro mejoras de plantilla suman unos +7 (estimación con puntos reales
  de las últimas 5):

| Mejora | Ganancia por jornada |
|---|---|
| Quagliata por Javi | +1,3 |
| Un medio por Guido | +1,9 |
| Suazo por Quagliata (J21) | +2,2 |
| Un segundo medio por Iván (J20) | +1,2 |

**Hitos y modo de juego:**

| Hito | Objetivo | Si vamos bien | Si vamos regular | Si vamos mal |
|---|---|---|---|---|
| J18 | 58 o más | — | — | — |
| J19–J21 | 60 o más de media | — | — | — |
| J22 (31/01; se revisa el mar 02/02) | — | A ≤ 84 de Pollo: seguimos | A 85–119: último empujón | A ≥ 120: modo plata (primas ≤ 6 %) |
| J28 (14/03; se revisa el mar 16/03) | — | A < 45: normal | A 45–90 y con ≥ 20 sobre el 3.º: asalto | Si no: plata |
| J33 (se revisa el mar 20/04) | — | A < 25: normal | A 25–60: asalto | A > 60: plata |

## Las reglas

1. **Caja:** saldo − pujas ≥ 1 M en el primer partido de cada jornada,
   también el 07/02. Solo cuentan las ofertas que ya están en la mano.
2. **Una compra por jornada, y cada compra saca a un titular:**
   - +1 pt por jornada o más sobre el peor titular de defensa o medio, en
     puntos reales de las últimas 5 y con FF ≥ 80;
   - y también +1 sobre el mejor recambio que ya tenemos en ese puesto
     (en el medio, Guridi: 4,0 por jornada). Si no, la mejora ya está en
     casa. Así se descartó a Antonio Blanco el 31/12 (4,0, igual que Guridi);
   - mejor si es de un club que juega el 07/02;
   - no se fichan porteros ni delanteros.
3. **El sustituido solo se vende con el relevo ya en casa:** su `si_esta`
   es el id del fichaje, nunca un jugador fijo de la plantilla. Excepción:
   que haga falta para el colchón de 1 M.
4. **Pujas:**
   - sin rival, precio + 9.900;
   - si Pollo, Luismi o Manzagool van a por lo mismo (1–6 M), +10–13 %;
   - una mejora de +2 o más, hasta +18 %.
5. **Sin rescates:** no se le compra a Pollo ni a Luismi mientras estén en
   rojo. A Manzagool, sí.
6. **Ni un euro muerto:** se vende al suplente con menos de 16 puntos en 4
   jornadas, salvo que sea el único recambio de su línea.
7. **Plantilla mínima de 13**, con un defensa y un medio de recambio. Yamal
   no se vende nunca. Herrera se queda de portero de recambio.
8. **Avisos y encendidos:**
   - antes de vender a alguien de «conservar», aviso al dueño con nombre,
     precio y hora, 6 h antes;
   - una pieza al día, solo martes o miércoles, y se juzga con puntos
     reales;
   - Roberto solo sale con permiso del dueño.

## El plan de mercado

**J18 (hasta el sáb 02/01 a las 13:59; orden escrita el 31/12 a las 00:55)**

- **Hinojo** (defensa suplente, FF 50): VENDIDO a la 01:07 por 1.206.900.
- **Quagliata** (defensa del Deportivo, 2,08 M y subiendo, 5,4 pts por
  jornada en las últimas 5, FF 90):
  - puja de 2.349.900 hecha en la vuelta de la 01:07;
  - se resuelve hoy jueves a las 07:00.
- **Quagliata: GANADO** el jue 31/12 a las 07:00 por 2.349.900.
- **Javi:** se cobra el jueves por la mañana (oferta de 1.382.800, suelo
  1.280.000).
  - Está en conservar: el dueño ya tiene el aviso del 23/12 y del 31/12.
  - El motor viejo lo publicó a la 01:07 (1.670.000). Por eso vuelve a
    proteger hasta las 08:30 del jueves, cuando se sepa si llega
    Quagliata. Si llega, sale de proteger y la orden cobra la oferta del
    jueves.
- **Caja el sábado:** ~2,1 M si llega Quagliata y ~3,1 M si no.
- No se compra nada más antes del sáb a las 14:07.

**J19 (del sáb 02/01 14:07 al jue 07/01 04:45): un medio, por Guido**

- Tiene que superar a Guridi: 5,0 o más por jornada en las últimas 5 y
  FF ≥ 80 (regla 2).

- **Candidatos del Computer** (topes):
  - Unai López o Moriba, 3,79 M;
  - Canales, 5,49 M;
  - Sancet, 7,39 M;
  - o cualquier medio que cumpla la regla 2.
- Cada uno sale ~1 de cada 10 días (74 días de mercado). Con 4 nombres hay
  ~40 % de que salga alguno antes de la J19. Por eso se mira cada mañana
  la lista completa del Computer, no solo los nombres.
- **Guido** se vende con `si_esta` = el medio nuevo, con aviso al dueño.
- **Lago** se vende después de jugar la J18, con `si_esta` 40952
  (Quagliata). Abde vuelve de la sanción y queda de defensa de recambio.
- **Presupuesto** (estimación):
  - caja del martes (~4,1 M con premio y racha) − 1 M de colchón;
  - más lo que se cobre por Guido;
  - llega para Unai, Moriba o Canales. Para Sancet hace falta también lo
    de Lago.

**J20 (del mar 12/01 al jue 14/01 04:45): segundo medio, por Iván**

- Del Computer, de 3 a 5 M, con la regla 2. Si no sale ninguno, no se
  ficha.
- De la Fuente solo si sale en el Computer: gana en la temporada (5,35
  frente a 4,1), no en las últimas 5.

**J21 (del mar 19/01 al ~vie 22/01): Suazo, con la V8**

- Suazo (de Manzagool, 4,73 M, 7,6 pts por jornada en las últimas 5) es el
  único defensa claro.
- El dueño prefiere no hacer ofertas a mano (31/12): llega con la pieza de
  ofertas a mánagers de la V8, que se enciende el mar 19/01.
- Sale Quagliata o el peor defensa titular, con `si_esta` = Suazo.

**J22 y después:**

- Pape Gueye (9,98 M y subiendo +124 k por día) solo si su precio cabe en
  la caja libre menos 1 M y la pieza de ofertas a mánagers ya está
  encendida. Hoy no cabe.

**Después:**

- Una mejora cada 2–3 semanas.
- Desde la J33, modo «gastar todo».

## La hoja de ruta de Pepe (una versión cada martes)

**Construcción** (del jue 31/12 al dom 03/01; el lun 04/01, cierre de la
J18, no se construye): las piezas de la V8.

| Versión | Qué lleva (todo nace apagado) |
|---|---|
| V7, mar 05/01 | Motor viejo que mira el plazo, FF visible, panel si cae la vuelta y «Pepe/1.0» |
| V8, mar 12/01 | Un solo login con freno ante 403/429; la orden oferta a mánagers (con plazo, retirada sola y nunca a un rival en rojo); alarma de la racha; marcador de la remontada |
| V9, mar 19/01 | El escáner de mejoras (la sombra de la mejora ampliada, solo mira); la puja según el rival y el once con casa y fuera (en sombra); el panel web pinta el freno de Biwenger y se sube a Cloudflare aunque caiga el paso del panel |
| V10, mar 26/01 | La venta con prima (+3 % salvo plazo o lesión). Se construye el sáb 23/01 o el lun 25/01 |
| V11, mar 02/02 | Los modos por hito: remontada, asalto y plata |
| V12, mar 09/02 y cada martes | Revisión de la J23-2 con puntos reales y 2–4 piezas nuevas por versión |

**Encendidos** (uno por día, martes o miércoles, con prueba hacia atrás en
puntos reales):

| Fecha | Qué se enciende |
|---|---|
| mar 05/01 | MOTOR_VIEJO_MIRA_EL_PLAZO, y la orden se renueva hasta el 16/03 |
| mié 06/01 | CONSERVAR_SE_RESPETA |
| mar 12/01 | FF_SE_VE_SI_FALLA |
| mié 13/01 | UN_SOLO_LOGIN (tal cual: con un 403 el paso del panel cae en rojo y el panel de Cloudflare se queda en la última vuelta buena, como hoy con un 403 al entrar; el aviso en el panel web llega con la V9) |
| mar 19/01 | LA_ORDEN_OFERTA_A_MANAGERS |
| mié 20/01 | El escáner en sombra |
| mar 26/01 | LA_FASE_DE_LA_J23 (obligatorio antes del 31/01; respaldo el mié 27/01) |
| mié 27/01 | LA_ALARMA_DE_LA_RACHA |
| mar 02/02 | LA_PUJA_SEGUN_EL_RIVAL |
| mié 03/02 | EL_CALENDARIO_EN_EL_ONCE |
| mar 09/02 | EL_ONCE_PESA_CASA_Y_FUERA |
| mié 10/02 | PANEL_SI_CAE_LA_VUELTA |

## Cuándo cambiamos de plan

- **Si perdemos a Quagliata:** no pasó (ganado el 31/12 por 2.349.900).
- **Si Yamal o Iglesias ven la quinta amarilla en la J18:** Guridi y Abde
  se quedan de recambio para la J19.
- **Si Roberto se va al Everton:** se le pide permiso al dueño para
  venderlo antes de que salga de LaLiga.
- **Si un martes la caja proyectada no llega a 1 M:** se cancelan las
  pujas.
- **Si los fichados rinden menos que los vendidos dos jornadas seguidas:**
  se para y se revisa.
- **En cada hito** (J22, J28, J33): el modo que toque, según la tabla de
  arriba.

## Riesgos

- La ventaja de la J23-2 es una estimación. Si falla, el hueco con Pollo
  vuelve a ~95.
- El Computer es azar: cada candidato sale ~1 de cada 10 días.
- Un 0 por caja cuesta ~57 puntos y ~1,7 M. Una oferta a mano no se retira
  sola.
- Apercibidos: Yamal, Iglesias, Quagliata y Suazo. Suazo sería el 5.º
  sevillista, y el Sevilla tiene Athletic, Betis y Madrid en la J22–J25.
- Pollo tiene 149 M para seguir mejorando.
- Un bloqueo de Biwenger nos deja sin pujas y sin racha. Por eso va primero
  «un solo login».
