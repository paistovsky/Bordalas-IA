"""
EL GESTOR: el cerebro unico (05/12/2026, hito 7 en sombra; el hito 10 lo
termina en el paron).

POR QUE EXISTE

    Hoy 17 piezas compran y venden cada una por su lado y cuentan el
    dinero de 8 maneras (la revision de arquitectura del 04/12). El plan
    (`docs/EL-PLAN-DEL-GESTOR.md`) las releva POR AREAS con un paquete
    nuevo, y solo si gana en PUNTOS REALES hacia atras.

LO QUE HAY (05/12/2026)

    xp.py             el xP por jugador y ronda, a 3 rondas: envuelve el
                      xP calibrado del hito 7a. Y la forma (puntos por
                      partido en los ultimos 4 jugados), que es la vara
                      del criterio unico del hito 2.
    puja.py           P(ganar | prima, tramo, si sube, si da puntos, quien
                      puja), medida con el tablon y el escaparate, y la
                      politica de la puja (sin rival +2-3 %; disputado y
                      de PUNTOS hasta P >= 0,6 con tope +25 %; de 8 M para
                      arriba no se pelea con Pollo; nada por reventa).
    mejora_sombra.py  la mejora nueva, EN SOMBRA: propone los mejores
                      cambios (comprar del Computer, vender al sustituido)
                      con la caja del plan y los apunta en
                      `data/gestor/plan_sombra.jsonl`. Interruptor
                      `BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA`, apagado.

LA REGLA DEL PAQUETE

    NADA de aqui escribe en Biwenger: ni importa el escritor, ni llama a
    la red. Lo que corre en la vuelta horaria nunca lanza. Importar el
    paquete no hace nada (este fichero no importa ningun modulo).
"""
