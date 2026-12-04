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

## La carrera (se resuelve al pagarse la J8, después del mié 09/12)

- A: la J8 de Luismi cuenta (~60): vamos -57 frente a él y -56 frente a Pollo.
- B: cuenta 0 (empezó en rojo, E31): +3 frente a Luismi y -56 frente a Pollo.
- Ojo: el 18/09 la liga votó devolverle a Luismi una ronda en rojo.

## Calendario

| Cuándo | Qué | Hecho si |
|---|---|---|
| sáb 05/12 03:00 | H0: Tárrega a «no_pujar» (154d5821) | CANCELAR_PUJA exito=True; a las 07:00 no es nuestro |
| sáb 05/12 | H1 solo lectura: escenarios J8/J23, P(1.º), oferta real del Computer | la pizarra lo recoge |
| sáb 05 - jue 10/12 05:00 | H2: PORTERO del Computer (≥5,3 pts/partido en los últimos 4, FF ≥80 %, ≤4,5 M); medio solo si sale (≥4 en los últimos 4) | pujado o «no salió ninguno»; caja ≥1 M el vie 11/12 21:00 |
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
  las 07:00 con la ronda en juego si deja la caja por debajo de 1 M.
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
  Luismi), el voto es suyo.
