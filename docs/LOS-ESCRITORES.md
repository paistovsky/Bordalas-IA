# Los escritores: todo lo que escribe en Biwenger

Hito 4 del plan («menos escritores»), sáb 05/12/2026. Datos de la foto de
la vuelta del 04/12 a las 22:10 (Madrid) y del código de esta rama.

Este documento sirve para dos cosas:

- saber quién puede tocar Biwenger, desde qué paso y con qué interruptor;
- saber qué se pierde al apagar cada escritor y qué hacer con lo que deja
  abierto.

Los números de línea son de esta rama y se mueven con cada cambio. La
prueba `test_menos_escritores_v1` comprueba que cada fichero que escribe
siga nombrado aquí. Las líneas no las comprueba.

## Resumen

- **Todo pasa por un solo cliente**: `src/biwenger/write_client.py`. Tiene
  ocho escrituras: `place_bid`, `cancel_bid`, `counter_offer`,
  `accept_offer`, `reject_offer`, `list_player_for_sale`, `save_lineup` y
  `redeem_daily_streak`. No hay ninguna petición POST, PUT o DELETE fuera
  de él, salvo el login. Con `BORDALAS_ENSAYO=1`, que solo pone el
  workflow `bordalas-ensayo.yml`, el cliente apunta las escrituras y no
  envía ninguna.
- **No existe «retirar una publicación»**: el cliente no tiene ese método.
  Una publicación solo desaparece si se vende, si la quita el dueño a mano
  en la app o si caduca y nadie la renueva.
- **Hoy hay 18 escritores encendidos en producción**, más la cesta del
  reset, que está apagada. El hito 4 apaga 5, contando la rotación, que
  apaga la sesión principal: quedarían 13. Los «~8» del plan cuentan
  también las fusiones del parón, que no son de esta pieza.
- **`RENDIJA_APAGADA` NO para el carril.** Medido el 05/12: `permiso` sigue
  devolviendo `puede: True` y solo añade «(APAGADO por RENDIJA_APAGADA.)»
  al motivo. El carril puja igual. Para pararlo de verdad está
  `BORDALAS_SIN_CARRIL`, que es nuevo.

## Interruptores del hito 4

Los dos nuevos nacen apagados y no están en el YAML. Los enciende la
sesión principal con su protocolo: bitácora, ensayo, paso 0, YAML más
`config/paso_0.json`, verja y primera vuelta verde.

| Interruptor | Dónde se lee | Puesto | Quitado |
|---|---|---|---|
| `BORDALAS_SIN_CARRIL` (nuevo) | `la_rendija.sin_carril()`, mirado dentro de `v10._correr_el_carril` (v10:1077) | El carril no corre. No puja (RENDIJA) ni escribe en sus libros. El estado de la vuelta trae `carril.apagado: true`, `blocked_by: SIN_CARRIL` y `ran_at`. El panel lo pinta como APAGADA (`dashboard_state`, `en_vivo`). | Igual que hoy. |
| `BORDALAS_SIN_COMPRA_V10` (nuevo) | `v10._sin_compra_v10()` (v10:998) | El BUY V10 se calcula en sombra (`execute_live=False`, sin la palabra de paso), sin pujar. El libro de posiciones se sigue reconciliando. EXIT_LISTING (V10.6) no publica a nadie. CANCEL_COUNTER y RAISE_COUNTER siguen. El estado trae el bloque `sin_compra_v10` con lo que no se hizo. | Igual que hoy: la misma llamada y el mismo estado, sin el bloque nuevo. |
| `ESCAPARATE_APAGADO` (ya existía) | `v10._escaparate_en_vivo()` (v10:953-963) | Ver la sección siguiente. | Igual que hoy. |
| `BORDALAS_LA_ROTACION` | yml:295 (hoy `"1"`) | Lo apaga la sesión principal (`"0"` o quitando la línea). Esta pieza no lo toca. | |

Cómo se prueban:

```
python scripts/run_validation_gate.py --con BORDALAS_SIN_CARRIL BORDALAS_SIN_COMPRA_V10
```

Desde la V8.2 (31/12), repetir `--con` suma: `--con A --con B` enciende
los dos, como `--con A B` (antes solo valía el último y la verja decía «Se
puede subir» igual). La verja dice al empezar y al dar el veredicto qué
interruptores añadidos ha encendido («Interruptores anadidos encendidos
(N): …»), con el veredicto en verde y, desde la V8.3, también en rojo,
justo antes de «FALLAN …». Lo fija `test_la_verja_corre_como_ci_v1`
(`--con A --solo x --con B`). Sin `--con`, la salida es la de siempre.

En el ensayo, el input `interruptores` del workflow
`bordalas-ensayo.yml` lleva los mismos nombres. `ESCAPARATE_APAGADO` no
empieza por `BORDALAS_`, así que tiene tres huecos:

- el inventario de interruptores no lo ve;
- `--con` no lo puede poner (la verja lo dice: «No se encienden (no empiezan
  por BORDALAS_)»);
- el paso 0 no lo apunta.

