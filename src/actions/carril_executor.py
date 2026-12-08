"""
El carril de la rendija, ejecutado. La pieza que faltaba.

QUE PASABA

    12/09/2026. La rendija se encendio el 11 y al dia siguiente
    no habia comprado nada. El panel decia EN VIVO.

    El motivo no era ninguna de las cinco puertas: era que NADIE
    LLAMABA AL CARRIL. Los modulos estaban escritos, las
    guardias en verde, el estado publicado y la pantalla
    pintando "EN VIVO" — y el unico sitio del proyecto que
    importaba `la_rendija` era la TELEMETRIA.

    `en_vivo = True` era la bandera del modulo, no una prueba de
    que se ejecutara. Armar algo y no enchufarlo es peor que no
    armarlo: la pantalla dice que funciona.

QUE HACE ESTE FICHERO

    Lo llama el ciclo DESPUES de la accion principal. Pregunta el
    permiso, elige a quien pujar, puja, y apunta.

    No decide NADA por su cuenta: el permiso lo da
    `la_rendija.permiso`, a quien pujar lo dice `con_margen` y
    `a_quien_pujar`, y el importe sale del tablero de fichajes.
    Aqui solo se ejecuta.

LA UNICA ESCRITURA

    `place_bid`. No hay ninguna otra, igual que en las otras tres
    rutas que escriben.
"""

from __future__ import annotations

import json

from datetime import datetime, timezone
from pathlib import Path


LIBRO = Path("data") / "trading" / "libro_del_carril.jsonl"


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def safe_int(value, default: int = 0) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return default


def apuntar(fila: dict, ruta: Path | None = None) -> bool:
    destino = ruta or LIBRO

    try:
        destino.parent.mkdir(parents=True, exist_ok=True)

        with destino.open("a", encoding="utf-8") as fichero:
            fichero.write(
                json.dumps(fila, ensure_ascii=False) + "\n"
            )

        return True

    except Exception:                               # noqa: BLE001
        return False


def _epoch_del_ultimo_reset(ahora: datetime) -> int:
    """
    Las 07:00 de Madrid mas recientes. Es la unidad del cupo.

    Se apoya en la zona de silencio, que ya sabe de Madrid y de
    horarios de verano, para no escribir aqui un desfase a mano
    (doctrina 35).
    """

    from src.analysis.zona_de_silencio import (
        SILENCIO_HASTA,
        _hora_de_madrid,
    )

    madrid = _hora_de_madrid(ahora)

    minutos = madrid.hour * 60 + madrid.minute

    dias = 0 if minutos >= SILENCIO_HASTA else 1

    from datetime import timedelta

    reset = (madrid - timedelta(days=dias)).replace(
        hour=SILENCIO_HASTA // 60,
        minute=SILENCIO_HASTA % 60,
        second=0,
        microsecond=0,
    )

    return int(reset.timestamp())


