# EL PARTE DE LA PLANTILLA

Cada dia a las 18:37 de Madrid, un veredicto por jugador para la proxima
jornada. Lo pidio el dueno el 24/10, despues de que Jonny no jugara en la
J10 y nos dejara un 0 sin recambio: «This analysis should be done daily on
each player». El dia mas reciente arriba; se guardan 14 dias.

Veredictos: TITULAR / DUDA / SUPLENTE (perdio el puesto) / LESIONADO /
SANCIONADO / DESCARTADO. «Perdio el puesto» solo con pruebas: dos
suplencias seguidas estando sano, o lo dice el entrenador.

## LA LISTA DE OBJETIVOS (25/10, del «mejor equipo posible»)

Libres que suben el once si el Computer los saca. Se miran CADA MANANA en
la supervision de las 08:22 (mercado del Computer del dia). Si sale uno: se
compara con el peor de su puesto, se escribe `fichar` + `vender_si_ficha`
(el que sale, con su propio `si_esta`, y solo cuando el nuevo ya es
nuestro), con un esceptico antes, y nunca una J que empiece en rojo. NO se
deja una orden esperando a un jugador que no esta en el mercado: la mejora
resta la puja entera si un dia lee el mercado vacio (la_mejora_del_once.py,
caja de la jornada) y puede entrar en modo deficit.

**02/11, el dueno:** Roberto NO se vende de momento (oferta de 7.474.000,
caduca el mie 07:00: no se acepta). Sale cuando entre Fer Nino, Zabiri u
otro delantero titular que este dando buenos puntos (Adrian Nino sigue
siendo el de mejor forma: 8, 11, 10, 10, 2). Raphinha seria ideal, pero no
hay caja y habra competencia.