Si se enciende, se prueba a mano.

### Qué hace `ESCAPARATE_APAGADO`

Se comprobó el 05/12 en el código.

- **Lectura.** Se lee al llamarse, no al importarse: `os.getenv` con
  valor por defecto `"0"`. Cuentan como puesto `1`, `true`, `si` y `yes`.
  `_escaparate_en_vivo()` es `ESCAPARATE_EN_VIVO (True) and not apagado`,
  y si algo falla devuelve `False`, o sea, no publica.
- **Dónde actúa.** En un solo sitio: `publicar(plan["publicar"],
  en_vivo=_escaparate_en_vivo())` (v10:1347).
- **Lo que no apaga.**
  - El escaparate sigue corriendo entero: zona de silencio, libro de
    viajes y `que_publicar`.
  - Si hay algo que publicar, `publicar(en_vivo=False)` sigue haciendo
    esto:
    - crea el cliente de escritura (login y dos lecturas);
    - **marca el VIAJE en `libro_de_viajes.jsonl`** (`abrir`);
    - llama a `list_player_for_sale(execute=False)`, que no envía nada;
    - apunta la fila en `libro_de_escaparate.jsonl` con `live: false` y el
      motivo «preparados y NO enviados».
- **Hoy da igual puesto o quitado.** El único viaje «abierto» del libro es
  Trent, que no está en la plantilla, y `que_publicar` lo salta en cada
  vuelta («Trent no esta en la plantilla»).
  - La última publicación de verdad fue el 13/09: Trent, publicado 16
    veces hasta el arreglo del 19/09.
  - Con el carril apagado no entran viajes nuevos: el libro de pujas solo
    abre viaje cuando gana una puja RENDIJA (`bid_outcome_ledger.py:997`).
  - Por eso basta `BORDALAS_SIN_CARRIL` para dejar al escaparate sin
    trabajo. `ESCAPARATE_APAGADO=1` es el cinturón.

## Conservar se respeta (V5, 23/12/2026; nace apagado)

`BORDALAS_CONSERVAR_SE_RESPETA` (`src/analysis/conservar_se_respeta.py`)
hace que `conservar` de la orden frene de verdad. No está en el YAML.

| Escritor | Con el interruptor puesto |
|---|---|
| Motor viejo, LIST_FOR_LIQUIDITY | No publica a nadie de `conservar` (ni de `proteger`): `los_que_se_pueden_publicar`. La cobranza del plan salta la oferta de un conservado antes de elegir. |
| `accept_offer` (todos) | No acepta ninguna oferta que pida a un conservado, tampoco la del Computer, salvo con permiso. Las dos guardas (la orden en el escritor y esta) leen la oferta de un solo GET de `/market`. |
| La orden (`vender_si_ficha`, viajes) | Permiso LA_ORDEN: `ejecutar(..., de_la_orden=True)` desde `correr`. |
| El cierre de la jornada | Permiso EL_CIERRE: la venta lleva `cierre: True` y `para_el_0: True`. A un conservado lo vende solo para llegar a 0, nunca para el colchón de 1 M; la regla de la cartera no lo saca del once. En dos pasadas (V6): primero lo de siempre sin los conservados; solo si aún falta para 0, el mínimo de conservados (los del banquillo y, si no bastan, el de la cartera que está en el once del cierre o en el escrito; a menos de 20 h, el relevo conservado), y lo de la primera pasada que sobra no se vende. A 40 h o más del primer partido, a ningún conservado (ni `para_el_0`), pero la primera pasada ya cuenta con los que se venderían a menos de 40 h (no vende antes lo que entonces sobraría) y el de la cartera se publica. Lo que cubriría a menos de 20 h el relevo que no es conservado no lo cubre un conservado. Nunca a un titular del once escrito que pueda jugar y no sea de la cartera. El que sale de un cambio vivo de la mejora, si es conservado, sale de `no_vender`. |
| La ronda y los chollos | No aceptan ni publican a un conservado de su libro; el resto, igual. El colchón de la cartera de la ronda ya no lo cuenta como líquido; su freno de compra no cambia. |
| La mejora del once y la rotación | Un conservado no es el que sale. |
| Parte vende, aceptaciones del motor viejo, Competitive V2, V10.7 | Ya miraban `conservar`; no cambian. |
| Renovación (motor viejo y ventana) | No cambia, y renueva cualquier publicación nuestra fuera de `proteger`: también la de un conservado que la ronda o la liquidez pusieron antes de encender (el 23/12, Ciss), cuya oferta solo pueden cobrar el cierre o la orden. Retirarlas lo hace el dueño a mano y es opcional (paso 2 de AL ENCENDERLO; la lista, en el apartado 4 de la medida). |
| V10.6 EXIT_LISTING, escaparate | No cambian: EXIT_LISTING está apagado por `BORDALAS_SIN_COMPRA_V10`; el escaparate solo publica viajes. Su oferta, encendido, solo la aceptan la orden y el cierre. |

La medida: `python scripts/conservar_se_respeta.py` (fecha a fecha, con la
orden vigente cada día; también las ventas de los conservados de entonces y
los conservados en venta ahora).

