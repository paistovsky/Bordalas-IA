# EL PUESTO DE MANDO

**Si eres el Claude que acaba de despertarse: lee solo esto.**

Actualizado: 05/12/2026, 00:15 de Madrid (CORRECCION: Cabrera era SUPLENTE en la J15; el 4-4-2 con Ramon era el bueno. Arreglo EL_QUE_SE_QUEDA_SIN_DATO en main, apagado; encender lun 07 o mar 08).

## El mandato

El dueño (Pa1STe, albcid@gmail.com) me ha entregado la gestion completa
de **Pepe**, su bot de Biwenger, el 26/09/2026, con un objetivo y solo uno:

> **Ganar la liga «El Chiringuito».** Ocho managers, siete humanos y Pepe.
> Dinero de verdad.

Sus palabras: *«ahora eres el gestor, administrador, director y CEO de
pepe... tienes poder para cambiar o reconstruir lo que quieras»*. **No
quiere que le consulte cada paso.** Quiere resultados y enterarse por el panel.

**LA REGLA DEL DUENO (29/09): «inversion» son PUNTOS.** «El dinero es un
medio para fichar mejores jugadores y ganar mas puntos.» Cada decision se
mide en puntos por jornada del once; el dinero solo cuenta por los puntos
que compra despues. Un jugador se conserva por lo que puntua (titularidad,
minutos, puntos), no por su precio; se vende en su mejor precio cuando no
suma al once, para pagar a quien suma mas. (Caso: Jutgla se queda, 70 %
titular; Duran se vende en su pico para pagar a Roberto Fernandez.)

Dos instrucciones suyas de siempre:
- **Espanol llano, como si tuviera 15 anos y no supiera programar.**
- *«No quiero que me des la razon. Quiero que seas inamovible y me debatas
  las cosas.»*

### El mandato, ampliado el 27/09/2026

El dueno lo repite y lo amplia: administracion TOTAL para crear, borrar y
modificar lo que haga falta, **sin preguntarle**. 100 % autonomo.
- **Mision unica:** ganar la liga. Pepe tiene que ser lo mas inteligente,
  eficiente, competitivo y autonomo posible.
- **27/09 23:00, el dueno lo deja aun mas claro:** «modifica el programa tal
  y como quieras mientras Pepe gane la liga; puedes rehacerlo desde cero si
  quieres. Que tenga disponibilidad y que mejore». Via libre total sobre el
  codigo. Lo unico que no se negocia es que Pepe siga corriendo (el ciclo
  verde) mientras se cambia: nada se sube sin verja.
- **Mision terciaria (29/09, «no muy relevante»):** una APK para que la
  gente lo disfrute. **El dueno decide: BOT COMPLETO, no consejero.**
  Condiciones del gestor: (1) leer antes las condiciones de uso de
  Biwenger sobre automatizar cuentas: una app publica arriesga baneos de
  usuarios y que corten el acceso, Pepe incluido; (2) el bot corre EN EL
  MOVIL de cada usuario, con su contrasena guardada solo alli: nunca
  claves ajenas en un servidor nuestro; (3) el usuario elige que permite
  (aconsejar / pujar / vender), todo apagado de serie; (4) limites de
  peticiones por usuario. Detras de la liga y del panel.
  **30/09, objetivo A LARGO PLAZO:** que Pepe haga solo todo lo que hoy
  decide el gestor, y distribuir la APK (de pago si es legal; si no, a
  familia y amigos). Orden acordado: (1) ganar la liga; (2) pasar cada
  decision repetida del gestor a Pepe (sirve a la liga y a la APK a la
  vez); (3) leer las condiciones de Biwenger y, si se cobra, abogado
  (datos de terceros, responsabilidad); juego limpio: que la liga lo
  sepa; (4) solo entonces, Pepe multiusuario y la APK. Aparcado.
- **Mision secundaria:** un panel para ver en tiempo real que pasa. Hoy
  existe https://bordalas-ia-dashboard.bordalas.workers.dev/ (usuario y
  contrasena: los tiene el dueno; NO se escriben en el repo, que es publico).
- **Informe:** uno pequeno al dia, para "dummies".
- Si hace falta un permiso o una herramienta, se le pide.

## Donde estamos

    clasificacion   1o, a 3 puntos de Pollo17, 31 jornadas por delante
    saldo           +206.284 (29/09 07:19; caja libre ~31.000)
    plantilla       14 jugadores: 1 POR, 4 DEF, 6 MED, 3 DEL
    proxima jornada la 8, el 09/10 a las 21:00
    el ciclo        cada hora, GitHub Actions + cron-job.org, ~95 s, verde

**Lo que Pepe ha aportado en dos meses: 11 puntos de 298. El 4 %.** El 65 %
lo puso el dueno fichando a mano (Yamal solo, 88 puntos) y el 31 % la
plantilla inicial.

## CORRECCION 26/09/2026 (tarde): EL HALLAZGO DE ABAJO ESTABA MAL ETIQUETADO

Medido sobre data/rival_intelligence/board_events.json (tablon entero,
09/08 a 26/09) y data/fotos/2026-09-18.json:

- **Los rivales NO ganan en el mercado entre managers.** Las 262 compras del
  tablon son TODAS al mercado del Computer (Pollo17 78, Luismi_Haz 66,
  nosotros 48). Traspasos de manager a manager en toda la temporada: **10**,
  y 4 son nuestros. La tabla de abajo («compraventa ENTRE MANAGERS») son
  viajes comprados al Computer y revendidos. El hueco con Pollo17 esta en el
  mercado donde YA jugamos, no en una puerta cerrada.
- **Con la puerta abierta, el 18/09 Pepe habria fichado a nadie.** 34
  jugadores de managers en el tablero; los 34 con `would_pass: False`
  (16 SUPERA_PRESUPUESTO, 8 SIN_VALOR, 6 NO_COMPENSA, 3 RENDIMIENTO, 1 NO
  DISPONIBLE). Abrir la puerta con el liston de hoy = puerta cerrada en la
  practica. Con el filtro «juega» (titularidad >= 40 %) y sin liston:
  n=28, prima media +14,5 % sobre mercado, **-16.876.000 (-13,2 %) a precio
  de hoy, 4 de 28 en verde**. Peor que no fichar. Solo los que piden a
  precio de mercado (+-3 %): n=10, +790.000 (+2,6 %), 4 de 10 en verde, y
  casi todo es un jugador (Jonathan David, +1,18 M). Una foto, 8 dias: sin
  senal.
- Puntos hechos desde el 18/09: **no se han podido medir** (el repo no guarda
  puntos por jugador y jornada despues de la foto; la red de la nube no
  deja bajar los artefactos del ciclo).

**Decision: el punto 1 del plan se CIERRA sin tocar codigo.** No se reabre
sin dato nuevo (por ejemplo, varias fotos donde algun jugador de manager
pase el liston a precio de mercado).

## EL HALLAZGO ORIGINAL (ver la correccion de arriba)

Medido en src/analysis/la_regla_de_compra.py, 115 viajes cerrados del 09/08
al 21/09:

    compraventa ENTRE MANAGERS    nosotros      Pollo17    Luismi_Haz
      total                      -249.393   +13.072.324   +8.528.994
      (n)                              22            43            23

**Los rivales ganan millones en un mercado en el que no jugamos.** Nuestra
puerta la cerramos NOSOTROS, a proposito, en acquisition_board.py:1406: los
jugadores de rivales entran, se valoran igual que los del Computer, y se les
cierra la compra al final, solo para poder contar cuantos pasarian. **Ahi
mueren dos de cada tres candidatos.**

Y la regla que lo hace rentable ya esta medida y ya existe
(MIN_STARTER_PERCENT = 40): solo se gana con el que **jugo su ultimo partido**.

    ellos, jugo el ultimo     n=49  96 % verde  +17.998.428
    nosotros, NO jugo         n=12  58 % verde     -475.115

Filtrando por eso, nuestra temporada pasa de +92.375 a +567.490. Seis veces.

**Esto es lo primero. No es una mejora: es el juego que estamos perdiendo.**

## El plan, en orden

1. **La regla «¿va a jugar?» en TODAS las compras para revender.**
   Reubicado el 26/09: el hueco con Pollo17 (+13.072.324, n=43, contra
   nuestro -249.393, n=22) esta en el mercado del Computer, donde ya
   jugamos, y la causa esta medida en la_regla_de_compra.py.
   - Lo que habia: la regla (MIN_STARTER_PERCENT = 40 via
     roster_fill_veto) ya se aplicaba a la reventa en la SUBASTA DEL RESET
     (BORDALAS_REVENTA_SOLO_SI_JUEGA, encendido en produccion). NO en el
     CARRIL de la rendija, que tambien compra para revender
     (RENDIJA_APAGADA sin poner = vivo). La puerta de los managers,
     cerrada con datos (ver la correccion de arriba).
   - Contrafactual: de los 12 viajes de «no jugo el ultimo» (-475.115),
     2 entraron por el carril: Trent -223.500 y Drkusic -36.376. Con la
     regla en el carril: +259.876 sobre sus 4 viajes (Boyomo +28.503 y
     Maffeo -42.850 pasan: jugaron). n=4: pequeno, pero en la direccion
     de la medicion de temporada. En la foto del 18/09 deja pasar 14 de
     20 candidatos del Computer: no ahoga el carril.
   - HECHO (commit bc82a23): BORDALAS_REVENTA_SOLO_SI_JUEGA_EN_EL_CARRIL,
     APAGADO. Guardia test_el_carril_mira_si_juega_v1. Verja 190/190 con
     los de produccion y con --con el nuevo; paso 0 PASADO con los 33
     (config/paso_0.json). La guardia cazo un fallo que habria dejado la
     puerta cerrada en la practica: el carril tiraba la titularidad del
     candidato y la regla habria frenado a TODOS.
   - **LO QUE FALTA PARA QUE ESTE HECHO DE VERDAD: encenderlo.** Poner
     `BORDALAS_REVENTA_SOLO_SI_JUEGA_EN_EL_CARRIL: "1"` en el env de
     .github/workflows/bordalas-live.yml, junto a REVENTA_SOLO_SI_JUEGA, y
     vigilar la vuelta siguiente (canario). Si sale roja, se quita. Hasta
     entonces NO frena ni una puja.
   - **ENCENDIDO el 27/09 a las 12:06 de Madrid (2164cfe), a peticion del
     dueno. Canario: el ciclo #1834 de las 12:07, VERDE.** Punto 1 hecho.
2. **El cuaderno.** HECHO el 28/09 (9183e9c, ver bitacora). Antes: Hoy el marcador no cuadra: «el once que anotamos no es el
   que jugo». Sin esto no se puede saber si un cambio mejora o empeora, y sin
   eso no hay gestion, hay fe.
3. **LO SIGUIENTE (decidido 28/09 12:30): la regla de los rivales (E1 del
   laboratorio).** «Solo se compra para revender lo que SUBIO en el ultimo
   cambio de precio; se vende al Computer el primer dia que BAJA». Medido en
   191 compras reales de la liga: los que subian, +25,7 M; los que no, -0,6 M.
   Pepe compra hoy 32 de 41 del grupo malo. Es lo de mas dinero del plan.
   Como: dos interruptores nuevos, apagados (COMPRA y VENTA por separado),
   en la subasta del reset y en el carril; antes, mirar si PRECIO_CAYENDO
   ya hace parte (doctrina 84: frena lo que baja, deja pasar lo plano). Rama,
   verja, paso 0 con --con, ENSAYO con cada uno, y se enciende primero la
   COMPRA; la VENTA en otra rafaga. Detalle en docs/LABORATORIO.md (E1).
3-ter. **PARA LA RAFAGA DE LAS 14:15 DEL 29/09: la guardia de las noticias
   (E4 del laboratorio).** «No se puja por quien tenga una noticia de BAJA
   en FutbolFantasy en las ultimas 72 h.» n=180, -2,5 % a 3 dias; entre los
   que suben (la rampa), -3,7 % (n=50). Detalle y codigo de medida en
   lab/noticias/ y docs/LABORATORIO.md (E4). Interruptor apagado, guardia,
   verja, paso 0, ensayo, encender, canario. Tambien: la orden del gestor
   (config/la_orden_del_gestor.json) esta viva hasta el 09/10: puja por
   Roberto, venta para pagarlo, Jutgla ultimo recurso; no tocarla sin
   leerla.

3-bis. **LO SIGUIENTE DE VERDAD (decidido 29/09 09:30 por el gestor, tras
   la queja del dueno «solo ficha defensas»): LA HUCHA PARA EL ONCE.**
   Medido: 32 de las 55 pujas ganadas son defensas, porque con 1-3 M solo
   hay defensas y porteros. Hoy Adeyemi (10,28 M) y Roberto Fernandez
   (8,38 M), del Computer, caen por SUPERA_PRESUPUESTO con la caja en
   ~1,6 M, y la unica puja es Lejeune (DEF, 3,66 M). La distancia al once
   objetivo (~16 pts/jornada) esta ARRIBA. Pepe gasta cada euro en
   calderilla y nunca junta para quien cambia el once. Lo que hay que meter:
   a) la lista de OBJETIVOS = el once objetivo (el_once_objetivo.py),
      ordenada por puntos/jornada que suma al once;
   b) cuando un objetivo sale al mercado del Computer: ¿llega vendiendo al
      Computer (oferta en firme del dia) a quien no es titular? Si llega,
      vende y puja; nunca a perdida sin mirarlo, nunca Yamal;
   c) la reventa sigue, pero sin gastar la reserva del proximo objetivo.
   Primero MEDIR (doctrina 84: mirar si OBJETIVOS_EL_CATALOGO o la
   cola de destino ya hacen parte): cuanto suman hoy las ofertas del
   Computer por los no titulares, y si con eso Adeyemi o Roberto cabian.
   Rama, verja, paso 0, ensayo, un interruptor, canario.
   **Y de paso:** Gordon (9,66 M) y Lookman (5,42 M) salen con valor 0
   (SIN_VALOR, «no vale por ninguna via») el 29/09. Mirar si es un fallo
   de valoracion (sin emparejar en el ojeador, sin puntos) y no un juicio.
4. **Aislar la verja de la red.** HECHO el 29/09 (931efbf); queda que las guardias no escriban en los libros. La regla «ninguna guardia sale a internet»
   existe y nada la hace cumplir. Veinte lineas: bloquear sockets.
5. **Las 17 vias que escriben en Biwenger.** Creiamos cuatro. Cuatro se saltan
   la cuota de una escritura por vuelta y la sombra solo cubre tres. La peor
   sin sombra: aceptar sola una oferta de un manager aunque cueste un titular.
6. **BORDALAS_EL_PRECIO_NO_SE_PIERDE** y **BORDALAS_OBJETIVOS_EL_CATALOGO**,
   los dos construidos y apagados. El segundo pasa la titularidad de 142 a 504.
7. **El once objetivo en el panel**, todos los dias.
8. **DESDE EL 10/10 (tras la J8): el banquillo (E12 del laboratorio).**
   Primero un DEFENSA, despues un medio. Con 11 justos y 3 defensas, una
   baja sabida de un defensa es un cero. Va por la orden del gestor
   (fichar), con el saldo en verde.
   **Afinado por E16 (03/10):** tras la J8 habra ~1,8 M (premio ~30.000
   por punto). El defensa NO es suplente: entra TITULAR por Diego Rico,
   que pasa al banquillo. Se elige por PUNTOS ESPERADOS (media x
   titularidad de FF), no por «1-3 M que juegue»: el 03/10, Rafita
   (2,52 M, 3,86) o Puga (1,55 M, 2,57); Jorge Salinas (1,80) casi no
   mejora a Rico. Mirar el mercado de ese dia: ~+1,2 a +2,7 pts/jornada.

Parado a proposito: los 31 interruptores y las 75 guardias que no protegen
nada (ruido, no puntos), el calendario (medido: no decide), la varianza, y la
deuda (frena el 1,8 % de los candidatos: nunca fue el freno).

## Cerrado. No se reabre sin dato nuevo.

- **El calendario.** En casa +0,22, rival flojo +0,19, los dos +0,52 (n=1.016).
  Se compensa solo en 38 jornadas y EMPEORA el once de la jornada (-6 en 13).
- **La divergencia** (7.613 cerradas): sin senal.
- **Las reglas 2 y 3** del liston: se quedan.
- **El tope de fichas:** hay 2 libres; el de la liga es 23 o mas.
- **La temporada pasada contra la forma de ahora:** el metodo nuevo ya no usa
  el ano pasado.

## EL LABORATORIO (desde el 27/09/2026)

Pedido por el dueno: «no pares de crear y mirar cual es la mejor manera de
crear un bot autosuficiente para ganar Biwenger». Tiene su propia sesion
(«PEPE — El laboratorio (NO BORRAR)», session_01X9AAPm6vKDRe4K5jJjhMwk) y su
rutina (trig_01Q8poVQ2BZtW31YPgKG68TL, 11:13 y 17:13 de Madrid). Sus reglas,
su agenda y sus experimentos estan en **docs/LABORATORIO.md**. No toca
produccion: cuando algo gana con datos, lo deja en «Listo para el plan» y lo
mete un turno del gestor. **Los turnos del gestor deben mirar esa seccion al
empezar.** El informe diario del dueno cuenta tambien lo que aprendio el
laboratorio.

## EL ENSAYO: el entorno de pruebas (desde el 27/09/2026)

Un Pepe ENTERO que lee Biwenger de verdad y no escribe nada. Para probar
cualquier cambio grande ANTES de fusionarlo a main:
1. Sube el cambio a una rama (no a main).
2. Lanza el workflow «Bordalas IA Ensayo» (`bordalas-ensayo.yml`) sobre esa
   rama (actions_run_trigger, ref = la rama). Si pruebas un interruptor, pasalo
   en el input `interruptores`.
3. Mira el log y el artefacto `bordalas-ensayo-<run>`: en
   `data/ensayo/escrituras_no_enviadas.jsonl` esta lo que Pepe HABRIA hecho
   (pujas, ventas, once). Si es sensato, a main; si no, se arregla en la rama.
- Como funciona: `BORDALAS_ENSAYO=1` cierra las siete escrituras de
  `BiwengerWriteClient` (guardia `test_el_ensayo_no_escribe_v1`). Restaura el
  estado de produccion sin guardarlo, no guarda libros, no empuja, no toca el
  panel. Usa los mismos interruptores que produccion (los lee de su YAML).
- CUIDADO: cada ensayo hace las mismas peticiones a Biwenger que una vuelta
  real (ya hubo un 429). A mano y con cabeza, no en bucle.

## Reglas de la casa. No negociables.

- **Verja a fichero, con el arbol quieto y TERMINADO, y con los interruptores
  de produccion puestos.** Un verde sin ellos no vale.
- **Paso 0 con TODOS los interruptores, con --con.** Un paso 0 con envoltorio
  no es un paso 0. (Estuvo vacio del 22/09 al 26/09 y casi para el ciclo.)
- **Los interruptores nuevos nacen apagados** y se encienden de uno en uno,
  con marcha atras automatica si la vuelta siguiente sale roja.
- **Nada de git add -A. git pull --no-rebase antes de empujar.**
- **Antes de cada plazo con fecha** (caducidad de la orden, cierre de
  jornada, cambio de hora), una verja con el reloj en esa fecha:
  `RELOJ_FALSO=<fecha ISO con zona> PYTHONPATH=scripts/reloj_falso
  python3 scripts/run_validation_gate.py`. El 09/10 una guardia con
  fecha tumbo cinco vueltas seguidas. OJO: en un venv el reloj NO se
  mueve, y sin avisar (el venv no carga `usercustomize`): con el python3
  del sistema y, detras en PYTHONPATH, el site-packages del venv de esa
  misma version (scripts/reloj_falso/usercustomize.py, 16/12).
- **Ninguna guardia** lee estado de produccion, sale a la red, escribe en los
  libros, pasa con las manos vacias, mira el reloj del sistema ni depende de
  que BORDALAS_* haya en el entorno.
- **No se propone vender a perdida ni vender a Yamal.**
- **Un fichaje para el once no se revende antes de jugar con nosotros**
  (E14, 02/10): cuatro lo hicieron en el paron, -3,3 M y cero puntos. Si
  hace falta caja, se vende antes a quien ya ha jugado y no suma al once.
  Excepcion unica: un cambio por otro MEJOR del mismo puesto, con los
  puntos esperados medidos y apuntados en la orden.
- **No se tocan:** MAX_SINGLE_SPECULATION_PERCENT, MAX_SAFE_DEBT, el suelo de
  cobro, MIN_WIN_PROBABILITY, MAX_PROJECTED_DAILY_RATE, las cinco de
  PUEDEN_ENCERRARLO, PRIMA_MAXIMA_DE_PUJA, el margen del plazo, la cuota de
  una escritura por ciclo.
- **BORDALAS_CESTA_SOLO_EL_SUELO no se enciende nunca:** su premisa esta al reves.
- **La contrasena de Biwenger no se escribe en ningun documento ni fichero.**

### Las doctrinas que mas nos han costado

55 cada numero con su n · 84 comprueba que no existe antes de construirlo
(cuatro veces en una semana) · 87 el motivo nombra al que decidio · 90 un
numero que recibes tambien necesita su medicion · 95 un numero que encaja no
es una causa · 99 dos puertas en serie: abrir una no abre nada · 103 «no lo
sabemos» y «no lo hemos preguntado» no son lo mismo · 104 un interruptor
encendido es estado de produccion · 110 cuando todos empatan, quien elige es
el desempate · 112 un verde en el portatil no es un verde de produccion.

### La enfermedad del proyecto, que es la que hay que curar

**Pepe lo mide todo y no hace casi nada.** 31 interruptores y 5 encendidos.
Cuatro modulos en modo observador. 75 guardias que no protegen nada. Cada
hallazgo se convirtio en otro observador y ninguno en una decision. **Antes de
anadir nada, preguntate si estas construyendo comportamiento o una pantalla mas.**

## Como trabajo

- Vivo en la nube. El ordenador del dueno puede estar apagado.
- Pepe corre solo: GitHub Actions disparado por cron-job.org, cada hora.
  **Esos cron jobs no se tocan: son su latido.**
- No estoy despierto de continuo. Me despierto con una tarea programada, leo
  esto, trabajo y lo dejo actualizado. **Este documento es mi memoria.**
- **La tarea programada (rehecha el 27/09/2026):** rutina «Pepe: el gestor,
  tres veces al dia» (trig_011uRD7DQp5Z6wkRjBNu4BQR), 07:15, 14:15 y 21:15
  de Madrid. Despierta SIEMPRE la misma sesion fija,
  session_016rymfNCNtFYU8RGFHvUGy5 («PEPE — Turnos del gestor (NO BORRAR)»),
  que tiene el repositorio dentro y
  empuja a main. La de antes abria una sesion nueva SIN repositorio y moria
  en tres minutos: una rutina no puede llevar repositorio, una sesion si.
  Probado el 27/09 a las 09:21 UTC por el camino programado: desperto la
  sesion fija y vio el repo y este documento.
  **OJO: el boton «disparar ahora» NO sirve para probarla**: ignora la
  sesion fija y abre otra vacia (paso el 27/09 09:17). Para probar, una
  rutina de un solo disparo con hora (run_once_at) a la sesion fija.
  La sesion fija no puede mandar avisos al movil: su resumen queda en la
  sesion y en este documento.
- La rutina «Pepe: el cierre de la jornada 9» (trig_01PnAXQSyaryBqT7Yku9DAP3,
  16/10 10:45 UTC) despierta la sesion fija. La de la J8
  (trig_01ANZwEgrZL4o5Fh84KEjZQj,
  09/10 16:00 UTC) tambien despierta la sesion fija desde el 27/09. La vieja
  (sin repositorio) esta borrada.
- **Permisos (27/09, ampliados a las 23:00):** `.claude/settings.json` deja
  correr python, git, pip y curl sin aprobacion, y editar cualquier fichero. Sin eso el filtro de seguridad bloqueaba la verja con un
  interruptor puesto. Claude NO puede tocar ese fichero (el filtro lo trata
  como automodificacion): si hace falta otro permiso, se le pide al dueno.
- **Horas: al dueno se le habla SIEMPRE en hora de Madrid.**
- Red: desde el 27/09 el dueno dio acceso sin restricciones. Ya se pueden
  bajar los artefactos de cada ciclo de GitHub Actions (diagnostico con lo
  que Pepe vio en esa vuelta): usarlos para medir, no solo la foto del 18/09.
- El repositorio es paistovsky/Bordalas-IA (la carpeta del dueno se llama
  Bordalas-IA-clean; no es lo mismo).

## Bitacora de despertares

- **02/01 07:47 CIERRE DE LA J18** (primer partido hoy 14:00, Rayo-Atletico;
  confirmado en solvency_clock.first_kickoff y en el calendario oficial).
  Caja 2.162.249 sin pujas vivas: por encima de 1 M (el cierre, EN_POSITIVO;
  nada que vender ni cancelar). Once 3-4-3 11/11 y Biwenger ya lo tiene igual:
  Soria; Kike, Iglesias, Quagliata; Fofana, Olasagasti, Guido, Ivan; Yamal,
  Roberto, Boye. Abde sancionado en el banquillo; Iglesias, Quagliata y Yamal
  apercibidos (no sancionados). Yamal vuelve (Flick confirma su vuelta). Nadie
  nuestro juega el Rayo-Atletico. Vueltas de las ultimas 12 h verdes. La
  segunda mirada con el acta la hace el guardian de las 13:14. Turno del
  cierre de la J19 creado (vie 08/01 07:47; Elche-Getafe 21:00, hora MARCA).

- **29/12 18:20 EL MARCADOR (semana de paron, sin jornada).** Puntos igual:
  Pollo 1002, Luismi 928, Pepe 907 (3.o), a -95 y -21 (sin cambios). Sin
  rondas partidas abiertas (J23 en enero). Once: sin jornada. Patrimonio:
  Pollo 149,0 M (-12,9; Raphinha por 47.700.000 con precio 27,53 M), Luismi
  133,0 M (+5,1), Pepe 81,4 M (+2,5). Saldos: Pollo -16.129.970, Luismi
  -5.009.429 (tienen que vender antes del sab 02/01 14:00 o hacen 0), Pepe
  1.672.449 sin pujas. Hecho: Boye recuperado (5.849.900; Luismi 5.131.000,
  Pollo 4.907.000), Isi (2.795.400) y Pathe Ciss (3.104.500) vendidos; ronda:
  Ure +82.900, Lago (1.489.900) y Hinojo (1.169.900); Kochorashvili perdido
  con Pollo (2.107.000 frente a 1.679.900); V6 y NO_PISA. Lo proximo: once
  de la J18 (Yamal vuelve, Roberto juega, Abde sancionado), caja >= 1 M y,
  tras la J18, la mejora de un defensa (Tenaglia) con Javi + Hinojo.

- **29/12 ~13:45 ENCENDIDA BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE** (cola del
  plan, 4c; V6 publicada hoy en main, 8dc89c99, cuatro verjas en verde y paso
  0 en el arbol de la publicacion). La ronda no puja si su puja se resuelve en
  el reparto que cae dentro de las 64 h del cierre de la jornada y deja la
  caja del cierre por debajo de 1 M. Revision de 2 el 26/12 (encender tras
  arreglos; arreglos en la V6); ensayos #51953014285 y #52519550296 (main con
  la V6). Commit: linea del YAML + test_encendido_va_en_el_yaml + paso 0
  rehecho. Mirar: primera vuelta verde y ronda.no_pisa_el_cierre con motivo y
  objetivo 1.000.000. El freno a mano de la ronda (no_pujar) sigue hasta el
  jue 31/12 y se quita el vie 01/01. Marcha atras: quitar la linea del YAML y
  volver la prueba a «nace apagado» en el mismo commit.

- **26/12 12:43 ENCENDIDA BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_EN_SOMBRA**
  (cola del plan, 4d; V5 en main desde las 09:58, primera vuelta
  #51925956316 verde). Solo apunta: cada vuelta la ronda estima la puja
  rival mas alta (subastas parecidas del escaparate) y escribe la estimacion
  y la puja que habria hecho en libro_de_la_ronda.jsonl («segunda») y en el
  estado (la_puja_segun_la_segunda.sombra = true). No cambia ninguna puja.
  Revision de 2 + revision tras los arreglos (wf_b9f3bd26-1d3: 0 diferencias
  en 6.000 estados y 60 fotos); ensayos #51355354608 y #51355458403 (23/12)
  y #51942901546 (hoy, sobre main). Paso 0 en el arbol final. La puja de
  verdad sigue apagada: se decide el mar 05/01 con
  scripts/la_prueba_de_la_segunda_puja.py --sombra (criterio: 0 ganadas
  dejadas). Mirar: primera vuelta verde, sombra = true y write_used sin
  cambios. Marcha atras: quitar la linea del YAML.

- **23/12 10:47 ENCENDIDOS BORDALAS_LA_CAJA_DE_LA_VUELTA y
  BORDALAS_LA_VUELTA_CON_TURNO** (cola del plan, 6; hito 6, en sombra; van
  en pareja: la sombra de la segunda necesita la caja abierta por la
  primera). Cada vuelta abre un libro de caja (saldo, pujas vivas, plazos;
  data/trading/la_caja_de_la_vuelta.json, no va a git) y archiva la anterior
  en libro_de_la_caja.jsonl (va a git desde la segunda vuelta); cada
  escritura a Biwenger queda en escrituras.jsonl con su motor, su resultado
  y, si es una puja, si dejaria la caja del proximo plazo por debajo de 1 M.
  No cambian ni frenan nada y un fallo suyo no para la vuelta. Revision de 2
  (wf_c422e4db-d78); ensayo #51302770936 verde (266/266, ninguna escritura,
  write_used NO). Hoy la caja esta en 3.204.749 sin pujas (Castrin y
  Kochorashvili perdidos en el reparto). Mirar: primera vuelta verde y
  libro_de_la_caja.jsonl en la segunda. Marcha atras: quitar las dos lineas.

- **22/12 18:13 EL MARCADOR (J17 pagada a las 16:10).** J17: Pollo 71,
  Manzagool 71, Luismi 70, Pepe 70 (+2,1 M de premio). Total: Pollo 1002,
  Luismi 928, Pepe 907 (3.o): -95 frente a Pollo (-1 en la semana) y -21
  frente a Luismi (igual). Sin rondas partidas abiertas (J8 pagada el 10/12).
  Once: mejor posible a toro pasado 74 contra 67 de la suma de los nuestros
  (Abde 8 en el banquillo y Guido 1 de titular; 3-4-3 daba +7); ningun
  titular sin jugar. Patrimonio: Pollo 161,9 M (+7,2), Luismi 127,9 M
  (-0,8), Pepe 78,9 M (+4,5). Caja 3.204.749 con 4.349.800 de pujas vivas de
  la ronda (Castrin y Kochorashvili, mie 07:00). Hecho: Cabrera vendido,
  Guridi fichado (1.019.900), Ramon vendido, SIN_COMPRA_V10, la V4. Lo
  proximo: once de la J18 (Yamal/Isi, Abde sancionado), caja >= 0 en la J18
  y una mejora en el medio en el paron sin pagar de mas.
- **22/12 10:47 ENCENDIDO BORDALAS_SIN_COMPRA_V10** (cola del plan, 5c; hito 4
  «menos escritores», docs/LOS-ESCRITORES.md). El BUY de V10 va en sombra (no
  puja; el libro de posiciones se sigue reconciliando) y la salida de V10.6
  (EXIT_LISTING: CUT_LOSS, TAKE_PROFIT, ROTATE_CAPITAL) no publica a nadie;
  CANCEL_COUNTER y RAISE_COUNTER siguen. Por que: V10.6 intenta publicar a
  Roberto (CUT_LOSS) en cada vuelta y solo lo frena «proteger»; la guarda de
  publicar no mira «conservar». (Correccion: la puja por Rudiger, 3.000.053,
  perdida el dom 20/12, NO fue de V10: la puso la ronda de la manana el sab
  19/12 14:14, a credito.) Revision de 2 (wf_0cb10edb-9ca, bloque del
  revisor B). Ensayo #51026736855 en una rama con la orden sin los 11
  temporales en «proteger»: ni EXIT_LISTING ni LIST_FOR_SALE de Roberto,
  bloque sin_compra_v10 activo. PERO el motor viejo (LIQUIDITY_MAINTENANCE,
  LIST_FOR_LIQUIDITY) habria publicado a Soria (portero titular, en
  «conservar») por 6.590.000: la liquidez no mira «conservar», solo
  «proteger». Por eso los de «conservar» se quedan en «proteger» hasta avisar
  al dueno con 6 h. La orden va en un commit aparte (plan y esceptico,
  wf_7be4e6bc-8b4): sale Marc Santos de «proteger»; Ciss, Guido e Isi ENTRAN
  en «proteger» (siguen en «conservar»), todo hasta el final de la J18: Isi
  puede quedar fuera del once escrito si juega Yamal y el cierre lo venderia
  sin aviso. 15 protegidos = 15 conservados; solo Marc Santos queda libre.
  Paso 0: 92 interruptores. Mirar la primera vuelta: sin «Verificando
  EXIT_LISTING», write_used NO y bloque sin_compra_v10. Marcha atras: quitar
  la linea del YAML.
- **19/12 07:47 CIERRE DE LA J17** (primer partido hoy 14:00, Sevilla-Racing;
  confirmado en solvency_clock.first_kickoff). Caja 1.508.549 sin pujas vivas:
  por encima de 1 M (el cierre, EN_POSITIVO toda la semana; nada que vender ni
  cancelar). Once 3-5-2 11/11 y Biwenger ya lo tiene igual: Soria; Kike,
  Iglesias, Javi; Fofana, Olasagasti, Ciss, Guido, Ivan; Roberto, Isi. Todos
  «ok» salvo Iglesias apercibido (no sancionado). Vueltas de las ultimas 14 h
  verdes. La segunda mirada con el acta la hace el guardian de las 13:14. Turno
  del cierre de la J18 creado (sab 02/01 07:47; Rayo-Atletico 14:00). La
  manana del 08:22 ya mira el plazo de la proxima ronda (J18), no el del 19/12.
- **16/12 11:00 ENCENDIDO BORDALAS_EL_CIERRE_DEJA_EL_COLCHON** (cola del plan,
  5; remedio de caja de la J17). El cierre de la jornada primero elige lo
  mismo que hoy para llegar a 0 y despues anade lo que falte hasta 1 M; por
  debajo del 90 % solo vende lo justo para llegar a 0; si con el objetivo da
  ERROR, decide otra vez con 0. Revision adversarial (2 + posterior, 45.000
  casos: nunca peor que hoy); hacia atras J8-J16: 0 puntos perdidos. Ensayo
  #49767804414 verde (264/264, ninguna escritura; el cierre FUERA_DE_LA_VENTANA
  a 75 h). Paso 0 con 92 en el arbol final. Hoy la caja esta en +1,51 M sin
  pujas (Cabrera vendido el mie 07:15 por 4.856.000; la puja de la ronda por
  Ruibal, retirada): en la J17 solo actua si algo la baja de 1 M. Vigilar el
  mie 22:07, mie 23:07 y jue 07:15 (sin ERROR, objetivo 1 M). Marcha atras:
  quitar la linea del YAML (y devolver la prueba a `ENV not in yaml`).

- **15/12 18:20 EL MARCADOR (J16 pagada a las 17:09).** J8 aplazada: Pollo 74,
  Pepe 47, Luismi 29. J16: Pollo 66, Luismi 59, Manzagool 59, Mex 57, ...
  nosotros 45 (6.º; +1,45 M con 100 k de puesto). Total Biwenger: Pollo 931,
  Luismi 858, Pepe 837 (el 08/12: 791, 770, 745). Semana: -48 frente a Pollo,
  +4 frente a Luismi. El once de la J16 fue el mejor posible con la plantilla
  que habia (banquillo: Herrera 3 como portero suplente, Ramon 0, Yamal
  lesionado): 0 puntos perdidos por el once. Patrimonio: Pollo 154,7 M, Luismi
  128,7 M, Pepe 74,4 M (+12,5 / +1,6 / +1,8 en la semana). Caja: -3.347.451
  (con el premio). Hecho: Soria (6 en la J16), Fofana (3), version 3.1,
  carril y rotacion fuera, orden al 28/12. Lo proximo: caja de la J17 >= 1 M
  sin vender titulares (Cabrera, 40 % en FF, en venta si el dueno no dice que
  no), el once de la J17 sin Cabrera y el paron para la plantilla.

- **15/12 13:30 VERSION 3.1 EN MAIN Y RAFAGA 4: BORDALAS_SIN_CARRIL
  ENCENDIDO Y BORDALAS_LA_ROTACION FUERA.** La version del 15/12 (V2 + V3 +
  V3.1 + el colchon del cierre, todo apagado) entro en main a las 12:58
  (f1b50652; cuatro verjas en verde, con los 97 solo la roja conocida de
  BORDALAS_ENSAYO); la primera vuelta (13:07) salio verde e igual que antes.
  Rafaga 4 (cola del plan): el carril de la rendija deja de pujar (puja con
  toda la caja y sin colchon: con la caja en positivo antes de la J17 se
  podia comer el 1 M; el 11/12 repujo 15 veces por Herrera encima de la
  orden) y la rotacion se apaga (una pareja en dos meses; tercer escritor
  del once). Nada abierto: 0 parejas, 0 pujas RENDIJA vivas. Revision
  adversarial (2 y un verificador): GO; verja 264/264 con 36; paso 0 en el
  arbol final; ensayo #49538946018. Vigilar en la primera vuelta:
  carril.blocked_by = SIN_CARRIL (que no haya pujas no prueba nada: con
  -4,8 M el tope ya era 0) y la rotacion APAGADA. Hallazgo de la revision:
  V10.6 intenta publicar a Roberto (CUT_LOSS, 7,48 M) en cada vuelta y solo
  lo frena «proteger» (la guarda de publicar no mira «conservar»):
  BORDALAS_SIN_COMPRA_V10 va el mar 22/12 en su propia rafaga y los 12 no
  salen de «proteger» hasta despues. La orden caduca el lun 21/12 23:59 con
  la J17 acabando: se alarga antes del sab 14:00. Marcha atras: volver a
  poner BORDALAS_LA_ROTACION y quitar BORDALAS_SIN_CARRIL.

- **11/12 12:45 CIERRE DE LA J16 (primer partido hoy 21:00, Elche-Sevilla;
  first_kickoff confirmado).** Caja: saldo 4.832.149 - puja viva Sergio
  Herrera 1.579.900 = 3,25 M (>= 1 M). Once 5-3-2 guardado y recomendado, 11
  de 11 sanos (Iglesias y Abde apercibidos, sin sancion). Vueltas verdes.
  Segunda mirada a las 20:12 (once oficial del Sevilla: Kike, Iglesias y
  Fofana). Turno del cierre de la J17 creado: sab 19/12 07:47 (primer partido
  14:00, Sevilla-Racing).

- **09/12 23:15 J8 APLAZADA JUGADA: Rayo 0-5 Athletic.** Unai López
  (vendido, sigue en nuestro once de la J8) jugó y sacó 2 (amarilla, cambiado
  en el 74'). Biwenger aún no publica los puntos por manager de la J8 (la
  clasificación solo suma rondas cerradas). H13 se decide con el cierre de
  la ronda: si nuestra J8 pasa de 44 a 46, los vendidos puntúan; si queda en
  40, es -4; si en 44, es 0. Vuelta de las 23:07: puja por Fofana viva
  (7.309.900); el cierre da FALTA (-5,46 M) sin vender a nadie; plantilla de
  15 intacta.

- **09/12 19:40 FOFANA EN LUGAR DE PEPELU (pregunta del dueño).** Tres
  revisiones independientes (puntos J16-J21 con el xP calibrado, puja y
  rivales, código simulado vuelta a vuelta con el reloj falso). Fofana
  (Sevilla, 6,01 M, FF 95 %) da ~1,9 pts más por jornada que Pepelu. Se
  paga con Remiro, Dani y Boyé (lesionado, baja en la J16). Puja 7.309.900
  (+21,6 %). Caja al empezar la J16: 3,17 M si se gana, 4,49 M si se pierde.
  Se salta a sabiendas la doctrina «no se propone vender a pérdida» con
  Boyé (costó 5.989.900; oferta 4.554.700): manda la del dueño, «la
  inversión son PUNTOS». Orden en 0cb2bac7 (verja verde, 19:42), antes de
  la vuelta de las 20:07, así que la puja por Pepelu no llega a entrar.
  Comprobación: 20:24.

- **09/12 12:45 EL APLAZADO DE LA J8 (Rayo-Athletic, hoy 20:00).** La fecha
  sigue igual en el calendario LALIGA_OFFICIAL. Caja: saldo 1.848.449 y 0 en
  pujas vivas (>= 0 a las 19:59). La puja por Pepelu no entra hasta las 20:07
  (EL_RELOJ). No tenemos a nadie del Rayo ni del Athletic. La veda sigue: no
  se ha guardado once desde el 04/12. Vueltas verdes. Los puntos de la J8 se
  apuntan tras la vuelta de las 23:07.

- **09/12 12:40 ENCENDIDO BORDALAS_EL_CERO_DE_FF** (cola del plan, mie
  09/12). Comprobado antes: las paginas de FF de seis equipos (Real Madrid,
  Atletico, Betis, Villarreal y Barcelona, con Europa esta semana, y
  Valencia) leen la J16 (opcion elegida «Jornada 16»); Copa y Europa salen
  con su propia numeracion («Jornada 2» la Copa R2, 1-6 la Champions):
  ninguna con un numero de LaLiga, asi que su 0 % nunca es «de la misma
  jornada». Solo lo lee el once que se escribe (el cierre y el parte vende
  siguen ese once). Hoy no cambia el once de la J16 (solo Boye, lesionado,
  y Yamal, Dios, estan al 0 % de la J16); actua entre el mie ~23:00 (fin de
  la veda) y el vie 21:00. Revision adversarial (2): ENCENDER con arreglos
  (las dos pruebas que exigian que faltara del YAML, cambiadas en el mismo
  commit). Ensayo #48275126234 verde (5-3-2 con Soria). Verja con el reloj
  del mie 23:07 y del vie 20:07: solo faltaba el paso 0. Paso 0 con 84 en
  el arbol final. Vigilar: el once guardado tras la veda (mie 23:07) y el
  del vie 20:07. Pendiente (antes de febrero): con la J23 parte 2 el
  calendario apunta a la J24 (CERO y SIN_DATO no actuarian en esa fase).
  Marcha atras: quitar la linea del YAML.

- **08/12 18:20 EL MARCADOR (J15 pagada a las 16:10).** J15: Manzagool 69,
  Pollo 68, Mex 64, ... nosotros 48 (+100 k de premio de posicion), Luismi 32.
  Total Biwenger (con la J23 parte 1): Pollo 791, Luismi 770, Pepe 745 (el
  01/12: Luismi 681, Pepe 680, Pollo 677). Semana: -49 frente a Pollo, -24
  frente a Luismi; casi todo en la J23 adelantada (17 frente a 57 y 46). El
  once fue el mejor posible en la J15 (47/47) y en la J23 (16/16): 0 puntos
  perdidos por el once; lo que falta es plantilla (portero, medio). J8
  pendiente del mie (Pollo 74, Pepe 44, Luismi 30 o 0). Patrimonio: Pollo
  142,2 M, Luismi 127,1 M, Pepe 72,6 M (+6,2 / +2,0 / +0,7 en la semana).
  Hecho: mejora apagada (Barrios), Abde, Soria (portero, desde la J16), veda,
  sin dato, V1. Lo proximo: Soria, un medio del hito 2, EL_CERO_DE_FF.

- **08/12 ENCENDIDO BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO** (cola del plan,
  mar 08/12; caso Cabrera J15). Revision adversarial de 2: ENCENDER sin
  bloqueantes; verja entera verde con el reloj real (veda activa) y con el
  del vie 11/12 20:07 y un tablero con la CONFIRMADA del Sevilla (la unica
  roja con reloj falso, test_el_marcador_de_la_carrera_v1, cae con cualquier
  RELOJ_FALSO). Hoy no cambia el once (no hay confirmadas). En la J16 solo
  actua el vie ~20:00-21:00 sobre Kike e Iglesias. Blindaje doctrina 104 en
  4 guardias. Vigilar el vie 19:07 y 20:07: metadata.sin_dato del tablero y
  que un suplente confirmado nuestro no entre en el once escrito.

- **08/12 02:20 AVERIA DE 2 VUELTAS (00:07 y 01:07) Y ARREGLO.** Al empezar
  a actuar la veda del aplazado (mar 00:00), la verja tumbo el ciclo:
  `test_el_once_que_se_puede_escribir_v1` no quitaba
  BORDALAS_LA_VEDA_DEL_APLAZADO (doctrina 104) y, con el calendario real, la
  veda le bloqueaba el SAVE_LINEUP que prueba. Arreglado en 35c8b0f9 (verja
  entera verde con la veda activa y el calendario real); la vuelta de las
  02:07 sale verde, no guarda el once y el Rayo-Athletic sigue en el
  calendario. Sin escrituras perdidas (la puja por Soria ya estaba viva).
  LECCION: un interruptor que actua por ventana de tiempo se prueba con la
  verja DENTRO de la ventana (reloj congelado o esperar a la primera vuelta
  dentro), no solo el dia que se enciende.

- **07/12 12:00 ENCENDIDO BORDALAS_LA_VEDA_DEL_APLAZADO** (plan del gestor,
  cola del lun 07/12; regla R3). Del final de la J15 (lun ~23:00) al final
  del Rayo-Athletic de la J8 (mie 09/12 ~23:00) no se guarda el once: en el
  de la J8 sigue Unai Lopez (Rayo, vendido) y en las partes aplazadas de la
  J1 y la J6 los vendidos puntuaron. Si con rollingLockout Biwenger lo saca
  igual, guardar un once no ganaria nada (no tenemos a nadie del Rayo ni del
  Athletic). La rotacion no tiene parejas abiertas y la mejora esta apagada.
  Comprobar: ninguna SAVE_LINEUP del mar 00:07 al mie ~23:00 (motivo
  LA_VEDA_DEL_APLAZADO) y el once de la J16 guardado desde el mie ~23:07
  (si el jue por la tarde no esta, a mano). Revision adversarial (2):
  ENCENDER sin bloqueantes. Vigilar: (1) que el calendario siga trayendo el
  Rayo-Athletic el mie 20:00 (sin el, la veda no actua y el once se
  guardaria el mar); (2) la rotacion (CAMBIAR_EL_ONCE) no pasa por la veda,
  pero no tiene parejas abiertas; (3) nadie usa a mano live_lineup.py
  --live ni bordalas.py mar-mie; (4) Remiro solo se vende desde el jue
  10/12 07:00 (`desde` en vender_si_ficha) para no dejar un hueco en el
  once durante la fase de la J8; (5) al pagarse la J8, apuntar si Unai
  sumo (la J8 uso su propio once), -4 o 0: decide el H13.

- **05/12 00:15 CORRECCION DEL CASO CABRERA (investigacion + esceptico).**
  **Cabrera NO fue titular en la J15**: la pagina CONFIRMADA de FF del
  Espanyol lo da `isSuplente` al 0 % (centrales: Riedel y Drkusic); Pol
  Lozano y Selu Diallo, igual. El 4-4-2 con Ramon de las 20:07 era el once
  BUENO, aunque por un motivo equivocado: a las 19:12 FF servia la confirmada
  solo con las filas de los once titulares, y quien no tenia fila se quedo
  sin dato (no al 0 %). El nombre SI casa («Cabrera» = «Leandro Cabrera»).
  Las entradas de las 20:20 y 21:20 de abajo estan MAL: no se perdieron
  puntos, y el 5-3-2 que se pidio a mano habria alineado a un suplente (no
  llego a ponerse). El fallo de verdad era el contrario: con el banquillo ya
  publicado (21:07), Pepe queria volver a meter a Cabrera al 0 % porque la
  vara da a un Clave un 50 % de salir desde el banquillo. **Arreglo
  `BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO` (apagado, en main):** quien no sale en
  la confirmada queda al 0 % y el suplente confirmado no sale del banquillo
  en el once que se escribe; un titular nuestro del once sin dato conserva
  el ultimo dato del dia (nunca con una confirmada, ni con su jornada
  ilegible; ok o apercibido). Verja 244/244 sin y con el interruptor.
  futbolfantasy_board.json va ahora al artefacto de diagnostico. **Encender
  lun 07 o mar 08** (un interruptor por rafaga), antes de la J16.

- **04/12 22:20 (chat del dueno: «Todo al panel web. Consume el minimo de
  tokens, pero gana la liga»).** (1) EL PANEL DEL GESTOR (81356168): los
  agentes apuntan con `python3 scripts/apuntar_en_el_panel.py TIPO "TITULO"
  "TEXTO"` en docs/EL-PANEL-DEL-GESTOR.json; status.json lo publica como
  `gestor` y Inicio lo pinta arriba. **Regla nueva: lo que antes se contaba
  en el chat va al panel; al chat solo lo que el dueno tenga que hacer a
  mano.** (2) MODO LIGERO: sin workflows salvo para decidir una compra o
  venta o para la revision antes de encender. Apagadas (no borradas): el
  mercado de la manana, el informe del dia, la jornada en vivo (no puede
  actuar: el once no se toca con la ronda empezada), el laboratorio de la
  otra sesion, el gestor de 3 rafagas y sus dos turnos duplicados (J8 y
  J16; los de esta sesion se quedan). La caza del medio entra en la
  supervision de las 08:22 (que ahora tambien mira los ciclos rojos). El
  laboratorio de rivales, una vez al dia (20:47). El parte, sin workflow.

- **04/12 21:20 (rafaga de la noche; la J15 ya ha empezado).** Ciclos
  verdes (#3406 a #3413). Caja al saque: 5.908.249 - Tarrega 2.209.543 =
  +3.698.706: la J15 puntua. **El fallo de las 20:07 (entrada de las 20:20
  del chat del dueno):** Pepe saco del once a Cabrera, titular confirmado,
  porque el tablero de FF no lo caso (nombre distinto: «Leandro Cabrera»)
  y sin dato lo trato como fuera. No se si el dueno lo devolvio a mano
  antes de las 20:45 (lo veremos en el punto de Cabrera). **Arreglo
  pendiente para el sab 05/12 (no hoy, viernes):** un titular sin dato en
  la ultima vuelta antes del cierre no cae del once (ultimo dato bueno o
  no se toca). Lo apunto como trabajo del gestor si el chat del dueno no
  lo coge antes del sab 14:15.

- **04/12 20:55 (laboratorio de la noche).** Antes de la J15 (21:00): **Pollo
  pasa de -8,59 M a +833.837 y de 17 a 14 fichas** (vende 3 en el dia; aun no
  estan en el tablon del repo); llega en positivo, como siempre, vendiendo
  justo antes. **Luismi**: 19 fichas (las 5 del barrido de las 07:05), caja
  6,49 M. Patrimonio: Pollo 136,0 M, Luismi 125,1 M, nosotros 71,9 M.
  Nosotros: saldo 5.908.249, puja de la rendija por Tarrega (sab 07:00):
  saldo - pujas +3.698.706. Rastreador al dia. Nada que construir (viernes).

- **04/12 20:20 (segunda mirada de la J15: ~~FALLO DE PEPE~~ MAL: ver la correccion del 05/12 00:15; Cabrera era suplente).** Acta oficial del
  Alaves-Espanyol (FF): Boye 100, Roberto 100 y **Cabrera titular**. Pero la
  vuelta de las 20:07 (#47404925984) **guardo un 4-4-2 sin Cabrera y con
  Ramon**: en el status.json de esa vuelta Cabrera sale con
  starter_probability None, consenso null y weekly_expected_value None (el
  tablero de FF, actualizado a las 19:12 UTC con las alineaciones
  confirmadas, no lo casa: en las confirmadas sale como «Leandro Cabrera»?),
  y sin dato el monitor lo trata como fuera. **Se pide al dueno el 5-3-2 a
  mano antes de las 20:45** (Remiro; Kike, Cabrera, Iglesias, Javi, Marc
  Santos; Olasagasti, Ivan, Dani; Roberto, Boye). **A ARREGLAR (no hoy):** un
  jugador sin dato del tablero en la ultima vuelta antes del cierre no puede
  caer del once (usar el ultimo dato bueno, o no tocar a un titular sin
  dato); investigar el casado de nombres de FF con alineacion confirmada.

- **04/12 14:20 (rafaga de la tarde; J15 hoy).** Ciclos verdes (#3403 a
  #3406). Saldo 5.908.249 - Tarrega 2.209.543 = +3.698.706 a 40 min del
  plazo de las 15:00: nada nuevo. Rafaga de las 21:15 confirma el saque.

- **04/12 12:55 (turno del gestor del cierre de la J15).** El chat del
  dueno ya hizo el cierre (entrada de arriba): no lo repito. Comprobado:
  vuelta de las 12:07 (#3404) verde; saldo 5.908.249 - Tarrega 2.209.543 =
  **+3.698.706**: la J15 puntua. Creados los turnos del gestor (sus turnos
  son de su chat): **aplazado J8 Rayo-Athletic mie 09/12 12:52**
  (trig_015UqxNKU7cGfEUTpavznZ3h) y **J16 vie 11/12 12:52**
  (trig_01KLZgpg1Wp69h4HxkgfVAah; crea el de la J17).

- **04/12 12:55 (turno del cierre de la J15, chat del dueno).** Primer
  partido confirmado: **hoy 21:00 Alaves-Espanyol** (los 10 de la J15 con
  fuente LALIGA_OFFICIAL). **Caja:** saldo 5.908.249, puja viva de la
  rendija por Tarrega 2.209.543 (sab 07:00): saldo - pujas **+3.698.706**
  (solvency_clock: deficit 0; plazo T-6 14:45). **Once:** 5-3-2 guardado por
  Pepe sin Yamal (Biwenger ya lo marca lesionado): Remiro; Kike, Cabrera,
  Iglesias, Javi, Marc Santos; Olasagasti, Ivan, Dani; Roberto, Boye; 11 de
  11. **Ciclos** de hoy verdes (07:07 a 12:07). Segunda mirada: el aviso del
  vie 20:12 (once oficial del Alaves-Espanyol). Turno del cierre de la J16
  creado (vie 11/12 12:45; primer partido Elche-Sevilla, aun MARCA). El de
  la J8 aplazada (mie 09/12) ya existe. Nada a mano.

- **04/12 10:55 (laboratorio de la manana: el barrido de Luismi).** Sus 5
  compras del reset de las 07:05, con el precio del dia que salieron:
  **Soler +1,3 % (bajaba; 4,43 por partido) y Ceballos +0,0 % (bajaba; 4,25)**:
  medios que puntuan, al precio, sin rival; **Boyomo +8,9 % y Boselli +7,6 %
  (subian)**: nos gano a Boyomo con 130 k mas (nuestra rendija puja a ~+0,2
  %); Arnau Ortiz +14,4 % (250 k). Lo nuevo: Luismi compra MEDIOS que dan
  puntos aunque bajen (es la plaza donde nos saca 2,8 por jornada) y paga
  prima solo por los que suben. Rastreador al dia (su tramo 1-3 M: mediana
  +1,3 %, p90 +13,1 %). Nada que construir hoy (viernes): la R1 (medio
  titular, FF >=80, >=4 por partido, <=4 M) sigue siendo la respuesta; Soler
  no la pasaba (FF 60 para la J15).

- **04/12 08:35 (supervision de la manana).** **Biwenger ya marca a Yamal
  'injured' y Pepe guardo solo el 5-3-2** (Remiro; Kike, Cabrera,
  Iglesias, Javi, Marc Santos; Olasagasti, Ivan, Dani; Roberto, Boye): no
  hace falta el cambio a mano de las 20:12 (el aviso lo comprobara igual).
  **Luismi barre el reset de las 07:05: Soler (4.850.001), Ceballos
  (2.581.000), Boyomo (1.623.000, nos gana: 1.493.559), Boselli (732.000) y
  Arnau Ortiz (286.000)**, con la caja de Oyarzabal y el premio de la J23.
  La rendija puja ahora por **Tarrega** (Valencia, DEF, 2.209.543, FF 80,
  sube +40 k, sin noticias de lesion; vie 07:00 -> sab 07:00, viva al
  empezar la J15: saldo - pujas **+3.698.706**). Orden sin nada que limpiar.
  Mercado de hoy: ningun objetivo; ningun medio que pase la R1 (Pablo
  Martinez 50 %, 3,4 por partido).

- **04/12 08:20 (rafaga del vie, dia del cierre de la J15; leida tras la
  vuelta de las 08:07).** Ciclos verdes (#3389 a #3400). **Boyomo
  PERDIDO** (1.623.000). Saldo **5.908.249**; puja nueva por **Tarrega
  2.209.543** (sab 07:00): saldo - pujas = **+3.698.706**: la J15 pasa el
  plazo de las 15:00 en verde. Viernes: nada se enciende. Turnos de la J15:
  chat del dueno 12:45, gestor 12:52.

- **03/12 21:20 (rafaga de la noche).** Ciclos verdes (#3383 a #3390).
  **Dos golpes:** (1) **Yamal lesionado hasta despues de Navidad** (parte de
  las 19:08); el once de la J15 sale 5-3-2 con Marc Santos. (2) J23
  adelantada: **nosotros 17**, Luismi 57, Pollo 46: la general se nos
  escapa unos 40 puntos. Saldo **5.908.249** (+510.000 del adelantado),
  puja viva Boyomo 1.493.924: +4.414.325 para la J15. **Debate para el
  dueno:** con ~4,4 M libres y sin Yamal 4-5 jornadas, el dinero solo sirve
  si acaba en puntos: un delantero titular que juegue ya vale mas que la
  caja quieta. Yamal NO se vende (regla del dueno). Lo planteo al chat del
  dueno; la compra la decide la mejora del once o una `fichar`, no yo esta
  noche (jueves). Turno del gestor de la J15 en pie (vie 12:52).

- **03/12 20:55 (laboratorio de la noche).** Pagada la J23 adelantada
  (roundFinished 17:04, `step: 1`): **Luismi 57, Pollo 46, nosotros 17**
  (Remiro 2, Yamal 15 con Super Pica), Mex 11, Manzagool 6. Llevaban
  jugadores del Real Madrid (0-4 en Anoeta), el Barca y el Atletico; solo
  jugaban esos cuatro equipos y nosotros teniamos dos. La clasificacion de
  Biwenger aun no lo suma (681/680/677): la J23 se cierra en febrero. Sin
  subastas ni ventas desde la manana. Cajas: Luismi 16,56 M (Oyarzabal +
  premio), Pollo -8,59 M (tiene que vender antes del vie 21:00), nosotros
  5,91 M. Rastreador sin cambios de fondo. Nuestras tacticas: la rendija
  con Boyomo viva (vie 07:00); cartera solo Marc Santos; caja de la J15
  +4,41 M.

- **03/12 19:45 (idea del dueno: «los que juegan fuera y contra grandes
  puntuan menos»; workflow de 3 con esceptico).** Medido con TODA la liga
  (552 jugadores, 4.329 actuaciones, sistema 5 + Super Pica, cada jugador
  contra su propia media): **contra Barca, Madrid y Atletico** los de campo
  puntuan menos (DEF x0,65, MED x0,85, DEL x0,75; aguanta en las dos mitades
  y con datos solo anteriores; el Betis NO: x1,00). **Casa/fuera no sirve
  para decidir** (acierta el 51 %) y al portero no se le ajusta. Prueba de
  decision: el ajuste top-3 acierta el 60 % y gana +0,9 por cambio; los
  factores actuales de Pepe (sede + top-6 + valor), el 54 % (no
  significativo). **El once de J15, J16 y J17 no cambia:** 5-3-2 con Javi
  tambien en el Camp Nou (2,46 frente a 0,98 de Ramon). Pepe NO usa el
  calendario en el once (`BORDALAS_EL_CALENDARIO_EN_EL_ONCE` apagado, y con
  factores que no aguantan). Se rehace con solo top-3 (DEF 0,65 / MED 0,85 /
  DEL 0,75, portero 1,0) y se enciende antes de la J18 (03/01, primera
  jornada en que pesa: Espanyol-Barca, Cabrera y Roberto).

- **03/12 19:05 (parte: YAMAL LESIONADO).** Parte oficial del Barca (14:42):
  biceps femoral; no vuelve hasta despues de Navidad (J15, J16 y J17). FF
  0 %, Biwenger aun 'ok': **el monitor lo deja en el once** (vara Dios,
  KEEP_LINEUP en todas las vueltas de hoy). Nadie lo vende (el parte lo
  excluye por nombre; `proteger`). Once de la J15: 5-3-2 con Marc Santos;
  si Biwenger no lo marca antes del vie 20:07, el dueno lo pone a mano tras
  esa vuelta y antes de las 20:45 (aviso del vie 20:12). Sin fichajes (el
  esceptico: Fer Nino no cabe y resta; Soler pasa el tope). Saldo 5.908.249
  (+510.000 de la J23 adelantada).

- **03/12 15:05 (estudio de puntos perdidos, J1-J14; workflow de 3 con
  esceptico).** Puntos de cada jugador de la API de Biwenger (sistema 5,
  AS+SofaScore; **la Super Pica suma**: +14 para nosotros), cuadrados al
  punto con el tablon en las 16 partes pagadas. **1) La J8 sigue abierta**
  hasta el Rayo-Athletic (mie 09/12 20:00): provisional Pollo 74, nosotros
  44 (Unai Lopez, ya vendido, puede sumar: los vendidos puntuaron en las
  partes aplazadas de la J1 y la J6). Al cerrarla, **Pollo ~751, nosotros
  ~724**; lo de Luismi depende de su J8 (empezo en -57.812, como su J4, que
  cobro). **2) Nuestros onces ya sacan casi todo** lo que da la plantilla:
  680 de 740 a toro pasado, pero solo 4-5 previsibles. **La diferencia es
  la calidad de las plazas 4-11, sobre todo el medio** (4,0 por plaza; Luismi
  6,8 con medios de 10,5 M). **Reglas que aguantan:** R1 un medio titular
  (FF >=80, >=4 pts/partido, <=4 M; +1,5/jornada; a la lista de objetivos,
  solo con caja hasta el mie 22:00); R2 un recambio sano por linea (Marc
  Santos protegido tambien para la J16); R3 nadie guarda once entre el final
  de la J15 y el del Rayo-Athletic (Unai) - a construir; R4 el viernes de
  20:05 a 20:45, el once oficial del primer partido (Boye) - vuelta extra a
  mano si hace falta. **Descartadas:** segundo portero (0 ceros de portero
  en J1-J14), equipos grandes (a igual precio no puntuan mas), cambiar el
  dibujo o el factor de linea (-4 en J10-J14).

- **03/12 14:20 (rafaga de la tarde).** Ciclos verdes (#3377 a #3383),
  las tres ultimas con EL_LIBRO_DE_LA_RONDA encendido (chat del dueno,
  bad8360, 11:45; solo anota, por orden del dueno de acelerar). **Nota del
  gestor (debate, no lo toco):** es un encendido en jueves, contra la
  regla de «nada se enciende jue/vie»; lo acepto porque solo escribe un
  libro y lo pidio el dueno, pero el de CUALQUIER_SUBIDA debe esperar al
  sabado como dice su chat. Saldo 5.398.249 - Boyomo 1.493.924 =
  +3.904.325 para la J15.

- **03/12 12:20 (el libro, comprobado; la palanca, lista).** Primera vuelta
  con `EL_LIBRO_DE_LA_RONDA` (12:07, #47092789420): verde; una linea del dia
  03/12 con saldo real 5.398.249, corte CERCA_DE_LA_JORNADA (32,8 h) y los 20
  del mercado con su freno (15 NO_SUBE, 3 ESTADO, 1 PUJA_VIVA, Boselli
  CANDIDATO: pasaria los filtros). Guardado por los libros (5cbf614d).
  **`CUALQUIER_SUBIDA` gana el modo SOLO CON CAJA** (9b2c2fbf, apagada): con
  la proxima ronda partida o a menos de 64 h, cada puja cabe en saldo -
  pujas vivas; y el test de la puerta ya no depende del reloj real (punto F
  del esceptico). --con verde en 3.11 y 3.13. **Se enciende el sab 05/12**
  si la J15 empieza con saldo - pujas >= 0, con ensayo, paso 0 y una
  revision corta del codigo nuevo.

- **03/12 11:45 (acelerar: orden del dueno, «hay que acelerarlo y ponerlo
  en funcionamiento ASAP»).** Revision adversarial (workflow de 4: cuando
  mira Biwenger la caja, semana simulada, laboratorio de la mejora y
  esceptico). **1) Biwenger mira la caja al primer partido** en las rondas
  enteras: 29 casos de rojo a mitad de ronda entera (Luismi 6, Pollo 7,
  nosotros 7 con el saldo real de la API) y todos cobraron; el unico
  castigo es la J6 de Luismi (ronda partida, rojo al primer partido).
  `rollingLockout` aun sin probar: el pago de la J15 (mar 08/12 ~17:05) lo
  dira. **2) Se enciende HOY `BORDALAS_EL_LIBRO_DE_LA_RONDA`** (solo anota;
  la fuga de la verja ya arreglada en 4ce56551; --con verde en 3.11 y 3.13;
  ensayo #50). **3) `CUALQUIER_SUBIDA` ESPERA:** encendido ya, lo de sabado
  a lunes habria que venderlo antes de la J8 aplazada (mie 20:00, ronda
  partida: el precedente es la J6 de Luismi) con solo Ramon fuera del once;
  la mejora puede ademas dejar -1 M a 64 h; y la ronda puja entre 40 y 64 h
  y el cierre vende para pagar pujas que podria retirar (choque 1). El
  esceptico acepta adelantarla al **sabado** solo en version «solo con
  caja» cerca de una ronda partida o a menos de 64 h, con el test de la
  puerta arreglado. **4) Laboratorio de la mejora:** vender primero al que
  baja vale poco aqui (~+0,5 M hasta mayo; 1 caso en 7 semanas); elegir al
  que sube ya lo hace SOLO_SI_SUBE. Correccion: la mejora es el 29 % del
  volumen, no el 65 % (la orden, el 37 %).

- **03/12 11:20 (laboratorio de la manana).** Desde anoche: **Luismi vende a
  Oyarzabal al Computer a las 05:22 (11.135.700; comprado el 30/10 por
  10.541.000: +5,6 % en 34 dias, aun subia +30 k)**, horas antes de que se
  resolviera Zabiri (pujo 13.231.000): hizo caja ANTES de saber si ganaba.
  **Pollo gana a Zabiri (14.787.000, +32 %)** y vende a Cancelo (4.425.100);
  queda en **-9,97 M** de caja con la J15 el vie 21:00: tiene que vender ~10
  M antes. Patrimonio: Pollo 133,8 M (-2,6 M desde ayer: el +32 % se paga),
  Luismi 123,3 M, nosotros 71,4 M. Rastreador sin cambios desde las 08:35.
  Nuestras tacticas: cartera solo con Marc Santos (protegido); rendija:
  puja por Boyomo (1.493.924, vie 07:00); caja de la J15 +3,9 M. Lo que se
  aplica: el encendido acelerado de EL_LIBRO_DE_LA_RONDA y CUALQUIER_SUBIDA
  (freno solo en rondas partidas), con su revision adversarial en marcha.

- **03/12 08:40 (supervision de la manana).** **Zabiri: Pollo17 14.787.000
  (+32,3 %)**; nosotros 13.419.900 (+20 %), segundos; Luismi 13.231.000
  (+18,3 %). Pollo vendio a 1952 al Computer a las 07:41 (4.425.100) para
  pagarlo. El rastreador lo confirma: el riesgo era Pollo (su p90 de >=8 M
  era +28,4 %; esta vez +32 %). **Orden limpia:** fuera `fichar` de Zabiri y
  su `vender_si_ficha` (Roberto, Javi y Ramon se quedan); Fer Nino fuera de
  `no_pujar`; **Marc Santos sigue en `proteger` hasta la J15** por otro
  motivo: unico defensa de recambio con Javi en DUDA (quitar el mar 08/12).
  `validar` None. Pepe solo: la rendija puja 1.493.924 por **Boyomo**
  (Osasuna, DEF, FF 70 %, fuera de la Copa para la liga; se resuelve el vie
  07:00). Caja de la J15: 5.398.249 - 1.493.924 = **+3.904.325**, sin
  vender nada. Mercado de hoy: ningun objetivo de la lista (Fer Nino no
  mejora); Soler (MED, 4,79 M, 9 dias bajando, FF sin dato para la J15) no
  cabe en la caja libre: no se ficha. J23 adelantada: Remiro +2, Yamal +14.

- **03/12 08:20 (rafaga del jue, leida tras la vuelta de las 08:07).**
  Ciclos: verdes (#3366 a #3377). **Zabiri PERDIDO**: se lo llevo otro por
  14.787.000 (nuestra puja 13.419.900, +20 %). Roberto, Javi Rodriguez y
  Ramon se quedan (el `vender_si_ficha` solo actua si Zabiri es nuestro).
  Saldo 5.398.249; puja nueva por **Boyomo 1.493.924** (vie 07:00): saldo -
  pujas = **+3.904.325**. La J15 (vie 15:00) en verde sin vender nada.
  Queda la linea `fichar` de Zabiri en la orden: la limpia su chat. Turno
  del gestor de la J15 en pie (vie 12:52).

- **02/12 21:20 (rafaga de la noche).** Ciclos: verdes (#3360 a #3367).
  **Puja por Zabiri colocada a las 19:12** (13.419.900), despues del saque
  de las 19:00: el adelantado puntuo con saldo 5.398.249 y 0 pujas. Se
  resuelve el jue 07:00. Zabiri tocado del tobillo (parte; la puja sigue).
  Jue 08:20: resultado, y si se gana, que salgan las ventas (Roberto, Javi
  Rodriguez, Ramon) para el plazo de la J15 (vie 15:00).

- **02/12 20:55 (laboratorio de la noche).** El rastreador no cambia (las
  subastas se resuelven a las 07:00). Desde la manana, en el tablon solo la
  venta de Pollo al Computer (459.700, 09:52) y el inicio de la J23: todos
  los rivales la empezaron en positivo (Pollo 393.837). **La puja por
  Zabiri esta colocada** (vuelta de las 19:07, 13.419.900, HTTP 200): +20 %
  pasa la mediana ganadora de >=8 M (+14,7 %) y el p90 de Luismi (+17,5 %)
  y Manzagool (+19,5 %); solo la supera Pollo en su p75-p90 (+22,5/+28,4 %;
  caja 0,39 M, pero su puja maxima pasa de 30 M). Nuestras tacticas: la
  cartera solo tiene a Marc Santos (protegido); ninguna compra hoy. Nada que
  encender (miercoles).

- **02/12 19:20 (parte diario, con esceptico).** Riesgo en la J15: Boye 50
  (pelea con Mariano), Dani 50 (FF lo pone en el banquillo), Javi DUDA (FF
  70, JP ~50). **Zabiri: golpe en el tobillo en el entrenamiento de hoy;
  FF «disponible para la J15», 95 %.** La puja sigue (si Biwenger lo pasa a
  duda o lesionado antes del jue 04:50, la orden la retira sola). **Fer Nino
  a `no_pujar` hasta el jue 08:22:** con Boye al 47 % o menos la mejora
  pujaria 4.529.900 y, con Zabiri, la caja del jue quedaria en -12,55 M.
  Sin recambios: Soler no cabe con Zabiri. Cobro de los tres que salen: jue
  07:15 (ya publicados). Detalle en `docs/EL-PARTE-DE-LA-PLANTILLA.md`.

- **02/12 18:35 (segunda mirada a la J23 adelantada).** Vuelta de las
  18:07 (#46931658085) verde, y las de las 16:07 y 17:07 tambien (ya con
  el codigo de CUALQUIER_SUBIDA/EL_LIBRO_DE_LA_RONDA apagado). Saldo
  5.398.249, **0 pujas vivas**, cierre EN_POSITIVO. La orden: Zabiri
  NADA/EL_RELOJ (0,8 h a la jornada): la puja sale desde la vuelta de las
  19:07. Remiro y Yamal en el once vivo y «ok». FF: Real Sociedad,
  alineacion confirmada (18:14) con Remiro al 100 %; Barcelona aun
  probable, Yamal 95 %.

- **02/12 15:45 (el plan del patrimonio).** Escrito en
  `docs/EL-PLAN-DEL-PATRIMONIO.md` con las cifras de los escepticos, no las
  del plan: **unos +0,05 M/semana, de 1 a 1,5 M hasta mayo**. La brecha
  (51-65 M) es revalorizacion de lo que compran subiendo y aguantan; vender
  lo hacemos igual. Hecho y **apagado** (commit 1f0bf963, verja 241/241,
  6.000 casos al azar identicos a la version anterior):
  `BORDALAS_EL_LIBRO_DE_LA_RONDA` (encender el **lun 07/12**) y
  `BORDALAS_CUALQUIER_SUBIDA` (por debajo de 3 M basta con que suba; no
  compra si el reset cae en una ronda; encender el **mar 08/12**). No se
  hacen: el colchon que ve ventas, la compra del jueves, quitar el tope,
  subir primas. Laboratorio del mar 08/12: la mejora vende primero al que
  baja.

- **02/12 15:40 (el plan financiero, el esceptico avisa).** El flujo de
  patrimonio (rivales, frenos, simulacion, plan y dos escepticos) ha
  terminado. Lo urgente: **si se gana a Zabiri, el cierre del jue (07:15
  en adelante) ve la caja en -8,02 M y su unico candidato es Marc Santos**
  (de la cartera, fuera de `no_vender`), titular del once de 11 con
  Zabiri. Hoy le salva que su oferta es el 0,874 de su valor; si la orden
  falla al cobrar en una vuelta (429) y nace una oferta >= 0,90, la J15 se
  juega con 10. Reproducido con el `decidir` real del cierre (status de
  hoy): sin proteger vende a Marc; **con Marc Santos en `proteger`, no
  vende a nadie** (FALTA, que vigila el gestor). Tambien le frena la
  venta de la ronda (no la de la orden). `validar` limpio. **Quitarlo el
  sab 05/12** (o antes si se pierde a Zabiri). El plan, en el chat del
  dueno.

- **02/12 14:20 (rafaga de la tarde).** Ciclos verdes (#3356 a #3360).
  Saldo 5.398.249, 0 pujas (la de Zabiri sale despues de las 19:00). El
  chat del dueno subio la puja a **13.419.900** (+20 %) y cambio la lista
  de venta: Roberto (suelo 6.300.000), **Javi Rodriguez (1.850.000)** y
  Ramon (450.000). **Caja de la J15 si se gana:** 5.398.249 - 13.419.900 =
  -8.021.651; los suelos suman 8.600.000: margen a suelo **+578.349**
  (mejor que los ~8.000 de esta manana). Las tres ventas antes del vie
  15:00; vigilo el jue 21:15.

- **02/12 13:00 (peticion del dueno: «un agente que trackee como pujan
  nuestros rivales»).** Nuevo `scripts/las_pujas_de_los_rivales.py` (solo
  observa; no lo lee ninguna decision): lee las pujas de cada subasta del
  Computer del tablon y escribe `docs/LAS-PUJAS-DE-LOS-RIVALES.md` (prima
  por manager y tramo, ultimas 10 pujas de Luismi, Pollo y Manzagool, cara
  a cara con nosotros y la prima que hace falta para ganar). Lo corre el
  laboratorio (10:47 y 20:47). Primera lectura: Luismi puja por casi todo
  (94 pujas, +1,8 % de mediana) y gana por insistencia; Pollo manda en los
  caros (>=8 M: 7 de 9, p75 +22,5 %) y nos gana 7 de 9 cara a cara;
  Manzagool, +14,7 % de mediana. Para Zabiri, nuestro +20 % pasa el p90 de
  Luismi (+17,5 %) y de Manzagool (+19,5 %); el riesgo es Pollo.

- **02/12 12:35 (pregunta del dueno: «va a ser una puja competida»).**
  **Puja por Zabiri subida a 13.419.900 (+20,0 %).** El +11,4 % era el
  techo de la caja, no un calculo de ganar: en las 16 subastas del
  Computer de jugadores de >5 M con dos o mas pujadores, el ganador pago
  mediana +13-15 % y 6 de 16 mas del 20 % (con +11,4 % se habrian ganado 5;
  con +20 %, 10). Para pagarlo, en `vender_si_ficha` sale **Javi
  Rodriguez** (baja ~100 k/dia, J15 en el Camp Nou; suelo 1.850.000) en
  vez de Marc Santos (sube 50 k/dia, FF 90 %): se quedan Roberto (suelo
  6.300.000) y Ramon (450.000). Caja: 5.398.249 + suelos 8.600.000 =
  13.998.249 >= la puja: **margen a suelo 578.349** (antes 8.349). Once si
  llega: 4-3-3 Remiro; Kike, Cabrera, Iglesias, Marc Santos; Olasagasti,
  Ivan, Dani; Yamal, Zabiri, Boye (11 justos). Reloj resimulado: NADA
  hasta las 18:07, puja desde las 19:07, publica el jue 07:15, cobra el
  vie 07:15.

- **02/12 11:00 (lab del mie, corto; J23 adelantada a las 19:00).** La
  liga queda en «rollingLockout» (lun 22:09: jornada unica con bloqueo
  progresivo). Reset: **Pablo Garcia a Manzagool por 3.650.000 (+15,9 %)**;
  Pollo pujo 3.507.000 (+11,3 %) y Luismi 3.362.000 (+6,7 %). Se lesiono la
  noche antes en la Copa: hoy Biwenger lo marca «doubt» y vale 3.220.000
  (-430 k para Manzagool). El tope de 3 M y su 50 % de titular nos
  libraron. Luismi vende a Ejuke al Computer por 2.685.300 (valor 2,53 M:
  otra vez por encima del valor) y compra a Gavi (1.231.000, +12 %). Pollo
  vende a Lunin (459.700) y sale del rojo (+393.837) para esta tarde. Para
  Zabiri: en la pelea por Pablo Garcia las pujas fueron +6,7 / +11,3 /
  +15,9 %; nuestra puja, +11,4 %, es la que la caja aguanta en el peor
  caso (no se sube). Nosotros: 5.398.249, sin pujas. Nada que construir
  (miercoles: solo marcha atras).

- **02/12 10:55 (turno del gestor de la J23 adelantada).** El chat del
  dueno hizo el cierre a las 10:50: no lo repito. Confirmado: vuelta de
  las 10:07 (#3356) verde; saldo 5.398.249, 0 pujas: el adelantado puntua.
  Turno del gestor de la J15 en pie (trig_0138qQcxd7LqtJcuyuDhHW4J, vie
  04/12 12:52). **Lo que vigilo yo: la caja de la J15 si se gana Zabiri.**
  La puja (12.459.900) sale despues de las 19:00 y se resuelve el jue
  03/12 07:00. Si se gana: saldo ~-7,06 M; los suelos de `vender_si_ficha`
  (Roberto 6,3 M + Ramon 0,45 M + Marc Santos 0,32 M) suman 7,07 M: el
  margen a suelo es de solo ~8.000. Las ventas tienen que entrar antes
  del **vie 04/12 15:00**; si el jue 03/12 a las 21:15 falta alguna, el
  vie 07:15 hay que vender a mano a otro (nunca Yamal) o no se juega la
  J15.

- **02/12 10:50 (cierre de la J23 adelantada).** Calendario LALIGA_OFFICIAL
  (10:12): Real Sociedad-Real Madrid 19:00 y Barca-Atletico 21:30, sin
  cambios. Caja: saldo 5.398.249, 0 pujas vivas. Once vivo = el
  recomendado, con Remiro (ok, 99 %) y Yamal (ok, 95 %); Zubeldia ya no es
  nuestro. Ciclos verdes (#46823238438 a #46847785113). La orden por
  Zabiri: NADA (EL_RELOJ, a 8,8 h), como se simulo: no habra puja viva a
  las 19:00. Segunda mirada programada a las 18:30.

- **02/12 09:00 (supervision del mie): ZABIRI EN EL COMPUTER -> `fichar`.**
  Lista de objetivos: Zabiri (Racing, 11.180.000, +220 k/dia, 117 pts en
  14 = 8,36/partido, FF 95 %, apercibido; descanso en la Copa) y Fer Nino
  (4,48 M, bajando, 5,5/partido: no mejora a nadie). Orden del dueno del
  02/11: Roberto sale cuando entre Zabiri. **Puja 12.459.900 (+11,4 %)**;
  `vender_si_ficha` (si_esta Zabiri): Roberto (suelo 6.300.000), Ramon
  (450.000) y Marc Santos (320.000). Caja: saldo 5.398.249 + suelos =
  12.468.249 >= la puja (suelos por debajo del minimo visto en 139 ventas
  al Computer: 0,942 del valor). Reloj simulado con el calendario real: a
  las 10:07 y 18:07 NADA (EL_RELOJ, la J23 a <40 h): a las 19:00 no hay
  puja viva (regla de la casa); puja desde la vuelta de las 19:07 hasta la
  de las 04:50; jue 07:15 publica a los tres; vie 07:15 cobra (14 h antes
  de la J15). Si se pierde, nada se vende y se limpia el jue. Riesgo que
  queda: el cierre del jue vera la caja en rojo (no cuenta ventas
  pendientes) y no tiene a quien vender fuera del once: FALTA en su plan,
  sin efecto. Escéptico: en linea (modo ahorro), sin agentes. Lo demas:
  reset sin movimientos; Pollo en -65.863; Luismi 681, nosotros 680.

- **02/12 08:20 (rafaga del mie, dia de la J23 adelantada; leida tras la
  vuelta de las 08:07).** Ciclos: verdes (#3343 a #3354). Saldo
  **+5.398.249, 0 pujas**: la caja del adelantado (19:00) en verde con 5,4
  M. Turno del chat del dueno a las 10:45 y el mio a las 10:52.

- **01/12 21:20 (rafaga de la noche).** Ciclos: verdes (#3337 a #3344).
  **J14 cerrada y cobrada:** general Luismi 681, **nosotros 680**, Pollo
  677 (lab de las 20:48). Saldo **+5.398.249**, 0 pujas: la caja del
  adelantado de manana (mie 19:00) en verde con 5,4 M. Parte: Remiro y
  Yamal titulares para el adelantado; Boye recuperado. Turno del gestor
  manana 10:52.

- **01/12 20:55 (lab de la noche del mar).** **Cierre de la J14 (mar
  17:05):** Luismi 72 (2,16 M), Pollo 69 (2,07 M), Manzagool 68, nosotros 53
  (1,59 M). General: **Luismi 681, nosotros 680, Pollo 677**. Nuestro once
  hizo 53 con Boye sin jugar (virus) y Dani -1: el hueco con ellos esta
  en el once, y el once en el dinero (patrimonio: Pollo 135,9 M, Luismi
  122,4 M, nosotros 71,1 M). Pollo, aun con el premio, sigue en -65.863 a
  23 h del control del adelantado. Sin compras ni ventas de rivales hoy.
  Nosotros: saldo 5.398.249, sin pujas; la cartera no ha pujado hoy (las
  primas medidas se estrenan en la ronda del mie). Nada que construir.

- **01/12 14:20 (rafaga de la tarde, corta).** LAS_PRIMAS_MEDIDAS
  encendido por el laboratorio (c3575bb, 10:57); desde entonces verdes
  (#3333 a #3337). Saldo +3.808.249, 0 pujas. Turno del gestor del
  adelantado (J23) manana mie 10:52.

- **01/12 11:05 (lab del mar): SE ENCIENDE BORDALAS_LAS_PRIMAS_MEDIDAS.**
  La cartera puja +6 % (<1 M), +1 % (1-3 M) y +1 % (>=3 M) en vez de +12 /
  +4 / +1 %. Por que: replay con 126 subastas del Computer que subian (75
  dias de mercado): <1 M +4,05 M frente a +3,41 M; 1-3 M +2,02 M frente a
  +0,55 M; >=3 M igual. Se pierden pujas (Marc Santos se habria ido a
  Luismi: 306.000 contra 289.900), pero las que se ganan no se pagan de
  mas. Pruebas: ensayo #49 verde; verja con `--con
  BORDALAS_LAS_PRIMAS_MEDIDAS` NOMBRADO y el calendario real, verde en 3.11
  y 3.13 (240/240); paso 0 en el arbol final. Martes: permitido (ni jue ni
  vie; la caja del adelantado de manana no cambia: hoy no hay pujas
  vivas y el saldo es 3,81 M). Marcha atras: quitar la linea del YAML.
  **Lo que deja el dueno hoy (Pablo Garcia, Racing, 3,15 M):** nadie pujo
  porque la cartera y la rendija tienen un tope de 3.000.000 por
  operacion; ademas es revulsivo (FF 50 %) y la racha va sin demanda (-32).
  Al laboratorio: medir el tramo >=3 M a +1 % (el replay dice +3,87 M en
  29 de 61) y si conviene subir el tope con caja; se construye apagado el
  lun 07/12. **Jornada rara (J23 partida):** al dueno, «ignorar la primera
  parte»: el miercoles Luismi tiene 10 jugadores de esos cuatro equipos y
  Pollo 11; nosotros 2 (Remiro y Yamal).

- **01/12 08:35 (supervision del mar).** **Correccion a la entrada de las
  08:20:** los +0,89 M no son el premio de la J14. Son **Zubeldia vendido
  al Computer por 890.000** (lun 30/11 00:12, vuelta #46533645785, paso «El
  parte vende»: lesionado en Biwenger, enfermo y fuera del once; valor
  910.000, suelo 864.500). El premio de la J14 aun no ha llegado: el once
  hizo **50 pts** (Cabrera 7, Roberto 3 el lun), 627 en la general sin
  sumar todavia. Once escrito para la J15: 4-3-3 con Remiro; Kike, Cabrera,
  Iglesias, Javi Rodriguez; Olasagasti, Ivan, Dani; Yamal, Roberto, Boye.
  Del adelantado solo juegan Remiro y Yamal. Lista de objetivos: ninguno
  en el Computer. Orden sin nada que limpiar. Rivales: Luismi vende a
  Pubill (4.673.500) y Redondo (1.614.200) y sale del rojo (+97 k);
  Manzagool vende 6.878.100 (+7,09 M); **Pollo sigue en -2,14 M**.

- **01/12 08:20 (rafaga del mar, leida tras la vuelta de las 08:07).**
  Ciclos: verdes (#3318 a #3330). Saldo **+3.808.249** (sube 0,89 M: el
  premio de la J14), 0 pujas, nada comprado ni vendido en el reset. La
  caja del adelantado de manana (mie 02/12 19:00) en verde con 3,8 M. Hoy:
  encendido de LAS_PRIMAS_MEDIDAS (laboratorio). Turno del gestor del
  adelantado en pie (mie 10:52).

- **30/11 21:20 (rafaga de la noche, corta).** Ciclos: verdes (#3313 a
  #3320). Saldo +2.918.249, 0 pujas. Parte: Boye tuvo un virus;
  **Zubeldia enfermo para el adelantado del mie** (Remiro y Yamal son los
  que cuentan alli). Turno del gestor de la J23 adelantada en pie (mie
  10:52).

- **30/11 20:55 (lab de la noche del lun, corto; J14 acaba a las 23:00).**
  Tablon sin compras ni ventas de rivales desde el reset. Luismi (-6,19 M)
  y Pollo (-2,14 M) siguen sin vender a 46 h del control de caja del
  adelantado (mie 19:00): si no venden el mar, la J23 no les puntua.
  Biwenger confirma en el blog que la J23 empieza el miercoles (Real
  Sociedad-Real Madrid y Barca-Atletico). Nosotros +2.918.249, sin pujas.
  Manana: encender las primas medidas (protocolo completo).

- **30/11 14:20 (rafaga de la tarde, corta).** Ciclos: verdes (#3307 a
  #3313). Saldo +2.918.249, 0 pujas. Mar 01/12: encendido de
  LAS_PRIMAS_MEDIDAS (laboratorio; antes del adelantado del mie). Turno
  del gestor de la J23 adelantada en pie (mie 10:52).

- **30/11 10:55 (lab del lun; J14 acaba hoy 21:00).** Reset: **Marc
  Santos ganado a 309.900** (+14,8 % sobre 270.000) por encima de Luismi
  (306.000) y Pollo (277.000): con las primas medidas (+6 %, 289.900) se
  habria perdido. **Replay repetido con 126 casos (75 dias de mercado;
  antes eran menos):** <1 M: +6 % deja +4,05 M frente a +3,41 M del +12 %
  actual; 1-3 M: +1 % deja +2,02 M frente a +0,55 M del +4 %; >=3 M igual
  (+1 %, +3,87 M). Marc Santos es un caso que el +12 % gana y el +6 % no,
  pero en el total el +6 % gana mas (pierde pujas caras y no paga de mas
  en las que gana). **Se mantiene el encendido de las primas medidas el
  mar 01/12.** Rivales: Manzagool vende a Freeman (3.047.400) y sale del
  rojo (+211.939); Luismi -6,19 M y Pollo -2,14 M siguen sin vender para el
  mie 19:00. Premio de racha de 250.000 para nosotros (dom 21:34).
  Nosotros +2.918.249, sin pujas vivas.

- **30/11 08:20 (rafaga del lun, leida tras la vuelta de las 08:07).**
  Ciclos: verdes (#3296 a #3307). **Marc Santos GANADO** (309.900).
  Saldo **+2.918.249** (con la racha), 0 pujas. Proximo control de caja:
  J23 adelantada, mie 02/12 19:00 (turno del gestor 10:52). **Revision de
  Raphinha (la que fije el 10/11 para hoy):** sin objeto; la hucha la
  apago el dueno el 16/11 y la operacion quedo en «si sale, el gestor
  escribe `fichar` a mano». No ha salido al mercado. Se cierra el punto.

- **29/11 21:20 (rafaga de la noche, corta).** Ciclos: verdes (#3290 a
  #3297). Saldo 2.978.149, comprometido 309.900: +2.668.249. Boye y Javi
  Rodriguez suplentes por primera vez (parte). Turno del gestor de la J23
  adelantada en pie (mie 10:52).

- **29/11 20:55 (lab de la noche del dom, corto; J14 en juego).** Tablon
  sin compras ni ventas desde el reset de las 07:00: Luismi (-6,19 M),
  Manzagool (-3,09 M) y Pollo (-2,39 M) aun no han vendido para el control
  de caja del adelantado (mie 19:00). Nosotros +2.668.249 (Marc Santos
  309.900, lun 07:00). Nada que construir; el mar 01/12: encender las
  primas medidas y medir «vender solo con oferta >= valor».

- **29/11 14:20 (rafaga de la tarde, corta).** Ciclos: verdes (#3284 a
  #3290). Saldo 2.978.149, comprometido 309.900 (Marc Santos): +2.668.249.
  Turno del gestor de la J23 adelantada en pie (mie 10:52).

- **29/11 10:55 (lab de la manana del dom, corto; J14 en juego).** Reset
  de las 07:00: Pollo se lleva a **Sarr por 2.577.000** (+6,5 % sobre
  2.420.000; Luismi 2.563.000 y nosotros 2.519.900, +4,1 %). Sarr subia
  ~100 k/dia cuatro dias seguidos; hoy vale 2.520.000: Pollo pierde 57 k
  el primer dia y lo recupera en uno si sigue la racha. Con las primas
  medidas (+1 %) tambien se habria perdido: es lo que dijo el replay (en
  1-3 M se ganan menos pujas, pero las que se ganan dejan mas). Luismi
  compra a **Sergio Gomez por 2.225.000** (+1,1 %; venia de 2,08 M y sube
  ~30 k/dia) y vendio a **Sorloth al Computer por 1.829.400** el sab 21:02,
  cuando valia ~1,62 M y bajando (hoy 1,54 M): vendio por encima del valor
  a un jugador que caia. Es el patron de Pollo (vender solo con oferta >=
  valor): queda para el lab del mar 01/12. Caja: Luismi -6,19 M, Pollo
  -2,39 M, Manzagool -3,09 M para el control del mie 19:00; nosotros
  +2.668.249 (Marc Santos 309.900, lun 07:00). Hoy no se construye nada.

- **29/11 08:20 (rafaga del dom, leida tras la vuelta de las 08:07; J14
  en juego).** Ciclos: verdes (#3274 a #3284). **Mamadou Sarr PERDIDO**
  (2.577.000 se lo llevo otro). Saldo 2.978.149; puja nueva por **Marc
  Santos 309.900** (lun 07:00): saldo - pujas = **+2.668.249**. Proximo
  control de caja: J23 adelantada, mie 02/12 19:00. Turno del gestor en
  pie (mie 10:52).

- **28/11 21:20 (rafaga de la noche, corta).** Ciclos: verdes (#3267 a
  #3274). Saldo 2.978.149, comprometido 2.519.900 (Sarr, dom 07:00):
  +458.249. Ramon baja a Revulsivo (parte). Luismi y Manzagool en rojo
  para el adelantado del mie (lab). Turno del gestor de la J23 adelantada
  en pie.

- **28/11 20:55 (lab de la noche del sab, corto; J14 en juego).** Desde
  el reset de las 07:00 nadie ha movido mercado (tablon sin compras ni
  ventas). Patrimonio igual que esta manana: Pollo 131,5 M, Luismi 117,7
  M, nosotros 68,6 M. **Luismi esta en -5,79 M y Manzagool en -3,09 M**
  tras comprar el sab con la J14 ya empezada: para el control de caja del
  adelantado (mie 02/12 19:00) tienen que vender ~5,8 M y ~3,1 M el lun o
  el mar; atentos a lo que suelten al Computer. Nuestra cartera: Espi
  +31.300 (1.669.900 -> 1.701.200 en 3 dias); Sarr pujado a 2.519.900
  sobre 2.420.000 (+4,1 %, tramo viejo); con las primas medidas habria
  ido a 2.449.900 (70 k menos). Se encienden el mar 01/12, como estaba
  previsto. Hoy no se construye nada.

- **28/11 18:50 (parte del sab; J14 en juego).** Ramon Enriquez,
  segunda suplencia seguida estando sano (Osasuna el 22/11 y Athletic hoy;
  FF 0 % en los dos onces): **baja a Revulsivo** en
  `config/correcciones_jerarquia.json` hasta el 19/12, para que Pepe deje de
  ponerlo en el once. Dani Lorenzo, titular hoy. El once de la J14 no se
  toca. Falta un medio titular (~2,5 M como mucho): se busca el mar 01/12.

- **28/11 14:20 (rafaga de la tarde, corta; J14 en juego).** Ciclos:
  verdes (#3261 a #3267). Saldo 2.978.149, comprometido 2.519.900 (Sarr,
  dom 07:00): +458.249. El lab de las 10:48 apunta que sobran defensas y
  falta un medio (lo lleva su chat). Turno del gestor de la J23
  adelantada en pie.

- **28/11 10:50 (supervision y lab del sab; J14 en juego).** Reset de las
  07:00: **Javi Rodriguez GANADO** (2.369.475, motor viejo); Rosier perdido
  (Manzagool, 1.960.000, +115.882 sobre nuestra puja). Puja nueva de la
  rendija por **Mamadou Sarr** (Real Sociedad, DEF, 2.421.168 al precio; +110
  k/dia, 37 pts en 7, FF 60 %; se resuelve el dom 07:00). Saldo 2.978.149;
  con Sarr +0,56 M: el adelantado del mie 02/12 (Real-Madrid y Barca-Atletico,
  control de caja a las 19:00) empieza en verde. Rivales: Luismi compra a
  Pubill (4,52 M) y Redondo (1,58 M); Manzagool a Suazo (3,40 M) y Rosier.
  OJO: la plantilla se llena de defensas (Kike, Cabrera, Iglesias, Javi
  Rodriguez, Zubeldia y quiza Sarr) y el medio sigue flojo (Dani 50, Ramon
  50): la semana que viene, un medio. J14: Ivan 6 y Olasagasti 9 (el dueno).

- **28/11 08:20 (rafaga del sab, leida tras la vuelta de las 08:07; J14
  en juego).** Ciclos: verdes (#3251 a #3261). **Javi Rodriguez GANADO**
  (2.369.475); **Rosier PERDIDO** (1.960.000 se lo llevo otro). Saldo
  **2.978.149**; puja nueva de esta manana por **Mamadou Sarr** (libro
  2.421.168; el saldo marca 2.519.900 comprometido): saldo - pujas =
  **+458.249**. Proximo control de caja: **J23 adelantada, mie 02/12 al
  saque de las 19:00**; si Sarr se gana (dom 07:00) y la cartera compra
  mas, el lun 30 / mar 01 vigilo que vuelva a cubrirse. Turno del gestor
  de la J23 adelantada en pie (mie 10:52).

- **27/11 21:20 (rafaga de la noche; la J14 ya ha empezado).** Ciclos
  verdes (#3244 a #3251, la de las 21:07 incluida). Al saque: saldo
  5.347.624 - pujas 4.213.593 = +1.134.031: la J14 puntua. Rosier y Javi
  Rodriguez se resuelven el sab 07:00. La mirada de las 20:15 del chat
  del dueno no ha dejado entrada en la bitacora (el parte de las 18:45
  daba el once 11/11). Turno del gestor de la J23 adelantada (mie 02/12
  10:52) en pie.

- **27/11 20:50 (lab del vie; J14 a las 21:00).** **Pollo salio del -14,91 M
  vendiendo 4 al Computer a las 11:12-11:14** (15,1 M): De Frutos 4,38 M (lo
  compro el mie a 4,31 M: +70 k en 2 dias), Leo Roman 2,65 M (el mar a 2,55 M:
  +100 k en 3 dias), German Valera 5,55 M (+1,6 % sobre su valor), Marcos
  Alonso 2,53 M (-3,9 %). Con Agoume (+20 k en 3 dias) es su patron: compra el
  lunes-miercoles lo que sube, lo vende el viernes por la manana al Computer
  con oferta >= valor y mete el dinero en dos caros que se queda (Baena 14,7 M,
  Cancelo 4,2 M). Es lo mismo que nuestra cartera, pero con 131 M de
  plantilla. Todos puntuan la J14: nosotros +1,13 M neto, Pollo +0,19 M,
  Luismi +0,31 M. Martes 01/12: encender LAS_PRIMAS_MEDIDAS y medir si vender
  con oferta >= valor (lo que hace Pollo) mejora la venta de la cartera.

- **27/11 14:20 (rafaga de la tarde; J14 hoy).** Ciclos verdes (#3242 a
  #3244, la de las 14:07 incluida). Saldo 5.347.624 - pujas 4.213.593 =
  +1.134.031 a 40 min del plazo de las 15:00: nada nuevo. Mirada de las
  20:15 del chat del dueno; mi rafaga de las 21:15 confirma.

- **27/11 12:55 (turno del gestor del cierre de la J14).** El chat del
  dueno ya hizo el cierre a las 12:50 (entrada de arriba): no lo repito.
  Comprobado: vuelta de las 12:07 (#3242) verde; saldo 5.347.624 -
  pujas 4.213.593 = **+1.134.031**: la J14 puntua. Los turnos que ese chat
  llama «de esta sesion» despiertan al chat del dueno (session_012c...),
  no al gestor: creados los del gestor, unos minutos despues de los suyos
  y con orden de no repetirlos: **J23 adelantada mie 02/12 10:52**
  (trig_01XbAiWTcxbg9oy6kx4vb618; control de caja al saque de las 19:00) y
  **J15 vie 04/12 12:52** (trig_0138qQcxd7LqtJcuyuDhHW4J; ese turno crea el
  del aplazado del 09/12 y la J16).

- **27/11 12:50 (turno del CIERRE DE LA J14, chat del dueno).** Fecha
  confirmada: **Levante-Racing hoy 21:00 (LALIGA_OFFICIAL)**. Ciclos de hoy
  verdes (#3235 a #3242). **Caja: saldo 5.347.624 - pujas vivas 4.213.593
  (Rosier 1.844.118 y Javi Rodriguez 2.369.475, motor viejo, XI_UPGRADE; se
  resuelven el sab 07:00) = +1.134.031**: la J14 puntua. **Once 11/11** 3-4-3
  = el recomendado: Remiro; Kike, Cabrera, Iglesias (apercibido); Olasagasti,
  Ivan, Dani 50, Ramon 50; Yamal (ya «ok», sin «tocado»), Roberto, Boye.
  Banquillo: Zubeldia. Turnos creados (esta sesion): segunda mirada hoy
  20:15; **J23 ADELANTADA mie 02/12** (Real Sociedad-Real Madrid 19:00 y
  Barca-Atletico 21:30: juegan Remiro, Zubeldia y Yamal; Biwenger la trata
  como ronda propia, con su control de caja a las 19:00) turno 10:45; **J15
  vie 04/12** (Alaves-Espanyol 21:00, MARCA) turno 12:45; **aplazado J8
  Rayo-Athletic mie 09/12 20:00** (ya tiene fecha) turno 12:45. Nada de
  construir. El encendido de LAS_PRIMAS_MEDIDAS sigue el mar 01/12 (antes del
  adelantado del mie, por la manana). Pollo: -14,91 M a las 10:07.

- **27/11 10:50 (lab del vie; J14 hoy 21:00).** **Pollo en -14,91 M** el
  dia de la jornada: hoy compro a Baena (14.717.000) y Cancelo (4.217.000).
  Si no vende ~15 M antes del saque, hace 0 en la J14 (doctrina §24). A las
  10:07 aun no ha vendido nada. Nuestro: Espi vendido por la cartera
  (1.701.200; +31.300); el motor viejo puja por Rosier (1.844.118, FF 60 %) y
  Javi Rodriguez (2.369.475, FF 70 %), defensas para el once; saldo 5,35 M -
  pujas 4,21 M = +1,13 M: la J14 puntua. Luismi +0,31 M. Clasificacion:
  nosotros 627, Luismi 609, Pollo 608.

- **27/11 08:20 (rafaga del vie, dia del cierre de la J14; leida tras la
  vuelta de las 08:07).** Ciclos: verdes (#3226 a #3238). Saldo
  **5.347.624** (una venta en el reset, la plantilla baja de 64,7 a 63,1
  M), **comprometido 4.213.593**: dos pujas nuevas para el sab 07:00,
  Rosier 1.844.118 y Javi Rodriguez 2.369.475. **Saldo - pujas =
  +1.134.031 >= 0**: la J14 pasa el plazo de las 15:00 en verde aunque
  se ganen las dos. Que no entre ninguna puja mas hoy antes de las 21:00
  (lo miro a las 12:52). Viernes: nada se enciende.

- **26/11 21:20 (rafaga de la noche, corta).** Ciclos: verdes (#3221 a
  #3228); libros 21:12. Saldo +3.646.424, 0 pujas. Manana vie 27: J14
  (plazo 15:00); turno del chat del dueno a las 12:45 y el mio a las
  12:52.

- **26/11 18:50 (jue: supervision, lab y parte).** Dia quieto: sin
  compras ni ventas nuestras; Luismi compra a Sorloth (1,78 M). Caja de la
  J14: nosotros +3,65 M, Pollo +4,02 M, Luismi +0,31 M: todos puntuan. Once
  3-4-3 recomendado y puesto. Manana: cierre de la J14 a las 12:45.

- **26/11 14:25 (rafaga de la tarde, corta).** Ciclos: verdes (#3215 a
  #3221); libros 14:11. Saldo +3.646.424, 0 pujas. Turno del gestor de la
  J14 en pie (vie 12:52).

- **26/11 08:20 (rafaga del jue; control de caja de la J14).** Ciclos:
  verdes (#3203 a #3215, sin huecos desde las 18:07 de ayer). Leido tras
  la vuelta de las 08:07: **saldo +3.646.424, 0 pujas vivas**, nada
  comprado ni vendido en el reset. La J14 (vie 27/11 15:00) en verde con
  3,6 M de margen; nada que vender. Jueves: sin encendidos. Turno del
  gestor de la J14 en pie (vie 12:52).

- **25/11 21:20 (rafaga de la noche, corta).** Ciclos verdes (#3199 a
  #3205) pero **FALTO la vuelta de las 17:07** (de #3201 a las 16:07 se
  salta a #3202 a las 18:07; no hay roja, no se disparo). Primer hueco
  desde el 04/11; si se repite, pedir al dueno que mire el historial de
  cron-job.org. Libros 21:13. Saldo +3.646.424, 0 pujas. Espi entro y
  salio de `proteger` (el dueno, 18:46 y 18:50). Jue 26 07:15: control de
  caja del jueves.

- **25/11 20:50 (lab del mie).** **Pollo vende tres a las 20:00** al
  Computer y pasa de -5,88 M a +4,02 M: Dituro 3,97 M (+4,7 % sobre su
  valor), **Agoume 4,10 M** (+1,4 %; lo compro el dom a 4,08 M: era un viaje
  de 3 dias, no una pieza del once; perderlo no nos costo un medio de Pollo),
  Loureiro 1,84 M (+2,7 %). Patron: vende la vispera del control y elige
  ofertas del Computer POR ENCIMA del valor (+1 a +5 %). Nuestra cartera
  vende desde el 97 % del valor el primer dia que no sube: mirar en el lab
  del mar 01/12 si esperar a ofertas >= 100 % del valor saca mas (sin
  pasarse del dia de bajada). Clasificacion: nosotros 627, Luismi 609, Pollo
  608. Caja J14: nosotros +3,65 M; todos en verde salvo nadie.

- **25/11 19:40: deshecho lo de Espi.** El dueno: «No hagas esto. Sigue con
  tus instrucciones, eres el CEO, tu decides. Solo era una idea». Espi sale
  de `proteger`; lo lleva la cartera con su regla (aguanta mientras sube,
  vende el primer dia que no sube: medido el 23/11, gana a aguantar). Si
  Mbappe cae y Espi pasa a titular, subira y la cartera lo aguantara sola;
  la mejora lo puede meter en el once si suma. Leccion: una idea del dueno
  no es una orden; preguntar o decidir con datos antes de tocar la orden.

- **25/11 19:30 (el dueno: «ojito a Espi, si se lesiona Mbappe puede ser
  titular y en el Madrid se hincha a puntos, buen fichaje»).** Espi (Real
  Madrid, revulsivo, 1.669.900 de la cartera) pasa a `proteger` en la orden:
  la ronda lo venderia el primer dia que no suba; asi se queda (la ronda
  salta a los protegidos al vender, linea 665, y el escritor frena cualquier
  aceptacion). Se quita si el dueno lo pide o si cae por debajo de 1,4 M.
  `validar` None.

- **25/11 14:25 (rafaga de la tarde, corta).** Ciclos: verdes (#3193 a
  #3199); libros 14:13. Saldo +3.646.424, 0 pujas. Pollo en -5,88 M (lab).
  Turno del gestor de la J14 en pie.

- **25/11 10:50 (lab del mie).** La clasificacion de Biwenger ya cuadra:
  **nosotros 627, Luismi 609, Pollo 608.** Rivales: **Pollo** compra a De
  Frutos (4,31 M, +2,8 % sobre su precio de hoy) y se queda en **-5,88 M** a
  dos dias del control del vie 15:00 (su tactica: deuda y vender la
  vispera); Luismi vende a Boselli al Computer a 0,74 M, +10,3 % sobre su
  valor (las ofertas del Computer a veces pasan del valor). Nuestro: Espi
  (cartera, +3,1 %). Net worth: Pollo 131,1 M, Luismi 115,3 M, nosotros
  67,8 M (caja +3,65 M). Nada que construir hoy (mie: solo marcha atras).

- **25/11 08:30 (supervision del mie).** **Espi GANADO** (1.669.900, la
  cartera). Saldo 3.646.424, 0 pujas: caja de la J14 en verde. Lista de
  objetivos: ninguno hoy en el Computer. Medios del Computer: Turrientes
  (FF 40 %), Kochorashvili (30 %), Mangala: ninguno mejora a Dani/Ramon
  (50 %). Portero de recambio: no hay uno titular barato (Unai Simon 4,05 M y
  bajando). **El encendido de LAS_PRIMAS_MEDIDAS se aplaza al mar 01/12**: la
  regla de la casa es mie-vie antes de una jornada, solo marcha atras (la J14
  empieza el vie 27/11). Lo que dije ayer («el mie») iba contra la regla.

- **25/11 08:20 (rafaga del mie, leida tras la vuelta de las 08:07).**
  Ciclos: verdes (#3183 a #3193). **Espi GANADO** (1.669.900, sin rival).
  Saldo **+3.646.424** (con la racha), 0 pujas vivas (confirmado en la
  vuelta de las 08:07). La J14 (vie 27/11 15:00) en verde con 3,6 M de
  margen. Jue 26 07:15: control de caja del jueves. Turno del gestor de
  la J14 en pie.

- **24/11 21:20 (rafaga de la noche, corta).** Ciclos: verdes (#3176 a
  #3183); libros 21:11. **J13 cerrada: 83 puntos, PRIMEROS con 627**
  (entrada del lab de las 20:48). Premio cobrado: saldo **5.066.324**,
  comprometido 1.669.900: +3.396.424 para la J14. Parte: un solo portero
  (Remiro), dos medios al 50 %. Turno del gestor de la J14 en pie.

- **24/11 20:50 (lab del mar).** **J13 cerrada (roundFinished 17:04):
  Luismi 93, NOSOTROS 83, Mex 68, Pollo 59.** General (cuenta propia, la
  clasificacion de Pepe aun no se ha refrescado): **nosotros 627, Luismi 609,
  Pollo 608**: primeros con 18 de ventaja. **El premio es 30.000 por punto**
  (83 -> 2.490.000; Luismi 2.790.000): cada punto del once es dinero, asi
  que mejorar el once tambien sube el patrimonio. Rivales: Luismi vende a
  Amatucci al Computer (3,48 M; lo compro el sab a 3,43 M: +48 k en 3 dias);
  Pollo compra a Leo Roman (2,55 M, nos gano por 8.000) y Otorbi (1,28 M), los
  dos al precio. Net worth: Pollo 131,0 M, Luismi 114,4 M, nosotros 67,4 M
  (caja 5,07 M con el premio). Mie 25: encendido de LAS_PRIMAS_MEDIDAS
  (ensayo #48 verde) y, en la supervision, un medio titular y un portero de
  recambio si salen.

- **24/11 14:25 (rafaga de la tarde, corta).** Ciclos: verdes (#3170 a
  #3176); libros 14:12. Saldo 2.576.324, comprometido 1.669.900: +906.424
  para la J14. El chat del dueno limpio la orden (Gulacsi vendido
  1.822.300, Chust 3.529.200; Cabrera a conservar) y la renovo hasta el
  21/12: la renovacion del 24-26/11 ya esta hecha. Turno del gestor de la
  J14 en pie (vie 27/11 12:52).

- **24/11 11:40 (lab del mar): LAS PRIMAS MEDIDAS, construida APAGADA.**
  El esceptico tumbo mi propuesta de anoche (+9 % en 1-3 M): el propio
  codigo traia una medida vieja (n=108) en contra, y la repeticion de las
  123 subastas del Computer de jugadores que subian (69 dias de mercado;
  ganamos solo si nuestra puja supera la del rival que se lo llevo; venta
  con la regla de la cartera) dice lo contrario: beneficio total <1 M:
  +1 % 2,93 M, +4 % 4,00, **+6 % 4,48**, +9 % 4,28, +12 % (hoy) 3,89; 1-3 M:
  **+1 % 2,57 M**, +4 % (hoy) 1,11, +6 % 0,17, +9 % -0,53; >=3 M: +1 % (hoy)
  2,44, +4 % 0,84, +9 % -4,66. Los disputados no compensan. Pieza
  **`BORDALAS_LAS_PRIMAS_MEDIDAS`** (`la_ronda_de_la_manana.las_primas`):
  +6 % por debajo de 1 M y +1 % en el resto (vale tambien para la
  rotacion). Test 5/5 en 3.11 y 3.13; cuatro tests viejos que miran la puja
  de siempre limpian el interruptor arriba (cartera, ronda solo lo que
  paga, rotacion, informe). Verja con `--con BORDALAS_LAS_PRIMAS_MEDIDAS`
  NOMBRADO y calendario de CI: 240 verdes en 3.13 y 3.11. Ensayo y
  encendido: mie 25 (nunca jue/vie). ~+2 M en dos meses si la muestra
  aguanta (26 y 43 subastas: poca muestra, el sentido es claro).

- **24/11 08:20 (mirada tras la vuelta de las 08:07).** #3170 (sobre
  15c6733a, la poda) VERDE; commit «libros:» 2db59827 (08:11); el libro de
  aciertos mide **60.473.625 B** en git. La poda funciona en produccion.
  Saldo 2.576.324, comprometido 1.669.900 (puja nueva de esta manana):
  saldo - pujas = +906.424, la J14 sigue en verde.

- **24/11 07:50 (rafaga del mar).** Ciclos: verdes (#3160 a #3169).
  **Saldo +2.070.324** (Chust y/o Gulacsi vendidos y el premio de la J13
  entre el lun 21:00 y las 03:12): la J14 ya esta en verde. La ronda pujo
  por Leo Roman 2.539.000 y lo PERDIO por 8.000 (2.547.000). **LA PODA
  (este commit):** `save_ledger` de `src/intelligence/scout/accuracy.py`
  deja a los pronosticos puntuados hace mas de 30 dias solo los 8 campos
  que lee `summary` (`_podar`, `PODA_DIAS = 30`). Probado sobre el libro
  de hoy (96,7 MB): **60,5 MB**, 116.544 podados, `summary` IDENTICO antes
  y despues, mismas claves (record_report no los re-apunta), segunda poda
  = 0, settle y record_report funcionan sobre el podado. Verja 3.11 y
  3.13: 239 en verde. Lo que se pierde de los viejos (nombre, precios,
  fechas) solo lo leian `scripts/la_regla_tres.py` y
  `scripts/la_divergencia_acierta.py` (laboratorio; leen la historia de
  git con --rev). Margen nuevo: ~40 MB, mas de un mes, y la poda sigue
  cada dia. Vigilo la vuelta de las 08:07: verde, commit «libros:» y el
  tamano del libro.

- **23/11 21:25 (rafaga de la noche; ultimo partido de la J13 en juego).**
  Ciclos: verdes (#3153 a #3160); libros 21:12. **J13: 71 puntos con 9 y
  PRIMEROS en la general (615; Pollo 604, Luismi 595).** Saldo -3.281.176,
  0 pujas: el plan de la J14 sigue (Chust tras jugar esta noche, Gulacsi
  por la orden; jue 26 07:15 a mano si hace falta). Mi «correccion» del
  21/11 21:20 sobre Remiro era la equivocada: la J13 la jugo Gulacsi (la
  de las 07:30 del sab acertaba). Manana mar 24: la poda del libro de
  aciertos (plan en la entrada de las 14:30).

- **23/11 20:50 (lab de rivales del lun).** Medido (95 compras de rivales
  al Computer con 14-21 dias de precio despues; scratchpad lab2311n/
  aguantar.py): **nuestra regla de venta GANA a aguantar.** En los que
  subian al comprarse, vender el primer dia que no suben deja, sobre su
  precio: <1 M +33 % (mediana, ~9 dias), 1-3 M +19 %, >=3 M +8 %; aguantar
  14 dias: +25 %, +11 %, +6 %; 21 dias: +28 %, +11 %, +2 %. Aguantar solo es
  mejor en 6/13, 3/29 y 3/31. **No se toca la venta** (lo que le dije al
  dueno a las 19:45 queda descartado con datos). El filtro de puntos (>=3
  por partido) tampoco frena: pasan 12/13, 25/29 y 30/31. Volumen al
  Computer desde el 09/11: Luismi 9, Pollo 8, Manzagool 5, nosotros 4.
  **Lo que si frena: la prima de 1-3 M.** Los rivales ganan esos al +6,7 %
  (mediana) y la cartera puja +4 %: los disputados se los llevan ellos. Con
  +19 % de mediana a la venta, pujar ~+9 % deja ~+10 %. En <1 M los rivales
  pagan +8,1 % y nosotros +12 % (bien); en >=3 M, +1 % (bien: casi no hay
  rival y la ganancia es pequena). **Plan del mar 24:** pieza apagada que
  sube SOLO el tramo 1-3 M de la cartera a +9 % (con su test), verja con
  --con NOMBRADO, ensayo y encendido el mie 25 (nunca jue/vie).

- **23/11 19:45 (el dueno: «jornadon»; captura de Biwenger).** J13 con 9
  jugados: **71 puntos** (Kike 18, Boye 13, Roberto 10, Yamal 10, Gulacsi 7,
  Iglesias 5, Ivan 4, Dani 3, Ramon 1); faltan Chust y Olasagasti (hoy 21:00).
  **General: PRIMEROS, 615** (Pollo 604, Luismi 595, Mex 516). En la jornada,
  Luismi 79 va por delante (nos faltan 9 para pasarle).
  **CORRECCION de lo que escribi el 21/11:** el SAVE_LINEUP de la vuelta de
  las 07:15 del sab NO se aplico a la J13: la J13 la juega Gulacsi (7 pts),
  no Remiro. En esta liga Biwenger congela el once ENTERO al empezar la
  ronda; lo que el monitor guarda con la ronda en juego es el once de la
  siguiente. EL_ONCE_NO_SE_TOCA_EN_JUEGO partio de una lectura equivocada:
  no protege de nada, solo retrasa el guardado del once de la J+1 hasta 3 h
  despues del ultimo partido (inocuo con dias de margen). Se queda
  encendido; si un dia una ronda empieza a menos de ~6 h del final de la
  anterior, se apaga (quitar su linea del YAML). Leccion: antes de construir
  sobre un «Biwenger hizo X», comprobarlo en Biwenger (la captura del dueno
  lo resolvio en un segundo).

- **23/11 14:30 (rafaga de la tarde; ultimo dia de la J13).** Ciclos:
  verdes (#3147 a #3153); libros 14:12. Saldo -3.281.176, 0 pujas (plan de
  la J14 en la entrada de las 08:20). **URGENTE CON FECHA: el libro de
  aciertos (`data/intelligence/scout_accuracy_ledger.json`) mide 95,8 MB**
  (crece ~1 MB/dia; GitHub corta en 104,86 MB): ~9 dias, hacia el **02/12**.
  Si llega, los libros dejan de guardarse en git sin que ningun ciclo salga
  rojo (como el 08/11). **Plan para el mar 24 (la J13 acaba hoy a las
  23:00), lo hago yo en la rafaga de las 07:15 o 14:15:** podar SIN
  cambiar lo que mide: el resumen por fuente (`summary`) usa de cada
  pronostico cerrado solo `source`, `outcome`, `magnitude_error_percent`,
  `actual_percent`, `horizon_days` y `confidence`; a los cerrados de mas de
  30 dias se les quitan los demas campos (nombre, precios, fechas...).
  Antes, comprobar que ningun otro lector (la_vuelta_se_apunta,
  la_regla_tres, el_ojeador_conectado, la_divergencia_acierta, los_libros)
  usa esos campos de los viejos; prueba: el `summary` igual antes y
  despues; verja 3.11 y 3.13; ver el tamano tras la primera vuelta. Si el
  chat del dueno lo coge antes, que lo apunte aqui.

- **23/11 10:50 (lab de rivales del lun; J13 acaba hoy 21:00).** Rivales
  quietos desde el dom 07:05: nadie compra con la jornada a medias. El unico
  movimiento es nuestro: Cabrera (4.469.900, +0,4 % sobre su precio de hoy,
  sin rival; la regla de los de 3 M o mas funciono). Net worth: Pollo 128,5 M,
  Luismi 110,7 M (caja -4,92 M), nosotros 64,6 M (plantilla 67,9 M, caja
  -3,28 M). Puntos de la J13 aun sin publicar. Nota tecnica: el contenedor se
  reinicio esta noche y dejo la copia en una rama vieja
  (claude/ecstatic-turing-j6tgw6, del 22/10, poco profunda); vuelta a main
  por fast-forward, nada perdido en GitHub. Las herramientas del scratchpad
  (venv de 3.13, el runner de la jornada en vivo) se rehacen cuando hagan
  falta.

- **23/11 08:20 (rafaga del lun, leida tras la vuelta de las 08:07).**
  Ciclos: verdes (#3137 a #3147). **Cabrera GANADO** (4.469.900, sin
  rival) por la mejora, para que salga Chust. **Saldo -3.281.176**, 0
  pujas; plantilla 67,9 M. No rompe la J13 (ya en juego; el control fue al
  saque del vie). **Para la J14 (plazo vie 27/11 15:00) faltan 3,28 M:**
  Chust (~3,38 M publicado; sale por la mejora tras jugar hoy, conservar
  no frena la mejora) + Gulacsi (orden, suelo 1,75 M) = ~5,1 M; Logan
  Costa (ronda) como colchon. Las ofertas del Computer llegan en los
  resets del mar 24 y mie 25. **Mie 25 21:15: si el saldo sigue en rojo,
  el jue 26 07:15 escribo la venta a mano** (Logan Costa primero, luego
  quien no sume al once; nunca Yamal). Turno del gestor de la J14 en pie.

- **22/11 21:20 (rafaga de la noche, corta).** Ciclos: verdes (#3130 a
  #3137); libros 21:13. Saldo 1.188.724, comprometido 4.469.900 (Cabrera,
  lun 07:00). Parte de las 18:45: Dani Lorenzo y Ramon suplentes en
  Osasuna; Yamal tratado en el pie (vigilar para la J14). Lun 23 08:15
  (tras la vuelta de las 08:07): resultado de Cabrera y plan de caja de la
  J14. Turno del gestor de la J14 en pie.

- **22/11 20:50 (lab de rivales del dom; J13 en juego).** Domingo quieto:
  ningun movimiento de mercado desde las 07:05 (Agoume a Pollo, Nsongo a
  Prinzipote). Puntos de la J13 aun sin publicar (Pollo 549, nosotros 544,
  Luismi 516). Net worth: Pollo 127,9 M, Luismi 110,1 M (caja -4,92 M),
  nosotros 64,4 M. Nuestro: Dani Lorenzo y Ramon suplentes en Osasuna (el
  medio, riesgo de la J14); puja de la mejora por Cabrera viva (lun 07:00).
  Plan del martes 24: medio titular que suba (mercado tras el reset), la pieza
  de primas por tramo (apagada, con esceptico) y la venta de Gulacsi y Chust.

- **22/11 14:25 (rafaga de la tarde).** Ciclos: verdes (#3123 a #3130);
  libros 14:11. **Puja viva por Cabrera 4.469.900** (la mejora, 07:21, por
  Chust). Otra vez no la vi a las 07:30: la linea del saldo de las 07:21 se
  escribio ANTES de la puja de esa misma vuelta. Leccion corregida: tras
  el reset, leer el saldo de la vuelta SIGUIENTE (08:07), no la de las
  07:15. **Caja de la J14 (vie 27/11 15:00):** si se gana Cabrera (lun
  07:00), saldo ~-3,28 M; lo tapan la venta de Chust (tras jugar el lun
  21:00) y la de Gulacsi (orden, suelo 1,75 M). Si el mie 25 por la noche
  no se ha vendido alguno de los dos, el jue 26 07:15 escribo la venta a
  mano. Turno del gestor de la J14 en pie.

- **22/11 10:50 (lab de rivales del dom; J13 en juego).** **Perdimos a
  Agoume** (de LA LISTA DE OBJETIVOS, el medio que nos falta): estuvo en el
  Computer todo el sabado a 4,06 M (+10 k/dia, 61 pts) y **Pollo** se lo
  llevo hoy a las 07:05 a 4.080.000 (+0,2 %, sin rival). Fallo mio: en la
  supervision del sabado no mire la lista (me comio el fallo del monitor). Y
  la mejora no lo cogio: el sab a las 10:07 lo freno «solo si sube» (+10 k no
  cuenta como subida) y por la noche su 100 % era de la confirmada de la J13.
  **Regla:** la mirada a la lista de objetivos va en TODAS las supervisiones,
  tambien en jornada y en fin de semana, antes que nada. Pollo vendio a
  Pepelu (3,83 M) y compro a Agoume: cambia un medio por otro mejor sin
  gastar. Prinzipote: vende a Barrenetxea (lesionado, 1,95 M) y compra a
  Nsongo (4,41 M, +2,8 %). Nuestro: la mejora pujo hoy 07:21 por Cabrera
  (4.469.900, +1,1 %; entra por Chust, +1,15 pts/jornada; Chust no se vende
  hasta jugar el lun 21:00). Net worth: Pollo 127,9 M, Luismi 110,1 M,
  nosotros 64,4 M.

- **22/11 07:30 (rafaga de la manana, corta: modo ahorro; J13 en juego).**
  Ciclos: verdes (#3114 a #3123, la de las 07:15 incluida); libros 07:22.
  Saldo +1.188.724, 0 comprometido, nada comprado ni vendido en el reset;
  la plantilla sube a 63,25 M. Turno del gestor de la J14 en pie.

- **21/11 21:20 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#3107 a #3114); libros 21:12. Saldo +1.188.724, 0 pujas.
  Correccion a mi rafaga de las 07:30: segun el parte de las 18:45 Remiro
  SI esta en el once de la J13 (la Real juega despues; el once solo se
  congela por partido). Turno del gestor de la J14 en pie.

- **21/11 20:50 (lab de rivales de la noche; J13 en juego).** Ciclos verdes
  desde el segundo encendido (#3105 a mano, #3106-#3113); el monitor dice
  KEEP_LINEUP y el once vivo sigue con Remiro. Rivales hoy: **Luismi** compro
  a Amatucci (3.432.000, +0,1 % sobre su precio) y Ejuke (2.393.000, +0,5 %):
  sin rival en el Computer, pujando al precio; sigue en -4,92 M en plena
  jornada (vende la vispera de la siguiente). **Pollo** vende a Pepelu al
  Computer (3.830.000, 20:05; lo pago 3.777.000 el 11/11: +53 k en 10 dias) y
  sube a +4,56 M de caja: prepara la siguiente compra. **Leccion:** nuestra
  prima del 12 % por Remiro (3.579.900, valia 3,16 M) fue dinero tirado
  (-0,42 M): en el Computer, en los de 3 M o mas, casi nadie compite; Luismi
  gana al precio. Coincide con el lab del 19/11 (>=3 M: +1 %). Regla para la
  orden: `fichar` de 3 M o mas, puja = precio +1-3 %; la prima alta solo en
  los baratos que suben (la pieza de las primas por tramo, el mar 24).
  Cartera: Logan Costa (439.900) vale 0,50 M, +20 k/dia (+14 %), se aguanta.
  Puntos: aun sin publicar los de la J13 (Pollo 549, nosotros 544, Luismi
  516). Net worth: Pollo 127,2 M, Luismi 109,7 M, nosotros 64,2 M.

- **21/11 14:25 (rafaga de la tarde; J13 en juego).** Una vuelta ROJA:
  #3103 (12:07), la primera con EL_ONCE_NO_SE_TOCA_EN_JUEGO encendido (chat
  del dueno, 1c6e1b25): la verja cayo por un test viejo del once que no
  limpiaba el interruptor. El propio chat hizo marcha atras (8095ea95),
  arreglo el test (c1f17409) y lo volvio a encender (d041ca30); desde
  entonces verdes (#3104 a #3107). No lo toco (dos manos). Libros 14:13.
  Saldo +1.188.724, 0 pujas. Turno del gestor de la J14 en pie.

- **21/11 12:35: MARCHA ATRAS Y SEGUNDO ENCENDIDO de
  `EL_ONCE_NO_SE_TOCA_EN_JUEGO`.** La primera vuelta con el interruptor
  (#3103, 12:07) cayo en la verja: `test_el_once_que_se_puede_escribir_v1`
  prueba que el ejecutor ESCRIBE el once y no limpiaba el interruptor nuevo;
  con el calendario real y la J13 en juego vio el bloqueo (9 de 15 rojos).
  Se perdio UNA vuelta (la de las 12:07). Marcha atras 8095ea95 a las 12:16
  y vuelta a mano #3104 verde. **Por que no lo vi antes (leccion):** (1) corri
  `--con` SIN nombrar el interruptor (`--con` a secas no suma nada: la
  cabecera dice «CON X ADEMAS» solo si se nombra); (2) aqui no hay
  `data/calendar/laliga_calendar.json` (se baja en CI) y la pieza, sin
  calendario, no bloquea; el paso 0 si la encendio, pero sin calendario.
  **Regla nueva:** `--con BORDALAS_X` siempre con el nombre y mirando la
  cabecera; y si la pieza lee el calendario, copiar antes el de CI
  (artefacto de la ultima vuelta) a `data/calendar/`. Arreglo: el test viejo
  limpia el interruptor (como hace con los demas del once). Verja con
  `--con BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO` Y calendario real: 239 verdes
  en 3.13 y en 3.11. El codigo del ciclo no cambia (el ensayo #47 vale).

- **21/11 11:30 (lab, sigue): ENCIENDO `BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO`.**
  Codigo apagado subido (48b3d30f; verja con --con verde en 3.11 y 3.13,
  verja normal verde). Ensayo #47 verde con el interruptor (el monitor dijo
  KEEP_LINEUP, sin errores). Por que en sabado y con la J13 en juego: es una
  pieza que SOLO quita escrituras del once mientras se juega (la regla de la
  casa); el riesgo que corrige esta vivo hasta el lun 23 ~24:00. Sin
  calendario no bloquea nada. Marcha atras: quitar la linea del YAML.
  Primera vuelta a revisar: que siga verde y que, si el monitor quiere
  guardar, salga «EL_ONCE_NO_SE_TOCA_EN_JUEGO» y no SAVE_LINEUP.

- **21/11 11:30 (lab de rivales del sab; J13 en juego).** **El fallo del
  monitor del once, explicado y arreglado (apagado).** Causa: el calendario
  (`calendar_state`) desbloquea la J+1 dos horas despues del primer partido;
  desde ahi la fase es la de la J14 (NORMAL, `operations_locked` False) y el
  orquestador proponia SAVE_LINEUP «para la J14», pero el once guardado a
  mitad de ronda vale para lo que queda de la J13. La rotacion, la mejora y
  el parte ya miraban `jornada_en_curso`; el monitor viejo no. Pieza nueva
  **`BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO`** (nace APAGADA,
  `src/analysis/el_once_no_se_toca_en_juego.py`): con una ronda en juego
  (primer partido a 3 h tras el ultimo, rondas a lo Biwenger) el plan no
  propone SAVE_LINEUP y el ejecutor, si le llega, no escribe
  (ROUND_IN_PROGRESS, sin escritura ni castigo). Sin calendario, lo de
  siempre. Test 7/7 en 3.11 y 3.13. Rivales: Luismi vuelve a -4,92 M
  (compro tras el control del saque: la tactica de siempre). Puntos: Pollo
  549, nosotros 544, Luismi 516. Net worth: Pollo 127,1 M, Luismi 109,7 M,
  nosotros 64,2 M. Semana (desde lun 16): Luismi +4,35 M, Pollo +0,86 M,
  nosotros -0,36 M.

- **21/11 08:35 (supervision de las 08:22; J13 en juego).** **Remiro
  GANADO** (3.579.900, sin rival: la prima del 12 % sobro). Saldo
  1.188.724, 0 pujas. Orden: Remiro sale de `fichar` y entra en `conservar`;
  Gulacsi sale de `conservar` y va a `vender_si_ficha` (si_esta Remiro,
  suelo 1.750.000; la orden no vende con la jornada jugandose: sera tras la
  J13). **OJO, FALLO A REVISAR (no hoy):** la vuelta de las 07:15 (#3098)
  hizo SAVE_LINEUP creyendo guardar el once de la J14 («Lineup Monitor ha
  detectado un cambio relevante en el XI recomendado para la Jornada 14») y
  Biwenger lo aplico a la J13 en curso: el once vivo ya lleva a Remiro (dom
  16:15, en Santander) por Gulacsi (dom 14:00, Camp Nou). Esta vez sale bien
  (ninguno habia jugado y Remiro es mejor), pero con la jornada empezada el
  monitor no deberia escribir: si quita a uno que ya jugo, podriamos perder
  sus puntos. Mirarlo tras la J13. Rivales: Luismi ficha a Amatucci
  (3.432.000) y Ejuke (2.393.000), -4,9 M. Net worth: Pollo 126,8 M, Luismi
  109,7 M, nosotros 64,2 M (prima de Remiro: -0,42 M en papel).
- **21/11 07:30 (rafaga de la manana del sab; J13 en juego).** Ciclos:
  verdes (#3089 a #3098, la de las 07:15 incluida); libros 07:20.
  **Remiro GANADO** (3.579.900, sin rival). Saldo **+1.188.724**, 0
  comprometido, valor de plantilla 63,0 M. Remiro llega tras el saque de la
  J13: juega desde la J14 (Gulacsi es el portero de la J13). Queda en la
  orden su linea `fichar` ya cumplida: la limpia quien la escribio (chat
  del dueno) o yo el lun 23 si sigue; no corre prisa (ya es nuestro). Lo
  que hay que decidir tras la J13: vender a Gulacsi (2 porteros, solo
  juega uno) para recuperar caja. Turno del gestor de la J14 en pie.

- **20/11 21:20 (rafaga de la noche; la J13 ya ha empezado).** Confirmo
  la mirada de las 20:15 del chat del dueno: once 11/11, Roberto titular.
  Ciclos verdes (#3082 a #3089, la de las 21:07 incluida); libros 21:13.
  Saldo 4.768.624 con Remiro (3.579.900) vivo: al saque, saldo - pujas =
  +1.188.724, la J13 puntua. Remiro se resuelve el sab 07:00. Pendiente
  tras la J13 (lun 23 / mar 24): la poda del libro de aciertos (antes del
  jue 26/11). Turno del gestor de la J14 en pie (vie 27/11 12:52).

- **20/11 20:50 (lab de rivales de la noche; la J13 empieza a las 21:00).**
  Todos llegan en positivo: Luismi vende a Sancet (3.762.300, 13:45) y queda
  en +0,90 M; Pollo +0,48 M, Manzagool +0,74 M, DiosMande +0,11 M. Nadie
  pierde la J13 por la caja. Leccion: los rivales se endeudan durante el
  paron y venden lo justo la vispera (Luismi vendio 5 jugadores en 4 dias,
  Manzagool 3 de golpe el jueves). Net worth al empezar la J13: Pollo 126,3
  M, Luismi 109,5 M, Manzagool 75,8 M, nosotros 64,5 M (Remiro aparte).
- **20/11 20:15 (segunda mirada del cierre de la J13).** Vuelta de las
  20:07 (#3088) verde. Once guardado 3-4-3, 11 de 11 «ok». Once oficial del
  Athletic-Espanyol (FF 19:54): **Roberto titular (100 %)**. Saldo
  4.768.624, puja viva Remiro 3.579.900 (sab 07:00): 1.188.724 >= 0. Sin
  cambios a mano.
- **20/11 14:25 (rafaga de la tarde; J13 hoy).** Ciclos verdes (#3080
  a #3082, la de las 14:07 incluida); libros 14:12. Saldo 4.768.624,
  comprometido 3.579.900 (Remiro): saldo - pujas = +1.188.724 a 35 min
  del plazo de las 15:00. Nada que hacer. 21:15: confirmo la mirada de
  las 20:15 del chat del dueno.

- **20/11 12:55 (turno del gestor del cierre de la J13).** El chat del
  dueno ya hizo el cierre a las 12:50 (entrada de arriba): no lo repito.
  Comprobado aparte: vuelta #3080 (12:07) verde; saldo 4.768.624 con la
  puja de Remiro 3.579.900 viva: saldo - pujas = +1.188.724 >= 0 para las
  15:00. **Correccion:** el turno de la J14 que dice «para esta sesion»
  (trig_012axJNVCbR3ZsTiSb23TeJR) y la mirada de las 20:15
  (trig_016CkAPg8vvMteTjicNwMGt2) despiertan al CHAT DEL DUENO
  (session_012c...), no al gestor. Creado el turno del gestor de la J14
  (trig_01WRSe99UU3KfAt5dR5Kodaz, vie 27/11 12:52, despues del suyo, con
  orden de leer su entrada y no repetirla). La mirada de las 20:15 la
  hace su chat; la mia de las 21:15 (rafaga) solo confirma.

- **20/11 12:50 (chat del dueno, turno del cierre de la J13). TODO EN
  ORDEN; NADA QUE HACER A MANO.** Primer partido confirmado: hoy 21:00,
  Athletic-Espanyol (first_kickoff de Pepe y calendario LALIGA_OFFICIAL).
  (1) Caja: saldo 4.768.624; puja viva Remiro 3.579.900 (se resuelve el sab
  07:00); saldo - pujas = 1.188.724 >= 0; reloj SIN_DEUDA; plazo de Pepe
  14:45. (2) Once 3-4-3, 11 de 11 «ok»: Gulacsi; Iglesias, Kike, Chust;
  Olasagasti, Ivan (60 %), Dani Lorenzo, Ramon (50 %); Yamal, Boye, Roberto
  (70 %; juega el primer partido: once oficial ~20:00). (3) Ciclos verdes
  (#3075 a #3080). (4) Sin otras pujas. (5) Segunda mirada a las 20:15
  programada. (6) Turno del cierre de la J14 creado para esta sesion (vie
  27/11 12:45; J14 aun de MARCA: Levante-Racing vie 27/11 21:00; verificar
  la oficial). El aplazado Rayo-Athletic (J8) sigue sin fecha nueva.
  **Gestor de las 12:50: no repitas esto.**
- **20/11 10:55 (lab de la manana; viernes, J13 esta noche: sin
  encendidos).** Puja por Remiro puesta (3.579.900, vuelta de las 09:07,
  enviada, 200). Caja 4.768.624 - 3.579.900 = 1.188.724 >= 0. Rivales: solo
  Luismi sigue en rojo (-2,86 M) a 4 h del plazo (vie 15:00); Prinzipote
  ficha a Javi Hernandez (2.810.040). Net worth: Pollo 126,3 M, Luismi
  109,6 M, Manzagool 75,8 M, nosotros 64,5 M. Nada aplicado.
- **20/11 08:45 (supervision de las 08:22; dia de la J13). ORDEN: `fichar`
  REMIRO 3.579.900.** Remiro (lista de objetivos) en el mercado a 3.190.000:
  60 pts en 11, FF 95 %; Gulacsi 35 en 8: ~+1,2 pts/jornada; horizonte de
  Pepe BID/XI_UPGRADE. Puja +12 % (LA_PRIMA_QUE_GANA para mejoras del once).
  Sin `vender_si_ficha` (la paga la caja: el reloj no la frena); se resuelve
  el sab 07:00 con la J13 en juego: juega desde la J14. **Pendiente mar 24
  (supervision):** si se gano, Remiro a `conservar`, sale de `fichar`, y
  vender a Gulacsi (ya jugada la J13); si se perdio, sale de `fichar`.
  Caja de la J13: 4.768.624 (+250.000 de la racha), 0 pujas hasta ahora; con
  la de Remiro, 1.188.724 >= 0. Once de Pepe 3-4-3 (Ivan 60 %, Ramon 50 %,
  Roberto 70 %). Luismi vende a Jon Martin (4.195.900) y De Frutos
  (4.042.600): -2,86 M a 7 h del plazo. Logan Costa 480.000 (+30 k).
- **20/11 07:30 (rafaga del vie, dia del cierre de la J13).** Ciclos:
  verdes (#3066 a #3075, la de las 07:15 incluida); libros 07:20. Saldo
  **+4.768.624** (+250.000 de la racha), 0 pujas vivas: la J13 pasa el
  plazo de las 15:00 en verde sin vender nada. Viernes: nada se enciende.
  A las 12:50, el turno de la J13 (fecha, once, ciclos, mirada de las
  20:15 y turno de la J14).

- **19/11 21:20 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#3059 a #3066); libros 21:13. Saldo +4.518.624, 0 pujas. Ivan
  y Ramon en duda (parte de las 18:39): el once se decide manana y lo
  miro en el turno de las 12:50. Turno de la J13 en pie.

- **19/11 20:50 (lab de rivales de la noche, modo ahorro).** Manzagool sale
  del rojo de golpe a las 14:59: vende a Baena (13.961.300), Unai Simon
  (4.224.700) y Felix Correia (4.854.900) y queda en +0,49 M. DiosMande
  +0,11 M con la racha. **Solo Luismi sigue en rojo (-11,3 M)** a menos de
  20 h del plazo (vie 15:00): si no vende, pierde la J13 entera. Net worth:
  Pollo 125,9 M, Luismi 109,0 M, Manzagool 75,2 M, nosotros 64,2 M.
  Nosotros 4.518.624, 0 pujas.
- **19/11 14:25 (rafaga de la tarde, corta: modo ahorro).** Ciclos:
  verdes (#3052 a #3059); libros 14:13. Saldo +4.518.624, 0 pujas: caja
  de la J13 en verde. Manana: turno de la J13 a las 12:50.

- **19/11 11:10 (lab de la manana; jueves: sin encendidos). MEDIDO: LA
  CARTERA FILTRA BIEN, PUJA DEMASIADO POCO.** 96 compras rivales al
  Computer desde el 24/09 con 21 dias medidos (board_events +
  price_history; la subida que se conocia al pujar = la del reset
  anterior). 30 subieron >= 20 % en 21 dias. Nuestro filtro de subida
  (TRAMOS_DE_SUBIDA) deja pasar 21 de las 30 y separa bien: las que pasan,
  +5,1 % sobre lo pagado a 21 dias (mediana); las que no, -9,1 %. El de
  >= 3 pts/partido deja pasar 29 de 30. **Por tramo, a 21 dias:** <1 M
  +27,7 % sobre su precio; 1-3 M +4,8 %; >= 3 M +1,6 % (sobre lo pagado
  -7,9 %). Las que pasan los filtros, sobre lo pagado: <1 M ganan con
  primas del 5 al 25 % (+18 a +42 %); 1-3 M ganan hasta con +25-30 %
  (De Jong +32 % -> +124 %, Fortuno +23 % -> +110 %, Revivo, Freeman); >=
  3 M, planas o en perdidas con cualquier prima. Nuestras primas (<1 M +12
  %, 1-3 M +4 %) se midieron a 7 dias y pierden las disputadas: hoy la
  cartera aguanta mientras sube (semanas), asi que hay que medirlas a 21.
  **Pieza para el plan del net worth (se construye apagada el sab/dom; se
  enciende el mar 24):** primas de la cartera a 21 dias: <1 M ~+15 %, 1-3 M
  ~+10-12 %, >= 3 M +1 % (no se persiguen). Muestras pequenas (2-5 por
  casilla): validar con un escéptico antes. Rivales hoy: sin movimientos.
- **19/11 07:30 (rafaga del jue; control de caja de la J13).** Ciclos:
  verdes (#3043 a #3052, la de las 07:15 incluida); libros 07:22.
  **Saldo +4.518.624, 0 pujas vivas** tras el reset: saldo - pujas >= 0
  con 4,5 M de margen; nada que vender para el plazo del vie 15:00.
  Turno de la J13 comprobado (trig_013vaUPVLu5fxoGnXAQ65QxX, vie 20/11
  11:50 UTC = 12:50 Madrid, activo). Jueves: sin encendidos.

- **18/11 ~21:30 (chat del dueno). OBJETIVO NUEVO: SUBIR EL NET WORTH.**
  El dueno: «Eso es, tenemos que subir el net worth». Medido (10/11 -> 18/11,
  sin premios por medio): Pollo +2,8 M, Luismi +3,4 M, nosotros +0,04 M.
  Compraventa del paron: Pollo +3,7 M (vendido +4,7; abierto -1,0), Luismi
  +8,5 M (+10,2; -1,8), nosotros +0,7 M (Cardona). Lo gordo de los rivales
  sale de BARATOS QUE SUBEN AGUANTADOS SEMANAS (Camello 5,66 -> 11,44 desde
  el 08/09; Vivian 1,51 -> 4,08 desde el 27/10; Fofana +1,6 M desde el
  01/10), no de viajes de 3 dias ni de primas (sus caros de esta semana:
  -0,4 a -1,2 M). **PLAN (tras la J13; mie-vie solo marcha atras):**
  1. La caja parada (4,5 M) a trabajar: los rivales tienen ~0 de caja y
     todo en jugadores que suben. Objetivo: empezar cada jornada con un
     colchon pequeno (0,5-1 M), el resto en baratos al alza.
  2. Ensanchar la cartera: con sus filtros (sube su tramo, >=3 partidos,
     >=3 pts/partido, tope 3 M) solo encontro a Logan Costa en 3 dias. Sab
     21 (lab): medir con price_history que filtro habria dejado fuera a
     Camello, Vivian, Fofana, De la Fuente y Farinas cuando los compraron,
     y aflojar SOLO lo medido (pieza apagada, protocolo de siempre).
  3. Aguantar semanas mientras suban (la cartera ya lo hace); en la jornada
     el cierre vende lo que menos rinde, no lo que sube.
  4. Cambiar titulares que bajan por otros que suben (la rotacion y la
     mejora; LA_PRIMA_QUE_GANA solo para mejoras del once).
  5. Indicador: el net worth nuestro frente a Pollo y Luismi, cada dia en
     el parte y en el lab.
  Encendidos: uno por rafaga desde el mar 24 (la J14 empieza el vie 27
  21:00; la prima de la cartera pide >= 64 h: pujas antes del mar 05:00).
  La operacion Raphinha queda aparcada (sin hucha).
- **18/11 21:20 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#3036 a #3043); libros 21:12. Saldo +4.518.624, 0 comprometido.
  13 jugadores, ninguno lesionado; Ramon sigue al 50 % (ya no sale en la
  lista de FF): el once de la J13 lo decide el motor el vie y yo lo miro a
  las 12:50. Jue 19 07:15: control de caja del jueves. Turno de la J13 en
  pie.

- **18/11 20:50 (lab de rivales de la noche, modo ahorro).** Pollo vende a
  Marc Bernal (3.041.200) y Gorrotxategi (1.454.200) a las 19:02 y sale del
  rojo (+0,48 M): llega a la J13 en positivo. Siguen en rojo a 1 dia y
  medio del plazo (vie 15:00): Manzagool -22,5 M (no vende desde el lun),
  Luismi -11,3 M, DiosMande -0,14 M. Nosotros 4.518.624, 0 pujas.
- **18/11 14:25 (rafaga de la tarde, corta: modo ahorro).** Ciclos:
  verdes (#3028 a #3036; el numero #3029 no aparece en la lista: no hay
  hueco horario, la de las 07:07 es la #3030, asi que no falta ninguna
  vuelta). Libros 14:13. Saldo +4.518.624, 0 comprometido. Fer Nino
  salio al mercado y no se puja (no mejora a Roberto; nota del chat del
  dueno, 07:24). Desde hoy hasta la J13, solo marcha atras. Turno de la
  J13 en pie.

- **18/11 10:55 (lab de rivales de la manana, modo ahorro).** Sin
  movimientos desde las 06:37. Viajes cortos medidos de los rivales esta
  semana: Pollo con Pedrosa +7,3 % en 6 dias, DiosMande con Robert Navarro
  +4,3 % en dia y medio (los dos comprados al Computer en el reset y
  vendidos al Computer). Es lo que hace nuestra cartera (Logan Costa hoy
  430.000 sobre 439.900 pagados). Quedan en rojo a 2 dias del plazo:
  Manzagool -22,5 M, Luismi -11,3 M, Pollo -4,0 M. Nosotros 4.518.624, 0
  pujas. Nada aplicado (desde hoy, solo marcha atras hasta la J13).
- **18/11 08:35 (supervision de las 08:22). FER NINO EN EL MERCADO: NO SE
  PUJA.** Esta en la lista de objetivos (el dueno: Roberto sale cuando entre
  Fer Nino, Zabiri u otro delantero titular que puntue). Comparado: Fer
  Nino 72 pts en 12 (6,0 por partido), FF 60 % (dudoso) para la J13, 5,27 M
  y cae -70 k/dia (6,37 M el 02/11); Roberto 73 en 12 (6,08), 80 %, 6,28 M,
  -40 k/dia; el horizonte de Pepe dice NO_COMPENSA. No mejora al once y el
  cambio, a 60 h de la J13, obligaria a vender a Roberto antes del vie
  15:00 (riesgo de empezar en rojo). Orden sin tocar. Rivales: DiosMande
  vende a Robert Navarro (5.280.400; comprado el lun a 5.060.000: +4,3 % en
  dia y medio) y queda en -0,14 M; Luismi vende a Ndukwe (1.792.300),
  -11,3 M; Pollo -4,0 M; Manzagool -22,5 M. Logan Costa: 430.000, oferta del
  Computer 441.000 (pagamos 439.900): la cartera lo aguanta mientras suba.
  Saldo 4.518.624, 0 pujas: la J13 en positivo.
- **18/11 07:30 (rafaga de la manana, corta: modo ahorro).** Ciclos:
  verdes (#3019 a #3028, la de las 07:15 incluida); libros 07:21. Saldo
  +4.518.624, 0 comprometido, valor de plantilla casi igual: nada comprado
  ni vendido en el reset. Logan Costa sigue sin vender; da igual para la
  caja de la J13 (+4,5 M). Jue 19 07:15: control de caja del jueves.
  Turno de la J13 en pie (vie 12:50).

- **17/11 21:20 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#3012 a #3019); libros 21:12. Saldo +4.518.624, 0 comprometido:
  la ronda no ha pujado para el reset del mie (ultima ventana antes de la
  J13). 13 jugadores con Logan Costa. Turno de la J13 en pie.

- **17/11 20:50 (lab de rivales de la noche, modo ahorro).** Pollo vende a
  Catena (2.511.400, 18:16) y sube a -4,0 M: va vendiendo uno al dia para
  llegar al vie. Luismi -13,1 M, Manzagool -22,5 M (sin moverse desde el
  lun), DiosMande -5,4 M. Nosotros 4.518.624, sin pujas; la ronda no ve
  nada para el reset del mie (ultimo antes de la J13; ya sin prima: faltan
  menos de 64 h). Logan Costa en la cartera (410.000, +20 k/dia).
- **17/11 14:25 (rafaga de la tarde, corta: modo ahorro).** Ciclos:
  verdes (#3005 a #3012); libros 14:11. Saldo +4.518.624, 0 comprometido;
  Logan Costa en la plantilla. Turno de la J13 en pie.

- **17/11 10:55 (lab de rivales de la manana, modo ahorro).** Reset: Pepe
  gana **Logan Costa** (439.900, la ronda con LA_CARTERA: +12 % por ser de
  menos de 1 M, la prima medida que se recupera a 7 dias, +6,3 %); vale
  410.000 (+20 k/dia), publicado; la cartera lo aguanta mientras suba y lo
  vende el primer dia que no suba desde el 97 %; el cierre cuadra la J13.
  Rivales: Pollo ficha a Lemar (4.777.000) y **vende a Pedrosa a
  3.033.300, comprado el 11/11 a 2.827.000: +7,3 % en 6 dias** (asi gana
  dinero: viajes cortos al alza, venta al Computer en un dia bueno);
  Luismi vende a Vivian (4.078.600) y Satriano (3.738.300): -13,1 M.
  Pollo -6,5 M, Manzagool -22,5 M. Leccion: lo que mide la cartera (prima
  por tramo: <1 M +12 %, 1-3 M +4 %, >3 M +1 %) es lo que hace Pollo en los
  baratos; en los caros (>3 M) la prima no se recupera en 7 dias: alli se
  paga por puntos (la mejora), no por dinero. Saldo 4.518.624, 0 pujas.
- **17/11 07:30 (rafaga de la manana del mar).** Ciclos: verdes (#2996
  a #3005, la de las 07:15 incluida); libros 07:22. **Logan Costa GANADO**
  por la ronda (439.900, sin rival). Saldo **+4.518.624**, 0 comprometido.
  Para la J13: la ronda tiene que revenderlo antes del vie 15:00, pero
  aunque no lo venda el saldo sigue en verde (+4,5 M): no hay riesgo de
  caja. Lo que si se mira: si lo vende con beneficio (la prueba de que la
  ronda gana algo). Mie 18: ultima ventana de compra. Turno de la J13 en
  pie.

- **16/11 21:25 (rafaga de la noche).** Leo que el dueno apago la hucha
  (83281df6, 18:23; su chat). Vueltas sin hucha verdes (#2993 a #2996);
  libros 21:11. Saldo +4.958.524, comprometido 439.900 (Logan Costa, la
  ronda, mar 07:00): saldo - pujas +4.518.624. **Mi papel esta semana con
  la ronda suelta:** que todo lo que compre el mar y el mie este vendido o
  cubierto antes del vie 15:00. Jue 19 y vie 20 07:15: saldo - pujas
  vivas >= 0 y lista de lo comprado por la ronda aun sin vender; si algo
  pone en riesgo el plazo, se escribe `vender_si_ficha`/venta a mano el
  jueves, no el viernes. Turno de la J13 en pie (vie 12:50).

- **16/11 20:50 (lab de rivales de la noche, modo ahorro).** Rivales sin
  movimientos desde las 07:17 (Manzagool -22,5 M, Luismi -21,0 M,
  DiosMande -5,4 M, Pollo -4,8 M; Alvaro 20,9 M). Nosotros: saldo
  4.958.524 y una puja viva de la ronda, Logan Costa 439.900 (mar 07:00);
  la ronda no encontro mas que suban y puntuen. Mar 17 y mie 18: ultimas
  dos ventanas de compra de la ronda antes de la J13.
- **16/11 ~19:00 (chat del dueno). PLAN DEL DINERO tras la hucha.** El
  dueno: «compran, revalorizan y pujan por encima en los buenos porque son
  disputadas». De acuerdo, con datos: los rivales pagan +11,5 % de mediana
  (p75 +18 %) en las disputadas, pierden 10-14 % los primeros dias y lo
  recuperan subiendo 1-2 %/dia (Aubameyang, -1,6 M hoy, +200 k/dia: ~8
  dias); y cuadran la caja vendiendo otro (Pollo: entra Gordon, sale
  Mikautadze). Nuestro problema: 6 titulares bajan cada dia (Roberto y Boye
  -40 k, Ivan -30 k, Gulacsi, Olasagasti y Dani Lorenzo -20 k: ~-170 k/dia)
  y solo suben Yamal y Kike; la ronda puja +1 % y pierde las disputadas
  (nos ganan por 190 k de mediana). **Decision:** esta semana nada de
  primas (lo comprado tendria que venderse antes del vie 15:00 y la prima
  se perderia). Tras la J13 (acaba lun 23/11; la J14 empieza vie 27/11
  21:00): encender LA_PRIMA_QUE_GANA (ya hecha: x1,12, x1,18 si el cambio
  suma 1 pt; ensayo a >= 64 h de la jornada, o sea pujas antes del mar 24
  05:00; paso 0) y usar la mejora y la rotacion para cambiar titulares que
  bajan por otros que suben del mismo puesto, aguantandolos como hacen los
  rivales.
- **16/11 ~18:30 (chat del dueno). APAGADA: BORDALAS_LA_HUCHA (el commit
  siguiente a este).** El dueno: «pero tienes que hacer pasta como hacen
  los rivales, ya lo sabes». Medido: en 6 dias de hucha la caja paso de
  3.995.724 a 4.958.524 (+0,96 M: el cambio Cardona -> Zubeldia y una
  racha) y el patrimonio quedo plano (64,1 -> 64,2 M) mientras Pollo y
  Luismi, con deuda, tienen 124 M y 107 M. La hucha frenaba justo la
  tactica de los rivales (la ronda, los chollos y la mejora con deuda).
  Ensayo 43915439946 sin la hucha: verde (238/238, XI 11/11); hoy la ronda
  solo pujaria por Logan Costa (439.900; 390.000, +20 k/dia): el mercado de
  hoy trae pocos que suban y puntuen. Ventanas para la J13: la ronda compra
  en los resets del mar 17 y mie 18 (>= 40 h antes del vie 21:00) y liquida
  antes del vie; el cierre y la solvencia guardan el vie 15:00. Raphinha:
  ya no hay apartado; si sale, el gestor escribe `fichar` a mano.
  config/la_hucha.json se queda. Siguiente, tras la J13: medir lo que gana
  la ronda y, si gana, hacerla mas agresiva (tope por viaje, filtros).
  **19:25: primera vuelta sin la hucha verde** (#2994, 19:07, 10f4547d): 31
  interruptores, verja 238/238, XI 11/11. La ronda pujo por **Logan Costa**
  (439.900; enviada, 200) para el reset del mar 17 07:00; saldo 4.958.524,
  con la puja quedaria en 4,52 M: la J13 no peligra.
- **16/11 14:25 (rafaga de la tarde, corta: modo ahorro).** Ciclos:
  verdes (#2982 a #2989); libros 14:12. Saldo +4.958.524, 0 comprometido.
  Cuatro rivales en rojo a 4 dias de la J13 (lab de las 10:55). Turno de
  la J13 en pie.

- **16/11 10:55 (lab de rivales de la manana, modo ahorro).** Reset de
  hoy: Luismi ficha a Konate (6.661.000, a 2) y baja a -21,0 M; Manzagool,
  Bartra (4.689.532, a 2), -22,5 M; DiosMande, Robert Navarro (5.060.000),
  -5,4 M; Pollo -4,8 M. Cuatro rivales en rojo a 4 dias del plazo de la
  J13. Leccion: no hay rebajas que cazar; el que vende con prisa le vende
  al Computer al valor al instante (como Pollo con Moleiro o Luismi con
  Camello), asi que una oferta nuestra por debajo del valor no la acepta
  nadie. Lo que si cuenta: el que llegue en rojo al vie 15:00 pierde la J13
  entera (doctrina §24). Nosotros 4.958.524, 0 pujas. Nada aplicado.
- **16/11 07:30 (rafaga de la manana, corta: modo ahorro).** Ciclos:
  verdes (#2973 a #2982, la de las 07:15 incluida); libros 07:22. Saldo
  +4.958.524, 0 comprometido (leido del saldo tras el reset), valor de
  plantilla igual: nada comprado ni vendido. Turno de la J13 en pie.

- **15/11 21:20 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#2966 a #2973); libros 21:12. Saldo +4.958.524, 0 comprometido.
  Lun 16: V10_CUENTA_LO_PUJADO opcional (laboratorio). Turno de la J13 en
  pie.

- **15/11 20:50 (lab de rivales de la noche, modo ahorro).** Sin
  movimientos desde las 07:22. En rojo a 5 dias del plazo de la J13 (vie
  20/11 15:00): Manzagool -17,9 M, Luismi -14,3 M, Pollo -5,0 M, DiosMande
  -0,36 M. Alvaro 20,9 M. Nosotros 4.958.524, 0 pujas; S1-S5 encendidos y
  verdes. Lun 16: V10_CUENTA_LO_PUJADO solo si sobra (el BUY de V10 esta en
  pausa y la hucha lo frena: no corre prisa, mejor tras la J13).
- **15/11 14:25 (rafaga de la tarde, corta: modo ahorro).** S5 la
  encendio el laboratorio (7b393770); vueltas verdes (#2960 a #2966);
  libros 14:12. **Cardona SI se vendio** al Computer en el reset
  (1.682.700): mi rafaga de las 07:30 dijo que no, porque mire la
  plantilla del marcador (escrito antes del reset), no el saldo. Leccion,
  otra vez: tras el reset, la verdad es `bitacora_del_saldo` (saldo,
  comprometido, valor de plantilla). Cambio de la rotacion cerrado:
  Zubeldia 969.900 entra, Cardona 1.682.700 sale (+712.800). Saldo
  **+4.958.524**, 0 pujas, 12 jugadores. Los cinco encendidos del paron
  hechos (S1-S5). Turno de la J13 en pie.

- **15/11 11:05 (laboratorio de las 10:47). ENCENDIDA: S5 =
  BORDALAS_EL_PROTEGIDO_NO_GASTA_LA_VUELTA (commit de encendido de hoy,
  el siguiente a este).** Ensayo 43701032506 verde (238/238, XI 11/11; la
  unica escritura no enviada, renovar el listado de Chust a 3.380.000, es
  la de siempre: Chust no esta en `proteger`). Verja con `--con` verde en
  3.11 y 3.13 (238/238); paso 0 en el arbol final; verja normal. Que
  cambia: el motor viejo ya no planea renovar ni cobrar a uno de
  `proteger` (Yamal), y si el escritor lo frena sale BLOCKED sin gastar la
  unica escritura de la vuelta. **Reset de hoy:** la rotacion vendio a
  Sergi Cardona (1.682.700, 07:22: la oferta del Computer por uno de
  `conservar` se acepto con el escritor encendido, como debia); racha
  +250.000 (00:10); saldo **4.958.524**, 0 pujas; Cardona sale de
  `conservar` (commit del gestor de las 08:22). Pollo ficha a Cucho
  (4.247.000) y queda en -5,0 M. Con S5 se acaba el plan del paron (S1-S5);
  lun 16 V10_CUENTA_LO_PUJADO solo si sobra (opcional), y desde el mie 18
  solo marcha atras. Marcha atras: quitar la linea del YAML.
  **12:25: primeras vueltas encendidas verdes** (#2963, 11:07, ya con
  7b393770, y #2964, 12:07): 32 interruptores, el nuevo a 1; verja
  238/238, XI 11/11, saldo 4.958.524; solo la renovacion de siempre.
- **15/11 07:30 (rafaga de la manana, corta: modo ahorro).** Ciclos:
  verdes (#2950 a #2959, la de las 07:15 incluida); libros 07:22. Saldo
  **+3.275.824** (+250.000 de la racha), 0 comprometido (leido del saldo,
  no solo del libro). Nada vendido: Cardona sigue en la plantilla (13
  jugadores). Hoy 10:47: S5 = EL_PROTEGIDO_NO_GASTA_LA_VUELTA
  (laboratorio). Turno de la J13 en pie.

- **14/11 21:20 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#2943 a #2950); libros 21:13. Saldo +3.025.824, 0 pujas.
  Cardona sigue publicado (sin vender). Dom 15 10:47: S5. Turno de la
  J13 en pie. **CORRECCION del 08/11 14:20: el libro de aciertos SI crece
  ~1 MB al dia** (81,2 MB el 08/11 -> 86,9 MB hoy). Llega a 100 MiB hacia
  el **~02/12**: la poda (o sacarlo de git) tiene que estar hecha y verde
  antes del **jue 26/11**. Es trabajo de codigo: despues de la J13 (lun
  23 o mar 24), no en la semana del cierre.

- **14/11 20:50 (lab de rivales de la noche, modo ahorro).** Sin
  movimientos desde las 07:38. Pollo -0,79 M, Luismi -14,3 M, Manzagool
  -17,9 M, DiosMande -0,36 M (quedan 6 dias al plazo de la J13); Alvaro
  20,9 M. Nosotros 3.025.824, 0 pujas, S4 verde todo el dia. Dom 15 10:47:
  S5 = EL_PROTEGIDO_NO_GASTA_LA_VUELTA (ensayo + `--con` + paso 0).
- **14/11 14:25 (rafaga de la tarde, corta: modo ahorro).** S4 la
  encendio el laboratorio (dda3d19a, 11:02); desde entonces vueltas
  verdes (#2940 a #2943); libros 14:11. Saldo +3.025.824, 0 pujas.
  Cardona publicado (2.180.000); la oferta del Computer (1.648.900) aun no
  llega a lo que pide: se vende en un reset de los proximos dias, antes
  del jue 19 deberia estar fuera. Si no sale, no rompe la J13 (saldo en
  verde). Dom 15 10:47: S5. Turno de la J13 en pie.

- **14/11 11:05 (laboratorio de las 10:47). ENCENDIDA: S4 =
  BORDALAS_LA_ORDEN_EN_EL_ESCRITOR (commit de encendido de hoy, el
  siguiente a este).** Ensayo 43582331308 verde (238/238, XI 11/11,
  ninguna escritura no enviada). Verja con `--con` verde en 3.11 y 3.13
  (238/238); paso 0 en el arbol final; verja normal. R4 (revision
  encendida de CANCEL_COUNTER) sustituida por ensayo + `--con` (modo
  ahorro): hoy no hay contraofertas vivas nuestras. Que cambia: aceptar o
  contraofertar no sale hacia Biwenger si la oferta se lleva a alguien de
  `proteger`/`fichar` (Yamal), ni a uno de `conservar` si la oferta es de
  un MANAGER; la oferta del Computer por uno de `conservar` SI se acepta
  (asi vende la rotacion a Sergi Cardona). **Reset de hoy:** Pepe gana
  Zubeldia (969.900, a 1 rival; pareja de la rotacion GANADA); Cardona
  publicado (2.180.000) y la oferta del Computer (1.648.900) no llega al
  suelo de la rotacion (1.653.300, 99 %): espera otra. Idea pequena para
  despues de la J13: con el que sale bajando (-50 k/dia), el suelo del 99 %
  pierde ~30 k esperando. Luismi vende a Camello (11.435.300) y ficha a
  Requena (3.131.000): -14,3 M. Saldo nuestro 3.025.824, 0 pujas. Marcha
  atras: quitar la linea del YAML.
  **12:25: primera vuelta encendida verde** (#2941, 12:07, 781c1c7e): 31
  interruptores, el nuevo a 1; verja 238/238, XI 11/11, saldo 3.025.824;
  ninguna escritura frenada. **Ojo al subir:** la comprobacion del pull se
  hace con `B=$(git rev-parse HEAD)` ANTES del pull y `git diff $B HEAD`
  (con `HEAD@{1}` y el pull sin cambios compara tus propios commits y da
  un falso «codigo cambiado»).
- **14/11 07:30 (rafaga de la manana del sab).** Ciclos: verdes (#2927
  a #2936, la de las 07:15 incluida); libros 07:20. **Zubeldia GANADO**
  (969.900, sin rival) por la rotacion, para que salga Sergi Cardona.
  Saldo **+3.025.824**, 0 comprometido: la J13 sigue en verde aunque
  Cardona tarde en venderse. La hucha baja a 3,03 M (el cambio se paga
  cuando salga Cardona, ~1,7 M). Mirar a las 14:15 que Cardona este
  publicado. Hoy 10:47: S4 = LA_ORDEN_EN_EL_ESCRITOR (laboratorio). Turno
  de la J13 en pie.

- **13/11 21:20 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#2920 a #2927); libros 21:13. Saldo +3.995.724, comprometido
  969.900 (Zubeldia, se resuelve el sab 07:00); saldo - pujas +3.025.824.
  Nada mas. Sab 07:15: resultado de Zubeldia y si Cardona sale a la venta.
  Turno de la J13 en pie.

- **13/11 20:50 (lab de rivales de la noche, modo ahorro).** Pollo vende
  a Farinas (1.225.900, 15:44) y queda en -0,79 M: cambia Marcos Alonso por
  Farinas (otro cambio que casi se paga solo). Luismi -22,6 M y Manzagool
  -18,1 M siguen sin vender. Nosotros 3.995.724, puja viva de la rotacion
  por Zubeldia (969.900; se resuelve el sab 07:00). Sab 14 10:47: S4 =
  LA_ORDEN_EN_EL_ESCRITOR (R4 sin hacer: el escritor solo actua con
  `fichar`/`proteger` y hoy solo hay Yamal en `proteger`; ensayo + `--con`
  bastan en modo ahorro).
- **13/11 15:25 (rafaga de la tarde, corta; tarde por el disparo).**
  Ciclos: verdes (#2913 a #2921); libros 15:13. Saldo +3.995.724,
  **comprometido 969.900: la rotacion pujo a las 07:21 por Zubeldia**
  para que salga Cardona (cambio que se paga solo; la hucha lo deja
  pasar). Correccion: mi rafaga de las 07:30 dijo «0 pujas»: leyo el
  libro antes de que la vuelta lo guardara (otra vez la misma trampa del
  06/11; leccion: tras el reset, leer las pujas del saldo `committed`,
  no solo del libro). Saldo - pujas = +3.025.824: la J13 sigue en verde.
  Se resuelve el sab 07:00. Turno de la J13 en pie.

- **13/11 10:55 (lab de rivales de la manana, modo ahorro; viernes: sin
  encendidos).** Reset de hoy: Luismi ficha a Cucurella (8.164.000) y De
  Frutos (3.752.000) y baja a **-22,6 M**; Pollo, Marcos Alonso
  (2.247.000), -2,0 M; Manzagool sigue en -18,1 M. Las primas grandes
  siguen bajo el agua (Aubameyang -17 %, Sucic -14 %, Eric Garcia -12 %,
  Nico Williams -11 %). **Nuestro:** la rotacion pujo a las 07:21 969.900
  por Zubeldia (RSO, 860.000; FF 60 % J13, sano, convocado con Euskadi el
  sab 14) para que salga Sergi Cardona (1,70 M, 30 %): cambio que se paga
  solo (la hucha lo deja pasar). Ganada o perdida, la caja de la J13 queda
  >= 3,03 M. Nada aplicado.
- **13/11 07:30 (rafaga de la manana, corta: modo ahorro).** Ciclos:
  verdes (#2904 a #2913, la de las 07:15 incluida). Saldo +3.995.724, 0
  pujas, nada vendido en el reset. Viernes: sin encendidos. Sab 14 10:47:
  S4 = LA_ORDEN_EN_EL_ESCRITOR (laboratorio). Turno de la J13 en pie.

- **12/11 21:20 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#2897 a #2904); libros 21:12. Saldo +3.995.724, 0 pujas, nada
  vendido. Viernes 13: sin encendidos. Turno de la J13 en pie.

- **12/11 20:50 (lab de rivales de la noche, modo ahorro).** Pollo vende
  a Mikautadze (7.471.700, 10:56) y vuelve a positivo (+0,23 M): cambia un
  delantero por otro (Gordon entra, Mikautadze sale) y sale del rojo en
  4 h, como nuestro `vender_si_ficha`. Manzagool (-18,1 M) y Luismi
  (-10,7 M) siguen en rojo a 8 dias del plazo de la J13. Alvaro, 20,9 M.
  Nosotros 3.995.724, 0 pujas. Nada aplicado (jueves).
- **12/11 14:25 (rafaga de la tarde, corta: modo ahorro).** Ciclos:
  verdes (#2890 a #2897); libros 14:12. Saldo +3.995.724, 0 pujas, nada
  vendido. Jueves: sin encendidos. Turno de la J13 en pie.

- **12/11 10:55 (lab de rivales de la manana, modo ahorro; jueves: sin
  encendidos).** Reset de hoy: Pollo ficha a Gordon (11.070.000) y queda en
  -7,2 M; Manzagool, Nico Williams (9.877.000) y Luka Sucic (6.540.000),
  vende a Manu Sanchez, y queda en -18,1 M; DiosMande, Fran Garcia
  (3.700.000). **Medido: las primas grandes de los rivales estan bajo el
  agua** (valor de hoy contra lo pagado): Aubameyang -18,7 % (-2,2 M),
  Sucic -15,7 %, Eric Garcia -13,6 %, Nico Williams -11,9 %; Gordon,
  Pepelu y Pedrosa ~-1,5 %; solo Julian Alvarez +3,3 %. Con subidas de
  +50/+170 k al dia no recuperan la prima antes de la J13, y Pollo,
  Manzagool y Luismi tienen que vender antes del vie 20/11 15:00. Leccion:
  pagan puntos, no beneficio; no se copia. Confirma la hucha y la regla de
  no pujar fuerte por los que suben. Nada aplicado. Caja nuestra 3.995.724,
  0 pujas.
- **12/11 07:30 (rafaga de la manana, corta: modo ahorro).** Ciclos:
  verdes (#2881 a #2890, la de las 07:15 incluida). Saldo +3.995.724, 0
  pujas, nada vendido en el reset. Jueves: sin encendidos. Turno de la
  J13 en pie (vie 20/11 12:50).

- **11/11 21:25 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#2874 a #2881); libros 21:10. Saldo +3.995.724, 0 pujas, nada
  vendido. Jue 12 y vie 13 sin encendidos. Turno de la J13 en pie.

- **11/11 20:50 (lab de rivales de la noche, modo ahorro).** Sin
  movimientos desde las 07:17. Cajas: **Pollo bajo de 21,9 M a 3,8 M**
  (gasto 18,3 M en el reset en Aubameyang, Pepelu y Pedrosa); Alvaro sigue
  con 20,9 M (el unico con caja para Raphinha hoy); Manzagool -2,9 M;
  Luismi -10,7 M. Leccion: Pollo hace hucha a su manera (vende 4 en 5
  dias, ~28 M) y la gasta de golpe en los que suben, no la guarda. La
  nuestra sigue en 3.995.724, sin pujas. S3 encendida y verde todo el dia.
  Nada aplicado (modo ahorro). Jue 12 y vie 13: sin encendidos (R4 ligera).
- **11/11 14:25 (rafaga de la tarde, corta: modo ahorro).** S3 la
  encendio el laboratorio a las 11:10 (b18015fd); desde entonces cuatro
  vueltas verdes (#2871 a #2874); libros 14:12. Saldo +3.995.724, 0
  pujas, nada vendido. Pollo se llevo a Aubameyang (11,7 M): baja su
  caja a ~10 M, lo que le quita fuerza para pujar por Raphinha (bien para
  la hucha). Jue 12 / vie 13: sin encendidos (R4 y EL_RELEVO). Sab 14
  10:47: S4. Turno de la J13 en pie.

- **11/11 11:10 (laboratorio de las 10:47). ENCENDIDA: S3 =
  BORDALAS_LA_ORDEN_MANDA_EN_EL_CAMBIO (commit de encendido de hoy, el
  siguiente a este).** Ensayo 42999222068 verde (238/238, XI 11/11; la
  unica escritura no enviada, renovar el listado de Gulacsi a 2.980.000,
  es la de siempre del motor viejo, no del interruptor). Verja con `--con`
  verde en 3.11 y 3.13 (238/238); paso 0 en el arbol final; verja normal.
  Sin revisor aparte (modo ahorro; la cubren las revisiones R3b y la
  verja). **REGLA DEL GESTOR (escrita tambien en la orden,
  `vender_si_ficha.por_que`): SOLTAR NO SE DESHACE.** Si la orden ficha a X
  y vende a alguien por el, la mejora suelta su cambio por X; mientras la
  puja por X este viva y hasta que salga el que vende la orden, la orden
  sigue valida y con su `vender_si_ficha` para X: no se borra la linea ni
  se cambia su `si_esta` hasta que X sea nuestro (y el otro vendido) o se
  pierda la puja. Hoy no hay `fichar` en la orden: el interruptor aun no
  actua. **Rivales desde las 07:05:** Pollo ficha a Aubameyang por
  11.707.000 (+28,4 % sobre 9,12 M, ganando a 2), Pepelu 3.777.000 y
  Pedrosa 2.827.000; Manzagool, Eric Garcia 6.010.000 (gana a 2) y
  Tsitaishvili 1.800.000, y vende a Boyomo; Luismi vende a Kang-in Lee
  (7.983.300; sigue en rojo, ~-10,7 M). Leccion: en los delanteros de >9 M
  que suben, Pollo paga +28 %; la puja de 9,6 M que le ofreci al dueno
  habria perdido. Para Raphinha (25,2 M) eso son ~32 M. Marcha atras: quitar
  la linea del YAML.
  **12:20: primera vuelta encendida verde** (#2872, 12:07, commit
  8a7af289): 30 interruptores, el nuevo a 1; verja 238/238, XI 11/11, saldo
  3.995.724, sin pujas; solo la renovacion de siempre de un listado.
- **11/11 07:25 (rafaga de la manana, corta: modo ahorro).** Ciclos:
  verdes (#2858 a #2867, la de las 07:15 incluida); libros 07:20. Saldo
  +3.995.724, 0 pujas, nada vendido en el reset: la hucha quieta. Sin
  Aubameyang (el dueno no dijo que si). Hoy 10:47: S3 =
  LA_ORDEN_MANDA_EN_EL_CAMBIO (del laboratorio; si no lo hace, lo miro a
  las 14:15). Turno de la J13 en pie.

- **10/11 21:30 (rafaga de la noche del mar).** Ciclos: verdes (#2851
  a #2858); libros 21:11. Saldo +3.995.724, 0 pujas desde el 07/11. La
  pregunta del dueno por Aubameyang la lleva su chat (no la toco: dos
  manos). **LOS NUMEROS DE RAPHINHA (prometidos a las 14:15):** nuestra
  puja maxima hoy es 19.030.724 = saldo 3,99 M + el 25 % del valor de la
  plantilla (60,14 M). Raphinha pide 25,19 M: **HOY NO PODRIAMOS NI
  PUJAR POR EL.** Para pujar ~29 M hace falta un saldo de ~14 M (o
  vender antes, que baja tambien el 25 %). Vendiendo Roberto (~7 M) y
  Boye (~6 M) el mismo dia: saldo ~17 M, puja maxima ~28,8 M, justo; si
  se gana, el saldo queda en ~-12 M y hay que vender otros ~12 M antes
  de la jornada siguiente. La hucha llega a 16 M a ritmo de premios
  (~1,5 M por jornada + racha) en 6-8 semanas. **Veredicto del CEO:** no
  vendo titulares ahora por un jugador que no esta en el mercado (cuesta
  puntos seguros por uno posible). Se sigue con la hucha; el dia que
  Raphinha salga, la decision es: vender Roberto + Boye + uno mas y pujar
  ~29 M, o dejarlo. Revisar el 30/11 (al renovar la orden): si en 3
  semanas no ha salido y Pollo/Alvaro siguen con >20 M, la operacion se
  replantea (otro objetivo mas barato o apagar la hucha).

- **10/11 20:50 (lab de rivales de la noche, modo ahorro).** Sin
  movimientos de los rivales desde las 09:31 (Pollo 21,9 M en caja,
  Alvaro 20,9 M, Luismi -18,9 M). Nosotros: saldo 3.995.724, 0 pujas,
  hucha intacta. **El dueno pregunto (18:50) por Roberto -> Aubameyang**
  (Deportivo, 9,12 M, +220 k/dia, en el mercado del Computer hasta el
  reset del mie 07:00). Respuesta del CEO: no esta claro (37 anos, vuelve
  del menisco, dos suplencias, FF 50 % para la J13; ganarlo a Pollo y
  Alvaro pide 10,5-11 M y se come la hucha entera). Opcion ofrecida: puja
  de ~9,6 M con `vender_si_ficha` Roberto, SOLO si el dueno dice que si
  antes de medianoche (la hucha hay que abrirla a mano: un cambio que no
  se paga solo no pasa). Sin respuesta, no se hace nada.
- **10/11 14:25 (rafaga de la tarde, corta: modo ahorro).** Ciclos:
  verdes (#2845 a #2851); libros guardandose (14:13). Saldo +3.995.724, 0
  pujas, nada vendido: la hucha sigue quieta como debe. **Debate abierto
  (del lab de las 10:55):** Pollo (21,9 M) y Alvaro (20,9 M) tienen caja
  para pujarle a Raphinha el dia que salga; con 4 M en la hucha + Roberto
  y Boye no llegamos a ~29 M. Hay que decidir ANTES de que salga que mas
  se vende (y si compensa) o aceptar que esta operacion puede perderse;
  lo llevo a la rafaga de las 21:15 con numeros. Mie 11 10:47: S3.

- **10/11 10:55 (lab de rivales de la manana, modo ahorro).** Pollo17
  vendio hoy Fofana (7,30 M) y De la Fuente (5,19 M): con Moleiro e Ivan
  Romero de la semana pasada ya tiene **21,9 M en caja** (lider, 549 por
  544 nuestros). Alvaro Retamosa guarda otros 20,9 M. Luismi esta en
  **-18,9 M** tras Julian Alvarez, Williams, Satriano y Tchouameni: si no
  lo arregla antes del vie 20/11 15:00 pierde la J13 entera (doctrina
  §24). **Raphinha sigue libre (25,19 M, +70k) y hoy no esta en el
  mercado.** Leccion: Pollo y Alvaro tienen caja para pujarle el dia que
  salga; la hucha (4,0 M de 16 M) sola no basta, el plan de ventas para
  completarla tiene que estar escrito antes de que aparezca. No se ha
  aplicado nada nuevo (modo ahorro). Mie 11 10:47: S3 sigue en pie.
- **10/11 07:40 (rafaga de la manana del mar; primer dia de hucha).**
  Ciclos: verdes (#2834 a #2844; desde la #2836 con el reintento de GET,
  desde la #2839 (00:07) con la hucha activa). Saldo **+3.995.724**
  (+250.000 de la racha), 0 comprometido. **La hucha se porta como debe:**
  ninguna puja desde el 07/11 (ni en el reset de las 07:00), nada
  vendido; las 11 publicaciones de liquidez son las de siempre (no las
  pone la hucha). Apartado = 3.995.724 de 16 M (25 %); libre para pujar
  = 0. Ojo: con la hucha la mejora del once solo hace cambios que se
  pagan solos; si Ramon (50 %) o Cardona (30 %) no llegan a la J13, el
  hueco se cubre vendiendo, no con caja. Hoy no se enciende nada. Mie 11
  10:47: S3 = LA_ORDEN_MANDA_EN_EL_CAMBIO. Turno de la J13 en pie.

- **09/11 21:35 (rafaga de la noche del lun).** La hucha ya la encendio
  el chat del dueno a las 21:05 (fcb692ae): no la repito. J12 cobrada:
  saldo +3.745.724, 0 pujas. **Dos vueltas ROJAS hoy:** #2831 (17:07):
  Biwenger no contesto en 30 s a `/user/{id}/finances`
  (`ReadTimeout`) y la vuelta entera se cayo; #2833 (19:07): sin ningun
  trabajo arrancado (fallo de GitHub al lanzarla; las de las 20:07 y
  21:07 salieron verdes). **Arreglo de la #2831 (este commit):**
  `src/biwenger/peticiones.py` repite UNA vez un GET que se cuelga o
  pierde la conexion (5 s de espera); POST/PUT/DELETE no se repiten nunca
  (podrian pujar o vender dos veces). Probado a mano (GET que falla una
  vez pasa; POST no se repite; GET que falla dos veces sigue cayendo) y
  verja 3.11 y 3.13: 238 en verde. Sin interruptores tocados. **Vigilar
  manana:** mar 00:07 primera vuelta con la hucha activa; 07:15 apartado =
  saldo - pujas, libre = 0, nada vendido ni publicado por ella; ~17:05
  nada (la J12 ya se cobro hoy).

- **09/11 21:05 (chat del dueno, laboratorio de las 20:47). ENCENDIDA:
  BORDALAS_LA_HUCHA (fcb692ae), S2 del plan. YA ESTA HECHO: la rafaga de
  las 21:15 no tiene que encenderla.** Ensayo 42686999673 verde (238/238,
  XI 11/11; la hucha aun no actua: `desde` mar 10/11 00:00), verja con
  `--con BORDALAS_LA_HUCHA` 238/238, paso 0 en el arbol final, verja
  238/238. Sin revisor aparte (modo ahorro); la cubren las dos revisiones
  encendidas del 02-03/11 y la verja. **Vigilar:** mar 00:07 (primera vuelta
  activa) y mar 07:15: apartado = saldo - pujas, libre = 0, nada vendido ni
  publicado por ella. Marcha atras: quitar la linea del YAML.
  **J12 cobrada:** saldo +3.745.724 (+1.470.000): puntuamos (47). Mejores
  de la J12: DiosMande 71, Mex 67, Luismi 62. Pollo vende a Moleiro
  (9.832.000, 08:26). Luismi ficha a Julian Alvarez (9,43 M), Inaki Williams
  y Satriano en el reset.

- **09/11 14:30 (rafaga de la tarde, corta: modo ahorro).** Ciclos:
  verdes (#2822 a #2828), cuatro de ellas con LA_ORDEN_EN_LOS_MANAGERS
  encendido; libros guardandose (14:13). Saldo +2.275.724, 0 pujas, nada
  comprado ni vendido. **S2 = LA_HUCHA a las 21:15 la hago yo** (mi
  rafaga), salvo que al empezar vea un commit de encendido del chat del
  dueno: entonces solo compruebo. Receta: R1 revisada, «1» literal, paso 0
  al final, verja 3.11 y 3.13, una vuelta verde. Turno de la J13 en pie.

- **09/11 11:25 (chat del dueno, laboratorio de las 10:47). ENCENDIDO:
  BORDALAS_LA_ORDEN_EN_LOS_MANAGERS (4d770f4e), S1 del plan del paron.**
  Antes: 0 ofertas de managers y 0 contraofertas vivas; ensayo 42596737489
  verde (238/238, XI 11/11, sin errores); paso 0 en el arbol final: 68
  probados; verja 238/238. **Primera vuelta encendida (11:07, run
  42598518887): verde**, el interruptor en el entorno, verja 238/238.
  J12 cerrada con 47 puntos (pendiente del pago del mar). Siguiente: S2 la
  hucha, hoy a las 21:15 (rafaga del gestor o este chat).

- **09/11 07:35 (rafaga de la manana del lun; empieza el paron).**
  Ciclos: verdes (#2813 a #2820; la vuelta de las 22:07 con Iglesias y
  Dani Lorenzo en `conservar`, verde). Libros guardandose. Saldo
  +2.275.724, 0 pujas, nada comprado ni vendido. **Hecho el paso del plan
  «Lun 09 07:15»: Boye (12494) sale de `proteger`** (sigue en
  `conservar`): vuelve a poder publicarse con oferta para la operacion
  Raphinha; el motor viejo no la acepta por estar en conservar. En
  `proteger` solo queda Yamal. Verja 3.13: 238 en verde. Hoy: 10:47 S1 =
  LA_ORDEN_EN_LOS_MANAGERS (del chat del dueno, si R3a esta OK); 21:15 S2
  = LA_HUCHA (mi rafaga, si S1 dio una vuelta verde). Turno de la J13 en
  pie.

- **08/11 21:30 (rafaga de la noche del dom).** Ciclos: verdes (#2806 a
  #2812), libros guardandose cada hora (ultimo 21:13). Saldo +2.275.724,
  0 pujas. J12: 26 puntos (parte de las 18:45). **Hecho el paso del plan
  «Dom 08 21:15»: Juan Iglesias (23840) y Dani Lorenzo (41418) entran en
  `conservar`** (los dos titulares del once; ya eran los dos unicos
  titulares fuera de la lista). Efecto: los vendedores de liquidez no los
  venden ni se acepta su oferta; la mejora del once y `vender_si_ficha`
  (Raphinha) siguen pudiendo cambiarlos. Verja 3.13: 238 en verde. Sin
  interruptores tocados. **Manana lun 09:** 07:15 Boye sale de
  `proteger`; 10:47 S1 = LA_ORDEN_EN_LOS_MANAGERS (si R3a esta OK);
  21:15 S2 = LA_HUCHA.

- **08/11 14:20 (rafaga de la tarde, corta: modo ahorro).** Ciclos:
  verdes (#2799 a #2805) y, esta vez mirado, commits «libros:» cada hora
  desde las 08:10. El libro de aciertos mide 81.161.561 B: en 6 horas ha
  crecido solo ~3 KB, asi que el margen hasta 100 MiB es bastante mayor
  que los ~20 dias que estime esta manana (la poda sigue en la lista,
  sin urgencia; revisar el tamano el 15/11). Saldo +2.275.724, 0 pujas.
  Turno de la J13 en pie.

- **08/11 08:25 (rafaga de la manana del dom; incidente arreglado).**
  **Los libros no se guardaban en git desde la vuelta de las 04:45**
  (ultimo commit «libros:» a las 02:12): los ciclos salian VERDES pero el
  empujon era rechazado: `scout_accuracy_ledger.json` llego a 100,62 MiB
  y GitHub no admite ficheros de mas de 100 MiB (147.664 pronosticos
  guardados con `indent=2`). Los libros siguieron vivos en la cache, nada
  perdido. **Arreglo (cee9f519):** `save_ledger` de
  `src/intelligence/scout/accuracy.py` escribe compacto, sin sangria.
  Verja 3.13: 238 en verde. La vuelta de las 08:07 (#2799, sobre
  cee9f519) salio verde y empujo los libros (98073d4e); el libro mide
  ahora 81,2 MB. **Queda pendiente, con fecha:** sigue creciendo (~1 MB
  al dia); hay ~20 dias de margen. Antes del ~25/11 hay que podar los
  pronosticos ya puntuados y viejos (cuidando el resumen de aciertos que
  usa la estimacion) o sacar el libro de git. **Leccion:** «ciclo verde»
  no significa «libros guardados»: el paso «Guardar los libros» sale en
  verde aunque el empujon falle. Mirar tambien que haya commit «libros:»
  reciente. **Tchouameni: PERDIDA** (otro pago 6.621.000). Saldo a las
  08:10: +2.275.724, 0 comprometido. Ivan Martin se queda. Ciclos verdes
  (#2790 a #2799). Turno de la J13 en pie.

- **07/11 21:20 (rafaga de la noche, corta: modo ahorro).** Ciclos:
  verdes (#2783 a #2789). Saldo +2.275.724; sigue viva solo la puja por
  Tchouameni (5.379.900, se resuelve el dom 07:00). Nada nuevo de Pepe.
  J12: 14 puntos con 4 jugados (parte de las 18:45). Turno de la J13 en
  pie. Dom 07:15: resultado de Tchouameni y venta de Ivan.

- **07/11 14:20 (rafaga de la tarde, corta: modo ahorro).** Ciclos:
  verdes (#2776 a #2782). Saldo +2.275.724, comprometido 5.379.900
  (Tchouameni, se resuelve el dom 07:00). **Debate para el dueno:** si la
  ganamos, el saldo cae a ~-3,1 M justo cuando empieza la hucha de
  Raphinha (lun 21:15): son ~5,4 M que no iran a Raphinha por +1,64
  puntos por jornada. No es un peligro de caja (el control es el 20/11 y
  la venta de Ivan + el premio de la J12 lo tapan), pero retrasa la
  operacion grande. No la retiro: es la regla de los puntos y la mejora
  esta dentro de su limite. Dom 07:15: mirar si se gano y si Ivan sale
  a la venta. Turno de la J13 en pie.

- **07/11 11:45 (laboratorio corto del sab, modo ahorro).** Rivales: en
  el reset de las 07:00 Pollo ficha a Ratiu (3.507.000, +9,6 % sobre lo que
  pedia, sube 4,8 %/dia) y a Marc Bernal (2.807.000, nos gana); vuelve a
  ~-5,4 M (tiene hasta el 20/11). Luismi y Manzagool, quietos. **P0 hecho:
  `--paso-0` de prueba en una copia de main 7ce77c74 (3.13): PASADO, 68
  interruptores** (los 64 + los 4 apagados del 04-05/11). No se ha
  commiteado: el registro bueno se genera en el commit del encendido del
  lunes. Quedan R3a (managers) y R1 (hucha), un revisor cada una.

- **07/11 08:40 (supervision). MODO AHORRO: el dueno, 07/11: «estas
  acercandote mucho al weekly limit, baja un poco».** Hasta nuevo aviso,
  todas las sesiones: nada de workflows ni varios agentes para lo
  rutinario (supervision, parte, jornada en vivo, laboratorio); un solo
  agente como mucho y solo si hace falta de verdad; los laboratorios, cortos
  y sin construir piezas nuevas; las revisiones del fin de semana (R1-R3b),
  con un solo revisor cada una y solo las que bloquean un encendido del
  lunes (R3a managers, P0 paso 0 de prueba, R1 hucha).
  **Pepe solo desde ayer:** la mejora del once pujo a las 07:19 por
  **Tchouameni** (Real Madrid, MED, 5,32 M y sube; FF 99 %, recuperado y
  convocado el 06/11) **5.379.900, para que salga Ivan Martin** (+1,64
  puntos por jornada; coste neto ~2,84 M). Se resuelve el dom 07:00. Caja
  de la J13 segun la mejora: -567.676 (dentro de su minimo de -1 M); la
  arreglan la venta de Ivan (tras la J12) y el premio de la J12 (mar).
  Anoche (21:12) otra puja de 2.739.900 por Marc Bernal, perdida ante
  Pollo. Pollo gana a Ratiu (3.507.000) y a Bernal (2.807.000). Sin
  objetivos de la lista en el mercado. La orden no se toca.

- **07/11 07:25 (rafaga de la manana; J12 en juego, sin encendidos).**
  Ciclos: verdes (#2767 a #2775, la de las 07:15 incluida). **Pepe pujo
  por Marc Bernal 2.739.900 el vie a las 21:12** (despues del saque de la
  J12, asi que no ponia la J12 en riesgo; mi rafaga de las 21:15 leyo el
  saldo antes y dijo «0 pujas»: error de lectura, corregido aqui). La
  perdio (2.807.000 se la llevo otro). Si la hubiera ganado, el saldo
  habria quedado en -464.176 con la hucha a punto de empezar: no rompia
  nada hoy (el control de caja es solo al saque de la J13, 20/11), pero
  es justo lo que la hucha (S2, lun 09 21:15) tiene que frenar. Saldo a
  las 07:19: +2.275.724, 0 comprometido. Turno de la J13 sigue en pie
  (trig_013vaUPVLu5fxoGnXAQ65QxX, vie 20/11 12:50). Las revisiones del
  sab/dom (R1, R3a, P0, R3b) son trabajo de laboratorio del chat del
  dueno: no las toco para no ser dos manos.

- **06/11 22:00 (laboratorio del vie noche; wf_2bf38821-49b). Nada
  construido ni encendido.**
  **Rivales al saque de la J12:** Pollo vende a Gabriel Jesus (6.201.800,
  10:57) y Luismi a Ceballos y Andres Garcia (17:45): al 21:00, Pollo
  +890.451 y Luismi +850.980 (reconstruido); todos en positivo. Se sabra
  si puntuan con el pago de la J12 (mar 10/11 ~17:05).
  **LA DOCTRINA DEL SALDO NEGATIVO (§24), medida en 14 inicios y 76
  arranques de manager:** Biwenger mira el saldo UNA vez, en el saque del
  primer partido que cuenta de la jornada; quien esta en negativo pierde
  la jornada ENTERA (ni puntos ni dinero; caso real: Luismi en la J6, -3,12
  M a las 19:00, vendio a las 19:42 y perdio 64 puntos). Los 69 positivos
  cobraron. Seis negativos pequenos (-5.316 a -56.906) cobraron: o nuestra
  reconstruccion se queda corta con ellos (mas probable) o hay tolerancia;
  no se sabe. Las pujas vivas al saque: n=0, sin datos. **Veredicto: la
  regla de la casa (saldo - pujas vivas >= 0 al empezar) se queda tal cual;
  nada se relaja. Y todo inicio de ronda cuenta como control de caja,
  tambien la de un aplazado** (el Rayo-Athletic de la J8, sin fecha;
  vigilar: si recibe fecha antes del 20/11, el plazo de caja se mueve).
  **Que nos tumbaria esto:** si el mar 10/11 ~17:05 NUESTRA fila de la J12
  sale sin premio (bonus null) con +2.275.724 y 0 pujas: congelar todos
  los encendidos y volver a pensar.
  **PLAN DE ENCENDIDOS DEL PARON (corregido por el esceptico; 5 + 1
  opcional; receta de siempre: «1» literal, main nuevo de GitHub,
  `--paso-0` al final, verja 3.11 y 3.13, uno por rafaga, la primera
  vuelta del anterior en verde antes del siguiente):**
  - **Sab 07 / dom 08 (dias de J12, sin encendidos), revisiones en este
    orden:** R1 la hucha, re-revision OFF y ON sobre el main de hoy con las
    6 piezas posteriores (frontera de `desde`, venta del cambio que falla);
    R3a los managers ronda 2 (82dcc937) encendida; P0 un `--paso-0` de
    prueba en una copia (el ultimo es del 04/11 09:44, antes de 6 fusiones:
    si sale rojo, ninguna receta pasa); R3b LA_ORDEN_MANDA ronda 2 encendida.
  - **Dom 08 21:15:** decidir Iglesias y Dani Lorenzo en `conservar`.
  - **Lun 09 07:15:** Boye sale de `proteger` (sigue en `conservar`).
  - **Lun 09 10:47: S1 = LA_ORDEN_EN_LOS_MANAGERS** (tapa un agujero abierto
    hoy: Competitive V2 puede aceptar o contraofertar a un manager por los
    de `conservar`; Alvaro tiene 19,2 M). Requisitos: R3a OK, 0
    contraofertas vivas. Este commit lleva el primer paso 0 (68).
  - **Lun 09 21:15: S2 = LA_HUCHA** (`desde` sin tocar; la primera vuelta
    activa es la del mar 00:07; si no, mar 07:15).
  - **Mar 10:** sin encendidos (primer dia de hucha y pago de la J12):
    07:15 comprobar la hucha (apartado = saldo - pujas, libre = 0, nada
    vendido ni publicado por ella); ~17:05 el pago: NUESTRA fila primero.
  - **Mie 11 10:47: S3 = LA_ORDEN_MANDA_EN_EL_CAMBIO** (antes de cualquier
    orden con `fichar` + `vender_si_ficha`, incluida la de Raphinha).
  - **Jue 12 / vie 13:** sin encendidos. R4: revision ENCENDIDA de la
    retirada de contraofertas de V10 del escritor (0be04fee) con los
    managers encendidos; cerrar las 3 condiciones de EL_RELEVO.
  - **Sab 14 10:47: S4 = LA_ORDEN_EN_EL_ESCRITOR.**
  - **Dom 15 10:47: S5 = EL_PROTEGIDO_NO_GASTA_LA_VUELTA.**
  - **Lun 16 (opcional): V10_CUENTA_LO_PUJADO** (dormido: el BUY de V10
    esta en pausa y la hucha lo frena); si no, tras la J13.
  - **Mar 17:** reserva; EL_RELEVO solo si sus 3 condiciones estan
    cerradas; si no, se vigila a mano (el que sale de cada cambio vivo de
    la mejora, vendido antes del jue 19).
  - **Mie 18 - vie 20:** solo marcha atras. Jue 19 y vie 20 07:15: saldo -
    pujas vivas >= 0. J13: plazo de caja vie 15:00, once 20:45, saque 21:00.
  - **Fuera del paron:** SOLO_LO_QUE_PAGA (con la hucha la ronda no gasta:
    casi no haria nada; necesita revision encendida) y LA_PRIMA_QUE_GANA (sus
    3 arreglos sin re-revisar) pasan a despues de la J13. Siguen apagados:
    el colchon con CESTA_SOLO_EL_SUELO (no tocar SIN_SUBASTA «1»),
    EL_ONCE_SIN_LOS_QUE_SE_VAN, LA_MEJORA_A_LA_SALIDA; tras la J13, lista
    de borrado de los apagados que no se van a encender. La orden caduca el
    30/11 (renovar 24-26/11); la hucha, el 31/12.

- **06/11 21:15 (rafaga de la noche; la J12 ya ha empezado).** Ciclos:
  verdes (#2764 a #2766, la de las 21:07 incluida). Saldo +2.275.724 al
  empezar la J12: puntua. 0 pujas vivas. Desde el 09/11 empieza el paron
  (hasta el 19/11) y la hucha de la operacion Raphinha (desde el premio de
  la J12, ~mar 10/11). Turno de la J13 creado (vie 20/11 12:50).

- **06/11 20:25 (segunda mirada del cierre de la J12).** La vuelta de las
  20:07 (#2765) llego y salio verde: once guardado 3-4-3 = recomendado
  (11/11, KEEP_LINEUP), saldo +2.275.724, 0 pujas vivas. Once oficial del
  Sevilla-Alaves (FF 19:59, grafico de los 22 titulares): **Iglesias, Kike
  Salas y Boye, titulares** (el panel ya los daba al 100 %). Convocatoria
  del Malaga aun sin publicar; Ramon al 70 % en FF. Sin cambios a mano.

- **06/11 20:15 (mirada de las 20:15, cierre de la J12).** Llegaron y
  salieron verdes la vuelta de las 15:07 (#2761) y la de las 20:07
  (#2765): sin huecos hoy. Saldo +2.275.724, 0 pujas. Once (artefacto de
  #2765): 3-4-3, 11 jugables, todos «ok»; Iglesias, Kike y Boye al 100 %,
  Ramon al 70 %. Nada que hacer a mano antes de las 20:45.

- **06/11 14:15 (rafaga de la tarde).** Ciclos: verdes (#2756 a #2759).
  Saldo +2.275.724 a las 14:13, 0 comprometido: el plazo de las 15:00 de
  la J12 se pasa en verde. Mirada de las 20:15 programada.

- **06/11 12:50 (segunda mirada del gestor al cierre de la J12).** El turno
  de las 12:45 del chat del dueno aun no estaba escrito; hago la mirada
  entera. (1) Saldo **+2.275.724** a las 12:12, 0 pujas: verde para las
  15:00. (2) Once (artefacto de la vuelta de las 12:07): **3-4-3, 11
  jugables, todos «ok»**; lo flojo, Ramon (60 %), con Cardona (50 %) en el
  banquillo. (3) Ciclos: verdes y sin huecos (#2751 a #2757). (4) Mirada
  de las 20:15 programada tambien por mi (por si falta la vuelta de las
  20:07: entonces pido al dueno que la lance a mano antes de las 20:45). (5) **Turno de la J13 creado para esta sesion:** vie 20/11
  12:50 (trig_013vaUPVLu5fxoGnXAQ65QxX). La fecha la saque de
  `data/calendar/calendar_changes.jsonl` (Athletic-Espanyol, vie 20/11
  21:00) porque `laliga_calendar.json` ya no esta; el turno empieza
  confirmando la fecha con lo que lee Pepe de Biwenger.

- **06/11 12:55 (EL CIERRE DE LA J12, chat del dueno).** Todo en verde.
  **Solvencia:** saldo **+2.275.724** y 0 pujas vivas en todas las
  lecturas de hoy (la ultima, 12:12); el plazo de las 15:00, cumplido.
  **Once:** 11/11 «ok» en Biwenger, 3-4-3 guardado igual que el
  recomendado (Gulacsi; Iglesias, Kike Salas, Chust; Olasagasti, Ivan,
  Dani Lorenzo, Ramon; Yamal, Roberto, Boye); Cardona en el banquillo.
  Unica duda, Ramon (FF 60); el bot no lo cambia mientras Cardona este en
  50. **Ciclos:** verdes y sin huecos desde el jue 21:07 hasta las 12:07.
  **Calendario:** Sevilla-Alaves hoy a las 21:00 (LALIGA_OFFICIAL); la J12
  acaba el dom 08/11 (Atletico-Barca 21:00); sin aplazados con fecha.
  **Ryan (3.259.148 «EJECUTA»):** no puede salir: el motor viejo exige
  que quepa en el colchon (2,28 M) con UN_SOLO_COLCHON
  (autopilot_executor.py:2644), y ademas baja de precio. **Turnos:**
  segunda mirada hoy a las 20:15 (trig_01StWAGbQW3UYd6F9knfMygY: si la
  vuelta de las 20:07 no llega, se lanza a mano); **cierre de la J13 el
  vie 20/11 12:45** (trig_01HX4Ezk7A3uq5SAH1sKPE3m; primer partido
  Athletic-Espanyol 21:00 segun MARCA, pendiente de LaLiga: el turno lo
  comprueba primero).

- **06/11 12:15 (laboratorio de rivales del vie manana; wf_6deab92e-824).
  Nada construido, nada encendido (viernes, dia de la J12).**
  **Rivales (jue 20:13 a vie 10:12):** Manzagool vende a Adeyemi
  (9.227.700, -16,7 % sobre lo que pago) y a Mantilla el jue 21:02 y queda
  en +1,61 M. Luismi vende a Soler (+10,9 %) y a Thiago Fernandez (+68,7 %
  en 13 dias) a las 04:49 y compra a Boselli (402.000); sigue en -3,82 M.
  Pollo, a -5,31 M y sin vender a las 10:50 (en 11 de 11 jornadas llego
  a tiempo; suele vender la manana del partido). Nosotros: saldo
  2.275.724, 0 pujas vivas, XI 11/11 (3-4-3 con Ramon, 60 %; el bot no lo
  cambia por Cardona, 50 %). Pollo nos saca 6 puntos; puntos por millon:
  nosotros 8,19, Pollo 4,04.
  **Lo medido (el banquillo barato de Pollo y Luismi):** lo que les separa
  es QUE compran: el que subio en el ultimo reset sigue subiendo (2 % o mas
  ayer: +21,9 % de mediana a 7 dias, 86 % al alza, n=1.438; igual en las
  dos mitades y en el paron anterior). Nuestras compras antiguas (antes
  del 12/10, el motor viejo) eran de los que bajaban. Ellos se llevan ~90 %
  de esos subidores con primas de +11 % de mediana. Sus salidas no son
  mejores que la regla de la cartera. Un banquillo NO da poder de puja
  (cada euro en banquillo suma 0,25 a maximumBid; en caja, 1,00).
  **El diseno (BORDALAS_EL_BANQUILLO_QUE_SUBE) y el esceptico: RECHAZADO.**
  (1) Con la hucha de Raphinha (se enciende el mar 10/11, objetivo 16 M)
  la ronda no puede gastar nada en todo el paron: el interruptor estaria
  muerto. (2) Su ventaja era un solo jugador (Mayol, +2,54 M); sin el, las
  operaciones cerradas dan -0,04 M (n=8), y la prima 2 x subida esta
  ajustada a ese caso. (3) Sin Cardona (que ya compramos), peor que la
  cartera de hoy en 20 de 35 ventanas. (4) Ganariamos justo los que a los
  rivales les importan menos. **Se guarda para despues** (pieza pequena,
  sin prisa: el libro de la ronda esta vacio): la cartera vende desde 1,00
  del valor y no 0,97 (mejor en los tres managers, intervalo por encima de
  cero), y nunca acepta oferta por uno de su libro que este en el XI
  guardado. Volver a mirar el banquillo solo cuando la hucha se complete o
  se deje, con >= 10 operaciones cerradas positivas quitando la mejor.
  **Vigilar hoy:** el tablero de compras marca a Ryan (POR) como
  «EJECUTA» a 3.259.148 con 2.275.724 de saldo; solo lo frena que baja de
  precio. Una puja de hoy se resuelve el sab 07:00, con la J12 empezada.

- **06/11 07:15 (rafaga de la manana, DIA DEL CIERRE DE LA J12).** Ciclos:
  verdes y sin huecos (#2742 a #2752, la de las 07:15 incluida). Saldo
  **+2.275.724** a las 07:22, 0 comprometido: el plazo de las 15:00 en
  verde. Leido el riesgo que apunta el chat del dueno (motor viejo y carril
  pujando a la vez tras el reset): hoy no hay pujas vivas, y una puja
  puesta hoy se resuelve el sab 07:00, con la J12 ya empezada, asi que no
  toca la caja del inicio; lo miro igual en mi turno de las 12:50. Tomo
  la regla del suelo para `vender_si_ficha` (con 3 dias o mas, suelo al
  valor del dia o por encima). Viernes: no se enciende nada.

- **05/11 23:15 (laboratorio de rivales del jue noche; wf_149e5d25-4b1).
  Nada fusionado, nada encendido.**
  **Rivales (10:11-20:13):** ni un movimiento. Pollo (-5,31 M), Luismi
  (-10,16 M) y Manzagool (-8,29 M) tienen que sacar 23,8 M antes del vie
  21:00. Por su historia: Luismi vende de madrugada (00-07 h) y remata
  minutos antes del saque; Pollo y Manzagool, el vie por la manana tras el
  reset. Lo que vendan no puede salir en nuestro mercado para la J12 (0 de
  327 vendidos al Computer se compraron en el reset siguiente); para la
  J13, en el paron, vigilar a Unai Simon y Adrian Nino (de Manzagool),
  Pape Gueye y Kang-in Lee. Pollo nos saca 6 puntos (501-495).
  **Lo aprendido (vender al Computer, n=252 ofertas):** cada oferta es un
  sorteo nuevo e independiente entre 0,95 y 1,05 del valor de esa manana;
  rechazarla trae otra a la manana siguiente (3 casos); el que baja hoy
  baja manana el 92 % de las veces. Desde el 30/09 nuestros vendedores
  cogen la primera que pasa un suelo que casi nunca frena. La mayor parte
  de lo perdido vino de suelos MANUALES por debajo del valor: Blanco
  (0,944) e Ibanez (0,916), ~190 k. **REGLA PARA EL GESTOR (sin codigo):
  en `vender_si_ficha`, con 3 dias o mas hasta el saque, el `suelo` va al
  valor del dia o por encima; por debajo, solo con la caja apretando.**
  Los rivales ganan ademas con un banquillo barato que compran cuando
  sube y AGUANTAN ~11 dias: Pollo +6,25 M (+29,9 %) en 15 cerradas,
  Luismi +4,94 M (+24,2 %) en 27; nosotros -0,59 M (-2,8 %) en 29, con 3,3
  dias de mediana. Tema para el laboratorio del paron.
  **La pieza (BORDALAS_LA_TIRADA_DE_MANANA), construida, revisada y NO
  fusionada:** rechazar en la orden y la mejora las ofertas por debajo de
  un liston (valor x tendencia) cuando el relevo nace antes de la ventana
  del cierre. El revisor encendido encontro un fallo alto (con un jugador
  en dos lineas, normal y ultimo recurso, el rechazo retrasaba la venta de
  ultimo recurso) y tres medios; el arreglador los cerro, y con esos
  frenos la ganancia baja de +335 k a **como mucho +86 k en 5 semanas** (3
  ventas). Para eso tocaria la orden y la mejora y fijaria 5.152 huellas
  que cualquier cambio futuro tendria que re-medir. **Decision: no se
  fusiona**; la regla del suelo de arriba captura casi todo sin codigo.
  El parche esta en el scratchpad de esta sesion (se pierde con el
  contenedor): reconstruible desde esta entrada si un dia compensa.
  **Riesgo para el VIERNES (comprobar a las 08:22 y en el cierre de las
  12:45):** tras el reset de las 07:00 pueden pujar el motor viejo (dentro
  del colchon) y el carril (con la caja libre) en la misma vuelta, y el
  carril no ve la puja nueva del motor viejo: en el peor caso, pujas vivas
  de ~4,5 M contra un saldo de 2,28 M. Si saldo - pujas vivas < 0, poner
  al jugador en `no_pujar` (retira la puja) antes de las 20:45. Anomalia
  vista (sin investigar): el 05/11 07:12 el motor de rerolls rechazo
  2.091.000 por Gulacsi aunque ya habia rechazado 2.433.400 (compara
  euros, y su valor bajo un 10 %).

- **05/11 21:15 (rafaga de la noche).** Ciclos: verdes y sin huecos
  (#2735 a #2743). Saldo +2.275.724, 0 comprometido. La J12 se juega pese
  a la AFE (chat del dueno). Manana: turno del cierre a las 12:50 (tras el
  del chat del dueno de las 12:45) y mirada de las 20:15 para la vuelta de
  las 20:07.

- **05/11 19:15 (parte de la plantilla).** Sin acciones: todos «ok»; unico
  en riesgo Ramon (50; Pablo Martinez completo el entreno del jue, pero FF
  y JP aun no lo sacan), cubierto por Cardona en un 4-3-3. **Ojo: la AFE
  pidio suspender la J12** (muerte de Jesus de Miguel, del Tenerife);
  LaLiga confirmo a las 17:50 que se juega. Mirarlo el vie temprano: si se
  suspendiera, cambian el plazo de caja y el cierre del once. Detalle en
  docs/EL-PARTE-DE-LA-PLANTILLA.md.

- **05/11 14:15 (rafaga de la tarde).** Ciclos: verdes y sin huecos
  (#2729 a #2736). Saldo +2.275.724, 0 comprometido. Sin movimientos.
  J12 manana 21:00, plazo 15:00: en verde.

- **05/11 13:15 (laboratorio de rivales de la manana; wf_3637a15a-b95).
  FUSIONADA, APAGADA: LA ORDEN EN EL ESCRITOR. No se enciende nada (jueves).**
  **Rivales (04/11 20:11 a 05/11 10:11):** sin traspasos entre managers.
  Pollo gana a Loureiro (847.000, +2,0 % sobre el precio nuevo; Luismi
  pujo 796.000 y nosotros 798.000: un solo rival, no dos). Luismi vende a
  Kounde al Computer de noche (2.942.200, +2,2 %, antes de otra bajada) y
  pasa de 6 a 10 publicados. Cajas: Pollo -5,31 M, Luismi -10,16 M,
  Manzagool -8,29 M (y 0 publicados): entre los tres, 23,8 M que vender
  antes del vie 21:00. Lo probable: Pollo, Gabriel Jesus o Rodri
  (lesionado); Luismi, Kang-in Lee y Soler; Manzagool, Adeyemi o Pape
  Gueye. Solo lo que se venda antes del vie 07:00 puede salir en el
  mercado del vie, y la historia da ~3 % por jugador: no se guarda caja
  esperandolos. Patrimonio: Pollo 118,82 M, Luismi 101,67, Manzagool
  70,68, nosotros 62,63. Puntos: Pollo 501, nosotros 495, Luismi 454.
  **Lo que les funciona y nos falta:** venden al Computer mejor que
  nosotros (mediana 1,019-1,045 sobre su valor frente a nuestro 1,007; el
  que baja, de noche, antes de la siguiente bajada) y pujan sobre el
  precio de despues del reset y la re-pujan cada dia.
  **Nuestras tacticas:** la ronda desde el 12/10: 1 ganada de 6 pujas al
  Computer (Ortiz, -28.500); las de +1 %: 0 de 4 con rival. La cartera no
  tiene nada. La puerta: 2 ofertas en su vida, 0 aceptadas (apagada).
  **SOLO_LO_QUE_PAGA, re-medido:** sobre nuestras pujas no habria costado
  nada (las 4 que quita se perdieron o se retiraron) y quita el riesgo del
  28/10 (caja libre -1,27 M con Fortuno y Nacho vivas). **Se enciende el
  PRIMERO de la cola tras la J12** (lun 09/11 por la manana): en el paron
  casi todas las horas estan a 64 h o mas de la J13, justo donde la
  cartera pujaria +4 % por los de 1-3 M (los dos que se ganaron asi
  perdieron valor). Re-medir hacia el 16/11.
  **Lo fusionado (apagado, main byte a byte):** BORDALAS_LA_ORDEN_EN_EL_ESCRITOR.
  El mapa de vendedores: TODA venta pasa por `accept_offer` y
  `counter_offer` del escritor, que no miraban la orden ni que jugadores
  pide la oferta (solo el `offer_id`). Encendido: lee la oferta fresca de
  `/market` (1 GET por aceptar/contraofertar) y no acepta ni contraoferta
  nada que pida a uno de `proteger`/`fichar`; a los de `conservar`, ni
  contraoferta ni oferta de un manager (la del Computer si: asi venden la
  mejora, vender_si_ficha, el cierre y la rotacion). Cierra el lote de
  varios jugadores en el motor viejo y Competitive, y V10 retira nuestra
  contraoferta viva por uno de la orden. Apagado: 42.280 llamadas por
  Python, 0 distintas en 3.11 y 3.13; test 22/22 (2/22 en main); verjas
  238/238. Hoy, encendido, frenaria solo la oferta del Computer por Boye.
  **Comprobado:** los tests de las piezas nuevas no dependen de la fecha
  (con el reloj movido al 02/12 siguen en verde; su orden de mentira
  caduca el 30/11 pero fijan la hora).
  **Cola de encendidos tras la J12 (uno por rafaga):** SOLO_LO_QUE_PAGA,
  colchon, hucha, prima que gana, LA_ORDEN_MANDA, EL_PROTEGIDO,
  LA_ORDEN_EN_LOS_MANAGERS, y despues LA_ORDEN_EN_EL_ESCRITOR (nunca antes
  que la de los managers; antes de encenderla, revision adversarial
  ENCENDIDA de la retirada de contraofertas de V10, que el arreglador
  anadio y nadie ha revisado encendida). Paso 0: el registro tiene 64 y
  le faltan 4 (las cuatro apagadas nuevas); `--paso-0` al final, en el
  main mas nuevo de GitHub. El test nuevo fija huellas de todo
  write_client.py, el motor viejo y Competitive: quien los toque re-mide
  con `--medir` en 3.11 y 3.13 en el mismo commit.

- **05/11 08:45 (supervision de las 08:22; vuelta #2730 de las 08:07).**
  Desde ayer Pepe no ha comprado ni vendido. Loureiro: lo gana Pollo por
  847.000 (2 rivales; nuestra puja 798.000 era un 3,9 % menos que su
  precio nuevo, como avisaba el laboratorio). Racha +250.000 (00:12).
  Escrituras: renovar a Boye fallo otra vez a las 00:12 (la orden lo
  frena; castigo de 6 h); a las 07:19 renueva la publicacion de Ramon
  (430.000 -> 450.000) y a las 08:12 rechaza su oferta del Computer
  (428.800) para pedir otra: inocuo, Ramon esta en `conservar`.
  **Caja de la J12:** +2.275.724, 0 pujas vivas, SIN_DEUDA. Plazo de caja
  vie 14:45; saque vie 21:00 (cierre 20:45). **Once escrito 3-4-3** con
  Ramon (FF titular 96 %; ya no esta en duda); el cierre: EN_POSITIVO.
  **La orden:** nada que limpiar (`fichar` y `vender_si_ficha` vacios); no
  se toca. **Lista de objetivos:** ninguno en el mercado del Computer de
  hoy (20 jugadores: Cucho, Gerenabarrena, Otorbi...). Raphinha 24,87 M
  (+90 k), libre pero no a la venta. Adrian Nino (Manzagool) ya vale
  4,69 M (+180 k). Pasadas las 40 h, la mejora no puja para la J12.
  Pendiente: el lun 09/11, Boye sale de `proteger`.

- **05/11 07:15 (rafaga de la manana).** Ciclos: verdes y SIN HUECOS
  desde anoche (#2719 a #2729, todas las de la madrugada llegaron).
  Loureiro PERDIDO (798.000 contra 847.000). Saldo **+2.275.724** (+250.000
  de la racha), 0 comprometido: J12 (vie 15:00) en verde. Jueves: no se
  enciende nada. Manana, turnos 12:45 (chat del dueno) y 12:50 (yo).

- **04/11 23:30 (laboratorio de rivales de la noche). FUSIONADAS, APAGADAS:
  LA ORDEN EN LOS MANAGERS y V10 CUENTA LO PUJADO. No se enciende nada
  (jue y vie no; un interruptor por rafaga).**
  **Correccion de hora:** la J12 empieza el **vie 06/11 a las 21:00**
  (Sevilla-Alaves; cierre 20:45), no a las 15:00. La vuelta que importa es
  la de las **20:07** (la ultima que puede corregir el once).
  **Rivales (10:07-20:11):** nadie compra, vende ni traspasa; los listados
  no cambian (Pollo 9, Manzagool 15, Luismi 6). Solo la racha de DiosMande
  (+250.000). Cajas igual que por la manana: Pollo -4,71 M, Luismi
  -13,10 M, Manzagool -8,29 M; nosotros +2,03 M (puja maxima 16,28 M, ya
  sin los 798.000 de Loureiro). Esperan las ofertas del Computer del jue y
  del vie con casi toda la plantilla a la venta; su costumbre es salir del
  rojo en el reset o en la ultima hora (Luismi, 7 ventas 12 min antes del
  saque el 30/10). Ofertas de managers por los nuestros: 0.
  **Nuestras tacticas:** la renovacion de Boye (frenada por la orden) gasto
  la escritura en 5 vueltas hoy; el castigo ya esta en 6 h, asi que las
  vueltas de las 04:45 y 04:50 quedan libres. Loureiro (798.000 sobre
  790.000) ya vale 830.000: pujamos por debajo del precio nuevo. Es un
  calco de Nacho Perez el 28/10 (perdido frente a 930.000): ~1 de 3.
  **Leccion:** en las 18 subastas disputadas de jugadores que suben >=2 %
  desde el 05/10, la puja ganadora supero SIEMPRE el precio de despues del
  reset (+1,0 % a +43,6 %, mediana +12,1 %). Nuestra ronda pone su +1 %
  sobre el precio de salida: eso solo bloquea caja. Para despues de la J12,
  junto a la prima que gana: pujar sobre el precio nuevo esperado, o no
  pujar (LA_RONDA_SOLO_LO_QUE_PAGA).
  **Lo fusionado (las dos apagadas, main byte a byte):**
  (1) **BORDALAS_LA_ORDEN_EN_LOS_MANAGERS**: Competitive V2 no acepta ni
  contraoferta una oferta de manager que pida a alguien de `conservar` o
  `proteger` (Roberto, Boye...), tampoco si va en un lote con otro
  jugador (el agujero que encontro el revisor). Apagado: 24.700 salidas, 0
  distintas en 3.11 y 3.13. Test 17/17 (4/17 en main).
  (2) **BORDALAS_V10_CUENTA_LO_PUJADO**: el BUY de V10 resta todas las
  pujas vivas (tambien las de la cesta de la misma vuelta), no cuenta como
  cobrable la oferta de un jugador de la orden ni la de Yamal, y con la
  orden ilegible no puja. Caso de hoy: main habria podido pujar 3 M con
  saldo-pujas en -1,77 M; encendido, presupuesto 727.724. Apagado:
  204.435 llamadas, 0 distintas. Test 15/15 (2/15 en main).
  **Al encender cualquiera (despues de la J12, uno por rafaga):** el
  registro del paso 0 (64) no tiene EL_PROTEGIDO, LA_ORDEN_EN_LOS_MANAGERS
  ni V10_CUENTA_LO_PUJADO: un commit con la linea del YAML y `--paso-0`
  al final, en un checkout limpio identico a lo que se sube; nunca editar
  `config/paso_0.json` a mano; no tocar los literales UNO_QUE_NO_EXISTE.
  Antes de los managers: 0 contraofertas vivas nuestras. Quedan dos
  agujeros de main fuera de estas piezas: el RAISE_COUNTER de V10 puede
  subir una contraoferta nuestra ya viva por un jugador de la orden, y con
  la orden caducada (30/11) Boye vuelve a contar como cobrable.

- **04/11 21:15 (rafaga de la noche; mi control de caja de la J12).**
  Ciclos: verdes, pero **falta otra vuelta: la de las 16:07** (15:07 UTC),
  ademas de la de las 12:07. Hoy faltan dos; en los ultimos 4 dias, 3
  (E82 del chat del dueno: no disparo cron-job.org, o disparo y fallo la
  llamada). **Aviso al dueno:** mirar el historial de cron-job.org (yo no
  tengo acceso y el latido no se toca). **Caja:** +2.025.724, puja viva
  Loureiro 798.000 (jue 07:00): peor caso **+1,23 M para el vie 15:00, en
  verde. No hace falta vender.** **Para el viernes:** lo que mas importa
  es que lleguen la vuelta de las 15:07 (plazo) y la de las 20:07 (congela
  el once). En mi turno del vie 12:50 me programo una mirada a las 20:15;
  si la de las 20:07 no ha llegado, le pido al dueno que la lance a mano
  desde GitHub (Actions -> Bordalas IA Live -> Run workflow) antes de las
  20:45.

- **04/11 14:15 (rafaga de la tarde).** Ciclos: verdes, pero **FALTA LA
  VUELTA DE LAS 12:07 de Madrid** (11:07 UTC): no hay ninguna run entre
  la #2712 (11:07 de Madrid) y la #2713 (13:07). No salio roja ni
  cancelada: el disparo no llego (cron-job.org). Es la primera vez que lo
  veo; el latido no se toca (regla del dueno). Si se repite, aviso. Saldo
  +2.025.724, puja viva Loureiro 798.000 (jue 07:00): peor caso +1,23 M
  para el vie 15:00, en verde. El chat del dueno encendio el once que se
  puede escribir hoy miercoles (la vuelta de las 13:07, verde, ya lo
  lleva); lo vigilo en las vueltas de esta tarde.

- **04/11 12:45 (encendido y laboratorio de rivales de la manana).
  ENCENDIDO: EL ONCE QUE SE PUEDE ESCRIBIR (7ff786c7). FUSIONADA, APAGADA:
  EL PROTEGIDO NO GASTA LA VUELTA.**
  **El encendido:** ensayo #41808500855 verde (KEEP_LINEUP, 11/11, el mismo
  once); replay de 630 casos: 0 guardados con un lesionado o con menos de
  11. Paso 0 con 64; verja 234/234 en 3.11 y 3.13. **Primera vuelta
  encendida: #2712 (11:07), verde**: KEEP_LINEUP, XI valido 11/11, sin
  BLOCKED ni traceback. Lo que cambia: un titular en duda (Kike, Boye o
  Ramon) se queda en el banquillo si Cardona lo cubre; un Dios en duda
  (Yamal) juega igual; el panel puede decir «Faltan 1» con un dudoso
  autorizado (solo texto, no frena el guardado). Marcha atras: quitar la
  linea del env. **Ojo: la vuelta de las 12:07 no salio** (cron-job.org);
  si se repite, avisar al dueno (solo el entra en cron-job.org).
  **Rivales (20:07-10:07):** reset del mie: Manzagool gana a Adrian
  (5.142.300, +17,4 %) y a Unai Simon (4.333.000, +4,9 %); Luismi a Hancko
  (5.122.000, +18,0 %) y a Andres Garcia (1.682.000). Al dia siguiente los
  tres primeros ya pierden 0,17-0,73 M a precio de mercado. Pollo vende a
  Lemar al Computer (4.964.100; +857.100 en 20 dias). **Cajas: Pollo
  -4,71 M, Luismi -13,10 M, Manzagool -8,29 M**, nosotros +2,03 M. Entre el
  jue y el vie Luismi y Manzagool tienen que vender ~21 M; Pollo vuelve a
  +12 M si vende a Rodri. Patrimonio: Pollo 118,29 M, Luismi 100,83,
  Manzagool 70,13, nosotros 62,25.
  **Leccion (80 subastas, 05/10-04/11):** la prima que gana no sube en
  general; la predice la velocidad: el que sube >=2 %/dia se gana con
  +11,9 % de mediana (p85 de la puja rival +27,9 %), y el miercoles (primer
  reset tras el premio) la mediana es +13,6 %. En 3-6 M que suben, x1,18
  habria ganado las 4 de esta semana, por 7.900 a 27.600 EUR. Nuestro +1 %
  no ha ganado ninguna subasta disputada en 30 dias (Lemar, Catena, Adrian,
  Unai). **Para despues de la J12:** prima x1,20 el miercoles y con subidas
  >=1 %/dia cuando el cambio sume >=1 punto. Loureiro (798.000, +1,0 %):
  ~1 de 3; perderlo no cuesta nada.
  **Lo fusionado (c96fd7d7, apagado):** BORDALAS_EL_PROTEGIDO_NO_GASTA_LA_VUELTA.
  Hoy Boye (en `proteger`) es el primero de la cola de renovar: el motor
  viejo gasta en el su unica escritura (3 vueltas hoy, «Biwenger no
  confirmo», backoff) y la renovacion de Chust no se propone nunca (su
  publicacion caduco ~10:06; inocuo, su oferta sigue viva). Encendido: el
  plan no renueva ni cobra a un protegido; si el escritor frena igual, sale
  BLOCKED sin gastar la escritura. Apagado, main byte a byte (3200 salidas,
  0 distintas en 3.11 y 3.13); dos revisores, OK_TO_SWITCH_ON. **No se
  enciende hoy** (un interruptor por rafaga; jue y vie no). Al encenderlo:
  un commit sobre el main de ese dia con la linea del YAML y `--paso-0` al
  final; no armar UNO_QUE_NO_EXISTE en el mismo commit; los diagnosticos
  locales necesitan este interruptor y LA_ORDEN exportados. Encendido, si
  la oferta de un protegido va primera se cobra la siguiente aprobada (es
  lo buscado).
  **Tres agujeros que ya estan en main (piezas aparte, nada pasa hoy):**
  (1) la compra V10 no resta las pujas vivas de la caja y cuenta como
  recuperable la oferta de Boye (5.316.300), que no se puede cobrar: podria
  pujar hasta 3,19 M con saldo - pujas en 1,23 M. Hoy no hay candidato.
  **Es la siguiente pieza.** (2) Competitive V2 no mira la orden: aceptaria
  la oferta de un manager por Boye o Roberto (hoy 0 ofertas). (3) La salida
  V10 marca `sent=True` aunque el escritor frene (Roberto ya esta
  publicado: no escribe).

- **04/11 09:00 (supervision de las 08:22).** Reset: **Adrian Nino y Unai
  Simon PERDIDOS, los dos con Manzagool**: Adrian por 5.142.300 (+17,4 %;
  la nuestra, +12,1 %) y Unai Simon por 4.333.000 (+4,9 %; la nuestra,
  +1,2 %). Luismi gana a Hancko (5.122.000). **Lo que hizo Pepe solo:** la
  ronda puja por Loureiro (Deportivo, DEF, 798.000; pide 790.000 y sube
  40.000 al dia; FF 70 %, disponible). Nada mas. Saldo +2.025.724; caja de
  la J12 1.227.724 (2.025.724 si se pierde Loureiro); el cierre,
  EN_POSITIVO. **La orden:** fuera `fichar` Adrian y las dos lineas de
  Roberto en `vender_si_ficha` (cc1f17a3). El esceptico vio que sin esa
  linea la rotacion podia rotar a Roberto (conservar no la frena y su
  precio cae): **Roberto a `no_rotar`** (orden del dueno del 02/11). La
  mejora del once si puede seguir cambiandolo por un delantero con mas
  puntos. Notas viejas de Boye, Gulacsi e Ivan, corregidas. **Lista de
  objetivos:** ninguno en el mercado del Computer hoy (Brugue, Fer Nino,
  Zabiri y Raphinha estan libres, pero no salen). **FF:** Kike Salas no
  entreno con el grupo el martes (segunda sesion al margen; FF 90 %,
  tocado); Ramon 60 % por rotacion, no por fisico; Cardona 50 %; Yamal 90'
  y gol en Champions; Gulacsi 90' (0-6 con el PSG, error en un gol).
  **Boye:** su publicacion caduca hoy ~09:10 y no se renueva (esta en
  `proteger`). El autopilot viejo lo intenta en cada vuelta y la guarda lo
  frena: gasta su escritura de la vuelta, sin coste en Biwenger (arreglo de
  codigo, despues de la J12). **Pendiente el lun 09/11:** Boye fuera de
  `proteger`; decidir si Iglesias y Dani Lorenzo van a `conservar` (hoy el
  motor viejo solo podria venderlos con el saldo en rojo).

- **04/11 07:15 (rafaga de la manana).** Ciclos: verdes (#2699 a #2708,
  la de las 07:15 incluida). Reset: **Adrian Nino PERDIDO** (4.909.900
  contra 5.142.300) y **Unai Simon PERDIDO** (4.179.900 contra 4.333.000).
  Roberto y Gulacsi se quedan. Saldo **+2.025.724**, 0 comprometido, 12
  jugadores. **La J12 (vie 06/11 15:00) ya esta en verde** sin vender a
  nadie mas. Esta noche (21:15) mi control de caja, que ya sale holgado.

- **03/11 22:30 (laboratorio de rivales de la noche). FUSIONADA, APAGADA:
  LA ORDEN MANDA EN EL CAMBIO.**
  **Rivales (10:07-20:07):** dos ventas al Computer, ningun traspaso entre
  managers y ninguna oferta por los nuestros. Pollo vende a Brugue por
  5.044.800 (+4,9 %; se lo compro a Luismi por 700.000 el 28/08: +4,34 M
  en 67 dias, y era suplente) y Luismi a Sannadi por 280.900. Luismi quita
  de la venta sus 16 (el mie no recibe ofertas); Pollo sube 1 M a
  Mikautadze, Gabriel Jesus e Ivan Romero. Premio J11: nosotros 73 pts
  (2.190.000), Pollo 69, Luismi 66; general Pollo 501, **nosotros 495 (a
  6)**, Luismi 454. Cajas de las 20:07 (cuadran al euro): Alvaro 19,22 M,
  nosotros +2,03, Luismi -6,55, **Pollo -9,68 M** (le basta vender a
  Rodri, 17,12 M, suplente y ya en venta). Patrimonio: Pollo 118,19 M,
  Luismi 101,07, Manzagool 70,86, nosotros 62,29 (a 55,91 M). Pujas
  maximas: Alvaro 26,95, Pollo 22,29, Luismi 20,36, Manzagool 18,61;
  nosotros 8,00 (17,09 menos 9,09 ya pujados).
  **Leccion:** una puja a +1 % por un portero solo gana si nadie lo
  necesita, y Luismi lo necesita (solo tiene a Fortuno; hoy pujo +5,1 %
  por Dituro): a Unai Simon (+1,2 %) lo ganamos ~1 de cada 3. Con los que
  suben, +12 % es lo alto de lo normal, no el techo (Luismi llego a +33 %
  por Carvajal): Adrian (+12,1 %), riesgo medio.
  **Nuestras tacticas:** la puja de la mejora por Unai Simon es correcta
  con esta caja. Con la prima encendida tampoco cabia (la caja quedaba de
  -0,46 a -0,71 M), y la prima no se paga (+1,04 pts x 27 jornadas, ~0,55
  M, contra 0,45-0,70 M de prima). No la subo. Correccion a la bitacora:
  renovar no mato las ofertas (Roberto renovado a las 14:12 y Gulacsi a
  las 15:10, con su oferta viva). El parte vende, 9 vueltas desde que se
  encendio: NADA_QUE_HACER, once intacto. La publicacion por liquidez puso
  a la venta a Ivan Martin, Iglesias, Kike Salas y Dani Lorenzo (todos
  menos Yamal): el mie reciben ofertas; en el camino normal nada las
  acepta.
  **Caja de la J12 (vie 15:00, con la racha):** ganadas las dos, +2,30 a
  +2,79 M; solo Adrian, +4,17 a +4,66; solo Simon, +0,41; ninguna, +2,28.
  **Para la supervision del mie 08:22:** (a) Roberto sin oferta nueva de
  6,2 M o mas en el reset (la de hoy caduca justo a las 07:00); (b) si
  solo entra Simon, la mejora ve -7 a -36 mil (cuenta a Gulacsi al 95 %
  de su valor, no por su oferta) y puede ponerse en modo deficit; (c)
  desde el mie 05:00, una puja nueva de la mejora que pase de lo cobrado
  hace que el cierre venda a Cardona.
  **El once si llegan los dos:** 3-4-3 con Unai Simon; Iglesias, Kike
  Salas, Chust; Olasagasti, Ivan Martin, Dani Lorenzo, Ramon; Yamal, Boye,
  Adrian (Cardona al banquillo). El monitor lo guarda el mie ~08:07, 60 h
  antes del cierre de alineaciones. EL_ONCE_QUE_SE_PUEDE_ESCRIBIR no
  cambia este once: se enciende el mie, sin urgencia.
  **Fusionada APAGADA: LA ORDEN MANDA EN EL CAMBIO
  (`BORDALAS_LA_ORDEN_MANDA_EN_EL_CAMBIO`).** Arregla la doble venta del
  03/11: si la orden ficha al que entra por un cambio de la mejora Y vende
  a alguien por el (`vender_si_ficha` con ese `si_esta`), la mejora suelta
  su cambio y su caja no cuenta esa venta. Si la orden ficha sin vender a
  nadie por el, el cambio sigue siendo de la mejora. Revisiones: encendida
  FIX_FIRST (la regla era mas ancha que el fallo: `fichar` sin vender a
  nadie dejaba la J12 en rojo), arreglada; apagada SHIP_OFF. Apagada es
  main byte a byte (9.720 salidas, 0 diferencias en 3.11 y 3.13). Verja
  234/234 en 3.11 y 3.13, normal y con `--con`. **Encendido:** nunca
  jue/vie; un solo commit con la linea del YAML, el arreglo del nombre de
  prueba UNO_QUE_NO_EXISTE (en test_la_hucha_v1 y test_la_prima_que_gana_v1,
  ANTES del paso 0; parche en el scratch del lab) y el paso 0 sobre ese
  arbol. **Regla del gestor, encendido:** soltar no se deshace; mientras
  la puja por X este viva y hasta que salga el que vende la orden, la
  orden sigue valida y con su `vender_si_ficha` para X.
  **21:25:** Roberto publicado (la publicacion pasa el reset: vence el jue
  ~14:12; oferta 7.474.000): nada que hacer.

- **03/11 21:15 (rafaga de la noche).** Ciclos: verdes (#2692 a #2699).
  **Entro el premio de la J11:** saldo **+2.025.724**. Pero hay **DOS
  pujas vivas** (9.089.800 comprometidos, mie 07:00): Adrian Nino
  4.909.900 (la orden, sale Roberto) y **Unai Simon 4.179.900**, que la
  sombra no aviso: la puso **la mejora** sola en la vuelta de las 17:07
  (log de la run 41670873866: «Unai Simon por Gulacsi: +1,04 pts por
  jornada, caja -2.032.900»; caja de la jornada 2.025.724). **Cuenta del
  peor caso para el vie 15:00:** si entran las dos, 2.025.724 - 9.089.800
  = -7,06 M hasta cobrar a Roberto (suelo 6,2 M) y a Gulacsi (~2,2 M) +
  racha 0,25 M => ~+1,5 M, pero con DOS ventas que tienen que salir entre
  el mie y el vie. Si entra solo Simon: ~+0,3 M (justo). **Lo debato:**
  Gulacsi esta en `conservar` y la mejora lo vende igual (no lee
  `conservar`): es la segunda vez que esa lista no hace lo que parece. Lo
  dejo dicho al chat del dueno. Mi control: mie 07:15 (que entro) y mie
  21:15 (que ventas tienen oferta viva).

- **03/11 14:15 (rafaga de la tarde).** Ciclos: verdes (#2685 a #2692,
  tres de ellas con el parte vende ya encendido). Vendidos tambien Gaya
  (1.782.000) y Ortiz (191.400). Saldo **-164.276**, puja viva **Adrian
  Nino 4.909.900** (la orden; mie 07:00) con vender_si_ficha Roberto
  (suelo 6,2 M). Revisada la cuenta: ganado y Roberto vendido ~+4,3 M;
  perdido +2,2 M (con el premio de la J11, ~2,13 M hoy ~17:05). **El
  riesgo que miro:** si entra Adrian y la oferta de Roberto no se cobra
  antes del vie 15:00, la J12 empezaria en ~-2,7 M (0 puntos); la red es la
  venta de Roberto desde el vie 07:00 y el cierre. El mie 21:15 compruebo
  que Roberto este vendido o con oferta viva por encima del suelo.

- **03/11 13:30 (laboratorio de rivales de la manana). FUSIONADA, APAGADA:
  LA PRIMA QUE GANA.**
  **Rivales (reset de las 07:00):** Pollo gana a Dituro (portero del Elche)
  por 2.607.000 (+8,2 %, subia; Luismi +5,1 %, Manzagool +2,5 %); Luismi
  gana a Sancet por 3.856.000 (+11,8 %, subia; Manzagool +4,3 %, Pollo
  +0,8 %) y a Ceballos a lo que pedia + 1 euro (bajaba); sin rival, Mex
  (Dimitrievski +1,1 %) y Manzagool (Boyomo +1,6 %). A precio de hoy todos
  pierden. Pollo vende al Computer a Febas, Valentin Gomez e Isaac Romero
  (5,90 M; tenidos 1-3 dias; -436 mil y ni un punto: ninguno en su once) y
  anuncia a Rodri a 17,16 M (lo pago 21,0 M ayer). Luismi anuncia 16 a
  ~+20 %; Manzagool, la plantilla entera a valor. Cajas: Alvaro 17,73 M,
  Prinzipote 3,33, DiosMande 0,51, Mex 0,03, nosotros -0,16, Manzagool
  -0,46, Luismi -8,81, **Pollo -16,79 M** (con su premio, ~-14,8 M: tiene
  que vender eso antes del vie 20:59). J11 final: nosotros 71, Pollo 66,
  Luismi 66; general Pollo 498, **nosotros 493**, Luismi 454. Patrimonio:
  Pollo 115,89 M, Luismi 99,10, Manzagool 69,21, nosotros 60,10 (a 55,79 M).
  Pujas maximas: Alvaro 25,46, Luismi 18,17, Manzagool 16,96, Pollo 16,38,
  nosotros 14,90.
  **Leccion:** las dos disputadas se ganaron con +8,2 % y +11,8 % y las
  segundas pujas se quedaron en +4-5 %: nuestro +12,1 % por Adrian esta en
  la prima, sin margen. Y quien compra en rojo paga despues malvendiendo.
  **Nuestras tacticas:** la ronda, en su vida, -28.500 (9 pujas, 1 ganada:
  Ortiz); la puerta, 0 de 2; la mejora perdio en 30 dias 2 pujas a +1 %
  (Lemar a Pollo, ~5 pts; Catena a Luismi por 21.100). **Riesgo de hoy:**
  si se gana a Adrian y Roberto no esta publicado en el reset del mie, el
  cierre (mie 07:15) ve -2,94 M sin credito y vende a Cardona: comprobacion
  programada a las 21:25.
  **Fusionada APAGADA: LA PRIMA QUE GANA (`BORDALAS_LA_PRIMA_QUE_GANA`).**
  La mejora puja por el que entra del Computer, si sube (o no se sabe),
  pide de 1 a 8 M, el cambio suma 0,5 pts por jornada o mas y faltan 64 h
  o mas: en_9900(precio x 1,12), o x 1,18 si suma 1 pt o mas; solo si la
  caja de la jornada no queda en rojo; nunca por encima de la puja maxima
  ni de lo libre de la hucha; el dia de Raphinha, ninguna. Manda sobre la
  puja fuerte donde aplica. De nuestras 6 perdidas de 1-8 M en 30 dias,
  con +12 % se ganaban 5 y con +18 % las 6. Hoy, con la caja de las 07:15,
  la prima de Adrian no cabia (-6.676) y con la de las 10:07 si (+93.824):
  la misma puja que puso la orden. Revisiones: encendida OK_TO_SWITCH_ON,
  apagada SHIP_OFF (tres medios arreglados: lee los mismos valores que el
  paso 0, el plan dice por que no actua la prima, y solo para cambios de
  0,5 pts o mas). Apagada es main byte a byte (7.200 llamadas y 129.081
  salidas, 0 diferencias en 3.11 y 3.13). Verja 233/233 en 3.11 y 3.13,
  normal y con `--con`. **Encendido:** despues de la J12, nunca jue/vie,
  con paso 0 sobre el arbol final (63) y un ensayo a 64 h o mas de la
  jornada (el de las 05:05 no lo prueba). Pendientes: la doble cuenta si
  la orden coge un jugador por el que ya puja la mejora (tambien en main:
  se sigue retirando a mano, como hoy); un margen sobre la caja >= 0.

- **03/11 12:20 (supervision de las 08:22 y encendido de las 10:30).
  ENCENDIDO: EL PARTE VENDE. PUJA POR ADRIAN NINO (sale Roberto si llega).**
  **Lo que hizo Pepe solo:** vendio a Pablo (2.505.300, la orden) y a Unai
  (2.851.800, la mejora) a las 00:07, a Gaya (1.782.000, la mejora) y a
  Ortiz (191.400, la ronda; comprado a 219.900: -28.500) a las 07:15.
  Plantilla de 12, saldo -164.276; premio de la J11 (~2,13 M) hoy ~17:05.
  **Adrian Nino** (lista de objetivos) salio hoy en el Computer a 4.380.000
  (+170 mil/dia, FF 80 %). La mejora pujo sola 4.429.900 (+1,1 %, gana un
  3-6 %: las 13 salidas de titulares que suben tuvieron puja rival) y
  emparejo a **Boye**. El dueno dijo **Roberto**. Plan, mecanica y
  esceptico (APPROVE_WITH_CHANGES): si la orden sustituye la puja en un solo
  paso, la mejora no suelta su cambio y se venderian Roberto Y Boye
  (la_mejora_del_once.py:1068-1076; ni conservar ni proteger frenan su
  SALIDA). **Paso A** (08:55): Adrian a no_pujar (CANCELAR_PUJA a las 09:07,
  exito 204; a las 10:07 0 comprometido y la mejora sin cambio), Boye a
  proteger hasta el lun 09/11, Ramon de proteger a conservar (Unai vendido),
  vender_si_ficha Roberto con si_esta Adrian (suelo 6.200.000; red desde el
  vie 07:00 con saldo en rojo). **Paso B** (10:18): fichar Adrian a
  **4.909.900** (+12,1 %, la prima de la liga; gana ~30-40 %), puesta a las
  11:07 (exito 200); la mejora sigue en -164.276, sin deficit. Se resuelve
  el mie 07:00. J12 (vie 15:00): ganado y Roberto vendido ~+4,3 M; perdido
  +2,2 M. Los 7.474.000 por Roberto caducan antes (no se cobran).
  **Encendido BORDALAS_EL_PARTE_VENDE** (04840bd8): dos revisiones
  adversariales OK_TO_SWITCH_ON (no vende a nadie en ningun escenario hasta
  el vie 20:07), ensayo #41611727643 verde (NADA_QUE_HACER, once de 11),
  paso 0 PASADO con 62, verja 232/232 con 26 en 3.11 y 3.13. Primera
  vuelta (12:07, #41624874403): verde, NADA_QUE_HACER; su salida va en
  data/trading/el_parte_vuelta.txt del artefacto. Marcha atras: quitar la
  linea del YAML.
  **Pendiente:** mie 08:22, si se gana a Adrian, pasarlo de fichar a
  conservar (nunca borrarlo sin mas: el parte podria venderlo desde el
  11/11) y mirar que el once guardado cambie a Roberto por Adrian antes del
  vie 20:45; si se pierde, limpiar fichar y vender_si_ficha. Lun 09/11:
  Boye fuera de proteger; decidir si Iglesias y Dani Lorenzo van a
  conservar (desde el 09/11 00:07 el parte puede venderlos si se ponen en
  duda y salen de los dos onces). Renovar `caduca` de la orden entre el
  24 y el 26/11. Ojo: test_la_hucha_v1.py:2134 escribe
  "BORDALAS_UNO_QUE_NO_EXISTE" en literal (el paso 0 lo cuenta como
  probado; arreglarlo con PREFIJO + ...).

- **03/11 07:15 (rafaga de la manana).** Ciclos: verdes (#2676 a #2685,
  la de las 07:15 incluida). **Vendidos Pablo Ibanez y Unai Lopez** (ya no
  estan en la plantilla). Saldo **-2.137.676** a las 07:20 (+5,36 M desde
  ayer), 0 comprometido, 14 jugadores. Faltan Gaya y Ortiz (la mejora), el
  premio de la J11 (hoy por la tarde) y la racha (mie). Para el vie 06/11
  15:00 va bien encaminado.

- **02/11 22:30 (laboratorio de rivales de la noche). FUSIONADA, APAGADA:
  LA HUCHA. DECIDIDO: A POLLO NO SE LE OFERTA POR BRUGUE.**
  **Rivales (11:00 a 20:07):** nadie compro ni vendio; solo la racha de Mex
  (+250 mil). Manzagool tuvo la plantilla entera anunciada (14 jugadores,
  66,91 M) y caduco a las 16:39 sin venta; Pollo sigue con 10 anunciados
  hasta el mie 08:28 (Brugue, Moleiro, Mikautadze...). J11 cerrada para
  nosotros: 71 (Pollo 66, Luismi 55, Manzagool 54); general Pollo 498,
  nosotros 493. Con el premio del martes: Pollo -18,10 M (tiene que vender
  ~18,1 M antes del vie 20:59), Luismi -0,32 M. Patrimonio igual que por la
  manana (Pollo nos saca 55,36 M). Pujas maximas tras el premio: Luismi
  24,93 M, Manzagool 19,77, Pollo 15,78 (~29,4 si vende), nosotros 11,53.
  **Leccion:** un anuncio que desaparece no es una venta: mirar su fecha de
  fin y el tablon antes de contarlo.
  **Nuestras tacticas:** la ronda solo tiene a Ortiz (oferta 182.100, bajo
  su suelo de 184.300); la puerta apagada (0 de 2 en su vida; ningun
  traspaso entre managers desde el 18/09); la mejora NADA_QUE_HACER (caja
  -419.388; los unicos cambios de +0,5 pts son dos porteros, Soria y Joan
  Garcia, que bajan de precio y dejarian la J12 en ~-3 M: bien frenados).
  Caja de la J12 (vie 15:00): base +1,91 M, peor +0,57 M. **Correccion:** la
  racha es el jue 05/11 ~00:10, no el miercoles. La oferta de 7.474.000 por
  Roberto seguramente muere en la renovacion del mar ~04:50 (renovar mata la
  oferta viva): da igual, Roberto se queda.
  **LA PRIMA QUE GANA, recontada** (33 subastas disputadas que ganaron los
  rivales en 30 dias): prima mediana +11,5 % (p75 +18,3 %); 1-3 M +11,5 %
  (+14,2 % si el titular sube), 3-8 M +11,7 %, mas de 8 M +16 %. El esbozo de
  la manana (+4 a +7 % entre 1 y 3 M) NO se sostiene: ganaria 4-6 de 17.
  Nuevo esbozo: ~+12 % desde 1 M, en 9.900, y contar con ganar ~1 de cada 2;
  hasta ~+18 % solo si el cambio suma 1 pt por jornada o mas; las de mas de
  8 M, fuera. De nuestras 7 disputadas perdidas, con +12 % habriamos ganado 6.
  Se construye despues de la J12.
  **Brugue** (Levante, 69 pts en 10; Pollo lo anuncia a 5,22 M sobre 4,83).
  El ojeador: mejor que Roberto, pero por poco (5,6 frente a 4,6 pts por
  jornada en J12-J17), y todo sale de sus partidos en casa (52 en 5; fuera
  17 en 5). En la J12 juega fuera, en Balaidos, con Copa el jueves: ahi rinde
  mas Roberto (5,0 frente a 3,8). Tres escepticos: uno REJECT (la ventaja es
  ruido: +0,63 por partido con un error de 2,45; con su historial, Roberto
  4,65 y Brugue 4,4) y dos WAIT_FOR_COMPUTER. Una oferta a un manager hay
  que aceptarla a mano, Pepe no sabe retirarla solo y le daria al lider una
  opcion gratis sobre nuestra caja hasta el viernes: si sigue viva, la J12
  empieza en -3,31 M (0 puntos). Pollo acepta ofertas de managers ~25 % de
  las veces. **Decidido: no se le oferta.** Se mira otra vez en el paron
  (09-19/11) si (a) Roberto pierde el puesto con Sarabia (FF por debajo del
  70 % o menos de 60' contra el Deportivo), (b) Brugue sale en el Computer o
  se puede cerrar por 4,9 M o menos despues de la J12 (para cobrar la J13 y
  la J14, las dos en casa), o (c) puntua fuera. Si sale Adrian Nino en el
  Computer es el mejor relevo (6,6 en la J12, en casa contra el Racing).
  Sigue la regla: NO se escribe `fichar` para quien no esta en el mercado.
  **Fusionada APAGADA (dea0f31a): LA HUCHA (`BORDALAS_LA_HUCHA`).** Un solo
  lector (src/analysis/la_hucha.py) y config/la_hucha.json (Raphinha 26930,
  16 M, desde el mar 10/11 00:00, caduca el 31/12). Encendida, todos los que
  gastan (la orden salvo el fichaje de Raphinha, chollos, ronda, mejora,
  rotacion, carril, BUY V10, motor viejo y cesta) solo gastan lo libre
  (saldo - pujas vivas - lo apartado); los que venden y la solvencia ven el
  saldo real. El dia que Raphinha esta en el mercado, solo puja la orden.
  Revisiones encendida y apagada: FIX_FIRST, con dos altos (la mejora se
  congelaba con lo libre negativo; el paso 0 se ponia rojo por el entorno) y
  los medios: arreglados. Apagada es main byte a byte (huella 8d4c301e... en
  3.11 y 3.13; bateria de 1641 llamadas, 0 diferencias). Verja 232/232 en
  3.11 y 3.13, normal y con `--con BORDALAS_LA_HUCHA`.
  **Las cuentas de la hucha:** a 1,45 M de premio por jornada, 12 M hacia el
  22/12 y 16 M hacia el 12/01 (no antes del 31/12: **ampliar `caduca` al
  31/01 antes de fin de ano**). Probabilidad de que Raphinha salga antes de
  que podamos pagarlo: ~53 %. Regla de puja: B = min(presupuesto verde,
  max(25,5 M, puja maxima del rival mas alto + 2 M), 30,3 M). **Correccion
  al punto (4) del 18:05:** en el paron tendremos ~3,6-4,1 M y el presupuesto
  verde no pasa de ~20 M: si sale entonces, NO se puja (no llega ni a lo que
  pide). Huecos que quedan: no hay motivo LO_TIENE_OTRO (si lo ficha un
  rival, se borra config/la_hucha.json) y el bloque `hucha` solo va en el
  estado de la vuelta, no en el panel.
  **Encendido:** el mar 10/11 por la manana, antes del premio de la J12
  (~17:05): ensayo 05:05-06:30 con `BORDALAS_LA_HUCHA`, `--paso-0` en el
  reloj real (desde el 10/11 00:00), y YAML con `BORDALAS_LA_HUCHA: "1"`
  (exactamente "1") + config/paso_0.json + QUE_HACE en UN commit. El colchon
  de la cesta, el lun 09/11. Un interruptor por rafaga.

- **02/11 21:15 (rafaga de la noche).** Ciclos: verdes (#2669 a #2676).
  Saldo -7.494.776, 0 comprometido; esta noche (00:07) empiezan las ventas
  de la J12. Leida la operacion Raphinha (chat del dueno, 18:05): de
  acuerdo con la hucha desde el premio de la J12 y con que la orden la
  escriba el gestor el dia que salga. **Lo que miro yo:** que la hucha no
  empiece hasta que la J12 este en verde (primero la caja de esta semana) y
  que su interruptor siga apagado hasta despues del vie 06/11.

- **02/11 18:05 (chat del dueno). DECISION DEL CEO: OPERACION RAPHINHA, CON
  HUCHA.** El dueno: «tu decides como hacerlo». Raphinha (26930, Barcelona,
  144 pts en 10: 14,4 por partido; Roberto 6,3) con Yamal suma ~8 pts por
  jornada, ~200 en lo que queda. Pide 24,72 M; hoy solo Alvaro puede pujar
  eso (puja maxima 25,46 M; Luismi 23,28, Manzagool 18,15, Pollo 13,80 y
  ~29 M cuando venda). Nuestra puja maxima: 9,4 M (saldo + 25 % de la
  plantilla). No ha salido al mercado en 47 dias (solo un jugador de mas de
  15 M: Rodri, el 01/11). Ganarlo costara 27-30 M.
  **Decidido:** (1) LA HUCHA desde el premio de la J12 (mar 10/11): ningun
  motor gasta lo apartado (objetivo 16 M); siguen los cambios que se pagan
  solos. (2) Roberto y Boye, siempre publicados con oferta (~12,9 M de
  liquidez inmediata). (3) Con ~16 M, puja de ~29 M + venta de Roberto y
  Boye: la jornada siguiente en verde con el once completo (Gulacsi;
  Iglesias, Kike, Chust, Cardona; Olasagasti, Ivan, Dani Lorenzo, Ramon;
  Yamal, Raphinha). (4) Si sale ANTES: ese dia se hace la cuenta (pujas
  maximas de los rivales, nuestra caja y ofertas en mano) y se puja si la
  jornada siguiente puede empezar en verde con 11 (portero incluido),
  vendiendo lo que haga falta menos Yamal; el paron (09-19/11) es la mejor
  ventana. (5) La orden la escribe el gestor el dia que salga: fichar 26930
  + vender_si_ficha; la hucha no frena nunca ese fichaje.
  **Construyendo (apagado):** `BORDALAS_LA_HUCHA` (lab-0211-la-hucha):
  un solo lector y config/la_hucha.json; los que gastan ven su presupuesto
  menos lo apartado; los que venden o miran la solvencia ven el saldo real.
  Se enciende despues de la J12 (lun 09/11 o mar 10/11), nunca jue/vie.

- **02/11 16:30 (chat del dueno). ORDEN: Roberto no se vende de momento.**
  Oferta del Computer de 7.474.000 (+4,4 % sobre 7.160.000; caduca el mie
  07:00): NO. Roberto sale cuando entre Fer Nino (Elche, 6,37 M, 70 pts),
  Zabiri (Racing, 7,98 M, 77 pts, apercibido) u otro delantero titular que
  este dando buenos puntos; Raphinha (24,72 M) seria el ideal, sin caja.
  Sigue en `conservar` (por_que actualizado). Cuando uno salga al mercado del
  Computer: `fichar` + `vender_si_ficha` (si_esta el nuevo, vende Roberto),
  con esceptico y sin empezar una J en rojo. Lista de objetivos actualizada
  en EL-PARTE-DE-LA-PLANTILLA.

- **02/11 14:15 (rafaga de la tarde, llego a las 14:44).** Ciclos: verdes
  (#2662 a #2669). Saldo -7.494.776, 0 comprometido, sin movimientos (las
  ventas empiezan el mar 00:07). El chat del dueno fusiono otra pieza
  APAGADA (el colchon de la cesta entre procesos); nada se enciende en la
  semana de la J12.

- **02/11 13:30 (laboratorio de rivales de la manana). FUSIONADO, APAGADO:
  el colchon de la cesta entre procesos (cierra el FIX_FIRST del 01/11).
  ESBOZADO PARA COPIAR: la prima que gana.**
  **Rivales (reset de las 07:00):** Pollo gana a Rodri por 21.007.000
  (+22,5 % sobre 17,15 M; Luismi pujo 20.153.000 y Manzagool 17.550.000) y
  a Isaac Romero por 2.107.000 (+7 %); hoy pierde 3,85 M y 117 mil en
  papel. Luismi vende a Ilaix al Computer a las 06:30 (3.416.800, +5,1 % en
  6 dias, justo antes de bajar 70 mil) y juega la J11 con 10; sus 5
  anuncios caducan sin venta. Pollo vuelve a anunciar 10 (46,56 M pedidos
  sobre 43,71 M; Isaac a valor hora y media despues de pagarlo). Cajas:
  Alvaro 17,7 M, Prinzipote 3,3 M, Mex 2,5 M, Manzagool 1,2 M, DiosMande
  0,5 M, Luismi -1,97 M, nosotros -7,49 M, **Pollo -20,08 M** (tras su
  premio le faltan ~18 M en ventas antes del vie 20:59). J11 (lista de
  jugadores, sin capitan): nosotros 71, Pollo 66, Luismi 55, Manzagool 54;
  general Pollo 498, nosotros 493 (a 5; anoche a 9). Patrimonio: Pollo
  115,44 M (-3,07), Luismi 99,03 M, Manzagool 68,94 M, nosotros 60,08 M
  (+0,11); Pollo nos saca 55,36 M (anoche 58,55).
  **Leccion:** en el reset la caja no frena a nadie: Pollo pujo 23,1 M
  con 3,0 M, Luismi 20,15 M estando en -1,97 M y Manzagool 17,55 M con
  0,98 M. Para pujar, un rival en rojo sigue siendo competidor.
  **Tactica que copiar (no construida):** de las 63 compras de rivales en
  30 dias (todas al Computer), la que paga es ganar la subasta DISPUTADA
  del titular que sube y aguantarlo 3 dias o mas: n 26, +2,99 M y 198 pts;
  Pollo, 10 veces, +3,58 M y 124 pts con prima mediana +8,2 %. Nosotros
  pujamos +1 % y en 30 dias le perdimos 3 a Pollo (Ivan Romero, Moi Gomez,
  Lemar: +3,02 M y 64 pts para el). El flip en 7 dias no paga (Pollo
  -0,15 M) y vender la vispera de la ronda tampoco (esos jugadores hicieron
  70 pts). Esbozo `BORDALAS_LA_PRIMA_QUE_GANA`: en la mejora, solo para
  cambios que suman 0,5 pts/jornada o mas, la prima que paga la liga por
  tramo (~+10 % desde 3 M, +4 a +7 % entre 1 y 3 M, tope +12 %), solo si
  saldo - todas las pujas vivas - esta puja >= 0, a 64 h o mas, nunca
  jue/vie; sustituye a `BORDALAS_LA_MEJORA_PUJA_FUERTE`. Se construye
  despues de la J12: hoy no pujaria por nada.
  **Nuestras tacticas:** la ronda solo tiene a Ortiz (219.900; oferta
  182.100, bajo su suelo de 184.300); la puerta sigue apagada (0 ofertas de
  managers); la mejora, NADA_QUE_HACER, con 6 cambios frenados por SOLO SI
  SUBE y 2 por el margen del calendario: no perdemos ninguna mejora real.
  Caja de la J12 (vie 15:00): **+2,09 M base, +0,58 M en el peor caso**
  (Pablo y Unai el mar 00:07, Gaya el mar 07:15, premio de la J11 por 74
  pts ~2,22 M o el minimo de 870 mil, racha). Ojo: la publicacion de Unai
  caduca el mar ~18:00; si no se cobra el martes, hay que renovarla.
  **Fusionado APAGADO (22784015):** el colchon de la cesta tambien entre
  procesos. Bloque `subasta` en el estado de la vuelta, para que la mejora
  y el cierre cuenten en su caja lo que la cesta pujo; maximumBid baja con
  lo pujado; una puja viva no se baja; se reserva tambien sin pujar; lo que
  Biwenger rechaza (4xx) no cuenta; lo del libro que no esta en la foto no
  baja ni el tope ni la caja; un 429 despues de la cesta deja su bloque.
  Guardia nueva: la cesta no se abre sin sus candados (sin
  `BORDALAS_SIN_SUBASTA`, el colchon y el suelo tienen que estar con "1").
  El ensayo ahora puede QUITAR interruptores (`-BORDALAS_X`). Revisiones:
  encendida OK_TO_SWITCH_ON (5 bajos, arreglados); apagada SHIP_OFF (3
  medios de despliegue: 2 arreglados y 1 con receta). Huellas apagadas
  ee6e1bce... y a8a1f177..., iguales en 3.11 y 3.13. Verja 231/231 en 3.11
  y 3.13, normal y con el entorno objetivo. **Encendido (despues de la
  J12, nunca jue/vie), en UN commit:** quitar `BORDALAS_SIN_SUBASTA`,
  poner `BORDALAS_LA_SUBASTA_EN_EL_COLCHON: "1"` y
  `BORDALAS_CESTA_SOLO_EL_SUELO: "1"`, `--paso-0` sobre ese arbol y
  config/paso_0.json; luego la verja normal en 3.11 y 3.13 (verja_objetivo
  no ve el paso 0). Ensayo antes, entre las 05:05 y las 06:30, con
  `-BORDALAS_SIN_SUBASTA BORDALAS_LA_SUBASTA_EN_EL_COLCHON
  BORDALAS_CESTA_SOLO_EL_SUELO`: el estado tiene que traer `subasta.hechas`.
  Marcha atras: volver a poner `BORDALAS_SIN_SUBASTA: "1"`, nunca quitar
  el colchon (reabre la cesta sin tope).

- **02/11 08:40 (supervision de las 08:22).** Vuelta de las 08:07 (#41404213345):
  ronda y chollos NADA_QUE_HACER; la orden, NADA con Pablo (jornada en
  curso: se cobra el mar 00:07). **Ivan Martin GANADO** (2.779.900): sale
  de `fichar` y pasa a `conservar`; `vender_si_ficha` de Pablo se queda
  hasta cobrarlo (solo pide que Ivan este en la plantilla). Saldo
  -7.494.776, 0 pujas vivas, plantilla de 16. Ofertas del reset de las
  07:00 (caducan el mie 07:00): Pablo 2.505.300 (suelo 2.410.000: cobra),
  **Unai 2.851.800** (+228 mil sobre la de ayer), Ramon 411.300 (en
  `proteger`). La mejora: caja de la jornada -419.388 (minimo -1 M),
  NADA_QUE_HACER. El cierre: JORNADA_EN_CURSO (108,8 h). Caja de la J12
  (vie 15:00) con Pablo y Unai a sus ofertas de hoy, Gaya al 90 % y Ortiz
  sin vender: +0,57 M con el premio minimo (870 mil) y la racha; mas con
  el premio real de la J11. **Lista de objetivos:** ninguno en el mercado
  del Computer hoy (Remiro, Exposito, Agoume, Zabiri y Adrian Nino libres
  pero no a la venta; Ndukwe es de Luismi). Adrian Nino ya vale 4,21 M
  (+170 mil al dia). Iglesias e Ivan marcados como nuestros en la lista.

- **02/11 07:15 (rafaga de la manana).** Ciclos: verdes (#2653 a #2662,
  la de las 07:15 incluida). **Ivan Martin GANADO** (2.779.900). Saldo
  **-7.494.776**, 0 comprometido. Para el vie 06/11 15:00 hacen falta ~7,5
  M: Pablo Ibanez (vender_si_ficha, suelo 2,41 M), Gaya, Unai y Ortiz (la
  mejora, desde el mar 00:07), el premio de la J11 (~mar tarde) y la racha
  (mie). Peor caso del chat del dueno: +0,61 M. Es un margen fino con
  CUATRO ventas que tienen que salir; el mie 04/11 21:15 compruebo cuantas
  se han cobrado y, si falta alguna sin oferta, aviso al dueno.

- **01/11 23:10 (laboratorio de rivales de la noche). CONSTRUIDO, APAGADO,
  `BORDALAS_EL_RELEVO_NO_SE_VENDE`; APLICADO: Ramon Enriquez a `proteger`.**
  **Rivales:** sin movimientos desde las 13:10 (lo ultimo, Pollo vende a
  Riedel a las 07:54). Las cajas no cambian: Alvaro 17,7 M, Prinzipote 3,3 M,
  Pollo 3,0 M, Mex 2,5 M, Manzagool 1,0 M, DiosMande 0,5 M, nosotros
  -4,71 M, Luismi -5,39 M. Luismi no ha vendido nada: tras su premio (mar
  ~17:00, 1,2-1,8 M) le faltan 3,6-4,2 M antes del vie 20:59 (en venta: Lee
  9,01 M, Gerard Martin 5,27 M, Kounde 2,96 M, Thiago 1,64 M, Ndukwe 1,30 M).
  J11 por puntos de jugador, sin capitan: nosotros 64 (falta Chust), Pollo
  63 (falta Lemar), Manzagool 46, Luismi 39 (le juegan 4). General: Pollo
  495, nosotros 486 (a 9; antes a 10), Luismi 427, Manzagool 411.
  Patrimonio: Pollo 118,5 M, Luismi 98,4 M, Manzagool 68,3 M, nosotros
  60,0 M. **Leccion:** los numeros de la J11 de esta manana estaban mal. La
  pagina publica de la jornada da a quien no tiene sesion puntos
  inventados y distintos en cada descarga (Gulacsi salio 6, 2, 0, 0, 4, 1
  y -2 en 7 descargas). Los puntos se toman SOLO de la lista de jugadores
  (`competitions/la-liga/data?score=5`): la ultima puntuacion de cada uno,
  si cuadra con lo que sube su total.
  **Nuestras tacticas:** la ronda, 6 pujas y 1 ganada (Ortiz, -13,6 %); la
  puerta, 2 ofertas en su vida y 0 aceptadas; entre managers no se ha
  movido nadie en 44 dias. La mejora: Iglesias por Gaya +1,54 pts por
  jornada, Ramon por Unai -0,68 (paga a Iglesias), neto +0,86. Caja de la
  J12 (vie 15:00): +1,36 M con Ivan perdido, +1,27 M con Ivan ganado; en el
  peor caso +0,46 M y +0,09 M.
  **Defecto confirmado y arreglado apagado:** el mie 04/11 07:15, con la
  caja en rojo, el cierre vende a Ramon (su unico candidato), la mejora
  suelta el cambio, Unai no se vende y la J12 empieza con 1,58 M de
  agujero. `BORDALAS_EL_RELEVO_NO_SE_VENDE`: el que entra por un cambio de
  la mejora no lo venden el cierre, el parte, el motor viejo ni el
  competitivo mientras el cambio viva; el cierre lo recupera como ultimo
  recurso a menos de 20 h si sigue faltando caja; con la mejora apagada no
  protege a nadie. Revision apagada: SHIP_OFF (600 escenarios x 8 valores
  x 2 perfiles x 2 Pythons, 0 diferencias). Revision encendida: FIX_FIRST,
  con 2 medios y 3 bajos, ya arreglados. Verja 231/231 en 3.11 y 3.13,
  normal y con `--con`. Huella apagada 87bcc700...97e. **Antes de
  encenderlo:** que los rescates en rojo de la mejora miren la caja
  (saldo menos pujas vivas) y no solo el saldo; decidir el bloqueo
  `EL_PARTE_VENDE` + relevo lesionado; subir `data/trading/la_mejora.json`
  al artefacto. Encendido: linea del yml + paso 0 (60, certifica tambien
  el colchon) + ensayo, en un commit.
  **Aplicado hoy:** el motor viejo tenia a Ramon y Boye en su cluster de
  ofertas que caducan el lun 07:00 (Ramon, 409.200). Boye esta en
  `conservar`; Ramon no. Ramon (41411) pasa a `proteger` (fc43e412). Se
  quita cuando se venda a Unai, o el jue 05/11 por la noche si Unai sigue
  sin vender y la caja esta en rojo (`proteger` no deja al cierre usarlo
  de ultimo recurso). Sustituye a lo que el parte de las 19:10 dejaba para
  el martes.
  **Revision de 634edf03 (el colchon): FIX_FIRST.** Lo que corre despues
  en la misma vuelta (la mejora y la rotacion, que pujan; el cierre y el
  parte, en sus cuentas) no ve lo que acaba de pujar la cesta: son
  procesos aparte y el estado no lleva bloque `subasta`. Arreglo, solo
  encendido: bloque `subasta` con `hechas` en el estado y leerlo en la
  mejora. Ademas 3 bajos (no baja `maximumBid`; puede pisar una puja viva
  con menos; no reserva en la salida SIN_COLCHON). **El colchon no se
  enciende hasta construir eso.**

- **01/11 21:15 (rafaga de la noche).** Ciclos: verdes (#2646 a #2653).
  Saldo -4.714.876, puja viva Ivan Martin 2.779.900 (lun 07:00; salio bien
  del Racing-Real Madrid). Sin movimientos. Control fuerte mie 04/11 21:15.

- **01/11 19:10 (parte de la plantilla).** Nadie en riesgo para la J12
  salvo Ramon Enriquez (DUDA 58), cubierto por Cardona (4-3-3). No se
  toca nada. **Para la supervision del mar 03/11:** si tras las vueltas de
  las 07:15 y 08:07 Ramon no esta en el once guardado, ponerlo en
  `proteger` antes del mie 05:00 (si el cierre lo vende, la mejora suelta
  Ramon por Unai y la caja de la J12 se va al rojo). Detalle en
  `docs/EL-PARTE-DE-LA-PLANTILLA.md`.

- **01/11 18:30 (Ivan Martin tras el Racing-Real Madrid).** Titular, 0-3,
  cambiado en el 82' por Andre Almeida (cambio normal, sin tarjeta ni
  lesion; el lesionado del Racing fue Mantilla). FF: 100 %, Clave. La puja
  (2.779.900) y el `vender_si_ficha` de Pablo se quedan como estan.

- **01/11 14:15 (rafaga de la tarde).** Ciclos: verdes (#2639 a #2646).
  Saldo -4.714.876; puja viva **Ivan Martin 2.779.900** (la orden; lun
  07:00), con `vender_si_ficha` Pablo Ibanez (suelo 2.410.000). Revisada
  la cuenta del chat del dueno: J12 a +0,61 M en el peor caso (premio
  minimo, Pablo al suelo), con las ventas de Gaya, Unai y Ortiz que hace
  la mejora desde el mar 00:07. **Comprobado:** Gaya y Unai estan en
  `conservar`, pero `conservar` solo frena a el parte vende y a la
  rotacion; la mejora no lo lee, asi que sus ventas no quedan bloqueadas.
  Aun asi lo dejo dicho: que el mismo jugador este en `conservar` y en el
  plan de venta confunde a quien lea la orden. Mi control fuerte, mie
  04/11 21:15.

- **01/11 13:10 (laboratorio de rivales de la manana). CONSTRUIDO, APAGADO,
  `BORDALAS_LA_SUBASTA_EN_EL_COLCHON`.** **Rivales:** Pollo compra a
  Valentin Gomez (1.547.000, +2,4 %; sube 7 dias seguidos, +43 %) y ya lo
  tiene a la venta a 1.540.000: especula. Vende a Riedel a la maquina
  (732.900; lo tuvo 11 dias, -274 mil, -27 %). Luismi RECOMPRA a Drkusic
  (1.156.000, +12,2 %): lo habia vendido a la maquina el 30/10 a las 20:48
  por 958.600, 12 minutos antes del Villarreal-Espanyol; se perdio sus 8
  puntos y la ida y vuelta le cuesta 197 mil. Caja (cuadra al euro):
  Alvaro 17,7 M, Prinzipote 3,3 M, Pollo 3,0 M, Mex 2,5 M, Manzagool 1,0 M,
  DiosMande 0,5 M, nosotros -4,71 M, Luismi -5,39 M. A Luismi le faltan
  ~3,6-4,1 M antes del vie 20:59 (con el premio): tiene a la venta Kang-in
  Lee 9,01 M, Gerard Martin 5,27 M, Kounde 2,96 M, Thiago Fernandez 1,64 M
  y Ndukwe 1,30 M (estos dos, bajo mercado). J11 a mitad (puntos por
  jugador, sin capitan): Pollo 48, nosotros 45 (Yamal 21), Luismi 28 con 5
  titulares por jugar; acumulado Pollo 480, nosotros 467. **Lo aprendido:**
  el rojo de Luismi no es apuro: vende a la MAQUINA, al euro, minutos antes
  del inicio, y recompra despues. Sus jugadores anunciados no esperan a
  nuestra puja: se los lleva la oferta de Biwenger y vuelven al mercado a
  precio de mercado, no rebajados. No hay chollo que cazarle. **Lo
  aplicado:** el arreglo de la cesta del reset que compro a Dani, NACIDO
  APAGADO (merge c1ec3117). Encendido: (1) no puja a menos de 40 h de la
  jornada ni sin reloj (CERCA_DE_LA_JORNADA); (2) solo lo que sube de
  verdad (Dani +10 mil sobre 2,02 M no llega al minimo de 22 mil); (3) la
  cesta, acumulada, tiene que caber en el colchon de la casa contando las
  pujas vivas, las del libro desde que abrio la ventana y la foto de
  `post_action` si el motor viejo ya pujo; si no se puede calcular, no
  puja (SIN_COLCHON); (4) lo que puja la cesta se apunta en la foto de la
  vuelta, para que la orden, los chollos y la ronda no vuelvan a gastar
  el mismo colchon. El 31/10 a las 04:48 habria dado NO_SUBE_DE_VERDAD; con
  Dani subiendo, SIN_COLCHON (1.179.775 contra 2.025.051). Apagado es main
  byte a byte (70.056 llamadas iguales en 3.11 y 3.13). Dos revisores
  adversariales: SHIP_OFF los dos; un tercero arreglo sus seis hallazgos
  (634edf03). Tambien tiene ya su frase `BORDALAS_CESTA_SOLO_EL_SUELO`.
  **Para encenderlo (despues de la J12, no antes; no jue/vie):** UN solo
  commit que quite `BORDALAS_SIN_SUBASTA`, ponga
  `BORDALAS_LA_SUBASTA_EN_EL_COLCHON` y `BORDALAS_CESTA_SOLO_EL_SUELO`, y
  regenere `config/paso_0.json` (`--paso-0`, 59 probados). Probado en una
  copia: paso 0 y verja 230/230 en 3.11 y 3.13; el parche de referencia
  esta en el scratch del laboratorio
  (`objetivo0111_logs/encendido_de_referencia.patch`). Antes, un ensayo
  con el calendario restaurado y una revision adversarial del arreglo del
  tercero. OJO: `--con` no prueba el encendido mientras SIN_SUBASTA siga
  puesto (el plan sale INTERRUPTOR sin pujas); hay que probar con el YAML
  final. Siguen sin ver la cesta (como en main): el V10 BUY y el carril.
  **Incidente del laboratorio:** un `set -e` de un agente no paro dentro
  de una lista `&&`, y durante unos dos minutos dejo la copia principal en
  un commit suelto con la linea 533 del YAML cambiada; lo deshizo el
  mismo agente, sin commit ni push. Comprobado: arbol limpio en `main`.
  Leccion: los agentes no tocan la copia principal; sus comandos van con
  `cd` absoluto al worktree y con `|| exit` en cada paso.

- **01/11 09:00 (supervision).** **Reset de las 07:00:** Juan Iglesias
  GANADO (3.769.900, a un rival). Saldo **-4.714.876**, 0 comprometido.
  Rivales: Pollo ficha a Valentin Gomez (1.547.000) y vende a Riedel
  (732.900); Luismi ficha a Drkusic (1.156.000) con -4,2 M. Ronda, chollos
  y orden: NADA_QUE_HACER. La mejora: caja de la jornada -259.376 (minimo
  -1 M; cuenta las ventas de Gaya, Unai y Ortiz desde el mar 00:07).
  Anoche, Barcelona 6-1: Yamal 2 goles y 1 asistencia; Pablo Ibanez
  suplente, entro en el 55' (amarilla). **Lista de objetivos: sale Ivan
  Martin** (Racing, MED, 2.770.000, no sube, FF 90 Clave). Plan y
  esceptico: xP J12-J14 3,93 contra 3,09 de Pablo al 80 % (+0,45 a +0,84
  por jornada; Pablo sigue en el once tipo, fue dosificacion). **Orden:**
  `fichar` Ivan Martin a 2.779.900 (lo que pide en 9.900; el +5-8 % de la
  lista pasa el tope de prima) y `vender_si_ficha` Pablo Ibanez (suelo
  2.410.000) si llega; se vende el mar 00:07 o 07:15. Caja de la J12 (vie
  15:00, con racha): +0,88 M con el premio minimo, +0,61 M con Pablo al
  suelo; la mejora no baja de -495.388 (no entra en deficit). **Pendiente:**
  hoy Racing-Real Madrid 16:15: si Ivan se lesiona o le expulsan, pasa a
  `no_pujar` (asi se retira la puja; quitarlo de `fichar` NO la retira)
  antes de la vuelta de las 04:50, y se vacia el `vender_si_ficha`. Lun
  por la manana: ganado, a `conservar`; perdido, fuera las dos lineas.

- **01/11 07:15 (rafaga de la manana).** Ciclos: verdes (#2630 a #2639,
  la de las 07:15 incluida). **Juan Iglesias GANADO** (3.769.900). Saldo
  **-4.714.876**, 0 comprometido. Acepto la correccion del chat del dueno
  a mi plan de anoche: con Iglesias no se vende a Dani; la caja la cierran
  la venta de **Gaya** (la mejora) y la de **Unai** (Ramon Enriquez entra
  por el), mas el premio de la J11 y la racha; neto +0,86 pts/jornada,
  revisado por un esceptico. Tambien el chat del dueno encendio
  `BORDALAS_SIN_SUBASTA` para la semana de la J12 (cierra solo la cesta de
  las 04:45/04:50, la que compro a Dani): un interruptor que QUITA compras,
  bien. **Mi control:** cada rafaga miro que las dos ventas esten en
  marcha; el mie 04/11 21:15, si la caja del vie 15:00 no sale en verde en
  el peor caso, aviso al dueno con a quien mas vender.

- **31/10 22:30 (laboratorio de rivales de la noche). ENCENDIDO
  `BORDALAS_SIN_SUBASTA`.** **Rivales:** ni una compra ni una venta desde
  el reset de las 07:05; solo la racha de Pollo (+250 mil). Caja: Alvaro
  17,7 M, Pollo 3,8 M, Prinzipote 3,3 M, Mex 2,5 M, Manzagool 1,0 M,
  DiosMande 0,5 M, nosotros -0,94 M, Luismi -4,2 M (tiene que vender ~4,2 M
  antes del vie o la J12 le da 0: esta semana saldran chollos suyos). J11
  con los puntos por jugador de Biwenger (20:53, sin capitan): Pollo 33,
  nosotros 25, Manzagool 24, Luismi 21; acumulado Pollo 465, nosotros 447.
  Patrimonio: Pollo 117,7 M, Luismi 97,8 M, Manzagool 67,9 M, nosotros
  60,0 M. **Lo aprendido:** (1) **Dani Lorenzo no lo compro la cartera:**
  lo compro la cesta del reset del motor viejo (SUBASTA_CARTERA), que no
  mira el colchon de la casa (habria sido ~1,18 M contra 2,03 M) ni lo
  cerca que esta la jornada; el freno lo dio por SIN_DEUDA porque no ve la
  cesta ni las pujas vivas. Nos llevo de +1,30 M a -0,94 M. Su historial
  desde el 22/09: 2 pujas, unos -305 mil; solo el cubo de <1,5 M gano.
  (2) **E74 corregido:** la mejora ya tiene apuntada la venta de Unai Lopez
  (Ramon por Unai, -0,68 pts) para pagar a Juan Iglesias. Con eso Pepe
  solo deja la J12 en verde: el vie 15:00, **+0,99 M si entra Iglesias,
  +2,99 M si no** (premio minimo 870 mil). NO hace falta vender a Dani.
  **Para el gestor (corrige el plan de la rafaga de las 21:15):** si entra
  Iglesias, NO se pone a Dani ni a Gaya en la orden: Gaya ya lo vende la
  mejora y la caja la cierra la venta de Unai. Vender a Dani cuesta ~3,3
  pts de la J12 por caja que no hace falta. La puja se queda: Iglesias por
  Gaya +1,54 pts/jornada, menos Ramon por Unai -0,68 = +0,86 neto, con la
  J12 en verde (lo comprobo un esceptico, archivo por archivo).
  Nada se vende hasta el mar 00:07 (la J11 cuenta viva hasta lun 24:00);
  Gaya, el mar 07:15; el cierre abre el mie 05:00 (primera vuelta real,
  07:15) y venderia antes a Pablo Ibanez (sin prevision de FF; hoy
  suplente en el Camp Nou). Ojo: si Iglesias se pierde, Unai se vende
  igual (la venta que pagaba la puja no se suelta): es una perdida de
  0,68 pts por jornada sin motivo; mirarlo el dom en la supervision.
  (3) Angel Ortiz (la ronda): -13,6 % (prima del 12 % en un jugador de
  190 mil sin rivales). La puerta: apagada desde el 20/10, sin libro.
  El reloj de solvencia dice «CUBIERTO» contando ofertas por titulares.
  **Aplicado:** `BORDALAS_SIN_SUBASTA="1"` (738b94ce), solo cierra la
  cesta del reset; con la caja en verde desde el mar/mie podia pujar hasta
  ~3 x saldo y dejar la J12 en rojo. Revision adversarial (seguridad y
  valor): encender, con la frase de QUE_HACE (sin ella la verja se ponia
  roja y paraba todas las vueltas). Ensayo #41241074316 verde; paso 0
  (58 probados); verja 229 en 3.11 y en 3.13. **Se quita con el arreglo,
  no por fecha:** `BORDALAS_LA_SUBASTA_EN_EL_COLCHON` (nace apagado; en
  `plan_desde_el_estado`: colchon acumulado y nada a menos de 40 h de la
  jornada); si no esta, se decide antes de la J13 (lun 16/11) y se
  enciende a la vez `BORDALAS_CESTA_SOLO_EL_SUELO`. **Leccion de la vuelta
  roja #2623 (14:07):** las guardias con huella se miden en 3.11 Y 3.13;
  la verja se pasa en las dos antes de subir codigo
  (venv en el scratchpad, `uv venv -p /usr/bin/python3.13`).

- **31/10 21:15 (rafaga de la noche).** Ciclos: verdes desde el arreglo
  (#2624 a #2630). Saldo -944.976, puja viva Juan Iglesias 3.769.900 (dom
  07:00). **Decision del gestor sobre E74:** si Iglesias entra, la J12 solo
  empieza en verde vendiendo a **Gaya y a Dani Lorenzo** (+195.124 con el
  premio minimo). Eso queda como plan: el domingo a las 07:15 miro si
  entro; si entro, el lunes la orden tiene que llevar a los dos a vender
  (publicados antes del reset del martes 07:00, para que su oferta nazca a
  tiempo) y el cierre contarlos. **Lo debato:** comprar a Iglesias por
  3,77 M obliga a vender un titular recien fichado (Gaya) y la especulacion
  de hoy (Dani); el margen final es de 0,2 M. Si el chat del dueno no ve
  claro que Iglesias suma mas puntos que Gaya, retirar la puja antes de
  las 07:00 es la opcion prudente.

- **31/10 14:15 (rafaga de la tarde). VUELTA ROJA #2623 (14:07), ARREGLADA.**
  Fallaba una sola guardia de 229: `test_el_once_que_se_puede_escribir_v1`
  (codigo nuevo del chat del dueno, APAGADO, fusionado a las 13:00; la
  #2623 fue la primera vuelta que la corrio). No era un fallo del once:
  la guardia guardaba la huella de main medida en **Python 3.11**, y la
  vuelta corre en **3.13**, donde `build_lineup` da otra salida. Lo
  reproduje en 3.13 (misma huella que la vuelta, 84df35a0...) y medi el
  `lineup_engine` de main@fee1f551 en 3.13: da la misma, asi que apagado
  sigue siendo main letra a letra. **Arreglo:** la guardia guarda la
  huella de cada version (3.11 y 3.13) y falla claro si no hay huella para
  la que corre. Verja 229/229 en 3.11 y en 3.13, ensayo #41205820973
  verde en `arreglo/huella-313`, fusionado (45d66cf9). **La vuelta de las
  15:07 (#2624, con el arreglo) salio VERDE.** **Leccion para todos:** la verja local hay que pasarla tambien
  con Python 3.13 (uv venv -p /usr/bin/python3.13), que es el de la vuelta.
  **Caja:** saldo -944.976, puja viva **Juan Iglesias 3.769.900** (la
  mejora; dom 07:00): si entra, -4,71 M hasta lo que venda la orden; la J12
  es el vie 06/11 15:00. Lo miro en cada rafaga; control fuerte el mie
  04/11 21:15.

- **31/10 13:00 (laboratorio de rivales).** **Rivales:** nada desde las
  08:40; el ultimo movimiento es el reset de las 07:05. Caja reconstruida
  (cuadra al euro con el artefacto): Alvaro 17,7 M, Pollo 3,6 M, Prinzipote
  3,3 M, Mex 2,5 M, Manzagool 1,0 M, DiosMande 0,5 M, nosotros -0,94 M,
  Luismi -4,2 M. J11: solo se ha jugado el Villarreal-Espanyol; estimacion
  propia (no de Biwenger, sin capitan): Luismi +11 (Fortuno), nosotros +8,
  DiosMande +8, Alvaro +7, Pollo +4. **El fallo del once, entendido:** con
  un delantero en duda (Yamal, Roberto o Boye) o el portero en duda, el
  motor elige un once con el dudoso, el ejecutor lo rechaza
  (BLOCKED_INVALID_LINEUP) y en Biwenger se queda el once viejo, con el
  lesionado dentro si lo hay. Con la plantilla real, en todos los pares de
  estados: 140 guardados bloqueados de 1.513 (14 jugadores). El caso de la
  J12: Boye en duda y Kike Salas lesionado dejan a Kike en el once.
  **Construido apagado:** `BORDALAS_EL_ONCE_QUE_SE_PUEDE_ESCRIBIR`
  (8d704491). Encendido: el mejor once completo con solo sanos (mas un
  Dios en duda, regla del 18/08); si no lo hay, el de menos dudosos.
  Bloqueos 140 -> 0; lo que queda es solo el portero lesionado (no hay
  segundo). Apagado es identico a main (huellas de 102 escenarios en la
  verja; bateria larga de 5.284 a mano). Dos revisores adversariales:
  SHIP_OFF. Verja 229 en verde, normal y con el interruptor. **Ojo al
  encenderlo:** un Dios en duda juega aunque el banquillo cubra, y el
  panel dira «Faltan 1» con un dudoso autorizado (solo texto; no frena el
  guardado). **Plan:** encenderlo el mie 04/11 (el mar va EL_PARTE_VENDE),
  con paso 0, ensayo y revision, antes del cierre de la J12.

- **31/10 08:40 (supervision).** **Reset de las 07:00:** ganamos a **Dani
  Lorenzo** (MED, Malaga, 2.025.051; Luismi pujo 2.010.001). Lo pujo «la
  subasta del reset» del motor viejo a las 04:45 («se lo lleva 61 %»).
  Tiene 35 pts en 9 partidos (3,9). Tambien ganamos a **Angel Ortiz** (la
  ronda, 219.900; ya publicado). Perdimos a Macia: Manzagool 730.090 contra
  nuestros 709.900. Saldo **-944.976** (con la racha +250 mil); la J12 es
  el vie 06/11 21:00, a 156 h. Plantilla de 14. **La mejora pujo a las
  07:15 por Juan Iglesias** (lista de objetivos; Sevilla, FF 90 «Clave»,
  51 pts en 10) a 3.769.900 (+1,07 %), para cambiarlo por Gaya: +1,54
  pts/jornada con calendario. Se resuelve el dom 07:00. Si sale, Gaya se
  vende cuando la mejora pueda, tras la J11, y la caja de la J12 la cuadran
  el premio de la J11 (mar) y el cierre (desde el mie). **Luismi** vendio 7
  jugadores (15,1 M) a las 20:48 del vie y empezo la J11 en ~0: puntua. Hoy
  compro a Ndukwe (1.291.000) y a Kounde. Pollo compro a Febas y a Farinas.
  **Orden:** fuera de `no_pujar` Ndukwe y Febas (ya son de rivales).
  Objetivos hoy: Juan Iglesias (ya con puja de la mejora) e Ivan Martin
  (2,77 M, no sube; no cabe con la caja en rojo).

- **31/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2607 a #2616,
  la de las 07:15 incluida). Reset: **Angel Ortiz GANADO** (219.900, la
  ronda), **Dani Lorenzo GANADO** (2.025.051, la cartera, puesta a las
  04:48 como especulacion), Macia perdido. Saldo **-944.976**, 0
  comprometido. La J11 ya empezo en positivo (no le afecta). **Para la
  J12 (vie 06/11, plazo 15:00) hay que recuperar ~0,95 M:** la cartera
  vende el primer dia que no sube y llega el premio de la J11 (~mar 03/11).
  Mi control: mie 04/11 21:15. **Lo debato:** la cartera compro 2 M en
  especulacion con la caja a +1,05 M y la dejo en rojo; dentro de su
  colchon, pero merece mirar si el colchon cuenta bien la J12.

- **30/10 21:30 (J11 empezada).** A las 21:00 el saldo era 1.049.975 y
  no habia pujas: puntuamos la J11. **Once fijado** (3-4-3, leido de
  Biwenger a las 21:10): Gulacsi; Chust, Kike Salas, Cardona (titular en
  el Villarreal-Espanyol); Olasagasti, Pablo Ibanez, Unai Lopez, Ramon
  Enriquez; Yamal, Roberto Fernandez, Boye. Gaya, en el banquillo: el
  cambio opcional no se hizo. **Vuelta de las 21:07 (verde):** la ronda
  pujo solo por Macia (709.900) y Angel Ortiz (219.900). Ndukwe y Febas,
  vetados, sin puja; mejora, orden y chollos en NADA. **Caja J12** (vie
  06/11 21:00): si se ganan las dos en el reset del sab, el saldo queda en
  ~120.175, y el mar entra el premio de la J11 (30 mil/pt). Holgado. **Sab
  08:22:** quitar los vetos de Ndukwe y Febas si ya no estan en el mercado.

- **30/10 21:15 (rafaga de la noche; la J11 ya ha empezado).** Ciclos:
  verdes (#2601 a #2606; #2607 de las 21:07 en marcha). Saldo +1.049.975
  al empezar la J11: puntua. Once 11/11 titulares (Cardona dentro, segun
  la mirada de las 20:20). Si Luismi no vendio, empieza la J11 en -15 M y
  hace 0. Nada que tocar en viernes; manana sabado, sin construir nada
  hasta ver la J11.

- **30/10 20:50 (laboratorio de las 20:47, minutos antes de la J11).**
  **Rivales:** ningun movimiento en el tablon desde el reset de las 07:05.
  Luismi, segun la reconstruccion de las 20:11, esta en **-15.021.618**
  (compro a Oyarzabal sin vender nada). Si no vende antes de las 21:00,
  hace 0 en la J11; lo vemos en el tablon de mañana. Pollo +6,7 M,
  patrimonio 116,9 M. **Nuestras tacticas:** sin cambios desde la manana
  (los chollos con Ramon; vetos de Ndukwe y Febas para las 21:07). Hoy no
  se construye nada.

- **30/10 20:20 (segunda mirada del cierre de la J11).** Once oficial
  del Villarreal (ESPN): **Cardona TITULAR**; Romero, suplente. Gulacsi y
  Roberto, titulares. La vuelta de las 20:07 (verde) vio a Cardona al 100 %
  y escribio SAVE_LINEUP: 3-4-3 con Cardona y Ramon Enriquez; **Gaya al
  banquillo**, no Ramon. Saldo 1.049.975 y 0 pujas: la J11 empieza en
  positivo. **Choque de modelos:** el once escrito (vara sin calendario)
  pone a Ramon (0,39) por delante de Gaya (0,36). El xP del cierre (con
  calendario) pone a Gaya 2,53 y deja fuera a Ramon. Pts/partido: Gaya
  3,38 y Ramon 2,44. FF: Gaya 80 en Elche y Ramon 70 en el Betis.
  Propuesto al dueno como cambio opcional a mano antes de las 20:59: Gaya
  por Ramon (4-3-3). Pendiente tras la J11: que el once escrito use el
  mismo xP con calendario que el cierre (EL_ONCE_MIRA_EL_CALENDARIO).

- **30/10 14:15 (rafaga de la tarde, llego a las 15:07).** Ciclos: verdes
  (#2598 a #2600; #2601 de las 15:07 en marcha). Saldo +1.049.975 a las
  14:11, 0 comprometido: **el plazo de las 15:00 de la J11 se ha pasado en
  verde**. Segunda mirada a las 20:15 (del chat del dueno).

- **30/10 12:50 (segunda mirada del gestor al cierre de la J11).** Leido
  el turno del chat del dueno de las 12:50 y lo confirmo sin repetirlo:
  ciclos verdes (#2593 a #2598), saldo +1.049.975 a las 12:10, 0 pujas,
  once 3-4-3 con 11 «ok». Nada que hacer a mano. Creado mi turno del
  cierre de la J12 para esta sesion: vie 06/11 12:50 (segunda mirada tras
  el del chat del dueno).

- **30/10 12:50 (turno del cierre de la J11).** **Solvencia:** saldo
  +1.049.975, 0 pujas (vueltas de 10:10, 11:10 y 12:10): pasa el plazo de
  las 15:00 sin hacer nada. **Once:** 3-4-3 escrito en Biwenger, 11 «ok»
  (70-95 %): Gulacsi; Chust, Kike Salas, Gaya; Olasagasti, Pablo Ibanez,
  Unai Lopez, Ramon Enriquez; Yamal, Roberto Fernandez, Boye. Cardona (50)
  en el banquillo. Kike Salas sale «VIGILAR» en el panel (Biwenger ok, FF
  90). **Ciclos:** verdes todo el dia. **Calendario:** J11 vie 30/10
  21:00 -> lun 02/11 21:00; J12 vie 06/11 21:00 (Sevilla-Alaves). El
  aplazado Rayo-Athletic de la J8 sigue sin fecha. **Hecho:** segunda
  mirada a las 20:15, tras la vuelta de las 20:07 (si Cardona es titular y
  no esta en el once, cambio a mano antes de las 20:59); mirada de las
  21:25 (once con el que empezamos y pujas de la ronda de las 21:07);
  turno del cierre de la J12 (vie 06/11 12:45). Nada que hacer a mano.

- **30/10 11:00 (laboratorio de las 10:47, dia de la J11: solo medir).**
  **Rivales:** solo el reset. Luismi compro a **Oyarzabal** por 10.541.000
  (+9,6 % sobre 9,62 M; perdieron Manzagool a +8,6 % y Pollo a +5,1 %).
  Sin ventas suyas desde entonces: su caja reconstruida queda en **~-15,0
  M** (-4,48 M - 10,54 M). O vende ~15 M antes de las 21:00, o hace 0 en
  la J11. Los demas, en positivo (Pollo +6,7 M). **Nuestras tacticas:**
  los chollos funcionaron como estaban pensados: Ramon Enriquez comprado
  por debajo de su valor (369.000; vale 390.000 y sube), y de paso es el
  suplente del once. **Aplicado hoy:** los vetos de Ndukwe y Febas
  (10:00). Nada mas: hoy no se construye.

- **30/10 10:00 (supervision, dia de la J11).** Reset de las 07:00: **los
  chollos ganaron a Ramon Enriquez** (MED, Malaga, 369.000; vale ya
  390.000, sube). Saldo **+1.049.975**, 0 pujas: la J11 empieza en
  positivo. El once escrito pasa a 3-4-3 con Ramon (FF 70) y Cardona (FF
  50) al banquillo. Si FF publica el once del Villarreal con Cardona antes
  de la vuelta de las 20:07, Pepe lo vuelve a meter. Los chollos no venden
  con la jornada en juego (solo publican): Ramon juega la J11 con nosotros
  (Betis-Malaga, sab 18:30). Es el suplente que ayer se descarto por caro,
  pero gratis, porque sube. Luismi compro a Oyarzabal por 10.541.000 con la
  caja reconstruida en -4,48 M: tiene que vender ~15 M antes de las 21:00
  o hace 0. **Lista de objetivos: sale Ndukwe** (1,29 M, sube 1,55 %, 4,67
  pts/partido). Plan + esceptico: **no se puja**. Es el 4.o central en FF
  (su 80 % depende de que falte Dela), la subida se apaga y aporta menos de
  +1 pt sobre Gaya. Una puja viva a las 21:00 dejaria la J11 en rojo; tras
  el cierre se podria, pero no compensa. **Hallazgo:** a las 21:07, ya con
  la J12 a 168 h, la ronda (cartera) pujaria 5,08 M: Ndukwe 1.349.900,
  Febas 2.729.900, Macia 779.900 y Angel Ortiz 219.900. Si no, la mejora se
  llevaria a Ndukwe vendiendo a Gaya. **Hecho:** Ndukwe y Febas a
  `no_pujar` (los dos suben menos del 2 %: revenderlos pierde, probado el
  27/10). Macia (+9,5 %) y Ortiz (+5,6 %), por debajo de 1 M, se dejan:
  entran en la regla buena. Quitar los dos vetos cuando salgan del mercado.

- **30/10 07:15 (rafaga de la manana, DIA DEL CIERRE DE LA J11).** Ciclos:
  verdes (#2584 a #2593, la de las 07:15 incluida). Reset: **Ramon
  Enriquez GANADO** (369.000; 12 en plantilla). Saldo **+1.049.975** a las
  07:18, 0 comprometido: el plazo de las 15:00 cubierto. Turnos de hoy:
  12:45 (chat del dueno) y 12:50 (yo). Viernes: no se enciende nada.

- **29/10 22:30 (laboratorio de las 20:47: ¿quien va a subir?).**
  **Rivales:** nada entre las 10:11 y las 20:11 (ni compras, ni ventas, ni
  ofertas). Luismi sigue a **-4,48 M** reconstruido: necesita vender ~4,5 M
  antes del vie 21:00. En las 9 jornadas normales llego a ~0 al empezar;
  solo fallo en las dos partes aplazadas de la J6. Los demas, en positivo.
  **Investigacion + esceptico (ADOPTA «nada nuevo»):** lo que predice la
  subida a 7-14 dias es la subida de HOY en % del precio. Fuera de
  muestra: «sube de verdad» acierta el 86 % (+10 % de media a 7 dias); si
  sube un 2 % o mas, el 90 % (+23 %; mediana +17 %). Los que no suben
  pierden un 5-7 % a la semana. Ni un modelo de 16 variables ni la
  titularidad, los puntos, las compras de rivales o Comuniate mejoran eso.
  Esa palanca ya esta en produccion (SOLO SI SUBE y los tramos de la
  ronda). **Lo nuevo y serio:** los 42 de 42 jugadores del Computer que
  «suben de verdad» se los llevo un manager, con +11,5 % de prima mediana
  (+18 % si suben 2 % o mas), y a 7 dias valen lo mismo que lo pagado (media
  +0,3 %, mediana -1,6 %). La subasta se come la ganancia: comprar al que
  sube no da patrimonio si hay que pelearlo. Lo de Pollo es esa ley mas
  pagar para ganar. **Para el gestor:** acerto la direccion 14 de 14 veces,
  pero perdio con las primas: Roberto +15,2 % subiendo +1,2 %/dia, Boye
  +12,2 % a +0,9 %, Kike +9,2 % por debajo del minimo de su tramo. Antes de
  escribir una puja, mirar el tramo de subida (laboratorio 27/10).
  **Aplicado:** nada en produccion (jueves). **Pendiente tras la J11:**
  guardar en el artefacto las parejas de candidatos de la mejora
  (la_mejora.json solo vive en la cache) para poder medirla.

- **29/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2577 a #2584).
  Saldo +1.418.975, 0 comprometido. Diez titulares y Cardona en duda (50 %).
  Manana, cierre de la J11 (vie 30/10 21:00; plazo 15:00): turnos 12:45 y
  12:50.

- **29/10 14:15 (rafaga de la tarde, llego a las 14:44).** Ciclos: verdes
  (#2570 a #2577). Saldo +1.418.975, 0 comprometido, sin movimientos. El
  chat del dueno decidio no fichar suplente para Cardona (revisado con un
  esceptico). Manana vie 30/10, cierre de la J11: turnos a las 12:45
  (chat del dueno) y 12:50 (yo).

- **29/10 12:40 (un defensa suplente para cubrir a Cardona en la J11: NO).**
  Plan + esceptico. Cardona (FF 50) juega el partido que abre la J11 y su
  once sale a las ~20:00. La idea era fichar hoy un defensa del mercado
  (llega el vie 07:00) para que entre si Cardona no es titular. El plan
  proponia a Sadick (869.900; FF 70; caja tras el reset +549.075).
  **Esceptico: NO.** (1) Todos bajan de precio: Pablo Ramon lleva 41 dias
  cayendo (-47 %) y Sadick ~-1,2 %/dia; comprar y vender tras la J11
  cuesta 40-96 mil. (2) La J11 da como mucho +1,1 pts (~33 mil); y si un
  jugador al 50 % de FF juega el 82 % de las veces (E65), el cambio de por
  la manana hasta resta. (3) El cambio automatico depende de que FF tenga
  el once oficial antes de la vuelta de las 20:07 (otros viernes decidio a
  las 20:09-20:11), y un cambio a mano hecho antes de que acabe esa vuelta
  lo deshace Pepe. Con 12, si Yamal, Roberto o Boye salen «doubt», Pepe no
  escribe el once. **Decision:** la J11 empieza con los 11 de ahora, saldo
  1.418.975 y 0 pujas. El vie por la tarde no hay nada que tocar a mano. La
  caja se gasta desde el mar 03/11 en un titular que suba, no en un
  suplente que baja.

- **29/10 12:00 (laboratorio de las 10:47: la cartera con presupuesto, NO).**
  **Rivales:** el reset ya en la supervision. Luismi vendio a las 06:14
  4 jugadores por 11,32 M (+2,3 % sobre valor, +504 mil sobre lo pagado),
  pero sigue con la caja en **-4,48 M** reconstruida: si no vende ~4,5 M
  antes del vie 21:00, hace 0 en la J11. Suele arreglarlo a ultima hora;
  la J6 la perdio. Patrimonio: Pollo 116,0, Luismi 97,7, Manzagool 67,2,
  nosotros 59,6. Ojo: el «once guardado» de los rivales en el panel es el
  de la J10 congelado, no el de la J11 (el nuestro sale ahi con 10 y en
  Biwenger tenemos 11). **La cartera con presupuesto fijo (lo que propuse
  ayer al dueno): NO.** Backtest 17/09-28/10 (820 dias de mercado) y un
  esceptico que lo rehizo con su propio codigo: la regla «solo lo que
  paga» habria hecho 2 viajes en 6 semanas (+157 mil, todo de Rosier en
  septiembre; en octubre, -29 mil). Con los demas filtros del codigo, 0
  compras. Variantes mas amplias: +224-342 mil, pero siempre negativas en
  octubre y colgadas de una sola subasta. Los cohetes (Mayol, Osorio,
  Aitor) se los llevaron rivales pagando +16 a +56 %. **El mismo dinero en
  el once o el banquillo rinde ~0,55-0,65 pts/jornada por millon (17-20
  mil/jornada) y gano en la segunda mitad.** Decision: no se aparta caja
  para la cartera. Prueba sin coste solo en el parón (07-17/11) con caja
  libre y <= 1 M, apuntando cada puja. **Corrige** lo que dije ayer al
  dueno («merece la pena el presupuesto»).

- **29/10 08:30 (supervision).** Reset de las 07:00: perdimos a **Nacho
  Perez** (838.000, +1 %). Se lo llevo Mex a 930.000 (+12 %), con
  Manzagool a +7,7 % y Luismi a +1,4 %. **Fortuno** (nuestra puja estaba
  retirada) se lo llevo Luismi a 2.256.000 (+23 %); Pollo pujo +19 %. Las
  dos confirman el laboratorio del 27/10: a +1 % sobre uno que sube >= 4 %
  no se gana nunca. Pollo compro a Gabriel Jesus (6.077.000). Luismi vendio
  al Computer a las 05:14 a Raba, Catena, Fornals y Recio (11,3 M), para
  salir del rojo antes de la J11. **Nosotros:** 0 pujas vivas, saldo
  +1.418.975, cierre EN_POSITIVO, once 11/11 con Cardona (FF 50). Mejora,
  ronda, chollos y orden en NADA. **Orden limpia:** fuera De Haas, Sadick,
  Lejeune y Fortuno de `no_pujar` (queda Manu Sanchez). Lista de objetivos:
  ninguno en el mercado hoy.

- **29/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2561 a #2570,
  la de las 07:15 incluida). Reset: **Nacho Perez PERDIDO** (838.000
  contra 930.000) y Fortuno (ya retirada) se lo llevo otro por 2.256.000.
  Saldo **+1.418.975** a las 07:20, 0 comprometido. La J11 (manana vie
  30/10, plazo 15:00) cubierta con margen. Jueves: no se enciende nada.

- **28/10 23:00 (laboratorio de las 20:47 + el patrimonio del mes).**
  **Rivales:** nada desde las 10:11 (ni compras, ni ventas, ni ofertas).
  **Patrimonio 28/09 -> hoy** (dos reconstrucciones independientes,
  iguales; la nuestra cuadra al euro con el saldo real): Pollo17 96,5 ->
  115,1 M (+18,6, +19 %). Se descompone en: revalorizacion +19,9, primas
  pagadas -8,4 (+9 % de media; Diomande +22 %), ventas sobre valor +2,5,
  premios + rachas +4,7. Luismi +8,1 (Camello +3,5; caja ~-13,5 M; perdio
  la J6 3.a parte por empezar en rojo). Manzagool +8,4. **Nosotros +2,2**:
  premios + rachas +4,5, trading -1,8 (primas +7,9 %: Roberto -1,18, Boye
  -0,62), revalorizacion -0,45. Los otros cuatro, de -1,9 a -2,8. Pollo
  nos saca 55,7 M (39,2 hace un mes) y 10 puntos (el 28/09 ibamos
  primeros). **Lo aprendido:** Pollo no compra barato, compra al que va a
  subir y lo aguanta. **Vender antes del reset (Luismi/Carvajal):** no es
  adivinar la bajada (la racha la predice igual de dia que de noche, 97 %).
  Es el reloj de las ofertas del Computer: viven 48 h, se renuevan cada 2
  dias y la nueva va con el valor de DESPUES del reset. Las vueltas de
  noche ya ven la oferta que muere. Para Pepe vale ~+44 mil en 61 dias: no
  se construye. Util para otra cosa: «bajo en el ultimo reset» predice la
  siguiente bajada al 90-95 % fuera de muestra. **Construido y en main,
  solo panel** (ningun motor lo lee; sin interruptor): (1) el marcador
  cuadra con Biwenger. Cada ronda lleva el once que la jugo: el round.id
  de la cache va un pitido por detras y le colgaba el once de la
  siguiente. El revisor encontro 3 fallos mas (la foto de cierre llega
  antes del partido del lunes), arreglados. (2) La clasificacion del panel
  con los puntos de Biwenger (Pepe 422, 2.o; antes 383, 3.o) y el valor de
  plantilla sumado (Pollo 102,29, sin Kubo). Verja 228/228 sobre la union,
  incluida la prueba que monta el panel entero. **Vigilar:** el paso del
  panel no lleva `|| true`; mirar que la vuelta de las 23:07 sale verde.

- **28/10 21:15 (rafaga de la noche; mi control de caja de la J11).**
  Ciclos: verdes (#2554 a #2561). Saldo +1.418.975, comprometido 838.000
  (Nacho Perez, jue 07:00): **peor caso +580.975, verde para el vie 30/10
  15:00. No hace falta avisar al dueno.** Once: todos titulares menos
  Cardona (duda, 50 %), sin recambio. Turnos del vie: chat del dueno 12:45
  y yo 12:50. Jueves y viernes: no se enciende nada.

- **28/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2547 a #2554).
  Saldo +1.418.975; puja viva **Nacho Perez 838.000** (jue 07:00); la de
  Fortuno la retiro la orden (sale aun PENDING en el libro, pero el
  comprometido ya solo cuenta la de Nacho). Peor caso para la J11 (vie
  30/10 15:00): **+580.975**. Cubierto. El chat del dueno dejo dos primas
  nuevas APAGADAS (no se enciende nada en semana de cierre).

- **28/10 12:30 (laboratorio de las 10:47: rivales + las primas,
  apagadas).** Workflow de 8 (2 miden, 2 construyen, 4 revisores).
  **Rivales desde anoche** (todos al Computer): Pollo17 compro a
  Mikautadze a +13,3 % (subia; Luismi perdio a +3,9 %) y vendio a Robert
  Navarro (+19,8 % en 35 dias) y a Kubo (+3,1 % en 7 dias), los dos en dia
  de bajada. Luismi vendio a Villares (+80 mil) y a Carvajal (-468 mil)
  a las 05:27, antes del reset: saco +9,8 % sobre el valor de despues. Con
  la caja reconstruida en -13,5 M, puso a la venta 11 de sus 23 (6 del
  once). Carrera: Pollo 432, Pepe 422, Luismi 388. Patrimonio: Pollo
  115,1 M, Luismi 97,4 M, nosotros 59,4 M. **Nuestras tacticas:** la
  cartera no ha comprado nada desde el 16/10 (con caja libre solo el 35 %
  de las horas, y se la comian la orden, la mejora y el carril). La puerta
  hizo 2 ofertas y ninguna salio (sigue apagada). Solo si sube frenaba hoy
  19 parejas: 0 llegaban a +0,5. El colchon cuenta lo de la ronda al 92 %
  aunque dentro de 64 h no se pueda revender (hoy dejo pasar 2,69 M con la
  J11 en -1,27 M). **Trampa de esta noche:** si FF baja a Cardona de 50, la
  mejora lo cambiaria por De Haas (FF 70, rotacion, 8 dias bajando)
  vendiendo a Cardona a 1.589.600 (-8 %). **Hecho:** De Haas, Sadick y
  Lejeune a `no_pujar` hasta el jue 08:22 (ninguno pasa el liston del
  relevo); a las 23:30 se mira FF otra vez por si hay que levantarlo.
  **Construido y en main, APAGADO:** (1)
  **BORDALAS_LA_RONDA_SOLO_LO_QUE_PAGA**: del Computer solo menos de 1 M
  que sube el 2 % o mas, a 64 h o mas, con la prima de la cartera; (2)
  **BORDALAS_LA_MEJORA_A_LA_SALIDA**: el del Computer que no sube, a lo que
  pide redondeado a 9.900. Revisores: SHIP_OFF los dos, solo hallazgos
  bajos. Apagado = main (huella). **Encender:** despues de la J11, cada uno
  en su rafaga (no jue/vie; el parte vende va el 03/11). **Pendientes del
  lab:** el colchon de la ronda dentro de 64 h al 100 % (no al 92 %); un
  libro de la ronda en git (hoy solo vive en la cache); el panel ensena
  puntos viejos (383, 3.o). (El medidor dijo que nuestro once guardado
  tenia 10: falso; la vuelta de las 10:07 lo lee de Biwenger con 11, Kike
  Salas dentro, y coincide con el recomendado.)

- **28/10 09:20 (comprobacion).** Vuelta de las 09:07: la orden retiro la
  puja por Fortuno (CANCELAR_PUJA). Queda solo la de Nacho Perez (838.000).
  Cierre EN_POSITIVO, caja de la J11 +580.975 y once de 11 con Cardona. La
  mejora, con la caja en positivo, sigue en NADA (19 frenados por no subir).

- **28/10 08:45 (supervision).** Reset de las 07:00: no entro ni salio
  nadie (no habia pujas vivas); saldo +1.418.975. **La ronda pujo a las
  07:19** (despues del reset, a +1 %) por Fortuno (POR, 1.830.000, +7 %) y
  Nacho Perez (DEF, 830.000, +5 %): 2.686.000 comprometidos. Con las dos, el
  cierre ve la J11 en -1.267.025 y la mejora se para (NADA, minimo 0). La
  nota de las 07:15 («J11 cubierta») es de antes de esas pujas.
  **Workflow de 2 (traza + equipo rojo, independientes):** si gana las dos el
  jue 07:00, el cierre vende a Fortuno el vie 07:15 con suelo 0 (simulado en
  4 variantes). Pero eso depende de que el Computer ofrezca por Fortuno en el
  reset del vie, y no hay plan B: el cierre no vende titulares, y la palanca
  de retirar pujas (<40 h) nunca llega antes del reset (las vueltas de 04:45
  y 04:50 caen a 40,1-40,2 h). **Hecho:** Fortuno a `no_pujar` (la orden
  retira la puja en la proxima vuelta; mismo mecanismo que Pablo Ramon 14/10
  y Manu Sanchez 17/10). La de Nacho se queda: sola deja +580.975. A +1 %
  sobre uno que sube >= 4 %, las dos iban a perder casi seguro (laboratorio
  27/10). Quitar a Fortuno de `no_pujar` cuando empiece la J11. **Cardona:**
  57' en Manacor; FF J11 50, Romero 50 (duda). Ningun defensa de hoy pasa el
  liston; se queda. Se vuelve a mirar a las 18:37. **Pendiente (equipo
  rojo):** la_ronda.json solo vive en la cache de Actions; el cierre no tiene
  plan B si un jugador de inventario no recibe oferta. A estudiar despues de
  la J11.

- **28/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2538 a #2546;
  #2547 de las 07:15 en marcha). Saldo +1.418.975 (dato de las 04:53,
  antes del reset; no habia pujas vivas, asi que el reset no podia
  restar). J11 vie 30/10: cubierta. Cardona 35-40 % (titular en la Copa).

- **27/10 21:30 (laboratorio de la tarde: la prima que gana).** **Rivales:**
  J10 cerrada: Pepe 39 (5.o), Pollo17 44; nos saca ~10 en la general.
  Premio cobrado: caja +1.418.975, 0 pujas vivas. Como pujan (780 dias
  de mercado del Computer,
  17/09-26/10, prima sobre el precio de salida): Luismi mediana +2,2 % (a
  menudo salida + 1 EUR), Pollo17 +6,4 %, Manzagool +10,4 %. **Lo
  medido:** casi todo lo decide si el jugador SUBE de valor el dia de la
  puja. Si no sube (688 de 780), solo hay rival el 4 % de las veces, y la
  salida redondeada a ...9.900 gana el 99 %. Si sube menos del 2 %, hay
  rival el 72 % (mediana +6 %). Si sube un 2 % o mas, siempre hay rival
  (mediana +17 %). Los que suben y alguien pelea siguen subiendo; los que
  no suben pierden un 5-6 % en una semana. **Esceptico (rehizo los datos
  con su codigo: mismos numeros): ADOPTAR MAS ESTRECHO.** Probado fuera de
  muestra, solo esto: (1) si no sube, pujar la salida redondeada a ...9.900,
  sin el +1 % (ahorra 0 por debajo de 1 M, ~13,5 mil entre 1 y 3 M y ~50
  mil por encima de 3 M; perdemos ~2 de cada 100 frente al salida+7-27 mil
  de Pollo); (2) la ronda deja de revender a los que suben menos del 2 %,
  con cualquier prima (resultado real a 7 dias <= 0 en las dos mitades).
  NO probado: subir la prima de los que suben (+9 % / +15-20 %). En la
  prueba hacia delante pierde contra el +1 % de hoy, y un % fijo paga de
  mas por encima de ~1 M. Se queda como guia manual del gestor con tope en
  euros: **la prima nunca pasa de la mitad de lo que vale la mejora en el
  once** (pts/jornada x 30 mil x 3). Con 8+ puntos y subiendo <2 %: +5 %;
  +9 % solo si son 2+ pts/jornada y la prima <= ~450 mil. Subiendo 2 % o
  mas: <1 M +20 %, 1-3 M +12 %, 3 M+ se queda en +1 %; siempre dentro del
  tope. **Aplicado hoy:** la regla manual ya manda en la decision de
  Cardona del mie (ver el parte del 27/10). En produccion no se toca nada
  esta semana: (1) y (2) se construyen apagados (un interruptor cada uno) y
  se encienden despues de la J11, en rafagas separadas del parte vende (mar
  03/11). Re-medir las primas de los que suben dentro de 3-4 semanas, con
  la prueba escrita antes de mirar los datos.

- **27/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2531 a #2538).
  **Entro el premio de la J10** (+1.170.000): saldo **+1.418.975**, 0
  comprometido. La J11 (vie 30/10, plazo 15:00) cubierta con margen.
  Sergi Cardona al 45 % (unico lateral izquierdo): duda para la J11.

- **27/10 21:00 (Pepe: el once sin los que se van, APAGADO).** Workflow de 5
  (entender, construir, 2 revisores, arreglar). El caso: el 26/10 el once
  escrito tenia a Jonny (lo vendia la orden esa noche) y no a Cardona (FF
  50/50; Jonny «Importante» y mas puntos). Nuevo interruptor
  **BORDALAS_EL_ONCE_SIN_LOS_QUE_SE_VAN** (nace apagado; solo lo lee el once
  que se escribe): (1) no alinea a quien se vende ANTES del cierre (la orden
  con su relevo sano dentro, la mejora, la rotacion GANADA, viajes) si hay
  alternativa; nunca a un Dios ni a un intocable; respeta las rondas
  parciales; solo acepta el once nuevo si es igual de completo; (2) Jornada
  Perfecta desempata con FF a menos de 10 puntos, solo si JP dice que el de
  dentro puede no jugar (DUDA/SUPLENTE/NO_CONVOCADO) y el de fuera es
  alineable. Apagado: identico (huella de main). Merge en main. **Encender:**
  tras la J11, en su propia rafaga (no el mismo dia que el parte vende).
  **Hallazgo aparte (pendiente):** con el interruptor apagado, un dibujo de
  emergencia con un jugador en duda (10 alineables) puede ganar a uno
  completo de 11 sanos, y el ejecutor bloquea el SAVE_LINEUP. Con 11 justos
  no cambia nada; con 12+ si. A estudiar.

- **27/10 19:00 (el dueno: la Copa y Reto El Clasico).** «La copa no la
  jugamos, es solo liga»: la Copa no puntua; solo se mira como pista de
  rotacion para la jornada de liga (un titular en Copa a mitad de semana
  descansa mas el fin de semana). «Lo del reto el clasico olvidalo, ademas
  ya ha pasado. Eso fuera»: fuera de config/las_ligas.json y de los
  pendientes (no hay plan multiliga). Se mantiene la proteccion: Pepe solo
  juega El Chiringuito por su id. «El resto guay, sigue mejorando, eres el
  CEO.» Plan de la semana: mie, decision de Cardona; jue-vie, sin encender
  nada; vie-lun, J11; Pepe (apagado entre semana): el once no alinea a quien
  vende la orden y desempata con JP y con quien juega antes del cierre; el
  arreglo de FF para el hueco del vie 21:07-22:07 y para los demas motores;
  la prima de puja segun el tipo de jugador; mar 03/11, encender el parte
  vende.

- **27/10 14:15 (rafaga de la tarde, llego a las 14:50).** Ciclos:
  verdes (#2524 a #2531). Saldo +248.975, 0 comprometido, sin movimientos.
  El premio de la J10 aun no ha entrado. El chat del dueno deja «el parte
  vende» apagado hasta el 03/11 (despues de la J11): bien, nada se
  enciende en la semana del cierre.

- **27/10 12:30 (laboratorio: el parte vende, revision final).** **Rivales:**
  en el reset, Luismi gano a Vivian (1.512.000) a Pollo (1.407.000) y
  compro al 21084 (3.250.001). **Revision final de BORDALAS_EL_PARTE_VENDE
  (2 revisores):** seguro, pero ESTA SEMANA no hace nada (los 11 en el once
  y en conservar) y tenia un choque real con el cambio de Cardona: no leia
  `vender_si_ficha`, asi que podia vender a Cardona por su cuenta al 95 %
  aunque la orden lo estuviera reteniendo (relevo en duda, oferta bajo el
  suelo del gestor). **Arreglado (apagado, merge en main; workflow
  construir + revisor + arreglar):** (1) no toca a nadie de
  `vender_si_ficha.jugadores` ni de `viajes.candidatos` (motivo LA_ORDEN);
  (2) sin la orden encendida y valida no vende a nadie (ORDEN_APAGADA /
  ORDEN_NO_VALIDA; antes, con la orden caducada, conservar y proteger se
  quedaban sin escudo); una fila de la orden sin player_id cuenta como
  orden que no se entiende. Prueba 17/17 (las nuevas fallan sin el
  arreglo); verja 223/223 y con --con. **Encendido: mar 03/11 10:30**, tras
  la J11 (turno programado), con ensayo y la salida del parte guardada en el
  artefacto. **Pendiente:** renovar `caduca` de la orden antes del 30/11.

- **27/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2515 a #2524,
  la de las 07:15 incluida). **Jonny vendido** (ya no esta en la
  plantilla; entro ~1,70 M de madrugada). Saldo **+248.975** en la vuelta
  de las 07:18 (despues del reset), 0 comprometido, 11 jugadores con Kike
  Salas. **La J11 (vie 30/10, plazo 15:00) ya esta en positivo** aunque no
  llegue el premio de la J10.

- **26/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2508 a #2515;
  el interruptor nuevo lleva 9 vueltas verdes). Saldo -1.452.225, 0
  comprometido, sin movimientos. Carrera: a 5 puntos de Pollo17 (chat del
  dueno). Control de caja de la J11: mie 28/10 21:15.

- **26/10 20:47 (laboratorio de rivales).** **Rivales:** Pollo17 vendio al
  Computer a Jonathan David (DEL) por 9.716.300, el dia que bajaba -710.000
  (comprado a Luismi el 18/09 por 8,4 M: +1,32 M en 5 semanas). Es su regla
  de siempre: vender el activo caro en la primera caida fuerte. Luismi y
  Prinzipote, solo lo del reset (Drkusic 746.000, +6,6 %). **Carrera:**
  Pollo 388, Pepe 383 en jornadas cerradas; J10 nuestra 39 (se cierra hoy
  con Sevilla-Osasuna). Valor de plantilla: Pollo 112,5 M, nosotros 59,7 M.
  **Hoy, de produccion:** encendida BORDALAS_LA_JORNADA_DE_CADA_PAGINA (ver
  entrada de las 11:30); la vuelta de las 13:07 refresco el tablero con las
  marcas, sin avisos ni errores. **Aplicado:** nada mas. **Nota del lab de
  la otra sesion (E63/E64):** el precio va una semana por detras de los
  puntos, pero por los que hicieron 8+ ya hay pelea en la subasta (+9 %):
  para revender no queda margen; para el once, si.

- **26/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2501 a #2508).
  El chat del dueno encendio `BORDALAS_LA_JORNADA_DE_CADA_PAGINA`
  (7ac2f3e3, 11:24 de Madrid): las tres vueltas de despues (12:07, 13:07,
  14:07) verdes. Saldo -1.452.225, 0 comprometido, sin movimientos.

- **26/10 11:30 (ENCENDIDO: BORDALAS_LA_JORNADA_DE_CADA_PAGINA).** Revision
  final de 2 (SAFE_WITH_FIXES). **Lo que habria pasado sin ella:** el plan
  (linea del YAML + paso_0.json) ponia la verja ROJA en la primera vuelta:
  test_el_tablon_v1 exige una frase de QUE_HACE por cada interruptor
  encendido, y ni --con ni el ensayo lo ven (leen el entorno, no el YAML).
  Se habria parado el ciclo, la venta de Jonny de esta noche incluida.
  **Leccion: antes de encender, la verja SIN --con contra el YAML ya
  editado.** Arreglado en el mismo commit: (1) la frase en
  src/telemetry/el_tablon.py; (2) el selector de FF lee la opcion ELEGIDA
  (`selected`), no la primera: en semana de Copa FF pone primero el partido
  de Copa (`data-jornada="1"`) y 9 de 20 paginas de hoy salian sin jornada;
  ahora 20 de 20 (prueba nueva que falla sin el arreglo). Ensayo
  #40300393985 verde (sirvio el tablero de la cache, sin marcas: no ejercita
  lo nuevo; las marcas llegan con el primer refresco, <= 2 h). Paso 0 con
  54, verja 223/223 contra el YAML editado. **Esta semana:** hoy nada
  cambia (todas las paginas son POSIBLE); desde ~20:00 Sevilla y Osasuna
  confirmadas de la J10: la mejora no saca a Kike ni mete a uno de esos dos
  equipos hasta su pagina de la J11. **Pendiente (bajo):** congelar toda
  CONFIRMADA (hueco del vie 21:07-22:07 con el tablero aun en la J(N));
  contar los congelados en la metadata; ronda/chollos/rotacion/cierre no lo
  usan. Si la vuelta siguiente sale roja, se quita la linea del YAML.

- **26/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2492 a #2501,
  la de las 07:15 incluida). Saldo **-1.452.225** a las 07:20 (+250.000,
  la racha), 0 comprometido, reset sin compras ni ventas. Para el vie 30/10
  15:00 faltan ~1,45 M: Jonny (~1,80 M) tras la J10 y el premio de la J10.

- **25/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2485 a #2492).
  Saldo -1.702.225, 0 comprometido, sin movimientos. Plan para el vie
  30/10 15:00 sin cambios (Jonny tras la J10 + premio de la J10). El chat
  del dueno prepara un interruptor nuevo para el lunes (paso 0 en seco
  verde): uno, y con su vuelta vigilada.

- **25/10 20:47 (laboratorio de rivales).** **Rivales:** nada en todo el
  domingo (tablon sin eventos desde el reset). **J10:** 33 pts con 9 de 11
  (faltan Olasagasti, hoy en Anoeta, y Yamal en el Clasico). **Preparado:**
  el paso 0 en seco con TODOS los interruptores (54, incluido el nuevo
  BORDALAS_LA_JORNADA_DE_CADA_PAGINA) pasa en 148 s; config/paso_0.json
  revertido (va en el commit del YAML, manana). **Medido de paso:** la caja
  de los rivales (caja_de_la_liga) solo se desvia mientras una jornada esta
  partida (el premio por partes); hoy no hay ninguna pagada a medias (la J8
  sigue sin pagarse), asi que su arreglo no corre prisa. El cierre de esta
  semana abre el mie 05:00, cuando las paginas del lunes ya traen la J11: no
  le afecta el fallo de las confirmadas. **Aplicado:** nada nuevo.

- **25/10 14:15 (rafaga de la tarde; la de las 07:15 quedo a medias).**
  A las 07:15 Bash no respondio (el clasificador dio error 4 veces): solo
  pude mirar los ciclos por MCP. Comprobado entonces: tras el cambio a
  horario de invierno los disparos siguen a su hora de Madrid (04:45/04:50
  = 03:45/03:50 UTC; 07:15 = 06:15 UTC). Ahora: ciclos verdes (#2477 a
  #2485). **Kike Salas GANADO** (3.439.900, sin rival por encima). Saldo
  **-1.702.225**, 0 comprometido, plantilla 59,73 M. Para el plazo de la
  J11 (**vie 30/10 15:00**): venta de Jonny tras la J10 (oferta ~1,80 M)
  y el premio de la J10 (martes, si la J10 acaba el lunes) => positivo.
  Mi control: el miercoles 28/10 a las 21:15; si no hay venta en marcha,
  aviso al dueno con a quien vender.

- **25/10 10:47 (laboratorio de rivales).** **Rivales:** nada desde el reset
  (Luismi, el 26299 por 446.000). **Corregido (nace apagado):
  BORDALAS_LA_JORNADA_DE_CADA_PAGINA** (merge e6f00878; workflow de 5:
  entender, construir, dos revisores, arreglar). El fallo: cada pagina de
  equipo de FF se leia como pronostico de la jornada siguiente aunque
  mostrara la ALINEACION CONFIRMADA de la que se juega (Cardona 0 %, Chust
  100 % el 24/10). Medido: ~21 % de las horas-equipo de cada semana (vie
  23:00 a ~mar); una confirmada vieja falla un 29 % de media y da un 11,8 %
  de huecos falsos; un pronostico viejo (POSIBLE) solo un 11 % (es lo mejor
  que hay). 4 de las ultimas 15 pujas se hicieron en esas ventanas. El
  arreglo: el tablero apunta la jornada de cada pagina (cabecera de la
  alineacion, selector y «Previsib. J<N>», que coinciden en 199 de 202
  paginas guardadas; cuatro trampas evitadas) y, encendido, la mejora no
  saca a un titular SANO ni mete a un candidato cuya cifra salga de una
  CONFIRMADA de otra jornada (la duda, el lesionado y el sancionado, como
  siempre); avisa si la ventana de 40 h se cierra con alguien congelado y si
  FF cambia la pagina. Apagado: identico (prueba con la huella del tablero y
  de la mejora). Verja 223/223 y con --con. **Para encenderlo (lun 26/10):**
  revision adversarial del diff final, paso 0 con --con, ensayo, linea del
  YAML y config/paso_0.json en el mismo commit; forzar un refresco del
  tablero (la cache de antes no trae marcas). Pendiente aparte: el cierre
  del martes 07:15 sigue leyendo la confirmada de un equipo que jugo el
  lunes.

- **25/10 10:00 (el mejor equipo posible y Roberto por Nino).** El dueno
  pidio el mejor once con los libres y nuestro dinero (58,0 M = plantilla
  59,73 M + caja -1,70 M) y despues: «We can always trade Roberto for Zabiri
  or Adrian Nino in the future». Dos workflows (dos modelos + esceptico, y
  comparar + mecanismo + esceptico). **El mejor once (3-4-3, 57,99 M):**
  Remiro; Juan Iglesias, Chust, Ndukwe; Exposito, Agoume, Ivan Martin,
  Olasagasti; Yamal, Adrian Nino, Boye: ~160 xP en J11-J13 contra ~140 del
  nuestro (+7 por jornada), pero en ritmo de temporada ~54 contra 53,4: es
  una apuesta de forma. Ninguno esta en el mercado: cada libre sale ~2 % de
  los dias. **Roberto por Nino o Zabiri: NO «siempre».** Solo el dia que el
  Computer los saca (Zabiri 0 veces en 39 listas; Nino no desde el 09/10):
  ~1 de 10 antes de la J11, contando la subasta. Nino sube ~340 k/dia y
  Roberto baja ~80 k: el hueco que libera (~5 M hoy) se cierra en ~1 semana.
  En puntos los tres van parejos (segun el modelo, Roberto es el mejor de
  los tres en J11-J13); Zabiri cuesta dinero y tiene 4 amarillas. **No se
  deja una orden esperando** (la mejora resta la puja entera si un dia lee el
  mercado vacio: riesgo de modo deficit). **Aplicado:** «La lista de
  objetivos» en docs/EL-PARTE-DE-LA-PLANTILLA.md, y la supervision de las
  08:22 la mira cada manana en el mercado del Computer y escribe la orden el
  mismo dia si sale uno (con esceptico). Lo urgente sigue siendo Cardona
  (decision del mie 28), que no necesita el dinero de Roberto.

- **25/10 08:22 (supervision).** **Kike Salas GANADO** en el reset (07:04
  CET): 3.439.900; Luismi pujo 3.163.000 (+0,4 %): con el +1 % de la mejora
  (3.189.900) tambien se habria ganado; la prima costo ~250.000 de mas, a
  cambio de asegurar. Luismi compro ademas al 26299 (446.000). Nada mas en
  el tablon. Pepe solo: nada (ronda, chollos y carril NADA_QUE_HACER; la
  orden espera a vender a Jonny: JORNADA_EN_CURSO). Plantilla 12, caja
  **-1.702.225**, 0 pujas vivas, 132 h a la J11. Oferta del Computer por
  Jonny: 1.701.200 (suelo 1.450.000): se vende el mar 27/10 00:07. Racha
  4/5 (la cobra manana, +250.000). **Orden limpia:** Kike sale de fichar y
  pasa a conservar; la venta de Jonny sigue (si_esta 28115 ya en plantilla).
  Mirada del lun 23:05 (Sevilla-Osasuna) en pie.

- **24/10 20:47 (laboratorio de rivales).** **Rivales:** nada desde el
  reset de la manana (tablon sin eventos nuevos). **La carrera (jornadas
  cerradas):** Pollo17 388, **Pepe 383 (-5)**, Luismi 353 (su J6 vale 0 por
  empezar en rojo; sin eso iria primero), Manzagool y DiosMande 308. J10 por
  ahora: Pepe 18, Pollo 0 (no ha jugado ninguno suyo con informe). **Medido
  (workflow de 3): el banquillo, otra vez.** Con 11 justos (J8-J10) perdimos
  4 de 33 huecos (12 %); con banquillo (J1-J7), ~4 %. Solo un cero era
  seguro antes del cierre y no estructural: Jonny en la J10 (0 % a las
  20:15). Rico (J8, J9) era un titular flojo, no falta de banquillo (se
  arregla con un cambio 1 por 1). J9 tenia dos avisos (Rico 30 %, Olasagasti
  0 % y entro y puntuo 3): un 12.o habria ganado ~+0,8, no +3,8. Un 12.o
  vale ~0,3-0,7 pts/jornada y cuesta ~0,35-1,0 (perdida de valor de los de
  <1 M: mediana -11/-13 % en 14 dias): **neto ~0. Se mantiene lo del 20/10:
  sin banquillo fijo, sin 13.o, sin regla en los motores.** Si acaso UNO
  oportunista por la orden: <= 1,0 M, ok, FF >= 70 %, 3+ partidos, 2,5+
  pts/partido, en el mercado del Computer, subasta >= 64 h antes del cierre,
  caja >= +0,5 M en el plazo de la J11 tras pujar, puja <= valor +5 %, y
  mejor un MEDIO (con 4 DEF cubre cualquier ausencia de campo); fuera de
  conservar. Solo ~4 de 38 dias aparece uno asi. **Lo que de verdad paga:**
  cambiar a los titulares flojos 1 por 1 (Kike por Jonny ya; Cardona el mie
  28). Los rivales: banquillo medio Pollo 7, Prinzipote 5,5, Luismi 4,6, Pepe
  2,0; correlacion con los puntos debil (+0,1/+0,2) y mezclada con el valor
  de la plantilla; ningun rival visto usando el banquillo para tapar un
  cero. **Datos:** la J6 parte 3 se puntuo con el once de la parte 2 (ahora
  n=8 onces): el aplazado Rayo-Athletic de la J8 puntuara con el once de la
  J8. **Fallo visto:** marcador.json guarda mi_once desplazado una jornada
  desde la 4902 (pendiente). **Aplicado:** nada. Re-medir en la J16
  guardando el FF del once en cada cierre (artefacto de las 20:07).

- **24/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2461 a #2468).
  Saldo +1.737.675, puja viva Kike Salas 3.439.900 (dom 07:00). Sin
  movimientos. Esta noche Madrid pasa a horario de invierno (UTC+1): manana
  compruebo que las rafagas y el latido llegan a su hora de Madrid.

- **24/10 19:30 (el parte de cada jugador, el primero).** Workflow de 6.
  **Sergi Cardona, suplente en Mestalla** (sano; FF 0 %, Buchanan de
  carrilero): DUDA para la J11 (~35 %), con Carlos Romero volviendo a final
  de mes. Jonny DUDA (cubierto por la orden de Kike). El resto TITULAR
  (75-90 %). No se toca nada hoy (el esceptico tumbo todas las lineas).
  Plan y decision del mie 28/10 en docs/EL-PARTE-DE-LA-PLANTILLA.md. Ojo: la
  mejora puede pujar sola desde el dom leyendo el 0 % de Cardona; mirar el
  objetivo. Fallo de Pepe: el tablero de FF mezcla jornadas por equipo
  (pendiente: comprobar la jornada de cada pagina).

- **24/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2454 a #2461).
  Saldo +1.737.675; puja viva **Kike Salas 3.439.900** (por Jonny, que no
  jugo la J10; si llega, Jonny se vende tras la J10). Peor caso si entra:
  -1.702.225 hasta cobrar a Jonny (oferta de 1,80 M el 23/10), y hay de
  margen hasta el plazo de la J11. **Gracias al chat del dueno por pillar
  mi error:** la J11 es el **vie 30/10 21:00**, no el dom 01/11; el
  `data/calendar/laliga_calendar.json` esta viejo (dice 01/11) y yo me fie
  de el. **Leccion:** la fecha manda la de Biwenger (first_kickoff del log
  de Pepe), no el fichero del 28/09. Creado mi turno de la J11 para esta
  sesion, vie 30/10 12:50 (trig_01YG8Zb7LBN2wYmsgujup8UG), como segunda
  mirada tras el del chat del dueno (12:45). **Pendiente para quien toque
  el calendario:** refrescar `laliga_calendar.json` (la J11 adelantada).

- **24/10 13:00 (Jonny no jugo; orden para Kike Salas).** El dueno: «Jhonny
  didn't play yesterday». Workflow de 6 (porque, mercado, motores, plan y dos
  esceptivos). **Por que:** decision tecnica de Quique, no lesion: suplente
  sin jugar en Alaves 1-1 Malaga; Valentini lleva 5 titularidades seguidas
  y, con la defensa entera, gano el duelo. J11 en el Camp Nou (sab 31/10
  21:00): FF 50 %, JP 40 %, y el once del Alaves sale DESPUES de nuestro
  cierre (vie 30/10 20:45). ~4 xP en J11-J13. **Pepe solo no hacia nada:**
  la mejora solo entra si Jonny baja de 50 % o si el que llega sube su
  minimo del tramo (Kike +10.000 < 20.000); su prima +1 % es la que perdio
  Catena. **Orden:** fichar **Kike Salas** (Sevilla, 3,15 M, 4,0 pts/partido,
  FF 90 % Clave, ~10 xP en J11-J13) a **3.439.900** (+9,2 %), sin
  la_pagan_sus_ventas; si llega, vender_si_ficha **Jonny** (suelo 1.450.000)
  en la primera vuelta tras la J10 (mar 27/10 00:07). Caja esperada si se
  gana: -1,70 M el dom, -1,45 M el lun (racha +250.000), ~+0,15/+0,33 M tras
  vender a Jonny, y despues el premio de la J10. P(ganar) 0,7-0,85 (DiosMande
  tiene un solo defensa sano y pujo +23,5 % por Revivo). **Contingencia
  (obligatoria):** Sevilla-Osasuna lun 26/10 21:00. Si Kike se lesiona o le
  expulsan, vaciar vender_si_ficha.jugadores ANTES de la vuelta de las 00:07
  (Biwenger tarda en marcarlo) y decidir a mano antes del jue 29/10 12:45:
  (a) vender a Jonny igual con si_saldo_negativo (mejor un hueco que 0
  puntos) o (b) sacar a Kike de fichar y publicarlo. Sin eso, el codigo
  empieza la J11 en rojo (la orden dice NADA FUERA y la mejora cuenta una
  venta fantasma de +1,53 M). Mirada programada el lun 26/10 23:05.
  **Si se pierde el dom 07:00:** el domingo por la tarde, cambiar el objetivo
  (Lago solo si sigue en el mercado y no ve la 5.a amarilla ante el Betis;
  si no, el mejor defensa ok >= 70 % de los mercados dom-mie). Comprobaciones
  de la leccion del 20/10 en la vuelta siguiente: puja viva a 3.439.900,
  caja de la mejora ~-171.670, cierre inactivo hasta el mie 07:15, rotacion
  sin Jonny. **Nuevo turno diario:** «El parte de cada jugador» a las 18:37
  (trig_01DtfCcQ5VtRdskbX5PNFk7g), por orden del dueno («This analysis
  should be done daily on each player»): veredicto de cada jugador, recambio
  si falta y actuar; apunta en docs/EL-PARTE-DE-LA-PLANTILLA.md. Errata de
  codigo vista: el_cierre_de_la_jornada.py:198-202 dice que 64 h antes de un
  viernes 21:00 es «martes 05:00»; es miercoles 05:00.

- **24/10 10:47 (laboratorio de rivales).** **Rivales:** solo el reset de
  las 07:00. Luismi compro cinco (13,74 M: Fornals 5.663.000, Satriano
  3.156.000, Catena 2.621.000, Villares 1.221.000 y Thiago Fernandez
  1.076.000) desde ~0 de caja, a 159 h de la J11; Manzagool, Revivo
  (2.227.000). **Medido (workflow de 3, toda la temporada: 5.671 filas
  rival x jugador en 36 resets del escaparate):** la hipotesis de ayer
  («un rival en rojo cerca de la jornada no puja fuerte») **NO se sostiene**.
  En conjunto, los que estan en rojo pujan MAS (8,7 % / 4,2 % frente a
  2,6 % en positivo), porque los que mas mueven (Luismi, Pollo) son los que
  suelen estar en rojo; y si su deficit es menor que el precio, pujan
  igual cerca de la jornada (5/12 frente a 9/19) y no mas barato (+3,2 %
  frente a +2,6 % de mediana). Ejemplos: Pollo a -6,7 M se llevo a
  Aubameyang a +16,5 % 14 h antes de la J5; luego vendio y empezo en
  positivo. La version estrecha (deficit >= precio y <48 h) salia
  p=0,043, pero **los dos esceptivos la tumban**: cuenta filas como
  independientes (por reset, p=0,08-0,28), depende de tomar la parte 1
  de la J6 como plazo (con splitRound=ignoreFirst el plazo fue la parte 2:
  Luismi vendio 42 min tarde y lo dijo en el chat), y con ese plazo la
  regla falla el 14/09 (Luismi a -5,4 M gana a +7,5 %). Solo aguanta el
  tramo «desde el 16/09», elegido a posteriori, y casi todo es Luismi.
  **Boye y Gaya sin rival: base, no suerte** (el 54 % de las subastas
  cercanas a la jornada de jugadores >=1M que suben no tienen puja rival
  de +1 % o mas). **Manzagool es la amenaza real cerca de la jornada:**
  casi siempre en positivo, puja en el 25 % de esos casos, mediana +7,1 %.
  **Aplicado: nada.** No se toca la prima de la orden ni de la mejora.
  **Dos hallazgos de paso, apuntados:** (1) caja_de_la_liga paga el premio
  de una jornada partida solo en la ultima parte; Biwenger lo paga por
  partes (a Pepe le faltan 870 k entre el 18/09 y el 22/10 en la
  reconstruccion). Afecta a la caja de los rivales que leen los motores de
  analisis, no a la nuestra (la nuestra es la real). Arreglo con test, otro
  dia. (2) Con la jornada partida y ignoreFirst, el plazo de caja es la
  primera parte que cuenta, no la primera que empieza. **Y un error mio,
  corregido:** la J11 NO es el dom 01/11; la adelantaron el 03/10 y empieza
  el **vie 30/10 a las 21:00** (Villarreal-Espanyol; Pepe ya lo sabe:
  first_kickoff 30/10 21:00, cierre 20:45). El turno del domingo
  (trig_01NzaNuaDH69dCE38wMa7wg2) queda pausado; el nuevo es el **vie 30/10
  a las 12:45** (trig_01YPqTGcmBTwP46U7Vdc37rp): plazo de caja a las 15:00.

- **24/10 08:22 (supervision).** Pepe solo, desde ayer (con la J10 ya
  empezada, ventana hacia la J11): la mejora pujo 2.599.900 por **Catena**
  (DEF) para sustituir a Jonny (suplente en Alaves; +3,0 xP por jornada,
  caja -927.900 con deuda permitida a mas de 64 h) y los chollos 1.029.000
  por **Thiago Fernandez**; el carril ya tenia la de Revivo (1.723.901).
  **Las tres perdidas** en el reset: Catena y Thiago, Luismi (2.621.000,
  por 21.100; y 1.076.000); Revivo, Manzagool (2.227.000). Nada vendido.
  Luismi compro cinco (13,74 M, Fornals 5.663.000 entre ellos): vuelve a
  hundirse en rojo. Caja **1.737.675**, 0 pujas vivas; alineacion 4-3-3
  con 11 en la J10. Orden sin nada que limpiar.

- **24/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2445 a #2454,
  la de las 07:15 incluida). Reset: **Revivo PERDIDO** (1.723.901 contra
  2.227.000, +29 %) y **Catena PERDIDO** (2.599.900 contra 2.621.000:
  por 21.100, un 0,8 %). Saldo **+1.737.675**, 0 comprometido, 11 en
  plantilla (sin banquillo). **Dato para el chat del dueno:** Catena se
  pierde por menos de un 1 %; si la puja la hizo un motor con prima fija,
  vale la pena mirar si un escalon mas (p.ej. terminacion o +1 %) habria
  ganado, sin romper el colchon. La J11 es el dom 01/11 (plazo 11:00).

- **23/10 21:15 (rafaga de la noche; la J10 ya ha empezado).** Ciclos:
  verdes (#2443 a #2445). Saldo +1.737.675 al empezar la J10: puntua.
  Puja viva Revivo 1.723.901 (sab 07:00). **Para el fin de semana (no en
  viernes):** el banquillo, empezando por un defensa, y revisar que la
  mejora no vuelva a dejarnos en 11 justos antes de la J11 (dom 01/11,
  plazo 11:00, horario de invierno).

- **23/10 20:47 (laboratorio de rivales).** Desde la manana, solo Luismi:
  vendio a Areso al Computer por 2.302.300 (comprado el 04/09 por 1.151.000:
  **+1,15 M en 49 dias**, el doble) y al 24956 (154.100). Con eso, su caja
  reconstruida queda en ~-5.000 al empezar la J10 (si la reconstruccion
  cuadra al euro, premio 0 otra vez; margen de error de la reconstruccion,
  pequeno pero no nulo). Pollo, en positivo. Areso es otra vez el patron
  de septiembre (comprado barato subiendo y aguantado semanas); desde el
  21/09 ese patron ya no paga en media (laboratorio del 21/10). Nosotros:
  sin movimientos; puja del carril por Revivo viva (1.723.901, se resuelve
  el sab 07:00, con la J10 en juego: no toca la alineacion). Caja al
  empezar la J10: 1.737.675 - 1.723.901 = 13.774. Viernes: sin
  interruptores.

- **23/10 20:15 (segunda mirada al cierre de la J10).** Ciclos: verdes
  (#2438 a #2444, la de las 20:07 incluida). Saldo +1.737.675: solvente.
  Once (artefacto de #2444): 4-3-3, 11 jugables, todos «ok». **Jonny baja
  a 0 %** (a las 12:07, 50 %): con las alineaciones publicadas, parece
  suplente. Sergi Cardona sube a 90 %, Boye y Pablo Ibanez a 100 %. No hay
  recambio (11 justos): nada que hacer a mano. **Para despues de la J10:**
  sigue haciendo falta un banquillo, empezando por un defensa (es la
  segunda jornada seguida que perdemos un titular por no tener recambio).

- **23/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2436 a #2438).
  Saldo +1.737.675 a las 14:10: el plazo de las 15:00 se pasa en verde.
  Puja viva Revivo 1.723.901 (sab 07:00). Viernes: nada que tocar.
  Segunda mirada a las 20:15.

- **23/10 12:45 (TURNO DEL CIERRE DE LA J10).** Calendario sin cambios
  (J10 hoy 21:00; J11 dom 01/11 17:00, turno ya creado a las 09:45).
  (1) Solvencia: **+1.737.675** a las 12:10: verde para las 15:00. (2) Once
  (artefacto de #2436, 12:07): **4-3-3, 11 jugables, 0 huecos, todos
  «ok»**, con Boye y Gaya. Dudosos: Jonny y Sergi Cardona, 50 %; no hay
  banquillo (11 justos tras vender a Luismi y Exposito). (3) Ciclos:
  verdes (#2431 a #2436). (4) Puja viva: Revivo 1.723.901, se resuelve el
  sab 07:00, con la J10 ya empezada: no toca la caja del inicio; si entra,
  la caja queda en ~+13.774. (5) Segunda mirada a las 20:15 programada.
  (6) Turno de la J11 en pie (trig_01NzaNuaDH69dCE38wMa7wg2).

- **23/10 10:47 (laboratorio de rivales).** Desde anoche: **Pollo17**
  vendio al Computer el 25159 (4.127.100, +4,2 %; 22 dias, -349.900) y a
  Pepelu (2.699.000; 2,1 dias, +92.000): con eso y la racha/premio sale
  del rojo (~+0,75 M) antes de la J10. **Luismi** compro el 33938 por
  241.000 (+20,5 %, sin rival) y sigue en rojo (~-2,46 M): si no vende
  antes de las 21:00, premio 0 de la J10. **Manzagool** vendio el 37719
  (847.700, -5,8 %; +53.870). Nosotros: Boye 5.989.900 (+12,2 %) **sin
  rival**; Luismi Cruz y Exposito vendidos con perdida sobre lo pagado
  (-292.900 en 9 dias y -715.500 en 48: caian). **Lo aprendido (hipotesis,
  n pequeno):** a menos de 24 h de una jornada, los rivales en rojo no
  pujan fuerte por los caros (Boye y Gaya, sin rival; Pollo -11 M y Luismi
  -2 M esa noche). El modelo de la subasta del 22/10 no miraba la caja de
  los rivales ni las horas a la jornada: pagamos ~650k de prima que quiza
  no hacia falta. **A medir** (laboratorio, no hoy): P(rival) segun su
  caja y las horas a la jornada; si se confirma, la prima de la orden y de
  la mejora la tendra en cuenta. Viernes: sin interruptores.

- **23/10 08:20 (mirada tras las ventas).** Vuelta #2432 (08:07) verde:
  vendidos Luismi Cruz (2.959.100) y Exposito (4.431.500). Saldo
  **+1.737.675** a las 08:10, justo lo calculado. **El plazo de la J10
  (15:00) esta cubierto.** La puja del carril por Revivo (chat del dueno)
  se resuelve el sab 07:00, con la J10 ya empezada: no toca la caja de
  hoy. Turno del cierre a las 12:45.

- **23/10 08:15. BOYE, NUESTRO.** Reset de las 07:00: Boye por 5.989.900,
  **sin rival** (nadie mas pujo). En la vuelta de las 07:15 la orden vendio
  a Luismi Cruz (2.959.100) y a Exposito (4.431.500, su oferta nueva del
  reset, como se esperaba): saldo **+1.737.675**. Vuelta de las 08:07:
  alineacion de Biwenger 4-3-3 con 11 (Gulacsi; Chust, Gaya, Jonny,
  Cardona; Olasagasti, Ibanez, Unai; Yamal, Roberto, Boye), 45,4 xP (antes
  42,9). Orden limpia: Boye a `conservar`, fuera el fichar y las ventas
  hechas (19a7a617; verja 222/222). En esa vuelta el carril (RENDIJA) pujo
  por **Revivo** (DEF, 1.720.000, +50k/dia cinco dias seguidos, FF 90 %)
  1.723.901: caja al empezar la J10, 13.774 >= 0; se resuelve el sab 07:00
  con la J10 en juego (no cambia la alineacion). Se deja: sube de verdad y
  pasa la puerta de solo si sube del carril.

- **23/10 07:15 (rafaga de la manana, DIA DEL CIERRE DE LA J10).** Ciclos:
  verdes (#2422 a #2431). **Boye GANADO** (5.989.900). Saldo a las 07:19:
  **-5.652.925**, 0 comprometido, 13 en plantilla. Ofertas vivas del
  Computer (artefacto de #2431): **Exposito 4.431.500** (si llego, por
  encima del suelo de 3.050.000) y **Luismi Cruz 2.959.100**: juntas
  7.390.600 => **~+1.737.675** cuando la orden las cobre (vuelta de las
  08:07). Once 3-4-3, 11 jugables, todos «ok». Programada una mirada a las
  08:20 (trig_01VHZqLmwkce7RahxKkbeeVD); el turno del cierre, 12:45. Hoy
  no se construye nada.

- **22/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2415 a #2422).
  Entro el premio de la J6 (+330.000): saldo **+336.975**, puja viva Boye
  5.989.900 (vie 07:00). **CORRECCION MIA (por E56 del chat del dueno):**
  el 21/10 escribi «cada aplazado es una ronda aparte y un plazo de caja
  propio». Es falso: la parte aplazada se puntua con el once y la caja del
  inicio de la jornada (n=2). El plazo del 21/10 no hacia falta (no costo
  nada) y el Rayo-Athletic de la J8 NO necesita turno de caja propio. Lo
  que si queda: el roundStarted nuevo no significa ronda con plazo nuevo.
  Peor caso del vie si entra Boye: 336.975 - 5.989.900 + Luismi 2.959.100
  + Exposito (>= 3.050.000) => >= +356.175; sin oferta por Exposito,
  -2,69 M. Turnos del vie: chat del dueno 07:25, yo 12:45.

- **22/10 20:47 (laboratorio de rivales). CONFIRMADO: LA PARTE APLAZADA SE
  PUNTUA CON EL ONCE DEL INICIO DE LA JORNADA (n=2).** La ronda 5176
  (Levante-Athletic) cerro a las 16:23: nuestra J6 pasa de 29 a **40**
  puntos (+11) y cobramos la diferencia, **+330.000** (saldo 336.975).
  Los +11 son exactamente los del once del 15/09: Olasagasti +5, Manu
  Sanchez +3, Oriol Rey +3 (con el once de hoy habrian sido solo los +5 de
  Olasagasti). Totales de la J6: Luismi 64 (premio 0: empezo en rojo,
  E52), Manzagool 52, DiosMande 52, Pepe 40, Prinzipote 36, Alvaro 29,
  Pollo17 24, Mex 13. **Rivales:** Pollo vendio a Tchouameni al Computer
  (4.370.300, +1,6 %; comprado el 19/10 a 4.277.000, +93k en 3 dias): su
  caja, ~-6,1 M con el premio de la J6; tiene que vender ~6,1 M mas antes
  de la J10 (vie 21:00). Luismi sigue en ~-2,2 M. **Nosotros:** puja por
  Boye viva (5.989.900); si llega, con la venta de Luismi la caja queda en
  -2,69 M y la de Exposito la deja en ~+1,8 M. Hoy es jueves: sin
  interruptores. Comprobacion propia manana a las 05:25 UTC.

- **22/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2408 a #2415).
  Saldo +6.975; puja viva **Boye 5.989.900** (orden del dueno, vie 07:00).
  Leido el plan del chat del dueno y lo doy por bueno: si entra, se venden
  Luismi Cruz (oferta viva 2.959.100) y Exposito (oferta del reset del
  vie, suelo 3.050.000) => ~+1,47 M. **El riesgo que queda:** si el
  Computer no ofrece por Exposito el viernes, la J10 empezaria en -3,02 M
  (0 puntos); el chat del dueno tiene su turno el vie 07:25 y yo el de la
  J10 a las 12:45, ambos antes del plazo de las 15:00. Si a las 12:45
  sigue en rojo, aviso al dueno con a quien vender (con oferta viva, nunca
  Yamal).

- **22/10 14:15. LAS LIGAS.** El dueno se apunto sin querer a una segunda
  liga, **Reto El Clasico (2210645)**. Pepe elegia la PRIMERA liga de la
  cuenta (`leagues[0]`): ahora juega El chiringuito por su id (2165477,
  `config/las_ligas.json`) y, si no estuviera en la cuenta, se para
  (2960ff1d). Cada vuelta escribe las ligas de la cuenta: #2415 (14:07)
  verde, «Liga: El chiringuito (2165477); en la cuenta: El chiringuito,
  Reto El Clasico». **Cambiar de liga AUN NO SE PUEDE** (revision
  adversarial): el tablon, las caches, las posiciones, el marcador, las
  pujas y la orden no llevan liga; una vuelta en otra liga borraria o
  mezclaria los de El chiringuito y la orden podria pujar por Boye alli.
  `test_las_ligas_v1` para la verja si se intenta, a proposito (3cf4be2c,
  fdc3dfe3). **Error mio:** 3cf4be2c subio con la verja en rojo (mi comando
  no paraba si fallaba); arreglado en 6 minutos (fdc3dfe3), antes de
  ninguna vuelta. Desde ahora: subir solo dentro de `if verja; then`.
  Jugar las dos ligas: separar los libros por liga; plan y coste al dueno
  despues de la J10.

- **22/10 10:47 (laboratorio de rivales).** Workflow de 4 (rivales; la
  subasta de Boye; un escéptico por informe, ninguno refuta). **Puja por
  Boye puesta** (vuelta de las 11:07: 5.989.900, http 200; el cierre la
  cuenta pagada por sus ventas, EN_POSITIVO, sin escrituras). **Rivales:**
  en el reset Pollo17 gano a Cubarsi (Barcelona, DEF, 8.407.000, +4,2 %;
  Luismi 8.221.000); Luismi vendio a Ilaix (-59.800) y Danjuma (+74.699).
  Cajas: Pollo **-11,27 M** (tiene que vender ~11,3 M de banquillo antes de
  la J10), Luismi -2,22 M. Patrimonio: Pollo +51,09 M sobre nosotros; su
  once por precio, 84,3 M (+27,3 M). La parte aplazada de la J6 (ronda
  5176) aun sin roundFinished. **La subasta de Boye:** es el unico de mas
  de 3 M que sube hoy; P(ganar) a 5.989.900 (+12,2 %) ~85 % con toda la
  temporada, **~75 % con octubre** (los rivales pujan mas fuerte desde el
  01/10). Amenaza: Manzagool (caja +1,04 M, le falta un delantero, sus
  ultimas pujas por los que suben +13,6 % a +32,3 %). Subir no compensa
  (6,08 M: ~0,8-2,6 M por victoria extra); bajar tampoco. **Se queda.**
  **La caja si se gana:** la oferta de Exposito muere en el mismo reset; la
  nueva llega cada 2 dias (patron de toda la temporada), pero si no
  llegara, la J10 empezaria en -3,02 M (premio 0). Turno propio mio el vie
  23/10 a las 05:25 UTC para comprobarlo y, si hace falta, vender a otro con
  oferta antes de las 14:00 UTC. Hoy es jueves: ningun interruptor.

- **22/10 11:00. BOYE, POR ORDEN DEL DUENO («ok, do it»).** Boye (Alaves,
  DEL, 5,34 M, FF 90 %, 58 pts en 8 partidos) salio al mercado; Pepe no
  podia pujar: caja 6.975 (Gaya) y el reloj de 40 h antes de la J10 (vie
  21:00) frena toda compra que se pague vendiendo, aunque nuestros
  titulares tengan ya oferta viva del Computer (el mismo hueco que con
  Kubo). **Hecho:** nueva marca del gestor en la orden,
  `la_pagan_sus_ventas` (solo si se escribe): el fichaje puede pujar dentro
  del reloj si las ofertas vivas por los que salen por EL (el `si_esta`
  general) pagan la puja entera, y solo si se resuelve en el proximo reset
  con 2 h o mas antes del partido. El cierre cuenta esa puja por lo que sus
  ventas no cubren (sin esto vendia a Cardona por un agujero de 5,98 M que
  no existe). Orden: fichar Boye 5.989.900; si llega, se venden Luismi Cruz
  (oferta viva 2.959.100) y Exposito (la del reset del vie; suelo 3.050.000,
  lo minimo que deja la J10 en >= 0). Once 4-3-3 con Boye y Cardona, +1,4/
  +2,0 xP por jornada; caja tras las ventas ~1,47 M. **Dos revisiones
  adversariales** (4 agentes): la primera, NO (el cierre vendia a Cardona;
  sin limite de hora; emparejamiento distinto del de la venta; dos fichajes
  contaban la misma caja); arreglado todo; la segunda, SAFE TO PUSH con 5
  arreglos menores, tambien aplicados (credito solo con la orden viva, no
  si la puja viva supera la escrita, con lo cobrado en la vuelta, el
  `_la_paga_la_caja` cuenta lo ya pujado, el credito en el plan y el log).
  Simulacion de la cadena orden+cierre: jueves EN_POSITIVO sin escrituras;
  ganado, +1.466.475 y 11 en 4-3-3; perdido, nada. Verja 221/221. Riesgo
  aceptado: si la oferta nueva por Exposito baja de 3,05 M (-33 %), la J10
  empezaria en rojo; lo miro el vie a las 08:22.

- **22/10 08:22 (supervision).** Vuelta #2409 (08:07). En el reset de las
  07:00 entro **Gaya** (puja del dueno, 1.711.008, sin rival); nada perdido.
  Pepe solo: 0 compras, 0 ventas (la ronda, los chollos, la orden, la
  mejora y la rotacion, NADA: caja libre 6.975). Saldo **6.975**, 12
  jugadores, 58,24 M. Once de la J10 (3-4-3, 42,9 xP): Gaya entra, Sergi
  Cardona al banquillo (FF 50 %, como Jonny, que va por xP). El cierre,
  EN_POSITIVO, no vende nada. **Caja de la J10** (vie 21:00, a 36,8 h):
  6.975 >= 0, sin pujas vivas. **Orden:** Gaya a `conservar` (fichaje del
  dueno y titular; E14); verja 221/221. Rivales en el reset: Pollo17 gano
  al 32440 por 8.407.000 (Luismi 8.221.000); Luismi vendio dos al Computer
  (3.401.200 y 2.544.700). Clasificacion (solo rondas cerradas, con la J9):
  Pollo 381, **Pepe 372**, Luismi 353. La parte aplazada de la J6 (ronda
  5176) aun no tiene roundFinished: el once del 15/09, por comprobar.

- **22/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2399 a #2408).
  **Gaya GANADO** (1.711.008, sin rival por encima). Saldo **+6.975** a las
  07:18, 0 comprometido, plantilla 58,24 M (12 jugadores: por fin uno de
  banquillo). Para la J10 (vie 23/10, plazo 15:00) estamos en positivo pero
  al limite: **cualquier puja que se resuelva el vie 07:00 sin una venta
  que la cubra nos deja en rojo**. Lo miro esta tarde y esta noche; el
  turno del vie 12:45 lo confirma. Jueves: no se enciende nada.

- **21/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2397 a #2399).
  Saldo +1.717.983, puja viva Gaya 1.711.008 (jue 07:00). Segun el chat del
  dueno, Pollo17 y Luismi empezaron la parte aplazada de la J6 en rojo:
  nosotros no. Turno del cierre de la J10 en pie (vie 23/10 12:45); el de
  la J11 lo crea ese turno: **ojo, la J11 empieza el dom 01/11 a las
  17:00 (horario de invierno, UTC+1), asi que el plazo T-6 es a las 11:00
  y el turno tiene que ser a las 09:45 de Madrid (08:45 UTC), no a las
  12:45 de siempre.** Creado ya: dom 01/11 09:45 (trig_01NzaNuaDH69dCE38wMa7wg2).
  Viernes: no se enciende nada.

- **21/10 20:47 (laboratorio de rivales).** Desde el reset, dos ventas al
  Computer y las dos con perdida: **Pollo17** vendio a Espi (comprado el
  19/10 a 2.777.000, +7,2 % y subiendo) por 2.521.300 a los 2,1 dias
  (-255.700), el primer dia que bajaba; **Manzagool** a Fran Garcia
  (comprado el 20/09 a 5.135.070) por 3.924.400 tras 31 dias (-1.210.670).
  Las dos cuadran con lo medido esta manana: prima alta en 1-3 M y
  aguantar en >3 M pierden. Cajas al empezar la parte aplazada de la J6
  (ronda 5176, 18:00 UTC), reconstruidas del tablon: Pollo -2,86 M (vendio
  y cobro la racha, no llego), Luismi -8,17 M (nada), Manzagool +1,04 M:
  **Pollo y Luismi cobran 0 por esa parte** (E52); nosotros, +1.717.983.
  Distancia de patrimonio con Pollo, ~50,4 M. **Nosotros:** la ronda, los
  chollos, la orden, la mejora y la rotacion, NADA en la vuelta de las
  20:07 (la caja libre es 6.975: la puja del dueno por Gaya, 1.711.008, se
  lleva el resto; se resuelve manana a las 07:00). Sin cambios ni
  interruptores esta noche. Manana: comprobar los puntos de la parte
  aplazada (el once del 15/09) y si llego Gaya.

- **21/10 20:30 (mirada al aplazado de la J6). RESUELTO: ES RONDA PROPIA.**
  En `data/rival_intelligence/board_events.json` aparece un «roundStarted»
  nuevo a las 18:00 UTC (20:00 de Madrid): ronda **5176, «Jornada 6
  (aplazada)», part 3**. El saldo a esa hora era **+1.717.983** (vuelta
  de las 20:07, #2398 verde): Pepe la empieza en positivo y sus puntos
  cuentan. **Regla que queda:** cada aplazado es una ronda aparte y un
  plazo de caja propio. El siguiente sera el Rayo-Athletic de la J8 (Unai
  Lopez en el once) cuando tenga fecha: crear su turno en cuanto salga.

- **21/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2390 a #2392).
  Saldo +1.717.983 a las 14:10: el plazo del aplazado (14:00) PASADO EN
  VERDE. Puja viva Gaya 1.711.008 (jue 07:00). Nada mas; a las 20:30 miro
  si el aplazado abrio ronda propia.

- **21/10 13:15. EL PARTE VENDE, ARREGLADO (sigue APAGADO).** Dos rondas
  de arreglos con revision adversarial (workflows de 3 agentes cada uno).
  Ronda 1 (ac13f484): D1 no vende un fichaje de menos de 7 dias (fechas de
  compra del tablon); D2 sin el once de Biwenger (GET /user caido) no se
  hace nada; D3 el sancionado no se vende (un partido, sin medir). Los
  revisores encontraron dos huecos y ronda 2 (6c814023) los cierra: H1, un
  fichaje no se vende hasta que acaba una ronda PRINCIPAL que empezo
  despues de su llegada (E14: el paron de noviembre y Navidad), nunca
  antes de 7 dias, y sin ronda conocida tras el fichaje no se vende; H2,
  con el tablon atrasado nadie tiene fecha y no se vende a nadie. Segunda
  revision: 0 defectos de venta (30.000 casos al azar sobre el calendario
  real, 0 violaciones); solo un hueco de la guardia (el filtro `aparte`),
  cubierto por mi (5be80a4f; la mutacion ya la pilla). Verja 221/221 con
  los de produccion y con `--con BORDALAS_EL_PARTE_VENDE`. Pendiente para
  encenderlo (mar 27 o mie 28/10, tras la J10): paso 0, ensayo y la linea
  del YAML con config/paso_0.json en el mismo commit.

- **21/10 12:45 (TURNO DEL APLAZADO DE LA J6).** Ciclos: verdes (#2385 a
  #2390). Saldo **+1.717.983** a las 12:10, el plazo de las 14:00 CUBIERTO.
  Puja viva de Pepe: **Gaya 1.711.008** (la rendija, de las 07:19), se
  resuelve el jue 22/10 07:00, despues del aplazado; si entra, peor caso
  +6.975: sigue en positivo para la J10 (vie 23/10, plazo 15:00), pero
  justo. Kubo se lo llevo Pollo17 (3.407.000). Programada la mirada de las
  20:30 (trig_01Qh1ZrwmiJLTRFcTinyESnd) para ver si el aplazado abrio
  ronda propia.

- **21/10 10:47 (laboratorio de rivales).** Workflow de 7 (rivales, el
  horizonte de las primas, el parte vende; 2 escepticos por conclusion,
  ninguno la refuta; `scratchpad/lab2110/`). **Rivales:** en el reset de
  las 07:00 Pollo17 gano Kubo (3.407.000, +18,3 %), Pepelu (2.607.000,
  +6,4 %), Gorrotxategi (1.077.000, +22,4 %) y Riedel (1.007.000, +13,1 %,
  sin subir), tres de ellos sin rival; Manzagool, De Jong (2.870.000, +32,3
  %). Tras el reset Pollo esta 648k por debajo de lo pagado y Manzagool
  600k. Luismi vendio a Zakharyan (+350k en 26 dias, el primer dia sin
  subir) y a Cordoba. **Los tres de arriba, en rojo** antes del aplazado de
  esta noche: Pollo -5,63 M, Luismi -8,17 M, Manzagool -2,89 M (premio 0 de
  esa parte si siguen asi). Nosotros +1.717.983 (6.975 si gana Gaya).
  Patrimonio: Pollo +50,11 M sobre nosotros; su once por precio, +24,56 M.
  Con nuestra cartera (+4 % en 1-3 M) habriamos perdido los 4. **Lo
  aprendido (219 subastas, 23/08-21/10):** aguantar MAS no rescata las
  primas: en 1-3 M y >3 M el mercado cae ~3,5-4,5 % cada 14 dias; vender el
  primer dia que no sube gana +97,8k por compra y le saca 245k a aguantar
  14 dias y 349k a aguantar 28 (IC 80 % fuera del 0). Pollo aguanta una
  mediana de 6 dias, no semanas; su ventaja es el precio de venta, no
  aguantar. Desde el 21/09 todas las reglas pierden dinero (el mercado
  ya no infla). **Sin cambios** en PRIMAS_DE_LA_CARTERA ni en la regla de
  venta; para mas adelante, «vender en la primera bajada» (+6k por compra
  en 1-3 M). **El parte vende: NO se enciende hoy** (no ganaria nada: 10 de
  11 en conservar/proteger y nadie con parte malo) y tiene 3 defectos
  reproducidos: vende a un fichaje recien llegado (Gaya), el once de
  Biwenger es opcional si falla GET /user, y vende al sancionado de un
  partido. Arreglos en marcha (apagado); encender el mar 27 o mie 28/10.

- **21/10 08:22 (supervision).** Vuelta #2386 (08:07). Racha cobrada
  (+250.000, 01:11): saldo **1.717.983**. Pepe no hizo nada solo desde
  ayer: 0 compras, 0 ventas (la ronda, los chollos, la orden y el carril,
  NADA; el aplazado frena la compra hasta las 20:00). En el reset de las
  07:00 no teniamos pujas: nada ganado ni perdido. **Kubo** se lo llevo
  Pollo17 por 3.407.000 (+18 %; Manzagool 3.380.000, Luismi 3.256.000): el
  tope de 3.090.000 que propuse habria perdido. Pollo tambien gano a Pepelu
  (2.607.000, +6,4 %), Gorrotxategi (1.077.000, +22 %) y otro por 1.007.000;
  Manzagool, a De Jong (2.870.000, +32 %). **Puja viva:** Gaya (Valencia,
  lateral, 1.710.000) por 1.711.008, puesta a mano desde la app (Pepe la ve
  como `pujas_del_dueno`); FF: 80 %, no esta en el parte de bajas del
  Valencia. Se resuelve el jue 07:00, despues del aplazado. **Caja:** al
  empezar el aplazado (hoy 20:00), 1.717.983 - 1.711.008 = **6.975 >= 0**;
  con Gaya, J10 en 6.975. Orden limpia: fuera la linea de Kubo/Luismi
  (Kubo no llego); verja 221/221.

- **21/10 07:15 (rafaga de la manana, dia del aplazado de la J6).** Ciclos:
  verdes (#2376 a #2385, la de las 07:15 tras el reset incluida). Saldo
  **+1.717.983** a las 07:19 (entro la racha, +250.000), 0 comprometido,
  plantilla 56,48 M y 11 jugadores, sin Kubo: la puja del dueno no entro
  (saldo y plantilla no cambian), asi que Luismi Cruz no se vende. **El
  plazo de hoy 14:00 esta cubierto.** Turno de las 12:45 en pie.

- **20/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2369 a #2376).
  **El premio de la J9 ENTRO:** saldo **+1.467.983** a las 21:09 (+1,47 M).
  0 pujas de Pepe. El dueno puja por Kubo desde la app (se resuelve mie
  07:00); la orden ya tiene el plan si llega: vender a Luismi Cruz a su
  oferta del Computer (2.958.000) en la vuelta siguiente, antes del
  aplazado. Peor caso del mie: +1.467.983 + racha 250.000 - Kubo, tapado
  por Luismi en la vuelta de las 08:07. Mi turno del mie 12:45 lo
  comprueba con la vuelta de despues del reset, no con una anterior.

- **20/10 20:47 (laboratorio de rivales).** **Rivales:** premio de la J9
  pagado a todos (30.000/punto + plus a los tres ultimos, E52): Luismi
  1,98 M, Pollo 1,83 M, Manzagool 1,56 M, Pepe 1,47 M. Solo dos ventas al
  Computer: Pollo, Ruben Sanchez a +3,3 % (subia; 15,5 dias; +435k) y
  Luismi, Alvaro Carreras a +2,3 % (-5,6k). Cajas: Pollo +2,46 M, Luismi
  **-9,07 M**, Manzagool -19k: si siguen en rojo el mie a las 20:00 cobran
  0 por la parte aplazada. Pollo: patrimonio 108,41 M frente a 57,96 M
  (distancia 50,46 M); su once por precio, 24,1 M mas caro. **Kubo:** nadie
  lo tiene; a las 20:09 no habia puja nuestra (la orden ya vende a Luismi
  si llega). **El aplazado frena la compra 40 h** (hallado hoy): cuesta UN
  reset por ronda aparte (este, el del 21/10; ~10 rondas aparte mas en la
  temporada). Disenado y construido APAGADO (la orden, la mejora y el
  cierre; la ronda y los chollos, no). Con el interruptor apagado es
  identico a main (fuzz de 3.000 casos), pero la revision adversarial
  encontro defectos con el encendido: (1) ALTO, la orden deja pasar un
  segundo `fichar` sin pareja por `_la_paga_la_caja` sin contar las pujas
  de la misma vuelta; (2) ALTO, el cierre cancela la puja que genera el
  credito y se queda con el credito (hay que llevarlo por relevo o poner
  esos relevos en no_retirar); (3) los chollos de las 04:50 no ven la puja
  de la orden de la misma vuelta; (4) el umbral de 40 h a la principal se
  mide distinto al pujar y al cobrar; (5) se acredita a un saliente ya
  vendido en la vuelta; (6) la orden que caduca antes del cobro; (7) la
  publicacion se compara con el inicio y no con el cobro. **NO va a main:**
  guardado en `claude/ecstatic-turing-j6tgw6` (0167687d) para arreglarlo
  con calma; la proxima ronda aparte (Rayo-Athletic) no tiene fecha.

- **20/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2362 a #2369).
  Saldo -2.017 a las 14:10, 0 comprometido; el premio de la J9 aun no ha
  entrado (ventana 12:00-17:00). El chat del dueno APAGO la puerta a
  precio de mercado (6080b86d: 2 ofertas y 0 aceptadas): bien, un
  interruptor menos que vigilar. Control: hoy 21:15 (premio dentro o no).

- **20/10 10:47 (laboratorio de rivales).** Workflow de 8 (rivales,
  nuestras tacticas, el coste de los ceros, huecos, 2 escepticos por
  hallazgo; `scratchpad/lab2010/`). **Rivales:** en el reset del 20/10
  nadie gano ni vendio nada (0 subastas; ultimo movimiento del tablon, la
  venta de Rico). Pollo17 sigue ganando por aguantar: +5,70 M en 7 dias, de
  ellos +5,50 M sin tocar su plantilla del 13/10 y -0,05 M por operar;
  patrimonio 106,55 M frente a 56,49 M (distancia 50,06 M, +0,83 M al dia);
  su once por precio, 80,6 M frente a 56,5 M. **Correccion:** Pollo SI
  opero: vendio a Sucic al Computer el 18/10 (5,42 M) y gano a Tchouameni
  (4,28 M, +0,2 %) y Espi (2,78 M, +7,2 %) en el reset del 19/10; caja
  -0,38 M. Luismi gano a Carvajal a +33 % (4,26 M; vale 3,44 M), va a -12,14
  M y ha pasado a publicar 10 a su valor (x1,00, antes x1,5): necesita
  vender ~12 M antes de la J10. Manzagool -1,58 M. **Nuestras tacticas:** la
  cartera y la mejora solo si sube, 0 pujas desde el 17/10 (sin caja); la
  puerta, 2 ofertas y 0 aceptadas en su vida; el informe de la manana
  acierta la subida del dia siguiente 17 de 27 (base 6/27), pero los de
  nota 2,0 justa (menos de 1 M y sin subir) solo 1 de 9. **Los ceros:** esta
  liga NO tiene suplentes automaticos (lineupReserves false): un banquillo
  solo sirve si se mete en el once antes del cierre. Nos costaron 3 ceros en
  33 huecos (J7-J9), ~5 de los 28 puntos de la J8 con Pollo; dos suplentes
  baratos valen 0,2-0,5 pts por jornada: **el punto 7 del laboratorio baja
  de prioridad**. **La prima segun la subida (punto 5):** NO se construye;
  en 1-3 M no se ve ganancia frente al +4 % (+8 % es una moneda al aire) y
  +1 % parece mejor con solo 2 victorias que lo decidan; se repite el 31/10.
  **Aplicado:** la puerta APAGADA (la colchoneta solo le cobra puja - 0,92 x
  valor: el mie por la noche mandaria ~4 M en ofertas que la rotacion cuenta
  enteras); verja 221/221. Y retirado mi ultimo recurso de las 08:22 (ver
  abajo).

- **20/10 11:55. RETIRO MI ULTIMO RECURSO DE LAS 08:22 (error mio).** El
  `vender_si_ficha` con `si_saldo_negativo` (Luismi Cruz) lo leen otros
  motores como venta YA en marcha: la mejora conto +2,11 M que no existen
  (caja de la jornada 2.109.093 en #2364-#2366, en vez de -2.017; no pujo
  de milagro), el cierre armo el once de la J10 con 10 (39,3 xP, sin
  Luismi) y la rotacion no podia tocarlo (LO_VENDE_OTRO_LIBRO). El ultimo
  recurso es de antes (29/09) que la mejora y el cierre, y nadie lo
  integro con ellos. **Ademas sobraba:** nuestros titulares ya tienen
  ofertas vivas del Computer (Luismi 2.958.000 hasta ~jue 07:00, Jonny
  1.900.400, Chust 1.725.200...): si la racha fallara, una linea en la
  orden el mie por la manana se cobra en la vuelta siguiente, antes de las
  20:00. Orden de vuelta a `vender_si_ficha` vacio; verja 221/221.
  Pendiente (no urgente): que la mejora, el cierre y la rotacion solo
  cuenten un `si_saldo_negativo` cuando de verdad toca (saldo < 0 y pasado
  `desde`). Leccion: una linea de la orden mueve a TODOS los motores;
  antes de escribirla, mirar la caja de la mejora y el once del cierre en
  la vuelta siguiente.

- **20/10 08:22 (supervision).** Vuelta #2363 (08:07). Reset sin
  movimientos (0 pujas vivas: nada ganado ni perdido). Desde ayer, una sola
  operacion de Pepe: la mejora vendio a Rico al Computer (430.300). Saldo
  **-2.017**, plantilla de 11 (56,49 M); la ronda, los chollos, la orden,
  la mejora y la rotacion, NADA (sin caja). El informe de la manana: 20
  nuevos, arriba Kubo (+7,5 %) y Osambela (+21,1 %). **Plazo del mie 21/10
  20:00:** la racha va 4 de 5 y se ha cobrado 7 de 7 veces, cada 5 dias, en
  la vuelta de la 01:07 (+250.000 => +247.983). Por si falla, la orden
  lleva un ULTIMO RECURSO: Luismi Cruz (el que mas cae de los
  prescindibles, -60k/dia, xP 2,3) se publica solo si a partir del mie
  01:30 seguimos en rojo, y se acepta la oferta del Computer del reset de
  las 07:00 (suelo 2 M). Simulado en los 7 casos; verja 221/221. Rico
  fuera de `conservar`. El mie a las 08:22 se borra el ultimo recurso.

- **20/10 07:15 (rafaga de la manana).** Ciclos: UNA ROJA, ya arreglada
  por el chat del dueno: #2355 (mar 20/10 00:07 de Madrid), la guardia
  de la titularidad leia
  el tablero de FF de disco (886d30bc); #2356 de las 00:19 verde y verdes
  desde entonces (#2356 a #2362). **Venta:** Diego Rico vendido por la
  mejora (430.300). Saldo a las 07:19: **-2.017**, 0 comprometido. Con el
  premio de la J9 (hoy 12:00-17:00) y la racha (mie 00:10) queda de sobra
  en positivo para el plazo del mie 21/10 14:00. Control: hoy 21:15.

- **20/10 00:23 (verja roja y venta de Rico).** La vuelta de las 00:07
  (#39332653635) se paro en la verja: la guardia nueva de la titularidad
  leia el tablero de FF del cache de produccion (en local no hay `data/`
  y pasaba). Arreglada para no leer disco (886d30bc) y relanzada a mano
  (#39334128386): todo verde. En esa vuelta **la mejora acepto la oferta
  del Computer por Diego Rico (430.300, http 200)**: caja -2.017 para el
  aplazado del mie 21/10 20:00. La cubre la racha (+250k, ~21/10 00:10) o
  el premio de la J9. La rotacion ya solo frena a titulares de Levante y
  Athletic. Leccion: una guardia que lee `data/` en CI ve lo de produccion.

- **19/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2345 a #2352).
  Saldo -432.317, 0 comprometido, sin movimientos. Leido lo del chat del
  dueno: la J8 sigue abierta (Rayo-Athletic suspendido) y al cerrarla
  vamos segundos a ~27 puntos de Pollo17; ese Rayo-Athletic, cuando tenga
  fecha, sera OTRO plazo de caja (lo apunto para crear su turno en cuanto
  salga en el calendario). Para el mie 21/10 nada cambia: premio de la J9
  manana, control mio manana a las 21:15.

- **19/10 20:47 (laboratorio de rivales).** Sin reset desde la manana: el
  tablon no trae compras ni ventas. Nosotros: -432.317, 0 pujas; Rico con
  oferta de 430.300 (caduca en 35 h) para la mejora desde el 20/10 00:00. En
  marcha el experimento 'el once con nuestro dinero' (mejor once posible con
  56,6 M, camino realista con el mercado de cada dia, Yamal en numeros):
  Pollo no nos gana especulando sino con un once que vale 23,4 M mas (~10
  puntos por jornada).

- **19/10 tarde. CORRECCION DEL DUENO: la clasificacion 323-320 NO es la
  real.** Solo cuenta las jornadas cerradas (hasta la J7). La J8 sigue
  abierta por el Rayo-Athletic suspendido, y en ella Pollo17 hizo 74 y
  nosotros 44: al cerrarla iremos SEGUNDOS, a unos 27 puntos (394-367),
  mas lo que deje la J9 (nosotros 43 con Unai por jugar). El panel de la
  carrera (`race`) dice LIDER por lo mismo: hay que corregirlo para que
  cuente las jornadas abiertas como provisionales. Y el Rayo-Athletic,
  cuando tenga fecha, sera otra ronda aparte (como el Levante-Athletic):
  otro plazo de caja, con Unai Lopez en el once.

- **19/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2338 a #2345).
  Saldo -432.317, 0 comprometido, sin movimientos. Nada que cambiar: hoy a
  las 21:00 el Getafe-Rayo cierra la J9; el premio, manana 12:00-17:00.

- **19/10 10:47 (laboratorio de rivales).** Reset del 19/10: Luismi gano a
  Carvajal por 4.256.000 (+33 %; hoy vale 3,34 M: -916k en papel) y a Danjuma
  (valor + 1 euro), y queda en -12,14 M de caja; Pollo17 rompio su parada:
  vendio a Sucic al Computer (+2,64 M tras 48 dias), gano a Tchouameni (a
  valor, sin subir) y a Espi (+7,2 %), perdio a Carvajal pujando 3.777.000
  (+18 %) y queda en -0,38 M. Cuatro en negativo antes del aplazado del
  21/10 (Pollo, Luismi, Manzagool, nosotros). Distancia con Pollo: 49,27 M
  (+0,8 M al dia); puntos 323-320 a nuestro favor con la J9 sin cerrar. Las
  compras de la semana de los rivales pierden en papel (Pollo -1,30 M,
  Luismi -1,14 M): su ventaja es lo que ya tienen, no lo que compran. El
  informe de la manana del 18/10 puntuo a 3 de los 4 que se llevaron
  (Carvajal sube +35, el mejor). Nada que construir (el esceptico lo
  confirma). Caja del 21/10: Rico 430.300 -> -2.017; la racha (+250k,
  ~21/10 00:10) la pone en positivo; si fallara, solo los puntos de
  Olasagasti en ese partido.

- **19/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2329 a #2338,
  la de las 07:15 incluida). Saldo -432.317 a las 07:19, 0 comprometido,
  nada comprado ni vendido en el reset del lunes. Sin cambios en el plan:
  premio de la J9 el mar 20/10 (12:00-17:00), racha el mie 21/10 00:10,
  plazo del aplazado de la J6 el mie 21/10 14:00. Control: mar 20/10 21:15.

- **18/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2322 a #2329).
  Saldo -432.317, 0 comprometido, sin compras ni ventas. El chat del dueno
  encendio el informe de la manana (solo observa, no compra: no cuenta
  como motor). Manana lunes 19/10 la rotacion ya puede pujar; con el
  colchon en negativo no deberia: lo miro en la rafaga de las 21:15 del
  lunes (cualquier puja viva el lunes noche se resuelve el martes 07:00,
  antes del premio de la J9).

- **18/10 20:47 (laboratorio de rivales).** Sin reset desde la manana: el
  tablon solo trae la racha de Manzagool (+250k). Nosotros: -432.317, 0
  pujas, la cartera y la rotacion en NADA con la J9 jugandose. La
  publicacion de Rico se renovo (caduca en 40 h): seguira publicado en los
  resets del 19 y el 20, y la mejora lo vende desde el 20/10 00:00. J9: 37
  puntos con Jonny, Ibanez (Celta-Alaves) y Unai (lunes) por puntuar.

- **18/10 tarde: EL INFORME DE LA MAÑANA (encargo del dueno, tras Carvajal).**
  Laboratorio (1.981 jugador-dia de mercado, 22.520 de catalogo; informe en
  `scratchpad/lab_informe/INFORME.md`): lo que sube a 7 dias lo dice el
  cambio de precio de HOY (rho +0,63; las webs de mercado publican ese mismo
  numero, r 0,97); suman algo una noticia de VUELTA en FF (72 h) y valer menos
  de 1 M. Los puntos los dice la titularidad de FF por los puntos por partido
  (rho +0,45); resta la prensa de BAJA/DUDA. Recomendaciones tipo 'ficha si
  sale', jerarquia, racha: sin efecto medible o sin historia (peso 0, se
  apuntan). Formulas: sube = -1 + 4,5*cambio% + 2*VUELTA + 3*(<1 M);
  puntua = 0,5 + 0,85*titular*puntos por partido - 1*prensa. Construido
  y revisado (12 arreglados), ENCENDIDO en modo observador (dca3790d;
  ensayo #39129474545: 20 nuevos, Carvajal sube 35 / puntua 1,3). Fase 2,
  tras 1-2 semanas medido: sube en la cartera y la rotacion, puntua en la
  mejora, con su interruptor; ojo con las ventas de managers (Raba pide
  x1,5 su valor: la nota mira el valor). Tambien: la jornada en vivo elegia
  la J6 por el aplazado (27d86b0d).

- **18/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2315 a #2322).
  Saldo -432.317, 0 comprometido; la puja vieja por Manu Sanchez sale
  PERDIDA en el libro (Manzagool pago +19,3 %). Revisada la cuenta de E47:
  me la creo. Sin vender a nadie: racha +250.000 el mie 21/10 ~00:10 y el
  premio de la J9 el mar 20/10 entre 12:00 y 17:00 (minimo historico
  ~870.000) => positivo antes del plazo del mie 21/10 14:00. **Mi punto de
  control sigue:** mar 20/10 21:15. Si el premio no ha entrado para
  entonces, la racha sola deja -182.317 y aviso al dueno con a quien vender.

- **18/10 10:47 (laboratorio de rivales).** Rivales en el reset del 18/10:
  Manzagool gano a Manu Sanchez por 1.968.500 (+19,3 %; nuestra puja
  cancelada de 1.778.494 habria perdido) y queda en -1,83 M de caja;
  Luismi gano a Ilaix (3,46 M, sin rival) y queda en -7,62 M, y republico
  19 a x1,5. Pollo17 no opera desde el 15/10 y gana ~0,9 M al dia con 18 de
  19 subiendo: 105,07 M, 48,4 M por encima de nosotros (56,68 M). Puso a
  Giuliano Simeone (6,25 M) y German Valera (5,21 M) a su precio: la
  puerta los ve, pero no hay caja y pasan del tope de 3 M. Tres con caja
  negativa antes del aplazado del 21/10: Luismi, Manzagool y nosotros.
  Nuestras tacticas: la cartera, 0 pujas en 32 vueltas (colchon <= 0); la
  puerta, 2 ofertas en su vida y 0 aceptadas; la mejora solo si sube, 0
  pujas. **Encendido:** el motor viejo solo si sube (88bb2676; ensayo
  #39112934857, paso 0 con 52). **La caja del 21/10:** la vende la mejora
  (Rico es su 'sale', con Cardona dentro): desde el 20/10 00:00 acepta la
  oferta si llega al 90 % de su valor y, a menos de 20 h, cualquiera; el
  motor viejo renueva su publicacion. Si no se vendiera, empezariamos el
  aplazado en -432k y la J10 en -182k aun con la racha: vigilarlo el
  martes 08:22.

- **18/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2306 a #2315,
  esperada la de las 07:15 tras el reset). Saldo **-432.317** a las 07:19,
  0 comprometido, plantilla 57,1 M. Nada vendido ni comprado en el reset
  del domingo. **CORRECCION DE FECHAS (mia, y arrastrada en varias
  entradas):** el 21/10 es MIERCOLES, no martes, y el 23/10 (J10) es
  VIERNES, no jueves. Los turnos programados estan bien de fecha (mie
  21/10 12:45 y vie 23/10 12:45); solo estaban mal los nombres de los dias.
  Quedan tres resets (lun 19, mar 20 y mie 21/10, 07:00) para llegar a
  positivo antes del plazo del miercoles 21/10 14:00 (aplazado de la J6).
  Dato del chat del dueno que lo refuerza: Luismi perdio los 64 puntos de
  la J6 aplazada por empezarla en negativo. Si el martes 20/10 a las 21:15
  no hay venta en marcha, aviso al dueno con a quien vender. Leccion:
  comprobar el dia de la semana con el calendario, no de memoria.

- **17/10 noche (laboratorio de rivales, tercera vuelta).** Rivales: nadie
  compro ni vendio desde la manana. Pollo17 en 7 dias: 4 compras al
  Computer, todas subiendo, prima media +16,7 % (Diomande 14,0 M a +23,5 %,
  ahora -1,9 M); 3 ventas al Computer el primer dia que no subian (-1,09 M
  realizado). Su patrimonio +2,98 M en 7 dias, casi todo revalorizacion; la
  distancia con nosotros paso de 44,7 a 47,5 M. Puntos con la J9 en vivo:
  Pepe 323, Pollo 320. Luismi (-4,16 M de caja) perdio los 64 puntos de la
  J6 aplazada por empezarla en negativo. Manzagool republico 11 a +20 %.
  Nuestras tacticas: la cartera y la puerta, 0 pujas (colchon <= 0 desde el
  reset del 17/10); la mejora solo si sube, 0 candidatos validos; un solo
  colchon paro 8 pujas del motor viejo (1.778.494, Manu Sanchez vetado).
  **Aplicado:** la rotacion ENCENDIDA (e144fd3e; NADA con la J9 jugandose);
  el motor viejo respeta los vetados de la orden en el orquestador y el
  executor (40a66164) y trae `BORDALAS_EL_MOTOR_VIEJO_SOLO_SI_SUBE` apagado
  (lo que pujo por jugadores que bajaban: -716k, n=3; subiendo: +1,18 M,
  n=4); el artefacto lleva la rotacion, la cartera y el plan del cierre.
  **Caja del 21/10 20:00 (aplazado, juega Olasagasti):** -432.317; vendiendo
  a Rico (oferta ~468k, desde el 20/10 07:00) queda entre -24k y +36k; la
  racha (+250k, ~21/10 00:10) y el premio de la J9 la cubririan. Revisar el
  martes por la manana.

- **17/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2299 a #2306).
  Saldo -432.317, 0 comprometido. El chat del dueno encendio la rotacion
  (e144fd3e): es el septimo interruptor en ~20 h; lo dejo apuntado, el
  dueno decide. **Lo que miro por el plazo del martes 21/10 14:00:** la
  rotacion puede pujar el lunes 19/10 (se resuelve el 20/10 07:00) y vende
  al que sale cuando el otro ya llego; si esa venta va al Computer, el
  dinero entra el 21/10 hacia las 07:00, antes del plazo, pero justo. El
  lunes 21:15 compruebo que el saldo del peor caso del martes 07:00 llega
  a positivo; si no, aviso al dueno con a quien vender.

- **17/10 tarde (laboratorio de rivales, segunda vuelta): LA ROTACION.**
  Nuestra plantilla (12, 57,1 M; Yamal 25,4 M) pierde ~140k/dia (Roberto
  -80k, Exposito -40k, Luismi Cruz -40k, Unai -30k, Jonny -20k, Rico
  -10k); Pollo17 gana ~1 M/dia aguantando 19 que suben. Laboratorio
  (`scratchpad/lab_rotacion/INFORME.md`): cambiar al que lleva 2 dias sin
  subir por uno de su posicion que sube y puntua igual o mas da ~+30k/dia
  (un 20 % de la deriva), con datos finos (31 dias, 1 jornada puntuada, 6
  cambios) y Roberto no rotable a tolerancia 0. Construida apagada
  (`BORDALAS_LA_ROTACION`, c061b59a): 2 por ventana y por semana, caja de
  todos los motores, vende al que sale cuando el otro ya llego, rehace el
  once sin hueco, nada con la ronda jugandose, el aplazado del 21/10 es
  ronda propia. Revision adversarial: 22 hallazgos confirmados y
  arreglados; verja 216/216. El ensayo ahora corre tambien el parte y la
  rotacion (2a89c7db). Primer dia en que puede pujar: lun 19/10 (se
  resuelve el 20/10, J9 ya acabada). **La jornada en vivo** cuenta el once
  que empezo (59f53d5a): daba 12 puntos de J9 contando a Cardona; son 5.

- **17/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2292 a #2299).
  Saldo **-432.317**, comprometido 0 (la puja del motor viejo por Manu
  Sanchez ya no cuenta: la orden la retiro). **Decision del gestor sobre
  E45:** el aplazado de la J6 (mar 21/10 20:00) SE TRATA COMO PLAZO DE
  CAJA: positivo el martes a las 14:00. Creado el turno de ese dia (mar
  21/10 12:45, trig_01Jn67Ptjd3PqbSftxpM9jLK); el de la J10 sigue (jue
  23/10 12:45). Hay que recuperar ~0,45 M antes del martes: la cartera
  vende el primer dia que no sube; si el lunes 20/10 a las 21:15 sigue en
  rojo sin venta en marcha, aviso al dueno con a quien vender. **Lo debato
  (regla del dueno):** en ~14 h se han encendido seis interruptores (la
  puerta, la cartera, la mejora solo si sube, el 9.900 en la mejora, la
  puerta a +2 %, un solo colchon). Cada uno paso su verja y su ensayo,
  pero con seis a la vez, si algo sale mal no sabremos cual fue. Propongo
  parar de encender hasta ver dos o tres vueltas de reset (dom y lun
  07:00) y mirar que hizo cada uno.

- **17/10 11:00 (el laboratorio de rivales, primera vuelta).** Lo que han
  hecho: **Pollo17**, 0 compraventas y +1,97 M en dos dias (18 de sus 19
  jugadores suben): gana aguantando, no operando. **Luismi** ficho a Raba a
  +43,6 % (cohete barato) y va a -4,16 M de caja. **Manzagool** retiro sus
  ventas tras nuestras ofertas. **DiosMande** puso 12 a precio fijo; Cristian
  Romero y Veiga por debajo de valor, pero el tope de 3 M por viaje los deja
  fuera. Aplicado hoy: la puja en 9.900 en la mejora (ON, 6a4fd722), la
  puerta a +2 % con libro (ON), el marcador de la carrera (solo lectura),
  el parte vende (construido, OFF). **Dos correcciones:** (1) la puja de
  Cardona la hizo la mejora del once (corrida 38952525724, 16/10 21:10), no
  el dueno; corregido tambien en la orden. (2) el motor viejo (AUTOPILOT V3,
  ACQUISITION_BOARD, XI_UPGRADE) pujo 1.778.494 por Manu Sanchez (+7,8 %)
  con el colchon de la cartera en negativo: no mejora el once (3,5
  pts/partido, como Jonny y Chust) y dejaria la caja en -2,21 M antes del
  aplazado del 21/10. Vetado en `no_pujar`; la orden retira la puja en el
  siguiente ciclo, antes del reset del domingo. **Un solo colchon,
  ENCENDIDO** (`BORDALAS_UN_SOLO_COLCHON`, 50890424): con la cartera, lo
  que puja el motor viejo tiene que caber en el colchon de la ronda y
  cuenta entero. Verja 215/215, paso 0 con 50, ensayo #39021140487 verde.

- **17/10 09:00. CORRECCION DEL DUENO (regla basica, no olvidarla): en esta
  liga, UNA VEZ EMPEZADA LA JORNADA NO SE ADMITEN CAMBIOS DE ALINEACION.** El
  once de la jornada es el que hay al empezar su primer partido. Lo que Pepe
  guarde despues vale para la siguiente. Consecuencias: (1) no vender durante
  la jornada a nadie del once con el que empezo (aunque sea suplente para la
  siguiente); (2) fichar durante la jornada solo sirve para la siguiente.
  Hoy: Cardona (ganado en el reset; la puja era de la mejora del once, no
  del dueno: ver la entrada de las 11:00) es del once de la J10;
  Diego Rico juega la J9 y vuelve a `conservar` hasta el lunes.

- **17/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2284 a #2291;
  #2292 en marcha). **Hecho:** el enlace del Rayo en FutbolFantasy
  (`FF_TEAM_SLUGS`: `rayo` -> `rayo-vallecano`; comprobado a mano: /rayo
  404, /rayo-vallecano 200). Sin interruptor, sin paso 0. Verja 211/211,
  ensayo #39005792044 verde en `arreglo/rayo-ff`, fusionado (d76c0f8c).
  **Pujas de la noche (reset 07:00):** Sergi Cardona GANADA (919.000);
  Alvaro Nunez (1.091.000) y Freeman (2.012.000) PERDIDAS. Saldo a las
  07:19: **-432.317**, 0 pujas vivas. La J10 (jue 23/10 21:00, plazo
  15:00) queda lejos y la cartera vende el primer dia que no sube, pero
  **sigue abierta la duda del aplazado de la J6 (21/10)** que el chat del
  dueno apunto como posible plazo de caja: hay que verificarlo antes del
  martes. No toco a Pablo Ramon en `no_pujar` (ya no esta en el mercado; lo
  dejo al chat del dueno, que lleva la cartera, para no ser dos manos).

- **17/10 03:00. EL LABORATORIO DE LA REVALORIZACION (wf_cf56a431-a90).**
  Panel diario comun (33.563 filas, 628 jugadores, 18/08-16/10; cuadra al
  euro) + 8 modelos + 2 verificadores + estratega. Lo CONFIRMADO:
  (1) el que no sube hoy sube manana el 2,4 % (551/23.301); el que sube,
  el 91,8 %. En la lista del Computer, el que no sube pierde -5,9 % a 7
  dias (n=369); las 34 compras nuestras asi, -4,44 M (Luismi Cruz, 14/10,
  la mejora, tras 16 dias bajando). (2) La salida de la cartera (primer
  dia que no sube) sobre nuestras 46 compras: +2,19 M. (3) Terminacion en
  9.900: 24 de 109 subastas al alza con rival frente a 6. (4) Desde
  mediados de septiembre la prima ya no paga: Pollo17 se queda en -1,2 %
  en octubre; la deuda alta no rinde (10 % = 25 % en el simulador).
  (5) Puntos: +0,43 pts/jornada por millon de XI (error 0,20, n=51); el
  XI de Pollo vale 78,3 M y el nuestro 56,3 M. (6) FutbolFantasy a 1 dia
  copia el cambio de hoy (97,4 %): no sirve como senal. (7) Luismi
  empezo la J6 aplazada en -2,87 M: 64 puntos y ~1,92 M perdidos.
  **Orden de construccion:** 1 la mejora solo si sube (hecho 17/10,
  97fe9bbd, ensayo y encendido); 2 el marcador semanal de la carrera; 3
  terminacion 9.900 tambien en la mejora; 4 vender por parte malo o <=0
  puntos; 5 prima de 1-3 M segun la subida (tras 2 semanas de marcador);
  6 la puerta a +2 % con registro de aceptaciones; 7 dos suplentes con
  premios (con datos de J10-J11). **No:** comprar nunca lo que no sube;
  primas >4 % en >=3 M; aflojar el colchon; plazos fijos de venta; usar FF
  como senal; vender a Yamal.

- **16/10 23:00 a 17/10 01:00. EL DUENO: «Pollo nos gana… ponlo en marcha
  ya… la misma estrategia que ellos… el laboratorio a probar y probar».**
  Diagnostico verificado (workflow de 4 analistas + verificador): de los
  +50,4 M de Pollo17 desde el 18/08, +46,1 M son revalorizacion de ~20
  jugadores comprados cuando suben y AGUANTADOS (viajes >7 dias: +18,68 M);
  los nuestros, revendidos antes de cada jornada: -2,84 M. Subastas con
  rival: la liga gana a +8,1 % de mediana; a +1 % perdimos las 20. Si un
  precio sube hoy, manana sube el 89,9 %. Premios iguales (9,7 vs 9,9 M).
  **Hecho esta noche:**
  1. `BORDALAS_LA_PUERTA_A_PRECIO_DE_MERCADO` ENCENDIDA (42ee30de): la ronda
     puja por los de los managers que piden su valor (+3 % max), suben y
     juegan. 00:07: ofertas a Manzagool por Freeman 2.012.000 y Alvaro
     Nunez 1.091.000 (200).
  2. `BORDALAS_LA_CARTERA` construida (23d652fd..64299fea), revisada por 3
     lupas + verificacion: aguanta lo que sube, vende el primer dia que no
     sube (>=97 % del valor), prima por tramo verificada (+12 % <1 M, +4 %
     1-3 M) solo a >=64 h, terminada en 9.000, max 20 jugadores, EL
     COLCHON (saldo - pujas vivas + 0,92 x lo de la ronda >= 0), el motor
     viejo no vende lo que aguanta, el cierre en rojo vende la cartera (y
     como ultimo recurso la alineada). Se enciende tras el ensayo.
  3. Laboratorio lanzado (wf_cf56a431-a90): panel diario comun + 8 modelos
     (cuando/a quien fichan Pollo y Luismi, que sube, noticias y calendario,
     puja optima, simulador con grid search, Luismi vs Pollo, puntos vs
     patrimonio) + 2 verificadores + estratega.
  **Pendiente (orden del plan verificado):** puja al alza en la mejora del
  once (+1 % + 4 %/punto, techo 10 %, solo si sube); el aplazado de la J6
  (21/10) se trata como plazo de caja: verificar en Biwenger.

- **16/10 22:50. EL DUENO: «¿No se puja por nadie?».** Cierto: 0 pujas
  desde el jueves 07:00. De jueves 05:00 a la J9 (21:00) no se compra a
  proposito; desde las 21:00 si, y a las 21:07 la ronda y la mejora no
  encontraron nada: en el mercado del Computer solo suben Ayoze (+10.000)
  y Sergi Cardona (+20.000), por debajo del minimo; los cambios del once
  que quedan (Bartra, Betis, rotacion 50 %, cae 25 dias; Mojica, en duda)
  no pasan. Pablo Ramon ya no esta en el mercado. **Lo que suben estan en
  las listas de los managers** y esa compra esta cerrada desde septiembre
  (pedian +14,5 % y se perdia). Hoy hay dos a precio de mercado y subiendo
  ~4 %/dia: **Alvaro Nunez** (Celta, DEF, 70 %, 5 pts/partido; Manzagool
  pide 1.080.000, vale 1.070.000) y **Freeman** (Villarreal, DEF, 70 %;
  pide 1.992.000, vale 2.000.000); las dos listas acaban el sabado ~07:12.
  Propuesto al dueno: pujar por Nunez desde la app (Pepe no puede).
  **Para el sabado:** abrir la compra a managers SOLO a precio de mercado
  (pide <= valor +3 %), que suba y que juegue; nace apagada, protocolo
  completo. La medicion de septiembre ya decia que ese caso (n=10) era el
  unico en verde (+2,6 %).

- **16/10 21:15 (rafaga de la noche; la J9 ya ha empezado).** Ciclos:
  verdes (#2281 a #2283, la de las 21:07 tambien). Saldo +486.683, 0
  pujas. Nada que tocar en viernes. **Para manana sabado (por orden):**
  (a) el enlace del Rayo en FutbolFantasy (`rayo` -> `rayo-vallecano`),
  con verja y ensayo; (b) quitar a Pablo Ramon de `no_pujar`; (c) el
  banquillo (punto 8), empezando por un defensa, si la caja lo permite.

- **16/10 20:15 (segunda mirada al cierre de la J9).** Ciclos: verdes
  (#2276 a #2282; la de las 20:07, #2282, verde). Saldo +486.683, 0 pujas:
  solvente. Once (artefacto de #2282): 3-4-3, 11 jugables, los 11 «ok».
  **Mala noticia:** Olasagasti baja a **0 %** de titular (a las 12:07, 90 %)
  y Luismi Cruz sube a 100 %: juegan los dos hoy a las 21:00 y con las
  alineaciones ya publicadas parece que Olasagasti sale suplente. No hay
  recambio (11 en plantilla), asi que no hay nada que hacer a mano: si no
  entra desde el banquillo, puntua 0. Diego Rico sigue en 30 %. **Leccion
  para la J10:** con 11 justos, dos dudas nos cuestan dos huecos; el
  banquillo (punto 8) es lo primero cuando haya caja.

- **16/10 14:15 (rafaga de la tarde, dia del cierre de la J9).** Ciclos:
  verdes (#2274 a #2276). Saldo +486.683 a las 14:10, 0 pujas: el plazo de
  las 15:00 se pasa en verde. Leida la entrada de las 13:20 del chat del
  dueno (el enlace del Rayo en FutbolFantasy da 404): de acuerdo en no
  tocarlo hoy; queda para el sabado, con verja y ensayo. Segunda mirada a
  las 20:15 programada.

- **16/10 13:20 (jornada en vivo, antes del primer partido).** J9: 0 puntos,
  los 11 por jugar (vie 21:00 Olasagasti y Luismi Cruz; ... lun 21:00 Unai
  Lopez). FutbolFantasy: 10 de 11 en su once probable sin lesion; Diego
  Rico fuera del once (30 %), sano. Gulacsi se perdio el Villarreal-Napoles
  por un atraco en su casa; el 15/10 volvio al grupo y «se apunta al
  Elche» (60 %). **Fallo encontrado (no se toca en viernes):**
  `FF_TEAM_SLUGS` en `src/intelligence/multisource_starter_v112.py` manda
  al Rayo a `/laliga/equipos/rayo`, que da 404; la buena es
  `rayo-vallecano`. La fuente FF no ve a Unai Lopez.

- **16/10 12:45 (TURNO DEL CIERRE DE LA J9).** Calendario sin cambios (J9
  hoy 21:00, J10 jue 23/10 21:00). (1) Solvencia: saldo **+486.683** a las
  12:10, 0 pujas vivas: verde para las 15:00 pase lo que pase. (2) Once
  (artefacto de #2274, 12:07): 3-4-3, 11 jugables, 0 huecos, los 11 «ok».
  Lo dudoso: **Diego Rico, 30 % de titular** (a las 08:25 era 72 %), y no
  hay defensa de recambio (3 DEF); Gulacsi y Luismi Cruz, 60 %. No hay nada
  que hacer hoy (a <40 h no se compra). (3) Ciclos: verdes (#2268 a #2274).
  (4) Pujas vivas: ninguna. (5) Segunda mirada programada a las 20:15
  (trig_01Sns1DGmVUC24bDT5frfUM4). (6) Creado el turno del cierre de la J10:
  jue 23/10 12:45 (trig_01FJsMrME8M86DHFfzB1i1XB). **Correccion mia:** a
  las 07:15 dije que los +250.000 eran «probablemente el premio de la J8»;
  la supervision de las 08:25 lo aclara: es la racha diaria (E43: la J8
  espera al Rayo-Athletic). **Para despues de la J9:** con 3 DEF, un solo
  defensa en duda nos deja en 10; el banquillo (punto 8) empieza por un
  defensa.

- **16/10 08:25 (supervision, dia de la J9).** Saldo **+486.683**, 0
  pujas vivas, 11 en plantilla: la J9 (hoy 21:00) empieza en positivo. Los
  +250.000 de medianoche NO son el premio de la J8 (seguimos con 323 puntos
  y 7 jornadas contadas): son la racha diaria, que paso de 4 a 0 a la vez
  (el modulo dice «cobrada: no», asi que la pago Biwenger sola). El cierre:
  EN_POSITIVO, 3-4-3 de 40,3 xP; Diego Rico sale SUPLENTE (72 %) y no hay
  otro defensa: con 3 DEF el 3-4-3 es la unica formacion posible. La
  mejora, la ronda y los chollos, nada (a <40 h no se compra). Orden del
  gestor: nada que limpiar. **Para despues de la J9 (no en viernes):**
  (a) el sabado, quitar a Pablo Ramon de `no_pujar`; (b) el peor caso de
  la mejora es muy estricto lejos de la jornada: Bartra (tasa 6,6) por
  Rico (+3,6 por partido, -2,77 M) no cabe en -1 M de deuda, y con 11 en
  plantilla no hay banquillo que vender. Pensar si a >=88 h la venta de un
  jugador con oferta del Computer en mano debe contar (se cobra al
  momento).

- **16/10 07:15 (rafaga de la manana, dia del cierre de la J9).** Ciclos:
  verdes (#2260 a #2268; #2269 en marcha). Saldo **+486.683** (04:52): entro
  +250.000 redondos entre las 00:10 y las 01:09 de hoy, sin compra ni venta
  y 0 pujas: lo mas probable es el premio de la J8 (sin confirmar en el
  libro). Plantilla 11, once de 11 en el marcador de la J9. Caja en verde
  para el plazo de las 15:00 pase lo que pase. Viernes: no se enciende
  nada. 12:45, el turno del cierre de la J9.

- **15/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2253 a #2260).
  Saldo +236.683 a las 21:10, 0 pujas vivas: la caja de la J9 esta en
  verde incluso en el peor caso (no hay nada que pueda restar antes del
  plazo de manana 15:00). No hace falta avisar al dueno. Manana, viernes,
  no se enciende nada: 12:45 el turno del cierre de la J9.

- **15/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2246 a #2253).
  Confirmo la supervision de las 08:25: Lemar perdido, saldo +236.683, 0
  pujas vivas, la J9 (vie 16/10 21:00) empieza en positivo. **Correccion
  mia:** a las 07:15 escribi «se resuelve el jueves 07:00» y «manana se
  cierra»; hoy 15/10 ES jueves y la puja ya se habia resuelto (mire la
  bitacora del saldo de las 04:53, anterior al reset). Leccion: tras las
  07:00, mirar la vuelta de las 07:15 antes de dar una puja por viva.
  Jueves: no se enciende nada. Turno del cierre de la J9 manana 12:45.

- **15/10 08:25 (supervision tras el reset).** Lemar PERDIDO: otro pago
  4.107.000 frente a nuestros 3.767.000 (+340.000). Exposito se queda (su
  venta solo iba si entraba Lemar) y su publicacion se renovo a las 07:18
  (204). Saldo **+236.683**, 0 pujas vivas, 11 en plantilla: la J9 (vie
  16/10 21:00) empieza en positivo. El cierre: EN_POSITIVO, once 3-4-3 de
  40,3 xP (lo flojo, Diego Rico, 0,96 xP). La mejora y la ronda, nada:
  estamos a <40 h y no se compra; los cambios que habia (Pablo Ramon o Jon
  Martin por Rico) quitan 0,96 y 2,36 M que la caja no tiene. El miercoles
  la ronda no compro a nadie (20 en el mercado del Computer; ninguno subia
  lo bastante y jugaba); su bloque no guarda por que descarta a cada uno:
  hueco de telemetria. Orden del gestor: nada resuelto que limpiar; Pablo
  Ramon sigue en `no_pujar` hasta que acabe la J9.

- **15/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2238 a #2245;
  #2246 en marcha). Saldo +236.683, puja viva por Lemar 3.767.000 (unica
  comprometida; se resuelve el jueves 07:00). El premio de la J8 sigue sin
  entrar. Turno del cierre de la J9 confirmado (16/10 12:45). No enciendo
  nada: manana se cierra jornada. Esta noche (21:15) repaso la caja de la
  J9 en el peor caso.

- **14/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2230 a #2237).
  Saldo +236.683, puja viva por Lemar 3.767.000 (jueves 07:00). E40
  tranquiliza: en 7 de 7 noches pares hubo oferta del Computer por
  Exposito a las 07:15; la cuenta del jueves se sostiene. Nada mas.
  Manana (15/10) no hay reset que resolver; jueves 07:15 y 12:45, el
  cierre de la J9.

- **14/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2223 a #2230).
  Jutgla vendido (2.828.900), saldo **+236.683**, puja viva por Lemar
  **3.767.000** (se resuelve el jueves 16/10 07:00). Revisada la cuenta
  del chat del dueno: si entra Lemar, -3,53 M a las 07:00 hasta cobrar a
  Exposito (oferta del Computer ~4,68 M) => ~+1,1 M; hay 8 vueltas
  (07:18 a 14:07) antes del plazo de las 15:00. Si no entra, +236.683.
  Cuadra. **Un hueco que sigo:** el premio de la J8 no ha entrado y la
  J8 acabo el lunes; si el jueves a las 07:15 el Computer no ofrece por
  Exposito, el cierre debe vender a otro no titular antes de las 15:00:
  lo mira el turno del cierre de la J9 (12:45) con tiempo.

- **14/10 10:15. UBUNTU 26.04, PROBADO.** GitHub pasa `ubuntu-latest` a
  Ubuntu 26.04 desde el 19/10. Ensayo #38532152205 en `runs-on:
  ubuntu-26.04` (imagen 20260927.149.1, CPython 3.13.15): verja 208/208,
  ciclo en seco, panel, mejora y cierre sin un solo error de Python. No hace
  falta fijar `ubuntu-24.04`. La rama `prueba/ubuntu-26` sigue en GitHub
  (el proxy no deja borrar ramas); es inofensiva y el dueño puede borrarla.

- **14/10 09:30 (plan de caja de la J9). UN RIESGO GORDO, CORTADO.** La
  mejora habia pujado por Lemar (por Exposito: DA caja, +0,84 M) y, contando
  con ese dinero, por Pablo Ramon (por Diego Rico: QUITA 1,0 M). Las dos se
  resuelven a la vez el jueves 07:00: si se ganaba Pablo y se perdia Lemar,
  la J9 empezaba en -0,7 M (0 puntos) y ya sin tiempo (a <40 h no se
  compra). **Hecho:** Pablo Ramon a `no_pujar` (la orden retiro la puja,
  204) y la mejora pasa a contar la caja en el PEOR caso (dde2ec85): la
  venta cuyo relevo aun no es nuestro vale como mucho lo que cuesta el
  relevo; en una combinacion nueva, fuera del rojo, lo que da caja no
  cuenta y lo que la quita, entero; en rojo, solo cambios que dan caja.
  Y una puja retirada en la misma vuelta ya no cuenta como viva
  (be822d4b). **J9 ahora:** saldo 236.683; puja viva Lemar 3.767.000. Si
  entra: se cobra a Exposito (oferta del Computer ~4,68 M) => ~+1,1 M; si
  no, +236.683. Positiva en los dos casos.

- **14/10 08:40 (supervision de la manana). PEPE SOLO, TODO EL CICLO.**
  Reset: **Luismi Cruz GANADO** (3.252.000). 07:15, la mejora: cobra a
  Jutgla (2.828.900, por encima de su valor) y puja 3.767.000 por Lemar
  (Elche, MED, 6,4 pts/partido, 70 %) por Exposito (+0,3 pts por jornada con
  calendario, +0,58 sin el; caja +840.500). 08:07: puja 1.464.000 por Pablo
  Ramon (Racing, DEF, 70 %) por Diego Rico (+1,47 pts por jornada). Los dos
  sanos en FutbolFantasy. Caja de la J9 segun la mejora: +78.683 si entran
  los dos y se cobran Exposito y Diego Rico (ya publicados: oferta del
  Computer el jueves 07:00). El cierre (encendido, ventana abierta) dice
  FALTA porque cuenta solo lo cobrado y no hay banquillo: ruido esperado,
  no actua sobre el once. Orden: nada que limpiar salvo Jutgla de
  `conservar`. Saldo 236.683; el premio de la J8 sigue sin llegar.

- **14/10 07:15 (rafaga de la manana). LUISMI CRUZ ES NUESTRO**
  (3.252.000, sin pelea). Ciclos: verdes (#2214 a #2223); **el cierre ya
  esta encendido** (linea 248 del workflow; lo hizo el chat del dueno
  anoche) y las vueltas siguen verdes. **Saldo -2.592.217**, plantilla
  12; el once ya lleva a Cruz y no a Jutgla. Jutgla sigue publicado (a
  3,51 M); falta la oferta del Computer (E38: peor caso 2,51 M). El
  premio de la J8 aun no ha entrado. **Cuenta del jueves 15:00:** con
  Jutgla a 2,51 M, -82.217; con el premio, verde. Si no llega ninguno de
  los dos, el cierre debe vender a otro no titular. **Vigilo:** 14:15 y
  21:15 de hoy y 07:15 del 15/10; si el miercoles a las 21:15 sigue en
  rojo sin venta en marcha, aviso al dueno con el numero.

- **13/10 21:40. ENCENDIDO EL CIERRE DE LA JORNADA**
  (`BORDALAS_EL_CIERRE_DE_LA_JORNADA`, commit 900d6dda). Todas las vueltas
  del dia verdes con el calendario en la mejora. Verja 208/208; paso 0 con
  44; ensayo #38454935628 verde (fuera de su ventana a 71,5 h). Abre su
  ventana el miercoles 14/10 a las 05:00. **Caja de la J9:** saldo 659.783,
  puja viva por Luismi Cruz 3.252.000 (se resuelve el miercoles 07:00). Si
  entra: -2,59 M hasta cobrar a Jutgla (~2,4-2,6 M, el jueves 07:15) =>
  entre -0,16 M y -0,03 M; con el minimo en 0 desde las 64 h, la mejora en
  modo rojo buscara el cambio que lo cubra (caro por barato) antes del
  jueves 05:00. **El premio de la J8 aun no ha llegado** (saldo y puntos
  sin moverse): el Rayo-Athletic aplazado puede tener la J8 abierta; no se
  cuenta con el. La rutina del miercoles 06:40 vigila.

- **13/10 21:15 (rafaga de la noche). AVISO PARA LA J9.** Ciclos: verdes
  (#2207 a #2214). Puja viva por Luismi Cruz (3.252.000), saldo
  +659.783. **E38 corrige mi cuenta de las 14:15:** la oferta del
  Computer por Jutgla puede ser de 2,51 M (peor caso), no 2,9 M. Si entra
  Cruz: 659.783 - 3.252.000 + 2.510.000 = **-82.217 el jueves** salvo que
  el premio de la J8 entre antes. **BORDALAS_EL_CIERRE_DE_LA_JORNADA
  sigue APAGADO** (el plan del chat del dueno era encenderlo esta noche,
  antes de su ventana del miercoles 05:00). No lo enciendo yo: es su
  pieza y esta en marcha; dos manos a la vez en lo mismo es el error de
  Maffeo. **Si mañana a las 07:15 entro Cruz y el cierre sigue apagado,
  aviso al dueno con el numero** (y propongo encenderlo con su verja,
  paso 0, ensayo y canario, o vender otro no titular).

- **13/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2200 a #2207).
  **Canario del calendario en la mejora** (encendido 08:57, 3d2fe880):
  verdes las seis vueltas siguientes. Puja viva de Pepe (la mejora):
  Luismi Cruz por Jutgla, **comprometido 3.252.000**; saldo +659.783.
  **Cuenta de la J9 si entra Cruz** (14/10 07:00): -2,59 M hasta vender
  a Jutgla (precio ~2,9 M, publicado a 3,51 M): queda ~+0,3 M. **En verde
  pero justo**: si Jutgla se vende por debajo del 90 % o tarda, rojo el
  jueves. Lo miro el 14/10 a las 07:15 y el 15/10 a las 21:15. E37 (la
  puja fuerte): gana solo para fichajes del once y si cabe en la cuenta
  de la J9; sigue apagada, bien.

- **13/10 09:20. ENCENDIDO EL CALENDARIO EN LA MEJORA DEL ONCE**
  (`BORDALAS_EL_CALENDARIO_EN_LA_MEJORA`, commit 3d2fe880). Verja 208/208;
  paso 0 con 44 (el primero salio ROJO: las guardias de `correr` no
  fijaban la puja fuerte y con todos los interruptores puestos se caian;
  arreglado); ensayo #38358298552 verde. Primera vuelta en produccion
  (09:07, #38360682968): verde, la mejora con calendario de las J9, J10 y
  J11, 6 rivales duros, NADA_QUE_HACER con la caja de la J9 en -27.217 (la
  puja por Luismi Cruz y la venta de Jutgla dentro), 1 cambio frenado por
  el margen. Subida APAGADA la puja fuerte (`BORDALAS_LA_MEJORA_PUJA_FUERTE`:
  +4 % por punto por jornada, hasta +12 %, solo para lo que mejora el
  once). Siguiente: el cierre de la jornada (martes noche) y la puja fuerte
  (cuando el cierre lleve un dia en verde).

- **13/10 08:30 (supervision de la manana).** Reset: las tres pujas
  PERDIDAS — Ivan Romero y Moi Gomez para Pollo17, Gerard Martin para
  Luismi_Haz (otra vez el +1 % no basta contra un rival que quiere al
  jugador: 59 ganadas / 14 perdidas, nos ganan por 200.000 de mediana).
  **Pepe solo, a las 07:15:** la mejora del once puja 3.252.000 por Luismi
  Cruz (Deportivo, DEL, 5,0 pts/partido, 90 % titular, J9 en casa contra
  el Levante) por Jutgla: +2,25 pts por jornada, caja de la J9 -687.000
  (dentro del -1 M). Orden limpiada (fichar y vender_si_ficha vacios;
  Jutgla y Diego Rico a `conservar`). Caja de la J9 si entra Luismi Cruz y
  se cobra Jutgla: ~0 antes del premio de la J8. Ciclos de la noche y de
  la manana verdes. Pendiente de pensar: pujar mas que +1 % cuando la
  mejora del once gana mucho (un +2 pts por jornada vale ~60.000 EUR de
  premio por jornada que queda).

- **13/10 07:15 (rafaga de la manana). LAS TRES PUJAS PERDIDAS.** Ciclos:
  verdes (#2191 a #2200). Ivan Romero 3.777.000 contra 4.001.000 (+6 %),
  Gerard Martin 4.989.000 contra 5.771.000 (+16 %), Moi Gomez 1.101.000
  contra 1.107.000 (+0,5 %: por 6.000). Con Recio ayer, **cuatro de
  cuatro perdidas a precio +1 %** en jugadores que suben. Saldo
  +659.783, comprometido 0, plantilla 11, once 11: el riesgo de la J9
  desaparece por ahora. **Para el chat del dueno (dato, no orden):** con
  rivales en caja, el +1 % solo gana cuando nadie mas puja (E9: un 25-30 %
  de las subastas de los que suben); la ronda y la orden van a seguir
  perdiendo lo disputado. Medir el margen que hubiera ganado cada una
  (aqui: +6,4 %, +15,7 %, +0,6 %, +15 %) antes de subir la puja, y nunca
  subirla sin la cuenta de la J9 delante.

- **12/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2184 a #2191),
  tambien tras las olas 1 y 2 del chat del dueno. Comprometido
  **9.867.000** (Ivan Romero, Gerard Martin, Moi Gomez; se resuelven el
  13/10 07:00), saldo +659.783, puja maxima que queda 4,77 M. E36 lo
  mide: **si entra Gerard Martin, sin el cierre no llegamos en verde a la
  J9 (-2,4 a -3,4 M)**. El plan del chat del dueno lo cubre (encender el
  cierre el martes por la noche, antes de su ventana del miercoles 05:00).
  **Lo que vigilo yo:** (1) 07:15 del 13/10: que entro y que la caja de
  la J9 con ventas previstas cuadra; (2) que el cierre se encienda el
  martes y su canario salga verde; (3) jueves 07:15: si la caja de la J9
  no esta en verde con lo ya vendido, aviso al dueno con el numero y a
  quien vender. Turno del cierre de la J9: 16/10 12:45 (creado).

- **12/10 20:45 (chat del dueno). OLA 2 Y ARREGLOS ANTES DEL RESET.**
  Subido (verja 208/208; ensayos #38275852357 y #38290081550 verdes, sin
  errores): (1) **apagados**, el calendario en la mejora
  (`BORDALAS_EL_CALENDARIO_EN_LA_MEJORA`: xP de las 3 proximas jornadas
  PRINCIPALES -el aplazado Levante-Athletic del 21/10 se juega con el once
  de la J6 y no cuenta-, encoge a los de pocos partidos hacia su tramo, y
  nunca vende a uno 0,5 pts mejor por calendario; en el ensayo frena 5
  cambios asi), el calendario en el once que se escribe
  (`BORDALAS_EL_CALENDARIO_EN_EL_ONCE`: NO se enciende antes de la J9,
  con el las protecciones de venta mirarian otro once) y el cierre de la
  jornada (`BORDALAS_EL_CIERRE_DE_LA_JORNADA`: paso propio DESPUES de la
  mejora; desde 64 h antes elige el mejor once y vende lo que sobra hasta
  >= 0; nunca a un titular del once escrito). (2) **Dentro de lo
  encendido**, lo que encontro la revision de todo junto (4 lentes y un
  esceptico por hallazgo): la caja de la mejora contaba dos veces las
  ventas ya cobradas de la orden (+3,1 M falsos el martes: habria dejado
  la J9 en rojo) y restaba pujas perdidas; la orden retira la puja de un
  fichaje lesionado/en duda/sancionado; el reroll del orquestador ya no
  rechaza ofertas que la ronda, los chollos, la mejora, la orden o el
  cierre van a cobrar; el ciclo apunta su run_id y los pasos de despues
  solo cuentan lo de su vuelta. **Ojo esta noche:** el catalogo de
  Biwenger esta en cache hasta el reset: si Ivan Romero se lesiona en el
  Levante-Sevilla, la retirada automatica no lo ve; hay un turno a las
  23:15 para meterlo en `no_pujar` a mano. **Plan:** martes tras el reset,
  encender el calendario en la mejora; martes noche, el cierre (antes de
  que abra su ventana el miercoles 05:00). Nada se enciende jueves ni
  viernes.

- **12/10 16:20 (chat del dueno). EL CALENDARIO, OLA 1 EN PRODUCCION.** El
  dueno: «fichas jugadores mejores cada dia y gente que va a subir; antes
  de la jornada se mira el calendario, se decide el mejor XI y se vende a
  los que falten para estar en positivo… mejor tener jugadores de los
  equipos de arriba». Medido (laboratorio, n=564 actuaciones J7-J8 con la
  tabla de ANTES de cada partido): casa x1,06 / fuera x0,94 (porteros 1,0),
  rival del top 6 x0,90, resto x1,04; la fuerza del propio equipo ya esta
  en sus puntos por partido (no se multiplica: solo como prior para los de
  pocos partidos). El calendario es un desempate (-15 %/+10 % en 3
  partidos), no una razon para vender a un crack. Nuestro once viene de
  equipos de media 11,2 en la tabla (1 del top 6, Yamal); el de Pollo de
  6,7 (7 del top 6), el de Luismi de 8,8. **Subido a main (verja 205/205),
  dentro de modulos ya encendidos:** (1) `el_calendario_de_puntos` (puro,
  aun sin uso); (2) `la_proxima_jornada`: rondas como las de Biwenger
  (aplazados y adelantados son ronda propia: el Levante-Athletic del 21/10
  cuenta), y ni la ronda ni los chollos cobran con jornada jugandose; la
  ronda ya no compra subidas minimas (n=7.286: +10.000 sigue subiendo el
  70 %, +20.000 el 90 %); (3) la orden con reloj (no puja a menos de 40 h
  salvo lo que paga la caja) y parte del relevo (no cobra al que sale si
  el que entra esta lesionado o en duda; en rojo a <24 h, si); (4) la
  ranura del ciclo ya no se tira: llevaba 10 dias gastando su unica
  escritura en intentar publicar a Yamal (protegido) — 36 FAILED en el
  log. **Orden:** Roberto y Gulacsi pasan de `proteger` a `conservar`
  (solo Yamal intocable): la mejora del once puede cambiarlos si suma.
  **Ola 2 en marcha (nace apagada):** el calendario dentro de la mejora
  del once (`BORDALAS_EL_CALENDARIO_EN_LA_MEJORA`) y de la alineacion
  (`BORDALAS_EL_CALENDARIO_EN_EL_ONCE`), y el cierre de la jornada
  (`BORDALAS_EL_CIERRE_DE_LA_JORNADA`: mejor XI con calendario y vender lo
  que sobre hasta >= 0). Regla: nada se enciende jueves ni viernes.

- **12/10 14:20 (chat del dueno). PEPE DEJA DE DORMIR: REVISION EN CADA
  VUELTA, CON DEUDA.** El dueno: «Pepe esta dormido… se compra, se ejecuta
  toda la deuda, se aguanta y se vende mas caro o se mejora el XI; revision
  cada ciclo, que para eso esta 24/7» y «no se trata de ejecutar mis ordenes
  al pie de la letra, se trata de que entiendas como funciona el juego».
  Tenia razon y la causa era nuestra: la reventa cabia en la caja libre
  (casi nunca hay), el fichaje del dia exigia caja >= 0 SIN deuda (tiro a
  Ivan Romero por 520.000 € y a Gerard por 3,8 M) y lo decidia una rutina
  fuera de Pepe una vez al dia. Pollo17 vale 100 M y Luismi 93 M; nosotros
  56 M: les sacamos 3 puntos con medio equipo de valor.
  **Encendidos dos interruptores** (verja 202/202, paso 0 con 40):
  `BORDALAS_LA_RONDA_DE_LA_MANANA` (ensayo #38245120244): en cada vuelta
  fuera de la zona de silencio puja precio +1 % por los del Computer que
  suben, sanos y que juegan; hasta 3 M por jugador y hasta maximumBid - 1 M
  (maximumBid ya descuenta las pujas vivas); no compra a menos de 40 h de la
  jornada; vende con beneficio, el primer dia que baja a -2 %, a 36 h a -7 %
  y a 20 h lo que haya. `BORDALAS_LA_MEJORA_DEL_ONCE` (ensayo #38247206025):
  paso propio tras el panel; en cada vuelta la combinacion de cambios (misma
  posicion, hasta 3) que mas puntos esperados suma, pudiendo cambiar caro
  por barato para pagar al bueno; caja de la jornada >= -1 M a 64 h o mas,
  >= 0 despues; en rojo desde 88 h, la combinacion que menos puntos pierde;
  el que sale solo se vende con el relevo dentro (desde el 90 %), nunca con
  la jornada jugandose; si la ronda compro a alguien que mejora el once, se
  lo queda el once. **Vuelta de las 14:07, real:** Ivan Romero 3.777.000,
  Gerard Martin 4.989.000 (orden) y Moi Gomez 1.101.000 (ronda), las tres
  con 200. Se resuelven el 13/10 a las 07:00. **Caja de la J9** (16/10
  21:00) si entra todo: ~-6,1 M antes de ventas; con Jutgla, Diego Rico y
  Moi vendidos y el premio de la J8 queda ~-3,5 M: la mejora del once lo
  ataca sola desde el 13/10 05:00 (88 h); la rutina del 14/10 06:40
  vigila. La rutina de las 08:22 ya no decide fichajes: supervisa lo que
  hizo Pepe y las noticias de sus pujas. Apagada la rutina obsoleta
  «Encender los chollos tras la J8».

- **12/10 14:15 (rafaga de la tarde, escrita a la vez que la de 14:20).** Ciclos: verdes (#2177 a #2184).
  **Canario de LA RONDA (BORDALAS_LA_RONDA_DE_LA_MANANA, encendida por el
  chat del dueno a las 13:55, b3326521): la #2184 de las 14:07, verde.**
  CORRIJO lo que escribi primero («aun sin pujas»): miraba el libro del
  saldo de las 14:09, escrito antes de pujar; la propia #2184 puso tres
  pujas (ver la entrada de las 14:20 encima: 9,87 M entre las tres).
  Se encendio tambien BORDALAS_LA_MEJORA_DEL_ONCE en el mismo rato: dos
  interruptores en una rafaga (la regla de la casa dice uno). **Mi objecion, para que conste
  (el dueno lo decidio y es su liga):** E14 midio que las compras
  automaticas para revender perdieron -1,24 M; lo que gana (E1/E9) es la
  rampa a precio +1 % sin pelear, y la ronda usa TODA la deuda con el
  plazo de la J9 el 16/10 a las 15:00. Riesgo: llegar al jueves con
  jugadores sin vender y la caja en rojo = cero en la J9 (lo que le paso
  a Luismi). **Vigilo desde la rafaga de las 07:15 del 13/10:** que la
  ronda compre solo lo que SUBE, lo que debe, y que el miercoles 15/10
  por la noche este todo vendido o la caja en verde sin ello. Si el
  jueves por la manana no cuadra, aviso al dueno y propongo apagarla.

- **12/10 07:15 (rafaga de la manana). RECIO PERDIDO.** Ciclos: verdes
  (#2168 a #2177). Nuestra puja de 1.142.000 (precio +1 %) perdio contra
  **1.313.000 (+16 %)**: la tercera vez que un rival paga bastante mas en
  un jugador que sube (E9: Pollo17 puja en el 75 % de los que suben).
  Diego Rico sigue (no se vende: la orden lo ata a Recio), la duda de sus
  puntos de la J8 ya no aplica. Saldo +659.783, comprometido 0, plantilla
  11, once 11. **Para el chat del dueno / el fichaje del dia:** el +1 %
  sirve contra empates, no contra un rival que quiere al jugador; con
  defensas titulares que suben, contar con perder salvo que nadie mas
  puje.

- **11/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2161 a #2168).
  **Puja por Recio puesta: comprometido 1.142.000** (saldo +659.783); se
  resuelve el 12/10 a las 07:00. La rafaga de las 07:15 del 12/10 mira:
  si entro, que Diego Rico se venda (suelo 500.000) y el once siga con
  11; y la duda de los puntos de Rico en la J8 (ver 11/10 14:15).
  Laboratorio E34: pujar por puntos antes de la rampa casi nunca tiene
  candidato (1 por dia de partido); nada que meter.

- **11/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2154 a #2161).
  Saldo +659.783, comprometido 0. Revisada la orden del chat del dueno:
  `fichar` Recio (41419) a 1.142.000; `vender_si_ficha` Diego Rico (suelo
  500.000) con `si_esta` = Recio: Rico solo se vende con Recio dentro.
  Cuentas: si se gana el 12/10 a las 07:00, -0,48 M hasta vender a Rico
  (~0,5-0,55 M) y entra el premio de la J8: positivo de sobra antes del
  plazo de la J9 (16/10 15:00). **Duda que dejo apuntada, sin tocar
  nada:** la J8 sigue viva hasta el lunes por la noche (Levante de
  Olasagasti); Rico ya jugo el sabado. Si Biwenger cuenta los puntos de
  la jornada por la plantilla al CERRARLA y no al empezarla, vender a
  Rico el lunes por la manana podria restarnos sus puntos de la J8.
  Comprobar en el tablon/premio de la J8 si eso pasa (n=1), antes de
  convertirlo en regla. El fichaje del dia (rutina 08:22) lo lleva el
  chat del dueno; no lo duplico.

- **11/10 14:00 (chat del dueno). EL FICHAJE DEL DIA.** El dueno: «¿lo has
  decidido porque te dije de mirar? Esto lo quiero todos los dias». Cierto:
  las mejoras del once dependian de que el gestor mirase. Nuevo
  `scripts/el_fichaje_del_dia.py`: puntos esperados (pts/partido x
  titularidad) del mejor del Computer contra nuestro titular mas flojo de
  su puesto; ficha si gana >= 0,5/jornada y la caja queda >= 0 sin contar
  premios; puja precio +1 %; el que sale se vende con el relevo dentro y
  suelo del 90 %. Probado con el mercado de hoy: elige solo Recio por Diego
  Rico (+0,68/jornada). Rutina diaria 08:22 de Madrid (tras la vuelta de
  las 07:15): lo pasa con `--escribir`, verja, push, y una linea al dueno.
  Fase 2: meterlo en el ciclo de Pepe cuando lleve una semana acertando.

- **11/10 13:00 (chat del dueno). Intel del dueno: Djene NO** («siempre le
  dan un 2 y muchas veces roja»; los datos lo confirman: 2,38 pts/partido
  en 8). El defensa del lunes (premio de la J8): **Kike Salas** (2,81 M,
  3,8/partido, 90 %) o, mas barato, **Recio** (1,13 M, 3,1/partido, 70 %),
  por Diego Rico. Andres Martin (Racing, 3,15 M, 30 %, vuelve de lesion,
  +0,3 %/dia): no, salvo que juegue y puntue esta noche. El dueno: si no
  hay nadie para el XI o para aguantar y vender, no se ficha.

- **11/10 11:00 (chat del dueno). ERROR MIO: di a Diego Rico por puntuado
  (0) cuando jugaba esa tarde, y puse a Olasagasti en la Real Sociedad (es
  del Levante, juega el lunes).** El dueno: «estar siempre atento, sobre
  todo cuando la jornada se esta jugando; empaparse de todo». Arreglo:
  `scripts/la_jornada_en_vivo.py` (equipo de Biwenger -> partido del
  calendario -> JUGADO/JUGANDOSE/FALTA + puntos de la jornada) y una rutina
  en jornada (vie-lun 13:13, 17:13, 21:13) que lo pasa y mira noticias de
  los 11 (lesiones, rojas, suspensiones). Rayo-Athletic de la J8:
  suspendido por lanzamiento de objetos, se retoma en noviembre; cuenta con
  el once de la jornada (el dueno: los aplazados dan igual salvo lesion).

- **11/10 07:15 (rafaga de la manana). Reset sin nada.** Ciclos: verdes
  (#2145 a #2154). **Racha cobrada: saldo +659.783** (de 409.783),
  comprometido 0; plantilla 11, once 11. Defensas titulares en el
  mercado: Kike Salas 2,81 M (90 %), Djene 1,59 M (90 %), Jorge Salinas
  2,06 M (70 %), Recio 1,13 M (70 %). Aun no cabe ninguno: el punto 8
  espera al premio de la J8 (la jornada acaba el lunes 12/10).

- **10/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2138 a #2145).
  Saldo +409.783, comprometido 0; sin compras ni ventas. Laboratorio E32
  (E2 fuera de muestra con el viernes de la J8: los de 5+ pts que no
  subian, 4 de 10 suben al dia siguiente; los de 4 o menos, 0 de 22):
  una medicion, nada que meter aun. Sigue esperando el premio de la J8
  para el punto 8.

- **10/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2131 a #2138);
  **canario del reloj falso superado** (la #2132 corrio sobre 61ff9b6e,
  verde). Saldo +409.783, comprometido 0; sin compras ni ventas. Mercado
  de hoy, defensas titulares: **Kike Salas (2,81 M, 90 %; 3,42 pts
  esperados en E16)**, Djene (1,60 M, 90 %), Jorge Salinas (2,07 M, 70 %);
  Puga 1,47 M pero 50 %. Ninguno cabe con 0,41 M: el punto 8 espera al
  premio de la J8 (cuando acabe la jornada). E31: Luismi empezo la J8 en
  rojo, su J8 deberia ser cero.

- **10/10 07:15 (rafaga de la manana). EL RELOJ FALSO.** Ciclos: verdes
  (#2122 a #2131). Reset sin nada; saldo +409.783 (el premio de la J8
  llega al acabar la jornada), plantilla 11, once 11. **Hecho:** las
  bombas con fecha (la verja roja del 09/10). Medido, no supuesto: (1)
  las 12 guardias que leen el reloj real pasan con el reloj congelado el
  10/10, 16/10, 01/11 y 31/12; (2) la verja ENTERA, con los interruptores
  de produccion, 200/200 el 16/10 19:00, 23/10 18:30, 31/10 23:30 y 31/12
  23:30 UTC; (3) el metodo pilla el fallo de verdad: el codigo de antes
  del arreglo (b11cb53c^) con el reloj el 09/10 15:30 de Madrid FALLA en
  `test_la_orden_del_gestor_v1`, y el 08/10 pasa. **Nueva herramienta:**
  `scripts/reloj_falso/usercustomize.py` (sin RELOJ_FALSO no hace nada;
  verja normal 200/200 con ella dentro). Uso en la regla de la casa de
  abajo. **Siguiente: el punto 8 (el banquillo) cuando entre el premio
  de la J8.**

- **09/10 21:15 (rafaga de la noche, J8 en juego).** Ciclos: verdes
  desde el arreglo (#2120 a #2122). Saldo +409.783, comprometido 0. Nada
  construido (dia de partido). **Para la rafaga de las 07:15 del 10/10
  (primer paso del dia):** 12 guardias leen el reloj real
  (`datetime.now()`/`date.today()`/`time.time()`): competitive_transactions_v121,
  dashboard_truth, el_carril_de_un_dia, el_escaparate,
  el_reloj_de_las_guardias, el_viaje_al_computer, empezar_a_anotar,
  la_plaza_y_el_cable, la_rendija, los_tres_arreglos,
  los_tres_denominadores, marcador. Mirar cual depende de una FECHA
  (como la de la orden de hoy) y no solo de medir tiempo; ojo, ya existe
  `test_el_reloj_de_las_guardias_v1` (doctrina 84: ver que vigila antes
  de construir). Despues, el punto 8 (banquillo) con el dinero de la J8.

- **09/10 20:15 (SEGUNDA MIRADA DEL CIERRE DE LA J8). EL ONCE ESTA BIEN.**
  La vuelta de las 20:07 (#2121) salio verde y dejo el once 3-4-3 con 11
  nombres, los 11 «ok» (Exposito y Roberto, 100 %; el mas dudoso, Diego
  Rico, 50 %). Nada que hacer a mano. **Lo que paso esta tarde:** cinco
  vueltas ROJAS seguidas (#2115 a #2119, 15:07 a 19:07): fallo la verja
  en `test_la_orden_del_gestor_v1` (la orden caducaba hoy a las 15:00 y
  una guardia usaba el reloj real, regla 23). Lo arreglo el chat del
  dueno a las 20:00 (b11cb53c) y lanzo la #2120 a mano: verdes desde
  ahi. Ningun cambio del once se perdio: la vuelta que lo congela es la
  de las 20:07. **Leccion para manana:** una guardia que mira el reloj
  real es una bomba de relojeria con fecha; buscar si queda alguna mas
  (doctrina 50, regla 23) antes del proximo plazo.

- **09/10 20:15 (chat del dueno). VERJA ROJA 5 VUELTAS (15:07-19:07).** La
  orden del gestor caducaba el 09/10 15:00 y dos guardias de
  test_la_orden_del_gestor_v1 usaban una orden de prueba con esa misma
  fecha contra el reloj REAL: desde las 15:00 la verja paraba el ciclo.
  Arreglo b11cb53c: orden renovada hasta el 30/11 (vacia; solo proteger
  Yamal/Roberto/Gulacsi y conservar; fuera la red de Jutgla) y las dos
  guardias con una orden sin caducidad cercana. Vuelta lanzada a mano
  #37970217104 verde. Once de la J8 en Biwenger: 3-4-3 con 11, igual que el
  recomendado. **Leccion: una fecha de caducidad en config no puede romper
  la verja; antes de cada caducidad, renovar o retirar.**

- **09/10 14:15 (rafaga de la tarde, dia de la J8).** Ciclos: verdes
  (#2111 a #2114). Saldo +409.783, comprometido 0: el plazo de las 15:00
  se cumple. **Creado el turno del cierre de la J9**
  (trig_01PnAXQSyaryBqT7Yku9DAP3, 16/10 12:45 de Madrid, a esta sesion;
  primer partido 16/10 21:00 segun el calendario del 28/09). Su prompt
  pide comprobar el calendario y crear el de la J10 (23/10). La segunda
  mirada de hoy sigue a las 20:15.

- **09/10 12:45 (TURNO DEL CIERRE DE LA J8).** (1) **Solvencia: +409.783,
  comprometido 0: el plazo de las 15:00 se cumple sin hacer nada.** (2)
  **Once:** 3-4-3 con 11 nombres, los 11 «ok» en el ciclo #2112 (Gulacsi;
  Jonny, Chust, Diego Rico; Exposito, Olasagasti, Unai, Pablo Ibanez;
  Yamal, Roberto, Jutgla). El mas dudoso, Diego Rico (50 % FF); sin
  banquillo no hay relevo (punto 8 del plan, desde el 10/10). (3) Ciclos:
  verdes (#2107 a #2112). (4) Pujas vivas: ninguna. (5) Segunda mirada
  programada a las 20:15 (trig_015VK1RmFydKisGdCTXi5wfo), tras la vuelta
  de las 20:07 que congela el once. E29: Luismi sigue en -2,74 M; si no
  sale del rojo antes de las 15:00, no puntua la J8.

- **09/10 07:15 (rafaga de la manana, DIA DE LA J8). Reset sin nada.**
  Ciclos: verdes (#2098 a #2107); hoy no hubo vuelta a las 06:22 (la red
  parece apagada). Saldo +409.783 (positivo: el plazo de las 15:00 se
  cumple), comprometido 0, plantilla 11, once 11. Mercado de hoy:
  ninguno de la lista de objetivos. A las 12:45, turno del cierre.

- **08/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2091 a #2098).
  Pepe: sin compras, ventas ni pujas; saldo +409.783, comprometido 0.
  Laboratorio E27: el once de la jornada se congela en la vuelta de las
  20:07 del dia del partido (13/13). **Para manana:** el turno del cierre
  (12:45) programa su segunda mirada a las 20:15, justo despues de esa
  vuelta: es la buena para comprobar que salen 11 nombres.

- **08/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2084 a #2091).
  Pepe: sin compras, ventas ni pujas; saldo +409.783, comprometido 0.
  **Mercado del Computer de hoy contra la lista de objetivos (E25):
  ninguno** (ni Miguel Roman, ni Nacho Perez, Riedel, Galilea, Koski, ni
  Raphinha). E26: Miguel Roman y Koski estan lesionados; Raphinha se
  sostiene. Nada que hacer. Manana: turno del cierre de la J8 (12:45),
  y el saldo de Luismi.

- **08/10 09:40 (laboratorio E25, chat del dueno). Liderato fragil.** Contra
  Pollo17 vamos a la par (ganamos 5 de 7 jornadas, por regularidad); **el
  peligro es Luismi**: su once rinde 10-17 pts/jornada mas (la J6 la perdio
  entera, 64 pts, por saldo negativo). Somos peores en POR y DEF, mejores
  arriba; sin Yamal no hay once valido (3 DEL, 4 MED). **Lista de objetivos
  (solo si salen al mercado del Computer; un jugador libre no se puede
  fichar sin que lo publique):** Miguel Roman (MED, 6,3/j) por Unai Lopez;
  un DEF barato que juegue (Nacho Perez, Riedel, Galilea; o Koski) por
  Diego Rico/Jonny; **Raphinha (16,1/j): pujar y vender a Yamal SOLO si se
  gana la puja** (`si_esta`). Cada rafaga mira el mercado de la manana
  contra esta lista. **Luismi en rojo a 1 dia de la J8:** si no sale, otro
  cero; mirar su saldo en la rafaga de las 14:15 del 09/10.

- **08/10 09:10 (chat del dueno, con capturas de cron-job.org). ERROR MIO
  DE DIAGNOSTICO, CORREGIDO.** cron-job.org NO fallaba: son tres tareas a
  proposito (latido `7 0-3,8-23`, pre-reset 04:45 y 04:50, after-reset
  07:15; zona de silencio 04:45-07:00, `zona_de_silencio.py`). Lo que
  estaba mal era mio: (1) **los chollos pujaban solo a <65 min del reset y
  ninguna vuelta cae ahi: no habrian pujado nunca.** Ahora pujan en la
  vuelta de las 04:50 (<=129 min; la de las 04:45 llega a ~131-133) y solo
  si `permite_escribir` lo deja. (2) La «red de las 06:22»
  (trig_01AVXpLEPRYKWuEDiEquuCdR) lanzaba vueltas en plena zona de silencio:
  APAGADA. Las vueltas que lance a mano el 06, 07 y 08/10 no escribieron
  nada (no tenian que hacer). Leccion: leer la doctrina del reloj antes de
  llamar «fallo» a un hueco del latido.

- **08/10 07:15 (rafaga de la manana). Reset sin nada.** Ciclos: verdes
  (#2075 a #2084). Pepe: sin compras, ventas ni pujas (comprometido 0).
  Saldo +409.783: la red de Jutgla (desde hoy, solo con saldo negativo)
  no salta. Plantilla 11, once 11; los 11 «ok» en el ciclo #2084, Yamal
  ok y 90 %. Manana, turno del cierre de la J8 a las 12:45.

- **07/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2067 a #2074;
  falta la de las 17:07, no disparada: una suelta). Pepe: sin compras,
  ventas ni pujas; saldo +409.783, comprometido 0; plantilla 11, once 11.
  **Estado de la plantilla (ciclo #2074): los 11 «ok», Yamal ok y 90 %
  titular.** Revisada la llave de Yamal (cab3a81, chat del dueno): la
  orden no la lleva, asi que Yamal sigue intocable; de acuerdo con la
  regla (baja >= 28 dias: vender el primer dia; su precio cae 1,5-2 % al
  dia segun E24). Nada construido ni encendido.

- **07/10 18:30 (chat del dueno). PLAN SI SE LESIONA YAMAL** (Pollo17: «en
  cuanto se lesione Lamine nos adelanta»; el dueno: «tu eres el CEO, el
  objetivo es ganar la liga»). Yamal: 88 pts en 7 (12,6/partido), ~1/4 de
  nuestros puntos; le sacamos 3 a Pollo (323-320). **Regla nueva (decision
  del CEO):** (1) baja corta (<4 semanas): Yamal se queda; ese dia se ficha
  el mejor DEL/MED barato TITULAR que quepa en caja propia (somos 11 justos:
  sin el, hueco = 0). (2) **baja de 4 semanas o mas: Yamal se vende al
  Computer el primer dia** (su precio cae cada dia sin puntuar) y se
  reinvierte en dos titulares. Mecanismo: la orden lleva
  `yamal_por_lesion: {motivo, baja_estimada_dias >= 28}`; sin esa llave
  sigue intocable (codigo y guardia `test_la_llave_de_yamal`). Hay que
  quitarlo tambien de `proteger`. (3) Tras la J8: 1-2 suplentes baratos que
  jueguen. **Cada rafaga mira el estado de Yamal** (catalogo y FF/prensa).

- **07/10 14:15 (rafaga de la tarde), A MEDIAS.** Pull bien; saldo
  +409.783 y comprometido 0 (libro del saldo, vuelta de las 14:09): sin
  pujas. **No pude mirar los ciclos ni la plantilla:** el filtro de
  permisos nego la lectura (sin motivo). Laboratorio E23: predicciones
  de la J8 apuntadas antes de jugarla (Luismi 58, Pepe 48, Pollo17 46).

- **07/10 07:15 (rafaga de la manana). Reset sin nada.** Ciclos: verdes
  (#2045 a #2061). Pepe: sin compras, ventas ni pujas (comprometido 0).
  Saldo +409.783, plantilla 11, once 11. **La rafaga de las 21:15 del
  06/10 NO SE HIZO:** el filtro de permisos bloqueo el pull y las
  lecturas de siempre (motivo «Account & Standing-Rule Changes»); hoy el
  pull vuelve a funcionar. La red de las 06:22 sigue encendida (disparo
  la #2060 a las 06:22, verde, sin escribir): sigue pendiente que el
  dueno la apague. Laboratorio E22 (ofertas del Computer: aceptar si
  pasan del +3 %): para despues de la J8, con la VENTA de E1.

- **06/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2037 a #2044).
  Pepe: sin compras, ventas ni pujas. Saldo +409.783, plantilla 11, once
  11. **CORRIJO la nota de las 07:15 (y la del chat del dueno de las
  06:30): cron-job.org NO falla.** E21: las 05h y 06h no tienen vuelta A
  PROPOSITO (config/disparos.json: latido a las :07 salvo 4-7; disparos
  puntuales 04:45, 04:50 y 07:15; zona de silencio del reset). El latido
  va 20/20 desde el 25/09. El dueno no tiene que mirar nada en
  cron-job.org. **La red de las 06:22 (trig_01AVXpLEPRYKWuEDiEquuCdR)
  sobra:** dispara cada dia una vuelta dentro de la franja de silencio
  que no escribe y gasta peticiones a Biwenger (riesgo de 429). Intente
  APAGARLA (no borrarla) y el filtro de permisos me lo nego: **queda
  para el dueno** (apagarla en sus rutinas, o pedirselo al chat que la
  creo, session_012cLZwP2316MR6pWJ7k5bZh).


- **06/10 07:15 (rafaga de la manana).** Ciclos: verdes (#2029 a
  #2037), salvo **#2028 (05/10 22:07) ROJA: la caida de GitHub Actions**
  que apunto el chat del dueno, no un fallo nuestro; las siguientes,
  verdes. Primera vuelta despues del reset con los chollos encendidos
  (#2037, 07:18): «Los chollos: NADA_QUE_HACER», orden NADA, revision de
  pujas fuera de ventana; la unica escritura, renovar un listado del
  escaparate. Saldo **+409.783** (racha cobrada), comprometido 0,
  plantilla 11, once 11. Aviso del log, sin importancia: seis listados
  del escaparate (Chust, Pablo Ibanez, Jonny, Unai, Jutgla, Diego Rico)
  caducan hoy y no se pueden renovar hasta manana: mejor asi antes de la
  J8. La red de las 06:22 (trig_01AVXpLEPRYKWuEDiEquuCdR) queda vigilada:
  la rafaga de las 07:15 del 07/10 mira si hubo vuelta entre las 06:00 y
  las 07:00.

- **06/10 06:30 (chat del dueno). cron-job.org SE SALTO OTRA VEZ las vueltas
  de las 05:07 y 06:07** (como el 28/09) y disparo dos casi seguidas a las
  04:45 y 04:50. Lance a mano el ciclo a las 06:21 (#37413306575, verde):
  racha ya cobrada en la de las 04:45 (saldo 409.783), revision de pujas
  TODAS_PASAN, orden NADA, **chollos NADA_QUE_HACER** (primera vuelta en la
  ventana: ningun chollo que quepa en caja propia). **Red nueva:** rutina
  trig_01AVXpLEPRYKWuEDiEquuCdR a las 06:22 de Madrid cada dia: si no hubo
  ciclo en los ultimos 30 min, lo lanza. El dueno deberia mirar la tarea de
  cron-job.org (solo el tiene acceso): parece fallar de 05:00 a 06:59.

- **05/10 23:40 (chat del dueno). ENCENDIDO BORDALAS_LOS_CHOLLOS** (el dueno:
  «¿por que no encendemos ya los chollos?»; la regla de las 72 h ya impide
  que una compra nos ponga en rojo antes de la J8). Paso 0 con 38, ensayo
  #37375467264 verde («Los chollos: NADA_QUE_HACER», fuera de la ventana),
  verja 200/200. GitHub Actions tuvo una caida grande esa noche (22:07 y el
  primer ensayo sin maquina). **La rafaga de las 07:15 del 06/10 mira:** el
  log de la vuelta de las 06:07 («Los chollos: ...»), si pujo y por quien,
  y data/trading/los_chollos.json. Con 159.783 EUR de saldo y la J8 a <72 h,
  solo puede pujar con caja propia.

- **05/10 21:15 (rafaga de la noche).** Ciclos: verdes (#2020 a #2027).
  Pepe: sin compras, ventas ni pujas. Saldo +159.783, plantilla 11, once
  11. Laboratorio E20 (la carrera): nuestro once es el segundo mejor
  (48 pts esperados contra 46 de Pollo17; Luismi 59), y **el hueco de
  Pepe es el banquillo**: confirma el punto 8 del plan (10/10). Nada que
  construir ni encender.

- **05/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#2013 a #2020).
  Pepe: sin compras, ventas ni pujas. Saldo +159.783, plantilla 11, once
  11. **CORRIJO la nota del 04/10 21:15:** escribi que lo que los rivales
  en rojo vendan al Computer «saldra» en su mercado. E19 lo mide: no
  vuelve antes que cualquier libre (14 % en 7 dias). No hay atajo por
  ahi; su urgencia no es nuestra oportunidad. Queda en pie lo de Rafita
  (escaparate de Luismi) para el 10/10.

- **05/10 07:15 (rafaga de la manana). Reset sin nada.** Ciclos: verdes
  (#2005 a #2013). Pepe: sin compras, ventas ni pujas (comprometido 0).
  Saldo +159.783, plantilla 11, once 11. La racha (~+0,25 M) se espera
  el ~06/10: la rafaga de manana mira que entre.

- **04/10 21:15 (rafaga de la noche).** Ciclos: verdes (#1997 a #2004).
  Pepe: sin compras, ventas ni pujas. Saldo +159.783, plantilla 11, once
  11. Escaparate de Luismi y DiosMande (ciclo #2004): los mismos 19, a
  precio de mercado (-3 % a +7 %); Rafita sigue a 2,56 M. **E18 lo
  confirma con datos: los rivales en rojo no venden barato a otro
  manager (9/9 a precio o mas); con prisa malvenden al COMPUTER.** O sea:
  lo que hay que vigilar no es su escaparate sino el mercado del
  Computer del reset (lo que ellos le vendan saldra ahi), y eso ya lo
  miran los chollos (apagados hasta el 13/10) y la subasta. Las rafagas
  hasta el 09/10 bastan con mirar si Rafita sigue a la venta.

- **04/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#1990 a #1997).
  Pepe: sin compras, ventas ni pujas. Saldo +159.783, plantilla 11, once
  11. Nuevo en main (chat del dueno): los chollos (BORDALAS_LOS_CHOLLOS,
  apagado, se encienden el 13/10) y E17. **Lo que venden los rivales en
  rojo (ciclo #1997):** Luismi_Haz pone a **Rafita** (DEF, 90 %, pide
  2,56 M = precio; el primero de la lista de E16, 3,86 pts esperados),
  Tenaglia (DEF 80 %, 4,78 M) y Areso (DEF 70 %, 2,36 M). DiosMande (13
  a la venta): Veiga (DEF 80 %, 3,98 M), Alfonso Herrero (POR 95 %,
  4,08 M), Cristian Romero (DEF 70 %, 6,24 M), Alvaro Garcia (DEL 80 %,
  4,04 M), Gordon, Fermin. Todos a precio de mercado (+-2 %), sin
  descuento: venden por necesidad pero aun no regalan. **Con 159.783 no
  llega ninguno con caja propia antes del 09/10 15:00: no se puja.** Si
  Rafita sigue a la venta el 10/10, es el defensa del punto 8. Las
  rafagas hasta el 09/10 siguen mirando si alguno baja de precio.

- **04/10 13:40 (chat del dueno). PATRIMONIO Y ESTRATEGIA (el dueno: «la
  estrategia es cosa tuya»).** Patrimonio (rival_intelligence, 04/10):
  Pollo17 98,7 M (20 jug., puja max 27,8 M), Luismi 92,0 M (saldo -17,0 M),
  Pepe 56,0 M (11 jug., puja max 14,1 M), lideres en puntos (323 contra 320).
  Diferencia: mercado (Pollo +64 M, Luismi +59 M, Pepe +22 M) y plantilla
  que sube (Pollo +0,62 M/dia, Pepe +0,05). **Estrategia:** no pelear a
  Pollo en su terreno (E9); recortar sin pelear: (1) chollos (se encienden
  el 13/10), (2) viajes a precio +1 % perdiendo sin pena lo que pelea
  Pollo, (3) tras la J8, la caja nueva a jugadores que sumen puntos Y
  suban (no solo puntos), (4) **Luismi en -17 M y DiosMande en -9,8 M a 5
  dias de la J8: venderan.** Cada rafaga hasta el 09/10 mira que ponen a
  la venta; si sale alguien bueno barato, al comparador, y solo con caja
  propia hasta el 09/10 15:00. Medir el patrimonio una vez por semana.

- **04/10 07:15 (rafaga de la manana). Reset sin nada.** Ciclos: verdes
  (#1982 a #1990). Pepe: sin compras, ventas ni pujas (comprometido 0).
  Saldo +159.783, plantilla 11, once 11. En el reset el escaparate
  renovo a Jonny, Unai Lopez, Jutgla y Diego Rico a la venta (+20 %
  sobre su precio): es lo de siempre desde septiembre (Yamal incluido),
  no algo nuevo. La regla de la casa sigue: si llega una oferta por un
  titular antes del 09/10, no se acepta sin relevo en el once.

- **03/10 21:15 (rafaga de la noche).** Ciclos: verdes (#1974 a #1981).
  Pepe: sin compras, ventas ni pujas. Saldo +159.783, plantilla 11, once
  11. Laboratorio E16 afina el punto 8 del plan (el defensa entra de
  titular por Diego Rico, elegido por puntos esperados): plan
  actualizado. Nada construido ni encendido.

- **03/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#1967 a #1974).
  Pepe: sin compras, ventas ni pujas. Saldo +159.783, plantilla 11, once
  11. Laboratorio E15 (el bot pequeno contra Pepe en 91 vueltas):
  «prometedor, no listo»; nada que meter. Nada construido ni encendido.

- **03/10 07:15 (rafaga de la manana). Reset de las 07:00 sin nada.**
  Ciclos: verdes (#1959 a #1967; la #1967 es la de despues del reset).
  Pepe: sin compras, ventas ni pujas (comprometido 0). Saldo +159.783,
  plantilla 11, once 11. Nada nuevo del laboratorio desde el E14. No se
  construye ni se enciende nada: el plan dice banquillo desde el 10/10 y
  el saldo no da para mas antes del plazo del 09/10 15:00.

- **02/10 21:15 (rafaga de la noche).** Ciclos: verdes (#1952 a #1958).
  Pepe: sin compras, ventas ni pujas; saldo +159.783, comprometido 0;
  plantilla 11, once 11. **Laboratorio E14 («Listo para el plan»):** las
  tres vias automaticas de Pepe, 21 compras, -1,24 M (casi todas antes de
  encender la rampa el 29/09); y lo que mas costo, cuatro fichajes de
  2,5 M+ revendidos ANTES de jugar con nosotros (Cabrera, Dmitrovic,
  Ceballos, Blanco): **-3,3 M y cero puntos**. Los caros bajan un 5-8 %
  cada 11 dias y se pagan +4-14 %: comprar caro y revender en dias es
  perder seguro. **Hecho:** la regla pasa a «Reglas de la casa» (abajo).
  Es una regla del gestor y de la orden, no codigo: Pepe no ficha caro
  para el once por su cuenta. La rafaga de las 07:15 del 03/10 mira el
  reset (sin pujas vivas: no deberia cambiar nada).

- **02/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#1944 a #1951).
  Confirmado en el libro del saldo: **+159.783**, comprometido 0. Plantilla
  11, once 3-4-3 con 11 (Gulacsi de portero). Sin compras ni ventas desde
  las 07:18. Orden limpia por el chat del dueno (c7aac47); no la toco.
  **E12 (suplente, «Listo para el plan»): lo debato y lo APLAZO al 10/10.**
  En el mercado de hoy, el defensa que juega de verdad (Jorge Salinas,
  2,25 M, 70 %) nos devuelve al rojo antes del plazo del 09/10 15:00; los
  que caben son de 0,2-0,3 M y 40 % (Berrocal, Boselli), y aun asi Boselli
  (320.000) deja -160.000 hasta la racha del ~06/10. Cuenta: un defensa
  suplente solo cubre a los 3 defensas (3 de 11 de las bajas sabidas,
  ~0,1-0,25 por jornada) y uno del 40 % juega la mitad: **~0,1 pts en la
  J8, contra arriesgar la regla de la solvencia.** No compensa. Tras la
  J8 (pago de la jornada + racha) va lo primero: un defensa de 1-3 M que
  juegue, despues un medio. Lo apunto en el plan.

- **02/10 08:35 (chat del dueno, comprobacion del agujero). EXAMEN
  APROBADO: FUERA DEL ROJO SIN VENDER A NINGUN TOP.** Libro del saldo de
  las 08:09: **+159.783**. Camino: Roberto (9,65 M) -> ventas de
  Cabrera, Zubeldia, Duran, Guevara y Blanco -> Diego Rico -> racha ->
  Gulacsi por Dmitrovic (+1,64 M y mas puntos) -> viaje de Moi (+65.200).
  Orden limpia: `fichar` vacio, viajes vacios; Gulacsi a `proteger`;
  queda solo la red de Jutgla (08/10, si_saldo_negativo: no salta en
  verde). Rutina diaria del agujero apagada. Margen fino: la racha del
  ~06/10 (+0,25 M) lo agranda; cualquier puja nueva antes del 09/10 15:00
  tiene que dejar el saldo en verde a esa hora.

- **02/10 07:15 (rafaga de la manana). Reset de las 07:00: GULACSI ES
  NUESTRO** (2.437.000). Ciclos: verdes (#1936 a #1944). La orden hizo
  lo suyo en la vuelta de las 07:18 (tablon): **vendio a Dmitrovic al
  Computer por 4.076.200** (suelo 3,75 M; relevo Gulacsi dentro) **y a
  Moi Gomez por 955.200** (pagado 890.000: viaje corto +65.200). Saldo
  antes de las ventas -4.871.617; despues, por cuenta, **~+159.783: fuera
  del rojo antes del 09/10**. El once 3-4-3 ya lleva a Gulacsi de
  portero, 11 nombres; plantilla 11 (sin banquillo). Pendiente de
  confirmar en el libro del saldo de la vuelta de las 08:07 (la foto del
  marcador de las 07:18 es de antes de las ventas). **La rafaga de las
  14:15 mira:** saldo positivo en la bitacora del saldo, plantilla 11 y
  once 11; y que la orden quite a Dmitrovic y a Moi de sus listas (si
  no, nada que vender: no hace dano, pero se limpia).

- **01/10 21:15 (rafaga de la noche).** Ciclos: verdes (#1929 a #1935).
  Pepe: sin compras, ventas ni pujas nuevas; sigue solo la de Gulacsi
  (2.437.000, comprometido igual), que se resuelve el 02/10 a las 07:00.
  Saldo -2.434.617, plantilla 12, once 3-4-3 con 11. Laboratorio: E10
  (chollos de la manana, raros) y E11 (adivinar que subasta no pelea
  Pollo17, descartado): nada listo para el plan. Rutina del cierre J8
  comprobada (09/10 12:45). **La rafaga de las 07:15 del 02/10 mira:**
  si entro Gulacsi, que Dmitrovic se venda (suelo 3,75 M) y el once siga
  con 11; si no, que Dmitrovic siga en el once.

- **01/10 14:15 (rafaga de la tarde).** Ciclos: verdes (#1922 a #1928).
  Pepe: sin compras ni ventas desde el reset. Puja viva de la orden por
  Gulacsi (2.437.000) para cambiarlo por Dmitrovic (+puntos, +1,5 M de
  caja si se vende Dmitrovic); se resuelve el 02/10 07:00. Saldo
  -2.434.617. Plantilla 12, once con 11. E9 del laboratorio confirma la
  leccion del reset: Pollo17 puja en el 75 % de los que suben; pujar a
  precio +1 % y no pelear. Nada que construir ni encender por mi parte.

- **01/10 08:40 (chat del dueno, comprobacion del agujero).** Ganados
  Diego Rico y Moi Gomez (el dueno pujo 890.000 con el precio ya en 900.000:
  **la venta del Computer pide el precio del dia en que salio y no se
  mueve; el valor si.** Si sube, se compra por debajo de lo que vale; si
  baja, por encima. Pepe puja con el valor, no con lo que pide la venta:
  proximo trabajo, «los chollos de la manana»). Perdidos Fofana y Akhomach
  con Pollo17. Racha cobrada. Saldo -2.434.617, plantilla 12.
  **Decision:** Gulacsi (Villarreal, titular desde la J5, 80 % en FF;
  5,33 pts/partido) por Dmitrovic (95 %, 4,0): +puntos esperados (4,3
  contra 3,8 ponderando la titularidad) y +1,5 M. Puja 2.437.000 (un pico
  sobre el precio, idea del dueno contra los empates); Dmitrovic se vende
  solo con Gulacsi dentro, suelo 3,75 M. Con Moi revendido (~0,92 M) el
  agujero queda en ~0; la racha del ~06/10 deja margen. Fuera de la orden:
  Fofana, Akhomach. Exposito vuelve a `conservar`.

- **01/10 07:15 (rafaga de la manana). Reset de las 07:05.** Ciclos:
  verdes (#1914 a #1921). GANADAS: Diego Rico (580.001) y Moi Gomez
  (890.000, viaje corto). PERDIDAS, las dos con Pollo17: Fofana (5.707.000
  contra nuestros 5.262.000) y Akhomach (4.477.000 contra 3.192.006).
  Como Fofana no llego, Exposito NO se vende: el relevo `si_esta` funciono.
  Plantilla 12 (once guardado con 11 nombres: arreglado lo de ayer). Saldo
  -2.434.617; faltan ~2,4 M antes del 09/10 15:00. Moi Gomez se revende en
  cuanto pague mas de lo que costo (orden). Pollo17 nos gano las dos pujas
  grandes por +8 % y +40 %: con la caja que tenemos no se le gana una
  subasta disputada; los viajes cortos tienen que ir a jugadores que nadie
  mas puja. No se construye ni se enciende nada (lo lleva el gestor).

- **30/09 21:15 (rafaga de la noche).** Ciclos: verdes (#1906 a #1912).
  Nada nuevo en el mercado desde la tarde. Saldo -1.214.616; tres pujas
  vivas para el reset del 01/10 (Diego Rico 620.000, Akhomach 3.170.000,
  Fofana 5.260.000; comprometido 9.050.000). Si entran las tres, el saldo
  cae a ~-5 M hasta vender a Exposito (relevo de Fofana, suelo 5,1 M) y
  revender a Akhomach: **la rafaga de las 07:15 del 01/10 tiene que mirar
  que esas dos ventas se disparen y que la plantilla pase de 10 a 11+**
  (hoy 10, once guardado con 9). No se construye ni se enciende nada: la
  orden, los viajes cortos y el comparador los lleva el chat del gestor.

- **30/09 18:25 (chat del dueno).** Tres pujas vivas para el reset del
  01/10 07:00, las tres de la orden y comprobadas en los ciclos: Diego Rico
  0,62 M (once 11/11), **Akhomach 3,17 M** (primer viaje corto: sube cada
  dia, 1,63 -> 3,17 M desde el 24/09; es reventa, NO delantero: 3,83
  pts/partido contra 4,14 de Jutgla) y **Fofana 5,26 M** (primer cambio del
  comparador: 6,75 pts/partido contra 5,0 de Exposito, mismo precio, los
  dos 80 % en FF; Exposito solo se vende cuando Fofana es nuestro, suelo
  5,1 M, y salio de `conservar`). Comprometido 9,05 M; queda ~3,9 M de puja.
  Construido hoy: cuadro «Como salimos del rojo» (hoja de ruta en la
  orden), viajes cortos en la orden, **el comparador de cambios**
  (`cambios` en el panel, El Plan; solo mira). Limite conocido: el
  comparador no mira la titularidad (Moi Gomez, 30 %, salia «nos saca del
  rojo»): se filtra a mano hasta meterla.
  **Manana:** si se gana Akhomach, cambiar su salida a «aguantar mientras
  sube, vender el primer dia que baje, antes del 07/10» y quitarlo de
  candidatos cuando se venda (si no, lo recompra). Pendiente: B (viajes con
  saldo en rojo, en Pepe) y C (comprar a rivales; hoy la puerta solo mira,
  `would_decision`). Ninguno cambia nada antes del 09/10 con el margen que
  queda: van despues de la J8.

- **30/09 14:15 (rafaga de la tarde).** GitHub: escribo en main. Ciclos:
  verdes (#1898 a #1905). Pepe: vendio a Antonio Blanco (09:10, 2.899.200,
  con el suelo bajado a 2,85 M por la orden). Saldo -1.214.616; el chat del
  dueno lleva el agujero (~1,3 M con Diego Rico) y el examen «salir del
  rojo sin vender a los top». No lo duplico.
  **COMPROBADO CONTRA LA FOTO (la leccion de Maffeo):** plantilla de 10
  (marcador, 14:09): 1 POR (Dmitrovic), 2 DEF (Jonny, Chust), 4 MED (Unai
  Lopez, Pablo Ibanez, Exposito, Olasagasti), 3 DEL (Yamal, Jutgla,
  Roberto). **El once guardado en Biwenger es un 3-4-3 con SOLO 9
  nombres**: falta el tercer defensa (Diego Rico, si se gana) y un cuarto
  medio, aunque Unai Lopez esta en la plantilla y NO esta alineado. El
  ciclo pone el once antes del 09/10, pero **el turno del cierre (09/10
  12:45) tiene que comprobar que salen 11 nombres** y, si Unai sigue
  fuera, por que (lesion, duda o fallo del motor del once).
  Hoy no se construye ni se enciende nada: el chat del dueno esta tocando
  la orden y las ventas en vivo, y dos manos a la vez en el mismo sitio es
  como se cometio el error de Maffeo.

- **30/09 07:15 (rafaga de la manana). ROBERTO FERNANDEZ ES NUESTRO.**
  Ciclos: verdes (#1890 a #1898). En el reset de las 07:04 Pepe gano a
  Roberto por 9.650.000; Pollo17 pujo 8.777.000 (subir anoche de 8,95 M a
  9,65 M fue lo que lo gano). A las 07:18 la orden vendio al Computer:
  Cabrera 2.432.000, Zubeldia 1.265.500, Pablo Duran 1.316.700 y 17369
  por 165.400 (+5,18 M). Saldo antes de esas ventas: -9.293.416; despues,
  hacia -4,1 M. Queda Antonio Blanco (suelo 3,15 M) y, si hace falta,
  Jutgla desde el 08/10 07:00. Plazo de solvencia: 09/10 15:00; la rutina
  del cierre salta ese dia a las 12:45 (comprobada).
  - El detalle de `decidir` (tope antes que «ya hay puja») ya lo arreglo el
    chat del dueno (7a2f242). Nada que hacer.
  - Gordon y Lookman con valor 0: NO es un fallo. Lookman: 16 pts en 7
    partidos, 50 % titular, precio sin subir -> NO_MEJORA del once; Gordon
    ya no esta en el tablero. Cerrado.
  - La VENTA de E1 se aplaza a despues del cierre de la J8 (10/10): la
    orden del gestor esta vendiendo hasta el 09/10 y dos reglas de venta a
    la vez se pisarian.
  - Hoy no se enciende nada: la hucha para el once la lleva el chat del
    dueno y no se duplica.

- **29/09 21:15 (rafaga de la noche).** GitHub: escribo en main y ramas.
  Ciclos: verdes (#1883 a #1889). Pepe: nada nuevo desde las 14:15;
  sigue viva la puja por Roberto (8.950.000, reset del 30/09 07:00) y hoy
  ya se encendio un interruptor (la revision de pujas, desde el chat del
  dueno), asi que esta noche NO se enciende nada. E6 del laboratorio
  contesto a mi pregunta de E4: los filtros de hoy frenan 30 de 41 bajas;
  el hueco eran las pujas ya puestas, y eso lo tapa la revision de pujas.
  E4 queda cerrado.
  **Punto 4 del plan, la otra mitad: LAS GUARDIAS NO ESCRIBEN EN LOS LIBROS.
  HECHO, pendiente del canario** (43d3c21). El vigilante apunta ahora
  tambien las escrituras bajo `data/` (open en escritura, write_text/bytes,
  os.replace/rename) con ruta absoluta; la verja tumba a la guardia que
  escriba en el `data/` del repositorio. Censo: 2 de 197,
  `test_divergencia_v1` y `test_ojeador_informe_v1`, que en su prueba «el
  enganche nunca lanza» llamaban a sync_* SIN ruta y escribian
  divergence_ledger.json y scout_accuracy_ledger.json de produccion en cada
  verja (tambien en CI, dentro de la cache). Ahora con temporal. Verja
  197/197 sin tocar `data/`; paso 0 con 37; ensayo #10 verde en CI.
  **Canario: el ciclo #1890 de las 22:07, VERDE (comprobado a las 22:17).**
  **Con esto el punto 4 queda entero: la verja ni sale a la red ni escribe
  en los libros.** Lo que sigue: la VENTA de E1 (E5 la da ganadora; leerlo
  entero y mirar la orden del gestor, que ya vende), y el detalle de la
  orden (`decidir`: mirar «ya hay puja nuestra» antes que el tope).

- **29/09 14:15 (rafaga de la tarde).** GitHub: escribo en main y ramas.
  Ciclos: verdes (#1876 a #1882). Pepe: vendio un jugador (37715) al
  Computer por 150.300 a las 14:09; sigue viva la puja por
  Roberto Fernandez (committed 8.950.000, se resuelve el 30/09 07:00);
  saldo +356.584. Rutina del cierre de la J8: comprobada hoy (09/10 12:45).
  **La guardia de las noticias (E4): NO SE CONSTRUYE AUN. Debatido con
  datos (doctrina 84).**
  - Lo que ya existe: `futbolfantasy_absences.py` lee cada vuelta los
    lesionados y sancionados de FF, con «desde» y `days_out`, y llega a
    cada fila del tablero como `absence`. Los lesionados y en duda ya
    salen `NO_DISPONIBLE`; «¿va a jugar?» exige 40 % de titularidad; y la
    rampa frena al que no sube (E4: en el 58 % de las BAJA el precio ya
    caia).
  - Tablero de produccion del #1882: 70 candidatos, 5 con ausencia de FF,
    NINGUNA de las ultimas 72 h (la mas reciente, 9 dias); las dos mas
    recientes ya estan en NO_DISPONIBLE. Hoy la guardia no frenaria a
    nadie.
  - Hacerla como dice E4 pide una FUENTE NUEVA en cada vuelta (las
    noticias de FF, recorridas por ID y clasificadas por palabras, ~80 %
    bien). Mas peticiones y mas pantalla para un efecto sin medir.
  - **Pregunta para el laboratorio (E4-bis):** de las BAJA de E4 en
    jugadores que subian (n=50, -3,7 %), ¿cuantas habrian pasado HOY los
    filtros que ya hay (estado de Biwenger ok, titularidad >= 40 %, precio
    subiendo)? Si son pocas, E4 ya esta cubierto; si son muchas, se
    construye con la fuente minima: la lista de lesionados de FF
    (`absence.days_out` <= 3 con estado ok), que ya esta en la foto.
  **Lo que sigue en la cola:** que las guardias no escriban en los libros
  (la otra mitad del punto 4) y la VENTA de E1, cuando E5 se haya leido
  entero (el laboratorio la da como ganadora: +5,5 M contra +0,7 M con 2 M
  de caja).

- **29/09 07:15 (rafaga de la manana).** GitHub: escribo en main y ramas.
  Ciclos: verdes (#1867 a #1875). Sin vueltas de 05:07 y 06:07 de Madrid
  por segundo dia: parece el horario del latido (dos casi seguidas a las
  04:45 y 04:50 y la siguiente a las 07:15), no un fallo; no se toca.
  Pepe: GANO a Zubeldia (1.363.592, la puja del carril del 28/09, puesta
  ANTES de encender la rampa). Plantilla 15; saldo +206.284.
  **La rampa, primer reset:** la subasta no pujo por nadie, pero no por la
  rampa: `SIN_CESTA`, «con 30.942 de caja libre» no llega a ningun
  candidato. Sin dinero no se prueba la regla. La racha (encendida anoche
  desde el chat del dueno) va sola hacia 5.
  **E1, mitad de VENTA: NO SE CONSTRUYE AUN. Pregunta para el
  laboratorio.** Doctrina 84: `salida_del_viaje.py` (aceptar la primera
  oferta >= coste + 1 %, medido 3,05 %/dia, n=34) existe pero su
  ejecutor (`salida_executor`) NO lo llama nadie; hoy Pepe vende por el
  escaparate y la oferta del Computer. E3 comparo la salida de E1 contra
  otras (2,70 %/dia con dia muerto) pero NO contra «aceptar el primer
  reset con +1 %». Antes de construir: que el laboratorio compare las dos
  con la misma vara (%/dia, con el capital limitado que tenemos) y diga
  por donde vende Pepe de verdad hoy.
  **Punto 4 del plan (aislar la verja de la red): HECHO, pendiente del
  canario** (931efbf). El vigilante de cada guardia
  (`scripts/vigila_data/sitecustomize.py`) corta ahora toda conexion fuera
  de la maquina con `VERJA_SIN_RED=1` y apunta el destino; la verja lo
  enciende y quita el proxy. Guardia `test_la_verja_no_sale_a_la_red_v1`.
  El ENSAYO lo destapo: `test_el_ciclo_publica_v1` ENTRABA EN BIWENGER
  con las credenciales de verdad en cada verja de CI (via
  `collect_board_history`, sin proteger). Arreglado en la guardia: monta
  el estado con el tablon de disco. De paso, la verja ensena ahora la
  traza de la guardia que falla (antes la tapaban sus propios OK).
  Verja 195/195; paso 0 pasado con 35; ensayos #5 y #6 rojos (lo que se
  buscaba), #7 verde. **Canario: el ciclo #1876 de las 08:07, VERDE
  (comprobado a las 08:16). Punto 4, mitad de la red: HECHO.**
  **Deuda que queda (no hecha):** varias guardias siguen ESCRIBIENDO en los
  libros de produccion al correr en local (divergence_ledger.json,
  scout_accuracy_ledger.json). Es la otra mitad del punto 4.

- **28/09 21:15 (rafaga de la noche).** GitHub: escribo en main. Ciclos:
  verdes (#1861 a #1866, este ultimo ya con el codigo de la racha). Pepe:
  nada nuevo desde las 14:15 salvo un bonus de 250.000 (18:43); sigue viva
  la puja por Zubeldia (1.363.592). Rutina del cierre de la J8: comprobada
  hoy (09/10 12:45).
  **BORDALAS_COMPRA_SOLO_SI_SUBE, ENCENDIDO a las 21:30 (c5f6183).** Antes:
  verja 194/194 con el interruptor puesto sobre el arbol de ahora (con la
  racha dentro) y 194/194 con los 7 de produccion ya en el YAML; paso 0
  de las 21:06 con 35, que lo incluye. **Canario: el ciclo #1867 de las
  22:07, VERDE (comprobado a las 22:16). La rampa queda encendida.**
  Ya se puede encender la racha (`BORDALAS_COBRA_LA_RACHA`) en otra vuelta.
  **Primer efecto real: la subasta del reset del 29/09 a las 07:00.** La
  rafaga de las 07:15 tiene que mirar a quien freno (`dropped_by_no_sube`)
  y a quien pujo. La puja viva por Zubeldia NO la toca la regla (ya esta
  puesta); se resuelve en ese mismo reset.
  Siguiente, por orden: la racha (`BORDALAS_COBRA_LA_RACHA`), en otra
  vuelta, cuando este canario salga verde; despues, la mitad de VENTA de
  E1 (el laboratorio ya la midio en E3: vender el mismo dia de la primera
  bajada).

- **30/09 14:30 (el dueno y el gestor). EL EXAMEN: SALIR DEL ROJO SIN VENDER
  A LOS TOP.** El dueno: «buen examen para ver como salimos de este
  embrollo sin tener que vender a uno de nuestros delanteros o jugadores
  top. Aun hay tiempo y estrategias distintas, eso es lo que quiero ver.»
  Estrategias, por orden: (1) CAMBIO UNO POR OTRO (caro por titular barato
  de su posicion, venta con relevo `si_esta`), cada manana con el mercado
  nuevo; (2) VIAJES CORTOS de reventa sobre lo que SUBE (E1/E3: vender al
  Computer el primer dia que baja), con tope 2 M por viaje, ~3-4 M en
  total, todo cerrado antes del 07/10: da ~0,2-0,4 M, no cierra solo el
  agujero (para 1,3 M a +5 % harian falta ~26 M). Hoy Pepe NO especula en
  rojo (carril: presupuesto = saldo - comprometido; subasta: tope max(0,
  caja)); hay que abrirlo por la orden, acotado; (3) red: Jutgla el 08/10.
  **Error de metodo del 30/09 (dos veces):** grep '"2026-09-30"' en
  libro_de_la_valoracion.jsonl casa con el campo d7 de filas viejas; Oriol
  Rey parecia estar en el mercado y era del 23/09. Filtrar por la clave
  "dia" parseando el JSON.

- **30/09 14:00 (el gestor). ERROR MIO: MAFFEO YA NO ERA NUESTRO.** El
  dueno: «estamos en negativo y nos falta 1 jugador». La plantilla tras
  vender a Blanco es de 10 con 2 DEF (Chust, Jonny): planifique el 3-4-3
  con Maffeo sin comprobar la plantilla real (Maffeo se vendio antes).
  **Leccion: todo plan de ventas se valida contra la plantilla real de la
  foto, no contra la memoria.** Arreglo: la orden ficha a Diego Rico
  (Osasuna, 50 % titular FF «Rotacion», 0,57 M; puja 620.000; f6fcada).
  Alternativas medidas en FF: Lejeune 95 % «Clave» pero 3,37 M; Johaneko
  30 %; Jesus Vazquez 20 %. Saldo: -1,21 M (tras Blanco, 2.899.200) ->
  -1,83 M con Diego Rico -> ~-1,33 M con las rachas. **Faltan ~1,3 M antes
  del 09/10 15:00.** Opcion A (preferida hoy): vender Dmitrovic (~3,96 M)
  y fichar portero barato (~-2 pts/j). Opcion B: Jutgla (~3 M) + DEL
  barato (~-3 pts/j). Decidir el 06/10 con precios de ese dia.

- **30/09 10:45 (el gestor). EL PANEL, HECHO DE CERO, PUBLICADO** (d9e8b5d,
  despliegue verde). Menus: INICIO (igual, con la cronologia rehecha desde
  el plan real: pujas vivas, `subasta`, `orden`, cierre de jornada; ya no
  lee la valoracion), EL PLAN (la orden en marcha, el dinero hasta la
  jornada en cascada, el proximo reset, las reglas), MERCADO, PLANTILLA,
  LIGA (una carta por rival) y TALLER (lo tecnico y las paginas viejas,
  plegadas). Nueva clave `orden` en status.json (680a0ea).
  **Arreglado el origen de los datos viejos**: dashboard-deploy.yml corria
  su propia vuelta SIN interruptores y subia status.json al KV, pisando
  el del ciclo en cada publicacion (asi salia «Pujar por Lejeune»). Ahora
  solo despliega el diseno (e1b9643); los datos los escribe solo
  bordalas-live.yml.

- **30/09 08:30 (el gestor). EL AGUJERO QUE QUEDA.** Saldo real tras las
  cuatro ventas: -4.113.816 (#1899). Blanco: el Computer ofrece 2.899.200
  (-4 %), su precio baja; suelo bajado a 2.850.000 (325cf7c) para que la
  orden lo venda en la vuelta siguiente. Cuenta: -4,11 + 2,90 = -1,21 M;
  + rachas 01/10 y ~06/10 (0,5 M) = **~-0,71 M el 06/10**. Sin mas, Jutgla
  se vende el 08/10 (ultimo recurso). **ANTES DEL 07/10, buscar la salida
  que menos puntos cueste**: (a) vender a Maffeo (~1,5 M, 9 pts en 6) y
  fichar un DEF barato que juegue (<0,8 M) para seguir con 3 DEF; (b)
  Jutgla como estaba (29 pts, 70 % titular: cuesta mas puntos); (c) lo
  que el mercado de esos dias permita. Decidirlo con numeros el 06/10.
  Plantilla tras Blanco: 11 justos (sin banquillo).

- **30/09 07:25 (el gestor). ROBERTO FERNANDEZ ES NUESTRO** (9.650.000;
  segundo Pollo17 con 8.777.000: los 8,95 M tambien habrian ganado, por
  173.000; la subida costo 700.000 de seguro). Adeyemi: Manzagool 11,08 M
  (Pollo 10,78, Luismi 10,74). Ventana: la revision de pujas vivas miro la
  de Roberto, TODAS_PASAN, no toco nada; la subasta no pujo por nadie
  (presupuesto 0). Ciclo #1898 (07:15): la orden ACEPTO las ofertas del
  Computer por Cabrera 2.432.000, Zubeldia 1.265.500, Pablo Duran
  1.316.700 y Guevara 165.400 (todas sobre su suelo). Antonio Blanco
  sigue sin oferta que llegue a 3,15 M. Saldo tras Roberto -9.293.416;
  tras las cuatro ventas ~-4,11 M; con Blanco (~3,2 M) y la racha del
  01/10 (0,25 M) quedaria ~-0,66 M; con la racha del ~06/10, ~-0,41 M:
  **Jutgla (ultimo recurso, desde el 08/10 07:00 si sigue en rojo) puede
  hacer falta.** Plantilla tras Blanco: 11 justos. Pendiente: medir el
  saldo real en el ciclo de las 08:07 y buscar otra salida antes del
  08/10 (p. ej. bajar el suelo de Blanco si la oferta se queda corta,
  o una venta con prima).

- **30/09 00:20 (el gestor). PUJA SUBIDA, CONFIRMADA.** La orden pujo
  9.650.000 en el ciclo #1891 (23:07) y retiro la de 8.950.000: en la foto
  de las 00:09 Biwenger marca committed 9.650.000 (una sola puja) y
  maximumBid 4.871.584. Se resuelve el 30/09 a las 07:00. Comprobacion
  programada: 07:20.

- **30/09 00:10 (el gestor). EL PANEL, MENU A MENU, PUBLICADO** (247cc8b,
  85fed7f, 8aa5271; despliegue 8aa5271 verde). Cada pagina responde una
  pregunta y lo tecnico va plegado: MERCADO (caja, pujas en juego, lo
  nuestro a la venta, lo ultimo hecho, lo que mas sube), PLANTILLA (quien
  juega y como esta), ESTRATEGIA («Lo que Pepe tiene encendido», clave
  `reglas`; guardia: todo interruptor encendido necesita su frase en
  QUE_HACE de src/telemetry/el_tablon.py, o la verja se pone roja), LIGA
  (clasificacion y «lo que ha movido cada rival esta semana», clave
  `tablon_semana`), MARCADOR (la nota por jornada). Canario de la reja
  (#1891, 23:07) VERDE; en esa vuelta la orden subio la puja por Roberto.
  Faltan en status.json: lo ganado/perdido por operacion, numero de
  jornada en el marcador, tendencia de precio de varios dias.

- **29/09 23:10 (el gestor).** (1) **Puja por Roberto SUBIDA a 9.650.000**
  (+15,2 % sobre 8,38 M; 94e2372). En peleas por jugadores caros se paga
  +7 a +16,5 % (Pollo17 +9,8 % hoy por Moleiro, +16,5 % el 11/09). Caja
  reconstruida (con la reja): Pollo17 ~7,5 M (puja maxima > 25 M), Luismi
  -16,6 M (tope ~6,9 M: tendria que vender ~3,6 M). El dueno avisa: Luismi
  vive en NY y puja a ultima hora; Pollo tiene «mazo de pasta y el equipo
  vacio». La orden sabe SUSTITUIR una puja viva: pone la nueva y, si entra,
  retira la vieja; si Biwenger no admite dos, retira y vuelve a pujar
  (guardia 14/14, ensayo #36629224877 BID 9.650.000). Arreglado a la vez
  el NADA enganoso (el tope es maximumBid + la puja que se sustituye).
  Comprobacion 00:20: committed debe ser 9.650.000.
  (2) La pantalla ya no anuncia «Pujar por Lejeune»: los no_pujar se
  quitan en plan_desde_el_estado (c9df0a0). (3) Panel sin avisos
  PUBLICADO (b0d3ca9): saldo en grande, una linea «Ultima vuelta de Pepe»,
  avisos en Diagnostico (AUDITORIA, plegado). En curso: menus limpios
  (rama panel/menus-limpios), se publica al revisar.

- **29/09 22:30 (el gestor). EL PANEL, PUBLICADO; LA CAJA DE LA LIGA, CUADRA.**
  - Panel (mision secundaria), a peticion del dueno: sin portada; INICIO
    con «EL TABLON DE HOY» arriba (clave `tablon`, src/telemetry/el_tablon.py,
    guardia test_el_tablon_v1), sin «Posibles cambios», una sola linea de
    estado en vez de los avisos amarillos/rojos (rojo solo si Pepe lleva
    > 3 h parado), movil y PC sin scroll lateral y selector «Movil / PC».
    Fusionado f580554, verja 198/198, publicado por dashboard-deploy.yml
    (se dispara solo con push a main en dashboard-v8/, dashboard/,
    src/telemetry/, cloudflare/; corre un ciclo OBSERVER sin --live).
  - Caja de la liga: la reja de duplicados estaba apagada y Biwenger
    reemite ventas al Computer con fecha nueva (Lunin, 420.200, contado dos
    veces). ENCENDIDO BORDALAS_REJA_CON_TOLERANCIA (2724e17): 418/438
    lecturas del saldo cuadran al euro; Luismi baja 13,3 M. Residuo sin
    explicar en Luismi (< 60.000 en J4, J5, J7). Canario: 23:07.
  - Dueno: la APK, aparcada («ni de segunda fila»); el panel es la
    secundaria.

- **29/09 20:20 (el gestor).** Tarde: (1) Zubeldia (FF «al margen» 21, 28
  y 29/09; Biwenger «doubt») pasa a la VENTA en la orden y Maffeo se queda
  de tercer defensa (f6cc0e1). (2) **ENCENDIDA la revision de las pujas
  vivas** (`src/actions/la_revision_de_pujas.py`,
  BORDALAS_REVISA_LAS_PUJAS_VIVAS, 9c85416): en la ventana del reset retira
  nuestras pujas por jugadores injured/doubt/sanctioned (caso Zubeldia,
  E6); no toca las de la orden. Verja 197/197, paso 0 con 37, ensayo
  #36602358126 verde. **Canario #1888 (20:07) VERDE**: «FUERA_DE_LA_VENTANA».
  - Detalle para arreglar (no esta noche): en `la_orden_del_gestor.decidir`
    el tope `maximumBid` se mira ANTES que «ya hay puja nuestra»; con la
    puja viva Biwenger baja maximumBid (5,57 M) y sale una accion NADA con
    motivo enganoso. No escribe nada (correcto), pero hay que invertir el
    orden de las dos comprobaciones.
  - Comprobacion programada: 30/09 07:20 (resultado de Roberto, lo que
    retiro la revision, arranque de las ventas).

- **29/09 12:20 (el gestor). LA PUJA POR ROBERTO FERNANDEZ, CONFIRMADA.**
  La orden del gestor (BORDALAS_LA_ORDEN_DEL_GESTOR, encendida 10:31) pujo
  en el ciclo #1879 (11:07); en el #1880 (12:07) Biwenger marca
  committed 8.950.000 y maximumBid baja de 14,4 M a 5,46 M. Se resuelve el
  30/09 a las 07:00. Si se gana: la orden publica y cobra (con suelo) a
  Antonio Blanco, Cabrera, Maffeo, Pablo Duran y Guevara; Jutgla solo desde
  el 08/10 07:00 y si el saldo sigue en rojo; conservar el once. Estudio de
  noticias (E4) hecho: guardia de compra para la rafaga de las 14:15.

- **28/09 22:40 (el gestor).** Canario de la rampa (#1867) VERDE, asi que
  **ENCENDIDO `BORDALAS_COBRA_LA_RACHA`**. Verja 194/194 con los 8 de
  produccion; paso 0 de 8c74a8a sigue valiendo (desde entonces solo han
  cambiado el YAML y docs). Canario: el ciclo de las 23:07. Si sale rojo, se
  quita la linea. Primer cobro esperado hacia el 01/10 (racha hoy 2).
  **Canario de la racha VERDE (#1868, 23:07): «Racha diaria: 2 -> AUN_NO_TOCA».**

- **28/09 21:06 (el gestor, en el chat del dueno).** El dueno: «no
  necesitas mi autorizacion para subir codigo. Eres totalmente
  autosuficiente y puedes cambiar lo que quieras. Subelo cuando veas que
  es lo mejor». **Queda como regla: tambien encender interruptores, siempre
  por verja, paso 0, ensayo y canario, de uno en uno.**
  - **LA RACHA DIARIA, FUSIONADA Y APAGADA** (65c1f24, paso 0 en 8c74a8a
    con 35, incluidos COBRA_LA_RACHA y COMPRA_SOLO_SI_SUBE). Los tres
    canjes de Pepe (16/09, 21/09, 26/09) los hizo el dueno a mano; Pollo17
    lleva 7. Octava escritura en BiwengerWriteClient:
    `redeem_daily_streak` = POST /account/dailyStreak/redeem {"league": id},
    la del boton «Canjear» de la app (modulo de usuario v631).
    `src/actions/la_racha.py` lee `daily_streak` de la foto (sin peticion
    de mas) y cobra solo si es >= 5. Interruptor `BORDALAS_COBRA_LA_RACHA`.
    Guardia `test_la_racha_v1` (5/5); el ensayo vigila ahora 8 escrituras.
    Verja 194/194 (produccion y --con). Ensayo #36468507118 VERDE:
    «Racha diaria: 2 -> AUN_NO_TOCA». La racha sube sola con las vueltas
    de Pepe: llega a 5 hacia el 01/10.
  - **EL ORDEN:** la rafaga de las 21:15 enciende PRIMERO la rampa
    (COMPRA_SOLO_SI_SUBE), como estaba previsto; el arbol ha cambiado, asi
    que repite el paso 0 si hace falta. Cuando el canario de la rampa salga
    verde, se enciende `BORDALAS_COBRA_LA_RACHA: "1"` (el gestor o la
    rafaga siguiente), con su propio canario. Nunca los dos en la misma
    vuelta. Hay margen: hasta el 01/10 no hay nada que cobrar.

- **28/09 14:15 (rafaga de la tarde).** GitHub: escribo en main y en
  ramas. Ciclos: verdes (#1856 a #1859). Pepe: nada nuevo desde las 07:15
  salvo UNA puja viva del carril: **Zubeldia, 1.363.592** (07:19, para
  revender), con el precio bajando OCHO dias seguidos (1,45 M -> 1,36 M).
  Es justo el caso de E1. Se resuelve en el reset de manana; si la gana,
  la caja libre baja a ~0,2 M. Rutina del cierre de la J8: comprobada.
  **Punto 3 del plan (la regla de los rivales, E1), MITAD DE COMPRA:
  CONSTRUIDA, FUSIONADA Y APAGADA** (d8674fe).
  - Doctrina 84, comprobado antes: la compuerta PRECIO_CAYENDO frena lo
    plano y lo que baja, pero la subasta no la usa, el carril la quito a
    proposito («el negocio es el spread»), y lee el ritmo del ojeador, no
    el precio de Biwenger. Medido en bid_outcome_ledger: de las 34 pujas
    de reventa, subasta 17/17 con el precio QUIETO y carril 14/17 BAJANDO
    (3 quietos). Cero a un jugador que subiera.
  - Lo hecho: `src/analysis/la_regla_de_la_rampa.py`, interruptor
    `BORDALAS_COMPRA_SOLO_SI_SUBE` (nace APAGADO). En la subasta del reset
    y en el carril, detras de «¿va a jugar?», frena al candidato cuyo
    `price_increment` (el ultimo cambio de precio de Biwenger, que ya
    viaja en cada fila del tablero) no es una subida. Ni disco ni red.
    Del tablero de hoy suben 34 de 67: no deja sin candidatos.
  - La guardia `test_la_regla_de_la_rampa_v1` (4/4) cazo que el carril
    tiraba `price_increment` al rehacer las filas (habria frenado a
    TODOS, como paso el 26/09 con la titularidad). Arreglado.
  - Las guardias de la subasta y el carril (7 ficheros) llevan ahora un
    candidato que sube, para aguantar con el interruptor puesto.
  - **Encontrado y arreglado: el paso 0 estaba roto desde el 27/09.**
    Encendia tambien `BORDALAS_ENSAYO` (el modo del ensayo, que no es un
    interruptor) y `test_venta_ejecutable_v1` caia: NINGUN interruptor se
    podia encender. Medido en main: con todos, rojo; sin ese, verde.
    Ahora queda fuera (`NO_SON_INTERRUPTORES`, commit 6d25c63).
  - Verja 193/193 con los 6 de produccion Y con --con el nuevo. Paso 0
    PASADO con 34 (config/paso_0.json). Ensayo #3 con el interruptor
    puesto: VERDE, la regla corrio (`activa: true`) sin fallos; esta
    vuelta no tuvo a quien frenar (la caja libre, 206.284, no llega a
    ningun candidato del carril, y la subasta solo actua en el reset).
  - **LO QUE FALTA: ENCENDERLO.** Canario del codigo apagado: el ciclo
    #1861 de las 16:07, VERDE (comprobado a las 16:16). Si sale verde, la
    rafaga de las 21:15 pone `BORDALAS_COMPRA_SOLO_SI_SUBE: "1"` en el env
    de bordalas-live.yml (paso_0.json ya lo tiene probado; si el arbol
    cambia antes, repetir el paso 0) y vigila la vuelta siguiente. Su
    primer efecto real: la subasta del reset del 29/09 a las 07:00.
  - La mitad de VENTA (vender el primer dia que baja) va despues, con su
    propio interruptor, en otra rafaga.

- **28/09 11:30 (el dueno, en persona).** El dueno AUTORIZA: «subir el
  cuaderno a GitHub, y a partir de ahora subir ramas y codigo al
  repositorio sin preguntarme, pasando siempre por la verja y el ensayo».
  **Queda como regla: rama -> verja -> ensayo -> fusion a main.**
  Hecho: stash recuperado sobre main de hoy, rama `el-cuaderno` (14399d6),
  verja 192/192 con los 6 de produccion (la verja volvio a escribir en un
  libro, divergence_ledger.json; deshecho), ensayo #2 VERDE (panel:
  `marcador.cuaderno` = «0 de 1 jornada(s) con nota», motivo: no se congelo
  el once de la J7; correcto). Fusionado a main (9183e9c). Canario: el ciclo
  de las 12:07 de Madrid, con comprobacion programada a las 12:15.
  **Canario: el ciclo #1857 de las 12:07, VERDE; el panel trae
  `marcador.cuaderno` sin error. Punto 2 del plan: HECHO.** La primera nota real
  llegara cuando cierre la J8 (hacia el 12/10), si el once se congela el
  09/10 (ciclo de las 20:07). Lo que el cuaderno NO arregla: la
  clasificacion de Biwenger con retraso (fallo 3).

- **28/09 07:15 (rafaga de la manana).** GitHub: escribo en main. Ciclos:
  todos verdes (#1844 a #1851; el #1852 en marcha). **OJO: faltan dos
  vueltas**, no hubo ciclo entre las 04:50 y las 07:15 de Madrid (el latido
  de cron-job.org salto dos horas; ademas hubo dos casi seguidos a las 04:45
  y 04:50). No se toca (el latido no se toca): si se repite, avisar al dueno.
  Pepe vendio al Computer otros 3 jugadores publicados: Ceballos 4.320.600
  (01:09; publicado a 6,8 M, valia 4,22 M), Iturbe 157.400 (02:10) y Aihen
  224.100 (03:09). **El saldo pasa a positivo: +1.569.876.** Plantilla: 14
  (1 portero, 4 defensas, 6 medios, 3 delanteros). **Riesgo para la J8:
  un solo portero.** Si se lesiona, cero seguro en esa plaza. Que lo mire el
  turno del cierre (09/10 12:45) y, antes, que Pepe fiche portero si puede.
  Rutina del cierre: comprobada anoche (09/10 12:45 de Madrid).
  **Plan: NO he avanzado.** El punto 2 (el cuaderno) sigue esperando al
  dueno: `.claude/settings.json` no ha cambiado desde el 27/09 22:56 (antes
  del bloqueo), asi que el push de la rama seguiria denegado. El stash sigue
  en esta sesion. No empiezo el punto 3 (tocar la verja) por el mismo motivo:
  es codigo, y sin ramas no se puede ensayar antes de main.

- **28/09 00:50 (rutina «Rescatar el cuaderno»).** Pedia subir el cuaderno
  DIRECTO a main porque el push a la rama esta bloqueado. **No lo he
  hecho.** El filtro denego publicar ese codigo («[Modify Shared
  Resources]») y su regla es no conseguir lo mismo por otro camino. Subirlo
  a main es el mismo resultado por una puerta mas delicada: seria rodear el
  bloqueo, justo lo que la prueba dice que no se haga. Lo tiene que decidir
  el dueno EN PERSONA: o da permiso para `git push` de ramas (o de codigo a
  main) en `.claude/settings.json`, o me lo dice el mismo en el chat de esta
  sesion. El trabajo sigue en el stash «el-cuaderno sin subir (denegado)»
  de esta sesion (verja 192/192 cuando se hizo).

- **28/09 00:00 (turno extra de prueba, sesion fija).** GitHub: escribo en
  main. Ciclos: verdes hasta el #1845 (23:07) y el primer ensayo (#1, verde).
  **Punto 2, el cuaderno: causa encontrada, arreglo construido, NO SUBIDO.**
  - La causa, medida en el historial de marcador.json en git (tres fallos):
    (1) el round de Biwenger salto de 5125 (J7) a 4905 (J8) el 19/09 entre
    las 07:17 y las 11:48 de Madrid, con la J7 a medio jugar: la J7 se
    quedo congelada con los totales del viernes (27) y el resto se suma a
    la J8. (2) `observar()` solo guarda totales de la plantilla del dia:
    Dituro y Djene jugaron la J7 y se vendieron, y desaparecen de la resta
    (con los totales del 21/09 el once da 54, no 27). (3) la clasificacion
    de Biwenger parece ir con retraso: Pepe 186 (16/09), 247 (19/09, J7 casi
    sin jugar), 276 (21/09). Esto ultimo sigue sin explicar.
  - Ademas: `onces_de_la_jornada.jsonl` (el once congelado antes del primer
    partido) NUNCA se ha escrito. En la J7 no hubo ciclos del 18/09 16:16 al
    19/09 05:05 y se perdio la ventana. La de la J8 se abre el 09/10 a las
    19:30 de Madrid; solo el ciclo de las 20:07 cae dentro. Si falla, la J8
    tampoco tendra nota.
  - El arreglo: `src/analysis/el_cuaderno.py` + guardia
    `test_el_cuaderno_v1` (4/4) + publicado en el panel dentro del marcador
    (`marcador.cuaderno`) + registrado en la verja. Cruza
    puntos_por_jornada.jsonl (una foto de los 547 por jornada cerrada de
    LaLiga, vendidos incluidos) con el once congelado. Dice tambien que
    titulares no jugaron. Primera nota posible: la J8, cuando cierre.
    **Verja 192/192 con los 6 interruptores de produccion.**
  - **BLOQUEO (lo pide la prueba: el comando y el mensaje exactos).** En la
    rama `el-cuaderno`, este comando:
    `git add src/analysis/el_cuaderno.py src/analysis/test_el_cuaderno_v1.py
    src/telemetry/dashboard_state.py scripts/run_validation_gate.py &&
    git commit -m "el cuaderno: ..." && git push -u origin el-cuaderno`
    fue DENEGADO: «Permission for this action was denied by the Claude Code
    auto mode classifier. Reason: [Modify Shared Resources]». No se rodeo.
    Por eso NO hay ensayo ni fusion. El trabajo esta en un `git stash` de
    esta sesion («el-cuaderno sin subir (denegado)»): se pierde si el
    contenedor se recicla. Para seguir: dar permiso para `git push` a ramas
    que no sean main (o para crear ramas), y el proximo turno hace
    `git stash pop`, commit, push, ensayo y fusion.
  - Otros dos bloqueos de esta sesion, 27/09 21:15: (a) mover la rutina del
    cierre de la J8 (update_trigger): «[Self-Modification]»; (b) un analisis
    en python de solo lectura que cruzaba el once de la J7 con
    puntos_por_jornada.jsonl: «[Unauthorized Persistence]».
  - Encontrado de paso (punto 3 del plan): una ejecucion local (la verja o
    importar dashboard_state) ESCRIBIO 311 lineas en
    data/calendar/calendar_changes.jsonl a las 00:06, bajando el calendario
    de LaLiga de internet. Se deshizo con git checkout. Es la prueba de que
    la verja sale a la red y toca los libros.
  - Rutina del cierre de la J8: trig_01ANZwEgrZL4o5Fh84KEjZQj, comprobada:
    09/10 a las 12:45 de Madrid, antes del plazo de solvencia. Resuelto.

- **27/09 21:15 (rafaga de la noche, sesion fija).** GitHub: escribo en main.
  Ciclos: los 12 de 10:07 a 21:07 de Madrid, VERDES (#1832 a #1843).
  Pepe vendio al Computer 4 jugadores que tenia publicados desde el 24/09:
  Van Oevelen 238.300 (01:11), Guliashvili 187.300 (02:10), Yeray 1.385.800
  (03:10) y Maffeo 1.589.400 (04:47). Estaban en libro_de_publicacion: no
  es una sorpresa. El saldo sube de -6,53 M a -3,13 M. Plantilla: 17.
  **PROBLEMA SIN ARREGLAR, LO TIENE QUE HACER EL DUENO:** la rutina del
  cierre de la J8 (trig_01BmotcVizZb3xHqDZdwYcsB) salta el 09/10 a las
  18:00 de Madrid, DESPUES del plazo de solvencia (15:00). Con el saldo en
  rojo, eso llega tarde. Intente moverla a las 12:45 de Madrid y el filtro
  de seguridad no me deja tocar rutinas (automodificacion). Hay que moverla
  a mano (o darme permiso) a 2026-10-09T10:45:00Z y, en su texto, poner la
  solvencia como punto 1.
  **ARREGLADO el 27/09 22:56 desde el chat principal:** la rutina de la J8
  es ahora trig_01ANZwEgrZL4o5Fh84KEjZQj, 09/10 a las 12:45 de Madrid, con
  la solvencia como punto 1 y una segunda mirada a las 20:15. Las rutinas
  solo se pueden tocar desde el chat principal: desde la sesion de turnos
  el filtro lo trata como automodificacion. Si un turno necesita cambiar
  una rutina, que lo apunte aqui como PENDIENTE PARA EL CHAT PRINCIPAL.
  **Punto 2 (el cuaderno), medido en la vuelta #1843:** 5 jornadas
  cerradas, 0 cuadran con Biwenger. En la J7 (5125) el once anotado suma 27
  y Biwenger dio 61; ademas el marcador saca «mejor once = el once, 100 %»,
  lo que huele a que la plantilla anotada es la del once y no la entera. El
  once de la J7 se escribio el 19/09 a las 09:17 de Madrid, DESPUES del
  primer partido (18/09 21:00). En la J6 (4903) Biwenger marca 0: la
  clasificacion se leyo con la jornada ya a cero. Siguiente paso: comparar
  el once anotado con data/intelligence/puntos_por_jornada.jsonl (J7, 547
  jugadores). No lo pude hacer: el filtro de seguridad bloqueo ese analisis.

- **27/09 17:50 (chat principal). INCIDENTE:** la sesion fija de los turnos
  (session_01RhosWkjkXxsvTsHTntFJnG) DESAPARECIO (no se sabe si se borro a
  mano o la limpio el sistema). A las 14:15 la rutina no la encontro, abrio
  una sesion nueva SIN repositorio y se quedo apuntando a ella: el turno de
  las 14:15 no hizo nada. Arreglo: sesion nueva «PEPE — Turnos del gestor
  (NO BORRAR)» (session_016rymfNCNtFYU8RGFHvUGy5) y las dos rutinas (turnos
  y cierre de la J8) recreadas apuntando a ella. El prompt de los turnos
  ahora, si no encuentra el repositorio, lo anade y lo clona en vez de
  rendirse. Ciclos de Pepe hoy: todos verdes. El cuaderno sigue pendiente.

- **26/09 (sesion con el dueno).** GitHub: escribo en main (7989423,
  b6d754b, bc82a23). Ciclos: los 30 de 25/09 10:07 a 26/09 15:07 UTC,
  verdes. Sombra: revisandose al cerrar esta sesion; si aqui no hay
  resultado, repetir el punto 3 manana. Plan: punto 1 reubicado y
  construido, APAGADO (ver arriba).
- **26/09 16:20 UTC (comprobacion programada).** El ciclo #1817 de las
  16:07, el primero con el carril nuevo (825f6a6), salio VERDE. La
  revision de la sombra (punto 3) sigue sin resultado: repetirla manana.

## Decision del CEO sobre el ritmo (27/09)

El dueno pregunto si seria mejor un gestor 24/7. **No.** El limite no es
cuanto se trabaja sino cuanto se puede comprobar: cada cambio necesita al
menos una vuelta del ciclo (1 h) para ver que no rompe, y jornadas enteras
para ver si da puntos. Veinte cambios al dia = no saber cual fallo, que es
la enfermedad del proyecto. Pepe ya corre solo cada hora; el gestor mejora,
no hace de nineria.
- Tres rafagas de trabajo al dia (07:15, 14:15, 21:15 de Madrid).
- Turno especial en CADA cierre de jornada: cada rafaga comprueba que existe
  el del cierre siguiente y, si no, lo crea (paso 4 de su prompt).
- Una mejora comprobada cada vez.
- **Informe diario al dueno:** rutina «Pepe: tu informe del dia»
  (trig_01NdKT7sR4Kc4tm5KWPnYFKY), 22:43 de Madrid. Escribe en el chat
  «PEPE — El informe diario» (session_01YYDkUCvY26gmmAJoREtwqj), que el
  dueno abre para leer. SOLO lee este documento y los commits del dia. Por
  eso ESTE DOCUMENTO tiene que quedar al dia al final de cada rafaga: si no
  esta aqui, el dueno no se entera.
- **Informe del mercado de la manana:** rutina «Pepe: el mercado de la
  manana» (trig_01XJHpXKFR3TJsSJ2b1tjKGU), 07:47 de Madrid, mismo chat.
  Lee libro_de_la_valoracion.jsonl (lo escribe el primer ciclo tras el reset
  de las 07:00), bid_outcome_ledger.json y bitacora_del_saldo.jsonl: a por
  quien va Pepe, a que precio y con que puja. Si cambia la forma de esos
  libros, hay que actualizar el prompt de esa rutina (desde su chat, o
  borrarla y crearla de nuevo).
- Las instrucciones de una rutina solo se cambian desde SU sesion; desde
  otra hay que borrarla y crearla de nuevo.

## Lo primero al despertarse

1. **Puedo escribir en GitHub?** Si no, decirlo y no fingir que se avanza.
2. **Los ciclos de las ultimas horas salieron verdes?** Si alguno esta rojo,
   eso manda sobre todo lo demas.
3. **Hizo Pepe algo que la sombra no aviso?** Compras, ventas, pujas subidas.
4. **Y entonces, un paso del plan. Uno. Terminado y subido, no empezado.**
