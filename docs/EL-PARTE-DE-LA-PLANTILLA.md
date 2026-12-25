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

## 25/12/2026, 18:37 de Madrid (parón; J18 sáb 02/01 14:00, Rayo-Atlético)

Datos de Pepe (vuelta de las 18:07) y FF (Barcelona, 18:38). Saldo 2.969.449
con una puja viva de la orden por Lago (Celta, DEF, 1.489.900; se resuelve el
sáb 07:00): libre 1,48 M. Hoy: Ure ganado (ronda, en venta a 1,22 M) y Marc
Santos vendido (744.600). Para la J18 quedan 3 defensas sanos: Lago es el recambio.
- POR: Soria TITULAR 95; Herrera 95 (suplente nuestro).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES; Javi 80 (Celta, juega
  el dom 03/01 21:00); **Abde SANCIONADO** (J18).
- MED: Fofana 95 (revisión de rodilla en Dubái, sin lesión nueva); Olasagasti 90;
  Ciss 90; Guido 90; Guridi 80; Iván 70.
- DEL: Roberto 90; Isi 80; **Yamal DUDA 70** (FF: «baja hasta finales de
  diciembre», trabajo parcial con el grupo, sin alta); Ure sin dato (es de la
  ronda, para vender; no entra en el once).
Nada que hacer hoy: Yamal o Isi se decide el sáb 02/01 antes de las 13:45.

## 24/12/2026, 18:37 de Madrid (parón; J18 sáb 02/01 14:00, Rayo-Atlético)

Datos de Pepe (vuelta de las 18:07) y FF (Barcelona y Racing, 18:38). Saldo
3.204.749 con una puja viva de la ronda por Robbie Ure (1.229.900; se resuelve
el vie 07:00): libre 1,97 M. 15 de 16 en «proteger» hasta el final de la J18.
- POR: Soria TITULAR 95; Herrera 95 (suplente nuestro).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES; Javi 80; Marc Santos 80;
  **Abde SANCIONADO** (1 partido; Pepe ya lo tiene como defensa).
- MED: **Fofana 95** (pruebas en Dubái por molestias de rodilla que arrastra,
  revisión prevista, sin lesión nueva ni plazo: FF 24/12 11:00; el Sevilla juega
  el dom 03/01 14:00); Olasagasti 90; Ciss 90; Guido 90; Guridi 80; Iván 70.
- DEL: Roberto 90 (MARCA: oferta de la Premier inminente; rumor); Isi 80;
  **Yamal DUDA 70** (FF 12:49: «trabaja con balón en Dubái con el derbi en el
  horizonte»; sigue «baja hasta finales de diciembre»).
Nada que hacer hoy: Yamal o Isi se decide el sáb 02/01 antes de las 13:45.

## 23/12/2026, 18:37 de Madrid (parón; J18 sáb 02/01 14:00, Rayo-Atlético)

Datos de Pepe (vuelta de las 18:07), Biwenger (18:38) y FF (Barcelona y
Racing, 18:38). Saldo 3.204.749 sin pujas vivas (Castrín y Kochorashvili,
perdidas con Pollo). 15 de 16 en «proteger» hasta el final de la J18.
- POR: Soria TITULAR 95; Herrera 95 (suplente nuestro).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES; Javi 80; Marc Santos 80;
  **Abde SANCIONADO** (1 partido): Biwenger ya lo da como DEFENSA desde hoy
  (entre las 10:37 y las 14:37); en el roster de Pepe aún sale delantero.
- MED: Fofana 95; Olasagasti 90; Ciss 90; Guido 90; Guridi 80; Iván 70 («Clave»
  en FF, sin noticia nueva).
- DEL: Roberto 90 (más rumor: United, Nápoles, Milan; solo vigilar); Isi 80;
  **Yamal DUDA 70** (FF igual: «baja hasta finales de diciembre», parcial con
  el grupo). Con Abde defensa quedan 3 delanteros: sin Yamal, el once va con 2.
Nada que hacer hoy: Yamal o Isi se decide el sáb 02/01 antes de las 13:45.

## 22/12/2026, 18:37 de Madrid (J17 pagada: 70; J18 sáb 02/01 14:00, Rayo-Atlético)

Datos de Pepe (vuelta de las 18:07) y FF (Barcelona, 18:40). Saldo 3.204.749
con el premio de la J17; pujas vivas de la ronda por Castrín y Kochorashvili
(4.349.800; se resuelven el mié 07:00). Desde hoy 15 de 16 en «proteger»
hasta el final de la J18 (solo Marc Santos libre; a la venta por liquidez).
- POR: Soria TITULAR 95 (en Madrid); Herrera 95 (suplente nuestro).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES; Javi 80; Marc Santos 80.
- MED: Fofana 95; Olasagasti 90; Ciss 90 (vs Atlético); Guido 90; Guridi 80;
  Iván 70 (en el límite).