## Un solo login (V8, 31/12/2026; nace apagado)

`BORDALAS_UN_SOLO_LOGIN` (`src/biwenger/un_solo_login.py`) no cambia qué
escribe nadie: cambia cómo entra el cliente de escritura. No está en el YAML.
El 30/12 Biwenger cerró la puerta a Pepe 21 horas (403 «Not allowed» al
login).

| Qué | Apagado (hoy) | Con el interruptor puesto |
|---|---|---|
| `BiwengerWriteClient()` (todos los escritores de este mapa que corren en un mismo proceso) | Cada uno crea su `BiwengerClient`: un login y dos GET /account. En los registros del 26 al 29/12, el proceso de V10 entró 23, 27, 25 y 26 veces en 23, 23, 21 y 23 vueltas (la de la ronda de la mañana, 3 logins y 5 GET /account). | Usa `cliente_del_ciclo()`, el de los colectores: un login por proceso. La versión (X-Version) sale de la cuenta que ya leyó `select_league`. Los pasos sueltos que corren en su propio proceso (el panel, la mejora, el cierre, el parte, la rotación) siguen entrando una vez cada uno, si entran. |
| Biwenger contesta 403 o 429 | El 403 sube y el siguiente escritor vuelve a entrar; el 429 se reintenta cuatro veces (15 s) en cada petición. | Un 403 frena a la primera. Un 429 no (V8.1): una espera corta (la de `Retry-After`, como mucho 5 s; sin ella, 1 s) y la misma petición una vez más, también un POST; solo si vuelve el 429, frena. La espera y los 429 se apuntan en el recuento de peticiones (`rate_limited`, `waited_seconds`). Sin `Retry-After`, un 429 que dura más de 1 s (con él, hasta 5 s) frena aquí; la base aguanta 15 s (cuatro reintentos). Freno: una línea «Biwenger frena: HTTP …» (sin credenciales) y nada más sale a Biwenger en ese proceso; cada escritura de después falla en el acto (`BiwengerFrena`). El freno es del proceso: los pasos sueltos de después empiezan sin él. Con el freno de un 429 la vuelta de V10 se retira con 0, como cuando el 429 no cede: el job sigue en verde y los pasos de después entran cada uno. En el panel (`build_dashboard_state`) solo se aparta el freno del 429 (V8.2): si `BiwengerFrenaPorElLimite` le cae al tablón, el panel sigue con el tablón ya guardado (`board_events.json`) y la liga y el id propio de la foto, sin red y sin escribir libros con datos rotos (si ni la foto trae el id propio, la jornada no se anota en esa vuelta; `rival_intelligence.json` no se reescribe: se usa el de la última vuelta buena; sin una buena guardada, el status de esa vuelta lleva la montada en memoria, que puede tener 0 managers, y desde la V8.3 su bloque `rival_intelligence` va marcado con `del_freno: true` y `nota_del_freno`, para que nadie lea esos managers como un dato), y la nota «Biwenger frena: …» va en el status (`meta.biwenger_frena`) y en el log de Actions; el panel web no la pinta. El freno del 403 no se aparta, y cualquier 403 para el panel (V8.3; lo exacto, comprobado con `build_dashboard.main` entero): un 403 al entrar (login, GET /account), en el tablón o en lo que va con él (GET /league de los managers, los perfiles GET /user/{id}, las finanzas) tumba el panel ahí mismo, sin escribir el status (el de un perfil, también el propio: su `try` lo aguanta, pero la primera lectura sin `try`, las finanzas, se encuentra el freno); solo un 403 dentro de la lectura del saldo fresco (GET /market, o el login de nuevo tras un 401 ahí) deja escribir el status con la nota (`meta.biwenger_frena`), y después `build_dashboard` sale con 1 (antes de la V8.3 ese paso quedaba en verde); un 429 dos veces sale 0. Con el panel en rojo («Build Sala de Operaciones telemetry»), GitHub se salta los pasos de después que no llevan `if: always()` («Guardar los libros», que sí sube a git los libros de esa vuelta, «Prune persisted state» y «Upload diagnostic log» sí corren): la mejora, el cierre, el parte y la rotación (para que nadie vuelva a entrar tras un «no»), y también «El informe de la mañana» y «Update Cloudflare dashboard» (solo tiene `continue-on-error`, no `if: always()`): el panel no se sube a Cloudflare y el dueño ve la última vuelta buena sin aviso. «El panel si cae la vuelta» no corre (va antes del panel); con el job en rojo, la caché del estado de esa vuelta no se guarda (y V10 pudo haber pujado o vendido en ella); y la nota solo queda en el log de Actions y, si el status se llegó a escribir, en el artefacto de diagnóstico. Antes de encenderlo hay que decidir si el panel debe subirse a Cloudflare con la nota aunque el paso caiga (cambio en el YAML, aparte). Si les cae a la mejora, el cierre, el parte o la rotación, fallan con su `\|\| true`, como ya pasaba con un 429 que no cedía. Con un 403 que llega a `main()` (porque un `try` aguantó el 403 y la siguiente llamada se encontró el freno), la vuelta de V10 sale 1 a propósito, sin traceback y con el recuento publicado, como un 403 al login con o sin el interruptor: corre «El panel si cae la vuelta» y GitHub se salta los pasos de después. |
| La orden del gestor sustituye una puja viva (`ejecutar`, camino 'sustituye': puja nueva, Biwenger la rechaza, se cancela la vieja y se vuelve a pujar) | Un 429 pasajero en la reposición se aguanta (la base espera y reintenta) y la puja entra. | Igual con un 429 pasajero (la espera y el reintento). Si el freno ya está puesto cuando tocaría cancelar la vieja, no se cancela: sigue viva y la hecha lleva `la_vieja_sigue` con el motivo. En la reposición, si la nueva no entra (V8.2): con la vieja ya cancelada (o ya no estaba: el DELETE dio 404, V8.3) y el freno puesto (un 403, que no lanza, o un 429 dos veces), la hecha lleva `sin_puja`: el jugador queda sin puja hasta la vuelta siguiente; con el 404 y sin freno, ninguna nota, como en la base; si cancelar la vieja no tuvo éxito por otra cosa (un 403, un 409, un 429 que no cede), lleva `la_vieja_sigue` con el motivo y nunca `sin_puja`. |
| Un 401 a mitad de vuelta | Sube como error. | Un login más (uno por proceso); la lectura se repite una vez, la escritura no. |
| Ensayo y modo seguro | Deciden en cada escritura. | Igual: no dependen del login. |
| Vista previa de las cabeceras de cada escritura | Sin User-Agent. | Con el User-Agent que se manda («Pepe/1.0»). |

