# EL PLAN DEL GESTOR (pizarra de una página)

Escrito el sáb 05/12/2026 00:15 de Madrid, tras la revisión de la
arquitectura (19 agentes: 7 auditores, 3 propuestas, 3 jueces, 3 críticos,
síntesis). Esta pizarra manda sobre la bitácora: lo que no esté aquí no es
prioridad. Se actualiza cada martes.

## Veredicto

Rehacer el núcleo POR ETAPAS, sin parar la vuelta horaria:

1. Esta semana: palancas de puntos y datos (portero del Computer, once sin
   huecos a 0).
2. Tras la J15 (mar 08/12): seguridad de la vuelta y menos escritores.
3. En el parón (22/12-02/01): un cerebro único (`src/gestor/`) releva a lo
   viejo por áreas, y solo si gana en PUNTOS REALES hacia atrás.

## Diagnóstico en llano

- Pepe alinea bien: saca el 92-97 % de lo que da su plantilla.
- La plantilla es peor que la de Luismi y Pollo (portería y medio) y corta
  (13 fichas, Yamal lesionado).
- Por dentro: 17 piezas compran y venden cada una por su lado y cuentan el
  dinero de 8 maneras. La mejora del once no hizo nada en 72 de 72 vueltas.

## La carrera (H1, sáb 05/12, cifras repetidas por un escéptico)

- Pagado hoy (con la J23 parte 1, aún provisional): Luismi 738, Pollo 723,
  Pepe 697.
- J8 (falta el Rayo-Athletic, mié 09/12 20:00): Pepe 44, Pollo 74, Luismi 30
  con 3 titulares pendientes del Rayo-Athletic.
  - A (a Luismi le cuenta): ~-33 frente a Luismi y ~-52 frente a Pollo.
  - B (le cuenta 0, empezó en rojo): +3 a +7 frente a Luismi, ~-52 a -56
    frente a Pollo.
  - En los dos casos Pollo queda 1.º: ES EL RIVAL A BATIR.
- P(1.º) (Luismi a 61 por jornada, Pollo a 55,2): sin mejora 5 % (A) / 13 %
  (B); con +3,5 desde la J18, 28 % / 48 %; con +7, 68 % / 85 %. Si Pollo rinde
  a 58,3, con +3,5: 23 % / 36 %. Hace falta +3,5 sostenido para jugarla.
- Gobernanza: Pollo17 es el administrador (puso ignoreFirst el 02/09 y
  rollingLockout el 01/12). La encuesta del 18/09 (3-1 para devolverle a
  Luismi una ronda en rojo) NO se aplicó.

## Lo que dijo el H1 y cambia el plan

- MIÉ 09/12 19:59 ES CONTROL DE CAJA: con rollingLockout, el Rayo-Athletic
  puede ser una «fase» de la J8 con su propio control (blog de Biwenger del
  30/11). Toda puja que se resuelva el mar 08 o el mié 09 a las 07:00 tiene
  que dejar saldo - pujas ≥ 0 a esa hora.