- DEL: Roberto 90 (rumor de Man Utd y Milan para enero: solo vigilar); Isi 80;
  **Yamal DUDA 70** (FF: «baja hasta finales de diciembre», sin descartar para
  el derbi del sáb 02/01 21:00); **Abde SANCIONADO** (1 partido; DEF desde el
  23/12).
Nada que hacer hoy: Yamal o Isi se decide el sáb 02/01 antes de las 13:45.

## 21/12/2026, 18:37 de Madrid (J17 acaba hoy 21:00, sin nadie nuestro; J18 sáb 02/01 14:00)

Datos de Pepe (vuelta de las 18:07, tablero de FF de la J18) y Biwenger
(18:38). Los nuestros hicieron 67 en la J17. Saldo 738.649; puja viva de la
ronda por Drkusic (1.299.900; caja libre -561.251: el cierre la cuadra desde
el mié 30/12 22:00). Veredicto provisional para la J18 (falta casi dos
semanas):
- POR: Soria TITULAR 95 (vs Real Madrid); Herrera 95 (suplente nuestro).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES; Javi 80; Marc Santos 80.
- MED: Fofana 95; Olasagasti 90; Ciss 90 (vs Atlético); Guido 90; Guridi 80
  (nuevo, ganado el 21/12); **Iván DUDA 70**; Ramón **SUPLENTE 20** (a la
  venta: se cobra el mar 22/12).
- DEL: Roberto 90; Isi 80 (vs Atlético); **Yamal DUDA 70** (Biwenger: duda;
  JP: apunta al derbi Espanyol-Barça, sáb 02/01 21:00); **Abde SANCIONADO**
  (5.ª amarilla; DEF desde el 23/12).
El once provisional de Pepe para la J18 mete a Yamal (70) y deja fuera a Isi
(80): se decide el sáb 02/01 antes de las 13:45 (el derbi es a las 21:00,
después del cierre del once). Nada que hacer hoy.

## 20/12/2026, 18:37 de Madrid (J17 en juego; acaba el lun 21/12 21:00; J18 sáb 02/01 14:00)

Datos de Biwenger (18:38). J17 jugado: Roberto 12, Kike 10, Iglesias 8,
Fofana 8, Isi 6, Iván 5, Ciss 4, Guido 1 = 54. Pendientes: Javi (Celta-Atlético
16:15, sin cargar aún), Soria y Olasagasti (Getafe-Levante, ahora). Todos
«ok». Suplentes: Herrera, Marc Santos, Ramón y Abde (apercibido; DEF desde el
23/12). Yamal en DUDA (ya no lesionado): mirarlo para la J18. Puja viva por
Guridi (1.019.900, se resuelve el lun 07:00); si llega, sale Ramón (el dueño,
avisado a las 08:50). Saldo 1.758.549.

## 19/12/2026, 18:37 de Madrid (J17 EN JUEGO desde las 14:00; J18 sáb 02/01 14:00)

Datos de Pepe (vuelta de las 18:07) y Biwenger (18:38). El once de la J17 ya
no se toca. Sevilla-Racing jugado (puntos de Biwenger): Kike 10, Iglesias 8,
Fofana 8 e Iván 5 (titular confirmado en el acta). Faltan por jugar, todos
«ok»: Soria (Getafe-Levante), Olasagasti (Levante), Javi (Celta-Atlético),
Ciss e Isi (Rayo-Málaga, dom 14:00), Guido y Roberto (Valencia-Espanyol).
Suplentes: Herrera, Marc Santos, Ramón (DUDA 50) y Abde (DUDA 60;
apercibido; DEF desde el 23/12). Yamal LESIONADO: Biwenger da su vuelta a
principios de enero (la J18 es el sáb 02/01: mirarlo esa semana). Saldo
1.508.549 sin pujas. Nada que hacer hoy.

## 18/12/2026, 18:37 de Madrid (J17 MAÑANA sáb 19/12 14:00, Sevilla-Racing)

Datos de Pepe (vuelta de las 18:07, tablero de FF de la J17 de las 18:12) y FF
(18:38). Saldo 1.508.549 sin pujas vivas (el cierre, EN_POSITIVO). Veredicto
para la J17 (igual que ayer):
- POR: David Soria TITULAR 95; Herrera TITULAR 95 (suplente nuestro).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES; Javi Rodríguez TITULAR
  80 (aclaró lo de su espalda; vs Atlético); Marc Santos TITULAR 80.
- MED: Fofana TITULAR 95; Olasagasti TITULAR 90; Ciss TITULAR 90; Guido
  TITULAR 80; **Iván DUDA 50** (FF; José Alberto baraja repetir defensa);
  Ramón **DUDA 50**.