Al final de la vuelta de V10 dice «Logins en esta vuelta: N». La prueba es
`test_un_solo_login_v1` (apagado, la huella de su batería es la de la base
de la V8). También fija, con el escritor de verdad y el Biwenger de mentira,
la orden que sustituye una puja (429 pasajero, 429 que no cede, freno ya
puesto, 403 en la reposición, rechazo sin freno, cancelación que falla y
DELETE con 404), la orden a managers con su interruptor (429 en la oferta:
el libro no la apunta; 403 al retirarla: el libro la conserva), el freno
puesto durante la espera del 429 (no se repite la petición), el tablón del
freno (con la caché de managers caducada, sin managers) y el panel entero:
con el freno puesto a mano, con el 429 dos veces en el tablón (termina; el
marcador sigue con nuestro id y la inteligencia de rivales con sus
managers; sin inteligencia buena guardada, no la guarda y la marca en el
status, y el paso sale 0), con un 403 en el tablón (se cae) y con un 403 en
el saldo fresco (el paso escribe el status con la nota y sale 1).

Con `LA_ALARMA_DE_LA_RACHA` también encendida (V8.1): con `UN_SOLO_LOGIN`,
un 403 tras entrar no se ve como entrada. Biwenger corta la vuelta después de un login bueno,
V10 sale con 1 sin escribir su estado y el panel de cada vuelta no se monta,
así que la alarma no ve ese login ni un cobro de la racha hecho antes del
403: en el panel caído puede adelantar el día o decir que el cobro no se ha
hecho cuando sí se hizo. Se deja anotado y no se arregla: de una vuelta en
rojo solo queda lo que commitea «Guardar los libros» (la caché del estado,
con `data/trading`, solo se guarda si el job acaba en verde, y
`data/telemetry` no está en ella), y apuntar el login sería un libro nuevo en
git escrito desde el login de cada proceso que tampoco vería el cobro.

## El mapa: escritores en producción

La producción es `.github/workflows/bordalas-live.yml`: una vuelta cada
hora más los disparos de las 04:45, 04:50 y 07:15. «Encendido hoy» se
refiere al `env` de ese YAML a 05/12.

### Paso «Run Bordalas V10 PRODUCTION» (yml:727, `python -m src.v10_full_autonomous_live`)

Los escritores van en el orden de la vuelta.

