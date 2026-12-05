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
- Todo lo nuevo nace apagado, con interruptor, prueba en la verja y fecha
  de juicio en esta pizarra.
- Criterio de encendido: PUNTOS REALES hacia atrás, nunca el xP propio.

## Decisiones del gestor

- Yamal se queda (regla del dueño). Venderlo no compra puntos esta semana y
  Pollo podría quedárselo.
- Deuda entre rondas: 0 hasta medir la regla de caja con rollingLockout.
- Avisos: el panel web; el chat solo para acciones manuales urgentes.

## Pendiente del dueño

- El repositorio es PÚBLICO: ¿privado (puede costar minutos de Actions) o
  la orden y los objetivos fuera del repo?
- Encuestas de la liga: si alguien propone devolver puntos (la J8 de
  Luismi), el voto es suyo. Pollo17 es el administrador y votó a favor el
  18/09; puede ajustar puntos a mano.