| Objetivo | Puesto | Precio 25/10 | Por quien | Puja | Nota |
|---|---|---|---|---|---|
| ~~Adrian Nino (Malaga)~~ **PERDIDO el 04/11: es de Manzagool (5.142.300, +17,4 %)** | DEL | 2,93 M, +340 k/dia (02/11: 4,21 M, +170 k) | Roberto Fernandez | +25-35 % (sube mucho; rivales +7/+41 %), tope 4,8 M | 2 titularidades, 4 goles en 6; el hueco entre los dos baja ~0,4 M al dia: es de esta semana. 02/11: 52 pts en 7, 5 goles (un 33 % de acierto que no va a durar); el MEJOR RELEVO si sale en el Computer (J12 en casa contra el Racing, ~6,6 pts) |
| Juan Iglesias (Sevilla) | DEF | 3,62 M | Sergi Cardona | +8-10 % | 9 de 9 titular, FF 90. **NUESTRO** desde el 01/11 (3.769.900; entra por Gaya en la mejora) |
| Ndukwe (Levante) | DEF | 1,07 M | Sergi Cardona | +12 % | gano el puesto a Mandi |
| Remiro (Real Sociedad) | POR | 3,72 M | Gulacsi | +5-8 % | 6,0 pts/partido, 8 de 9 |
| Exposito (Espanyol) | MED | 4,47 M | el peor medio | +5-8 % | lo vendimos el 23/10 por Boye |
| ~~Agoume (Sevilla)~~ **PERDIDO el 22/11: es de Pollo17 (4.080.000, +0,2 %). Estuvo en el Computer todo el sab 21/11 a 4,06 M y no lo vi en la supervision; la mejora lo freno por «no sube» (+10 k) y por la confirmada de la J13** | MED | 3,36 M | el peor medio | +5-8 % | 9 de 9 titular |
| Ivan Martin (Racing) | MED | 2,76 M | el peor medio | +5-8 % | FF 90. **NUESTRO** desde el 02/11 (2.779.900; sale Pablo Ibanez) |
| ~~Zabiri (Racing)~~ **PERDIDO el 03/12: es de Pollo17 (14.787.000, +32,3 %; nosotros 13.419.900, +20 %, segundos; Luismi 13.231.000)** | DEL | 7,54 M (02/11: 7,98 M, +20 k) | Roberto Fernandez | +10-20 % | 77 pts en 11 (ult. 5: 0, 11, 3, 9, 2); APERCIBIDO hoy; solo en el parón (09-19/11), si no esta apercibido y la caja lo paga **02/12: en el Computer a 11,18 M (+220 k/dia, 117 pts en 14, FF 95 %, apercibido). Fichar a 13.419.900 (+20,0 %; subida a las 12:35); si llega, salen Roberto, Javi Rodriguez y Ramon. Se resuelve el jue 03/12 07:00.** **02/12 tarde: golpe en el tobillo en el entrenamiento (FF: contusion, disponible para la J15, 95 %).** |
| Fer Nino (Elche) | DEL | 02/11: 6,37 M, +20 k | Roberto Fernandez | +10-15 % | 70 pts en 11 (ult. 5: 3, 7, 3, 2, 17), iguala a Roberto (69) y cuesta ~0,8 M menos; anadido por el dueno el 02/11. Ojeador 02/11: 4,1 pts por jornada J12-J17 (Roberto 4,6): el peor de los tres 02/12: en el Computer a 4,48 M y bajando; 77 pts en 14 (5,5/partido): no mejora a Boye (6,5) ni a Roberto (6,14). No se puja. **02/12 19:15: en `no_pujar` hasta el jue 08:22 (la mejora lo cogeria si Boye baja del 47 %).** **03/12 08:35: fuera de `no_pujar`.** |
| Brugue (Levante) | DEL | 02/11: 4,83 M, plano | Roberto Fernandez | tope 4,9 M | **03/11: Pollo lo vendio al Computer (5.044.800): libre otra vez; puede salir en el mercado.** 69 pts en 10, pero 52 en 5 en casa y 17 en 5 fuera; no tira penaltis. Lo anuncia **Pollo17** a 5,22 M (hasta el mie 04/11 08:28). 02/11: NO se le oferta a Pollo (ver la bitacora del 02/11 22:30). Se mira en el paron: si sale al Computer, si Roberto pierde el puesto con Sarabia o si puntua fuera |
| **UN MEDIO TITULAR (cualquiera; regla R1 del 03/12, AJUSTADA el 04/12)** | MED | hasta 4,5 M | Dani Lorenzo (40-50 %) / Ramon (40 %) | **+3 % sobre su precio** (Luismi se llevo el 04/12 a Soler +1,3 % y a Ceballos +0,0 %: con +3 % se le gana en los que no suben; si el medio SUBE, +6-8 %) | **Estudio de puntos J1-J14:** nuestros medios hacen 4,0 por plaza (Luismi 6,8); un medio titular de >=4 pts/partido da ~+1,5/jornada frente a Dani. **Criterios (ajustados el 04/12 por orden del dueno: «nos quitan los medios»): >=4,0 pts/partido con >=5 partidos jugados, titular habitual (FF >=70 para su proxima jornada o >=80 % de los partidos de titular), precio <=4,5 M; da IGUAL que baje unos dias** (Luismi compra medios que bajan para puntuar). **SOLO CON CAJA** mientras haya un aplazado o una jornada a menos de 64 h (saldo - pujas vivas >= puja). Sale el peor medio (Ramon o Dani) con su `si_esta`, cuando el nuevo ya sea nuestro. Se mira CADA MANANA en la supervision y se puja ESE MISMO DIA. |
| **Raphinha (Barcelona)** | DEL | 02/11: 24,72 M | Roberto Fernandez y Boye | ~29 M (+15-20 %) | **OBJETIVO PRINCIPAL: OPERACION RAPHINHA (02/11).** 144 pts en 10. Hucha desde el mar 10/11 (objetivo 16 M). Si sale al mercado del Computer: AVISAR y hacer la cuenta ese mismo dia (ver la bitacora del 02/11 18:05) |

Ventanas de la J12 (vie 06/11 21:00): la mejora y la orden con venta
emparejada pujan hasta la vuelta del jue 05/11 04:50 (40 h). Despues, solo
lo que pague la caja entera.

## 04/12/2026, 19:00 de Madrid (J15 HOY 21:00; Yamal lesionado)

Datos de Pepe (vuelta de las 18:07) y FF (18:40); 3 lectores y un esceptico.
Saldo 5.908.249; puja de la rendija por Tarrega (Valencia, DEF, 2.209.543,
sab 07:00): saldo - pujas **+3.698.706**. Once guardado por Pepe: **5-3-2**
sin Yamal (Biwenger ya 'injured').
- POR: Remiro TITULAR 90 (sab 18:30 en Villarreal; convocado).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES (lun 21:00; reservados
  en la Copa); Cabrera TITULAR 90 (HOY 21:00; 6 de 6 periodicos); Javi
  Rodriguez TITULAR 75 (sab 21:00 en el Camp Nou; convocado); Marc Santos
  TITULAR 90 (sab 16:15; convocado).