| # | Escritor | Escribe (fichero:línea) | Interruptor | ¿Encendido hoy? |
|---|---|---|---|---|
| 1 | **Motor viejo**: `run_cycle` (v10:1584) → `execute_autopilot_decision` (autopilot.py:4134). Una escritura por vuelta. | `list_player_for_sale` LIST_FOR_LIQUIDITY (autopilot_executor.py:765); `accept_offer` ACCEPT_RECOVERY_OFFER (:926) y ACCEPT_CLUSTER_BEFORE_EXPIRY (:1260); `reject_offer` REROLL_COMPUTER_OFFER (:1515); `list_player_for_sale` RENEW_MARKET_LISTING (:1824); `place_bid` BUY_SPECULATION (:2754); `save_lineup` SAVE_LINEUP (:3079) | Ninguno lo apaga entero (solo el ensayo). Tiene frenos: `EL_MOTOR_VIEJO_SOLO_SI_SUBE` (yml:305), `UN_SOLO_COLCHON` (yml:283), `EL_PROTEGIDO_NO_GASTA_LA_VUELTA` (yml:617), `EL_ONCE_NO_SE_TOCA_EN_JUEGO` (yml:627), `EL_ONCE_QUE_SE_PUEDE_ESCRIBIR` (yml:456) y `LA_ORDEN_EN_EL_ESCRITOR` (yml:609). Nuevo el 30/12 (V7, apagado, fuera del YAML): `EL_MOTOR_VIEJO_MIRA_EL_PLAZO` (la guarda de posicion de ACCEPT_RECOVERY_OFFER sin sancionados ni lesionados, y ese cobro solo con falta de caja o a 64 h o menos del primer partido; las otras guardas de posicion, `position_guardrail` de LIST_FOR_LIQUIDITY y de ACCEPT_CLUSTER_BEFORE_EXPIRY, siguen contandolos: pendiente de la V7). | Sí. Escrituras en el log del artefacto, contando una fila PRE_ACTION por vuelta (1.574 vueltas del 27/09 al 04/12): 329 RENEW, 67 LIST_FOR_LIQUIDITY, 40 REROLL, 27 SAVE_LINEUP, 4 ACCEPT_RECOVERY y 2 BUY_SPECULATION. |
| 2 | **Competitive V2** (ofertas de managers): autopilot.py:4231 | `counter_offer` (competitive_live_executor.py:703); `accept_offer` (:815) | Freno: `LA_ORDEN_EN_LOS_MANAGERS` (yml:581) | Sí |
| 3 | **La cesta del reset**: `_pujar_en_el_reset` (v10:1621) | `place_bid` (v10:562) | `BORDALAS_SIN_SUBASTA` (yml:568) la **apaga** | **No** (apagada desde el 31/10) |
| 4 | **La renovación de la ventana**: `_renovar_en_la_ventana` (v10:1642) | `list_player_for_sale` (renovar_executor.py:258) | `RENOVACION_EN_VIVO = True` (v10:927). Es una constante, **no hay interruptor de entorno**: se apaga con un commit. | Sí |
| 5 | **La racha**: v10:1654 | `redeem_daily_streak` (la_racha.py:94) | `BORDALAS_COBRA_LA_RACHA` (yml:174). Nuevo el 31/12 (V8, apagado, fuera del YAML): `LA_ALARMA_DE_LA_RACHA` (no escribe en Biwenger: solo avisa en el panel si Pepe lleva 18 h sin entrar o si el cobro que tocaba no consta; con `UN_SOLO_LOGIN`, un 403 tras entrar no se ve como entrada, ver «Un solo login»). | Sí |
| 6 | **BUY V10**: `build_controlled_run` (v10:1698) | `place_bid` (live_bid_executor.py:359; la de :306 es la vista previa, `execute=False`) | `BORDALAS_SIN_COMPRA_V10` (nuevo) | Sí. Con el interruptor puesto: en sombra. |
| 7 | **V10.7 CANCEL_COUNTER** (guardia): v10:1751 | `cancel_bid` (v10:1754) | Ninguno, **a propósito** | Sí, y sigue |
| 8 | **V10.7 RAISE_COUNTER**: v10:1770 | `counter_offer` (v10:1776) | Ninguno | Sí, y sigue |
| 9 | **V10.6 EXIT_LISTING**: v10:1806 | `list_player_for_sale` vía `execute_sale_listing` (v10:1810 → live_sale_executor.py:130/171) | `BORDALAS_SIN_COMPRA_V10` (nuevo) | Sí |
| 10 | **El carril de la rendija**: `_correr_el_carril` (v10:1839) | `place_bid` (carril_executor.py:745) | `BORDALAS_SIN_CARRIL` (nuevo). Freno: `REVENTA_SOLO_SI_JUEGA_EN_EL_CARRIL` (yml:149). `RENDIJA_APAGADA` no lo para. | Sí. `libro_del_carril.jsonl`: 61 envíos, 28 por Boyomo y 17 por Tárrega; el último, el 04/12 a las 23:11. |
| 11 | **El escaparate**: `_llenar_el_escaparate` (v10:1852) | `list_player_for_sale` (escaparate_executor.py:492) | `ESCAPARATE_APAGADO` | Sí, pero sin nada que publicar desde septiembre |
| 12 | **La revisión de las pujas vivas**: v10:1871 | `cancel_bid` (la_revision_de_pujas.py:174) | `BORDALAS_REVISA_LAS_PUJAS_VIVAS` (yml:383) | Sí |
| 13 | **La orden del gestor**: v10:1889 → `ejecutar` (la_orden_del_gestor.py:1105) | `ejecutar` (la_orden_del_gestor.py:889): `place_bid` :904 y :918, `cancel_bid` :912, :917 y :923, `accept_offer` :925, `list_player_for_sale` :927 | `BORDALAS_LA_ORDEN_DEL_GESTOR` (yml:187). Nuevo el 31/12 (V8, apagado, fuera del YAML): `LA_ORDEN_OFERTA_A_MANAGERS` (la linea de `fichar` con `vendedor` hace la oferta a ese manager con `place_bid(..., seller_user_id=vendedor)`, solo si la paga la caja propia con todas las vivas, lo pujado al Computer en la vuelta y 1 M de colchon, y la retira con `cancel_bid` a 64 h o menos de la jornada, al pasar su `hasta`, si el manager deja de venderlo, si la caja ya no la paga, si se borra su linea, si la orden caduca o no se lee, o si se apaga la orden; subir es retirar y poner en la vuelta siguiente; `sin_rescate`: no a un manager en rojo o sin caja conocida; libro `data/trading/las_ofertas_a_managers.json`, solo encendido, para no repetir una rechazada. Marcha atras: antes de quitarlo, borrar las lineas con vendedor (o pasarlas a `no_pujar`) y dejar pasar una vuelta) | Sí. Caduca el 21/12 a las 23:59. |
| 14 | **Los chollos**: v10:1914 | `ejecutar` (los_chollos.py:283) | `BORDALAS_LOS_CHOLLOS` (yml:196) | Sí |
| 15 | **La ronda de la mañana / la cartera**: v10:1935 | `ejecutar` (la_ronda_de_la_manana.py:1284) | `BORDALAS_LA_RONDA_DE_LA_MANANA` (yml:209), `BORDALAS_LA_CARTERA` (yml:244). Con `BORDALAS_LA_CAJA_VE_LA_ORDEN` (nace apagado) su colchón cuenta también las pujas que la orden puso o retiró en la misma vuelta. Con `BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE` (nace apagado) la puja que se resolvería a 64 h o menos de la próxima ronda o fase solo se pone si saldo - pujas vivas - lo pujado - la puja deja la caja en el objetivo del cierre. | Sí |

