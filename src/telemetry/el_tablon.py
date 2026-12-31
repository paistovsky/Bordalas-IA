"""
EL TABLON DEL DIA, EN EL PANEL (29/09/2026)

    El dueno lo pidio asi: «lo que pone en el tablon del dia en
    Biwenger». Pepe ya guarda el tablon de la liga en cada vuelta
    (`data/rival_intelligence/board_events.json`); esto lo traduce a
    frases para el panel. Funcion pura: ni red ni disco. Nunca lanza.

    Se cuenta: fichajes del mercado (quien, a quien, por cuanto, y
    las pujas que perdieron), ventas al Computer y entre managers,
    rachas cobradas, jornadas cerradas, mensajes, encuestas y cambios
    de puntos del admin. No se cuenta: porras, movimientos de LaLiga y
    ajustes de la liga (ruido para el dueno).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


MADRID = ZoneInfo("Europe/Madrid")

IGNORADOS = frozenset({
    "bettingPool", "playerMovements", "leagueSettings", "roundStarted",
    "userName", "adminText",
})


def _euros(n) -> str:
    try:
        return f"{int(n):,}".replace(",", ".") + " €"
    except (TypeError, ValueError):
        return "?"


def _quien(u) -> str:
    return str((u or {}).get("name") or "?") if isinstance(u, dict) else "?"


def _jugador(pid, nombres: dict) -> str:
    try:
        return str(nombres.get(int(pid)) or f"jugador {pid}")
    except (TypeError, ValueError):
        return "?"


def _frases(e: dict, nombres: dict) -> list:
    tipo = e.get("type")
    c = e.get("content")
    out = []

    if tipo == "market":
        for f in c or []:
            j = _jugador(f.get("player"), nombres)
            pujas = f.get("bids") or []
            extra = (
                f" (le ganó la puja a {len(pujas)} rival"
                f"{'es' if len(pujas) != 1 else ''})"
                if pujas else ""
            )
            out.append(
                f"{_quien(f.get('to'))} ficha a {j} por "
                f"{_euros(f.get('amount'))}{extra}."
            )

    elif tipo == "transfer":
        for f in c or []:
            j = _jugador(f.get("player"), nombres)
            if f.get("to"):
                out.append(
                    f"{_quien(f.get('from'))} vende a {j} a "
                    f"{_quien(f.get('to'))} por {_euros(f.get('amount'))}."
                )
            else:
                out.append(
                    f"{_quien(f.get('from'))} vende a {j} al mercado por "
                    f"{_euros(f.get('amount'))}."
                )

    elif tipo == "bonus":
        for f in c or []:
            motivo = (
                "por la racha diaria" if f.get("reason") == "dailyStreak"
                else ""
            )
            out.append(
                f"{_quien(f.get('user'))} cobra {_euros(f.get('amount'))} "
                f"{motivo}".strip() + "."
            )

    elif tipo == "roundFinished":
        ronda = ((c or {}).get("round") or {}).get("name") or "La jornada"
        res = sorted(
            (c or {}).get("results") or [],
            key=lambda r: -(r.get("points") or 0),
        )
        if res:
            top = ", ".join(
                f"{_quien(r.get('user'))} {r.get('points')}" for r in res[:3]
            )
            out.append(f"Termina la {ronda}. Los mejores: {top} puntos.")

    elif tipo == "text":
        titulo = str(e.get("title") or "").strip() or "un mensaje"
        out.append(f"{_quien(e.get('author'))} escribe: «{titulo}».")

    elif tipo == "poll":
        preguntas = (((c or {}).get("poll") or {}).get("questions") or [])
        titulo = (preguntas[0].get("title") if preguntas else None) or "una encuesta"
        out.append(f"{_quien(e.get('author'))} abre una encuesta: «{titulo}».")

    elif tipo == "userPoints":
        for f in c or []:
            out.append(
                f"El admin cambia los puntos de {_quien(f.get('user'))}: "
                f"de {f.get('from')} a {f.get('to')}."
            )

    elif tipo == "userJoin":
        for f in c or []:
            out.append(f"{_quien(f)} entra en la liga.")

    elif tipo == "leagueReset":
        out.append("La liga se reinicia.")

    return out


def el_tablon_de_hoy(
    eventos,
    nombres: dict | None = None,
    ahora: datetime | None = None,
    horas: int = 24,
) -> dict:
    """
    Lo del tablon de las ultimas `horas`, lo mas nuevo arriba:
    `{"desde", "lineas": [{"hora", "tipo", "texto"}], "n"}`.
    """

    salida = {"desde": None, "lineas": [], "n": 0, "horas": horas}

    try:
        ahora = ahora or datetime.now(timezone.utc)
        desde = ahora - timedelta(hours=horas)
        salida["desde"] = desde.astimezone(MADRID).isoformat()
        nombres = nombres or {}

        lista = eventos
        if isinstance(eventos, dict):
            lista = eventos.get("events") or eventos.get("items") or []

        filas = []
        for e in lista or []:
            if not isinstance(e, dict) or e.get("type") in IGNORADOS:
                continue
            try:
                cuando = datetime.fromtimestamp(int(e.get("date")), timezone.utc)
            except (TypeError, ValueError, OverflowError, OSError):
                continue
            if cuando < desde or cuando > ahora + timedelta(minutes=5):
                continue
            for texto in _frases(e, nombres):
                filas.append((cuando, e.get("type"), texto))

        filas.sort(key=lambda f: f[0], reverse=True)
        salida["lineas"] = [
            {
                "hora": c.astimezone(MADRID).strftime("%d/%m %H:%M"),
                "tipo": t,
                "texto": x,
            }
            for c, t, x in filas
        ]
        salida["n"] = len(salida["lineas"])

    except Exception as error:                      # noqa: BLE001
        salida["error"] = f"{type(error).__name__}: {error}"

    return salida


# ============================================================
# LAS REGLAS ENCENDIDAS, EN UNA LINEA CADA UNA (30/09/2026)
# ============================================================
#
#     Para la pagina ESTRATEGIA del panel: que interruptores de
#     produccion estan encendidos (leidos del YAML de produccion, no de
#     una copia) y que hace cada uno, en palabras del dueno. Uno sin
#     frase sale con su nombre tecnico: nunca se esconde.

QUE_HACE = {
    "BORDALAS_COBRA_LA_RACHA":
        "Cobra solo los 250.000 € de la racha diaria cuando llega a 5.",
    "BORDALAS_LOS_CHOLLOS":
        "Puja por debajo de su valor por los del Computer que ya valen más de "
        "lo que piden, y los revende en cuanto hay beneficio (detrás de todo).",
    "BORDALAS_LA_RONDA_DE_LA_MANANA":
        "En cada vuelta puja (precio + 1 %) por los del Computer que suben, están "
        "bien y juegan, con toda la deuda, y se los revende al Computer antes de "
        "la jornada.",
    "BORDALAS_LA_PUJA_EN_9900":
        "La puja de la mejora del once termina en 9.900 (gana los empates: ninguna "
        "puja rival de las 186 más altas acaba entre 9.901 y 9.999).",
    "BORDALAS_LA_MEJORA_A_LA_SALIDA":
        "Cuando la mejora del once ficha del Computer a uno que hoy no sube, puja "
        "lo que pide redondeado a 9.900 (casi nadie se lo disputa) en vez del "
        "precio + 1 %.",
    "BORDALAS_LA_JORNADA_DE_CADA_PAGINA":
        "La mejora del once no saca a un titular sano ni mete a nadie por una "
        "alineación CONFIRMADA de FF de otra jornada (el 0 % o el 100 % de un "
        "partido ya jugado no es un pronóstico de la siguiente).",
    "BORDALAS_LA_MEJORA_SOLO_SI_SUBE":
        "La mejora del once solo ficha del Computer a quien sube hoy de verdad (la "
        "subida mínima de su tramo); al que baja solo para tapar un hueco "
        "(titular lesionado, sancionado o con menos del 50 % de titularidad).",
    "BORDALAS_LA_CARTERA":
        "La ronda compra a los que suben pujando para ganar (precio + 12 % por "
        "debajo de 1 M y + 4 % de 1 a 3 M, solo a 64 h o más de la jornada) y los "
        "AGUANTA mientras siguen subiendo, como Pollo17; el primer día que no suben "
        "los vende desde el 97 % de su valor, aunque pierda la prima. Cada compra "
        "cabe en el colchón (vendiéndolo todo al 92 % se empieza la jornada en "
        "positivo) y antes de cada jornada el cierre vende solo lo justo.",
    "BORDALAS_LA_PUERTA_A_PRECIO_DE_MERCADO":
        "La ronda también puja por los que venden otros managers, pero solo si "
        "piden su valor (como mucho un 2 % más), suben y juegan; la puja va a "
        "nombre del que lo vende y cada oferta se apunta para medir cuántas aceptan.",
    "BORDALAS_LA_MEJORA_DEL_ONCE":
        "En cada vuelta busca los cambios que más puntos suman al once (con deuda "
        "entre jornadas), puja por el que entra y vende al que sale cuando llega "
        "su relevo; en rojo, cambia caro por barato antes que jugar con 0.",
    "BORDALAS_EL_CALENDARIO_EN_LA_MEJORA":
        "La mejora del once mira las tres próximas jornadas, sin los partidos "
        "aplazados (en casa o fuera, y si el rival es duro: de los seis "
        "primeros de la tabla o de los cuatro con la plantilla más cara) y "
        "encoge a los de pocos partidos; es un desempate: nunca vende a uno "
        "mucho mejor por un calendario.",
    "BORDALAS_COMPRA_SOLO_SI_SUBE":
        "Para revender, solo compra jugadores cuyo precio está subiendo.",
    "BORDALAS_EL_ONCE_UNA_VEZ":
        "Calcula el mejor once una vez por vuelta y lo recuerda (más rápido).",
    "BORDALAS_LA_MEJORA_PUJA_FUERTE":
        "Cuando un fichaje mejora el once, puja más que el precio + 1 %: un 4 % "
        "más por cada punto por jornada que suma (hasta un 12 %), porque un "
        "punto por jornada vale más que lo que se paga de más.",
    "BORDALAS_LA_PRIMA_QUE_GANA":
        "Cuando la mejora del once ficha del Computer a uno que hoy sube y pide "
        "entre 1 y 8 M, en un cambio que suma medio punto por jornada o más, puja "
        "lo que pide más un 12 % redondeado a 9.900 (más un 18 % si el cambio suma "
        "1 punto por jornada o más), porque eso es lo que pagan los rivales cuando "
        "nos ganan la subasta. Solo a 64 h o más de la jornada y solo si, ganado el "
        "fichaje, la caja de la jornada no queda en rojo; si no, puja como siempre. "
        "Con la puja fuerte puesta, manda la prima donde toca la prima.",
    "BORDALAS_LA_ORDEN_MANDA_EN_EL_CAMBIO":
        "Cuando la orden del gestor ficha a un jugador por el que la mejora del "
        "once ya pujaba para un cambio y además vende a alguien por ese fichaje, "
        "manda la orden: la mejora suelta su cambio y ya no vende a nadie por ese "
        "fichaje (el que iba a salir por él ya no sale por eso); solo vende la "
        "orden, a quien ella diga, y la caja de la mejora no cuenta la venta que ya "
        "no hace. Si la orden ficha sin vender a nadie por él, el cambio sigue "
        "siendo de la mejora.",
    "BORDALAS_EL_CIERRE_DE_LA_JORNADA":
        "Desde 64 h antes de cada jornada elige el mejor once con el calendario "
        "y, si la caja no llega a 0, vende a los que sobran (nunca a un titular "
        "del once escrito) hasta quedar en positivo; publica a los que se pueden "
        "vender para que llegue la oferta del Computer.",
    "BORDALAS_EL_CIERRE_DEJA_EL_COLCHON":
        "El cierre de la jornada deja la caja en 1.000.000 o más al empezar la "
        "jornada, no solo en positivo (la regla de la casa): a menos de 40 h retira "
        "las pujas de la ronda y de los chollos y vende lo que falte hasta ese millón, "
        "también (con la cartera) a los de la ronda que estén en el once escrito si "
        "el banquillo no llega. Primero vende lo de siempre para llegar a 0 y el "
        "colchón se añade encima, sin quitar nunca esa venta. Malvender (aceptar "
        "menos del 90 % en las últimas 20 h) solo a los que hacen falta para no "
        "empezar en negativo, nunca solo por el colchón. Si algo falla con el "
        "colchón, el cierre de siempre (llegar a 0) sigue funcionando.",
    "BORDALAS_EL_MOTOR_VIEJO_SOLO_SI_SUBE":
        "El motor viejo (mejoras del once y especulación del tablero) solo puja por el que sube "
        "de verdad hoy, con la misma vara que la mejora: lo que bajaba el día de "
        "la puja dejó pérdidas.",
    "BORDALAS_UN_SOLO_COLCHON":
        "Con la cartera encendida, lo que puja el motor viejo (mejoras del once y "
        "especulación del tablero) tiene que caber en el mismo colchón que la "
        "ronda: saldo menos todas las pujas vivas más el 92 % de lo de la cartera. "
        "Lo suyo cuenta entero; si no cabe, no puja.",
    "BORDALAS_SIN_SUBASTA":
        "Apaga la subasta del reset del motor viejo (la cesta de reventa de las "
        "04:45 y 04:50): esa no puja. La ronda, la mejora, los chollos, el "
        "carril y el tablero de fichajes siguen pujando con lo suyo, y las "
        "ventas, el once y el cierre no cambian. Puesto el 31/10 para la semana "
        "de la J12: la cesta pujaba sin mirar el colchón ni lo cerca que está la "
        "jornada.",
    "BORDALAS_LA_SUBASTA_EN_EL_COLCHON":
        "La cesta del reset del motor viejo (04:45 y 04:50) solo puja si faltan "
        "40 h o más para la jornada (sin calendario, no puja), por jugadores que "
        "suben de verdad hoy (la subida mínima de su tramo, la misma vara que la "
        "mejora) y si cada puja, sumada a las de delante, cabe en el colchón de "
        "la casa: saldo menos todas las pujas vivas más el 92 % de lo de la "
        "cartera. Lo que no cabe no se puja; sin saldo en la foto, nada. Lo que "
        "puja lo ven en la misma vuelta la orden, los chollos y la ronda, y por "
        "el estado de la vuelta la mejora del once y el cierre lo cuentan en su "
        "caja: nadie gasta dos veces el mismo colchón. Lo que Biwenger rechaza "
        "no cuenta.",
    "BORDALAS_CESTA_SOLO_EL_SUELO":
        "La cesta del reset del motor viejo solo compra para revender jugadores "
        "de menos de 1.500.000 €: por encima perdía (9 operaciones, un millón "
        "perdido; por debajo, 8 de 8 en verde). Los fichajes no cambian.",
    "BORDALAS_EL_RELEVO_NO_SE_VENDE":
        "Cuando la mejora del once ha fichado a uno para que entre por otro (el "
        "que sale se vende para pagarlo), nadie vende al que entra mientras el "
        "que sale siga en la plantilla: ni el cierre de la jornada, ni el parte "
        "vende, ni el motor viejo, ni las ofertas de otros mánagers. Si se "
        "vendiera, la mejora deshace el cambio, el que sale se queda sin vender "
        "y la caja de la jornada puede quedar en rojo. Solo si a menos de 20 "
        "horas de la jornada aún falta dinero, el cierre lo vende como último "
        "recurso. Hecho el cambio (o con la mejora apagada), el que entró es "
        "uno más.",
    "BORDALAS_EL_PARTE_VENDE":
        "Vende a los suplentes que Biwenger da en duda o lesionados (caen un "
        "3-5 % en la semana): los publica a su valor y acepta la oferta del "
        "Computer desde el 95 %. Nunca a uno del once escrito (hacen falta el del "
        "panel y el de Biwenger), ni a un sancionado, ni a un fichaje que todavía "
        "no ha jugado una ronda con nosotros y nunca antes de 7 días (ni a uno sin "
        "fecha de fichaje: con el tablón atrasado, a nadie), ni a Yamal, "
        "ni a los protegidos o `conservar` del gestor, ni a los que vende la "
        "orden, ni a lo que aguanta la cartera, ni con una ronda jugándose. "
        "Sin la orden del gestor encendida y válida, a nadie.",
    "BORDALAS_LA_ROTACION":
        "Cambia a uno de la plantilla que lleva dos días sin subir por uno de su "
        "posición que sube en el Computer y puntúa lo mismo o más (como mucho 2 "
        "por semana y entre jornada y jornada, y solo si la caja aguanta). Al que "
        "sale lo vende cuando el otro ya ha llegado, desde el 99 % de su valor, y "
        "si era titular pone al nuevo en su sitio del once. Nunca con una ronda "
        "jugándose.",
    "BORDALAS_EL_INFORME_DE_LA_MANANA":
        "Cada mañana, después del reset, mira a todos los jugadores nuevos del "
        "mercado (del Computer y de los managers) y les pone dos notas: cuánto "
        "puede subir su precio en una semana y cuántos puntos haría en la próxima "
        "jornada (con lo que ha subido hoy, si vale menos de 1 M, si FutbolFantasy "
        "dice que vuelve, su titularidad y la prensa). Solo lo apunta en su libro "
        "y lo deja en los datos del panel, que todavía no lo pinta: todavía no "
        "decide ninguna puja.",
    "BORDALAS_EL_CALENDARIO_EN_EL_ONCE":
        "Al elegir el once mira el partido de la próxima ronda: si el rival es "
        "uno de los tres primeros de la tabla, le baja la nota (al defensa al "
        "65 %, al medio al 85 % y al delantero al 75 %; al portero no). Cuando el "
        "calendario sabe el partido, jugar en casa o fuera ya no cuenta, y contra "
        "los demás, o si su equipo no juega esa ronda, ni sube ni baja. Si no lo "
        "sabe (tabla de más de una semana, sin ronda por delante, equipo sin "
        "casar), ese jugador queda como hoy, con su +5 por jugar en casa.",
    "BORDALAS_EL_ONCE_SIN_LOS_QUE_SE_VAN":
        "El once que se escribe no alinea a quien se vende antes del cierre (la "
        "orden, la mejora o la rotación, con su relevo ya dentro) si hay "
        "otro de fiar que pueda jugar: sin duda, con pronóstico y con titularidad "
        "suficiente; nunca a costa de un Dios ni de la ronda de aplazados. Y si FF "
        "deja a dos del mismo puesto a 10 puntos o menos, decide Jornada Perfecta "
        "(de la jornada que toca y de menos de 12 h) cuando da al de dentro en "
        "duda o peor.",
    "BORDALAS_EL_ONCE_QUE_SE_PUEDE_ESCRIBIR":
        "El once que se escribe es siempre uno que se puede guardar: con alguien "
        "en duda, juega el mejor once sin dudosos de cualquier dibujo (un Dios en "
        "duda juega igual); si ningún dibujo se llena sin ellos, el que lleva "
        "menos dudosos. Así no se queda puesto el once viejo con un lesionado "
        "dentro.",
    "BORDALAS_EL_PROTEGIDO_NO_GASTA_LA_VUELTA":
        "Cuando un jugador está protegido por la orden del gestor, el autopilot "
        "viejo ya no propone renovar su publicación ni cobrar su oferta: la "
        "vuelta se la queda la siguiente (la renovación de otro jugador u otra "
        "acción). Y si aun así el escritor frena una renovación, la vuelta lo "
        "dice como es («bloqueada por la orden»): no gasta la escritura de la "
        "vuelta (pujar y las demás acciones pueden seguir escribiendo) ni la "
        "castiga como un fallo de Biwenger. Proteger sigue siendo no vender, no "
        "publicar y no renovar.",
    "BORDALAS_EL_ONCE_NO_SE_TOCA_EN_JUEGO":
        "Con una jornada en juego (del primer partido a 3 horas después del "
        "último) el monitor del once ya no guarda la alineación: lo que se "
        "guarda a mitad de jornada vale para los partidos que quedan de esa "
        "jornada, no para la siguiente. Se guarda al terminar. Si no se sabe el "
        "calendario, todo sigue como antes.",
    "BORDALAS_LAS_PRIMAS_MEDIDAS":
        "La cartera puja menos por encima del precio en el mercado del Computer: "
        "+6 % por los de menos de 1 M y +1 % por el resto (antes +12 % y +4 %). "
        "Repetidas las 123 subastas de jugadores que subian desde septiembre, "
        "pagar de mas por los disputados hace perder: con estas primas la "
        "cartera habria ganado unos 2 M mas en dos meses.",
    "BORDALAS_CUALQUIER_SUBIDA":
        "La cartera puja por cualquier jugador de menos de 3 M que suba, no solo "
        "por los que suben un minimo por tramo: es el tramo donde la liga gana "
        "dinero y los rivales se llevaron 32 de 40. De 3 M para arriba, como "
        "siempre. No compra si el reset que resuelve la puja cae dentro de una "
        "jornada partida (adelantados o aplazados); en una jornada entera, si. Y "
        "si la proxima jornada es partida o falta menos de 64 h, solo compra lo "
        "que paga la caja, sin contar con vender.",
    "BORDALAS_LA_RONDA_NO_PISA_EL_CIERRE":
        "La ronda mira cuando se RESUELVE su puja (el reset de las 07:00 siguiente), "
        "no cuando la pone: si ese reset cae a 64 h o menos del primer partido de la "
        "proxima jornada o fase (la ventana en la que el cierre cuadra la caja), "
        "solo puja si saldo menos todas las pujas vivas, lo ya pujado en la vuelta "
        "(por la ronda y, antes que ella, por el motor viejo, la cesta del reset, "
        "V10, el carril, la orden y los chollos, sin contar dos veces lo que ya "
        "esta en las pujas vivas) y esa puja deja la caja en lo que pide el cierre "
        "(1 M con el colchon puesto). Solo cubre las pujas que se resuelven "
        "dentro de esa ventana (Ruibal, 16/12): las que se resuelven antes de la ventana pujan igual "
        "aunque sean a credito (Guido, Isi y Ciss, por las que se vendio a Cabrera "
        "el 16/12); de esas se ocupan el colchon del cierre y los limites de la "
        "cartera. Sin calendario no puja; fuera de esa ventana, nada cambia.",
    "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA":
        "La ronda mira la puja rival que espera antes de pujar: con las subastas "
        "del Computer de jugadores parecidos (precio, cuanto suben, puntos por "
        "partido, posicion) estima la puja rival mas alta. Si con lo que la ronda "
        "pagaria hoy ganaria menos de 1 de cada 5, no puja y deja el credito libre "
        "(Castrin, Kochorashvili, Drkusic y Rudiger se perdieron muy por debajo); si "
        "puja, puja lo de siempre. Pujar menos que hoy va aparte, con su propio "
        "interruptor (la puja que baja). Por jugador nunca puja mas que hoy; como no "
        "puja a alguno, pueden caber jugadores que hoy frenan los topes. Los topes, "
        "el colchon y la caja son los mismos. Sin datos, la puja de siempre.",
    "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_BAJA_LA_PUJA":
        "Con la puja segun la segunda (o su sombra), la ronda tambien puja menos que "
        "hoy: si no se espera rival, lo minimo (precio + 1 % terminado en 9.900); si "
        "no, justo por encima de su p75, sin pasar de lo de hoy. Lo que propone "
        "termina siempre en 9.900 y nunca baja de lo que pide el Computer. Con las "
        "primas de ahora solo cambia algo por debajo de 1 M y a 64 h o mas de la "
        "jornada; por eso se mide aparte antes de encenderla. Sola no hace nada.",
    "BORDALAS_LA_PUJA_SEGUN_LA_SEGUNDA_EN_SOMBRA":
        "La puja segun la segunda, en sombra: la ronda estima la puja rival de cada "
        "candidato del Computer y apunta en su libro lo que habria hecho (no pujar "
        "o, con la puja que baja, pujar menos), pero puja lo de siempre: no cambia "
        "ninguna puja. Repite la vuelta con la regla, sin escribir nada, para "
        "apuntar a quien habria pujado de mas con el credito libre. Apunta tambien "
        "la vuelta en que cambia lo que espera de un jugador. Es la prueba antes de "
        "encender la puja segun la segunda: solo cuentan los candidatos que la ronda "
        "llego a pujar, y se enciende si no deja ni una subasta ganada con muestra "
        "suficiente; si una rama no se ha dado bastante, o hay compras que solo "
        "caben con la regla, la prueba avisa y no la da por buena.",
    "BORDALAS_LA_VEDA_DEL_APLAZADO":
        "Entre el final de una jornada y el aplazado de una jornada anterior (la J8 "
        "del miercoles 09/12), Pepe no guarda el once: en esa jornada aun puntua "
        "un jugador nuestro ya vendido (Unai Lopez) y un once nuevo podria "
        "quitarlo. Cuando acaba el aplazado, se guarda el de la siguiente.",
    "BORDALAS_EL_QUE_SE_QUEDA_SIN_DATO":
        "Cuando FF publica la alineacion confirmada, el que no sale en ella queda "
        "al 0 % (no sin dato) y en el once que se escribe no cuenta con que salga "
        "del banquillo: no se mete a un suplente confirmado (Cabrera, 04/12). Y un "
        "titular nuestro del once, sano, que en una vuelta se queda sin dato de FF "
        "conserva su ultimo dato de ese dia en vez de caerse del once (nunca con la "
        "confirmada de la jornada).",
    "BORDALAS_EL_CERO_DE_FF":
        "En el once que se escribe, a quien FutbolFantasy da un 0 % exacto de ser "
        "titular se le cuenta un 5 % de jugar (lo medido: 5,1 % de 272), no el "
        "50-70 % que la tabla de su escalon le daba por salir del banquillo. Asi "
        "un suplente confirmado no le quita el sitio a otro al 40 % (Cabrera, "
        "04/12). Solo si la pagina de FF es de la jornada que se alinea: el 0 % "
        "de otra jornada (la confirmada de la anterior, un aplazado, la Copa) o "
        "sin jornada legible sigue como estaba. Ventas, valoracion y cierre "
        "siguen como estaban.",
    "BORDALAS_LA_FOTO_CON_LA_JORNADA":
        "La foto de FutbolFantasy de cada mañana guarda tambien de que jornada era "
        "la pagina de cada equipo (y si era la alineacion confirmada o la posible, "
        "y lo que leia el once cuando su ficha no dice lo mismo), "
        "para poder medir en puntos lo que cambia en el once el 0 % de FF (solo "
        "cuenta el de una pagina de la jornada que se alinea). Solo apunta: no toca "
        "el once, ni puja, ni vende.",
    "BORDALAS_EL_ONCE_SIN_FACTOR_DE_LINEA":
        "En el once que se escribe, la vara va sin el factor de linea (defensas "
        "x0,79, medios x1,15), que contaba la posicion dos veces: los puntos por "
        "partido ya la llevan. Solo en el once; lo demas sigue igual.",
    "BORDALAS_EL_ONCE_PESA_LA_TITULARIDAD":
        "En el once que se escribe pesa mas que FutbolFantasy lo de titular: lo "
        "que se espera de cada jugador se multiplica por la raiz de su "
        "probabilidad (95 % x0,97; 80 % x0,89; 40 % x0,63). Hasta ahora un Clave "
        "al 40 % contaba con un 50 % de entrar desde el banquillo como si fuera "
        "un partido entero y le quitaba el sitio a uno al 80 % (Cabrera por Javi, "
        "15/12). Un 0 % de esta jornada cuenta como el 5 % que juega (EL CERO "
        "DE FF) y nadie por encima del 0 % pesa menos que el, asi que no "
        "adelanta a un suplente al 5 %; uno de una pagina vieja pesa tambien "
        "como un 5 %, con lo suyo (sin EL CERO, como 0): no adelanta a nadie "
        "de los suyos al 40 % y frente a un 0 % de esta jornada va donde iba. "
        "Ventas, valoracion y cierre siguen como estaban.",
    "BORDALAS_EL_ONCE_SE_APUNTA_DESPUES":
        "El libro de onces apunta el once de la ultima vuelta antes del primer "
        "partido, con la hora de Madrid: hasta ahora leia la hora de la foto como "
        "UTC, iba una hora adelantado y apuntaba el de la vuelta anterior (J15: el "
        "5-3-2 con Cabrera en vez del 4-4-2 con Ramon). Si una vuelta posterior, "
        "aun antes del saque, ve otro once en Biwenger, lo reescribe.",
    "BORDALAS_LA_CAJA_DE_LA_VUELTA":
        "Al empezar cada vuelta, Pepe abre un solo libro de caja con el saldo, las "
        "pujas vivas, los cobros y los plazos (el primer partido de cada ronda; un "
        "partido suelto de una jornada ya empezada, como la J8 del miercoles, no es "
        "plazo, pero se marca para medirlo). Todos los pasos de la vuelta apuntan en "
        "el sus reservas y resultados. Solo apunta: no decide nada.",
    "BORDALAS_LA_VUELTA_CON_TURNO":
        "Cada puja, venta publicada, oferta aceptada, cancelacion u once que se envia "
        "a Biwenger queda apuntada con el motor que la mando y su resultado. En una "
        "puja se apunta ademas si dejaria la caja del proximo plazo por debajo de 1 M "
        "(lo que bloquearia), pero no se frena nada: es la semana en sombra.",
    "BORDALAS_LAS_ALARMAS":
        "El panel pone arriba del todo, en INICIO, lo que pide criterio: uno del once "
        "guardado que no va a jugar o que esta en duda o por debajo del 50 % de titular, "
        "uno de la plantilla lesionado, en duda o sancionado, una puja viva por uno que "
        "no esta ok, la caja peor por debajo de 1 M a menos de 64 h del proximo plazo "
        "(el primer partido de cada ronda y cada fase de una ronda partida), un portero o "
        "medio del Computer que cumple el criterio del hito 2 y una plantilla de menos de "
        "14 sanos o sin recambio. Con una ronda en juego no pide cambiar el once: lo "
        "dice como informacion («el once no se toca»). Avisa tambien cuando Jornada "
        "Perfecta da en duda, lesionado o sancionado a uno nuestro, a uno de «fichar» o "
        "a uno con puja viva y Biwenger aun no; si algo no se puede mirar, lo dice; y "
        "guarda desde cuando esta cada alarma. Lo de Jornada Perfecta solo funciona con "
        "EL ADELANTO DE JP encendido a la vez, que es quien lee su pagina: sin el, sale "
        "en cada vuelta un aviso de que no se pudo mirar. Solo avisa: no puja, no vende "
        "y no toca el once.",
    "BORDALAS_EL_XP_CALIBRADO":
        "Todavia nada: es el xP medido con puntos reales (puntos por partido "
        "encogidos hacia su posicion, por la probabilidad medida de jugar segun el "
        "% de FF, menos contra los cuatro grandes y con el nivel al 100 % de lo "
        "real). Aun no lo usa ni la mejora ni el once; cuando se cablee, la mejora "
        "valorara los cambios con el.",
    "BORDALAS_EL_ADELANTO_JP":
        "Una vez por vuelta Pepe lee la pagina de mercado de Jornada Perfecta, que "
        "da el estado medico antes que Biwenger (el 05/12 tenia a Boye en duda con "
        "Biwenger en ok), y apunta cada jugador nuestro, objetivo o del mercado en "
        "el que no coinciden, y cuando Biwenger lo alcanza, para medir cuantas horas "
        "se adelanta. Las divergencias van en el status.json (adelanto_jp) para las "
        "alarmas y los agentes. Solo observa: no toca el once, ni puja, ni vende.",
    "BORDALAS_LA_CAJA_VE_LA_ORDEN":
        "Cuando la orden del gestor puja por un fichaje que pagan sus propias "
        "ventas (las que hara antes de la jornada, con la oferta del Computer que "
        "llega a su suelo), el cierre de la jornada ya no cuenta esa puja como un "
        "agujero y no vende a otros jugadores para pagarla (el 09/12 iba a vender a "
        "Boye para pagar a Pepelu, que ya pagaban Remiro y Dani Lorenzo). Y la ronda "
        "de la mañana ve la puja que la orden acaba de poner en la misma vuelta, "
        "asi que no puja por otro con ese dinero.",
    "BORDALAS_EL_LIBRO_DE_PUJAS_LIMPIO":
        "El libro de pujas cuenta una sola vez cada puja (si se vuelve a pujar "
        "por el mismo jugador en el mismo mercado, cuenta la ultima) y aparta "
        "como canceladas las que retiramos nosotros antes del reset (la orden, la "
        "revision de pujas, la ronda o a mano, como Tarrega, Fortuño u Otorbi): ya "
        "no salen como perdidas ni entran en el «nos ganan por». Lo dice el tablon "
        "del reset cuando lo sabe y, si no, la vuelta que ya no ve la puja viva. "
        "Solo cambia lo que cuentan el panel, el log y el status.json: no puja ni "
        "vende.",
    "BORDALAS_LOS_LIBROS_LIMPIOS":
        "Los libros guardan lo que paso en Biwenger. En el de pujas, una puja "
        "que se retiro antes del reset (como Ruibal el 16/12, que la orden paso a "
        "no pujar) queda como cancelada: ni ganada ni perdida, fuera del "
        "porcentaje de acierto y del «nos ganan por»; y el importe es el que "
        "Biwenger tiene registrado (el de la puja viva o el del tablon), no el que "
        "quiso pujar el codigo. En el de posiciones, la que se vendio se cierra "
        "con su venta del tablon (Cabrera, vendido el 16/12) y su beneficio "
        "realizado, y los viajes de compra y reventa del mismo jugador salen por "
        "separado. Lo leen la calibracion de la puja del gestor y la sombra de "
        "V10.6, que propone las salidas. No puja ni vende.",
    "BORDALAS_LA_MEJORA_NUEVA_EN_SOMBRA":
        "En cada vuelta, la mejora nueva mira el mercado del Computer y apunta que "
        "cambios haria (comprar a quien cumpla el criterio del plan, sobre todo "
        "porteros y medios, y vender al titular que sustituye), cuanto pujaria y con que "
        "probabilidad de ganar, sin dejar la caja en rojo al empezar ninguna ronda "
        "ni fase (como el aplazado de un miercoles) ni por debajo de 1 M al primer "
        "partido, y contando la venta del sustituido solo desde que el Computer la "
        "paga a las 07:00. Solo apunta: no puja ni vende nada en Biwenger.",
    "BORDALAS_EL_LIBRO_DE_LA_RONDA":
        "La cartera apunta, una vez al dia y cada vez que puja, que freno dejo "
        "fuera a cada jugador del mercado (o cuanto se pujo). Solo anota: sirve "
        "para saber por que se escapan pujas que las reglas permitian.",
    "BORDALAS_LA_ORDEN_EN_LOS_MANAGERS":
        "Cuando otro manager hace una oferta por un jugador que la orden del "
        "gestor manda conservar o proteger, Pepe ya no la acepta ni le contesta "
        "con una contraoferta (si el rival acepta la contraoferta, también es "
        "vender): la deja pasar y, si hay otra oferta de un manager que sí se "
        "puede contestar, contesta a esa. Vale también para la oferta que pide "
        "varios jugadores a la vez: si uno de ellos es de la orden, no se "
        "contesta (aceptarla los vendería a todos). La vuelta lo dice "
        "(«Bloqueada por la orden», con el jugador y la oferta) y, si aun así "
        "una llegara a la escritura, se frena antes de enviar nada a Biwenger. "
        "Con la orden del gestor apagada o caducada, todo como siempre.",
    "BORDALAS_LA_ORDEN_EN_EL_ESCRITOR":
        "Justo antes de enviar a Biwenger aceptar una oferta o contraofertar, "
        "Pepe vuelve a leer la oferta y mira todos los jugadores que pide: si "
        "alguno está en proteger de la orden del gestor (o es su fichaje), ni se "
        "acepta ni se contesta, venga de quien venga; si alguno está en "
        "conservar, nunca se contraoferta y no se acepta la de otro manager (la "
        "del Computer sí: es como se venden de verdad los que la orden, la "
        "mejora, el cierre o la rotación deciden vender). Frenada, no se envía "
        "nada: el motor viejo y Competitive no la cuentan como escritura, pero "
        "la vuelven a intentar la vuelta siguiente. Y una contraoferta viva de "
        "Pepe por uno de la orden se retira en vez de subirla (si el rival la "
        "acepta, es vender). Si no puede leer la oferta, se envía como siempre. "
        "Con la orden del gestor apagada o caducada, todo como siempre.",
    "BORDALAS_LA_RONDA_SOLO_LO_QUE_PAGA":
        "La ronda solo puja por un jugador del Computer si pide menos de 1 M, "
        "su precio sube hoy un 2 % o más y faltan 64 h o más para la jornada, "
        "y entonces puja su precio + 12 % o algo más (redondeado a 9.900); a los de los "
        "managers y la venta de lo comprado, igual que antes.",
    "BORDALAS_JORNADAS_POR_SU_FECHA":
        "Cuenta las jornadas por la fecha de los partidos, no por Biwenger.",
    "BORDALAS_LA_MONEDA_DE_LA_LIGA":
        "Usa el dinero real de la liga (saldo y reparto) en sus cuentas.",
    "BORDALAS_LA_ORDEN_DEL_GESTOR":
        "Cumple las órdenes concretas del gestor (hoy: ir a por Roberto "
        "Fernández y vender para pagarlo, sin tocar el once).",
    "BORDALAS_REJA_CON_TOLERANCIA":
        "No cuenta dos veces las ventas que Biwenger repite en el tablón "
        "(así la caja de los rivales cuadra).",
    "BORDALAS_REVENTA_SOLO_SI_JUEGA":
        "En la subasta de las 07:00 solo compra para revender a quien va a jugar.",
    "BORDALAS_REVENTA_SOLO_SI_JUEGA_EN_EL_CARRIL":
        "Durante el día, lo mismo: solo compra para revender a quien va a jugar.",
    "BORDALAS_V10_CUENTA_LO_PUJADO":
        "La compra especulativa de V10 cuenta lo que ya está pujado: su caja es "
        "el saldo menos todas las pujas vivas, y no cuenta como dinero por cobrar "
        "las ofertas por jugadores que la orden del gestor protege o manda "
        "conservar, ni las de Yamal. Y no puja nunca si, ganándolo todo, el "
        "saldo menos las pujas vivas menos esa puja, más lo que de verdad se "
        "puede cobrar antes de la jornada, quedaría en negativo, ni si la orden "
        "está encendida y no se puede leer.",
    "BORDALAS_LA_HUCHA":
        "Guarda dinero para un fichaje grande (config/la_hucha.json, hoy Raphinha). "
        "Lo apartado es el saldo menos las pujas vivas, hasta el objetivo. Nadie "
        "puja con ese dinero: ni la mejora, ni la ronda, ni los chollos, ni el "
        "carril, ni la rotación, ni el motor viejo. Solo pasan los cambios que se "
        "pagan solos (vender uno para comprar otro) y la orden del gestor cuando "
        "ficha a ese jugador. El día que ese jugador sale al mercado, solo puja la "
        "orden por él: nadie más baja la puja máxima. No vende a nadie: el cierre y "
        "la solvencia siguen viendo el saldo de verdad.",
    "BORDALAS_REVISA_LAS_PUJAS_VIVAS":
        "Antes de las 07:00 retira las pujas por jugadores que se han lesionado.",
    "BORDALAS_SOLVENCIA_POR_SU_PLAZO":
        "Vigila que el saldo esté en positivo antes de que empiece la jornada.",
    "BORDALAS_SIN_CARRIL":
        "Apaga el carril de la rendija: ya no puja para revender (RENDIJA) ni "
        "apunta nada en sus libros. Las pujas ya puestas y los viajes abiertos "
        "no se tocan, y el panel lo enseña como APAGADA. Solo apaga el carril: "
        "las demás que pujan van cada una con su propio interruptor.",
    "BORDALAS_SIN_COMPRA_V10":
        "V10 deja de comprar y de publicar por su cuenta: el BUY de V10 se "
        "calcula sin pujar (solo se ve en el panel) y la salida de V10.6 ya no "
        "pone a nadie a la venta. Sigue retirando nuestras contraofertas vivas "
        "sobre los jugadores que no se venden (CANCEL_COUNTER), y la subida de "
        "una contraoferta (RAISE_COUNTER) no cambia.",
    "BORDALAS_LA_FASE_DE_LA_J23":
        "La J23 se jugo en parte el 02/12 y los otros ocho partidos (febrero) son "
        "una fase aparte que Biwenger puntua con nuestro once del 02/12, como el "
        "Rayo-Athletic de la J8 (los vendidos puntuan). Pepe la trata como el "
        "aplazado de la J8: la caja tiene que estar en positivo a su primer "
        "partido, no guarda el once en la semana antes de la fase, y el once y "
        "las ventas del cierre se piensan para la J24, no para esos ocho "
        "partidos. Igual con cualquier jornada que la liga parta asi desde el "
        "01/12, pero solo una vez jugada su primera parte: antes, nada cambia.",
    "BORDALAS_CONSERVAR_SE_RESPETA":
        "Los de conservar de la orden del gestor ya no se venden sin aviso: la "
        "liquidez del motor viejo no los publica ni elige cobrar su oferta, y "
        "justo antes de aceptar una oferta Pepe la vuelve a leer y no acepta "
        "ninguna que pida a uno de conservar, tampoco la del Computer. Solo "
        "pueden venderlos la propia orden (vender si ficha y los viajes, el "
        "canal tras el aviso) y el cierre de la jornada, que vende en dos "
        "pasadas: primero solo a los que no son de conservar, y a uno de "
        "conservar solo si aun así faltara para no empezar la jornada en "
        "negativo, el mínimo que haga falta (los del banquillo y, si no "
        "bastan, el de la cartera de la ronda que esté en el once), y nunca a "
        "40 horas o más del primer partido, ni para el colchón de un millón, ni "
        "a un titular del once que pueda jugar y no sea de la cartera. La ronda "
        "y los chollos dejan de publicar y vender a los de conservar de su libro "
        "(el resto, como siempre) y la ronda ya no puja contando con su venta, y "
        "la mejora del once y la rotación no eligen a uno de conservar como el "
        "que sale. Renovar lo que ya está publicado no cambia, ni nada de "
        "proteger: retirar las publicaciones ya hechas de los de conservar lo "
        "hace el dueño a mano, y es opcional. Si no puede leer la oferta, se "
        "acepta como siempre. Con la orden del gestor apagada o caducada, todo "
        "como siempre.",
    "BORDALAS_EL_MOTOR_VIEJO_MIRA_EL_PLAZO":
        "El motor viejo ya no vende por buen precio en pleno parón. Al aceptar "
        "una oferta (ACCEPT_RECOVERY_OFFER), la guarda que mira si vender a uno "
        "deja su puesto sin el mínimo para alinear no cuenta al sancionado ni "
        "al lesionado, que no juegan el próximo partido (el 25/12 contó a Abde, "
        "sancionado, y vendió a Marc Santos con tres defensas sanos para la "
        "J18); vender a uno de esos se frena solo si ya se frenaba antes. Con "
        "la caja en rojo (saldo, o saldo menos pujas vivas, por debajo de cero) "
        "esa guarda cuenta a todos, como siempre: empezar la jornada en rojo "
        "cuesta el once entero, un hueco solo un jugador. Y "
        "solo acepta una oferta (vende) si falta caja para el primer partido "
        "de la próxima jornada (saldo menos pujas vivas por debajo del colchón "
        "de un millón, la cuenta del reloj de la caja) o si quedan 64 horas o "
        "menos para ese partido; si no, esa vuelta no vende y lo apunta "
        "(«EN_EL_PARON_SIN_FALTA_DE_CAJA»), y la escritura queda para lo "
        "siguiente que tenga que hacer. Si no puede hacer la cuenta de la caja, "
        "acepta como siempre; si no sabe la fecha de ese partido y no falta "
        "caja, no vende por precio («SIN_PLAZO_SIN_FALTA_DE_CAJA»). Las otras "
        "guardas de puesto del motor viejo (la "
        "de poner a la venta por liquidez y la de aceptar antes de que caduque) "
        "siguen contando a todos. No cambia el cierre, la orden ni la ronda, "
        "que venden por su cuenta.",
    "BORDALAS_FF_SE_VE_SI_FALLA":
        "Que se vea si FutbolFantasy falla (el 22/12 cambió su HTML y se decidió "
        "cinco días con el pronóstico viejo sin que nadie lo viera): una página de "
        "equipo que llega sin ni una fila cuenta como error; nunca se escribe como "
        "REFRESHED un tablero de 0 jugadores (sale VACIO); el parte de la vuelta "
        "(log y registro) y el panel avisan si el tablero tiene más de 24 h (solo "
        "avisan, se sigue usando); los estados "
        "de FF con apercibido se leen (1 disponible y 31 tocado, que pueden jugar; "
        "41 duda y 51 lesionado, que no), cuando hasta hoy salían sin clasificar y "
        "como que no podían jugar; y FF se baja como mucho una vez cada 55 minutos, "
        "salvo en las 2 horas antes del primer partido de una ronda (alineaciones "
        "confirmadas), donde se baja como siempre. Con esto, además, el fichero "
        "del tablero apunta el aviso cuando se cae al de antes. El aviso en el "
        "log, en el registro de la vuelta y en el panel va siempre, con o sin "
        "esto.",
    "BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA":
        "Si una vuelta se cae (desde el 30/12 Biwenger no deja entrar a Pepe: 403 "
        "al iniciar sesión), el panel ya no se queda congelado sin avisar: arriba "
        "del todo, en rojo, «La vuelta de las HH:MM no pudo entrar en Biwenger "
        "(HTTP 403). Los datos son de la última vuelta buena, HH:MM.», con las "
        "entradas del gestor de ahora, y se sube a Cloudflare igual. Apunta desde "
        "cuándo falla y cuántas vueltas seguidas, y lo pone en ok la primera vez "
        "que entra de verdad (sesión, cuenta y liga). No intenta entrar en "
        "Biwenger de otra forma: solo hace que se vea. "
        "No puja, no vende y no toca el once.",
    "BORDALAS_UN_SOLO_LOGIN":
        "En la parte principal de la vuelta (V10), Pepe entra en Biwenger una sola "
        "vez: cada escritor (pujar, vender, el once, la racha...) usa la sesión que "
        "ya abrieron los colectores en vez de abrir la suya con su propio inicio de "
        "sesión (el 30/12 Biwenger le cerró la puerta 21 horas con un 403). Los "
        "pasos que van aparte (el panel y, si escriben, la mejora del once, el "
        "cierre, el parte y la rotación) siguen entrando una vez cada uno. Si "
        "Biwenger contesta 403 a cualquier cosa, Pepe deja de llamarle en lo que "
        "queda de ese paso, a la primera y sin reintentos, y lo dice en una línea "
        "(«Biwenger frena: HTTP 403 ...»), sin credenciales. Un 429 no frena a la "
        "primera: espera un poco (lo que pida Biwenger, como mucho 5 segundos; si "
        "no dice nada, 1) y repite esa misma petición una vez; solo si vuelve el "
        "429, frena igual («Biwenger frena: HTTP 429 ...»). Sin esto aguanta más "
        "(cuatro reintentos en 15 segundos): sin aviso de Biwenger, un 429 que "
        "dura más de 1 segundo (con aviso, hasta 5) frena aquí y sin esto no. "
        "Con el freno de un 429 la vuelta se retira como siempre que Biwenger "
        "pide parar, en verde, y los pasos de después vuelven a entrar cada uno; "
        "si el freno de un 429 le cae al panel (cada paso es su propio proceso), "
        "el panel no se cae: sale con el tablón ya guardado y la foto, sin "
        "escribir datos rotos (si no hay un estudio de los rivales bueno "
        "guardado, el que enseña esa vuelta va marcado como hecho con el freno, "
        "no como un dato), y la nota «Biwenger frena: ...» va en el estado "
        "del panel y en el registro de GitHub (la web del panel no la pinta); "
        "la mejora, el cierre, el parte y la rotación fallan sin parar la "
        "vuelta, como ya pasaba. El freno de un 403 no se aparta: la vuelta "
        "acaba en rojo, como cuando no deja entrar, corre el paso «El panel si "
        "cae la vuelta» (avisa si su interruptor está puesto) y los pasos de "
        "después no corren. Cualquier 403 para también el panel: si cae al "
        "entrar (el login o la cuenta), en el tablón o en lo que va con él (la "
        "lista de managers, los perfiles, también el propio, las finanzas), el "
        "panel se cae ahí mismo, sin escribir su estado; solo un 403 dentro de la "
        "lectura del saldo fresco (el mercado, o el login de nuevo tras un 401 "
        "ahí) deja que el panel escriba su estado con la nota y "
        "después salga con error. Un 429 dos veces no lo para: sale en verde. "
        "Con el panel en rojo GitHub se salta los pasos de después (menos los "
        "que corren siempre: guardar los libros, que sí sube a git los de esa "
        "vuelta, podar el estado y subir el registro de diagnóstico): la "
        "mejora, el cierre, el parte y la rotación (para que nadie vuelva a "
        "entrar tras un «no»), pero también el informe de la mañana y la "
        "subida del panel a Cloudflare, así que el dueño ve la última vuelta "
        "buena sin ningún aviso; «El panel si cae la vuelta» tampoco corre (va "
        "antes del panel), la caché del estado de esa vuelta no se guarda "
        "(aunque la vuelta haya pujado o vendido) y la nota solo queda en el "
        "registro de GitHub y, si el panel llegó a escribir su estado, en el "
        "artefacto de diagnóstico. Si la "
        "orden del gestor iba a cambiar una puja viva por otra nueva y el freno "
        "ya está puesto, o si no consigue cancelar la vieja, la vieja sigue viva "
        "y queda apuntado por qué; si la vieja ya estaba cancelada (o ya no "
        "existía) y la nueva no entra porque Biwenger frena (403 o 429), queda "
        "apuntado que el jugador se queda sin puja hasta la vuelta siguiente. "
        "Si la sesión caduca a mitad de "
        "vuelta (401), entra otra vez una sola vez y repite la lectura, nunca una "
        "escritura. Al final dice «Logins en esta vuelta: N». No cambia qué se "
        "compra, qué se vende ni el once, ni el ensayo ni el modo seguro.",
    "BORDALAS_LA_ORDEN_OFERTA_A_MANAGERS":
        "La orden del gestor puede hacer ofertas a un manager, no solo pujar al "
        "Computer: una línea de fichar con «vendedor» (el id del manager) y, si "
        "se quiere, «hasta» (la fecha en que se retira). Si ese manager vende al "
        "jugador en el mercado de la vuelta, Pepe le hace la oferta (una "
        "escritura por jugador y vuelta; si ya hay una nuestra igual o mayor, "
        "nada; para subirla, retira la vieja y pone la nueva en la vuelta "
        "siguiente). Solo sale si la paga la caja propia: saldo menos todas las "
        "pujas y ofertas vivas, menos lo que la orden puja al Computer en la "
        "misma vuelta, menos un millón de colchón; lo que cobraría "
        "vender_si_ficha no cuenta, porque un manager puede aceptar cualquier "
        "día. Cada vuelta vuelve a mirar la caja de la oferta viva y la retira "
        "si ya no la paga. La retira sola a 64 horas o menos del primer partido "
        "de la próxima jornada (o sin calendario), al pasar el «hasta», si ese "
        "manager deja de venderlo, si el jugador cae lesionado, en duda o "
        "sancionado, si entra en no_pujar, si el gestor borra su línea, si la "
        "orden caduca o no se puede leer, o si se apaga la orden. Apunta las "
        "ofertas que pone en data/trading/las_ofertas_a_managers.json: si el "
        "manager rechaza una, no se la vuelve a mandar cada hora (LA_RECHAZO); "
        "para volver, hay que subir la puja. A los de «sin_rescate» (Pollo17 y "
        "Luismi_Haz) no les oferta si su caja está en rojo o no se sabe "
        "(SIN_RESCATE). Si una línea no se puede cumplir deja un NADA con el "
        "motivo (NO_ESTA_EN_EL_MERCADO, LO_VENDE_OTRO_MANAGER, "
        "LO_VENDE_UN_MANAGER...). La oferta viva ya cuenta como puja viva en la "
        "caja, la solvencia, la ronda y el cierre, porque Biwenger la pone con "
        "las nuestras. OJO: un «vendedor», «hasta» o «sin_rescate» mal escrito "
        "invalida la orden entera, como un fichaje mal escrito, y mientras "
        "proteger, conservar y no_pujar no valen. MARCHA ATRÁS: antes de quitar "
        "este interruptor, borrar de la orden las líneas con vendedor (o poner "
        "esos jugadores en no_pujar) y dejar pasar una vuelta, para que retire "
        "sus ofertas; quitado, nadie las vigila. No elige a quién comprar ni "
        "cuánto: lo escribe el gestor.",
    "BORDALAS_LA_ALARMA_DE_LA_RACHA":
        "La racha diaria paga 250.000 € cada 5 días y se pierde si pasa un día "
        "entero sin entrar en Biwenger (el 30/12 Pepe estuvo casi 22 h sin poder "
        "entrar). Con esto, el panel avisa arriba del todo, en rojo, «Pepe lleva N h "
        "sin entrar en Biwenger» desde las 18 h, con el día en que tiene que entrar "
        "para no perderla, y «El cobro de la racha de hoy no se ha hecho» si tocaba "
        "y no consta, para canjearla a mano. Ojo: cuando Biwenger no deja entrar "
        "(un 403) la vuelta se cae y el panel de siempre no se monta, así que el "
        "aviso de las horas sin entrar solo sale si también está encendido el panel "
        "que se sube cuando la vuelta se cae (EL_PANEL_SI_CAE_LA_VUELTA). Con solo "
        "este, sale únicamente en las vueltas en que Biwenger contesta «demasiadas "
        "peticiones» (un 429) y el panel se monta con la foto vieja. Con "
        "UN_SOLO_LOGIN, un 403 tras entrar no se ve como entrada: si Biwenger corta "
        "la vuelta después de un inicio de sesión bueno, la última vuelta no deja su "
        "estado y la alarma no ve ese inicio de sesión ni un cobro de la racha hecho "
        "antes del corte, así que en el panel caído puede adelantar el día para no "
        "perder la racha o decir que el cobro no se ha hecho cuando sí se hizo (hay "
        "que mirarlo en la app). Solo lee lo que "
        "ya está apuntado (la foto del panel, el tablón, la última vuelta): no pide "
        "nada a Biwenger, no cobra, no puja, no vende y no toca el once.",
    "BORDALAS_EL_MARCADOR_DE_LA_REMONTADA":
        "En el panel, una tarjeta con dónde estamos en la remontada de la "
        "estrategia: «A X de Pollo · P(1.º) Y % · P(top 2) Z % · Modo: ...». "
        "Saca los puntos y la distancia al 1.º y al 2.º del marcador, la media "
        "de las últimas 8 jornadas enteras de cada uno, las jornadas que "
        "quedan (del calendario), la ventaja estimada de la parte 2 de la J23 "
        "(el 07/02 puntúa el once del 02/12, los vendidos también; la de los "
        "rivales es una estimación), P(1.º) y P(top 2) de un Monte Carlo con "
        "semilla fija (siempre lo mismo con los mismos datos) y el modo que "
        "toca según los hitos (J22, J28 y J33). Solo lee ficheros del disco: "
        "no llama a Biwenger, no puja, no vende y no toca el once.",
}


# EL PANEL DEL GESTOR (04/12/2026). El dueno: «Todo al panel web.
# Consume el minimo de tokens». Los agentes apuntan en
# docs/EL-PANEL-DEL-GESTOR.json (scripts/apuntar_en_el_panel.py) y el
# panel lo pinta arriba en Inicio. Solo vista.
PANEL_DEL_GESTOR = Path(__file__).resolve().parents[2] / "docs" / "EL-PANEL-DEL-GESTOR.json"


def el_parte_del_gestor(ruta=None, n: int = 20) -> dict:
    """`{"ok", "entradas": [{"fecha", "tipo", "titulo", "texto"}], "n"}`,
    lo mas reciente primero. Nunca lanza."""

    try:
        import json as _json

        datos = _json.loads(Path(ruta or PANEL_DEL_GESTOR).read_text(encoding="utf-8"))
        entradas = [e for e in (datos.get("entradas") or []) if isinstance(e, dict)]
        entradas = [{k: e.get(k) for k in ("fecha", "tipo", "titulo", "texto")} for e in entradas]
        entradas.sort(key=lambda e: str(e.get("fecha") or ""), reverse=True)
        return {"ok": True, "entradas": entradas[:n], "n": len(entradas[:n])}
    except Exception as error:                      # noqa: BLE001
        return {"ok": False, "entradas": [], "n": 0,
                "error": f"{type(error).__name__}: {error}"}


def las_reglas_encendidas() -> dict:
    """`{"ok", "reglas": [{"nombre", "que_hace"}], "n"}`. Nunca lanza."""

    try:
        from src.analysis.los_interruptores_de_produccion import (
            los_de_produccion,
        )

        prod = los_de_produccion()
        reglas = [
            {"nombre": n, "que_hace": QUE_HACE.get(n) or n}
            for n in prod.get("interruptores") or []
            if n != "BORDALAS_ENSAYO"
        ]
        return {"ok": bool(prod.get("ok")), "reglas": reglas, "n": len(reglas)}

    except Exception as error:                      # noqa: BLE001
        return {"ok": False, "reglas": [], "n": 0,
                "error": f"{type(error).__name__}: {error}"}


# ============================================================
# LA ORDEN DEL GESTOR, PARA EL PANEL (30/09/2026)
# ============================================================

def la_orden_para_el_panel() -> dict:
    """
    La orden viva en frases: a por quien va Pepe, a quien vende para
    pagarlo, a quien protege. `{"viva", "motivo", "caduca", "fichar",
    "vender", "proteger", "conservar", "no_pujar"}`. Nunca lanza.
    """

    try:
        from datetime import datetime, timezone

        from src.actions.la_orden_del_gestor import (
            activa, leer_la_orden, validar,
        )

        orden = leer_la_orden()
        invalida = validar(orden, datetime.now(timezone.utc)) if orden else "SIN_ORDEN"
        venta = (orden or {}).get("vender_si_ficha") or {}

        def nombres(lista):
            return [x.get("nombre") for x in lista or [] if x.get("nombre")]

        return {
            "viva": bool(activa() and not invalida),
            "estado": "VIVA" if activa() and not invalida else (invalida or "APAGADA"),
            "caduca": (orden or {}).get("caduca"),
            "fichar": [
                {"nombre": f.get("nombre"), "puja": f.get("puja")}
                for f in (orden or {}).get("fichar") or []
            ],
            "vender": [
                {
                    "nombre": j.get("nombre"),
                    "suelo": j.get("suelo"),
                    "ultimo_recurso": bool(j.get("desde")),
                    "desde": j.get("desde"),
                }
                for j in venta.get("jugadores") or []
            ],
            "proteger": nombres((orden or {}).get("proteger")),
            "conservar": nombres((orden or {}).get("conservar")),
            "no_pujar": nombres((orden or {}).get("no_pujar")),
            "viajes": {
                "hasta": ((orden or {}).get("viajes") or {}).get("hasta"),
                "tope_por_viaje": ((orden or {}).get("viajes") or {}).get("tope_por_viaje"),
                "tope_total": ((orden or {}).get("viajes") or {}).get("tope_total"),
                "candidatos": [
                    {"nombre": c.get("nombre"), "puja": c.get("puja")}
                    for c in ((orden or {}).get("viajes") or {}).get("candidatos") or []
                ],
            },
            "hoja_de_ruta": (orden or {}).get("hoja_de_ruta"),
        }

    except Exception as error:                      # noqa: BLE001
        return {"viva": False, "estado": f"ERROR: {type(error).__name__}"}