- MED: Olasagasti 90 e Ivan 80 TITULARES (convocados); **Dani DUDA 40** (baja:
  jugo 90' en la Copa con los suplentes); Ramon SUPLENTE 40.
- DEL: Roberto TITULAR 85 y **Boye TITULAR 75** (HOY 21:00; convocado; la
  prensa los pone a los dos); Yamal LESIONADO 0.
- Tarrega (puja): TITULAR 85 (dom 18:30 en Getafe).
**El esceptico: el 5-3-2 es el mejor** (4-4-2 con Ramon empata o pierde por
poco; 5-4-1 pierde 0,5-0,8). **Hecho: nada.** A las 20:12, con el acta del
Alaves-Espanyol: Boye/Roberto suplentes -> no se toca; fuera del acta ->
5-4-1 con Ramon; Cabrera suplente o fuera -> 4-4-2 con Ramon. Para la J16:
Iglesias apercibido (una amarilla el lunes y fuera); el umbral de Javi
frente a Ramon esta entre el 38 y el 67 % segun el modelo (no el 31 %).

## 03/12/2026, 19:05 de Madrid (J15 vie 04/12 21:00; YAMAL LESIONADO hasta despues de Navidad)

Datos de Pepe (vuelta de las 18:07) y FF (18:40-19:00); 3 lectores, recambio,
«que hace Pepe solo» y un esceptico. 13 en plantilla. Saldo **5.908.249**
(+510.000: el premio de la J23 adelantada); puja viva de la rendija por
Boyomo (1.493.924, vie 07:00): saldo - pujas **+4.414.325**.
- **YAMAL LESIONADO 0**: parte oficial del Barca (03/12 14:42), biceps
  femoral del muslo derecho; vuelve a entrenar despues del paron navideno.
  Se pierde J15 (Celta), J16 (Malaga) y J17 (Real Sociedad). **Biwenger aun
  'ok'** y el monitor lo deja en el once (vara Dios, KEEP_LINEUP): si no lo
  marca antes de la vuelta del vie 20:07, el dueno pone a mano el 5-3-2
  entre el final de esa vuelta y las 20:45, sin vuelta extra despues.
- POR: Remiro TITULAR 90 (sab 18:30 en Villarreal; Matarazzo lo respalda).
- DEF: Kike 95 e Iglesias 95 (apercibido, lo dice su entrenador) TITULARES
  (suplentes en la Copa de hoy); Cabrera 90 TITULAR (vie 21:00); Javi
  Rodriguez TITULAR 75 (FF 80; sube); Marc Santos TITULAR 90 (sab 16:15).
- MED: Olasagasti 90 e Ivan 80 TITULARES; Dani DUDA 50; Ramon SUPLENTE 40.
- DEL: Roberto 80 TITULAR; **Boye TITULAR 70** (sube: FF 50 -> 70 a las
  17:28, con Toni Martinez en la previa).
- Boyomo (puja de la rendija): TITULAR 70 (dom 14:00 con el Elche).
**Once para la J15 sin Yamal: 5-3-2** Remiro; Kike, Iglesias, Cabrera,
Javi, Marc Santos; Olasagasti, Ivan, Dani; Roberto, Boye (~45,5 esperados,
+3,2 sobre el 4-3-3 con Yamal a 0). Si Boye NO esta convocado: 5-4-1 con
Ramon. **No se ficha:** Fer Nino (4,44 M, FF 70, baja 30 dias) no cabe con
Boyomo viva y resta frente a Marc; Soler (4,79 M) pasa el tope de la R1.
**Hecho:** el aviso del vie 20:12 (comprobar el once y avisar al dueno).

## 02/12/2026, 19:15 de Madrid (J23 adelantada en juego HOY; J15 vie 04/12 21:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de hoy, 18:40-19:00); 3
lectores, recambio, «que hace Pepe solo» y un esceptico. 13 en plantilla.
Saldo **5.398.249**, sin pujas vivas a las 19:00; la de Zabiri (13.419.900)
sale desde las 19:07 y se resuelve el jue 07:00.
- **J23 de hoy:** Remiro TITULAR 100 (**once confirmado** contra el Madrid,
  Marrero suplente; J15 en Villarreal sab 18:30, FF sin dato aun, ~90
  nuestro); Yamal TITULAR 95 (once de Flick ensayado; sale a las 20:30; J15
  con el Celta sab 21:00, FF 90).
- DEF: Kike 95 e Iglesias 95 TITULARES (lun 07/12 con el Malaga; los dos
  entrenan; **Iglesias apercibido: lo dice su entrenador**, una amarilla y
  fuera de la J16); Cabrera 90 TITULAR (vie 21:00 en Vitoria; Sarabia avisa
  de cambios para el viernes); **Javi Rodriguez DUDA: FF 70 (igual), JP ~50
  (pelea con Alvaro Nunez y Caceres); el 60 es nuestro**; convocado para la
  Copa de hoy en A Lomba (si juega 90', peor); baja 120 k; Marc Santos 90
  TITULAR (sab 16:15 en Vallecas; reservado en Copa; Manu Sanchez y Toljan
  lesionados).
- MED: Olasagasti 90 e Ivan 80 TITULARES (los dos reservados en Copa);
  **Dani DUDA 50: FF lo pone en el banquillo de su once probable** (3.er
  suplente; salio al descanso en la J14); Ramon SUPLENTE 40 (sigue la
  correccion a Revulsivo hasta el 19/12). Pista: el once del Malaga en la
  Copa del jue 21:00 en Coria.
- DEL: Roberto 80 TITULAR («principal candidato a continuar»; tira los
  penaltis); **Boye DUDA 50: sano, marco en la Copa (entro en el 57), pero
  FF da Boye 50 / Mariano 50 para el otro puesto junto a Toni Martinez**;
  es el primer partido de la J15 (vie 21:00).
- **Zabiri (la puja): golpe en el tobillo en el entrenamiento de hoy**
  (choque con Arana; se retiro antes de acabar). FF: «Contusion en el
  tobillo - Disponible para la jornada 15», 95 %, riesgo bajo; Biwenger
  'warned'. Si Biwenger lo pasa a duda o lesionado antes del jue 04:50, la
  orden retira la puja sola. Su proximo entrenamiento (jue 11:00) es despues
  de que se resuelva.
**Huecos de la J15:** sin Zabiri, el medio (Dani 50, detras solo Ramon
40). Con Zabiri (11 justos, sin banquillo): medio (Dani) y delantera (Boye
50; Zabiri tocado). Recambios del Computer de hoy: Soler (Real Sociedad,
MED, 4,85 M, bajando) no cabe con Zabiri (-4,05 M en la J15); Fer Nino no
mejora a Boye. **No se puja por nadie.**
**Hecho:** Fer Nino a `no_pujar` hasta el jue 08:22: con Boye al 47 % o
menos, la mejora pujaria 4.529.900 por el y con Zabiri la caja del jue
quedaria en -12,55 M. **Antes del vie 20:45** (no con la J15 empezada):
Marc por Javi si FF baja a Javi; si Boye sale suplente (once del Alaves,
vie ~20:00), 5-3-2 o 4-4-2. Sin Zabiri, buscar un medio titular en el
mercado del jue con la caja. Cobro de Roberto, Javi y Ramon: **jue 07:15**
(ya estan publicados), no el viernes.

## 01/12/2026, 18:45 de Madrid (J23 adelantada MANANA mie 02/12 19:00; J15 vie 04/12 21:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de hoy, 18:40). 13 en
plantilla (Zubeldia vendido por el parte, lun 00:12, 890.000). Saldo
**5.398.249** sin pujas vivas (+1,59 M desde la manana: el premio de la
J14). Pollo aun en -65.863 para el control de manana a las 19:00.
- **Adelantado (mie 02/12):** Remiro TITULAR 99 (previa de FF; Real
  Sociedad-Real Madrid 19:00; Aramburu fuera); Yamal TITULAR 95 (Barca-
  Atletico 21:30; Flick solo cambia a Rodri). Los dos en el once guardado.
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES (lun 07/12 con el
  Malaga); Cabrera 90 TITULAR (vie 04/12 21:00 en Vitoria); Javi Rodriguez
  70 (J15 en el Camp Nou; baja 100 k hoy); Marc Santos 90 (sab 05/12 en
  Vallecas; +50 k).
- MED: Olasagasti 90 e Ivan 80 TITULARES; **Dani DUDA 50**; Ramon SUPLENTE 40.
- DEL: Roberto 80 TITULAR (0-0 con el Getafe; Sarabia «anuncia cambios»
  para la Copa); **Boye 50: recuperado del virus y convocado para la Copa**
  (vuelve a contar para la J15 contra el Espanyol).
**Hecho: nada.** Mercado del Computer de hoy sin un medio que sirva (Gavi
30 % en el Barca, Oscar Valentin bajando). El medio de la J15 lo mira la
mejora del once (ventana de 40 h desde el mie 05:00); caja de sobra (5,4 M).

## 30/11/2026, 18:45 de Madrid (J14 acaba HOY 21:00; J23 adelantada mie 02/12 19:00; J15 vie 04/12 21:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de hoy, 18:40). 14 en
plantilla: entra **Marc Santos** (ganado hoy, 309.900; FF 90 %, vale
310.000, +40 k/dia). Saldo 2.918.249 sin pujas vivas (incluye el premio de
racha de 250.000). J14: 40 pts con Cabrera y Roberto por jugar.
- **Adelantado (mie 02/12, Real Sociedad-Real Madrid 19:00 y Barca-Atletico
  21:30):** Remiro TITULAR 70 (-4 en el 2-4 con el Sevilla; «Remiro encuentra
  en Matarazzo su ultimo defensor»; Aramburu sancionado para el miercoles);
  **Zubeldia DUDA 50: enfermo el dom, «al margen» hoy, Biwenger lo marca
  lesionado**; Yamal TITULAR 95 (16 pts en Riazor).
- DEF: Kike 95 y Iglesias 95 (apercibido) TITULARES (J15: lun 07/12 con el
  Malaga); Cabrera 90 TITULAR (HOY 21:00); Javi Rodriguez TITULAR 70 (vuelve
  a 70 tras el 0 % del dom); Marc Santos 90 (J15: sab 05/12 en Vallecas).
- MED: Olasagasti 90 e Ivan 80 TITULARES; **Dani DUDA 50**; Ramon SUPLENTE 40
  (Revulsivo). **Corona ratifica a Funes:** sigue el entrenador, sigue la
  correccion de Ramon.
- DEL: Roberto 90 TITULAR (HOY 21:00); **Boye: no jugo en el Bernabeu por un
  virus** (Alaves, hoy 14:07), no por perder el puesto: DUDA 50 hasta que
  entrene; J15 vie 04/12 21:00 con el Espanyol.
**Hecho: nada.** El adelantado lo lleva el turno del gestor del mie (10:52)
y el cierre de la J23 (10:45): si Zubeldia no se recupera, no debe estar en
el once del miercoles. El medio de la J15 sigue flojo (Dani 50, Ramon 40):
se mira el mercado del mar 01/12.

## 29/11/2026, 18:45 de Madrid (J14 acaba el lun 30/11; J23 adelantada mie 02/12 19:00; J15 vie 04/12 21:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de hoy, 18:40). 13 en
plantilla. Puja viva por Marc Santos (Levante, DEF, 309.900; lun 07:00): FF
90 %, sano, debuto de titular con 16 anos. Saldo 2.978.149: +2.668.249 para
el adelantado. J14: 17 pts y Yamal aun sin puntuar en Biwenger (1-5 en
Riazor). Semana de Copa (mar-jue): ojo a rotaciones en la J15.
- **Adelantado (mie 02/12):** Remiro TITULAR 80 (hoy 21:00 con el Sevilla;
  mie 19:00 con el Madrid); Zubeldia DUDA 50 (mie 19:00); Yamal TITULAR 100
  (mie 21:30 con el Atletico).
- DEF: Kike 95 y Iglesias 95 (apercibido) TITULARES (hoy 21:00 en Anoeta);
  Cabrera 90 TITULAR (lun 21:00 con el Getafe); **Javi Rodriguez DUDA: 0 %
  en el once confirmado del Celta-Villarreal de hoy** (primera suplencia;
  venia de 70 %).
- MED: Olasagasti 90 e Ivan 80 TITULARES (J15: sab 05/12 en Vallecas y con
  el Depor); **Dani DUDA 50** (-1 en la J14; J15: lun 07/12 en Sevilla);
  Ramon SUPLENTE 40 (Revulsivo desde ayer). **El Malaga ficha a Corona de
  director deportivo y deja en sus manos el futuro de Funes:** si cambia el
  entrenador, se revisa la correccion de Ramon.
- DEL: Roberto 90 TITULAR (lun 21:00); **Boye DUDA 50: no jugo en el 1-2 del
  Bernabeu** (jugo Mariano; «Mariano reabre el debate en la delantera»).
  Primera suplencia: sin correccion todavia. J15: vie 04/12 21:00 con el
  Espanyol.
**Hecho: nada.** En riesgo para la J15: el medio (Dani 50, Ramon 40) y Boye
(50), sin recambio en la plantilla. Hoy en el Computer no hay un medio que
sirva (Moncayola apercibido y bajando; Bernal y Saliba lesionados). Lun y
mar los rivales tienen que vender (Luismi -6,19 M, Manzagool -3,09 M, Pollo
-2,39 M): se mira el mercado del mar 01/12. La mejora del once abre su
ventana de 40 h el mie 05:00.

## 28/11/2026, 18:45 de Madrid (J14 en juego hasta el lun 30/11; J23 adelantada: mie 02/12 19:00)

Datos de Pepe (vuelta de las 18:13) y FF (once confirmado del Malaga-Athletic,
3-4). 13 en plantilla: entra Javi Rodriguez (ganado hoy, 2.369.475). Saldo
2.978.149; puja viva de la cartera por Mamadou Sarr (DEF, 2.519.900; se
resuelve el dom 07:00): +458 k neto aunque se gane, la J23 del miercoles
puntua.
- MED **Ramon Enriquez: SUPLENTE (perdio el puesto).** Segunda suplencia
  seguida estando sano (dom 22/11 en Osasuna y hoy con el Athletic; FF 0 % en
  los dos onces). Funes juega con Merino y Cajuste.
- MED Dani Lorenzo: TITULAR (hoy de inicio).
- El resto, como ayer: Remiro, Kike, Cabrera, Iglesias (apercibido),
  Olasagasti, Ivan, Yamal, Roberto y Boye TITULARES; Javi Rodriguez y
  Zubeldia, banquillo.
Quedan en la J14: Boye (hoy 21:00, en el Bernabeu), Yamal (dom 16:15, en
Riazor), Remiro, Kike e Iglesias (dom 21:00, con el Sevilla), Cabrera y
Roberto (lun 21:00, Espanyol-Getafe). El once de la J14 sigue congelado
(Ramon dentro: no se toca).
**Hecho:** Ramon baja a Revulsivo en `config/correcciones_jerarquia.json`
hasta el 19/12, para que Pepe deje de ponerlo en el once. Quedan cinco
defensas (seis si entra Sarr) y cuatro medios, uno suplente: falta un medio
titular de ~2,5 M como mucho. Se busca desde el mar 01/12. No mas defensas.

## 27/11/2026, 18:45 de Madrid (J14 HOY 21:00, Levante-Racing)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de hoy). 12 en plantilla
(Espi vendido hoy por la cartera, +31.300). Saldo 5.347.624; pujas vivas del
motor viejo por Rosier (1.844.118, FF 60 %) y Javi Rodriguez (2.369.475, FF
70 %): +1,13 M neto, la J14 puntua. Once 3-4-3 = el recomendado, 11/11 «ok»:
- POR Remiro 80 (dom en casa con el Sevilla).
- DEF Kike 95 (+130 k/dia), Cabrera 90, Iglesias 95 (apercibido).
- MED Olasagasti 80 (HOY 21:00), Ivan 80 (HOY 21:00, en Valencia); **Dani 50
  y Ramon 50** (Malaga-Athletic; el Malaga va con 26 y tres bajas, ninguna
  nuestra).
- DEL Yamal 90 (vuelve al grupo el 27/11; ya sin «tocado»), Roberto 90,
  Boye 90 (en el Bernabeu).
Banquillo: Zubeldia 50. **Hecho: nada** (vie; el once se congela a las 21:00).

## 26/11/2026, 18:45 de Madrid (J14 MANANA vie 27/11 21:00; caja 15:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de equipo de hoy). 13 en
plantilla, saldo 3.646.424 sin pujas: la J14 puntua. Once 3-4-3 = el
recomendado. Sin cambios de porcentajes desde el martes:
- POR Remiro 80 (la Real juega hoy en Londres, Conference; el dom en Sevilla).
- DEF Cabrera 90, Iglesias 95 (apercibido), Kike 95 (+110 k/dia); Zubeldia 50.
- MED Olasagasti 80 (vie 21:00 con el Racing, abre la J14; Ratkov con
  molestias en el Levante, no nos afecta); Ivan 80 (Sainz-Maza y Guliashvili
  vuelven a la lista del Racing); **Dani 50 y Ramon 50** (Malaga-Athletic;
  Murillo vuelve a entrenar entero).
- DEL Roberto 90, Boye 90 (en el Bernabeu), Yamal 90 (TOCADO en Biwenger; el
  Barca descansa y Balde es baja, no Yamal).
Banquillo: Zubeldia 50, Espi 15 (revulsivo). **Hecho: nada** (jue: sin
encendidos; la mejora no ficha a menos de 40 h). Ultima mirada al once: el
turno del cierre de la J14, vie 12:45.

## 25/11/2026, 18:45 de Madrid (J14: vie 27/11 21:00; caja: vie 15:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de equipo de hoy). 13 en
plantilla (entra Espi: Real Madrid, revulsivo, 15 %; para revender). Saldo
3.646.424, 0 pujas: la J14 empieza en verde. Once 3-4-3 = el recomendado.
Sin cambios respecto a ayer:
- POR Remiro 80 (Marrero 20; unico portero). DEF Cabrera 90, Iglesias 95
  (apercibido), Kike 95 (+120 k/dia); Zubeldia 50 (banquillo).
- MED Olasagasti 90 (vie 21:00 con el Racing, abre la J14); Ivan 80; Dani
  Lorenzo 50 y Ramon 50 (Malaga-Athletic; el Malaga echa a su director
  deportivo y Funes sigue «una jornada mas»).
- DEL Roberto 90, Boye 90 (Alaves-Real Madrid), Yamal 90 (TOCADO en Biwenger;
  FF: disponible para Riazor).
**Riesgo J14:** los dos medios del Malaga al 50 % y un solo portero. En el
Computer de hoy ningun medio mejora (Turrientes 40, Kochorashvili 30).
**Hecho: nada** (mie-vie: sin encendidos).

## 24/11/2026, 18:45 de Madrid (J14: vie 27/11 21:00; caja: vie 15:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de equipo de hoy). 12 en
plantilla (vendidos Chust, Gulacsi y Logan Costa; entro Cabrera); puja viva
de la cartera por Espi (1.669.900; FF: disponible, titular 15 %, revulsivo;
es para revender). Saldo 5.071.000 (con el premio de la J13); con Espi,
3,40 M. Once vivo 3-4-3 = el recomendado.
- POR **Remiro 80** (Marrero 20; J14 en Sevilla). **Unico portero**: sin
  recambio en casa.
- DEF Cabrera 90 (Espanyol-Getafe lun 30/11); Iglesias 95, **APERCIBIDO**
  (Sevilla-Real); Kike 95 (+140 k/dia); Zubeldia 50 (banquillo).
- MED Olasagasti 90 (Levante-Racing, vie 21:00: abre la jornada); Ivan 80
  (Racing); **Dani Lorenzo 50 y Ramon 50, los dos en el once** (Malaga-
  Athletic; suplentes el dom; FF sin cambios hoy).
- DEL Roberto 90 (Getafe); Boye 90 (Real Madrid); **Yamal 90, TOCADO**
  (fuera en Champions; FF 24/11: «no peligra su presencia en Riazor»).
**Riesgo J14:** el medio (dos al 50 %) y la porteria sin recambio. Lo
que paga la caja (~3,4 M): un medio titular que suba (<= 2,5 M) y, si sale
barato, un portero titular de recambio. En el Computer de hoy no hay
ninguno; el mie 25 a las 08:22 se mira el mercado nuevo, y la mejora busca
sola (solo si sube). **Hecho: nada.**

## 23/11/2026, 18:45 de Madrid (J13 acaba hoy 21:00; J14: vie 27/11 21:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de equipo de hoy). 15 en
plantilla (entra Cabrera). El once que Pepe recomienda para la J14 es un
4-3-3 con Gulacsi, Cabrera y sin Ramon.
- POR **Remiro 80** (FF; Marrero 20; «Remiro toca fondo con los guantes»
  tras el 3-2 en Santander; J14 en Sevilla). **Gulacsi 90** (Villarreal-Celta):
  hoy Pepe lo prefiere para la J14, pero la orden lo vende tras la J13 (suelo
  1,75 M). Se mantiene la venta: la diferencia entre los dos es de decimas
  (Remiro 5 pts/partido al 80 %, Gulacsi 4,4 al 90 %) y la caja la necesita.
- DEF Cabrera 90 (nuevo; Espanyol-Getafe lun 30/11 21:00); Iglesias 95,
  **APERCIBIDO** (Sevilla-Real); Kike 95 y +110 k/dia; Chust 90 (HOY 21:00,
  en Levante; luego se vende); Zubeldia 50; Logan Costa 80 (Villarreal).
- MED Ivan 80 (Racing-Levante); Olasagasti 80 (HOY 21:00; J14 en Elche...
  segun el calendario de Pepe, ELC); **Dani Lorenzo 50, DUDA** (suplente el
  dom en Osasuna; J14 Malaga-Athletic); **Ramon 50, SUPLENTE** (fuera del once
  recomendado).
- DEL Boye 90 (Alaves-Real Madrid); Roberto 90 (Espanyol-Getafe); **Yamal 90,
  TOCADO** (molestias en el tobillo; baja en Champions el mie; FF: disponible
  para la J14, Barca-Deportivo).
Caja: -3,28 M; Chust (~3,48 M) y Gulacsi (~1,82 M) la ponen en ~+2,0 M.
**Riesgo J14:** el tercer medio (Dani 50 %). En casa no hay otro medio; el
mar 24 se mira el mercado tras el reset (un medio titular que suba, <= 2,5 M).
**Hecho: nada.**

## 22/11/2026, 18:45 de Madrid (J13 en juego; J14: vie 27/11 21:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de equipo de hoy). Ninguno
lesionado. Puntos de la J13 aun sin publicar (Pollo 549, nosotros 544).
- POR Remiro JUGADO (Racing 3-2 Real, titular confirmado; J14 Sevilla-Real
  Sociedad, segun FF; el `next_match` de Pepe aun dice RAC, sin actualizar).
- DEF Iglesias JUGADO (sab) y **APERCIBIDO** en Biwenger (una amarilla mas
  y cumple un partido; J14 Sevilla-Real Sociedad, FF 95 %); Kike JUGADO,
  95 % y +110 k/dia; Chust 90 (lun 21:00, en Levante; luego se vende si
  ganamos a Cabrera).
- MED Ivan JUGADO (titular confirmado, FF 100 %); Olasagasti 80 (lun 21:00);
  **Dani Lorenzo y Ramon: SUPLENTES hoy** (FF 0 % en el once confirmado del
  Osasuna-Malaga de las 18:30; ayer 70 y 50). Primera suplencia de Dani en
  la temporada (11 de 12 antes); Ramon llevaba tres dias al 50 %.
- DEL Roberto, Boye, Yamal JUGADOS. **Yamal** recibio tratamiento en el pie
  derecho en el calentamiento y jugo (Barca 3-2 Villarreal): vigilar el
  parte del lunes/martes.
Banquillo: Zubeldia TITULAR hoy con la Real (FF 100 %), Gulacsi 90, Logan
Costa 80. Puja viva de la mejora: Cabrera 4.469.900 (lun 07:00).
**Riesgo J14: el medio.** Dani y Ramon suplentes hoy; si repiten, perdieron
el puesto (dos suplencias). Recambio en casa: Zubeldia (titular hoy) en
un 4-3-3 o 5-3-2 con Cabrera; el once de la J14 lo elige Pepe. En el
mercado del Computer de hoy no hay un medio titular que suba. **Hecho: nada**
(jornada empezada; el martes, con la J13 cerrada y Cabrera resuelto, se
busca un medio).

## 21/11/2026, 18:45 de Madrid (J13 en juego hasta el lun 23/11 ~24:00)

Datos de Pepe (vuelta de las 18:07) y FF (paginas de equipo de hoy). Ninguno
de los 14 en la lista de lesionados ni sancionados. **El once vivo lleva a
Remiro** (lo guardo la vuelta de las 07:15 con la J13 empezada; Gulacsi al
banquillo). Biwenger aun no da los puntos de la J13 (clasificacion quieta:
Pollo 549, nosotros 544).
- POR Remiro 95, TITULAR (dom 16:15, en Santander; FF 95 %).
- DEF Iglesias 95, Kike 95: jugando ahora el derbi (sab 18:30, Sevilla-Betis;
  convocados). Chust 90, TITULAR (lun 21:00, en Levante).
- MED Olasagasti 80 (lun 21:00); **Ivan 60, DUDA** (dom 16:15, Racing-Real;
  10 de 12, FF 60 % igual que ayer); Dani Lorenzo 70 (dom 18:30, en
  Osasuna); **Ramon 50, DUDA** (dom 18:30; 11 de 12; FF 50 % por tercer dia).
- DEL Roberto JUGADO (vie, Athletic 0-1 Espanyol; puntos aun sin publicar);
  Boye JUGADO (sab 14:00, Alaves 3-1 Deportivo; FF 90 % para la J14); Yamal
  95 (dom 14:00, Barca-Villarreal).
Banquillo: Gulacsi 90 (dom 14:00, en el Camp Nou; a vender tras la J13,
suelo 1,75 M), Zubeldia 70 (dom 16:15), Logan Costa 50 (dom 14:00).
Riesgo: Ramon (50 %) e Ivan (60 %); el recambio seria Zubeldia en un 4-3-3,
pero **la regla de la casa: el once no se toca con la jornada empezada**
(y desde hoy lo impide tambien EL_ONCE_NO_SE_TOCA_EN_JUEGO). **Hecho: nada.**
Para la J14 (vie 27/11): el medio es el punto flojo (Ramon 50, Ivan 60,
Dani 70, todos bajando); mirar recambio en el mercado el mar 24.