### Pasos sueltos (después de V10, cada uno en su proceso y con su foto)

| # | Paso del YAML | Escribe (fichero:línea) | Interruptor | ¿Encendido hoy? |
|---|---|---|---|---|
| 16 | «La mejora del once» (yml:751) | `ejecutar` (la_mejora_del_once.py:2702) | `BORDALAS_LA_MEJORA_DEL_ONCE` (yml:328) | Sí |
| 17 | «El cierre de la jornada» (yml:761) | `ejecutar` (el_cierre_de_la_jornada.py:1549) | `BORDALAS_EL_CIERRE_DE_LA_JORNADA` (yml:355) | Sí |
| 18 | «El parte vende» (yml:773) | `ejecutar` (el_parte_vende.py:1255) | `BORDALAS_EL_PARTE_VENDE` (yml:374) | Sí |
| 19 | «La rotacion» (yml:783) | `ejecutar` (la_rotacion.py:1474) y `save_lineup` (la_rotacion.py:1450), el tercer escritor del once | `BORDALAS_LA_ROTACION` (yml:295) | Sí |
| — | «El informe de la manana» (yml:797) | Nada: solo observa | `BORDALAS_EL_INFORME_DE_LA_MANANA` | Sí, sin escribir |

### Código que escribe y no corre en producción

Solo se corren a mano. Alguien con las credenciales puede lanzarlos, así
que también son escritores:

- `src/bordalas.py:872` (`execute_lineup`, `save_lineup`);
- `src/live_lineup.py:313` (`save_lineup`);
- `src/live_cancel_bid.py:313` (`cancel_bid`);
- `src/live_solvency_recovery.py:411` (`accept_offer`);
- `src/live_liquidity.py:274` (`list_player_for_sale`);
- `src/live_bid.py` y `src/actions/multi_bid_executor.py` (los dos por
  `execute_bid`);
- `src/live_sale.py` y `src/actions/multi_sale_executor.py` (los dos por
  `execute_sale_listing`);
- `src/actions/franchise_executor.py:1049/1099` y
  `src/actions/franchise_autopilot.py:527/579` (franquicia, código
  muerto);
- `src/analysis/write_transport_validation_v109.py:172` (prueba de
  transporte);
- `src/actions/salida_executor.py:149` (`cobrar` de los viajes). Está
  armado, pero ningún código de producción lo llama: los viajes se cobran
  por las ofertas del motor viejo.

## Los que escriben sin ser código

Ninguno llama a Biwenger directamente: en sus sesiones no hay
credenciales. Escriben por tres puertas, y por eso cuentan como
escritores:

- **`config/la_orden_del_gestor.json`**: la orden la ejecuta en la vuelta
  siguiente (fichar, `no_pujar` cancela la puja viva, vender si ficha,
  proteger y conservar);
- **`config/correcciones_jerarquia.json`**: cambia el once que elige y
  guarda el motor viejo (SAVE_LINEUP);
- **el `env` del YAML**: encender o apagar un interruptor cambia qué
  escritores corren.

Además, pueden pedir al dueño un cambio a mano.

Lista de turnos activos que veía esta sesión el 05/12 (todos despiertan a
la sesión del gestor):