def correr(
    *,
    accion_principal: str | None,
    cierres: list | None = None,
    objetivos: list | None,
    rates: dict | None,
    prima_de_puja: float,
    curva: float = 1.0,
    caja=None,
    comprometido=None,
    presupuesto=None,
    tope_por_operacion=None,
    escritor=None,
    disparo: str | None = None,
    ahora: datetime | None = None,
    ruta_del_libro: Path | None = None,
    ruta_de_viajes: Path | None = None,

    # LO QUE YA TENEMOS PUESTO (19/09/2026)
    #
    #     Trae `bid_exposure`, que es de donde sale si ya hay una
    #     puja viva por este jugador. Sin el, la guardia no puede
    #     mirar y NO deja escribir: un fallo de lectura no es via
    #     libre.
    speculation: dict | None = None,

    # LA HUCHA (02/11/2026, `src/analysis/la_hucha.py`)
    #
    #     Lo que se puede gastar contra la hucha (`la_hucha.lo_libre`),
    #     ya descontado lo pujado antes en la vuelta. Solo lo pasa la
    #     vuelta de v10 con `BORDALAS_LA_HUCHA` puesto y la hucha
    #     activa: el tope del bolsillo no pasa de ahi y las pujas de la
    #     vuelta, sumadas, tampoco (el carril no empareja ventas). None:
    #     lo de siempre.
    hucha_libre: int | None = None,
) -> dict:
    """
    Una vuelta del carril. Forma fija, nunca lanza.

    `objetivos` son las filas del tablero de fichajes, que ya
    traen el importe a pujar. Aqui NO se recalcula ninguno.
    """

    from src.analysis.la_rendija import (
        MARCA,
        suelo_de_precio,
        a_quien_pujar,
        bolsillo_del_carril,
        con_margen,
        importe_de_la_puja,
        los_que_se_pueden_pagar,
        permiso,
    )
    from src.analysis.libro_de_viajes import (
        cuantos_en_este_reset,
    )
    from src.analysis.bid_jitter import apply_bid_jitter
    from src.analysis.la_puja_que_ya_esta import (
        filtrar_los_repetidos,
        guardia_activa,
    )
    from src.analysis.el_cupo_de_las_escrituras import (
        cupo_de,
        cupo_por_envios_activo,
        puerta_del_cupo,
    )

    # EL HECHO, NO LA INTENCION.
    #
    #     `ran_at` va en TODAS las salidas, incluida la de
    #     bloqueado y la de error. Es lo que le permite a la
    #     pantalla distinguir "no ha corrido nunca" de
    #     "corrio y no habia a quien pujar", que es
    #     exactamente lo que hubo que descubrir a mano el
    #     12/09.
    salida = {
        "ran_at": _ahora(),
        "available": False,
        "executed": False,
        "bids": [],
        "failed": [],
        "blocked_by": None,
        "reason": None,
    }

    try:
        momento = ahora or datetime.now(timezone.utc)

        # Cuantas van en ESTE ciclo de reset, de 07:00 a 07:00.
        # EL LIBRO SE LE PASA, NO SE DEDUCE (13/09/2026)
        #
        #     Aqui se llamaba sin `ruta`, asi que
        #     `cuantos_en_este_reset` leia
        #     `data/trading/libro_de_viajes.jsonl` —el de verdad—.
        #
        #     En produccion es lo correcto. En una guardia no:
        #     `data/trading` se restaura entre ciclos con
        #     `actions/cache@v4`, asi que la verja pasaba a
        #     depender de lo que Pepe hubiera hecho esa mañana.
        #
        #     08:23 verde · 10:07 verde · 10:50 ROJO, mismo
        #     commit. Entre medias, el ciclo de las 10:07 anoto a
        #     Trent como viaje y gasto el cupo: Pepe se echaba el
        #     candado a si mismo TRABAJANDO.
        #
        #     Es la segunda vez esta semana que algo se deduce
        #     en vez de pasarse —antes fue la hora de la puja— y
        #     la leccion es la misma: lo que decide tiene que
        #     entrar por la puerta, no buscarse la vida.
        desde = _epoch_del_ultimo_reset(momento)

        ya_van = cuantos_en_este_reset(
            desde_epoch=desde,
            ruta=ruta_de_viajes,
        )

        # EL CUPO CONTABA LO QUE SE GANA (19/09/2026)
        #
        #     `cuantos_en_este_reset` cuenta filas de
        #     `libro_de_viajes.jsonl` con `state == ABIERTO`, y un
        #     viaje solo se abre cuando la puja se GANA. Asi que
        #     repujar no incrementaba nada y `quedan_en_el_reset`
        #     no bajaba nunca: nueve escrituras de Maffeo el
        #     18/09 contra un cupo de 1.
        #
        #     Un cupo que cuenta lo que ganas no es un cupo: es
        #     un marcador.
        #
        #     Con el interruptor puesto se cuentan las
        #     ESCRITURAS ENVIADAS del libro del carril. Y si no
        #     se puede leer ese libro, NO SE ESCRIBE: no saber
        #     cuantas van no es que vayan cero (doctrina 24).
        cupo_por_envios = None

        if cupo_por_envios_activo():

            cupo_por_envios = puerta_del_cupo(
                "puja",
                cupo_de("puja"),
                desde_epoch=desde,
                ruta=ruta_del_libro,
            )

            if not cupo_por_envios["available"]:
                return {
                    **salida,
                    "available": True,
                    "blocked_by": "CUPO_SIN_SABER",
                    "reason": cupo_por_envios["reason"],
                    "cupo_por_envios": cupo_por_envios,
                }

            if not cupo_por_envios["puede"]:
                return {
                    **salida,
                    "available": True,
                    "blocked_by": cupo_por_envios["blocked_by"],
                    "reason": cupo_por_envios["reason"],
                    "cupo_por_envios": cupo_por_envios,
                }

            ya_van = cupo_por_envios["llevadas"]

        puerta = permiso(
            cierres=cierres,
            ahora=momento,
            accion_principal=accion_principal,
            operaciones_en_este_reset=ya_van,
            disparo=disparo,
        )

        if cupo_por_envios is not None:
            puerta = {
                **puerta,
                "cupo_por_envios": cupo_por_envios,
                "reason": (
                    f"{puerta.get('reason') or ''} "
                    f"({cupo_por_envios['reason']})"
                ).strip(),
            }

        if not puerta.get("puede"):
            return {
                **salida,
                "ran_at": _ahora(),
                "available": True,
                "blocked_by": puerta.get("blocked_by"),
                "reason": puerta.get("reason"),
                "permiso": puerta,
            }

        # ------------------------------------------------
        # A QUIEN PUJAR
        # ------------------------------------------------
        suelo = suelo_de_precio(cierres)

        # LA VIA VIAJA CON EL CANDIDATO (22/09/2026)
        #
        #     Esta copia llevaba CINCO campos y dejaba atras el
        #     `intent` y la `route` del tablero. Sin ellos, el
        #     corte de la reventa no puede distinguir al que se
        #     compra para revender del que se compra para
        #     quedarselo, y frenaria a los dos.
        #
        #     Son dos claves de un dict que ya esta en memoria.
        candidatos = [
            {
                "player_id": safe_int(t.get("id")),
                "name": t.get("name"),
                "position": safe_int(t.get("position")),
                "market_price": safe_int(t.get("market_price")),
                "bid": safe_int(t.get("bid")),
                "intent": t.get("intent"),
                "route": (
                    t.get("route")
                    or (t.get("deployment") or {}).get("route")
                ),

                # LO QUE MIRA `la_regla_de_compra` (26/09/2026).
                #     Sin estas tres, la regla veria a todos "sin
                #     pronostico" y el carril no pujaria nunca:
                #     frenado por un dato perdido aqui, no por el
                #     jugador. La disponibilidad no hace falta: ya
                #     se exige `status == "ok"` aqui abajo.
                "starter_probability": t.get("starter_probability"),
                "hierarchy_value": t.get("hierarchy_value"),
                "hierarchy_label": t.get("hierarchy_label"),

                # LO QUE MIRA `la_regla_de_la_rampa` (28/09/2026).
                #     Mismo fallo, misma leccion: sin esta clave la
                #     rampa veria a todos "sin dato" y frenaria al
                #     que sube. Lo cazo su guardia.
                "price_increment": t.get("price_increment"),
            }
            for t in (objetivos or [])
            if isinstance(t, dict)
            # EL SUELO VIVE EN UN SITIO. Durante la prueba de
            # humo son 400.000; despues vuelve a 1.000.000.
            and safe_int(t.get("market_price")) >= suelo["suelo"]
            and str(t.get("status") or "").lower() == "ok"
            and not t.get("outside_computer_market")
        ]

        margen = con_margen(
            candidatos,
            prima_de_puja=prima_de_puja,
            rates=rates,
        )

        # EL TOPE, ANTES DE ELEGIR Y NO DESPUES DE ELEGIR.
        #
        #     El 12/09, con el suelo ya bajado a 400.000, el
        #     carril elegia a Cancelo -5.970.000- contra un tope
        #     por operacion de 843.612, y la puja se rechazaba
        #     sola. Siete veces el tope.
        #
        #     El orden de preferencia NO MIRA EL PRECIO: va por
        #     prima de posicion, defensas primero. Asi que el
        #     primero de la lista puede costar cualquier cosa, y
        #     sin esto el ciclo se gasta en un nombre imposible.
        #
        #     Es el MISMO tope que ya habia, preguntado cuando
        #     todavia sirve de algo.
        # EL BOLSILLO DEL CARRIL, QUE ES SUYO.
        #
        #     En euros, no un porcentaje del motor de especular.
        #     Acotado por la caja: el carril no abre deuda para
        #     especular, asi que no puede comprometer dinero que
        #     no hay ni romper ninguna barandilla de solvencia.
        bolsillo = bolsillo_del_carril(
            caja, comprometido=comprometido
        )

        if hucha_libre is not None:
            libre_de_la_hucha = max(0, safe_int(hucha_libre))
            if safe_int(bolsillo.get("tope")) > libre_de_la_hucha:
                bolsillo = {
                    **bolsillo,
                    "available": libre_de_la_hucha > 0,
                    "tope": libre_de_la_hucha,
                    "limitado_por": "LA_HUCHA",
                    "reason": (
                        f"La hucha: solo se puede gastar lo libre "
                        f"({libre_de_la_hucha} EUR)."
                    ),
                }

        tope_por_operacion = (
            bolsillo["tope"]
            if tope_por_operacion is None
            else tope_por_operacion
        )

        pagables = los_que_se_pueden_pagar(
            margen.get("entran") or [],
            curva=curva,
            presupuesto=presupuesto,
            tope_por_operacion=tope_por_operacion,
        )

        caben = min(
            puerta["quedan_en_la_vuelta"],
            puerta["quedan_en_el_reset"],
        )

        # LOS QUE YA TIENEN PUJA VIVA, FUERA (19/09/2026)
        #
        #     Medido sobre `libro_del_carril.jsonl`: 16
        #     escrituras reales contra Biwenger para 4
        #     operaciones distintas. Maffeo nueve veces en 8,9 h,
        #     cada una con su id de Biwenger.
        #
        #     El dato estaba en la propia fila. `acquisition_board`
        #     calcula `has_live_bid`, lo publica en `targets` y lo
        #     descuenta de `actionable` — y aqui se filtraba por
        #     precio, por `status` y por `outside_computer_market`
        #     y por nada mas. Viajaba hasta la linea de la
        #     escritura sin que nadie lo mirara.
        #
        #     Va DESPUES de `los_que_se_pueden_pagar` y ANTES de
        #     `a_quien_pujar` a proposito: asi el hueco que libera
        #     un repetido se lo queda el siguiente de la lista en
        #     la MISMA vuelta, en vez de perderse.
        frenados_por_repetir = []

        if guardia_activa():

            filtrado = filtrar_los_repetidos(
                pagables.get("caben") or [],
                speculation,
            )

            frenados_por_repetir = filtrado["frenados"]

            if not filtrado["available"]:
                # No se ha podido mirar que tenemos puesto. El
                # lado seguro de no saber es no escribir.
                return {
                    **salida,
                    "available": True,
                    "blocked_by": "SIN_SABER_LO_PUESTO",
                    "reason": filtrado["reason"],
                    "permiso": puerta,
                    "frenados": frenados_por_repetir,
                }

            candidatos_finales = filtrado["escribibles"]

        else:
            candidatos_finales = pagables.get("caben") or []

        # ================================================
        # EL CORTE DE LA REVENTA (22/09/2026)
        # ================================================
        #
        #     Este carril compra para revender: `record_bid` de
        #     aqui abajo escribe `intent="REVENDER"` a mano. Con
        #     `BORDALAS_SIN_REVENTA` puesto, eso se cierra.
        #
        #     PERO POR CANDIDATO, NO DE GOLPE. Las filas son las
        #     del tablero de fichajes y traen su `intent` y su
        #     `route`: si el tablero clasifico al candidato
        #     QUEDARSE, la puja sigue.
        #
        #     Y NO ES TEORICO. El 18/09 este carril puso DIEZ
        #     pujas por Maffeo, y la foto de ese dia lo clasifica
        #     `via: "QUEDARSE"` -valor de fichaje 1.992.831 sobre
        #     1.660.000 de precio-. Un corte de brocha gorda
        #     habria tumbado una compra de plantilla, que es
        #     justo lo que este corte no puede hacer.
        #
        #     Va DESPUES de los repetidos y ANTES de
        #     `a_quien_pujar`, por lo mismo que el filtro de
        #     arriba: el hueco que libera un frenado se lo queda
        #     el siguiente de la lista en la MISMA vuelta.
        from src.analysis.el_corte_de_la_reventa import separar

        corte = separar(candidatos_finales)

        frenados_por_reventa = corte.get("frenados") or []

        candidatos_finales = corte.get("siguen") or []

        # ================================================
        # ¿VA A JUGAR? (26/09/2026)
        # ================================================
        #
        #     La regla de la subasta, aqui tambien: sin pronostico
        #     de titularidad, o por debajo del 40 %, no se compra
        #     para revender. Trent y Drkusic entraron por este
        #     carril sin pronostico y perdieron 259.876 EUR.
        #
        #     Su propio interruptor, `ENV_CARRIL`, APAGADO de
        #     fabrica: sin el, esto no frena ni una puja. Mismo
        #     sitio que el corte, y por lo mismo: el hueco del
        #     frenado se lo queda el siguiente en la MISMA vuelta.
        from src.analysis.la_regla_de_compra import (
            ENV_CARRIL,
            mira_si_va_a_jugar,
        )

        regla = mira_si_va_a_jugar(
            candidatos_finales,
            interruptor=ENV_CARRIL,
        )

        frenados_por_no_jugar = regla.get("frenados") or []

        candidatos_finales = regla.get("siguen") or []

        # ================================================
        # ¿SUBE? (28/09/2026, E1 del laboratorio)
        # ================================================
        #
        #     14 de las 17 pujas del carril fueron a jugadores con
        #     el precio BAJANDO, y 3 quieto. El carril quito la
        #     compuerta de ritmo porque «el negocio es el
        #     spread»; E1 mide que no: sin subida, 24/58 verdes
        #     y -567.940. Mismo interruptor que en la subasta,
        #     `BORDALAS_COMPRA_SOLO_SI_SUBE`, APAGADO de fabrica.
        from src.analysis.la_regla_de_la_rampa import mira_si_sube

        rampa = mira_si_sube(candidatos_finales)

        frenados_por_no_subir = rampa.get("frenados") or []

        candidatos_finales = rampa.get("siguen") or []

        elegidos = a_quien_pujar(
            candidatos_finales,
            cuantos=caben,
        )["elegidos"]

        if not elegidos:
            return {
                **salida,
                "available": True,

                # EL MOTIVO NOMBRA AL QUE DECIDIO (doctrina 87).
                #     Si lo que vacio la lista fue el corte, se
                #     dice con su nombre y no con un "no hay a
                #     quien" que parece mercado.
                "blocked_by": (
                    "NO_SUBE"
                    if frenados_por_no_subir and not candidatos_finales
                    else "NO_VA_A_JUGAR"
                    if frenados_por_no_jugar and not candidatos_finales
                    else "SIN_REVENTA"
                    if frenados_por_reventa and not candidatos_finales
                    else None
                ),
                "reason": (
                    f"El carril podia pujar y no hay a quien: "
                    f"{margen.get('reason')} "
                    f"{pagables.get('reason') or ''}"
                    + (
                        " "
                        + " · ".join(
                            f["reason"]
                            for f in frenados_por_repetir
                        )
                        if frenados_por_repetir
                        else ""
                    )
                    + (
                        f" {corte.get('reason')}"
                        if frenados_por_reventa
                        else ""
                    )
                    + (
                        f" {regla.get('reason')}"
                        if frenados_por_no_jugar
                        else ""
                    )
                    + (
                        f" {rampa.get('reason')}"
                        if frenados_por_no_subir
                        else ""
                    )
                ).strip(),
                "permiso": puerta,
                "margen": margen,
                "pagables": pagables,
                "bolsillo": bolsillo,
                "frenados": frenados_por_repetir,
                "frenados_por_reventa": frenados_por_reventa,
                "corte_de_la_reventa": corte,
                "frenados_por_no_jugar": frenados_por_no_jugar,
                "regla_de_compra": regla,
                "frenados_por_no_subir": frenados_por_no_subir,
                "regla_de_la_rampa": rampa,
            }

        if escritor is None:
            from src.biwenger.write_client import (
                BiwengerWriteClient,
            )

            escritor = BiwengerWriteClient()

        puestas = []

        fallidas = []

        # LA ORDEN DEL GESTOR MANDA (29/09/2026): `no_pujar`.
        from src.actions.la_orden_del_gestor import vetados as _vetados

        _fuera = _vetados()

        gastado_de_la_hucha = 0

        for fila in elegidos:

            pid = safe_int(fila.get("player_id"))

            if pid in _fuera:
                continue

            # EL IMPORTE SALE DE LA CURVA, NO DEL TABLERO.
            #
            #     El tablero lo daba a CERO -decision
            #     RENDIMIENTO_INSUFICIENTE- porque decide con la
            #     compuerta de rendimiento, que es justo la que
            #     este carril no usa: el negocio de un viaje es
            #     el spread, no el rendimiento.
            #
            #     Los topes siguen mandando, y si no se saben no
            #     se puja.
            cuanto = importe_de_la_puja(
                fila.get("market_price"),
                curva=curva,
                presupuesto=presupuesto,
                tope_por_operacion=tope_por_operacion,
            )

            importe = safe_int(cuanto.get("amount"))

            # ============================================
            # EL DESVIO, QUE YA EXISTIA Y NO LO USABA NADIE
            # ============================================
            #
            #     12/09/2026. La primera puja del carril de la
            #     historia fue por Trent: 2.760.000 EUR. El
            #     precio de mercado, redondo clavado.
            #
            #     Las cuatro de la rueda esa misma mañana iban
            #     desviadas —1.604.001, 1.503.751, 240.601,
            #     150.376— porque la rueda SI llama a
            #     `apply_bid_jitter`. El carril no.
            #
            #     Mismo patron que el plato vacio de esa tarde:
            #     la pieza montada y sin enchufar.
            #
            #     Biwenger no publica como resuelve un empate.
            #     Como no lo sabemos, pujar un numero raro un
            #     pelo por encima es estrictamente mejor que
            #     pujar el redondo, y no hay contra: el desvio
            #     nunca pasa del techo ni del tope por operacion.
            #     `ceiling` es un TECHO DE IMPORTE, no el tamaño
            #     del desvio: la rueda le pasa el menor de sus
            #     limites ya comprobados. Aqui el limite ya
            #     comprobado es el bolsillo del carril, que es lo
            #     que `importe_de_la_puja` acaba de respetar.
            #
            #     (Se intento primero con `jitter_ceiling`, que
            #     devuelve 13.800 para un jugador de 2,76 M: el
            #     techo quedaba por debajo del suelo `precio + 1`
            #     y `apply_bid_jitter` devolvia el importe limpio
            #     sin desviar nada. Dos cosas distintas con
            #     nombres parecidos.)
            desvio = apply_bid_jitter(
                importe,
                safe_int(fila.get("market_price")),
                ceiling=safe_int(cuanto.get("tope")) or importe,
                player_id=pid,
                single_operation_limit=(
                    cuanto.get("tope")
                ),
            )

            importe = safe_int(desvio.get("bid")) or importe

            if pid <= 0 or importe <= 0:
                fallidas.append(
                    {
                        "name": fila.get("name"),
                        "error": cuanto.get("reason")
                        or "Sin id no se puja.",
                    }
                )
                continue

            # LA HUCHA: las pujas de la vuelta, sumadas, en lo libre.
            if hucha_libre is not None and (
                importe > safe_int(hucha_libre) - gastado_de_la_hucha
            ):
                fallidas.append(
                    {
                        "name": fila.get("name"),
                        "error": (
                            f"LA_HUCHA: {importe} no cabe en lo libre "
                            f"({safe_int(hucha_libre) - gastado_de_la_hucha})."
                        ),
                    }
                )
                continue

            # LA HORA SE LE PASA, NO SE DEDUCE (13/09/2026)
            #
            #     Aqui ponia `_ahora()`, y el `momento` de esta
            #     vuelta —que puede venir dado— se ignoraba.
            #
            #     Costo la verja roja y el ciclo parado desde las
            #     04:50: la guardia pasaba a las 04:45 y a las
            #     04:50 y se ponia roja a las 07:15 y a las 08:07
            #     CON EL MISMO COMMIT. Lo unico que cambiaba era
            #     el reloj.
            #
            #     El mecanismo: de `placed_at` depende cual es el
            #     reset que resuelve la puja. Con la hora de
            #     verdad, una puja "puesta" antes de las 07:00 de
            #     Madrid se resuelve en el reset de ese dia; una
            #     puesta despues, en el del dia siguiente. La
            #     guardia reconciliaba a una hora fija, asi que
            #     al pasar el reset de las 07:00 la puja dejaba
            #     de estar resuelta.
            #
            #     Es la segunda vez: `test_peticiones_v1` deducia
            #     la fase del reloj en vez de que se la dieran.
            #     Una prueba que cambia con la hora y no con el
            #     codigo no prueba el codigo.
            #
            #     Y la misma marca para los dos libros: si
            #     discrepan, un dia habra que cruzarlos y no se
            #     podra.
            puesta_en = momento.isoformat()

            try:
                # LA UNICA ESCRITURA DE ESTE FICHERO.
                resultado = escritor.place_bid(
                    player_id=pid,
                    amount=importe,
                    execute=True,
                )

                # EL MODO SEGURO (05/12/2026, hito 3): la puja no ha
                # salido. Ni libro de pujas ni libro del carril: lo
                # que no se envio no se apunta como puesto. Apagado,
                # el escritor nunca devuelve este bloqueo.
                if (
                    isinstance(resultado, dict)
                    and resultado.get("blocked") == "MODO_SEGURO"
                ):
                    fallidas.append(
                        {
                            "name": fila.get("name"),
                            "error": str(
                                resultado.get("reason") or "MODO_SEGURO"
                            ),
                        }
                    )
                    continue

                # ====================================
                # EL MISMO LIBRO QUE LA RUEDA
                # ====================================
                #
                #     El carril tenia libro propio
                #     (`libro_del_carril.jsonl`) y no aparecia en
                #     `bid_outcome_ledger`. Asi que el arreglo de
                #     esta tarde —que el libro sepa perder— no le
                #     servia: su primera puja se habria resuelto
                #     a las 07:00 sin que nadie se enterara de si
                #     gano o perdio.
                #
                #     `target_source` es el campo que ya lleva el
                #     origen —SUBASTA_CARTERA, ACQUISITION_BOARD—
                #     asi que el carril usa ese y no uno nuevo:
                #     un dato, un nombre (regla 33).
                #
                #     Blindado: una puja ya confirmada por
                #     Biwenger no puede caerse por un fallo
                #     apuntandola.
                try:
                    from src.intelligence.bid_outcome_ledger import (
                        record_bid,
                    )

                    record_bid(
                        pid,
                        importe,
                        player_name=fila.get("name"),
                        market_price=safe_int(
                            fila.get("market_price")
                        ),
                        recommended_bid=safe_int(
                            cuanto.get("amount")
                        ),
                        intent="REVENDER",
                        target_source=MARCA,
                        market_rate_percent_per_day=(
                            fila.get("rate_percent_per_day")
                        ),
                        placed_at=puesta_en,
                    )

                except Exception:                   # noqa: BLE001
                    pass

                anotacion = {
                    "at": puesta_en,
                    "marca": MARCA,
                    "player_id": pid,
                    "player_name": fila.get("name"),
                    "position": safe_int(fila.get("position")),
                    "amount": importe,
                    "clean": safe_int(desvio.get("clean")),
                    "jitter": safe_int(desvio.get("jitter")),
                    "market_price": safe_int(
                        fila.get("market_price")
                    ),
                    "margen": (fila.get("margen") or {}).get(
                        "margen_percent"
                    ),
                    "supuesto": (fila.get("margen") or {}).get(
                        "supuesto"
                    ),
                    "sent": bool(resultado.get("sent")),
                    "success": resultado.get("success"),
                    "http_status": resultado.get("http_status"),
                    "response": resultado.get("response"),
                }

                apuntar(anotacion, ruta_del_libro)

                # Enviada no es hecha: la leccion de Jonny.
                if resultado.get("success") is False:
                    fallidas.append(
                        {
                            "name": fila.get("name"),
                            "error": (
                                f"Biwenger contesto "
                                f"{resultado.get('http_status')}"
                            ),
                        }
                    )
                    continue

                puestas.append(anotacion)
                gastado_de_la_hucha += importe

            except Exception as error:              # noqa: BLE001
                fallidas.append(
                    {
                        "name": fila.get("name"),
                        "error": (
                            f"{type(error).__name__}: {error}"
                        ),
                    }
                )

        return {
            "ran_at": _ahora(),
            "available": True,
            "executed": bool(puestas),
            "bids": puestas,
            "failed": fallidas,
            "permiso": puerta,
            "margen": margen,
            "pagables": pagables,
            "bolsillo": bolsillo,
            "frenados_por_reventa": frenados_por_reventa,
            "corte_de_la_reventa": corte,
            "frenados_por_no_jugar": frenados_por_no_jugar,
            "regla_de_compra": regla,
            "frenados_por_no_subir": frenados_por_no_subir,
            "regla_de_la_rampa": rampa,
            "reason": (
                f"{len(puestas)} puja(s) de la rendija"
                + (
                    f", {len(fallidas)} fallidas"
                    if fallidas
                    else ""
                )
                + "."
                + (
                    f" {corte.get('reason')}"
                    if frenados_por_reventa
                    else ""
                )
                + (
                    f" {regla.get('reason')}"
                    if frenados_por_no_jugar
                    else ""
                )
                + (
                    f" {rampa.get('reason')}"
                    if frenados_por_no_subir
                    else ""
                )
            ),
        }

    except Exception as error:                      # noqa: BLE001
        # Un carril que revienta no puede tumbar el ciclo.
        return {
            **salida,
            "reason": (
                f"El carril no pudo correr: "
                f"{type(error).__name__}: {error}"
            ),
        }