- En esa lectura, Unai López (vendido) sale de nuestro once de la J8: -4.
  No tenemos a nadie del Rayo ni del Athletic. La veda se mantiene.
  JUGADO mié 09/12: Rayo 0-5 Athletic; Unai López sacó 2 (amarilla, cambiado
  en el 74'). Biwenger aún no da la J8 por manager. Al cerrar la ronda: 46
  (de 44) = los vendidos puntúan; 40 = -4; 44 = 0. Eso decide H13.
  CERRADA jue 10/12 17:04: Pepe 47, Pollo 74, Luismi 29. Los vendidos SÍ
  puntúan en la fase aplazada (ni -4 ni 0): H13 parte de ahí. Clasificación
  con la J8: Pollo ~865, Luismi ~799, Pepe ~792.
- J23 sigue abierta: la parte 2 (07/02) usa nuestros 9 huecos sin jugar,
  con control de caja al empezar esa fase y -4 por cada vendido que siga en
  ese once. H13 pasa a prioritario (antes del 01/02).
- Oferta real del Computer (46 días): un portero que cumple el H2 sale
  0,76 veces por semana (42-50 % de que salga uno del 05 al 09/12); el único
  libre que hoy cumpliría es David Soria (4,18 M; 6,75 en los últimos 4;
  salió 4 veces y nunca se vendió). Un medio asequible que cumple, 0,91 por
  semana.
- Remiro hace 1,00 en los últimos 4 (4,00 en la temporada). Medios:
  Olasagasti 5,75, Iván Martín 3,50, Dani Lorenzo 2,50, Ramón Enríquez 2,50.
- Portero y medio compiten por la caja: se ficha el PRIMERO que cumpla, por
  ganancia por ronda; desde el mar 08/12 se paga vendiendo al sustituido.
- Primas pagadas por los ganadores en disputas de puntos: mediana +9,4 %,
  p75 +17,5 %. Nosotros ganamos 7 de 23 disputadas (30 %).

## Calendario

| Cuándo | Qué | Hecho si |
|---|---|---|
| sáb 05/12 03:00 | H0: Tárrega a «no_pujar» (154d5821) | HECHO: cancelada a la 01:13 |
| sáb 05/12 | H1 solo lectura: escenarios J8/J23, P(1.º), oferta real del Computer | HECHO (arriba) |
| sáb 05 - jue 10/12 05:00 | H2: el primero del Computer que cumpla: PORTERO (≥5,3 pts/partido en los últimos 4 o ≥5,2 en la temporada con ≥4 en los últimos 4; FF ≥80 %; ≤4,5 M) o MEDIO (≥4 en los últimos 4, FF ≥80 %) | pujado o «no salió ninguno»; caja ≥0 el mié 09/12 19:59 y ≥1 M el vie 11/12 21:00 |
| sáb 05 - lun 07/12 | H3 + H4 en rama: verja en CI, prueba de humo, modo seguro que guarda el once, menos escritores con interruptores | ensayo verde en la rama |
| lun 07/12 | LA_VEDA_DEL_APLAZADO (salvo que H1 diga que el once de la J8 se puede usar) | YAML la lleva |
| mar 08/12 | Fusionar H3/H4; encender H5 (EL_QUE_SE_QUEDA_SIN_DATO, FF 0 % → 0,05 y sin factor de línea solo en el once) | ensayo: once de 11 sin 0 % |
| mar 08 - lun 14/12 | H6 en sombra: un libro de caja entre procesos y registro de escrituras | cuadra al euro con la bitácora del saldo |
| mié 09 - mar 15/12 | H7 en sombra: la mejora compra puntos (xP calibrado, puja por valor, `los_objetivos`) | prueba hacia atrás J10-J15 con puntos reales |
| 15-21/12 | H10: construir `src/gestor/` | repite 72 vueltas sin violar reglas |
| 22/12-02/01 | Relevos: compras; después caja, ventas y once | puntos reales ≥ lo viejo |

## Reglas de la semana

- Nada que toque dinero, once o `bordalas-live.yml` se enciende con una
  ronda en juego (sáb 05 - lun 07 21:00; vie 11 21:00 - lun 14 21:00),
  salvo la orden (H0, H2) y la veda.
- Caja: colchón de 1 M al primer partido; ninguna puja que se resuelva a
  las 07:00 con la ronda en juego si deja la caja por debajo de 1 M; el
  mié 09/12 19:59 (fase de la J8) saldo - pujas ≥ 0.
- Si no sale un fichaje que cumpla el criterio, no se ficha.
- CAJA CON rollingLockout (medido el 08/12, E143): quedarse en rojo A MITAD
  de una ronda no quita sus puntos (Luismi y Pollo cobraron la J15 en rojo
  desde el sab/dom). Lo que cuenta es la caja al EMPEZAR cada ronda (y,
  hasta medirlo con su pago, al empezar la fase de la J8 del mie 20:00).
- H2, 07/12: David Soria (POR Getafe, 5,75 en los ultimos 4, 5,47 en la
  temporada, FF 95 %) salio en el Computer: puja 4.499.900 (+6,1 %), se
  resuelve el mar 08/12 07:00; si llega, se vende a Remiro (suelo
  2.350.000) con la oferta del Computer del jue o del vie a las 07:00 (no
  antes: la veda del aplazado no deja tapar su hueco hasta el mie 23:00).
  Se cancelo
  la puja de la ronda por Otorbi (1.879.000) para que la caja aguante:
  saldo - pujas = +308.449 el mie 19:59 aunque Remiro no se venda; el vie
  >= 1 M depende de venderlo.
- GUARDIA mie 20:00 - jue 05:00: la ronda vuelve a poder comprar (40 h a
  la J16) y no lo frena la caja propia (BORDALAS_CUALQUIER_SUBIDA
  apagado). El vigia de las 23:37 del mie y la manana del jue: toda puja
  viva DE LA RONDA que deje saldo - pujas < 1 M para el vie 21:00 va a
  no_pujar. La de la orden (Fofana desde las 19:40) NO se toca (ver abajo).
- H2, 09/12 08:45 (SUSTITUIDO a las 19:40 por Fofana, ver abajo): MEDIO.
  Pepelu (Valencia, 12221) en el Computer a
  4,03 M: 5,25 en los ultimos 4, 4,4 en la temporada, 15/15 de titular,
  FF 90 %, apercibido (4 amarillas). Sustituye a Dani Lorenzo (suplente
  en J13-J15, FF 40). Plan y 3 escepticos. Orden: fichar 4.519.900
  (+12,2 %; Pollo lo compro 2 veces, Luismi 1; supera todas las de Pollo
  desde el 25/10). La puja entra sola en la vuelta del mie 20:07 (EL_RELOJ
  la frena antes: a las 19:59 saldo - pujas = +1,85 M). Se resuelve el
  jue 07:00. vender_si_ficha: Remiro desde el jue 00:00 (oferta de 2,64 M
  que caduca el jue 07:00; la veda acaba el mie 23:00) y Dani Lorenzo si
  llega Pepelu (oferta 1.438.900 hasta el vie 07:00). Caja del vie si se
  gana: 1,85 - 4,52 + 2,64 + 1,44 = +1,41 M (sin el pago de la J8).
  Isaac Romero (32363, candidato de la ronda) a no_pujar hasta el reset:
  en la vuelta de las 20:07 la ronda no ve la puja de la orden.
  Boye, Ramon y Javi a PROTEGER: el cierre ve saldo - pujas < 0 desde el
  mie 23:07 y venderia a Boye (oferta 4,55 M) o a Ramon (simulado con su
  decidir(): con los tres protegidos da FALTA y no escribe).
  JUE 08:30 (la manana): si Pepelu llego y Remiro y Dani estan cobrados,
  quitar de proteger a Boye, Ramon y Javi, quitar a Isaac Romero de
  no_pujar, sacar a Pepelu de fichar y meterlo en conservar, y vaciar
  vender_si_ficha. Si se perdio: lo mismo menos Pepelu (Dani se queda).
  Ramon se queda como medio de recambio hasta la J17 (Pepelu: 27 % de
  ver la 5.a amarilla en el Metropolitano).
- H2, 09/12 19:40 (pregunta del dueño: «¿no vamos a por Fofana?»): FOFANA
  (Sevilla, 43272) en lugar de Pepelu. 3 revisiones (puntos, puja y caja,
  código simulado vuelta a vuelta). Fofana da ~1,9 pts más por jornada que
  Pepelu (2,2 en la J16). Solo se paga vendiendo a Boyé (lesionado, baja en
  la J16; oferta 4.554.700). Puja 7.309.900 (+21,6 %; supera todo el tramo
  de Manzagool; ~88 % de ganar frente a ~82 % de Pepelu a +12,2 %).
  Ganado: J16-J21 +4 pts frente a Pepelu y caja del vie 3,17 M (2,74 M con
  ventas un 5 % peores). Perdido: Remiro vendido, Dani y Boyé se quedan,
  caja 4,49 M. Se vende a Boyé con pérdida (costó 5,99 M): manda «la
  inversión son PUNTOS».
  Orden (0cb2bac7): fichar Fofana; Pepelu a no_pujar hasta el reset;
  vender_si_ficha Remiro (si_esta Soria, desde el jue 00:00), Dani y Boyé
  (si_esta Fofana, si_saldo_negativo: venden aunque Fofana se tuerza tras
  el reset); Boyé sale de proteger (si no, el escritor no acepta su oferta)
  y sigue en conservar. Simulado con el código: el cierre da FALTA sin
  candidatos toda la noche; jue 00:07 vende a Remiro; jue 07:15, si llega
  Fofana, vende a Dani y Boyé.
  JUE 08:30 (la mañana): si Fofana llegó y Remiro, Dani y Boyé están
  cobrados: quitar de proteger a Ramón y Javi, quitar a Isaac Romero y a
  Pepelu de no_pujar, Fofana de fichar a conservar, Boyé y Dani fuera de
  conservar, y vaciar vender_si_ficha. Si se perdió: lo mismo, pero Dani y
  Boyé se quedan en conservar (quitar sus líneas de vender_si_ficha). Si
  Biwenger pasa a Fofana a duda o lesionado antes de las 07:00, la orden
  retira la puja sola (EL_PARTE_DEL_FICHAJE).
- Con Remiro vendido queda UN SOLO PORTERO: un suplente barato (<= 150 k,
  caja propia) cuando la caja lo pague.
- Todo lo nuevo nace apagado, con interruptor, prueba en la verja y fecha
  de juicio en esta pizarra.
- Criterio de encendido: PUNTOS REALES hacia atrás, nunca el xP propio.

## Decisiones del gestor

- **Mié 30/12 08:30: PEPE NO PUEDE ENTRAR EN BIWENGER.** Desde la vuelta de
  las 01:07 (00:07 UTC), todas fallan en `login()` con 403 («Not allowed») en
  /api/v2/auth/login; la de las 00:07 (23:07 UTC) fue verde con el mismo
  código (solo cambian datos y docs). No es un fallo nuestro de código. El
  once guardado en Biwenger (vuelta verde de las 00:07) es 3-4-3 con Soria;
  Kike, Iglesias, Javi; Fofana, Olasagasti, Guido, Iván; Yamal, Roberto, Boyé.
  Abde no está. Caja 1.672.449 sin pujas: la J18 no empieza en rojo aunque
  siga así. Mientras dure: sin pujas, sin ventas, sin cierre y sin cambios de
  once (los hace el dueño a mano). Pedido al dueño por el chat: comprobar si
  entra en Biwenger con su contraseña y, si la cambió, poner la nueva en el
  secreto BIWENGER_PASSWORD de GitHub. Si entra y no cambió nada, buscar
  arreglo en el cliente (src/biwenger/client.py) con su permiso.
  12:20: EL DUEÑO: «Entro bien» (su contraseña de siempre, sin cambios). Así
  que Biwenger rechaza la entrada automática de Pepe, no la cuenta (con un
  correo inventado también responde 403 «Not allowed»). Decisión: NO se
  disfraza a Pepe de navegador para saltarse el bloqueo (riesgo para la
  cuenta). Mientras dure: Pepe sigue intentándolo en cada vuelta (una entrada
  por vuelta); el gestor hace de consejero con los datos públicos
  (cf.biwenger.com, FF, JP) y pide al dueño por el chat lo que haya que hacer
  a mano (el once del sábado). El panel web está congelado desde las 00:17
  (con la vuelta roja no se reconstruye ni se sube): lo arregla la pieza
  V7-CAIDA (apagada hasta el martes).
  21:00: LA CAUSA Y EL ARREGLO. Desde otro servidor (no GitHub), la misma
  petición de login vacía da 403 «Not allowed» con el nombre por defecto de
  la librería (`python-requests/x.y`) y 401 («contraseña no válida», la
  respuesta normal) con otro nombre; el catálogo público, 403 frente a 200.
  No es GitHub ni la cuenta: Biwenger cierra a los programas que llegan como
  Python. EL DUEÑO: «Pepe con nombre propio». Pepe se presenta como
  «Pepe/1.0» (`NOMBRE_DE_PEPE` en src/biwenger/client.py; prueba
  test_pepe_con_nombre_propio_v1 en la verja). No se hace pasar por navegador
  ni por la app, y si Biwenger cerrara también este nombre NO se cambia por
  uno de navegador: se avisa al dueño. Ensayo #52831930506 (rama de
  desarrollo): entra, lee liga, saldo (1.922.449) y mercado, y no habría
  escrito nada. Revisión: todas las llamadas a Biwenger salen de
  `BiwengerClient.session` (las herramientas a mano src/inspect_*.py no, y
  ahora reciben 403). Verja 273/273. Riesgo aceptado por el dueño: es
  saltarse un cierre puesto a propósito; si Biwenger lo endurece, puede
  tocar la cuenta. Pendiente para la V8: menos logins por día (reusar el
  token).
  22:07: PRIMERA VUELTA DE VERDAD con el nombre nuevo (#52840094004), verde:
  entra, saldo 1.922.449, once sin tocar, sin escrituras, panel web subido.
  La verja de CI (3.11 y 3.13) verde en 41e30413.
  JUE 31/12 01:00: LA ESTRATEGIA PARA LO QUE QUEDA (docs/LA-ESTRATEGIA.md,
  manda sobre esta pizarra en mercado, hitos y encendidos). Workflow
  wf_6488f08b-ead: 5 medidas, 3 planes, juez y verificador; corregida con
  los 12 puntos importantes del verificador. Objetivo realista 2.º (+4 por
  jornada), máximo 1.º (+7). Una compra por jornada: Quagliata (J18),
  un medio por Guido (J19), otro por Iván (J20), Suazo (J21, con la V8:
  el dueño prefiere no ofertar a mano, 31/12). Orden de la
  J18 escrita a las 00:55: Quagliata 2.349.900, Hinojo (relevo Soria,
  suelo 1.150.000), Javi (relevo Quagliata, suelo 1.280.000).
  01:07: HECHO place_bid Quagliata 2.349.900 y accept_offer Hinojo
  1.206.900. El motor viejo publicó a Javi (1.670.000) al verlo fuera de
  proteger: a las 01:25 vuelve a proteger hasta el repaso de las 08:30.
  JUE 31/12 ~10:30: el dueño ve libres a Antonio Blanco y Dotor, mejores
  que Guido. Escéptico: NO. Blanco (4,0 por jornada en las últimas 5) rinde
  igual que Guridi, que ya es nuestro; comprarlo dejaba la caja del sábado
  en 0,7-0,8 M, dependía de cobrar a Lago en Año Nuevo y gastaba la compra
  de la J19. Dotor no juega desde la J13. El medio de la J19 tiene que
  superar a Guridi (5,0 o más). El once guardado a las 07:22 ya es 3-4-3
  sin Javi ni Lago.
  JUE 31/12 ~11:50: V8 CONSTRUIDA, en la rama de desarrollo (ba765ba6, sobre
  la V7 56b017b0 + main). Cuatro piezas apagadas y fuera del YAML:
  BORDALAS_UN_SOLO_LOGIN (un login por vuelta; 403/429 frenan el resto del
  proceso), BORDALAS_LA_ORDEN_OFERTA_A_MANAGERS (campo vendedor en fichar;
  solo caja propia; retirada a <= 64 h o en la fecha «hasta»; sin rescates a
  Pollo ni a Luismi), BORDALAS_LA_ALARMA_DE_LA_RACHA y
  BORDALAS_EL_MARCADOR_DE_LA_REMONTADA. Cada pieza con revisión adversaria y
  arreglos; integración con 8 verjas en verde (280, --con cada una, --con las
  cuatro, --humo, --paso-0); revisión final PUBLICAR_APAGADO; mi verja 280/280;
  ensayo #52950685675 verde, sin escrituras. Quedan 4 menores, todos solo con
  UN_SOLO_LOGIN encendido (429 pasajero en el camino 'sustituye', panel con el
  freno, prueba A+B, racha tras un 403): ronda V8.1 en marcha antes de
  encenderlo el 13/01. Publicación en main: mar 12/01.
  JUE 31/12 ~13:35: V8.1 en la rama de desarrollo (cb8d7ea8, sobre ba765ba6).
  Arregla los 4 menores: con UN_SOLO_LOGIN, un 429 espera (Retry-After hasta
  5 s; sin él, 1 s) y repite una vez antes de frenar; el 403 frena en el acto;
  en 'sustituye' no se cancela la puja vieja con el freno puesto (la_vieja_sigue
  / sin_puja); el panel no se cae con el freno; prueba A+B; la racha tras un 403
  queda documentada. Revisión adversaria PUBLICAR_APAGADO; mi verja 280/280
  normal y 280/280 con los cuatro (46 interruptores); ensayo #52964093981
  verde, sin escrituras. La revisión dejó 6 menores (marcador con el freno, que
  un 403 siga tumbando el panel, textos, sin_puja con 403, dos pruebas, --con
  repetido en la verja): ronda V8.2 en marcha, también antes del 13/01.
  JUE 31/12 ~15:40: V8.2 + V8.2.1 en la rama de desarrollo (e3832d7e). La
  V8.2 (7aaefe7b) cierra los 6 menores: con el freno del 429 no se escriben
  libros rotos (el marcador guarda nuestro id); un 403 en el tablón tumba el
  panel; sin_puja/la_vieja_sigue también con 403; --con repetido suma en la
  verja. Su ensayo cayó (#52975872855) en una prueba nueva: en Actions la caché
  de managers estaba fresca y la prueba no llegaba al 403. Mi verja no lo vio
  porque aquí esas cachés no existen. V8.2.1 hace que la prueba quite de su
  copia de data/ las 3 cachés que no están en git; reproducido con la caché
  fresca y arreglado. Verja 280/280 (normal y con los cuatro); ensayo
  #52980876343 verde, 280/280 en Actions, sin escrituras. LECCIÓN: una prueba
  que monta el panel sobre data/ tiene que probarse también con las cachés de
  Actions puestas; el ensayo manda sobre mi verja. Ronda V8.3 (5 menores) en
  marcha.
  JUE 31/12 ~17:25: V8.3 + V8.3.1 en la rama de desarrollo (31c5e5b8, sobre
  la V8.2.1). Con UN_SOLO_LOGIN, cualquier 403 para el paso del panel (el
  del saldo fresco, tras escribir el status con la nota); un DELETE con 404
  cuenta como «la vieja ya no estaba»; la inteligencia montada con el freno
  va marcada en el status; la verja dice qué interruptores añadidos encendió
  también en rojo. Textos exactos de lo que pasa con un 403 (dos pasadas de
  revisión). Revisiones adversarias PUBLICAR_APAGADO; mi verja 280/280 normal
  y con los cuatro; test_un_solo_login_v1 42/42 con la caché de managers
  fresca; ensayo #52997284782 verde, 280/280 en Actions, sin escrituras.
  Decidido: UN_SOLO_LOGIN se enciende tal cual el 13/01 (con un 403 el panel
  de Cloudflare se queda en la última vuelta buena, como hoy con un 403 al
  entrar); el aviso del freno en el panel web y la subida aunque caiga el
  paso van en la V9. La V8 queda cerrada para publicar el mar 12/01.

- Yamal se queda (regla del dueño). Venderlo no compra puntos esta semana y
  Pollo podría quedárselo.
- Sáb 26/12 ~10:40: Raphinha (13,2 pts/partido) sale en el Computer por
  27,16 M (hasta el dom 27/12 07:00). Nuestra puja máxima en Biwenger es
  21,38 M y las ofertas por los nuestros solo llegan a las 07:00, así que hoy
  no se le puede pujar. Preguntado el dueño: «No, Yamal se queda». Raphinha
  no se persigue vendiendo a Yamal; si vuelve al mercado, solo con caja propia.
- Deuda entre rondas: la ronda compra a crédito (orden del dueño del 12/10,
  LA_CARTERA) y el cierre la salda en las 64 h antes de cada ronda; desde
  el mié 16/12, dejando al menos 1 M (EL_CIERRE_DEJA_EL_COLCHON).
- Avisos: el panel web; el chat solo para acciones manuales urgentes.
- 10/12 (tras la venta de Boyé, que al dueño no le gustó): antes de vender a
  cualquier jugador de «conservar» (sea con vender_si_ficha o con otra
  orden), aviso al dueño por el chat con nombre, precio y hora, y espero al
  menos 6 h; si dice que no, no se vende. No se recompra a Boyé (lesionado
  hasta enero y sin caja). 11/12: Boyé ya completa sesiones con el grupo
  (FutbolFantasy); si sale al mercado del Computer y la caja propia lo
  paga, se estudia recomprarlo con plan y escéptico.
- 05/12: la mejora del once, APAGADA (su primera puja en 72+ vueltas fue
  Barrios por 8,76 M para +0,64 pts y dejaba la caja en rojo). Ficha la
  orden con el criterio del H2 hasta que la sustituya la mejora nueva (H7).
- 23/12, el dueño: «Haz lo que sea necesario para ganar la liga. Confío en
  ti.» Cuentas: quedan 21 jornadas (J18-J38); a Pollo hay que sacarle +4,5
  por jornada (hoy nos saca ~6) con la mitad de patrimonio; a Luismi, +1.
  Para llegar hace falta subir la plantilla, no solo afinar: el parón
  (hasta la J18 del sáb 02/01) es la mejor ventana. Siguen en pie las
  reglas de siempre (Yamal no se vende; once con 11; caja - pujas >= 0 en
  el primer partido, mejor >= 1 M; «conservar» solo con aviso de 6 h; nada
  con la ronda empezada). Cada mañana, además del portero y el medio del
  H2, se mira si hay en el Computer una mejora clara en cualquier línea
  frente al peor titular de esa línea, pagada con caja propia o con
  vender_si_ficha del sustituido.
  Perfiles (medida del 23/12, wf_19c687f5-290): DELANTERO >= 5,5 pts por
  partido, FF >= 80 %, lista <= 3,3 M, por Isi (+1,6 a +2 por jornada;
  se paga con Guido); DEFENSA >= 5,0, FF >= 90 %, <= 4,5 M, por Javi (+1 a
  +1,5); MEDIO >= 5,0, FF >= 90 %, <= 3,3 M, por Ciss o Guido (+0,7 a +1).
  Aviso al dueño por el chat el 23/12 ~12:40 (regla de las 6 h): desde el
  jue 24/12 08:22 pueden salir, SOLO como sustituidos de una mejora ya
  ganada (vender_si_ficha con si_esta), Guido (~2,76 M), Ciss (~3,18 M),
  Javi (~1,51 M), Guridi (~1,06 M), Herrera (~1,64 M) e Isi (~3,00 M).
  Si el dueño dice que no a alguno, ese no se vende.
- Dom 27/12 08:22: BOYÉ VUELVE AL COMPUTER (4,88 M, sube; 95 puntos en 14,
  5,5 por partido sin su 23 de la J4; FF 80 % «Clave»; volvió de su lesión
  muscular con gol en la J17). Plan y dos escépticos (wf_18d44a0e-e90, caja y
  fútbol): FICHAR CON CAMBIOS. Se salta el tope de 3,3 M del perfil de
  delantero: no hay otro delantero que lo cumpla y la caja aguanta, con tres
  ventas en vez de una. Orden: fichar Boyé a 5.849.900 (+19,9 %: Manzagool,
  que fue a por el delantero del Alavés mientras Boyé estaba lesionado, paga
  +17,4 % de mediana en 3-8 M; la segunda puja daba 5.459.900, P 0,80, y
  avisa de que se queda corta). vender_si_ficha con si_esta Boyé: Isi
  (suelo 2.690.000), Ciss (2.910.000, en vez de Guido: mismos puntos, más
  caja; Guido tiene Levante, Málaga y Celta) y Ure (1.190.000, ya publicado:
  se cobra el lun 07:15). Suelos al ~91 %: el Computer ofrece de 0,951 a
  1,049 del precio y la renovación del motor viejo se come algunas ofertas.
  Isi y Ciss salen de proteger y siguen en conservar (conservar impide que
  el motor viejo acepte sus ofertas; no frena a la orden). Caja a la J18 con
  las tres ventas a sus suelos: +2,43 M (sin Ure, +1,24 M).
  La J18 no gana casi nada (Boyé juega en Betis el lun 04/01; 9,5 por
  partido en casa y 3,2 fuera); desde la J19, +1,2 a +2 por jornada.
  QUÉ MIRAR: lun 28/12 antes de las 04:45, place_bid de 12494 por 5.849.900
  con éxito en escrituras.jsonl. Lun 07:15 GANADO: Boyé de fichar a proteger
  y conservar; comprobar el accept_offer de Ure y la publicación de Isi y
  Ciss. PERDIDO: fuera las tres líneas de vender_si_ficha e Isi y Ciss vuelven
  a proteger (si no, el cierre los tiene como candidatos). Mar 29/12 07:15-
  08:07: accept_offer de Isi y Ciss; si no, mirar sus ofertas. PELIGRO: si
  Boyé sale «doubt», la orden no cobra hasta el sáb (caja en rojo y < 24 h);
  si sale «injured» o «sanctioned», no cobra nunca y la J18 empieza en
  ~-4,4 M: plan B a mano como tarde el vie 01/01 por la tarde (cambiar el
  si_esta de esas líneas a un sano de la plantilla, p. ej. 35678 Roberto,
  para que cobre la oferta del sáb 07:04). Freno a mano de la ronda del mar
  29/12 al jue 31/12 (con la caja cobrada puede pujar hasta 3 M por día).
- Lun 28/12 08:22: BOYÉ GANADO (5.849.900, contra 2 rivales) y las tres
  ventas cobradas a las 07:22: Isi 2.795.400, Ciss 3.104.500 y Ure 1.312.800
  (+7,21 M, todas por encima del suelo). Saldo 2.842.349; la ronda pujó
  1.169.900 por Hinojo (14466, sano): saldo - pujas 1,67 M, J18 cubierta.
  Orden limpia: fichar y vender_si_ficha vacíos; Boyé en proteger y
  conservar hasta el final de la J18; Isi, Ciss y Ure fuera. Plantilla de
  15: el once de la J18 sale con 3-5-2 (Fofana, Olasagasti, Guido, Iván y
  Guridi en el medio); con el tablero de FF parado Boyé sale SIN_PRONOSTICO
  y queda en el banquillo hasta que se publique el arreglo (hoy 09:05). El
  recordatorio del mar 29/12 queda solo con el freno de la ronda y la caja.
  Mejoras: no salió ninguna (Pablo García, 5,2 por partido, en duda).
- Lun 28/12 ~11:15: EL DUEÑO: «Mejoramos medio y defensa entonces» (tras
  descartar Zabiri por Roberto: +~1 por jornada por ~5,3 M). Plan y dos
  escépticos (wf_1104e117-eae, caja y fútbol): HOY NO SE FICHA A NADIE.
  Moi Gómez (Pollo, 2,46 M): viene de lesión muscular (05-18/12, en la J17
  jugó 45'), +0,35-0,75 por jornada sobre Guido: ruido. Chust (Pollo, pide
  5,53 M, +18 %): mejora clara a Javi y a Abde, pero no cabe en la caja.
  Marcos Alonso (Computer, 2,03 M): 36 años, mismo 4,0 que Javi, caja en
  0,94 M. Y LA ORDEN NO PUEDE COMPRAR A MANAGERS: `correr` borra
  «de_managers» (la_orden_del_gestor.py ~1147) y `decidir` se salta en
  silencio al que no está en el mercado del Computer (~347). Una oferta a
  mano a un manager no tiene plazo, la foto y el cierre la cuentan como puja
  viva y nadie la retira: no se hace antes de la J18.
  PERFIL PARA LAS MAÑANAS DEL MAR 29 Y MIÉ 30 (solo Computer; después del
  reparto de las 07:00):
  (1) PRIMERO UN MEDIO POR GUIDO (163, aviso del 23/12): ok o apercibido;
  62 puntos o más (Guido 52, Iván 65) con 13 partidos o más; titular en sus
  3 últimos de Liga con 70' o más y FF 85 % o más para la J18; sin doubt ni
  injured en sus 3 últimos (Biwenger) ni lesión muscular en 30 días (FF); de
  la J18 a la J21 como mucho un grande (Madrid, Barça, Atlético).
  (2) UN DEFENSA SOLO SI MEJORA A ABDE (vuelve en la J19 con 62 puntos y 17
  partidos; el tercer central desde la J19 es él o Lago, no Javi): 72 puntos
  o más, 14 partidos o más, Clave o Importante, 90' en sus 3 últimos de Liga
  y FF 85 % o más; sustituye a Javi (33839, aviso del 23/12).
  (3) IVÁN NO SE TOCA (65 puntos, juega siempre, 3 de 4 en casa). Lago y
  Guridi no se venden antes de la J18 (recambio si Yamal no llega).
  (4) Si Pollo los vende al Computer y salen en su mercado: Deossa SÍ por
  Guido (75 puntos, 17 partidos, titular 78-90' sus 3 últimos); Chust SÍ
  después de la J18 (por Javi o Lago); Moi NO.
  TOPES (con Hinojo ganado y sin revender; si se pierde o se cobra, +1.169.900
  a cada uno): por Guido 2.969.900; por Javi 1.919.900; los dos juntos como
  mucho 4.219.900 entre los dos (mejor de uno en uno). Fórmula del día:
  (saldo - pujas vivas) + 0,951 x precio del sustituido el SÁBADO - 1.000.000,
  hacia abajo en 9.900. Puja: lo mínimo que gane (+2-3 % en 9.900) o hasta
  +20 % si hay pelea y cabe. SUELO del sustituido: 92 % de su precio esperado
  el sábado (hoy Guido 2.250.000, baja 30.000/día; Javi 1.240.000).
  EL COMMIT (uno solo, con validar None y verja): fichar X; vender_si_ficha
  con dos líneas para el sustituido, una normal {si_esta X, suelo} y otra de
  red {si_esta X, suelo, si_saldo_negativo true, desde 2027-01-01T07:00+01:00};
  el sustituido sale de proteger (sigue en conservar); no_pujar para toda
  puja viva de la ronda. Vuelta siguiente: puja viva y sustituido publicado
  (lo publica la liquidez del motor viejo en 1-2 vueltas). Ganado: X de
  fichar a proteger y conservar. Perdido: fuera las líneas y el sustituido
  vuelve a proteger. CUÁNDO: el mercado del mar 29 es el mejor; el del mié
  30 vale; el del jue 31 solo si la caja aguanta sin cobrar al sustituido
  (puja de 1.672.449 como mucho); el del vie 01 ya es para la J19.
  OJO: si X se gana y se lesiona antes de vender al sustituido, la orden no
  vende y el cierre tampoco: la línea de red (si_saldo_negativo) es la
  salida. Desde el mié 22:00 el cierre dirá FALTA si la caja baja de 1 M y
  venderá a Hinojo: es lo esperado.
- Mar 29/12 08:22: LA MAÑANA. Vueltas de las últimas 12 h en verde. La ronda
  GANÓ a Hinojo (1.169.900; en su libro con Guridi). Saldo 1.672.449, sin
  pujas vivas (plazo sáb 02/01 13:45). Orden sin nada que limpiar.
  Mejoras: no salió ninguna que la caja pague. Del Computer solo Tenaglia
  (Alavés DEF, 76 puntos en 17, FF 95 %, apercibido) pasa el filtro de
  «mejor que Abde» (62), pero cuesta 3,44 M (baja 40.000/día) contra un tope
  de 1.919.900, y sus últimos 5 suman 19 (Abde 22). Ningún medio llega a
  Guido (Gerenabarrena lesionado; Gavi 20 %). Si Tenaglia sigue en el mercado
  después de la J18 y baja, se mira con Javi + Hinojo como pago.

## Versiones (encargo del dueño del 05/12: «nuevas versiones cada 3 días o
## al menos una semana»)

Ritmo:
- CONSTRUIR: sábado y miércoles. Medir lo de la versión anterior con puntos
  reales, elegir 2-4 mejoras (por puntos por jornada), construirlas
  APAGADAS en ramas con revisión adversarial y juntarlas en una rama de
  versión con todas las verjas y el ensayo.
- PUBLICAR: martes (acabada la jornada del fin de semana): la rama de
  versión entra en main con todo apagado; los encendidos van uno por ráfaga
  (mar y mié; nunca jue/vie ni con una ronda en juego).
- En el parón (22/12-02/01), sin rondas: una versión cada 3 días.
- Cada versión deja en el panel, en llano, qué cambia para el dueño.

Versiones:
- V1 PUBLICADA el mar 08/12 13:13 (e8f252a7; cuatro verjas en verde con la veda
  activa y el sin dato encendido; revision de 2: subir). Sprint 1. El once no alinea al suplente de la confirmada
  ni al 0 % de FF (y desde el parche del 05/12, solo el 0 % de una página
  de FF de LA MISMA jornada); modo seguro y verja en CI; menos escritores;
  libro de caja único en sombra; xP calibrado sin cablear.
  Rama local integracion-sprint1 = d48b28ab (lleva el parche). Copia en
  origin claude/ecstatic-turing-j6tgw6 (e7b2a357; la V1 es su 2.º padre).
  A main entra integracion-sprint1 (o d48b28ab), no la copia.
- V2 (mar 15/12), construida el sáb 05/12 (rama local version-1512 =
  d23960f6, sale de la V1 final; cuatro verjas en verde, 257/257). Entra
  en main TODO APAGADO:
  - LAS ALARMAS (BORDALAS_LAS_ALARMAS): Pepe marca en status.json y en el
    panel lo que pide criterio (titular nuestro lesionado o en duda, puja
    viva por un lesionado, caja justa, candidato del criterio en el
    mercado). Los agentes trabajarán sobre esas alarmas.
  - EL ADELANTO DE JP (BORDALAS_EL_ADELANTO_JP): lee el mercado de Jornada
    Perfecta, que cambia el estado de un jugador antes que Biwenger, y
    apunta la diferencia. Solo mira: no toca el once.
  - LA MEJORA NUEVA EN SOMBRA (BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA): primer
    trozo del cerebro único (src/gestor/: xP, puja por valor,
    config/los_objetivos.json). Apunta lo que compraría; no puja.
    Prueba hacia atrás hoy: 1 compra con puntos (0,73 pts por M) frente a
    4,55 de lo viejo. NO cumple aún: se repite cada martes.
  Antes de encender lo de la V2 (lo arregla la V3):
  - Las alarmas no pueden pedir tocar el once con la ronda en juego.
  - Las alarmas deben leer el adelanto de JP; el panel no puede callarse
    si el parte falla; la fecha «desde» necesita un libro en data/.
  - El adelanto de JP: una corrida a mano con una foto real.
  - La mejora nueva: la comprobación de caja tiene que poder fallar y los
    puntos por M se comparan en el mismo horizonte.
- V3 CONSTRUIDA mié 09/12 (rama local version-2212 = 668ad7cc, sale de la
  V2 + main; subida a origin claude/ecstatic-turing-j6tgw6; cuatro verjas
  en verde, 261/261, también con los 88 interruptores encendidos; 2
  revisores por pieza y arreglos). Todo APAGADO:
  - LAS ALARMAS V3: con la ronda en juego o en la veda no piden tocar el
    once (lo dan como información); leen el adelanto de JP (vale la lectura
    de la misma vuelta); si algo no se puede mirar, lo dicen; libro «desde»
    en data/telemetry/las_alarmas_desde.json. Hacia atrás J9-J15: la V2 habría
    pedido 5 veces tocar el once con la ronda en juego (13 pts en riesgo);
    la V3, 0.
  - LA MEJORA NUEVA EN SOMBRA V3: la caja ya puede fallar; puntos por M en
    el mismo horizonte (3 rondas). Hoy NO CUMPLE: 4,38 frente a 6,81 de lo
    viejo, 1 compra frente a 7.
  - LA FOTO CON LA JORNADA (BORDALAS_LA_FOTO_CON_LA_JORNADA, nuevo): la
    foto de FF de la mañana guarda la jornada de cada página. No decide
    nada; sirve para medir EL_CERO_DE_FF en puntos tras J17-J19 (se queda
    si TOTAL >= 0).
  - LA CAJA VE LA ORDEN (BORDALAS_LA_CAJA_VE_LA_ORDEN, nuevo): el cierre
    cuenta lo que pagan las ventas de vender_si_ficha antes de la ronda (no
    vende a Boyé para pagar a Pepelu) y la ronda ve la puja de la orden de
    la misma vuelta. Sustituye el apaño de «proteger» del 09/12.
  Ensayo en verde (mié 09/12 15:22, run 48322897008, con los 5 de la V3
  encendidos): ninguna escritura; en la veda las alarmas dan el once como
  información; la lectura de JP de la misma vuelta se lee.
  Revisión de los arreglos (mié 09/12, 4 revisores y 7 escépticos): 0
  bloqueantes; 7 fallos medios confirmados, todos en código apagado
  (libro «desde» de JP, prueba de la mejora, «TOTAL +0» sin medir en la
  prueba del once, holgura de la caja que ve la orden).
  PUBLICADA mar 15/12 12:58 con la V2 y la V3.1 (f1b50652, todo apagado).
- V3.1 CONSTRUIDA sáb 12/12 (rama local version-2212 = 2a3c6fd7, V3 + main
  del 12/12 + 4 piezas; subida a origin claude/ecstatic-turing-j6tgw6;
  cuatro verjas en verde, 263/263, también con los 90 interruptores; 2
  revisores por pieza y arreglos; ensayo en verde sáb 12/12 14:23, run
  48978838764, con los 7 de la V3/V3.1 encendidos y ninguna escritura).
  Todo APAGADO:
  - Los 7 fallos medios de la V3, arreglados (alarmas y foto; mejora en
    sombra y caja que ve la orden). La prueba del once dice «NADA MEDIDO»
    en vez de un +0 sin dato; la mejora en sombra nunca propone vender a
    Yamal ni a un protegido. La mejora en sombra sigue sin cumplir (1
    compra, 4,38 pts/M frente a 6,81 de lo viejo).
  - EL LIBRO DE PUJAS LIMPIO (BORDALAS_EL_LIBRO_DE_PUJAS_LIMPIO, nuevo): una
    fila por puja; las que retiramos nosotros salen como canceladas, no
    como perdidas. Solo cambia lo que cuenta el panel. Hoy: 69 ganadas, 31
    perdidas, 7 canceladas; nos ganan por 129.441 de mediana (el libro
    viejo decía 83/40 y 155.832, con duplicados).
  - LA FASE DE LA J23 (BORDALAS_LA_FASE_DE_LA_J23, nuevo): la parte 2 de la
    J23 (febrero) va como fase aparte, igual que la J8 aplazada: plazo de
    caja en su primer partido y el cierre pensando en la J24. Solo actúa
    una vez jugada la parte 1. Hacia atrás: 0 diferencias en lo ya jugado.
  - EL CIERRE DEJA EL COLCHÓN (BORDALAS_EL_CIERRE_DEJA_EL_COLCHON, nuevo;
    sáb 12/12, rama version-2212 = 629c4c3f, fusión propia para poder
    revertirla): primero elige lo mismo que hoy para llegar a 0 y después
    añade lo que falte hasta 1 M; por debajo del 90 % solo vende lo que
    hace falta para llegar a 0; si da ERROR, vuelve a 0 solo. 2 revisores
    (3 bloqueantes, arreglados; revisión posterior OK: en 45.000 casos
    nunca acaba peor que hoy). Apagado = igual byte a byte. Verjas:
    264/264 normal y con él, --humo 22/22. Hacia atrás con puntos reales:
    0 puntos perdidos (J11 sin cambios; J8 aplazada habría vendido a Boyé
    al Computer, que no jugaba; hoy los 12 de «conservar» están
    protegidos). Vista previa del mié 22:07: igual que hoy en los 14
    casos (vende a Isi y, si lo ganamos, a Belocian); solo actúa si la
    caja queda entre 0 y 1 M (p. ej. jue 07:15 vendería a Guido, que es
    titular: Pepe rehace el once en la vuelta siguiente; el guardián lo
    mira).
    Ensayo en verde sáb 12/12 17:39, run 48998131184, con él encendido:
    264/264, ninguna escritura, el cierre dice JORNADA_EN_CURSO (J16).
  PUBLICADA mar 15/12 12:58 con la V2 y la V3 (f1b50652, todo apagado;
  cuatro verjas en verde: 264/264 normal y con los 8 nuevos, con los 97
  solo la roja conocida de BORDALAS_ENSAYO, --humo 22/22).
- V4 PUBLICADA mar 22/12 12:25 en main (871f3780; fusión --no-ff de
  f4302d7d, todo apagado). Cuatro verjas en el árbol final: 266/266 en 3.11
  y 3.13, 266/266 con los 3 interruptores nuevos, --humo 22/22. Primera
  vuelta 13:07 (run 51053316573): verja 266/266, el motor de liquidez
  publica a Marc Santos (el único sin proteger; esperado). (Lista mié 16/12; rama claude/ecstatic-turing-j6tgw6 =
  f4302d7d):
  - EL CALENDARIO EN EL ONCE, SOLO EL TOP-3 (BORDALAS_EL_CALENDARIO_EN_EL_ONCE,
    ya existía; mar 15/12, rama cal-top3 = c6a08ed0, subida a origin
    claude/ecstatic-turing-j6tgw6): el once solo baja a quien juega contra
    uno de los 3 primeros (por puntos por partido): defensa x0,65, medio
    x0,85, delantero x0,75, portero igual. Casa/fuera y los demás rivales
    ya no cuentan. Con puntos reales J1-J16: +0,93 pts por decisión
    cambiada [+0,36, +1,47] (J8-J16: +1,10), frente a +0,42 de la regla
    vieja (casa/fuera x top-6). Hacia atrás J10-J16: 0 onces cambiados.
    J17: igual (solo Javi, suplente, x0,65). J18: 4 de los nuestros contra
    Barça o Atlético (Cabrera, Roberto, Ciss, Isi); cambiaría 2. Tabla de
    más de 7 días = neutro. 2 revisores: OK (solo menores; el comentario
    viejo, arreglado). Verjas: 264/264 normal y con él (3.11 y 3.13), con
    los 97 solo la roja conocida de BORDALAS_ENSAYO, --humo 22/22. Apagado
    = igual byte a byte. La mejora y el cierre siguen con su factor viejo:
    unificarlo después, sin prisa.
    Ensayo en verde mar 15/12 12:32, run 49530352827, con él encendido:
    Javi x0,65 (Atlético, top-3), los demás x1,0. La única escritura
    (publicar a Roberto) es de la V10 con la orden vieja de la rama; en
    main Roberto está protegido.
    Pendientes menores (antes de agosto): tabla con pocos partidos =
    neutro; el aplazado contra un grande cuenta x1,0.
  - LA RONDA NO PISA EL CIERRE (BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE, nuevo):
    si la puja se resuelve (reset de las 07:00) a 64 h o menos del primer
    partido de la próxima ronda, la ronda solo puja si la caja queda en el
    objetivo del cierre (1 M con el colchón): saldo - pujas vivas - lo ya
    pujado en la vuelta (cesta, BUY, carril, orden, chollos, motor viejo).
    Sin calendario no compra. Hacia atrás 16/10-16/12: 19 pujas, 8 dentro;
    frena a Fortuno, Nacho Pérez y Ruibal y retrasa a Espi: 0 puntos y 0 €
    (ya se habían retirado o perdido). No cubre las pujas a crédito que se
    resuelven ANTES de la ventana (Guido, Isi y Ciss: la venta de Cabrera
    habría pasado igual). Ensayo: DENTRO_CON_CAJA (jue 07:00, a 55 h de la
    J17, caja 1.508.549, nada frenado).
  - EL ONCE PESA LA TITULARIDAD (BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD,
    nuevo): el once multiplica por la raíz de P (P = titular según FF;
    hasta el 5 % todos igual; el 0 % viejo y el de la jornada, en el orden
    de apagado). Medida J10-J16: 380 -> 381 (+1, una sola decisión:
    Zubeldia por Ramón en la J13), bootstrap [+0, +3]; rivales +4. Hoy no
    cambia nada. Es poco para encender: se mide otra vez con J17-J18.
  - Arreglos menores (sin interruptor): la frase de SIN_CARRIL en el
    tablón, el nombre de la salida saltada con SIN_COMPRA_V10, el reloj
    falso (las fechas de verdad siguen siendo fechas) y la prueba del
    marcador con el reloj movido.
  - Revisión: 2 revisores por pieza; segunda revisión (5 hallazgos, 1
    mayor) y tercera mirada (2 mayores: el 0 % viejo frente al 0 % de la
    jornada en el once; la cesta contada dos veces en la ronda). Todo
    arreglado. Verjas en f4302d7d: 266/266 normal (3.11 y 3.13) y con los
    3 nuevos. En la integración (d6a2f101), con todos: solo la roja
    conocida de BORDALAS_ENSAYO; --humo 22/22.
    Ensayos en verde mié 16/12: 49802087020 (d6a2f101), 49815217989
    (979aea04) y 49824015717 (f4302d7d), con los 3 encendidos: 266/266,
    sin escrituras; el once de la J17 cambiaría a Javi (x0,65, Atlético)
    por Marc Santos.
    Antes de encender cualquiera de los dos nuevos: otra revisión de 2
    (cada mirada encontró algo nuevo con el interruptor puesto).
  - Medida de la semana (09-16/12): J16 45 (6.º); el once era el mejor
    posible: la diferencia es la plantilla. Pujas: 5 ganadas y 1 perdida
    (Belocian, por 87.100); sobraron 651.499 € sobre la segunda puja
    (592.900 en Fofana, +21,6 %). Caja >= 1 M en todos los plazos. Ningún
    interruptor empeoró nada. Idea para la V5: ajustar la prima a la
    segunda puja que se espera.
- Medida del 12/12 (puntos reales): J8 cerrada 47 (los vendidos SÍ
  puntúan en la fase aplazada: Unai sumó 3); general Pollo 865, Luismi
  799, Pepe 792. J16: 14 puntos en 3 partidos. Interruptores: APAGAR la
  veda del aplazado (sin prisa: no protegía nada y dio las 2 vueltas rojas
  de la semana); EL_QUE_SE_QUEDA_SIN_DATO y EL_CERO_DE_FF se quedan.
  RIESGO: la ronda no liquida a tiempo con LA_CARTERA encendida y el cierre
  apunta a >= 0, no a >= 1 M. Se estudia el remedio antes del jue 17/12.
  REMEDIO (sáb 12/12, estudio con simulación de 2.000 vueltas y escéptico):
  - Hecho hoy: la orden protege a los 12 de «conservar» hasta la J17 (el
    cierre no mira «conservar»; sin esto vendía a uno en el 62 % de las
    vueltas, con Ramón, Herrera o Javi). Cuesta: la mejora no puede cambiar
    a esos 12 esta semana. Se quita al renovar la orden (caduca lun 21/12).
  - EL_CIERRE_DEJA_EL_COLCHON (nuevo, apagado): el cierre apunta a 1 M en
    vez de 0; si falla, vuelve a 0 solo. Simulado: caja < 1 M al empezar la
    J17 del 39 % al 0,1 %; cuesta ~0,3-0,6 pts esperados (vende antes a
    Isi o Guido). Sale el mar 15/12 en su propio commit; se enciende el mié
    16/12 10:47 si la repetición con puntos reales (J11, J8 aplazada) y la
    vista previa del mié 22:07 están bien. Decisión final mié 16:00.
    Se mira: mié 22:07, mié 23:07 y jue 07:15 (sin ERROR, objetivo 1 M,
    solo vende lo de la ronda). Si falla, se quita la línea. Juicio: lun
    21/12 con los puntos reales de la J17.
    JUICIO lun 21/12: SE QUEDA. En la J17 no tuvo que vender ni cancelar
    nada (EN_POSITIVO en todas las vueltas del 16/12 22:07 al 19/12 13:07,
    sin ERROR, objetivo 1 M): la caja ya estaba en 1.508.549 tras vender a
    Cabrera (orden, viaje) y la J17 empezó con 1,51 M sin pujas. 0 puntos
    perdidos por él; los nuestros hicieron 67 en la J17. Coste 0. Su primera
    prueba de verdad es la J18 (ventana desde el mié 30/12 22:00): hoy la
    ronda ya puja a crédito (Drkusic 1.299.900; caja libre -561.251).
  - Si no se enciende: jue 08:30 (y vie 08:22), si la caja proyectada está
    por debajo de 1 M, «viajes» de la orden vende un jugador de la ronda que
    no esté en el once. Aviso al dueño antes del mié 16:07.
  - Emergencia: si el vie 08:22 el cierre dice FALTA (no llega a 0) y no
    queda nada de la ronda, aviso al dueño con nombre, precio y hora, y a
    las 6 h se desprotege a un suplente de «conservar» (antes del sáb 07:15).
  - Después (parón, antes de la J18): LA_RONDA_NO_PISA_EL_CIERRE: a menos de
    64 h la ronda solo puja con caja propia dejando 1 M.
- Medida del 09/12 (V1, puntos reales): J15 Pepe 48 (el mejor once posible
  daba 47: la alineación no perdió puntos). Lo que falta es plantilla (70,5
  M frente a 144,7 de Pollo y 131,6 de Luismi). Pujas en disputa: 0 de 3
  (Zabiri, Boyomo, Logan Costa; los rivales pujan +9 % a +32 %).

Agentes de guardia (05/12, el dueño: «los agentes corren pocas veces»; a
criterio del gestor): mercado 08:22; vigía de noticias 10:37, 14:37 y 23:37
(nace por Boyé y Roberto, tocados el vie 23:00); el once 13:14 y 20:14; parte
médico 18:37; rivales 20:47; construir mié y sáb 11:17; publicar mar 12:43;
encendido mié 10:47. El dueño da al gestor permiso total para cambiar la
arquitectura si ve una mejor.
- V4 y siguientes (parón): el cerebro único (H10), por áreas.
- V5 PUBLICADA sáb 26/12 09:58 en main (fusión 6e3ec541 de version-2312 =
  85f10282, todo apagado; ningún interruptor nuevo en el YAML). Verja local
  268/268. Primera vuelta #51925956316 (10:07): verde, verja 268/268, sin
  escrituras (ronda y orden NADA_QUE_HACER).
- V5 CONSTRUIDA mié 23/12 (rama local version-2312 = a14b8ff3; en origin
  claude/ecstatic-turing-j6tgw6 = 85f10282, mismo árbol). SE PUBLICA EL
  SÁB 26/12 12:43 (adelantada: en el parón, una versión cada 3 días; así la
  sombra de la puja tiene una semana de mercado antes de la J19). Entra en
  main TODO APAGADO:
  - LA PUJA SEGÚN LA SEGUNDA (BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA y su sombra
    BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_EN_SOMBRA; src/gestor/la_segunda_puja.py):
    la ronda estima la puja rival más alta con subastas parecidas del
    escaparate (precio, subida, puntos, posición, cuándo). La puja de
    siempre pasa a ser el MÁXIMO: si el rival p20 ya llega al máximo
    (P(ganar) < 0,2), no puja; si no se espera rival, puja precio +1 % en
    9.900; si hay rival por debajo, puja justo encima de su p75. Sin datos,
    puja como hoy. Nunca más que hoy; siempre pasa los mismos topes, colchón
    y hucha. Hacia atrás (20/10-22/12, solo lo que la ronda hace): 28 pujas,
    las mismas 11 ganadas al mismo precio, 7 perdidas que ya no se pujan
    (15,9 M de crédito libre) y 0 ganadas dejadas. La sombra solo apunta la
    estimación en el libro de la ronda (0,3 s por vuelta, no escribe nada
    más). Script para la mañana: scripts/la_segunda_puja.py <id> [--maximo]
    da P(rival), p50/p75/p90 y la puja sugerida.
  - CONSERVAR SE RESPETA (BORDALAS_CONSERVAR_SE_RESPETA): ningún escritor
    vende, publica ni acepta oferta por uno de «conservar» salvo la orden
    (vender_si_ficha) o el cierre cuando la venta hace falta para llegar a 0
    (para_el_0). La liquidez del motor viejo, la ronda, los chollos, la
    mejora y la rotación los saltan; el colchón de la ronda ya no los cuenta
    al 92 %. Hoy no cambia nada: los 15 de conservar siguen en proteger.
  - Medida de la semana (16-23/12): J17 70 (once 67 por totales; a toro
    pasado 74: la única decisión que perdió puntos fue Guido 1 frente a
    Abde 8, con FF 80 % frente a 60 % y Abde apercibido). Pujas: de 6 vivas
    a su resolución solo se ganó Guridi (sin rival); las disputadas se
    fueron a +18/+65 % y la ronda pujaba +1/+1,6 %. Caja >= 1 M en el plazo
    de la J17. Ningún interruptor empeoró nada (apagar: ninguno).
    EL_ONCE_PESA_LA_TITULARIDAD: +0 en la J17, +1 en 8 jornadas: neutro.
    Libros con fallos menores (para la V6): el libro de pujas apunta Ruibal
    como perdida (se retiró) y guarda el importe de la ronda, no el de
    Biwenger; el libro de posiciones sigue con Cabrera abierta.
  - Revisión: 2 por pieza y arreglos (73c9f2ae, e678237c); revisión tras
    los arreglos wf_b9f3bd26-1d3 (3 revisores y un escéptico): FUSIONAR
    APAGADO, nada bloqueante. Los 2 «medios» del cierre con conservar
    (un conservado de la cartera alineado no se vende ni para llegar a 0;
    para_el_0 elige conservados aunque otros basten) el escéptico los deja
    en menores: con la orden de hoy no pasan (conservar entero dentro de
    proteger) y encender mejora la caja frente a main. Se arreglan en la V6
    ANTES de sacar a nadie de proteger.
  - Verjas en a14b8ff3: 268/268 normal (3.11 y 3.13), 268/268 con las dos
    piezas, con la sombra + conservar y con las dos + LA_RONDA_NO_PISA_EL_CIERRE;
    con todos solo la roja conocida de BORDALAS_ENSAYO; --humo 22/22.
    Ensayos en verde mié 23/12 (85f10282): 51355354608 (sombra + conservar)
    y 51355458403 (la puja), 268/268 y sin escrituras (hoy la ronda no
    tenía candidatos).
- V6 CONSTRUIDA sáb 26/12 (workflow wf_41c0446b-a1f; rama local
  version-2612 = 89950a09, en origin claude/ecstatic-turing-j6tgw6). SE
  PUBLICA EL MAR 29/12 12:43. Entra en main con todo lo nuevo APAGADO:
  - EL CIERRE CON CONSERVAR EN DOS PASADAS (tras BORDALAS_CONSERVAR_SE_RESPETA,
    que ya estaba en main y apagado): primero vende sin los de conservar; un
    conservado solo si aún falta para llegar a 0, el mínimo, y a 40 h o más
    no se vende a ninguno ni se marca para_el_0 (rehace la primera pasada
    contando lo que cobraría el conservado a menos de 40 h: el bloqueante de
    la revisión, encadenar 50 h -> 30 h daba 217 diferencias y ahora 0).
    Huella de main en 400 + 1.500 casos: apagado igual.
  - LA PUJA SEGÚN LA SEGUNDA, menores: el resumen de la sombra solo cuenta las
    pujas de verdad (freno PUJA) y da un veredicto (SIN_MEDIDA, NO_ENCENDER,
    ENCENDER, ENCENDER_SIN_PROBAR, ENCENDER_SOLO_NO_PUJAR; mínimo 10 casos);
    guardia del 9.900; calendario de cada día en la prueba hacia atrás; la
    vuelta en que cambia la segunda se apunta; «la otra pasada» (la sombra
    mira también qué compraría con el crédito que libera, sin ejecutar);
    BAJAR la puja pasa a un interruptor aparte,
    BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_BAJA_LA_PUJA (nuevo, apagado): con las
    primas medidas solo existe por debajo de 1 M y a 64 h o más. Guardia del
    cruce puja + conservar + no_pisa. Hacia atrás (1.840 subastas, 29 pujas
    de la ronda desde el 20/10): las mismas 12 ganadas al mismo precio, 6
    perdidas que ya no se pujan (12,86 M de crédito libre), 0 ganadas
    dejadas. OJO: la sombra está encendida, así que su código nuevo corre en
    producción en cuanto se publique: en la publicación, paso 0 rehecho.
  - LOS LIBROS LIMPIOS (BORDALAS_LOS_LIBROS_LIMPIOS, nuevo, apagado): en el
    libro de pujas, una puja retirada pasa a CANCELLED (ni ganada ni
    perdida) y el importe es el de Biwenger; en el de posiciones, la vendida
    se cierra con su venta. Medido: 25 de 134 filas de pujas cambian (9
    canceladas, entre ellas Ruibal; 16 importes; «nos ganan por» 171.000) y
    41 posiciones pasan a cerradas (Cabrera incluida; realizado -3,40 M en
    45). Al encenderlo reescribe los dos libros (se puede deshacer).
  - LA RONDA NO PISA EL CIERRE, arreglos (revisión de 2: ENCENDER TRAS
    ARREGLOS): la prueba del YAML va aparte para invertirla al encender;
    instrucciones «AL ENCENDERLO» en la nota de la pieza; prueba que fija lo
    que no cubre en la J18 (las pujas del 29/12 se resuelven el 30/12 07:00,
    a 79 h: fuera de la ventana; ampliar a 88 h sería pieza aparte).
  - Verjas en 89950a09: 271/271 normal; 271/271 con las 6 (conservar, la
    puja, su sombra, no pisa, baja la puja, libros limpios); 271/271 con las
    72 de QUE_HACE; con los 101 del inventario solo la roja conocida de
    BORDALAS_ENSAYO; --humo 22/22. Ensayos sobre la rama: #51952996706
    (producción, con la sombra) y #51953014285 (+ no pisa, conservar y
    libros limpios): los dos 271/271 y Write used NO.
  - Medida 23/12-26/12: 5 escrituras, todas OK; la caja cuadra al euro
    (3.204.749 + 250.000 - 1.229.900 + 744.600 - 1.489.900 = 1.479.549). Los
    dos interruptores del 23/12 (caja de la vuelta y vuelta con turno) hacen
    lo que deben: 68 vueltas, 0 diferencias con Biwenger; apagar: ninguno.
    La venta de Marc Santos (25/12, 744.600) la hizo el MOTOR VIEJO por buen
    precio (ACCEPT_RECOVERY_OFFER, prima +3,4 %), sin falta de caja: su
    guarda de posición contó a Abde (sancionado) como 4.o defensa. Precio
    bueno, decisión mala (costó comprar a Lago). Hoy no puede repetirse:
    todos menos Ure están en proteger. Va a la V7.
  - Revisión tras integrar (wf_4a0f2e22-f25: 3 revisores y un escéptico):
    PUBLICAR APAGADO. Con los 41 del YAML (la sombra incluida) la V6 escribe
    a Biwenger lo mismo que main (1.500 estados y 28 días vuelta a vuelta);
    la otra pasada no muta nada, no escribe y tarda ~3 ms. 7 hallazgos, todos
    menores para el escéptico; arreglados en 49a75f18 (solo pruebas,
    comentarios y el medidor): la guardia «sombra en el YAML» quitada (si
    no, quitar la sombra tumbaba la verja), el medidor lee bien las filas de
    la V5, textos de NO_PISA y del cierre con relevos (NO encender la mejora
    del once con su relevo junto con conservar). Rama en origin = 49a75f18.
    AL PUBLICAR (mar 29/12): en el árbol final, verja entera y, lo último,
    --paso-0; config/paso_0.json en el commit de la publicación.
  - PUBLICADA mar 29/12 ~13:20 (8dc89c99, merge --no-ff de 119cb7e2, sin
    conflictos): verjas normal 272/272, --con los 4 de la V6 272/272, --con
    los 99 del inventario 272/272 y --humo 22/22; paso 0 (99 probados) en el
    commit de la publicación. Primera vuelta con la V6 #52527127658 (14:07)
    verde. Todo apagado salvo lo que ya estaba encendido.
- V7 (se construye el mié 30/12 11:17): (1) la guarda de posición del motor
  viejo no cuenta a los sancionados ni a los lesionados del próximo plazo;
  (2) ACCEPT_RECOVERY_OFFER en el parón solo con falta de caja o cerca del
  plazo; (3) el origen de las escrituras del motor viejo con el nombre de la
  acción y target_source del libro de pujas desde escrituras.jsonl; (4) NO
  PISA a 88 h (las pujas del día antes de la ventana); (5) el colchón de la
  cartera no cuenta a los protegidos (Guridi). Antes de sacar a nadie de
  proteger tras la J18, (1) y (2) en main y encendidas. (6) QUE SE VEA SI FF
  FALLA (del arreglo del 27/12): imprimir y guardar starter_refresh (estado
  y error) en el log, autopilot_log y status.json; stale_fallback lo apunta
  en el fichero sin tocar los jugadores; una página bajada con 0 filas
  cuenta como error; el lookup avisa si el tablero tiene más de ~24 h; no
  escribir como REFRESHED un tablero de 0 jugadores; los códigos de estado
  de FF 1, 31, 41 y 51 (hoy SIN_CLASIFICAR; el 1 va con apercibido). (7)
  TTL mínimo de ~55 min para FF (calculate_refresh_seconds piensa en una
  vuelta cada 15 min: las 48 h antes de cada jornada baja las 20 páginas en
  cada vuelta). (8) La orden y los managers: `decidir` se salta en
  silencio una línea de fichar que no está en el mercado del Computer (que
  deje un NADA con motivo «LO_VENDE_UN_MANAGER» o «NO_ESTA_EN_EL_MERCADO»),
  y decidir si la orden debe poder ofertar a managers con plazo y retirada
  automática antes del cierre. (9) acquisition.targets: el NO_MEJORA de
  Chust («124 frente a 125») mezcla puntos de la temporada pasada; comparar
  con los de esta temporada.
- PUBLICADO lun 28/12 ~08:45 (7778ce5a, merge de eece087a; verja 269/269
  en UTC). Comprobado en la vuelta de las 09:07 (#52253615008, verde):
  futbolfantasy_board.json updated_at 28/12 08:12 UTC, REFRESHED, errors
  vacío, team_pages 20, matched_roster 15/15, 138 jugadores; «Con pronostico
  de titular: 61/61». Lago 70 %, Boyé 80 % (Clave), Yamal 70 % (Dios, en
  duda), Iván 70 %, Guridi 80 % (Rotación). El once guardado en Biwenger
  pasó de 3-5-2 a 3-4-3: Boyé entra y Guridi va al banquillo (live = el
  recomendado). Vuelta de las 10:07 (verde): HIT, el tablero no se reescribe
  (mismo updated_at; 0,7 s antes de «Perfiles», frente a 11 s al rehacerlo).
  Pendiente: los puntos (6) y (7) de la V7.
- V7 CONSTRUIDA mié 30/12 (construcción, integración y revisión final de 3
  en workflows; rama version-3012 = 1558cd45, subida como
  origin/claude/ecstatic-turing-j6tgw6). Tres piezas, las tres APAGADAS y
  fuera del YAML:
  (a) BORDALAS_EL_MOTOR_VIEJO_MIRA_EL_PLAZO = puntos (1) y (2). La guarda
  de posición del cobro no cuenta a los sancionados ni a los lesionados del
  plazo, salvo con la caja en rojo (entonces cuenta a todos, como main:
  arreglo de la revisión, porque con la J18 bloqueaba la oferta que tapa el
  agujero). ACCEPT_RECOVERY_OFFER en el parón solo con falta de caja o a
  64 h o menos de la jornada. Reproduce el 25/12: Marc Santos no se vende;
  con falta de caja, sí. Sin fecha del primer partido y con caja de 1 M o
  más no cobra por precio (a propósito). Falta: position_guardrail y las
  pujas vivas por diferencia.
  (b) BORDALAS_FF_SE_VE_SI_FALLA = (6) y (7). Sin interruptor ya informa:
  starter_refresh en el log, en autopilot_log (recortado) y en status.json
  (pronostico_de_ff, con aviso en el panel). Encendido: el aviso también en
  el fichero del tablero, página sin filas = error, nunca REFRESHED con 0
  jugadores, aviso a más de 24 h, estados 1/31/41/51 y TTL de 55 min salvo
  2 h antes de la ronda.
  (c) BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA (nueva, por la caída del 30/12).
  Paso nuevo del YAML «El panel si cae la vuelta» (if failure(),
  continue-on-error, 4 min; apagado no hace nada). Encendido, si la vuelta
  cae, sube a KV un status.json con el aviso a la vista (código y mensaje de
  Biwenger, vueltas seguidas, última vuelta buena). Libro
  data/telemetry/la_vuelta_caida.json. Sin interruptor: la línea «Biwenger
  no deja entrar: HTTP <código> «mensaje»» en el log, con los secretos
  tachados, también si falla GET /account.
  Revisión final de 3 (apagado, caída, motor y FF encendidos): OK, OK y
  ARREGLAR (1 media, la de la caja en rojo, arreglada); de 10 menores, 7
  arreglados, 1 documentado y 2 fuera. Después la verja del gestor encontró una prueba nueva que
  dependía del reloj (roja desde las 15:07 UTC del 30/12: habría parado
  cada vuelta al publicar); arreglada en 1558cd45 y probada con el reloj
  movido. Verjas en 1558cd45: normal 275/275, con RELOJ_FALSO del mar 05/01
  275/275, --humo 22/22 (antes, en 74a98774: --con los 3 y --con los 102
  275/275). Ensayo #52781784295 con los 3 encendidos: verja 275/275 en
  GitHub y luego el login, 403, como las vueltas del día; la línea nueva
  sale en el log: «Biwenger no deja entrar: HTTP 403 «Not allowed»».
  Fuera, para la V8: (3), (4), (5), (8), (9) y un paso del YAML para las
  caídas después de V10.
- ARREGLO DEL TABLERO DE FF (dom 27/12, wf_2103715a-438: diagnóstico,
  arreglo y escéptico, PUBLICAR). FutbolFantasy cambió el HTML de sus
  páginas de equipo el 22/12 entre las 13:12 y las 19:14 UTC: ya no hay
  filas tipo_lista ni data-nombre; los datos van en el a.camiseta del dibujo
  del campo. El lector sacaba 0 jugadores sin error, refresh_board usaba el
  tablero viejo en memoria (STALE_FALLBACK) sin escribirlo y el fichero
  seguía diciendo REFRESHED: desde el 22/12 el once, la orden y la ronda
  deciden con el pronóstico del 22/12 13:12, y Lago, Ure (y Boyé si llega)
  salen SIN_PRONOSTICO (no entran en el once mientras haya otro con dato en
  su puesto). Borrar la cache lo EMPEORA (escribe un tablero de 0). Arreglo
  eece087a (rama local arreglo-tablero-ff; también dentro de la V6 en
  origin/claude/ecstatic-turing-j6tgw6 = 119cb7e2, verja 272/272 en UTC):
  si no hay filas tipo_lista lee las camisetas (mismo dato, mismas claves;
  524 jugadores, 504 de 522 probabilidades iguales a las del 22/12; 157
  jerarquías cambian: revisión en bloque de FF). Sin interruptor (solo
  devuelve el pronóstico). Prueba test_las_camisetas_de_ff_v1 (5/5; con el
  código de main 2/5). PUBLICAR EN MAIN EL LUN 28/12 tras la mañana
  (después de saber lo de Boyé; no esta noche: los chollos de las 04:50
  pujarían ya con el dato nuevo y saldo - pujas en -4,37 M). Comprobar en
  la primera vuelta: futbolfantasy_board.json con updated_at nuevo,
  REFRESHED, errors vacío, team_pages 20, matched_roster 17-18, Lago
  (33474), Ure (41807) y Boyé (12494) en players; en el log «Con pronostico
  de titular» ~55/60; en las vueltas siguientes, HIT dentro de las 2 h. Si
  no se reescribe, FF sirve otra cosa al runner: volver a mirarlo. Sáb 02/01:
  la vuelta de las 13:07 puede ser la primera en leer una alineación
  CONFIRMADA con el HTML nuevo (nadie la ha visto): mirar la página del Rayo
  (Ciss e Isi) y el once que se escribe; si deja fuera a alguien por una
  confirmada mal leída, el dueño corrige a mano antes de las 13:45.
- Encargo de la V6 (26/12, hecho arriba). Llevaba:
  (1) el cierre con conservar en dos pasadas: primero los que no son
  conservados; un conservado solo si aún falta para llegar a 0, también
  el de la cartera alineado; no marcar para_el_0 a 40 h o más (las pujas
  especulativas las retira el propio cierre); (2) los menores de la
  revisión: el resumen de la sombra solo con freno PUJA y con el criterio
  escrito (0 dejadas; si la rama que baja la puja no sale, decirlo), la
  guardia del 9.900, el calendario de cada día en la prueba hacia atrás,
  apuntar la vuelta en sombra si cambia la segunda, una guardia del cruce
  puja + conservar + no_pisa, CONSERVAR en el LIMPIO de las guardias de la
  ronda, _no_se_vende(ahora), el paso 2 de conservar (retirar
  publicaciones lo hace el dueño a mano y es opcional); (3) los libros:
  Ruibal retirada, importe de Biwenger, Cabrera cerrada; (4) la revisión
  de 2 de BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE para encenderlo el mar 29/12.

Cola de encendidos (uno por ráfaga, en este orden; se tacha al hacerlo):
0. HECHO lun 07/12: BORDALAS_LA_VEDA_DEL_APLAZADO (revision de 2: encender).
1. HECHO mar 08/12 10:00 BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO (revision de 2).
2. HECHO mar 08/12 13:13: V1 en main (todo apagado).
3. HECHO mié 09/12 12:40 BORDALAS_EL_CERO_DE_FF (copa y Europa comprobadas:
   van con su propia numeración en FF). (la prueba hacia atrás no lo mide en
   puntos: solo mejora el orden de la liga; vigilar el once de la J16).
   ARREGLADO el 05/12 (va en la V1 final, d48b28ab): el 0,05 solo se
   aplica al 0 % de una página de LA MISMA jornada. Depende de
   BORDALAS_LA_JORNADA_DE_CADA_PAGINA (encendido en producción). Antes de
   encender: mirar cómo marca FF la jornada en una página de Copa (no se ha
   comprobado; si pone un número de LaLiga, no se enciende).
4. HECHO mar 15/12 BORDALAS_SIN_CARRIL encendido y BORDALAS_LA_ROTACION
   fuera (revisión de 2 y un verificador: GO; ensayo #49538946018; nada
   abierto: 0 parejas, 0 pujas RENDIJA vivas). Primera vuelta: mirar
   carril.blocked_by = SIN_CARRIL, no la falta de pujas (con -4,8 M el
   tope ya era 0).
4c. HECHO mar 29/12 ~14:25 (c869a142; ensayo #52519550296 sobre main con la V6:
   FUERA_DE_LA_VENTANA a 79 h, objetivo 1.000.000; verja 272/272 y paso 0 en
   el árbol final; primera vuelta encendida #52537581479 (15:07) verde, con
   la verja pasada y ronda.no_pisa_el_cierre activa, FUERA_DE_LA_VENTANA a
   79 h, objetivo 1.000.000, caja 1.672.449): mar 29/12, en el turno de publicar, DESPUÉS de publicar la V6 y de ver su
   primera vuelta verde: BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE (V4, arreglado
   en la V6). Antes de la ronda del mié 30/12, la primera que puja dentro de
   la ventana de la J18 (sáb 02/01 14:00). Revisión de 2 hecha el 26/12
   (ENCENDER TRAS ARREGLOS; arreglos en la V6); ensayo #51953014285 con él
   verde. EL COMMIT DE ENCENDIDO LLEVA: la línea del YAML; la prueba
   test_nace_apagado_no_va_en_el_yaml cambiada a test_encendido_va_en_el_yaml
   (assert ENV in yaml; si no, la verja para la vuelta); y el paso 0 rehecho
   en el árbol de ese día (el de config/paso_0.json es del 23/12, antes de la
   V5). Primera vuelta: ronda.no_pisa_el_cierre con motivo y objetivo
   1.000.000. No cubre las pujas del mar 29/12 (se resuelven a 79 h; la
   revisión midió hasta ~6,6 M sin freno): FRENO A MANO ese día con la orden
   (no_pujar de lo que puje o pueda pujar la ronda; recordatorio
   trig_012tfjJmkUeLy3CwTNKeSWqA, mar 29/12 08:41) y quitarlo el mié 30/12.
   La ventana a 88 h es pieza de la V7.
4b. APLAZADO mié 30/12 ~10:50: no se enciende. Las vueltas están rojas desde
   la 01:07 porque Pepe no puede iniciar sesión en Biwenger (403), y la
   condición es «vueltas en verde desde la publicación del martes». Lo
   encendido el martes (NO_PISA) no lo causa: falla el login, antes de la
   ronda, y no se apaga. Con el login arreglado, y solo si queda tiempo antes
   de la J18 (nunca jue/vie salvo orden del dueño), pasa a después de la J18.
   BORDALAS_EL_CALENDARIO_EN_EL_ONCE (top-3, V4),
   antes de la J18 (sáb 02/01 14:00). Antes: la V4 en main, ensayo con
   él, tabla de LaLiga de menos de 7 días, y el once de la J18 mirado con
   Abde ya defensa. Primera vuelta: lineup.players[].fixture_multiplier.
4d. HECHO sáb 26/12 (commit 2d9accbb; ensayo #51942901546 verde; paso 0 con
   97; primera vuelta #51945375303 verde, 268/268, sombra = true, Write used
   NO; hoy sin candidatos, así que aún no hay filas «segunda»):
   BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_EN_SOMBRA
   (solo apunta). Primera vuelta: la_puja_segun_la_segunda.sombra = true y
   «segunda» en las filas del libro de la ronda. Se mide el sáb 02/01 y el
   mar 05/01 con scripts/la_prueba_de_la_segunda_puja.py --sombra (V6).
   BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA (la de verdad) solo tras esa semana,
   con 0 ganadas dejadas y otra revisión de 2.
4e. BORDALAS_CONSERVAR_SE_RESPETA: tras la V6 (cierre en dos pasadas) y
   ANTES de sacar a nadie de «proteger» (después de la J18). Antes:
   revisión de 2 y ensayo con la orden sin los de conservar en proteger.
4g. V7 (publicarla apagada el mar 05/01; después, uno por ráfaga, cada uno
   con revisión de 2 y ensayo): primero BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA
   (solo toca el panel; si el 403 sigue, es lo primero), luego
   BORDALAS_FF_SE_VE_SI_FALLA, y BORDALAS_EL_MOTOR_VIEJO_MIRA_EL_PLAZO antes
   de sacar a nadie de proteger (junto a 4e). Antes de publicar: una verja
   con RELOJ_FALSO del día.
4f. RESUELTO sáb 26/12: la liga tiene lineupMultiPos=false (evento
   leagueSettings del 11/08, sin cambios después): no se puede alinear a nadie
   en su posición alternativa. No hay pieza; Lago sigue siendo el recambio.
   Lo de antes: MULTIPOSICIÓN (visto el 25/12 en el lab): el catálogo de Biwenger trae
   `altPositions` en 163 jugadores; de los nuestros, Ciss (MED, alt DEF), Isi
   (DEL, alt MED) y Abde (DEF, alt MED y DEL). El 24/12 20:26 llegó un evento
   playerMovements con posiciones dobles. Pepe solo usa la posición principal
   (Position Policy V1, lineup_engine) y en octubre la liga no tenía
   multiposición. En la V6 (sáb 26/12): comprobar con la API autenticada si
   nuestra liga deja alinear a un jugador en su posición alternativa. Si deja,
   Ciss cubre defensa y el recambio de defensa (Lago) deja de hacer falta:
   pieza apagada que use altPositions en el once, con revisión de 2.
5. HECHO mié 16/12 11:00 BORDALAS_EL_CIERRE_DEJA_EL_COLCHON (remedio de caja
   de la J17; ensayo #49767804414 verde). La caja ya estaba en +1,51 M
   (Cabrera vendido): sin plan B de viajes ni aviso de emergencia.
5c. HECHO mar 22/12 11:23 (207868e3) BORDALAS_SIN_COMPRA_V10, primera
   ráfaga del día (sale del 9). Ensayo #51026736855: sin «proteger» la
   liquidez del motor viejo (LIST_FOR_LIQUIDITY) habría publicado a Soria
   por 6,59 M: la liquidez y el cierre no miran «conservar». Orden (plan y
   escéptico wf_7be4e6bc-8b4): sale Marc Santos de «proteger»; Ciss, Guido e
   Isi entran en «proteger»; todos los de «conservar» siguen en «proteger»
   hasta el final de la J18. Para la J18: si el cierre da FALTA (candidatos:
   Castrín, Kochorashvili, Marc Santos), aviso al dueño como muy tarde en la
   mañana del jue 31/12 (nombre, precio, hora; 6 h) y, en el mismo commit,
   fuera de «proteger» y a vender_si_ficha. Pujas vivas que dejen saldo -
   pujas < 1 M el jue 31/12 o el vie 01/01: a «no_pujar». La puja por
   Rüdiger (19/12, 3.000.053) fue de la ronda, no de V10. Texto de antes: V10.6 intenta publicar a Roberto (CUT_LOSS, 7,48 M) en cada
   vuelta y solo lo frena «proteger»: la guarda de publicar no mira
   «conservar». Ensayo en una rama con la orden SIN los 12: que no salga
   LIST_FOR_SALE de 35678. Primera vuelta: sin «Verificando EXIT_LISTING»,
   write_used NO, bloque sin_compra_v10 presente. Solo DESPUÉS salen los
   12 de «proteger» (ver abajo).
5b. BORDALAS_LA_FOTO_CON_LA_JORNADA (V3, con el arreglo del sáb): cede su
   hueco del mié 16/12 y entra en el primer hueco libre del parón; la
   medida de EL_CERO_DE_FF pasa a J18-J20. A la mañana siguiente: páginas
   de los 20 equipos y de toda la plantilla, y ff igual.
6. HECHO mié 23/12 11:44 (19c00ec5) BORDALAS_LA_CAJA_DE_LA_VUELTA +
   BORDALAS_LA_VUELTA_CON_TURNO (sombra, en pareja; revisión de 2
   wf_c422e4db-d78; ensayo #51302770936; primera vuelta 12:07 verde,
   write_used NO). Mirar en la de las 13:07 la primera línea de
   libro_de_la_caja.jsonl.
7. mié 23/12 BORDALAS_EL_ADELANTO_JP (sombra), tras la corrida a mano.
8. sáb 26/12 BORDALAS_LAS_ALARMAS (después del adelanto: sin él avisan en
   cada vuelta de que no pudieron mirar JP), si la repetición hacia atrás
   con J16-J17 da 0 peticiones de tocar el once con la ronda en juego.
9. Después: BORDALAS_EL_ONCE_SE_APUNTA_DESPUES,
   BORDALAS_LA_VERJA_MANDA (con LA_VERJA_EN_CI).
10. BORDALAS_LA_CAJA_VE_LA_ORDEN cuando la repetición de cada vuelta con un
   «fichar» vivo (22/10-15/12, con Pepelu) cumpla: 0 rondas en rojo de
   más, al menos 1 venta evitada de un conservar o suplente, y ninguna
   puja de la ronda que deje el colchón en negativo.
11. BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA cuando gane a lo viejo en puntos por
   M hacia atrás (se mide cada martes) y el dueño decida lo del repositorio
   público (su libro, plan_sombra, se sube a git).
12. BORDALAS_EL_LIBRO_DE_PUJAS_LIMPIO (V3.1, solo mira) en el primer hueco
   libre de mar/mié sin ronda, si `scripts/el_libro_de_pujas_limpio.py` da
   CUMPLE en las 4 comprobaciones (hoy sí).
13. APAGAR BORDALAS_LA_VEDA_DEL_APLAZADO (sin prisa, antes de febrero).
13b. BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD (V4) solo si la medida con
   J17-J18 sigue en +1 o más y ninguna ronda pierde más de 3; antes,
   revisión de 2.
14. BORDALAS_LA_FASE_DE_LA_J23 (V3.1) antes de que acabe la J22
   (provisional 31/01/2027), si la API sigue dando la J23 partida (4920 ->
   5203 aplazada -> 4922) y la repetición hora a hora da 0 diferencias en
   lo ya jugado.
HECHO mar 15/12 21:20 (aviso al dueño a las 15:00, sin respuesta en 6 h):
Cabrera a la venta al Computer por la orden (viaje, suelo 4.655.000). Sale
de «proteger» y sigue en «conservar» (así ningún otro vendedor sin suelo
puede aceptar su oferta). FF le da un 40 % para la J17 y el analista de JP
dice vender; con él vendido la caja de la J17 llega sin vender a Guido ni
a Isi (revisión de 2 y un verificador). Se mira: mar 22:07 (a la venta),
mié 07:15 (oferta aceptada), mié 08:07 (once 11/11); plan B mié 21:00.
Tras la venta: candidatos [] y tope_por_viaje 3.500.000.
HECHO mar 15/12: alargar la caducidad de la orden ANTES del sáb 19/12 14:00, con las 14
protecciones dentro (la J17 acaba el lun ~23:00 y la orden caduca a las
23:59: si caduca, nadie queda protegido, ni Yamal, y V10 publica a
Roberto). Los 12 de la J17 salen de «proteger» solo después de
SIN_COMPRA_V10 (5c), y los de «conservar» con aviso al dueño 6 h antes:
el cierre no mira «conservar» y su ventana de la J18 abre ~mié 30/12 22:00.
No se enciende: BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA (empeora 5 pts en
J10-J14).

## Pendiente del dueño

- El repositorio es PÚBLICO: ¿privado (puede costar minutos de Actions) o
  la orden y los objetivos fuera del repo?
- Encuestas de la liga: si alguien propone devolver puntos (la J8 de
  Luismi), el voto es suyo. Pollo17 es el administrador y votó a favor el
  18/09; puede ajustar puntos a mano.