| Turno | Cuándo | Por dónde escribe |
|---|---|---|
| **La mañana: supervisión y caza del portero y del medio** (trig_012s3YjX1xpKmuoBRqssPfno) | Cada día a las 08:22 | **Es el único que debe escribir la orden** (pizarra del plan): limpia `fichar` y `no_pujar`, pone `fichar` y `vender_si_ficha` del hito 2, y `no_pujar` en las pujas por lesionados. Commit con la verja. |
| El parte de cada jugador (trig_01DtfCcQ5VtRdskbX5PNFk7g) | Cada día a las 18:37 | Correcciones de jerarquía (el once). La orden: `no_pujar`, `fichar` y `vender_si_ficha`. |
| El guardián del once (trig_01FyYmEPZsXxt7f6EqDrWXgB) | Cada día a las 13:14 y 20:14; solo trabaja si hay saque en 75 min | No escribe. Pide al dueño el cambio del once **a mano**. |
| El laboratorio de rivales (trig_01R9BfVrexyLkxiqM9ftpWr2) | Cada día a las 20:47 | Documentos y panel. Puede **encender interruptores** (con revisión). |
| El marcador de la carrera (trig_01CZAabDjvhXn943kEARsu5Q) | Martes a las 18:13 | Documentos y panel |
| Comprobar que se retiró la puja por Tárrega (trig_01C5m4fNJkJc7Z7pd2jni2NN) | Sáb 05/12 a las 01:40 | Arregla la orden si la puja sigue viva |
| Lunes: encender la veda y vigilar (trig_01UE6wuDpYkjWiVKkts3xYrv) | Lun 07/12 a las 11:31 | YAML: `LA_VEDA_DEL_APLAZADO`, que frena SAVE_LINEUP |
| Encender `EL_QUE_SE_QUEDA_SIN_DATO` (trig_01Nhp7uFQ7ypA95dzkr1Ufv7) | Mar 08/12 a las 09:31 | YAML: el once |
| Martes 08/12: pago de la J15, regla de caja y Marc Santos (trig_01LAKTAuy99GeMZE2S6MHb8u) | Mar 08/12 a las 11:31 | La orden: vender a Tárrega si se ganó, y el fichaje del hito 2 |
| Pepe: el aplazado de la J8, Rayo-Athletic (trig_01HbX4VULdJC9F776qmuPcPu) | Mié 09/12 a las 12:45 | Caja y once. Avisa al dueño. |
| Pepe: el cierre de la jornada 16 (trig_01NU7TLQgQJWNEvEq5v1VEK7) | Vie 11/12 a las 12:45 | Caja y once. Avisa al dueño para vender o cambiar a mano. Crea el turno de la J17. |
| Calendario top-3 en el once (trig_014V3H3FFz16sxSyRMMAtQCq) | Mar 15/12 a las 11:13 | Lo construye apagado. Lo enciende antes de la J18. |

La bitácora cita dos turnos más del gestor:

- trig_015UqxNKU7cGfEUTpavznZ3h, para el aplazado de la J8;
- trig_01KLZgpg1Wp69h4HxkgfVAah, para la J16.

Ninguno de los dos sale en la lista de turnos activos que ve esta sesión.
Para el aplazado de la J8 y para la J16 sí hay turnos: los de la tabla.
Hay que comprobarlo con `list_triggers` desde la sesión principal antes
de contar con ellos.

**El chat del dueño** es otra sesión que escribe por las mismas puertas.
En la J14 y la J15 hizo él el cierre de la jornada. Además, el dueño
cambia cosas **a mano en la app de Biwenger**: el once (el caso de
Cabrera en la J15), las pujas, aceptar ofertas y retirar publicaciones.
Pepe se entera en la foto de la vuelta siguiente, y el SAVE_LINEUP del
motor viejo puede volver a escribir encima de un once puesto a mano. Lo
frenan:

- `EL_ONCE_NO_SE_TOCA_EN_JUEGO`, con la jornada en juego;
- la veda del aplazado, cuando esté encendida.

**Regla que se propone**: cualquier cambio a mano se apunta en la
bitácora con la hora, para que el marcador y el guardián no lo
confundan con un fallo de Pepe.

## Qué se pierde al apagar cada uno y qué hacer con lo que queda abierto