- DEL: Roberto TITULAR 90; Isi TITULAR 70 (Beñat San José: «le veo muy
  bien»); **Abde DUDA 60**; Yamal LESIONADO.
El once guardado (3-5-2) sigue con Iván (50) por delante de Marc Santos (80).
Sin corrección de jerarquía. El guardián mira el once hoy 20:14 y mañana
13:14 (con el acta del Sevilla-Racing).

## 17/12/2026, 18:37 de Madrid (J17 sáb 19/12 14:00, Sevilla-Racing)

Datos de Pepe (vuelta de las 18:07, tablero de FF de la J17 de las 18:12) y FF
(18:38). Saldo 1.508.549 sin pujas vivas (el cierre, EN_POSITIVO toda la
noche). Veredicto para la J17 (igual que ayer):
- POR: David Soria TITULAR 95; Herrera TITULAR 95 (suplente nuestro).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES; Javi Rodríguez TITULAR
  80 (vs Atlético); Marc Santos TITULAR 80.
- MED: Fofana TITULAR 95; Olasagasti TITULAR 90; Ciss TITULAR 90; Guido
  TITULAR 80; **Iván DUDA 50** (FF, sin noticia nueva del Racing); Ramón
  **DUDA 50** (el Málaga recupera a Larrubia y Recio: más competencia).
- DEL: Roberto TITULAR 90; Isi TITULAR 70; **Abde DUDA 60** (FF: «Rebbach le
  complica el once a Quique»; Novoa, rotura de ligamento); Yamal LESIONADO.
El once guardado (3-5-2) sigue con Iván (50) por delante de Marc Santos (80).
Sin corrección de jerarquía. Nada que hacer hoy; el guardián mira el once el
vie 20:14 y el sáb 13:14.

## 16/12/2026, 18:37 de Madrid (J17 sáb 19/12 14:00, Sevilla-Racing)

Datos de Pepe (vuelta de las 18:07, tablero de FF de la J17 de las 18:14) y FF
(18:38). Saldo 1.508.549 sin pujas vivas (Cabrera vendido el mié 07:15 por
4.856.000). Veredicto para la J17:
- POR: David Soria TITULAR 95; Herrera TITULAR 95 (suplente nuestro).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES; Javi Rodríguez TITULAR
  80 (vs Atlético); Marc Santos TITULAR 80.
- MED: Fofana TITULAR 95; Olasagasti TITULAR 90; Ciss TITULAR 90; Guido
  TITULAR 80; **Iván DUDA 50** (FF; el Racing recupera a Andrés Martín);
  Ramón **DUDA 50** (Málaga: primer entreno de Paco López, sin Salinas,
  Larrubia ni Recio).
- DEL: Roberto TITULAR 90; Isi TITULAR 70; **Abde DUDA 60** (apercibido; pasa
  a DEF el 23/12); Yamal LESIONADO (vuelve en 2027).
El once guardado (3-5-2) lleva a Iván (50) por delante de Marc Santos (80):
Pepe lo pone por su puntuación. Sin corrección de jerarquía (no hay pruebas
de que haya perdido el puesto). Nada que hacer hoy; el guardián mira el
once el vie 20:14 y el sáb 13:14.

## 15/12/2026, 18:37 de Madrid (J16 pagada: 45; J17 sáb 19/12 14:00)

Datos de Pepe (vuelta de las 18:07, tablero de FF de la J17 de las 18:13) y FF
(18:40). Saldo -3.347.451 (con el premio de la J16). Veredicto para la J17:
- POR: David Soria TITULAR 95; Herrera TITULAR 95 (suplente nuestro).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES; **Cabrera DUDA 40**
  (suplente en la J16; el analista de JP: «parece decisión técnica, vende»);
  Javi Rodríguez TITULAR 80 (vs Atlético); Marc Santos TITULAR 80.
- MED: Fofana TITULAR 95; Olasagasti TITULAR 90; Ciss TITULAR 90; Guido
  TITULAR 80; **Iván DUDA 50** (FF); Ramón **DUDA 50** (Málaga cambia de
  entrenador hoy: Paco López).
- DEL: Roberto TITULAR 90; Isi TITULAR 70 (FF: rotación); **Abde DUDA 60**
  (apercibido; pasa a DEF el 23/12); Yamal LESIONADO (vuelve en 2027).
El once guardado (3-5-2) lleva a Cabrera (40) e Iván (50): Pepe los pone
por delante de Javi y Marc Santos (80) por su puntuación (465.741 frente a
444.675). **Hecho:** aviso al dueño a las 15:00 para vender a Cabrera (plazo
21:15); si se vende el mié 07:15, entra Javi o Marc Santos. Sin corrección
de jerarquía: una sola suplencia no es «perdió el puesto». El guardián mira
el once el vie 20:14 y el sáb 13:14.

