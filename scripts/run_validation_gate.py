"""
La puerta de validacion: las 66 guardias, en un solo sitio.

POR QUE LA LISTA VIVE AQUI Y NO EN EL WORKFLOW

    Hasta el 07/09/2026 era al reves: las 66 lineas estaban
    escritas a mano en `.github/workflows/bordalas-live.yml` y
    este script las leia de ahi con una expresion regular. La
    idea era buena -una sola fuente de verdad- pero el sitio era
    el equivocado.

    Con la lista en el YAML, cada guardia nueva habia que
    acordarse de ponerla en DOS sitios: el fichero del test y el
    workflow. Y el dia que se olvidara, CI habria corrido menos
    guardias que el dueño en local SIN AVISAR DE NADA: el paso
    habria salido verde por no haber ejecutado lo que faltaba.

    Un fallo silencioso, que es la clase mas cara.

    Ahora la lista esta aqui, el workflow llama a este script, y
    añadir una guardia es tocar una sola linea.

COMO SE AÑADE UNA GUARDIA

    Una linea en `TESTS`. Nada mas.

CODIGO DE SALIDA

    0 si pasan todas, 1 si falla cualquiera. De eso depende que
    el workflow pare el ciclo, asi que hay una guardia que lo
    comprueba: `test_puerta_una_sola_lista_v1`.

DOCTRINA 52: LA VERJA SE CORRE A FICHERO, NUNCA A `tail`
(14/09/2026)

    En una tuberia el codigo de salida es el del ULTIMO mandato.
    Corriendo esto asi:

        python scripts/run_validation_gate.py | tail -25

    `tail` devuelve 0 SIEMPRE. Tres vueltas seguidas dieron
    "exit 0" con una guardia en rojo, y el rojo estaba impreso
    mas arriba de las veinticinco lineas que se miraban.

    Es el mismo fallo silencioso que esta cabecera cuenta del
    workflow, pero en la mano de quien la corre: verde por no
    haber mirado, no por haber pasado.

    Asi que:

        python scripts/run_validation_gate.py > salida.txt 2>&1
        echo $?

    La salida a fichero y el codigo mirado. Si no, no se ha
    corrido.

USO

    python scripts/run_validation_gate.py

    Parar en el primer fallo:

    python scripts/run_validation_gate.py --parar

    Solo la verja de humo (la lista `HUMO`, unas 20 guardias rapidas
    que no llaman al reloj en su fichero, sin red y sin estado; la
    entera va en CI, hito 3):

    python scripts/run_validation_gate.py --humo
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys

from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]

# LA RAIZ, EN EL CAMINO (13/09/2026)
#
#     `python scripts/run_validation_gate.py` pone `scripts/` en
#     `sys.path`, NO la raiz. Asi que el import del censo de mas
#     abajo fallaba —ModuleNotFoundError— y caia a su `except`,
#     dejando la lista VACIA: no se perdonaba ninguna y la verja
#     fallaba por las 30.
#
#     No se vio antes porque yo lo corria con `PYTHONPATH=.` y
#     con `python -c`, que si mete el directorio actual. Dos
#     formas de arrancar lo mismo y solo una reproduce CI.
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


# ============================================================
# LAS GUARDIAS
# ============================================================
#
#     El orden es el que tenian en el workflow: primero las del
#     ciclo, despues los candados de la auditoria del 15/08/2026
#     y al final lo que se ha ido añadiendo por noches.

# ============================================================
# LAS QUE NO ESTAN, Y POR QUE
# ============================================================
#
# Una guardia comentada dentro de una lista de 200 lineas se
# vuelve invisible en dos dias. Aqui arriba, con su motivo y su
# fecha, no.
#
# Esta lista SOLO deberia encoger, y cada entrada es una promesa
# a plazo: mientras algo este aqui, eso NO se comprueba.
RETIRADAS = {
    "src.analysis.test_la_pantalla_pinta_v1": (
        "10/09/2026. Monta los componentes de Inicio con "
        "`renderToString`. Se puso en rojo en CI dos intentos "
        "seguidos y la verja corre ANTES del ciclo: dejarla "
        "habria costado la manana en que la ventana del reset se "
        "abre por primera vez. En local pasa 3/3 con y sin la "
        "foto real, asi que lo que revienta es el runner, no la "
        "guardia. El log solo dejo el pie 'Node.js v24.20.0' y "
        "las lineas del error quedaron por encima. Primera "
        "sospecha para manana: que `node_modules` no llegue "
        "entero al runner. MIENTRAS ESTE AQUI, LA PANTALLA NO SE "
        "COMPRUEBA EN CI."
    ),
}


TESTS = [
    "src.analysis.test_jp_profile_scope_v114",
    "src.analysis.test_multisource_starter_v1124",
    "src.analysis.test_v10_full_autonomous_live",
    # V10 cuenta lo pujado (revision del 04/11: 798.000 pujados por
    # Loureiro y la oferta de Boye, protegido, como todo el B1): el BUY
    # especulativo de V10 resta las pujas vivas de su caja, no cuenta como
    # cobrables las ofertas de la orden del gestor y no puja si saldo -
    # pujas - esta puja + lo cobrable queda en negativo. Apagado, la caja,
    # el plan, el reprecio, el BUY y su log de main byte a byte (huella por
    # version de Python).
    "src.analysis.test_v10_cuenta_lo_pujado_v1",
    "src.analysis.test_live_solvency_authority_v115",
    "src.telemetry.test_dashboard_execution_v121",
    "src.analysis.test_solvency_deadlock_v1",
    "src.analysis.test_write_path_guards_v1",
    "src.analysis.test_negotiation_persistence_v1",
    "src.analysis.test_bid_deduplication_v1",
    "src.analysis.test_source_accuracy_v1",
    "src.analysis.test_write_verification_v1",
    "src.analysis.test_protection_gate_v1",
    "src.analysis.test_reroll_memory_v1",
    "src.analysis.test_ledger_dedup_v1",
    "src.analysis.test_market_clock_v1",
    "src.analysis.test_position_guardrail_v1",
    "src.analysis.test_speculation_budget_v1",
    "src.analysis.test_bid_exposure_v1",
    "src.analysis.test_bid_targets_v1",
    "src.analysis.test_external_name_safety_v1",
    "src.analysis.test_portfolio_budget_v1",
    "src.analysis.test_roster_plan_guardrail_v1",
    "src.analysis.test_rival_bid_model_v1",
    "src.analysis.test_player_value_v1",
    "src.analysis.test_acquisition_wiring_v1",
    "src.analysis.test_bid_visibility_v1",
    "src.analysis.test_dashboard_truth_v1",
    # LOS INTOCABLES, DEROGADOS (dueño, 21/09/2026)
    #
    #     Aqui corria `src.analysis.test_intocables_v1`, que
    #     vigilaba la lista de jugadores que Pepe no podia vender
    #     -de Clave para arriba- ordenada por el dueño el 18/08.
    #     Protegia a cinco de catorce: Yamal, Exposito,
    #     Olasagasti, Djene y el portero titular.
    #
    #     El dueño la retira el 21/09/2026. Se quita de aqui a
    #     proposito y no se silencia: la lista ya no existe, asi
    #     que su guardia tampoco tiene que existir.
    #
    #     Lo que la sustituye NO es otra lista, es una cuenta:
    #     `test_calidad_y_porteria_v1`, que exige que lo que entra
    #     CABE EN EL ONCE antes de soltar a un grande, y que
    #     ademas conserva las cuatro comprobaciones de aquella
    #     guardia que nunca fueron una lista -el accidente del
    #     12/09 con `in_lineup`/`is_starter`, el portero titular,
    #     el "sin escalon no se vende" y que los vetados se vean-.
    "src.analysis.test_calidad_y_porteria_v1",
    "src.analysis.test_encender_calidad_v1",
    "src.analysis.test_balon_parado_v1",
    "src.analysis.test_rueda_v1",
    "src.analysis.test_que_gire_v1",
    "src.analysis.test_calibracion_larga_v1",
    "src.analysis.test_mercado_rivales_v1",
    "src.analysis.test_peticiones_v1",
    "src.analysis.test_la_subasta_v1",
    "src.analysis.test_prima_de_puja_v1",

    # Las puertas del dia que se encendieron las pujas: el
    # interruptor, el reloj de solvencia por encima de todo, el
    # tope de tres del primer dia, el peor caso contando la
    # plantilla, y que la compra a rivales siga cerrada.
    "src.analysis.test_encender_las_pujas_v1",

    # La regla que salio de emparejar las compras con sus ventas
    # en el tablon de los ocho: no se compra para revender a
    # quien no consta que vaya a jugar. Apagada.
    "src.analysis.test_la_regla_de_compra_v1",
    "src.analysis.test_el_carril_mira_si_juega_v1",
    "src.analysis.test_el_ensayo_no_escribe_v1",
    "src.analysis.test_la_racha_v1",
    "src.analysis.test_la_orden_del_gestor_v1",
    "src.analysis.test_la_revision_de_pujas_v1",
    "src.analysis.test_el_tablon_v1",
    "src.analysis.test_el_comparador_de_cambios_v1",
    "src.analysis.test_los_chollos_v1",
    "src.analysis.test_la_ronda_de_la_manana_v1",
    "src.analysis.test_la_mejora_del_once_v1",
    "src.analysis.test_el_calendario_de_puntos_v1",
    "src.analysis.test_la_proxima_jornada_v1",
    "src.analysis.test_la_ranura_no_se_tira_v1",
    "src.analysis.test_el_once_mira_el_calendario_v1",
    # El once que se escribe no alinea al que se esta vendiendo si hay
    # otro que pueda jugar, y JP desempata a 10 puntos de FF. Apagado.
    "src.analysis.test_el_once_sin_los_que_se_van_v1",
    # El once que se escribe es siempre uno que el ejecutor acepta: con
    # un dudoso, el once sano de cualquier dibujo (un Dios en duda juega);
    # sin once sano, el que lleva menos dudosos. Apagado.
    "src.analysis.test_el_once_que_se_puede_escribir_v1",
    "src.analysis.test_el_cierre_de_la_jornada_v1",
    # El cierre deja el colchon (12/12/2026, la caja de la J17): con el
    # interruptor, el cierre cuadra la caja a >= 1.000.000 al empezar la
    # ronda, no a >= 0; malvende solo para llegar a 0 y, si el camino nuevo
    # falla (ERROR), decide con 0. Apagado, el cierre de siempre letra a
    # letra (huella por version de Python).
    "src.analysis.test_el_cierre_deja_el_colchon_v1",
    "src.analysis.test_el_reroll_respeta_a_los_demas_v1",
    "src.analysis.test_la_puerta_a_precio_de_mercado_v1",
    "src.analysis.test_la_cartera_v1",
    # La ronda, solo lo que paga (laboratorio del 27/10): del Computer,
    # solo el de menos de 1 M que sube el 2 % y a 64 h o mas de la
    # jornada, a + 12 %. Apagada, la ronda de main byte a byte.
    "src.analysis.test_la_ronda_solo_lo_que_paga_v1",
    # El marcador de la carrera: patrimonio dia a dia desde el tablon,
    # la semana contra no hacer nada y el once por precio. Solo lee.
    "src.analysis.test_el_marcador_de_la_carrera_v1",
    # El parte vende (paso 4 del laboratorio): el suplente en duda,
    # lesionado o sancionado se publica y se vende desde el 95 % de su
    # valor; nunca uno del once escrito ni con la ronda jugandose. Apagado.
    "src.analysis.test_el_parte_vende_v1",
    "src.analysis.test_la_mejora_solo_si_sube_v1",
    "src.analysis.test_la_puja_en_9900_v1",
    # Un solo colchon: con la cartera, lo que puja el motor viejo tiene
    # que caber en el colchon de la ronda, y cuenta entero. Apagado.
    "src.analysis.test_un_solo_colchon_v1",
    # La subasta en el colchon (la cesta del 31/10 04:48 por Dani Lorenzo):
    # la cesta del reset solo puja a 40 h o mas de la jornada, por lo que
    # sube de verdad y si cabe, acumulado, en el colchon de la casa. Apagado,
    # la cesta de main byte a byte (huella por version de Python).
    "src.analysis.test_la_subasta_en_el_colchon_v1",
    # La hucha (operacion Raphinha, 02/11): lo apartado (saldo - pujas
    # vivas, hasta el objetivo) no lo gasta ningun motor que puja; solo los
    # cambios que se pagan solos y la orden cuando ficha a SU jugador. Los
    # que venden no la ven. Apagado, main byte a byte (huella por version
    # de Python).
    "src.analysis.test_la_hucha_v1",
    # El relevo no se vende (el mie 04/11, Ramon Enriquez por Unai Lopez): el
    # que entra por un cambio vivo de la mejora no lo venden el cierre, el
    # parte ni el motor viejo; si se vendiera, la mejora suelta el cambio y
    # el que sale ya no se vende. Apagado, los tres vendedores de main byte
    # a byte (huella por version de Python).
    "src.analysis.test_el_relevo_no_se_vende_v1",
    # La prima que gana (laboratorio del 02/11, Adrian Nino el 03/11): la
    # mejora puja por el del Computer que sube, de 1 a 8 M y a 64 h o mas,
    # lo que pide + 12 % en 9.900 (+ 18 % si el cambio suma 1 punto o mas),
    # solo si ganado la caja de la jornada queda >= 0. Apagado, la mejora
    # de main byte a byte (huella por version de Python).
    "src.analysis.test_la_prima_que_gana_v1",
    # La orden manda en el cambio (el 03/11, Adrian Nino por Boye en el
    # libro de la mejora y por Roberto en la orden): si la orden ficha al
    # que entra por un cambio de la mejora, la mejora lo suelta, su caja
    # no cuenta esa venta y un fichaje no vende a dos. Apagado, la mejora
    # de main byte a byte (huella por version de Python).
    "src.analysis.test_la_orden_manda_en_el_cambio_v1",
    # El protegido no gasta la vuelta (el 04/11, Boye en `proteger` y
    # primero en la cola de renovar): el plan del motor viejo no propone
    # renovar ni cobrar a un protegido de la orden (la misma puerta que el
    # escritor) y la siguiente se queda la vuelta; si el escritor frena
    # igual, es BLOCKED, sin escritura gastada ni backoff. Apagado, el
    # plan, el ejecutor, el backoff y V10 de main byte a byte (huella por
    # version de Python).
    "src.analysis.test_el_protegido_no_gasta_la_vuelta_v1",
    # La orden en los managers (el hueco de Competitive V2 visto el 04/11:
    # nadie miraba la orden antes de aceptar o contraofertar la oferta de
    # otro manager): ni se elige ni se escribe la de un jugador que la
    # orden manda conservar o proteger (Roberto, Boye), tampoco en una
    # oferta que pide a varios a la vez, y la siguiente se queda la
    # vuelta, que lo imprime. Apagado, la eleccion, la sombra, el ejecutor
    # y lo que imprime la vuelta de main byte a byte (huella por version
    # de Python).
    "src.analysis.test_la_orden_en_los_managers_v1",
    # La orden en el escritor (mapa del 05/11: `accept_offer` y
    # `counter_offer` no miraban la orden y solo ven el `offer_id`): justo
    # antes de enviar, la oferta fresca entera; ni aceptar ni contraofertar
    # la que pide a uno de `proteger`, ni contraofertar ni aceptar de un
    # manager la de uno de `conservar` (la del Computer, si). El motor
    # viejo y Competitive V2 lo dicen sin escritura gastada; nuestra
    # contraoferta viva por uno de la orden, V10 la retira en vez de
    # subirla. Apagado, el escritor y sus llamadores de main byte a byte
    # (huella por version de Python).
    "src.analysis.test_la_orden_en_el_escritor_v1",
    # Conservar se respeta (23/12/2026, V5): la liquidez del motor viejo no
    # publica ni cobra a los de `conservar`; el escritor no acepta ninguna
    # oferta por uno de ellos (tampoco la del Computer) salvo con permiso:
    # la orden (`vender_si_ficha`, viajes) y el cierre de la jornada (por
    # `ejecutar`). La ronda y los chollos no los revenden; la mejora y la
    # rotacion no los eligen como el que sale. Apagado, la cola y
    # `ejecutar` de main byte a byte (huella por version de Python).
    "src.analysis.test_conservar_se_respeta_v1",
    # El cierre en dos pasadas (26/12/2026, V6; mismo interruptor que
    # conservar): primero sin los conservados; un conservado solo si aun
    # falta para llegar a 0, el minimo (banquillo y, si no basta, el de la
    # cartera alineado), y lo que sobra de la primera no se vende; a 40 h o
    # mas, ni uno ni `para_el_0`. La ronda mira la orden con el reloj de la
    # vuelta. Apagado, `decidir` de main byte a byte (huella de una bateria
    # al azar con semilla fija).
    "src.analysis.test_el_cierre_en_dos_pasadas_v1",
    # El motor viejo: no puja a los vetados de la orden y, con su
    # interruptor, solo por el que sube. Apagado.
    "src.analysis.test_el_motor_viejo_v1",
    # La jornada en vivo: cuenta el once que empezo la jornada (el del
    # marcador de antes), no el lineup de ahora.
    "src.analysis.test_la_jornada_en_vivo_v1",
    # La rotacion (laboratorio del 17/10): el que lleva 2 dias sin subir
    # por uno de su posicion que sube y puntua igual o mas; se vende
    # cuando el otro llego, sin hueco en el once ni ronda jugandose. Apagada.
    "src.analysis.test_la_rotacion_v1",
    # El informe de la mañana (laboratorio del 18/10): sube y puntua de
    # los nuevos del mercado tras el reset, una vez por dia, con las
    # noticias de FF sin romper nada si la red falla. Solo observa y
    # solo escribe su libro. Apagado.
    "src.analysis.test_el_informe_de_la_manana_v1",

    # El dia despues de las seis compras del 21/09: cerrar la
    # reventa sin cerrar la compra para quedarse, y que el tope
    # de tres sea por VENTANA y no por vuelta.
    "src.analysis.test_el_corte_y_el_cupo_v1",

    # Cada via cobra en su moneda: al que se queda le paga la
    # liga a 30.000 el punto, no el mercado a 18.300. Apagado.
    "src.analysis.test_la_moneda_del_fichaje_v1",

    # Por quien y cuanto pujaria Pepe con la moneda puesta: que
    # se calcule con candidatos, que no escriba y que no deje el
    # interruptor encendido. La ventana es a las 04:45.
    "src.analysis.test_la_sombra_dice_lo_que_pepe_haria_v1",
    "src.analysis.test_la_cola_ordena_entre_escalas_v1",

    # Que esta verja corra con los interruptores que enciende CI
    # y lo diga, y que sin poder leerlos no de verde. Es lo que
    # separo el verde del portatil del rojo de la corrida #1753.
    # V8.3: y que repetir `--con` sume y la verja diga cuales ha
    # encendido de mas, antes del veredicto verde o rojo.
    "src.analysis.test_la_verja_corre_como_ci_v1",

    # El que publica: que salga la cola de venta que ya esta
    # calculada, en su orden, y sin el once. Apagado.
    "src.analysis.test_el_que_publica_v1",

    # La prioridad de pujar por el reloj: dentro de la ventana la
    # puja no pierde contra un tramite, fuera pierde. Apagada.
    "src.analysis.test_la_hora_de_pujar_v1",

    # Que la vuelta se apunte entera —las candidatas que pierden y
    # lo que costo en peticiones— para dejar de reconstruirla.
    "src.analysis.test_la_vuelta_se_apunta_v1",
    "src.analysis.test_intel_v1",
    "src.analysis.test_calendario_v1",
    "src.analysis.test_cobrar_ofertas_v1",

    # El dia que Pepe empezo a escribir: renovar en la ventana,
    # la zona de silencio y que renovar no pueda vender.
    "src.analysis.test_renovar_en_la_ventana_v1",

    # La primera ruta que VENDE sola: las cinco prohibiciones,
    # cada una con su nombre, y la marca VIAJE como unico
    # permiso.
    "src.analysis.test_la_salida_del_viaje_v1",

    # El dia que se vio que la ventana no se habia abierto nunca
    # y que `FUERA_DE_VENTANA` no se distinguia de una noche
    # normal.
    "src.analysis.test_una_ventana_que_no_se_abre_v1",
    "src.analysis.test_ciclo_una_sola_vez_v1",
    "src.analysis.test_escrituras_con_cuerpo_v1",
    "src.analysis.test_cambiar_titular_v1",
    "src.analysis.test_suelo_de_titulares_v1",
    "src.analysis.test_marcador_v1",
    "src.analysis.test_plantillas_rivales_v1",

    # El dia que una puja del dueno dejo a la liga entera en
    # bancarrota: la linea de credito es un numero medido, no se
    # deduce de un maximumBid contaminado.
    "src.analysis.test_linea_de_credito_v1",
    "src.analysis.test_abono_jornada_v1",
    "src.analysis.test_mercado_completo_v1",
    "src.analysis.test_pujar_por_el_xi_v1",
    "src.analysis.test_once_real_v1",
    "src.analysis.test_presupuesto_de_fichar_v1",
    "src.analysis.test_reventa_al_computer_v1",
    "src.analysis.test_once_de_verdad_v1",
    "src.analysis.test_correccion_jerarquia_v1",
    "src.analysis.test_contraoferta_v1",
    "src.analysis.test_escritura_contada_v1",
    "src.analysis.test_nombre_corto_v1",
    "src.analysis.test_action_starvation_v1",
    "src.analysis.test_price_history_store_v1",
    "src.analysis.test_futbolfantasy_source_v12",
    "src.analysis.test_starter_aware_xi_v1",
    "src.analysis.test_bid_outcome_ledger_v1",
    "src.analysis.test_etiqueta_vigilar_v1",
    "src.analysis.test_jornada_del_tablero_v1",
    "src.analysis.test_plantillas_rivales_llenas_v1",
    "src.analysis.test_penaltis_apagados_v1",
    "src.analysis.test_tope_por_operacion_v1",
    "src.analysis.test_jornada_en_la_valoracion_v1",
    "src.analysis.test_estado_de_carrera_v1",
    # Primeros en lo cerrado no es ir primeros: con rondas
    # abiertas sin contar y poca ventaja, la carrera no dice
    # LIDER (19/10/2026, la J8 abierta).
    "src.analysis.test_las_rondas_abiertas_v1",
    "src.analysis.test_valor_temporada_sombra_v1",
    "src.analysis.test_ampliar_plantilla_sombra_v1",
    "src.analysis.test_dashboard_orden_de_variables_v1",
    "src.analysis.test_pantalla_lee_lo_publicado_v1",
    "src.analysis.test_posibles_cambios_v1",
    "src.analysis.test_lo_desconocido_v1",
    "src.analysis.test_el_ciclo_publica_v1",
    # RETIRADA LA NOCHE DEL 10/09/2026. No borrada: retirada.
    #
    #     Se puso en rojo en CI dos intentos seguidos y la verja
    #     corre ANTES del ciclo, asi que la manana en que la
    #     ventana del reset se abre por primera vez Pepe no
    #     habria pujado ni renovado. Vale mas una guardia menos
    #     que el bot parado esa noche.
    #
    #     Sigue estando entera y pasa en local (3/3, con y sin la
    #     foto real). Lo que no sabemos es por que revienta en el
    #     runner: el log solo enseña el pie "Node.js v24.20.0" y
    #     las lineas que importan quedaron por encima.
    #
    #     Se recupera manana, con el diagnostico delante. Esta
    #     apuntada en DEUDA para que no se quede aqui de adorno.
    # "src.analysis.test_la_pantalla_pinta_v1",
    "src.analysis.test_la_caja_de_la_liga_v1",
    "src.analysis.test_el_dinero_cuadra_v1",
    "src.analysis.test_la_prima_de_compra_v1",
    "src.analysis.test_el_ojeador_conectado_v1",
    "src.analysis.test_la_etiqueta_dice_lo_que_mide_v1",
    "src.analysis.test_la_rendija_v1",
    "src.analysis.test_esta_enchufado_v1",
    "src.analysis.test_el_escaparate_publica_v1",
    "src.analysis.test_el_cuadro_de_objetivos_v1",
    "src.analysis.test_toda_la_liga_v1",
    "src.analysis.test_lo_nuestro_a_la_venta_v1",
    "src.analysis.test_la_columna_que_miente_v1",
    "src.analysis.test_la_pantalla_de_mercado_v1",
    "src.analysis.test_la_hoja_de_estilos_v1",
    "src.analysis.test_la_lista_blanca_v1",
    "src.analysis.test_cada_compra_sabe_de_que_via_vino_v1",
    "src.analysis.test_el_orden_distingue_tamano_v1",
    "src.analysis.test_la_prima_va_por_tramo_v1",
    "src.analysis.test_el_bucle_de_la_vara_v1",
    "src.analysis.test_la_cesta_solo_el_suelo_v1",
    "src.analysis.test_la_lista_de_objetivos_v1",
    "src.analysis.test_el_liston_del_manager_v1",
    "src.analysis.test_el_marcador_por_su_fecha_v1",
    "src.analysis.test_una_jornada_sin_once_no_cuadra_v1",
    # LA CARA SALE DE LA VERJA Y SE VUELVE EL PASO 0
    # (21/09/2026, dueño)
    #
    #     Aqui corria
    #     `test_ninguna_guardia_depende_del_entorno_v1`. No se
    #     borra: se muda a `EL_PASO_0`, ahi abajo.
    #
    #     EL NUMERO QUE LA DEFENDIA ERA DE OTRA MAQUINA
    #     (doctrina 90)
    #
    #         Su cabecera decia "esta guardia, ella sola: 275 s"
    #         y "la verja CON ella: 480 s". Los dos son del
    #         portatil del dueño. En el runner de GitHub la
    #         verja entera tarda 21 m 52 s, y esta guardia
    #         —que corre la verja OTRA VEZ por dentro— se lleva
    #         1.312 de esos segundos.
    #
    #         Un numero medido en una maquina aplicado a otra es
    #         un numero que se recibe, no uno que se mide.
    #
    #     Y LO QUE COMPRABA POR HORA ERA CERO
    #
    #         La verja corre DENTRO del job, con el `env` de
    #         produccion puesto. Un interruptor que ya esta
    #         encendido en el YAML y que rompe guardias las
    #         rompe en la corrida de verdad: eso es exactamente
    #         lo que paso el 20/09 —«102/167 FALLA
    #         test_la_lista_de_objetivos_v1»— y lo cazo la verja
    #         normal, no esta.
    #
    #         Lo unico que esta añade es el aviso ANTICIPADO
    #         sobre los interruptores que TODAVIA NO estan en el
    #         YAML. Eso es una comprobacion previa al despegue,
    #         y una comprobacion previa no se corre 24 veces al
    #         dia para un despegue que hay una vez por semana.
    #
    #     LO QUE LA SUSTITUYE, para que no dependa de que
    #     alguien se acuerde: `test_el_paso_0_no_se_olvida_v1`,
    #     aqui debajo. Lee el YAML —versionado— y el registro de
    #     lo que ya paso el paso 0, y se pone roja si el YAML
    #     enciende algo que nadie probo.
    "src.analysis.test_el_paso_0_no_se_olvida_v1",
    "src.analysis.test_solo_un_interruptor_por_vuelta_v1",
    "src.analysis.test_ninguna_pasa_con_las_manos_vacias_v1",
    "src.analysis.test_los_sentidos_v1",
    "src.analysis.test_la_alarma_de_los_sentidos_v1",
    "src.analysis.test_el_calendario_v1",
    "src.analysis.test_los_rivales_v1",
    "src.analysis.test_la_puerta_de_los_managers_v1",
    "src.analysis.test_el_reloj_de_las_guardias_v1",
    "src.analysis.test_el_once_que_jugo_v1",
    "src.analysis.test_el_cuaderno_v1",
    # EL MARCADOR CUADRA CON BIWENGER (28/10/2026): cada ronda
    # con el once que la jugo, no el de la siguiente.
    "src.analysis.test_el_marcador_cuadra_v1",
    "src.analysis.test_la_regla_de_la_rampa_v1",
    "src.analysis.test_la_verja_no_sale_a_la_red_v1",
    "src.analysis.test_el_orden_del_tiempo_v1",
    "src.analysis.test_el_vestuario_libre_v1",
    "src.analysis.test_los_libros_v1",
    "src.analysis.test_el_empujon_que_no_mata_v1",
    "src.analysis.test_el_plato_del_carril_v1",
    "src.analysis.test_la_puja_del_carril_v1",
    "src.analysis.test_los_dos_techos_v1",
    "src.analysis.test_el_libro_sabe_perder_v1",
    "src.analysis.test_el_libro_recoge_v1",
    "src.analysis.test_el_reloj_de_48h_v1",
    "src.analysis.test_los_relojes_v1",
    "src.analysis.test_ojeador_fuentes_v1",
    "src.analysis.test_ojeador_emparejamiento_v1",
    "src.analysis.test_ojeador_informe_v1",
    "src.analysis.test_divergencia_v1",
    "src.analysis.test_puerta_una_sola_lista_v1",
    "src.analysis.test_freno_acelerador_v1",
    "src.analysis.test_freno_de_mano_v1",
    "src.analysis.test_confianza_por_via_v1",
    "src.analysis.test_despliegue_v1",
    "src.analysis.test_orden_de_venta_v1",
    "src.analysis.test_reloj_solvencia_v1",

    # El dia que el dueno pujo a mano y Pepe no se entero: las
    # tres vias para ver una puja, la linea de credito medida y
    # la deuda contingente.
    "src.analysis.test_pujas_del_dueno_v1",
    "src.analysis.test_venta_ejecutable_v1",
    "src.analysis.test_ojeador_prensa_v1",
    "src.analysis.test_motivo_del_tablero_v1",
    "src.analysis.test_puja_impredecible_v1",
    "src.analysis.test_retrotest_rampa_v1",
    "src.analysis.test_no_contar_dos_veces_v1",
    "src.analysis.test_fuera_de_muestra_v1",
    "src.analysis.test_tope_deducido_v1",
    "src.analysis.test_arbitro_v1",
    "src.analysis.test_verja_determinista_v1",
    "src.analysis.test_once_v1",
    "src.analysis.test_interruptor_tener_v1",
    "src.analysis.test_vara_v1",
    "src.analysis.test_forma_estable_v1",

    # El dia que el 0,1443 % resulto ser el valor de reventa al
    # Computer con otro nombre: el plazo de cada par, los dias
    # planos en el denominador y la masa de verdad de la curva.
    "src.analysis.test_los_tres_denominadores_v1",

    # El `intent` prestado, el denominador del libro de acierto y
    # los pesos de la curva: los tres arreglos que no tocan
    # ningun umbral.
    "src.analysis.test_los_tres_arreglos_v1",

    # Comprar un jugador y vendérselo al Computer: una sola
    # definicion, y las dos primas sobre los mismos viajes.
    "src.analysis.test_el_viaje_al_computer_v1",

    # La regla del carril del Computer: sale de la medicion, no
    # de una constante, y sigue apagada.
    "src.analysis.test_el_carril_de_un_dia_v1",

    # El cable entre la cola de venta y el presupuesto de fichar,
    # el techo de Biwenger medido, el motivo que no se corta y la
    # prima del Computer partida por tramo.
    "src.analysis.test_la_plaza_y_el_cable_v1",

    # El cable tendido: las dos cajas separadas, ninguna puja
    # contra dinero no cobrado, la cola por consecuencia y las
    # fichas libres contra el maximo historico.
    "src.analysis.test_el_cable_v1",

    # De quien es cada jugador de la lista, el orden de las
    # operaciones y el guardarrail mirando titularidad.
    "src.analysis.test_la_lista_de_la_compra_v1",

    # Como rota el escaparate y si estabamos alli: la rotacion
    # sale de censos guardados, no de la foto de hoy.
    "src.analysis.test_el_escaparate_v1",

    # El libro del escaparate -una linea por reset, sin duplicar-
    # y el mapa de que freno cuelga de cada `intent`.
    "src.analysis.test_el_proposito_v1",

    # Lo que cuesta de verdad tener a un jugador, y que la verja
    # deje de escribir en los libros.
    "src.analysis.test_el_carry_v1",
    "src.analysis.test_la_direccion_v1",
    "src.analysis.test_empezar_a_anotar_v1",
    "src.analysis.test_la_escala_v1",

    # Un jugador sin pronostico no desplaza del XI a uno con
    # pronostico en su puesto. El 18/09/2026 el tercer portero del
    # Atletico, sin una sola fuente, sentaba a Dituro.
    "src.analysis.test_sin_pronostico_v1",

    # Si la caja no cuadra, se publica el evento sospechoso y su
    # tipo, no solo el numero. El 18/09/2026 el descuadre de
    # 420.200 EUR era una venta nuestra contada dos veces.
    "src.analysis.test_la_caja_cuadra_o_dice_por_que_v1",

    # La reja de duplicados sin la fecha dentro: colapsa la
    # reemision del tablon y NO se come dos operaciones reales.
    "src.analysis.test_la_reja_no_se_come_dos_operaciones_reales_v1",
    "src.analysis.test_la_caja_cuadra_con_la_real_v1",

    # Doctrina 85: el suelo del que no tiene pronostico se deriva
    # de los pesos que lo sostienen, no se escribe a mano.
    "src.analysis.test_el_suelo_sigue_a_su_escalera_v1",

    "src.analysis.test_doctrina_v1",

    # El plazo de la solvencia sale del calendario, con su fecha,
    # o dice "no lo se". El 23/09 frenaba "el viernes" con la
    # jornada a 16 dias.
    "src.analysis.test_el_plazo_sale_del_calendario_v1",

    # El que vuelve de lesion no es un malo: la marca de «su pasado
    # se queda corto», con sus dos frenos, y la lista del dia.
    "src.analysis.test_el_que_va_a_despegar_v1",

    # La sombra de la puja: a quien pujaria Pepe con los candados
    # levantados, sin una sola escritura.
    "src.analysis.test_la_sombra_de_la_puja_v1",

    # El libro de aciertos de la valoracion y la foto de cada
    # jornada: sin ellos no se toca ninguna formula de valoracion.
    "src.analysis.test_el_libro_de_la_valoracion_v1",

    # El once se busca una vez por entrada: con la memoria puesta,
    # el mismo once, formacion por formacion. Apagada.
    "src.analysis.test_el_once_se_busca_una_vez_v1",

    # El precio no se pierde: un fichaje para jugar cuesta lo que se
    # deprecia, no su precio entero. Apagado.
    "src.analysis.test_el_precio_no_se_pierde_v1",

    # La reserva de solvencia guarda primero al que no juega, y
    # avisa con alternativa cuando guarda a un titular. Apagada.
    "src.analysis.test_la_reserva_prefiere_al_que_no_juega_v1",

    # El once objetivo, en papel: el calendario se mide en desviacion
    # sobre la media propia, el once sale de las siete formaciones y
    # el plan no vende a perdida. No decide nada.
    "src.analysis.test_el_calendario_se_mide_con_desviacion_v1",

    # Y ningun once en papel alinea a un lesionado, un sancionado,
    # un descartado o uno de estado desconocido.
    "src.analysis.test_el_once_no_alinea_lesionados_v1",

    # La titularidad de FF de todos los que ya lee el tablero (no solo
    # sus 141 objetivos) y el estado de Biwenger de la liga, una linea
    # al dia en un libro de git, para validar el xP (laboratorio del
    # 19/10/2026). No decide nada.
    "src.analysis.test_la_titularidad_del_dia_v1",
    "src.analysis.test_las_ligas_v1",

    # La jornada de cada pagina de FF (25/10/2026): el tablero apunta
    # de que jornada es la pagina de cada equipo y la mejora no abre un
    # hueco con una titularidad de otra jornada. Apagado.
    "src.analysis.test_la_jornada_de_cada_pagina_v1",

    # La mejora a la salida (28/10/2026): con la puja en 9.900, la
    # mejora puja por el del Computer que no sube hoy lo que pide en
    # 9.900, no el +1 %; su caja cuenta esa misma puja. Apagado.
    "src.analysis.test_la_mejora_a_la_salida_v1",

    # La clasificacion de Biwenger (28/10/2026): la tabla de la liga,
    # los rivales y la inteligencia de rivales de la pantalla pintan
    # los puntos y el puesto de Biwenger con su hora, no los del
    # perfil cacheado, y el valor es la plantilla sumada. Solo vista:
    # el libro de rivales que leen los motores no se toca.
    "src.telemetry.test_la_clasificacion_de_biwenger_v1",

    # El once no se toca en juego (21/11/2026): con una ronda en juego
    # (del primer partido a 3 h despues del ultimo) el monitor viejo no
    # propone ni guarda el once; sin calendario, lo de siempre. Apagado.
    "src.analysis.test_el_once_no_se_toca_en_juego_v1",

    # Las primas medidas (24/11/2026): la cartera puja +6 % por debajo de
    # 1 M y +1 % en el resto (repeticion de 123 subastas). Apagado.
    "src.analysis.test_las_primas_medidas_v1",

    # Cualquier subida y el libro de la ronda (02/12/2026, plan del
    # patrimonio): por debajo de 3 M basta con que suba, sin comprar con
    # el reset dentro de una ronda; y la ronda apunta que freno mordio a
    # cada jugador. Apagados.
    "src.analysis.test_cualquier_subida_v1",

    # La ronda no pisa el cierre (16/12/2026, V4, Ruibal): la puja que se
    # resolveria a 64 h o menos de la proxima ronda o fase solo se pone si
    # saldo - pujas vivas - lo pujado - la puja deja la caja en el objetivo
    # del cierre (1 M con el colchon); sin reloj, no se compra. Apagado, la
    # ronda de main byte a byte (huella en 3.000 estados).
    "src.analysis.test_la_ronda_no_pisa_el_cierre_v1",

    # El motor viejo mira el plazo (30/12/2026, V7, Marc Santos el 25/12):
    # la guarda de posicion de ACCEPT_RECOVERY_OFFER no cuenta a los
    # sancionados ni a los lesionados del proximo plazo (vender a uno de
    # ellos, como en main), y ACCEPT_RECOVERY_OFFER solo se propone con falta de
    # caja (saldo - pujas vivas < 1 M, el reloj de la solvencia) o a 64 h o
    # menos del primer partido de la proxima ronda; si no, NADA con el
    # motivo y la vuelta para la siguiente accion. Apagado, la guarda y el
    # plan de main byte a byte (huella en 3.000 y 1.500 estados).
    "src.analysis.test_el_motor_viejo_mira_el_plazo_v1",

    # Que se vea si FF falla (30/12/2026, V7): el estado del refresco de FF
    # en el log, el registro de la vuelta y status.json (solo informa, sin
    # interruptor); con su interruptor, el aviso en el fichero del tablero, la pagina
    # sin filas es un error, nunca un tablero de 0 jugadores REFRESHED, aviso
    # a mas de 24 h, los estados 1/31/41/51 y TTL de 55 min salvo en las 2 h
    # antes de una ronda. Apagado, main (huella del TTL, la clasificacion,
    # el lookup y el refresco).
    "src.analysis.test_ff_se_ve_si_falla_v1",

    # La puja segun la segunda (23/12/2026, V5): con el escaparate y el
    # tablon la ronda estima la puja rival mas alta (p20, p50, p75) de los
    # parecidos; si con lo que pujaria hoy ganaria menos de 1 de cada 5,
    # no puja (credito libre); sin rival, precio + 1 % en 9.900; si no, por
    # encima del p75 hasta lo de hoy. Nunca mas que hoy por jugador. Con su
    # sombra solo apunta. Apagado (y en sombra), la ronda de main byte a
    # byte. V6 (26/12/2026): lo que propone, siempre en 9.900 entre lo que
    # pide y el maximo; la semana de sombra solo cuenta el freno PUJA y
    # escribe el criterio de encendido; la prueba hacia atras con el
    # calendario de cada dia; el libro apunta la vuelta en que cambia la
    # segunda. Revision: bajar la puja va aparte (su interruptor nace
    # apagado; sin el, solo no pujar); el criterio pide muestra minima, avisa
    # de los que solo caben con la regla y no enciende sin probar; el libro
    # apunta tambien el paso a SEGUNDA_PUJA_POR_ENCIMA; la otra pasada
    # apunta lo que compraria la regla y la sombra lo cruza con el tablon.
    "src.analysis.test_la_puja_segun_la_segunda_v1",

    # El cruce de la ronda (26/12/2026, V6): la puja segun la segunda,
    # conservar se respeta y no pisa el cierre A LA VEZ. La ronda no lanza,
    # no puja mas que hoy por jugador, no vende a un conservado y no pisa
    # el cierre, en 3.000 estados de `decidir` y en `correr`. Apagados los
    # tres, la ronda de main byte a byte. Con el de bajar la puja y sin el.
    "src.analysis.test_la_puja_conservar_y_no_pisa_v1",

    # La veda del aplazado (03/12/2026, estudio de puntos perdidos): entre
    # el final de una jornada y el aplazado de una anterior no se guarda el
    # once (la J8: Unai Lopez, vendido, aun puntua). Apagada.
    "src.analysis.test_la_veda_del_aplazado_v1",

    # La fase de la J23 (12/12/2026, V3.1, hito 13): la parte 2 de la J23
    # (febrero) es una fase aparte puntuada con el once del 02/12, como el
    # Rayo-Athletic de la J8: plazo de caja a su primer partido, veda del
    # once la semana antes y el once del cierre para la J24. Apagada.
    "src.analysis.test_la_fase_de_la_j23_v1",

    # El que se queda sin dato (04/12/2026, Cabrera en la J15): quien no
    # sale en la confirmada de FF queda al 0 % (no sin dato) y en el once
    # que se escribe no sale del banquillo; el titular nuestro del once
    # que se queda sin dato conserva el ultimo del dia. Apagado.
    "src.analysis.test_el_que_se_queda_sin_dato_v1",

    # El once calibrado (05/12/2026, hito 5): en el once que se escribe, el
    # 0 % exacto de FF juega con 0,05 y no con la tabla de banquillo, y la
    # vara puede ir sin factor de linea. Dos interruptores, apagados.
    "src.analysis.test_el_once_calibrado_v1",

    # El cero de la misma jornada (05/12/2026, parche de la V1): con
    # BORDALAS_EL_CERO_DE_FF, el 0,05 solo va al 0 % de una pagina de FF de
    # la jornada que se alinea; el de otra jornada o sin jornada legible
    # sigue con la tabla de banquillo. Apagado, identico.
    "src.analysis.test_el_cero_de_la_misma_jornada_v1",

    # El once pesa la titularidad (16/12/2026): en el once que se escribe,
    # la participacion va por raiz de P (Cabrera al 40 % ya no le quita el
    # sitio a Javi al 80 %; el 0 % de otra jornada, a 0). Apagado, identico.
    "src.analysis.test_el_once_pesa_la_titularidad_v1",

    # El once se apunta despues (05/12/2026, hito 5): el libro de onces con
    # la hora de Madrid (iba una hora adelantado) y reescrito si la ultima
    # vuelta antes del saque cambia el once. Apagado.
    "src.analysis.test_el_once_se_apunta_despues_v1",

    # El xP calibrado (05/12/2026, hito 7, primera parte): tasa encogida
    # hacia su posicion x la curva medida de «juega» por el % de FF x el
    # rival solo contra el top-4, con el nivel al 100 % de los puntos
    # reales; y su prueba hacia atras, sin fuga de futuro. No lo usa nadie
    # todavia. Apagado.
    "src.analysis.test_el_xp_calibrado_v1",

    # La mejora nueva en sombra (05/12/2026, hito 7): el paquete del
    # cerebro unico (src/gestor/) con el xP a 3 rondas, la puja medida con
    # el tablon y el escaparate (P(ganar) por prima, si sube, si da puntos
    # y quien puja; sin rival +2-3 %, disputado hasta P >= 0,6 con tope
    # +25 %), el criterio unico del hito 2 y la caja del plan. Solo apunta
    # en su libro; nunca escribe en Biwenger. Apagada.
    "src.analysis.test_la_puja_del_gestor_v1",
    "src.analysis.test_la_mejora_nueva_en_sombra_v1",

    # La caja de la casa en la mejora nueva (09/12/2026, V3, arreglos de la
    # revision de la V2): la comprobacion de caja puede fallar (saldo -
    # pujas >= 0 al empezar cada ronda y cada fase del calendario, colchon
    # de 1 M en la ronda que abre su jornada, la venta del sustituido solo
    # desde la oferta del Computer de las 07:00) y la prueba hacia atras
    # compara puntos por M con lo viejo en el MISMO horizonte. Apagada.
    "src.analysis.test_la_caja_de_la_casa_v3",

    # El panel del gestor (04/12/2026, «todo al panel web»): los agentes
    # apuntan en docs/EL-PANEL-DEL-GESTOR.json y el panel lo pinta arriba.
    "src.telemetry.test_el_panel_del_gestor_v1",

    # Menos escritores (05/12/2026, hito 4): el mapa de todo lo que escribe
    # en Biwenger (docs/LOS-ESCRITORES.md) no se queda viejo, nada escribe
    # por fuera del cliente, y BORDALAS_SIN_CARRIL y BORDALAS_SIN_COMPRA_V10
    # leen el patron de la casa. Apagados.
    "src.analysis.test_menos_escritores_v1",

    # El modo seguro (05/12/2026, hito 3): con BORDALAS_MODO_SEGURO el
    # escritor deja el once de 11, las cancelaciones, la racha y las
    # ventas de reparacion de caja, y frena pujas y ventas especulativas
    # con `success` False (nadie lo apunta como hecho). Apagado.
    "src.analysis.test_el_modo_seguro_v1",

    # La verja de humo y el CI (05/12/2026, hito 3): la lista `HUMO` de
    # aqui abajo, `verja.yml` y los pasos inertes del workflow de la
    # vuelta (la verja manda y la verja en CI), apagados.
    "src.analysis.test_la_verja_de_humo_v1",

    # La caja de la vuelta y el embudo de las escrituras (05/12/2026, hito 6,
    # en sombra): un libro de caja entre procesos con los plazos (el partido
    # suelto de una jornada empezada no es plazo, E56) y cada escritura
    # apuntada con su origen y si habria roto la caja. Solo apuntan. Apagados.
    "src.analysis.test_la_caja_de_la_vuelta_v1",

    # El modo seguro en el embudo (05/12/2026, integracion del sprint 1):
    # con BORDALAS_MODO_SEGURO y BORDALAS_LA_VUELTA_CON_TURNO puestos, la
    # puja que frena el modo seguro queda en el embudo como NO hecha y no
    # reserva caja; con todo apagado, el escritor es el de main.
    "src.analysis.test_el_modo_seguro_en_el_embudo_v1",

    # Las alarmas (05/12/2026, V2): Pepe marca en status.json lo que pide
    # criterio (hueco o tocado en el once, puja por un tocado, caja justa a
    # menos de 64 h, candidato del criterio del hito 2, plantilla corta) y
    # el panel lo pinta arriba en INICIO. Con la foto real del 05/12.
    # BORDALAS_LAS_ALARMAS, apagado.
    "src.telemetry.test_las_alarmas_v1",

    # Las alarmas, los arreglos de la V3 (09/12/2026): con la ronda en juego
    # el once no se toca (INFO), lo que JP da tocado antes que Biwenger, «No
    # se pudo mirar ...» en vez de callarse, y el libro del `desde`
    # (data/telemetry/las_alarmas_desde.json). BORDALAS_LAS_ALARMAS, apagado.
    "src.telemetry.test_las_alarmas_v3",

    # El adelanto de Jornada Perfecta (05/12/2026, V2, en sombra): una lectura
    # de su pagina de mercado por vuelta como mucho, y cada divergencia con el
    # estado de Biwenger de nuestros jugadores, objetivos y los del mercado
    # (Boye en duda en JP y ok en Biwenger) en su libro, hasta que Biwenger
    # alcanza a JP; se publica en status["adelanto_jp"]. Con un trozo del
    # HTML de verdad y sin red. BORDALAS_EL_ADELANTO_JP, apagado.
    "src.analysis.test_el_adelanto_jp_v1",

    # La foto con la jornada (09/12/2026, V3): la foto de FF de la mañana
    # (la titularidad del dia) guarda tambien de que jornada era la pagina
    # de cada equipo, sin cambiar ni una clave de las de siempre, y la
    # prueba del once mide con ella EL CERO DE FF en puntos
    # (`--paginas de_la_foto`; con una foto de antes, o sin ninguna
    # pagina, estimado por el calendario; con la ficha del tablero que
    # dice otra cosa que la foto, manda la ficha, lo que vio el once).
    # BORDALAS_LA_FOTO_CON_LA_JORNADA, apagado.
    "src.analysis.test_la_foto_con_la_jornada_v1",

    # La caja ve la orden (09/12/2026, V3): el cierre resta de la puja de un
    # `fichar` lo que pagan las ventas de `vender_si_ficha` que la orden hara
    # antes de la ronda (tambien con un `si_esta` por jugador: la orden de
    # Pepelu, con Remiro y Dani Lorenzo, ya no vende a Boye), y la ronda
    # cuenta como viva la puja que la orden puso en la misma vuelta.
    # BORDALAS_LA_CAJA_VE_LA_ORDEN, apagado.
    "src.analysis.test_la_caja_ve_la_orden_v1",

    # El libro de pujas limpio (12/12/2026, V3.1): una puja, una fila (las
    # repetidas del mismo jugador en el mismo reset se juntan y manda la
    # ultima) y las que retiramos nosotros antes del reset (Tarrega,
    # Otorbi) salen como canceladas, no como perdidas, ni en la mediana
    # de «nos ganan por». Lo decide el tablon del reset y, si no lo sabe,
    # la foto de la vuelta. BORDALAS_EL_LIBRO_DE_PUJAS_LIMPIO, apagado.
    "src.analysis.test_el_libro_de_pujas_limpio_v1",

    # Los libros limpios (26/12/2026, V6): el libro de pujas guarda como
    # CANCELLED la puja que se retiro antes del reset (Ruibal, 16/12), fuera
    # del acierto y de «nos ganan por», con el importe que tiene Biwenger (la
    # oferta viva o el tablon), y el de posiciones cierra la vendida con su
    # venta del tablon (Cabrera, 16/12) y saca aparte los viajes que habia
    # juntado. BORDALAS_LOS_LIBROS_LIMPIOS, apagado.
    "src.analysis.test_los_libros_limpios_v1",
    # Las camisetas de FF (27/12/2026): desde el 22/12 FF ya no sirve las
    # filas `tipo_lista` y el lector de paginas de equipo sacaba 0
    # jugadores sin avisar; el tablero de titularidad se quedo congelado en
    # el del 22/12 a las 13:12 (Lago y Ure sin pronostico). Ahora se leen
    # los `a.camiseta` del dibujo del campo, con el formato de siempre
    # primero, y con la pagina nueva el tablero se rehace y se escribe.
    # Sin interruptor: solo devuelve el pronostico que ya se leia.
    "src.analysis.test_las_camisetas_de_ff_v1",

    # El panel si cae la vuelta (30/12/2026, V7): desde el 30/12 a las 00:07
    # UTC Biwenger contesta 403 al login, la vuelta cae en V10 y el panel del
    # dueño se quedaba congelado sin aviso. El login dice en una linea que
    # contesto Biwenger (sin credenciales, sin interruptor: solo el texto del
    # log; huella de 1.500 estados igual a main). Con su interruptor, el libro
    # de la vuelta caida y un paso del YAML (solo si algo fallo) que sube el
    # panel de la ultima vuelta buena con el aviso arriba y las entradas del
    # gestor de ahora. Apagado no lee, ni escribe, ni sube nada.
    "src.analysis.test_el_panel_si_cae_la_vuelta_v1",
    # Pepe con nombre propio (30/12/2026, orden del dueño): desde la 01:07
    # del 30/12 Biwenger contesta 403 «Not allowed» a lo que llega como
    # `python-requests`. Toda peticion de BiwengerClient.session sale con
    # NOMBRE_DE_PEPE, que dice lo que es (nunca un navegador ni la app).
    # Sin interruptor: solo cambia como se presenta Pepe.
    "src.analysis.test_pepe_con_nombre_propio_v1",
    # Un solo login (31/12/2026, V8): el 30/12 Biwenger cerro la puerta 21 h
    # (403) y cada escritor entraba por su cuenta (un login y dos GET
    # /account). Con su interruptor, los escritores usan el cliente de la
    # vuelta (un login por proceso), un 403 frena el resto del proceso a la
    # primera y un 429 al segundo seguido (V8.1: el primero se espera y se
    # repite una vez), con una linea «Biwenger frena: HTTP ...» (sin
    # credenciales), un 401 entra otra vez una sola vez y la vuelta dice
    # «Logins en esta vuelta: N». BORDALAS_UN_SOLO_LOGIN, apagado: la huella
    # de su bateria es la de la base de la V8. Arreglos de la revision
    # (31/12): el freno del 403 que llega a `main()` de V10 sale 1 a
    # proposito (sin traceback y con el recuento), el del 429 se anota como
    # limitada, y una sesion de mentira apagada no se envuelve. V8.2: el
    # panel aparta solo el freno del 429 (el del 403 lo tumba) y, con el,
    # no escribe libros con datos rotos; la orden dice `sin_puja` y
    # `la_vieja_sigue` en la reposicion. V8.3: cualquier 403 para el panel
    # (solo el del saldo fresco, GET /market, deja escribir el status y sale
    # 1; uno al entrar, en el tablon, los managers, los perfiles o las
    # finanzas lo tumba sin status), la
    # inteligencia montada con el freno va marcada en el status, y en la
    # reposicion un DELETE con 404 es que la vieja ya no estaba.
    "src.analysis.test_un_solo_login_v1",
    # La orden oferta a managers (31/12/2026, V8): con su interruptor
    # (apagado, fuera del YAML), la
    # linea de `fichar` con `vendedor` hace la oferta a ese manager
    # (`seller_user_id`, por el embudo) solo si la paga la caja propia (saldo
    # - pujas vivas - lo pujado al Computer en la vuelta - 1 M, sin credito
    # de `vender_si_ficha`), la retira a 64 h o menos de la jornada, al
    # pasar su `hasta`, si ya no se vende, si la caja ya no la paga, si se
    # borra su linea o si la orden caduca, no se lee o se apaga, no repite
    # una rechazada (su libro, en una carpeta temporal) y no oferta a uno de
    # `sin_rescate` en rojo o sin caja conocida. Apagado, huella de 600
    # vueltas igual a la base de la V8.
    "src.analysis.test_la_orden_oferta_a_managers_v1",
    # La alarma de la racha (31/12/2026, V8): la racha diaria paga 250.000 €
    # cada 5 dias y se pierde si pasa un dia entero sin entrar. Con su
    # interruptor, el panel de cada vuelta y el de la vuelta caida avisan
    # «Pepe lleva N h sin entrar en Biwenger» (desde 18 h) y «El cobro de la
    # racha de hoy no se ha hecho», de lo que ya hay (la foto, el tablon,
    # la ultima vuelta), sin pedir nada a Biwenger. Revision: en el panel
    # caido cuenta la hora de la foto del panel, no la del montaje (tras un
    # 429). Apagado no lee ni escribe nada nuevo (huella de 300 estados del
    # panel caido igual a la base).
    "src.analysis.test_la_alarma_de_la_racha_v1",
    # El marcador de la remontada (31/12/2026, V8, nace apagado; su
    # interruptor se lee solo en el modulo): a cuanto estamos de Pollo,
    # P(1.º) y P(top 2) con un Monte Carlo sembrado de las ultimas 8, las
    # jornadas que quedan, la J23-2 estimada y el modo de los hitos de
    # LA-ESTRATEGIA. Solo lee ficheros locales; apagado, status.json igual.
    "src.analysis.test_el_marcador_de_la_remontada_v1",
]


# ============================================================
# LA VERJA DE HUMO (05/12/2026, hito 3)
# ============================================================
#
#     python scripts/run_validation_gate.py --humo
#
#     La verja entera tarda 3-5 minutos y va DENTRO de cada vuelta:
#     8 de las 12 vueltas rojas desde el 01/10 las tumbo ella, no Pepe.
#     El plan del hito 3 la pasa a CI (`.github/workflows/verja.yml`,
#     en cada push a main) y deja en la vuelta solo esta lista, con su
#     interruptor de workflow (`BORDALAS_LA_VERJA_EN_CI`, apagado: sin
#     el, la vuelta sigue corriendo la entera como hoy).
#
#     QUE ENTRA. Lo que no se puede romper en una vuelta: que el
#     escritor no escriba de mas (ensayo, modo seguro, cuerpo, 200 no
#     es exito, guardias del camino de escritura), el once de 11 y sin
#     lesionados, los protegidos, la caja y la solvencia, una puja por
#     jugador y su tope, y la propia verja (una sola lista, sin red).
#
#     QUE NO ENTRA. Ninguna que lea `data/` al correrse (el censo de
#     `test_verja_determinista_v1`), que intente salir a la red, que
#     llame al reloj del sistema en su fichero, ni ninguna de mas de
#     un par de segundos. Medido el 05/12/2026: las 22, ~3 s en la
#     maquina de desarrollo (el tope del plan es 60 s). Lo vigila
#     `test_la_verja_de_humo_v1`.
#
#     OJO: que la PRUEBA no llame al reloj no quiere decir que no lo
#     llame el codigo que prueba (el rojo del 09/10 fue eso, en
#     `test_la_orden_del_gestor_v1`). Por eso `test_la_verja_de_humo_v1`
#     corre ademas el humo con el reloj movido (`scripts/reloj_falso`).
#
#     Es un SUBCONJUNTO de `TESTS`: el humo no es otra verja, es la
#     misma con menos guardias. Y el veredicto se apunta como
#     `parcial`, que lo es.
HUMO = [
    # El escritor: ninguna escritura de mas.
    "src.analysis.test_el_modo_seguro_v1",
    "src.analysis.test_el_ensayo_no_escribe_v1",
    "src.analysis.test_write_path_guards_v1",
    "src.analysis.test_write_verification_v1",
    "src.analysis.test_escrituras_con_cuerpo_v1",
    "src.analysis.test_escritura_contada_v1",
    "src.analysis.test_ciclo_una_sola_vez_v1",
    # El once: de 11, de verdad y sin lesionados.
    "src.analysis.test_once_v1",
    "src.analysis.test_once_real_v1",
    "src.analysis.test_once_de_verdad_v1",
    "src.analysis.test_el_once_no_alinea_lesionados_v1",
    "src.analysis.test_cambiar_titular_v1",
    # Los protegidos y la orden del gestor.
    "src.analysis.test_protection_gate_v1",
    "src.analysis.test_la_orden_del_gestor_v1",
    # La caja y la solvencia.
    "src.analysis.test_solvency_deadlock_v1",
    "src.analysis.test_el_dinero_cuadra_v1",
    "src.analysis.test_la_caja_cuadra_o_dice_por_que_v1",
    "src.analysis.test_venta_ejecutable_v1",
    # Una puja por jugador y su tope.
    "src.analysis.test_bid_deduplication_v1",
    "src.analysis.test_tope_por_operacion_v1",
    # La propia verja.
    "src.analysis.test_puerta_una_sola_lista_v1",
    "src.analysis.test_la_verja_no_sale_a_la_red_v1",
]


# El interruptor del workflow de la vuelta que cambia la verja entera por
# la de humo. Lo lee el paso de la verja del YAML (bash), no Python: se
# nombra aqui para que el inventario de interruptores lo vea y el paso 0
# pueda darlo por probado el dia que se encienda.
VERJA_EN_CI = "BORDALAS_LA_VERJA_EN_CI"


# ============================================================
# EL PASO 0: LO QUE SE CORRE A MANO, ANTES DE TOCAR EL YAML
# ============================================================
#
#     NO ES UNA LISTA DE GUARDIAS RETIRADAS. `RETIRADAS` es eso,
#     y significa "esto NO se comprueba". Esto significa otra
#     cosa: se comprueba, pero no cada hora — se comprueba antes
#     de encender un interruptor, que es el unico momento en que
#     la respuesta puede cambiar.
#
#         python scripts/run_validation_gate.py --paso-0
#
#     Ese mandato la corre y, si pasa, apunta en
#     `config/paso_0.json` que interruptores quedan probados. Ese
#     fichero va a git junto con el cambio del YAML.
#
#     LO QUE VIAJA DE UNA MAQUINA A OTRA ES EL VEREDICTO, NO LOS
#     SEGUNDOS. Que la verja salga verde con un interruptor
#     puesto no depende del runner —para eso esta
#     `test_verja_determinista_v1`—; lo que si depende, y mucho,
#     es lo que tarda.
EL_PASO_0 = [
    "src.analysis.test_ninguna_guardia_depende_del_entorno_v1",
]


# Donde el paso 0 apunta lo que ha probado. Versionado a
# proposito: es lo que `test_el_paso_0_no_se_olvida_v1` lee para
# saber si el YAML enciende algo sin probar.
REGISTRO_DEL_PASO_0 = RAIZ / "config" / "paso_0.json"


WORKFLOW = None   # ya no se lee de ningun sitio: la lista es esta.


def modulos_del_workflow() -> list[str]:
    """
    Se conserva el nombre por compatibilidad con quien lo llame.

    Devuelve la lista de este fichero, que es la unica que hay.
    """

    return list(TESTS)


# ============================================================
# EL VEREDICTO, A FICHERO (20/09/2026)
# ============================================================
#
#     Los tres commits del 19/09 por la noche no dicen si la
#     verja paso. Dos de ellos la rompieron —cinco rojas a la
#     mañana siguiente— y la cazamos de casualidad, porque
#     tocaba mirar otra cosa.
#
#     "Acordarse de ponerlo en el mensaje" no es un mecanismo.
#     Asi que la verja deja aqui lo que hizo, y el hook
#     `prepare-commit-msg` lo pega en el mensaje solo.
#
#     LO QUE SE GUARDA ES LA HUELLA DEL ARBOL, NO LA HORA
#
#         Una hora no dice si la verja se corrio sobre ESTE
#         codigo. Se guarda el SHA-256 de todos los `.py` de
#         `src/` y `scripts/` mas los ficheros del panel: si
#         luego se toca una linea, la huella cambia y el hook
#         escribe "el arbol cambio despues", que es la verdad.
#
#     No es un libro y no va a git: vive en `.verja/`, ignorado.
VEREDICTO = RAIZ / ".verja" / "ultima.json"


def _sin_finales_de_linea(ruta) -> bytes:
    """El contenido con CRLF y CR pasados a LF."""

    crudo = ruta.read_bytes()

    return crudo.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def huella_del_arbol() -> str:
    """
    SHA-256 de lo que la verja vigila. Nunca lanza.

    Si no se puede calcular, devuelve "?" — y el hook lee eso
    como "no se sabe", que no es "esta bien" (doctrina 24).
    """

    try:
        import hashlib

        digest = hashlib.sha256()

        rutas = []

        for patron in ("src/**/*.py", "scripts/**/*.py",
                       "dashboard-v8/src/**/*.js"):
            rutas.extend(RAIZ.glob(patron))

        for ruta in sorted(rutas):

            if "__pycache__" in ruta.parts:
                continue

            digest.update(
                str(ruta.relative_to(RAIZ)).encode("utf-8")
            )

            # LOS FINALES DE LINEA SE NORMALIZAN (20/09/2026)
            #
            #     `git checkout -- fichero` lo reescribe con CRLF
            #     en Windows. Los bytes cambian, el codigo no, y
            #     la huella decia "el arbol cambio despues" por
            #     una restauracion que no movio una instruccion.
            #     Paso en el primer commit que uso esto.
            #
            #     Es la misma falsa alarma que este mismo dia
            #     hemos quitado de dos guardias. Se compara el
            #     CONTENIDO, no el fichero.
            digest.update(_sin_finales_de_linea(ruta))

        return digest.hexdigest()

    except Exception:                               # noqa: BLE001
        return "?"


# UNA VERJA DENTRO DE OTRA NO APUNTA EL VEREDICTO (20/09/2026)
#
#     `test_ninguna_guardia_depende_del_entorno_v1` corre esta
#     verja otra vez, con todos los interruptores puestos, para
#     comprobar que el veredicto no cambia. Si esa corrida de
#     dentro escribiese `.verja/ultima.json`, el mensaje del
#     commit contaria la de dentro —parcial y con el entorno
#     retorcido— en vez de la de verdad.
#
#     No es un `BORDALAS_*` a proposito: no es un interruptor de
#     comportamiento, es como se llama a si misma.
ANIDADA = "VERJA_ANIDADA"


def _apuntar_el_veredicto(
    verdes: int, total: int, fallos: list, parcial: bool
) -> None:
    """Lo que hizo la verja, para el mensaje del commit. Nunca lanza."""

    if str(os.environ.get(ANIDADA, "")).strip() == "1":
        return

    try:
        from datetime import datetime, timezone

        VEREDICTO.parent.mkdir(parents=True, exist_ok=True)

        VEREDICTO.write_text(
            json.dumps(
                {
                    "cuando": datetime.now(
                        timezone.utc
                    ).isoformat(timespec="seconds"),
                    "verdes": verdes,
                    "total": total,
                    "fallos": sorted(fallos),
                    # Una corrida con `--solo` o `--extra` no es
                    # la verja: se marca para que el mensaje no
                    # pueda presumir de un verde que no es.
                    "parcial": parcial,
                    "huella": huella_del_arbol(),
                },
                ensure_ascii=False,
                indent=1,
            )
            + "\n",
            encoding="utf-8",
        )

    except Exception as error:                      # noqa: BLE001
        print(
            f"AVISO: no se pudo apuntar el veredicto de la verja "
            f"({type(error).__name__}): el commit dira que no se "
            f"sabe."
        )


# ============================================================
# EL PASO 0, A MANO
# ============================================================


def _correr_el_paso_0(parar: bool = False) -> int:
    """
    La comprobacion cara, a mano, y su registro.

    Devuelve 0 si pasa. Si pasa, apunta en
    `config/paso_0.json` QUE interruptores quedan probados: los
    del inventario entero, porque eso es lo que la guardia pone
    -todos a la vez- y por tanto lo que prueba.
    """

    import time

    print("EL PASO 0")
    print("=" * 66)
    print(
        "  La verja entera, otra vez, con TODOS los "
        "interruptores puestos."
    )
    # SIN NOMBRAR EL FICHERO DEL WORKFLOW
    #
    #     `test_la_puerta_no_lee_el_workflow` mira los literales
    #     de este script -no sus docstrings- y se pone roja si
    #     alguno nombra el YAML: esa es la señal de que la lista
    #     ha vuelto al sitio equivocado. La frase dice lo mismo
    #     sin dar pie al falso positivo.
    print(
        "  Va antes de tocar el `env` del workflow de CI."
    )
    print()

    arranco = time.perf_counter()

    fallos = []

    for indice, modulo in enumerate(EL_PASO_0, start=1):

        proceso = subprocess.run(
            [sys.executable, "-m", modulo],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(RAIZ),
        )

        corto = modulo.rsplit(".", 1)[-1]

        salida = (
            (proceso.stdout or "") + (proceso.stderr or "")
        ).strip().splitlines()

        # LA REGLA DE LA VERJA TAMBIEN AQUI: una que no imprime
        # nada no ha probado nada (doctrina 24).
        if proceso.returncode == 0 and not salida:
            print(f"  {indice}/{len(EL_PASO_0)}  MUDA  {corto}")
            fallos.append(modulo)
            continue

        if proceso.returncode == 0:
            print(f"  {indice}/{len(EL_PASO_0)}  OK    {corto}")

        else:
            print(f"  {indice}/{len(EL_PASO_0)}  FALLA {corto}")

            for linea in salida:
                if linea.lstrip().startswith("FALLA"):
                    # LA CONSOLA DE WINDOWS NO ES UTF-8
                    #
                    #     El motivo de una guardia trae guiones
                    #     largos y tildes. Con `cp1252` de salida,
                    #     `print` revienta con UnicodeEncodeError
                    #     y el paso 0 se cae ENSEÑANDO UN
                    #     TRACEBACK EN VEZ DEL MOTIVO, que es
                    #     justo lo contrario de lo que hace falta
                    #     en ese momento. Paso el 21/09/2026.
                    print(
                        "        -> "
                        + linea.strip()[:400].encode(
                            sys.stdout.encoding or "utf-8",
                            errors="replace",
                        ).decode(
                            sys.stdout.encoding or "utf-8",
                            errors="replace",
                        )
                    )

            fallos.append(modulo)

            if parar:
                break

    tardo = time.perf_counter() - arranco

    print("=" * 66)
    print(f"EL PASO 0 HA TARDADO {tardo:.0f} s ({tardo / 60:.1f} min).")

    if fallos:
        print()
        print(
            "NO SE ENCIENDE NADA. Con los interruptores puestos "
            "la verja no da el mismo verde que sin ellos."
        )
        return 1

    probados = _apuntar_el_paso_0(tardo)

    print()
    print(
        f"PASADO. Quedan probados {len(probados)} interruptores, "
        f"apuntados en "
        f"{REGISTRO_DEL_PASO_0.relative_to(RAIZ).as_posix()}."
    )
    print(
        "  Ese fichero va a git EN EL MISMO COMMIT que el cambio "
        "del YAML. Si no va, la verja se pondra roja en la "
        "primera vuelta y el ciclo no correra."
    )

    return 0


def _apuntar_el_paso_0(segundos: float) -> list:
    """
    Lo que acaba de quedar probado. Nunca lanza.

    Se apunta el INVENTARIO ENTERO porque eso es lo que la
    guardia pone: los 21 a la vez. Apuntar solo el que el dueño
    tenia en la cabeza seria apuntar menos de lo comprobado.
    """

    try:
        from datetime import datetime, timezone

        sys.path.insert(0, str(RAIZ))

        from scripts.los_interruptores import inventario
        from src.analysis.test_ninguna_guardia_depende_del_entorno_v1 import (
            NO_SON_INTERRUPTORES,
        )

        # Los modos (BORDALAS_ENSAYO) no se encienden en el paso 0,
        # asi que tampoco quedan "probados".
        probados = sorted(
            n for n in inventario() if n not in NO_SON_INTERRUPTORES
        )

        REGISTRO_DEL_PASO_0.parent.mkdir(
            parents=True, exist_ok=True
        )

        REGISTRO_DEL_PASO_0.write_text(
            json.dumps(
                {
                    "version": 1,

                    # LO QUE VIAJA ES EL VEREDICTO, NO EL RELOJ.
                    # Los segundos se apuntan para poder verlos,
                    # y se dice de que maquina salen: un numero
                    # sin su maquina es un numero que engaña
                    # (doctrina 90).
                    "cuando": datetime.now(
                        timezone.utc
                    ).isoformat(timespec="seconds"),
                    "segundos": round(segundos, 1),
                    "maquina": (
                        f"{platform.system()} "
                        f"{platform.machine()}"
                    ),

                    "probados": probados,

                    # El arbol sobre el que se probo. No decide
                    # nada -si decidiera, cada linea tocada
                    # pondria el ciclo en rojo-, pero deja ver
                    # de cuando es la prueba.
                    "huella": huella_del_arbol(),
                },
                ensure_ascii=False,
                indent=1,
            )
            + "\n",
            encoding="utf-8",
        )

        return probados

    except Exception as error:                      # noqa: BLE001
        print(
            f"AVISO: no se pudo apuntar el paso 0 "
            f"({type(error).__name__}): el registro no ha "
            f"cambiado, asi que la guardia seguira diciendo que "
            f"falta."
        )
        return []


def _los_anadidos(anadidos: list) -> str:
    """La linea con los interruptores que `--con` ha encendido de mas en
    esta corrida (V8.2)."""

    if not anadidos:
        return ("Interruptores anadidos encendidos: ninguno (los de --con ya "
                "estaban en produccion).")

    return (f"Interruptores anadidos encendidos ({len(anadidos)}): "
            f"{', '.join(anadidos)}.")


def main() -> int:

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--parar",
        action="store_true",
        help="detenerse en el primer fallo",
    )

    parser.add_argument(
        "--extra",
        nargs="*",
        default=[],
        help="guardias adicionales, sueltas, para probar a mano",
    )

    parser.add_argument(
        "--solo",
        nargs="*",
        default=None,
        help=(
            "correr SOLO estas guardias, en vez de la lista entera. "
            "Para probar una a mano sin esperar a las 68."
        ),
    )

    parser.add_argument(
        "--paso-0",
        dest="paso_0",
        action="store_true",
        help=(
            "correr EL PASO 0 en vez de la verja: la "
            "comprobacion cara que se hace ANTES de encender un "
            "interruptor en el YAML. Si pasa, apunta en "
            "config/paso_0.json que interruptores quedan "
            "probados."
        ),
    )

    # LA VERJA DE HUMO (05/12/2026, hito 3): solo la lista `HUMO`.
    parser.add_argument(
        "--humo",
        action="store_true",
        help=(
            "correr SOLO la verja de humo (la lista HUMO: unas 20 "
            "guardias del escritor, el once y la caja, que no llaman "
            "al reloj en su fichero, sin red y sin leer el estado). "
            "La entera va en CI."
        ),
    )

    # LA VERJA CON UNO MAS (26/09/2026)
    #
    #     Antes de pegar un interruptor en el YAML hay que ver la
    #     verja con los de produccion MAS ese. No se podia: la lista
    #     sale del fichero de CI y lo que sobra se quita. El 26/09 se
    #     hizo con un envoltorio fuera del repo. Ahora es una opcion:
    #     suma a la lista de produccion SOLO para esta corrida, y la
    #     cabecera lo dice. El fichero de CI no se toca.
    #
    #     REPETIRLO SUMA (V8.2, 31/12/2026). Con `nargs="*"` a secas,
    #     `--con A --con B` se quedaba solo con B y la verja decia «Se
    #     puede subir» habiendo encendido uno solo (la revision de la V8.1
    #     lo cazo). Con `action="extend"`, `--con A B` y `--con A --con B`
    #     encienden los dos, y la verja dice cuales ha encendido.
    parser.add_argument(
        "--con",
        nargs="*",
        action="extend",
        default=[],
        help=(
            "interruptores BORDALAS_* que se suman a los de "
            "produccion en esta corrida, para probarlos antes "
            "de encenderlos. Se puede repetir: --con A B y "
            "--con A --con B encienden los dos"
        ),
    )

    args = parser.parse_args()

    # ============================================================
    # CON QUE INTERRUPTORES CORRE CI (22/09/2026)
    # ============================================================
    #
    #     Dos ciclos parados el mismo dia, los dos por lo mismo:
    #     algo verde en el portatil estaba rojo en CI. La #1753
    #     murio en `test_el_corte_y_el_cupo_v1`, que aqui pasaba,
    #     porque produccion la corre con
    #     `BORDALAS_REVENTA_SOLO_SI_JUEGA` puesto y aqui no.
    #
    #     Hasta hoy la unica forma de reproducirlo era abrir el
    #     fichero de CI, leer que hay encendido y escribirlo a
    #     mano en la consola. Un paso a mano es un paso que se
    #     olvida, y el dia que se olvida el verde miente.
    #     Doctrina 112.
    #
    #     QUIEN LEE NO ES ESTE FICHERO, Y ESO IMPORTA
    #
    #         `los_interruptores_de_produccion` nombra el fichero
    #         de CI; esta puerta no. La lista de guardias sigue
    #         siendo la de aqui y solo la de aqui, que es lo que
    #         `test_la_puerta_no_lee_el_workflow` protege.
    #
    #     Y SI NO SE PUEDE LEER, NO HAY VERDE
    #
    #         Una verja que no sabe con que interruptores corre
    #         no puede afirmar nada sobre produccion. Doctrina 91.
    from src.analysis.los_interruptores_de_produccion import (
        el_entorno_de_produccion,
        la_cabecera,
        los_de_produccion,
    )

    de_produccion = los_de_produccion()

    if not de_produccion["ok"]:
        print("NO SE SABE CON QUE INTERRUPTORES CORRE PRODUCCION")
        print("=" * 66)
        print(f"  {de_produccion['reason']}")
        print()
        print(
            "  Esto no es un verde con un aviso: es un rojo. "
            "Doctrina 91."
        )
        return 2

    con_uno_mas = list(dict.fromkeys(
        str(nombre).strip()
        for nombre in (args.con or [])
        if str(nombre).strip().startswith("BORDALAS_")
    ))

    # Los que de verdad se encienden de mas (los que no estaban ya en
    # produccion), para decirlos al empezar y al dar el veredicto (V8.2).
    anadidos = []

    if con_uno_mas:
        ya_en_produccion = set(de_produccion.get("interruptores") or [])
        anadidos = [n for n in con_uno_mas if n not in ya_en_produccion]
        de_produccion = {
            **de_produccion,
            "interruptores": sorted(ya_en_produccion | set(con_uno_mas)),
        }
        print(
            f"  CON {', '.join(con_uno_mas)} ADEMAS DE LOS DE "
            f"PRODUCCION: esta corrida no es la de CI."
        )
        print(f"  {_los_anadidos(anadidos)}")
        repetidos = [n for n in con_uno_mas if n in ya_en_produccion]
        if repetidos:
            print(f"  Ya estaban en produccion: {', '.join(repetidos)}.")

    no_valen = [
        str(nombre).strip()
        for nombre in (args.con or [])
        if str(nombre).strip()
        and not str(nombre).strip().startswith("BORDALAS_")
    ]

    if no_valen:
        print(
            f"  No se encienden (no empiezan por BORDALAS_): "
            f"{', '.join(no_valen)}."
        )

    if args.paso_0:
        # El paso 0 pone TODOS los del inventario, que es un
        # superconjunto de estos. Se dice igual, para que su
        # cabecera no mienta por omision.
        print(f"({la_cabecera(de_produccion['interruptores'])})")
        print()
        return _correr_el_paso_0(parar=args.parar)

    if args.solo:
        modulos = list(args.solo)

    elif args.humo:
        modulos = list(HUMO)

        print(
            "LA VERJA DE HUMO: solo las guardias de `HUMO`. La entera "
            "corre en CI con cada push."
        )

    else:
        modulos = list(TESTS)

    for extra in (args.extra or []):
        if extra not in modulos:
            modulos.append(extra)

    # Sin lista no se puede dar verde: seria decir "todo bien"
    # por no haber mirado nada, que es justo el fallo que este
    # cambio viene a cerrar.
    if not modulos:
        print("La lista de guardias esta vacia: eso no es un exito.")
        return 1

    print(f"Puerta de validacion: {len(modulos)} tests")
    print(la_cabecera(de_produccion["interruptores"]))
    print("=" * 66)

    # EL RELOJ DE LA VERJA SE ENSEÑA, NO DECIDE (21/09/2026)
    #
    #     El dueño pregunto por una guardia que fallase al
    #     pasarse de un tope declarado. No se ha hecho, y el
    #     motivo esta en el encargo mismo: un tope seria un
    #     numero medido en una maquina y aplicado a otra
    #     —doctrina 90—, y aqui la diferencia es de 2,9 veces
    #     (medido el 21/09: 7 m 30 s en el portatil, 21 m 52 s
    #     en el runner, las mismas 171 guardias).
    #
    #     Ademas una guardia que mide tiempo MIRA EL RELOJ DEL
    #     SISTEMA, que es justo lo que esta casa le prohibe a una
    #     guardia.
    #
    #     Lo que si hace falta es que el numero ESTE en cada
    #     registro de CI, para poder verlo crecer. Eso es este
    #     reloj: lo imprime el corredor, que no es una guardia, y
    #     no decide nada.
    import time

    arranco = time.perf_counter()

    fallos = []

    # Lo que ha abierto cada guardia. Se imprime SIEMPRE.
    censadas = {}

    # EL VIGILANTE DE `data/` (13/09/2026)
    #
    #     Viaja DENTRO de la ejecucion que ya se hace: Python
    #     importa `sitecustomize` solo al arrancar, y cada
    #     guardia ya corre en su propio proceso. Coste cero.
    #
    #     Una guardia que corriera las otras 119 para vigilarlas
    #     duplicaria la verja entera —medido: no termina en diez
    #     minutos— y una verja lenta se acaba saltando.
    # LOS INTERRUPTORES DE CI, PUESTOS POR ELLA MISMA
    #
    #     No se hereda lo que hubiera en la consola: manda el
    #     YAML. Si el entorno trae un `BORDALAS_*` que CI no
    #     enciende, se quita y se avisa —si no, dos corridas del
    #     mismo arbol podrian dar distinto y ninguna de las dos
    #     seria la de produccion-.
    preparado = el_entorno_de_produccion(
        os.environ, de_produccion["interruptores"]
    )

    for aviso in preparado["avisos"]:
        print(f"  {aviso}")

    if preparado["avisos"]:
        print()

    entorno = preparado["entorno"]

    entorno["BORDALAS_VIGILA_DATA"] = "1"

    # LA VERJA NO SALE A LA RED (29/09/2026)
    #
    #     El mismo vigilante corta cualquier conexion fuera de la
    #     maquina y apunta el destino. Sin el proxy de la consola:
    #     con el, todo sale por 127.0.0.1 y el corte no veria nada.
    #     En CI no hay proxy; asi la corrida de aqui es la de alli.
    entorno["VERJA_SIN_RED"] = "1"

    for _proxy in (
        "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY",
        "http_proxy", "https_proxy", "all_proxy",
    ):
        entorno.pop(_proxy, None)

    a_la_red = {}

    escriben = {}

    entorno["PYTHONPATH"] = os.pathsep.join(
        x
        for x in (
            str(RAIZ / "scripts" / "vigila_data"),
            entorno.get("PYTHONPATH") or "",
        )
        if x
    )

    # LAS QUE TIENEN PERMISO, Y POR ESCRITO. Una definicion.
    #
    #     `LEEN_DATA_HOY` es el censo del 13/09: 28 guardias que
    #     abren `data/` al correrse. No se perdonan, se cuentan —
    #     y el vigilante falla por CUALQUIERA QUE NO ESTE, que es
    #     lo que evita la proxima. La lista solo puede encoger.
    try:
        from src.analysis.test_verja_determinista_v1 import (
            CENSADAS_EL,
            DEUDA,
            LEEN_DATA_HOY,
            PUEDEN_ENCERRARLO,
        )

    except Exception as error:                      # noqa: BLE001
        # SIN CENSO NO SE PERDONA NADA, Y SE DICE. El 13/09 este
        # `except` se comio un ModuleNotFoundError en silencio y
        # la verja fallo por las 30.
        print(
            f"AVISO: no se pudo leer el censo de lecturas "
            f"({type(error).__name__}): no se perdonara ninguna."
        )

        DEUDA, LEEN_DATA_HOY = {}, frozenset()

        CENSADAS_EL, PUEDEN_ENCERRARLO = "?", {}

    for indice, modulo in enumerate(modulos, start=1):

        proceso = subprocess.run(
            [sys.executable, "-m", modulo],
            capture_output=True,
            text=True,
            env=entorno,
        )

        # LO QUE HA ABIERTO DE VERDAD.
        #
        #     Una guardia que lee `data/` no falla hoy: falla el
        #     dia que el bot trabaje. Asi que se trata como un
        #     fallo AHORA, con su nombre y su fichero.
        abiertos = sorted(
            {
                linea.split("VIGILANTE-DATA:", 1)[1].strip()
                for linea in (proceso.stderr or "").splitlines()
                if "VIGILANTE-DATA:" in linea
            }
        )

        # EL VIGILANTE AVISA Y NO TUMBA (13/09/2026)
        #
        #     Decision del dueño, y con el motivo escrito porque
        #     importa mas que la decision:
        #
        #     EL VIGILANTE MIDE DEUDA NUESTRA, no si el codigo
        #     funciona. Y llevaba cuatro horas siendo lo unico
        #     que tenia a Pepe parado, con ofertas sin cobrar y
        #     publicaciones sin renovar.
        #
        #     Un detector que apaga el bot el primer dia se acaba
        #     apagando el, y entonces no queda nada.
        #
        #     Y HAY UNA RAZON ESTRUCTURAL, ademas: el censo se
        #     construye en la maquina del dueño, donde esos
        #     ficheros no existen; en CI la cache los restaura y
        #     aparecen lecturas que aqui no se ven. Alguna —el
        #     archivo de prensa por fecha— trae un fichero nuevo
        #     cada dia, asi que el censo caducaria solo. EL CENSO
        #     NO SE PUEDE CONSTRUIR DESDE LOCAL.
        #
        #     Lo que SI tumba es una guardia rota. Eso no cambia.
        #
        #     Y lo que salva a este aviso de volverse ruido: el
        #     numero sale SIEMPRE, el censo solo puede ENCOGER, y
        #     las que pueden encerrar a Pepe —las que leen un
        #     fichero que el ciclo escribe— se arreglan una a
        #     una, cada una con su guardia propia y esa si roja.
        if abiertos:
            censadas[modulo] = abiertos

        intentos_de_red = sorted(
            {
                linea.split("VIGILANTE-RED:", 1)[1].strip()
                for linea in (proceso.stderr or "").splitlines()
                if "VIGILANTE-RED:" in linea
            }
        )

        if intentos_de_red:
            a_la_red[modulo] = intentos_de_red

        # LO QUE ESCRIBE EN LOS LIBROS DE VERDAD (29/09/2026). Solo
        # cuenta lo que cae dentro del `data/` de este repositorio:
        # una guardia que escribe en su carpeta temporal esta bien.
        _libros_de_verdad = str(RAIZ / "data") + os.sep

        escribe = sorted(
            {
                linea.split("VIGILANTE-ESCRIBE:", 1)[1].strip()
                for linea in (proceso.stderr or "").splitlines()
                if "VIGILANTE-ESCRIBE:" in linea
            }
        )

        escribe = [
            str(Path(r).relative_to(RAIZ))
            for r in escribe
            if r.startswith(_libros_de_verdad)
        ]

        if escribe:
            escriben[modulo] = escribe

            # ESTO SI TUMBA (29/09/2026). A diferencia de leer, escribir
            # en los libros de Pepe no es deuda: es la verja cambiando
            # lo que el ciclo va a leer. El censo del 29/09 dio 2 y se
            # arreglaron las 2; desde hoy, ninguna.
            print(
                f"  {indice:>2}/{len(modulos)}  FALLA "
                f"{modulo.rsplit('.', 1)[-1]}"
            )

            print(
                "        -> escribe en los libros de Pepe: "
                + ", ".join(escribe)
            )

            fallos.append(modulo)

            continue

        corto = modulo.rsplit(".", 1)[-1]

        # UNA GUARDIA MUDA NO HA PROBADO NADA (14/09/2026)
        #
        #     La verja corre cada guardia como `python -m
        #     <modulo>`. Un fichero registrado que define sus
        #     `test_*` pero NO tiene un `if __name__ ==
        #     "__main__"` se importa, no ejecuta nada y devuelve
        #     0. La verja lo cuenta como OK.
        #
        #     Paso de verdad: `test_el_orden_del_tiempo_v1` se
        #     registro asi y salio "OK" durante un commit entero
        #     sin haberse ejecutado ni una vez. Pasaba al
        #     correrla a mano, asi que no se vio por ningun lado.
        #
        #     Es la tercera vez que aparece esta familia: el
        #     workflow con la lista a mano (07/09), el `tail` que
        #     devuelve 0 (doctrina 52) y esta. Siempre lo mismo
        #     —verde por no haber ejecutado, no por haber
        #     pasado— y siempre callada.
        #
        # LA REGLA, QUE ES HERMANA DE LA 24
        #
        #     Ninguna guardia pasa con las manos vacias, y
        #     ninguna pasa sin decir que ha probado. Si no
        #     imprime una sola linea, no cuenta como verde.
        #
        #     Medido sobre las 134 del 14/09: todas dicen algo.
        #     Tres de ellas corren al importar y sin `main`, y
        #     tambien imprimen — asi que la regla no obliga a una
        #     forma concreta de escribir la guardia, solo a que
        #     deje constancia.
        mudo = (
            proceso.returncode == 0
            and not (proceso.stdout or "").strip()
        )

        if mudo:
            print(
                f"  {indice:>2}/{len(modulos)}  MUDA  {corto}"
            )

            fallos.append(modulo)

            print(
                "             no imprimio nada: probablemente "
                "le falta `if __name__ == \"__main__\": main()` "
                "y no se ha ejecutado ninguna prueba"
            )

            continue

        if proceso.returncode == 0:
            print(f"  {indice:>2}/{len(modulos)}  OK    {corto}")

        else:
            print(f"  {indice:>2}/{len(modulos)}  FALLA {corto}")

            # LA TRAZA, AL FINAL (29/09/2026). Antes iba primero el
            # stderr y detras el stdout, con las marcas de los
            # vigilantes en medio: las 8 ultimas lineas eran los
            # "OK" de la propia guardia y la excepcion no se veia.
            # Paso con `test_el_ciclo_publica_v1` en el ensayo #5.
            salida = [
                linea
                for linea in (
                    (proceso.stdout or "")
                    + "\n"
                    + (proceso.stderr or "")
                ).strip().splitlines()
                if "VIGILANTE-DATA:" not in linea
                and "VIGILANTE-RED:" not in linea
                and "VIGILANTE-ESCRIBE:" not in linea
            ]

            # EL NOMBRE DE LA QUE FALLA, NO SOLO CUANTAS
            # (14/09/2026, madrugada)
            #
            #     El registro de CI decia "46/47" y nada mas: las
            #     seis ultimas lineas de un modulo son su propio
            #     banner de resumen, asi que el nombre de la
            #     subprueba se quedaba justo fuera de la ventana.
            #
            #     Hubo que correr el modulo suelto a mano para
            #     saber cual era. Veinte minutos, de madrugada, y
            #     con el reset encima.
            #
            #     UNA VERJA QUE DICE CUANTAS FALLAN Y NO CUAL NO
            #     ES UNA VERJA: ES UN AVISO.
            #
            #     Cada modulo de esta casa imprime "FALLA <nombre>:
            #     <motivo>" por subprueba. Se sacan TODAS, enteras
            #     y las primeras: el motivo de la primera suele
            #     explicar las demas.
            por_su_nombre = [
                linea
                for linea in salida
                if linea.lstrip().startswith("FALLA")
            ]

            for linea in por_su_nombre:
                print(f"        -> {linea.strip()[:400]}")

            # Y el final de la salida, para lo que no siga ese
            # formato: una excepcion, un import roto, un
            # `SystemExit` sin mensaje.
            if not por_su_nombre:
                for linea in salida[-8:]:
                    print(f"           {linea[:120]}")

            fallos.append(modulo)

            if args.parar:
                break

    print("=" * 66)

    # EL NUMERO, SIEMPRE, CON LAS RUTAS.
    #
    #     Un detector que el primer dia bloquea todo se acaba
    #     desactivando, y entonces no queda nada. Este no bloquea
    #     por las censadas — pero NO se calla: la deuda se ve en
    #     cada vuelta, con nombre y fichero, o deja de existir.
    # QUIEN ESCRIBE EN LOS LIBROS DE PEPE. Cada una ya cuenta como
    # fallo arriba; aqui se juntan.
    if escriben:
        print()
        print(
            f"ESCRIBEN EN LOS LIBROS DE PEPE: "
            f"{len(escriben)} de {len(modulos)}"
        )

        for modulo in sorted(escriben):
            print(
                f"  {modulo.rsplit('.', 1)[-1]}: "
                + ", ".join(escriben[modulo])
            )

    # QUIEN INTENTO SALIR A LA RED. La conexion ya se corto; esto
    # solo dice quien lo intento, para arreglarlo una a una. Si una
    # guardia DEPENDIA de la red, ya se habra puesto roja sola.
    if a_la_red:
        print()
        print(
            f"INTENTARON SALIR A LA RED (cortado): "
            f"{len(a_la_red)} de {len(modulos)}"
        )

        for modulo in sorted(a_la_red):
            print(
                f"  {modulo.rsplit('.', 1)[-1]}: "
                + ", ".join(a_la_red[modulo])
            )

    if censadas:
        print()
        print(
            f"LEEN LA CARPETA DE ESTADO AL CORRERSE: "
            f"{len(censadas)} de {len(modulos)}"
        )
        print(
            "  (censadas el "
            + str(CENSADAS_EL)
            + "; la lista solo puede encoger)."
        )
        print(
            "  ESTO NO TUMBA LA VERJA: mide deuda nuestra, no "
            "si el codigo funciona."
        )

        for modulo in sorted(censadas):
            corto = modulo.rsplit(".", 1)[-1]

            # Las no censadas se marcan, que es lo que hace
            # util el aviso: la deuda vieja se conoce, la nueva
            # hay que verla el dia que aparece.
            nuevas = (
                ""
                if modulo in LEEN_DATA_HOY or modulo in DEUDA
                else "   <- NUEVA, no censada"
            )

            peligro = (
                "   <- LEE UN FICHERO QUE EL CICLO ESCRIBE"
                if modulo in PUEDEN_ENCERRARLO
                else ""
            )

            print(f"  {corto}{nuevas}{peligro}")

            for ruta in censadas[modulo]:
                print(f"      {ruta}")

        print()

    tardo = time.perf_counter() - arranco

    print(
        f"LA VERJA HA TARDADO {tardo:.0f} s "
        f"({tardo / 60:.1f} min) en {len(modulos)} guardias, "
        f"{tardo / max(1, len(modulos)):.2f} s de media."
    )

    # Y lo que NO se ha corrido aqui, dicho en voz alta cada
    # vuelta: si el paso 0 se vuelve invisible, vuelve a
    # depender de que alguien se acuerde.
    if not (args.solo or args.extra or args.humo):
        print(
            f"EL PASO 0 NO SE CORRE AQUI: {len(EL_PASO_0)} "
            f"comprobacion(es) que van ANTES de tocar el `env` "
            f"del workflow, a mano, con "
            f"`--paso-0`. Quien vigila que no se olvide es "
            f"`test_el_paso_0_no_se_olvida_v1`, que si esta "
            f"arriba."
        )

    print()

    _apuntar_el_veredicto(
        verdes=len(modulos) - len(fallos),
        total=len(modulos),
        fallos=fallos,
        parcial=bool(args.solo or args.extra or args.humo),
    )

    # Con `--con`, que interruptores se han encendido de mas, justo antes
    # del veredicto, sea verde o rojo (V8.2; antes del rojo desde la V8.3).
    # Sin `--con`, nada: la salida de siempre.
    if con_uno_mas:
        print(_los_anadidos(anadidos))

    if fallos:
        print(f"FALLAN {len(fallos)} de {len(modulos)}:")
        for modulo in fallos:
            print(f"  - {modulo}")
        print()
        print("NO subas hasta arreglarlos: CI parara el ciclo.")
        return 1

    print(f"Los {len(modulos)} en verde. Se puede subir.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