| Se apaga | Qué se pierde | Qué queda abierto | Qué se propone |
|---|---|---|---|
| **El carril** (`BORDALAS_SIN_CARRIL`) | Las compras para revender de la rendija: 23 pujas y 18 ganadas desde septiembre, con −0,64 M atribuidos (hito 4). También sus guardias propias: cupo por reset, «la puja que ya está» y `libro_del_carril.jsonl`. `BORDALAS_NO_REPETIR_LA_ESCRITURA` solo está conectada al carril: con él apagado, encenderla no cambia nada. | **La puja viva RENDIJA por Tárrega**: 2.209.543, puesta el 04/12 a las 22:10 y resuelta el sáb 05/12 a las 07:00. Apagar el carril **no cancela pujas ya puestas**. | Ya está en marcha: Tárrega en `no_pujar` (hito 0). La orden la cancela (la_orden_del_gestor.py:427 → CANCELAR_PUJA) y lo comprueba el turno de las 01:40. Si aun así se ganara, se vende al Computer (turno del mar 08/12). |
| | | **El viaje «abierto» de Trent**: `libro_de_viajes.jsonl`, ABIERTO desde el 13/09. Es un fantasma: Trent se vendió en septiembre por 2.536.500 (−223.500, docs/INFORME-VENDER-A-MANAGERS-2026-09-20.md). No está en la plantilla y el escaparate lo salta en cada vuelta. Nadie lo cierra porque `salida_executor` no tiene quien lo llame. | **Cerrarlo en el libro**, no pasarlo a la orden como «vender»: no es nuestro. Desde la sesión principal: `libro_de_viajes.cerrar(37499, motivo="vendido en septiembre fuera del carril")`, con el libro de `data/` como siempre. Así se cumple la verificación del hito («cerrado o con un dueño explícito»). Dejarlo no cuesta nada: solo ensucia el panel. |
| **El escaparate** (`ESCAPARATE_APAGADO=1`) | Nada hoy: no publica desde el 13/09. Sin carril, no tendrá viajes. | Nada | Encenderlo junto con el carril como cinturón, sabiendo que, puesto, aún marca viaje y apunta en su libro si alguna vez tiene algo que publicar (sección de arriba). |
| **BUY V10** (`BORDALAS_SIN_COMPRA_V10`) | Las pujas del BUY V10 (puntuación ≥ 85 y ROI ≥ 15 %). El libro de posiciones tiene 102 posiciones, 0 cerradas y 0 € realizados (mapa del 04/12). | Nada: la sombra sigue reconciliando `position_ledger.json`. | Encenderlo. Si alguna vez hace falta ver qué habría comprado, está en `buy` del bloque `sin_compra_v10` y en el log. |
| **V10.6 EXIT_LISTING** (el mismo) | Las publicaciones TAKE_PROFIT, CUT_LOSS y ROTATE_CAPITAL sacadas de ese libro roto | Las que ya puso siguen vivas, y el motor viejo las renueva (RENEW_MARKET_LISTING). Ver la fila de las publicaciones vivas. | Encenderlo. |
| **V10.7 CANCEL_COUNTER** | **No se apaga.** Es la guardia que retira una contraoferta nuestra viva sobre un NEVER_SELL. | | Se queda. Probado en `test_v10_full_autonomous_live` con el interruptor puesto y quitado. |
| **V10.7 RAISE_COUNTER** | No se apaga con este hito: no es compra ni publicación | | Si se quiere fuera, con su propio interruptor y su ensayo (pendiente). |
| **La rotación** (`BORDALAS_LA_ROTACION`, lo hace la sesión principal) | Una pareja completada desde el 17/10 (−0,30 M atribuidos). Es el tercer escritor del once (la_rotacion.py:1450). | **Ninguna pareja abierta**: `la_rotacion.json` solo tiene la 30493>8376, VENDIDA el 15/11. | Se puede apagar sin cerrar nada. Antes, comprobar `la_rotacion.json` del último artefacto por si abrió una pareja después del 04/12. |
| **Publicaciones vivas** (ningún interruptor de este hito las toca) | — | **12 de 13 jugadores publicados**, todos menos Yamal, **con Remiro, el único portero**. En la foto del 04/12 a las 22:10 hay 7 vigentes y 5 caducadas sin renovar (Marc Santos, Remiro, Cabrera, Boyé y Javi Rodríguez), y las 12 tienen oferta del Computer encima de la mesa. Las mantienen el motor viejo (RENEW_MARKET_LISTING y LIST_FOR_LIQUIDITY), `renovar_executor` en la ventana, el cierre (publica desde 64 h) y la orden (PONER_A_LA_VENTA). | **Decisión del dueño, no de esta pieza:** (a) Remiro está en `conservar`, que no impide aceptar la oferta del Computer si un vendedor de la casa lo decide (cierre, orden, parte, mejora). Mientras no llegue el portero del hito 2, valorar pasarlo a `proteger`, que cierra publicar, renovar y aceptar. (b) Lo que no se quiera vender lo quita el dueño **a mano** en la app, porque no hay escritor que retire. (c) El resto se puede dejar: publicar no es vender. |
| **La cesta del reset** (`BORDALAS_SIN_SUBASTA`) | Ya apagada desde el 31/10 | Nada | Sigue apagada |

## Qué no hace esta pieza (pendiente)

- No toca el YAML ni `config/paso_0.json`: los encendidos los hace la
  sesión principal.
- No cierra el viaje de Trent: es una escritura en `data/` y le toca a la
  sesión principal.
- No arregla `RENDIJA_APAGADA`, que solo cambia el texto. Con
  `BORDALAS_SIN_CARRIL` ya no hace falta. Si se arregla, que sea en un
  cambio aparte, porque cambia el permiso del carril.
- No da interruptor a la renovación de la ventana (`RENOVACION_EN_VIVO`
  es una constante) ni al motor viejo entero.
- No apaga RAISE_COUNTER.
