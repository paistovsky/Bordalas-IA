# EL PLAN DEL PATRIMONIO (02/12/2026)

Lo pidio el dueno el 02/12: «meter tiempo y tokens en el agente financiero
para subir el net worth... hacerlo bien pero bien». Seis agentes: rivales,
frenos, simulacion, plan y dos escepticos (riesgo y datos). Los scripts y
las salidas quedaron en el scratchpad de la sesion (`finanzas0212/`), fuera
del repo. Aqui va lo que sobrevivio a los escepticos.

## 1. Diagnostico (comprobado)

| | Patrimonio | Premios + racha | Compraventa cerrada | Latente de lo comprado |
|---|---|---|---|---|
| Pollo17 | 136,4 M | 24,6 | +42,3 | +13,4 |
| Luismi_Haz | 122,7 M | 23,1 | +31,8 | +15,5 |
| Pepe | 71,2 M | 24,8 | -1,8 | -0,9 |

- La brecha sale entera del mercado. Los premios son iguales.
- Crecimiento en noviembre sin premios: Pollo +288 k/dia, Luismi +484 k/dia y nosotros +63 k/dia.
  - Esta cifra solo cuadra quitando las rondas repetidas del tablon.
- **Su P&L es casi todo revalorizacion mientras tienen al jugador.** Las primas de compra y de venta casi se anulan.
  - Pollo: -15,3 de prima pagada, +43,9 de revalorizacion, +12,8 de prima cobrada.
  - Nosotros: -4,5, +0,7 y +1,7.
- **Compran lo que ya sube:**
  - El jugador subia la vispera en 75 de 95 compras de Pollo y en 64 de 85 de Luismi; en las nuestras, 17 de 54.
  - Los viajes de mas de 7 dias les dan +39 M y +30 M; a nosotros, +0,6 M.
- **Vendemos igual que ellos.** Nuestra regla de salida (vender el primer dia que no sube), aplicada a sus compras de 1 a 3 M, saca +12,0 M frente a sus +10,2 M. El problema es la compra y el capital.
- **Donde gana la liga** (compras al Computer que subian, desde el 01/10):

  | Tramo | Volumen | P&L |
  |---|---|---|
  | 1-3 M | 74 M | +17,1 M (+23 %) |
  | 3-6 M | 143 M | +4,9 M |
  | >=6 M | 167 M | -1,75 M |

- **Credito sin usar:** antes de cada reset quedaron de media 16,1 M de `maximumBid` libres (uso del 7,7 %). Pero el limite real no es el credito: es poder vender antes de la ronda.

## 2. Lo que valen las palancas (cifras de los escepticos, no del plan)

| Palanca | Plan | Escepticos | Decision |
|---|---|---|---|
| 1. `CUALQUIER_SUBIDA` (por debajo de 3 M basta con que suba) | +0,05 a +0,14 M/sem | +0,02 a +0,07 M/sem; el signo aguanta en las dos mitades, sin Loureiro ni Drkusic y con rivales +1 %. Solo con la guardia del reset en ronda | **Hecha, apagada. Encender el mar 08/12** |
| `EL_LIBRO_DE_LA_RONDA` (solo anota) | — | Primero esto: 7 de 17 pujas que permitian las reglas no se hicieron (Ndukwe y Marcos Alonso, ~+0,88 M) | **Hecho, apagado. Encender el lun 07/12** |
| 2. El colchon ve las ventas decididas | techo +0,25 | ~0 € (con 6/1/1 se gana 1 de las 9 frenadas). `el_colchon` lo comparte el motor viejo. La orden y el cierre no casan | **No** |
| 3. La compra del jueves | 0 a +0,18 | Ping-pong con el cierre cada hora; solo la respalda H1; el calendario de J18-J22 es provisional | **No** (reescribir antes de pensarlo en enero) |
| 4. El cierre vende primero lo que no sube | 0 a +0,08 | Solo dentro de la cartera; con el resto manda el xP exacto. Medido frente a vender al azar, no frente al cierre real | **Laboratorio antes**: repetir `el_cierre.json` con los dos ordenes |
| Quitar el tope de 3 M / subir primas / pujar despues del saque / vender el viernes | — | Pierden o doblan la deuda | **No** |

**Total realista: unos +0,05 M/semana, de 1 a 1,5 M hasta mayo.** Frena la
brecha, pero no la cierra. El simulador sobreestima: con las reglas de hoy
da +0,32 M/sem, y las operaciones reales de la ronda dieron unos +0,02 M/sem.

## 3. Lo que de verdad mueve el dinero

- **El 65 % de nuestro volumen es la mejora del once** (7 compras, 27,3 M desde el 01/10). Ahi esta la palanca grande.
  - Titulares que suben y se quedan: el Arda Guler de Luismi paso de 9,0 a 19,5 M.
  - Zabiri (+220 k/dia) es justo eso.
- `BORDALAS_LA_MEJORA_SOLO_SI_SUBE` ya exige que suba al que entra del Computer. Falta lo otro: **vender primero al que baja** y, a igualdad de puntos, quedarse con el que sube.
  - Laboratorio del mar 08/12, como hizo el gestor con Javi Rodriguez el 02/12.
- **Capital:** sin caja libre la cartera no opera (con 0,6 M, ~0; con 5,4 M, el maximo). Ganando a Zabiri la caja queda cerca de 0 hasta los premios de la J15 y la J16 (~1,5 M cada uno).

## 4. Calendario de encendido (un interruptor por rafaga, solo lunes o martes, protocolo completo)

| Fecha | Que | Condicion |
|---|---|---|
| sab 05/12 | Quitar a Marc Santos de `proteger` | J15 empezada, o antes si se pierde a Zabiri |
| lun 07/12 | `BORDALAS_EL_LIBRO_DE_LA_RONDA` | Ciclos verdes con el codigo apagado (subido el 02/12) |
| mar 08/12 | `BORDALAS_CUALQUIER_SUBIDA` | La J15 sin romper la regla de caja. No puede comprar hasta el sab 12/12 (siempre hay una ronda a menos de 40 h) |
| mar 08/12 | Laboratorio de la mejora: vender primero al que baja | — |
| a partir de 15-20 operaciones | Juzgar `CUALQUIER_SUBIDA` | Metrica fija por operacion: P&L, margen sobre el rival, dias, % de pujas ganadas. Con 3 semanas no hay potencia |

## 5. El aviso que salio del esceptico (ya arreglado)

Si se gana a Zabiri, la caja queda en -8,02 M hasta que la orden cobre a
Roberto, Javi y Ramon. Si ese cobro falla en una vuelta, el cierre elegia a
Marc Santos (de la cartera y titular del once de 11) y la J15 se jugaba con
10. Reproducido con el `decidir` real. Desde el 02/12 a las 15:40, Marc
Santos esta en `proteger`: con el mismo caso, el cierre no vende a nadie.