## 14/12/2026, 18:37 de Madrid (J16 acaba HOY 21:00, Espanyol-Celta; J17 sáb 19/12 14:00)

Datos de Pepe (vuelta de las 18:07) y FF (18:40). Saldo -2.227.551; puja viva
de la ronda por Pathé Ciss (2.819.900, se resuelve el mar 07:00). Veredicto
para la J17:
- POR: David Soria TITULAR 95; Herrera TITULAR 95.
- DEF: Kike 95 (descansa en la Copa) e Iglesias 95 (apercibido) TITULARES;
  Cabrera TITULAR 80 y Javi Rodríguez **DUDA 60** (hoy 21:00 Espanyol-Celta);
  Marc Santos TITULAR 80.
- MED: Fofana TITULAR 95; Olasagasti TITULAR 90; Guido TITULAR 80; **Iván
  DUDA 50** (FF); Ramón **DUDA 50** (suplente habitual).
- DEL: Roberto TITULAR 90 (golpe, disponible); Isi TITULAR 70; **Abde DUDA 60**
  (apercibido; pasa a DEF el 23/12); Yamal LESIONADO (vuelve en 2027).
**Hecho: nada** (J16 en juego hasta hoy 21:00; el once de la J17 lo rehace
Pepe al acabar).

## 13/12/2026, 18:37 de Madrid (J16 en juego hasta el lun 14/12 21:00; J17 sáb 19/12 14:00)

Datos de Pepe (vuelta de las 18:07) y FF (18:40). Saldo -2.227.551 sin pujas
vivas (Belocian se lo llevó Pollo); la ronda tiene a Isi y Guido a la venta y
el cierre salda desde el mié 22:07. Veredicto para la J17:
- POR: David Soria TITULAR 95 (hoy 18:30 en Anoeta); Herrera TITULAR 95 (hoy
  21:00 en el Bernabéu).
- DEF: Kike 95 e Iglesias 95 (apercibido) TITULARES (Sevilla-Racing, sáb
  14:00); Cabrera TITULAR 80; Marc Santos TITULAR 80; **Javi Rodríguez DUDA
  60** (Espanyol-Celta, lun 21:00).
- MED: Fofana TITULAR 95; Olasagasti TITULAR 90; Guido TITULAR 100; **Iván
  DUDA 50** (FF; José Alberto cambió el once en el Betis 1-1 Racing); Ramón
  SUPLENTE 40.
- DEL: Roberto TITULAR 90 (golpe, disponible; el rumor del Manchester United
  lo enfría Fabrizio Romano); Isi TITULAR 70; **Abde DUDA 60** (apercibido;
  FF: Biwenger lo pasa a DEFENSA el 23/12, tras la J17); Yamal LESIONADO.
**Hecho: nada** (J16 en juego). Ojo para la J18: Abde cuenta como defensa.

## 12/12/2026, 18:37 de Madrid (J16 en juego hasta el lun 14/12 21:00; J17 sáb 19/12 14:00)

Datos de Pepe (vuelta de las 18:07) y FF (18:40). Saldo -2.227.551 con la puja
por Belocian viva (2.729.900, se resuelve el dom 07:00); la deuda la paga el
cierre desde el mié 22:07 vendiendo lo de la ronda (los 12 de conservar,
protegidos). Veredicto para la J17:
- POR: David Soria TITULAR 95 (Getafe-Levante, dom 20/12 18:30); Herrera
  TITULAR 95 (Osasuna-Villarreal, sáb 19/12 18:30).
- DEF: Kike 95 e Iglesias 95 TITULARES (Sevilla-Racing, sáb 14:00; Iglesias
  sigue apercibido, no vio tarjeta en Elche); Cabrera TITULAR 80; Marc Santos
  TITULAR 100; **Javi Rodríguez DUDA 60** (FF; Cáceres, baja hasta fin de
  año, le abre sitio; antes juega el Espanyol-Celta del lun 21:00).
- MED: Fofana TITULAR 95; Olasagasti TITULAR 100; Iván TITULAR 80; Guido
  TITULAR 80; Ramón (Málaga) SUPLENTE 0 (FF: rotación).
- DEL: Roberto TITULAR 90; Isi TITULAR 100; **Abde DUDA** (apercibido, no
  sancionado: suplente en el Levante 3-3 Alavés de hoy, jugó 45'; FF 0 % era
  para la J16); Yamal LESIONADO (enero).
**Hecho: nada** (J16 en juego; el once de la J17 se rehace al acabar la J16 y
lo mira el guardián del once).

