"""
LA ALARMA DE LA RACHA (31/12/2026, V8).

POR QUE EXISTE

    Biwenger paga 250.000 € a quien entra cinco dias seguidos y pulsa
    «Canjear». Pepe la cobra solo desde el 01/10 (`src/actions/la_racha.py`,
    con `BORDALAS_COBRA_LA_RACHA` encendido): en el tablon de la liga constan
    23 cobros suyos (5,75 M), el ultimo el mie 30/12 a las 00:17 de Madrid, y
    desde el 01/10 todos van cada 120 h justas, en la primera vuelta despues
    de la medianoche de Madrid (entre las 00:08 y las 00:17). Hasta mayo son
    unos 7 M mas.

    La racha cuenta dias de Madrid: se pierde si pasa un dia entero sin
    entrar. El 30/12 Biwenger no dejo entrar a Pepe desde la 01:07 (403 al
    iniciar sesion) y la bitacora del saldo salta de las 00:17 a las 22:14:
    casi 22 h sin entrar. Ese dia no se perdio porque Pepe ya habia entrado a
    las 00:17, pero nadie se habria enterado a tiempo si la caida hubiera
    seguido hasta el 31/12: el panel se queda congelado en la ultima vuelta
    buena y no habla de la racha.

QUE HACE (con `BORDALAS_LA_ALARMA_DE_LA_RACHA`, que nace APAGADO)

    1. EL ESTADO (`el_parte`, pura: entra todo por la puerta, hora incluida).
       Con lo que Pepe ya tiene apuntado, sin pedir nada a Biwenger:
         - la ultima vuelta que SI entro en Biwenger, cuantas horas hace y
           hasta cuando se puede entrar sin perder la racha (hasta que acabe
           el dia de Madrid siguiente al de esa vuelta);
         - el ultimo cobro, que dia toca el siguiente y si un cobro que
           tocaba no consta.
       El dia del siguiente cobro sale del ultimo cobro mas 5 dias o, si hay
       una racha leida despues (`daily_streak`, de 0 a 5), de esa lectura:
       el dia de la lectura mas lo que le falta para 5. Manda la lectura
       cuando da un dia posterior al del ultimo cobro (la racha se reinicio,
       o el tablon va atrasado). Medido en la foto del panel del 05/12 a las
       08:12: tras el canje de las 00:12, la racha vuelve a 0 el mismo dia.

    2. LAS ALARMAS, en el formato de `src/telemetry/las_alarmas.py` y
       delante de las suyas (su `ORDEN`), las dos URGENTES:
         «Pepe lleva N h sin entrar en Biwenger» desde `HORAS_SIN_ENTRAR`
             (18 h), con la vuelta que entro por ultima vez y el dia que
             hay que entrar para no perder la racha (o que ya se habra
             perdido, si paso un dia entero).
         «El cobro de la racha de hoy no se ha hecho» si toca hoy y, pasada
             `HORAS_DE_MARGEN_DEL_COBRO` desde la medianoche (la vuelta de
             las 00:07 cobra a las 00:1x), no consta ni en el tablon ni en
             la ultima vuelta de V10. Si tocaba otro dia: «El cobro de la
             racha del dd/mm no se ha hecho». Dice que se puede canjear a
             mano en la app.

    3. DOS SITIOS DONDE SALEN:
         - el panel de cada vuelta (`dashboard_state`,
           `_publicar_la_alarma_de_la_racha`, que llama a
           `en_el_panel_de_la_vuelta`): en `alarmas`, que pinta AlarmasPanel
           arriba del todo en INICIO. Con `BORDALAS_LAS_ALARMAS` puesto, se
           suman a su parte; sin el, el parte lleva solo las de la racha
           (`solo_la_racha`). El estado va en `alarmas.racha`.
         - el panel que se sube cuando la vuelta se cae (V7,
           `el_panel_si_cae_la_vuelta.correr`, que llama a
           `en_el_panel_caido`): justo detras del aviso de la vuelta caida,
           porque cuando no se entra es cuando mas falta hace. Ese paso solo
           corre con `BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA` tambien puesto.

DE DONDE SALE CADA COSA (todo de disco; ninguna peticion a Biwenger)

    Entradas (la vuelta que SI entro):
        - la foto de la vuelta (`timestamp` del snapshot, hora local del
          proceso): solo en el panel de cada vuelta, donde es la verdad;
        - la bitacora del saldo (data/solvency/bitacora_del_saldo.jsonl, una
          fila por panel montado, libro en git): solo en el panel caido. En
          el de cada vuelta no, porque el mismo montaje acaba de apuntar su
          fila (con la hora de ahora, aunque la foto sea vieja);
        - la ultima vuelta de V10 (data/trading/v10_full_autonomous_status.json,
          su `timestamp`; la cache de la vuelta la restaura);
        - el libro de la vuelta caida de la V7 (data/telemetry/la_vuelta_caida.json)
          en `ok`: la primera vuelta que volvio a entrar;
        - en el panel caido, la hora del panel de la ultima vuelta buena
          (`meta.generated_at`, en Madrid sin zona).
    Cobros: los `bonus` con `reason` «dailyStreak» de Pepe en el tablon
        (data/rival_intelligence/board_events.json, libro en git) y la
        ultima vuelta de V10 si dice `racha.cobrada`.
    Racha leida: `daily_streak` de la foto (o del panel de la ultima vuelta
        buena) y `racha.racha` de la ultima vuelta de V10.

    Lo que no se puede leer (un fichero que falta, roto o con otra forma)
    va a `sin_mirar` con su motivo y las demas fuentes siguen. Lo que lleva
    una hora posterior a la de referencia (mas de `MINUTOS_POR_DELANTE`) no
    cuenta: no es de esta vuelta.

    En el panel caido, los libros se leen bajo la misma raiz que el libro
    de la vuelta caida que se le pasa a `correr` (`la_raiz_de`): en
    produccion, la raiz del repo; en una prueba, su carpeta temporal.

APAGADO = BASE

    Apagado, `en_el_panel_de_la_vuelta` y `en_el_panel_caido` devuelven lo
    que reciben, el mismo objeto, sin leer ni escribir nada (ni la foto, ni
    un libro, ni el reloj). Encendido tampoco escribe nada en disco: solo
    añade al panel que ya se iba a escribir. No pide nada a Biwenger, no
    cobra, no puja, no vende y no toca el once.

NUNCA LANZA

    Todo atrapa: con lo que reviente dentro, el panel sale como entro.

AL ENCENDERLO

    La linea en el `env` del YAML, el paso 0 (`python
    scripts/run_validation_gate.py --paso-0`) y, en el mismo commit, dar la
    vuelta a `test_nace_apagado_no_va_en_el_yaml` de
    src/analysis/test_la_alarma_de_la_racha_v1.py (pasa a
    `test_encendido_va_en_el_yaml`, assert ENV in yaml), como se hizo con
    NO_PISA. Para que salga en el panel de cada vuelta con el resto de las
    alarmas, `BORDALAS_LAS_ALARMAS`; sola, sale sola. Para el panel caido,
    `BORDALAS_EL_PANEL_SI_CAE_LA_VUELTA`.
"""

from __future__ import annotations

import json
import os

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo

    MADRID = ZoneInfo("Europe/Madrid")
except Exception:                                   # noqa: BLE001
    MADRID = timezone(timedelta(hours=1))


ENV = "BORDALAS_LA_ALARMA_DE_LA_RACHA"

VERSION = 1


def activa() -> bool:
    """Si la alarma de la racha sale en los paneles. Nunca lanza."""
    try:
        return str(os.environ.get(ENV, "")).strip().lower() in {
            "1", "true", "yes", "si", "sí", "on"}
    except Exception:                               # noqa: BLE001
        return False


# Los libros, en rutas relativas como todos (el job corre en la raiz del
# repo). Son las de sus dueños: la prueba lo comprueba.
BITACORA = Path("data") / "solvency" / "bitacora_del_saldo.jsonl"
TABLON = Path("data") / "rival_intelligence" / "board_events.json"
LA_VUELTA_CAIDA = Path("data") / "telemetry" / "la_vuelta_caida.json"
LA_ULTIMA_V10 = Path("data") / "trading" / "v10_full_autonomous_status.json"

# Pepe en Biwenger, si el panel no trae `current_user_id` (el mismo numero
# que `NOSOTROS` de src/gestor/puja.py).
NOSOTROS = 14175949

# Lo que paga la racha y cada cuantos dias (`la_racha.PASOS`: el canje se
# ofrece con `dailyStreak >= 5`).
PREMIO = 250_000
PASOS = 5

# Desde cuantas horas sin entrar salta la alarma.
HORAS_SIN_ENTRAR = 18

# Desde la medianoche de Madrid del dia que toca, cuanto se espera antes de
# decir que el cobro no se ha hecho: la vuelta de las 00:07 lo cobra a las
# 00:1x, y lo apunta en su estado antes de montar el panel.
HORAS_DE_MARGEN_DEL_COBRO = 1

# Una hora apuntada hasta esto por delante de la de referencia vale como de
# ahora (relojes de procesos distintos); mas alla, no es de esta vuelta.
MINUTOS_POR_DELANTE = 5

# Los tipos, de `las_alarmas` (su `ORDEN` los pone delante de todo).
try:
    from src.telemetry.las_alarmas import RACHA_SIN_COBRAR, RACHA_SIN_ENTRAR
except Exception:                                   # noqa: BLE001
    RACHA_SIN_ENTRAR = "racha_sin_entrar"
    RACHA_SIN_COBRAR = "racha_sin_cobrar"

TIPOS = (RACHA_SIN_ENTRAR, RACHA_SIN_COBRAR)
URGENTE = "urgente"


# ============================================================
# AYUDAS (puras, nunca lanzan)
# ============================================================

def _dict(x) -> dict:
    return x if isinstance(x, dict) else {}


def _lista(x) -> list:
    return x if isinstance(x, list) else []


def _hora(valor, sin_zona=timezone.utc) -> datetime | None:
    """Una hora en UTC, o None si no se lee. Acepta datetime, ISO (con «Z»)
    o segundos desde 1970. Sin zona, la de `sin_zona` (None = la local del
    proceso)."""
    try:
        if isinstance(valor, bool):
            return None
        if isinstance(valor, datetime):
            t = valor
        elif isinstance(valor, (int, float)):
            return datetime.fromtimestamp(float(valor), tz=timezone.utc)
        elif isinstance(valor, str) and valor.strip():
            t = datetime.fromisoformat(valor.strip().replace("Z", "+00:00"))
        else:
            return None
        if t.tzinfo is None:
            t = t.astimezone() if sin_zona is None else t.replace(tzinfo=sin_zona)
        return t.astimezone(timezone.utc)
    except Exception:                               # noqa: BLE001
        return None


def _en_madrid(t) -> datetime:
    return t.astimezone(MADRID)


def _dia(t) -> date:
    return _en_madrid(t).date()


def _medianoche(dia) -> datetime:
    """Las 00:00 de Madrid de `dia` (con su horario de verano o invierno)."""
    return datetime(dia.year, dia.month, dia.day, tzinfo=MADRID)


def _iso(t) -> str | None:
    try:
        return _en_madrid(t).isoformat(timespec="seconds") if isinstance(t, datetime) else None
    except Exception:                               # noqa: BLE001
        return None


def _ddmm(dia) -> str:
    try:
        return dia.strftime("%d/%m")
    except Exception:                               # noqa: BLE001
        return "?"


def _hhmm(t) -> str:
    try:
        return _en_madrid(t).strftime("%H:%M")
    except Exception:                               # noqa: BLE001
        return "?"


def _cuando(t, respecto) -> str:
    """«a las 00:17» si es del mismo dia de Madrid que `respecto`; si no,
    «el 30/12 a las 00:17»."""
    try:
        if _dia(t) == _dia(respecto):
            return f"a las {_hhmm(t)}"
        return f"el {_ddmm(_dia(t))} a las {_hhmm(t)}"
    except Exception:                               # noqa: BLE001
        return "?"


def _euros(x) -> str:
    try:
        return f"{int(x):,}".replace(",", ".")
    except Exception:                               # noqa: BLE001
        return "?"


def _racha(valor) -> int | None:
    """Una racha leida (0-5; mas de 5 cuenta como 5). None si no vale (un
    texto tampoco: Biwenger la da como numero)."""
    try:
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            return None
        if isinstance(valor, float) and not valor.is_integer():
            return None
        n = int(valor)
        return min(n, PASOS) if n >= 0 else None
    except (TypeError, ValueError, OverflowError):
        return None


def _validas(filas, ahora) -> list:
    """Las `(hora, ...)` con hora que se lee y que no es posterior a `ahora`
    (con `MINUTOS_POR_DELANTE` de margen), en UTC."""
    salida = []
    tope = ahora + timedelta(minutes=MINUTOS_POR_DELANTE)
    for fila in filas or ():
        try:
            if not isinstance(fila, (tuple, list)) or not fila:
                continue
            t = _hora(fila[0])
            if t is None or t > tope:
                continue
            salida.append((t, *fila[1:]))
        except Exception:                           # noqa: BLE001
            continue
    return salida


# ============================================================
# 1. EL ESTADO Y LAS ALARMAS (puro)
# ============================================================

def el_parte(*, ahora, entradas=(), cobros=(), lecturas=(), sin_mirar=()) -> dict:
    """
    `{"estado": {...}, "alarmas": [...]}` con lo que entra por la puerta:

        ahora      la hora de referencia (datetime o ISO). Sin ella, no hay
                   alarmas: no se sabe cuanto hace de nada.
        entradas   [(hora, fuente)]: vueltas que SI entraron en Biwenger.
        cobros     [(hora, fuente)]: cobros de la racha que constan.
        lecturas   [(racha, hora, fuente)]: la racha leida en Biwenger.
        sin_mirar  motivos de lo que no se pudo leer (pasan al estado).

    Pura y nunca lanza.
    """
    estado = {"version": VERSION, "at": None, "ultima_entrada": None,
              "fuente_de_la_entrada": None, "horas_sin_entrar": None,
              "se_pierde_si_no_entra_antes_de": None, "ultimo_cobro": None,
              "fuente_del_cobro": None, "cobros_que_constan": 0, "racha_leida": None,
              "racha_leida_a": None, "fuente_de_la_racha": None, "siguiente_cobro": None,
              "como_se_sabe": None, "toca_hoy": False, "cobro_pendiente": False,
              "sin_mirar": [str(m)[:300] for m in (sin_mirar or ()) if m]}
    alarmas = []
    try:
        ahora = _hora(ahora)
        if ahora is None:
            estado["sin_mirar"].append("sin la hora de referencia: no se mide nada")
            return {"estado": estado, "alarmas": alarmas}
        estado["at"] = _iso(ahora)
        hoy = _dia(ahora)

        # LA ULTIMA VUELTA QUE ENTRO.
        entradas = _validas(entradas, ahora)
        if entradas:
            ultima, fuente = max(entradas, key=lambda f: f[0])[:2]
            horas = max(0.0, (ahora - ultima).total_seconds() / 3600)
            # Se pierde si pasa entero el dia de Madrid siguiente al de la
            # ultima vuelta que entro: hasta las 00:00 del de despues.
            ultimo_dia = _dia(ultima) + timedelta(days=1)
            se_pierde = _medianoche(ultimo_dia + timedelta(days=1))
            estado.update({"ultima_entrada": _iso(ultima), "fuente_de_la_entrada": fuente,
                           "horas_sin_entrar": round(horas, 1),
                           "se_pierde_si_no_entra_antes_de": _iso(se_pierde)})
            if horas >= HORAS_SIN_ENTRAR:
                texto = (f"Pepe lleva {int(horas)} h sin entrar en Biwenger: la última "
                         f"vuelta que entró fue {_cuando(ultima, ahora)}.")
                if ahora < se_pierde:
                    texto += (f" Si no entra antes de que acabe el {_ddmm(ultimo_dia)}, se "
                              f"pierde la racha diaria ({_euros(PREMIO)} € cada {PASOS} "
                              f"días).")
                else:
                    texto += (f" Ya ha pasado el {_ddmm(ultimo_dia)} entero sin entrar: la "
                              f"racha diaria se habrá perdido.")
                alarmas.append({
                    "tipo": RACHA_SIN_ENTRAR, "gravedad": URGENTE, "jugador_id": None,
                    "nombre": None, "texto": texto, "desde": _iso(ultima),
                    "clave": f"{RACHA_SIN_ENTRAR}:",
                    "datos": {"horas": round(horas, 1), "ultima_entrada": _iso(ultima),
                              "fuente": fuente,
                              "se_pierde_si_no_entra_antes_de": _iso(se_pierde)},
                })
        else:
            estado["sin_mirar"].append("no consta ninguna vuelta que entrara en Biwenger")

        # EL ULTIMO COBRO Y EL SIGUIENTE.
        cobros = _validas(cobros, ahora)
        ultimo = None
        if cobros:
            ultimo, fuente = max(cobros, key=lambda f: f[0])[:2]
            # Uno por dia de Madrid: el mismo cobro puede constar en el
            # tablon y en la ultima vuelta, con minutos de diferencia.
            estado.update({"ultimo_cobro": _iso(ultimo), "fuente_del_cobro": fuente,
                           "cobros_que_constan": len({_dia(t) for t, *_ in cobros})})
        leida = None
        for fila in lecturas or ():
            try:
                if not isinstance(fila, (tuple, list)) or len(fila) < 2:
                    continue
                n = _racha(fila[0])
                t = _hora(fila[1])
                if n is None or t is None or t > ahora + timedelta(minutes=MINUTOS_POR_DELANTE):
                    continue
                if leida is None or t > leida[1]:
                    leida = (n, t, fila[2] if len(fila) > 2 else None)
            except Exception:                       # noqa: BLE001
                continue
        if leida is not None:
            estado.update({"racha_leida": leida[0], "racha_leida_a": _iso(leida[1]),
                           "fuente_de_la_racha": leida[2]})
        por_el_cobro = _dia(ultimo) + timedelta(days=PASOS) if ultimo is not None else None
        por_la_racha = (_dia(leida[1]) + timedelta(days=PASOS - leida[0])
                        if leida is not None else None)
        if por_la_racha is not None and (ultimo is None or por_la_racha > _dia(ultimo)):
            toca, como = por_la_racha, "por_la_racha_leida"
        elif por_el_cobro is not None:
            toca, como = por_el_cobro, "por_el_ultimo_cobro"
        else:
            toca, como = None, None
            estado["sin_mirar"].append("no consta ningun cobro de la racha ni la racha leida")
        if toca is not None:
            pendiente = bool(hoy >= toca and ahora >= _medianoche(toca) + timedelta(
                hours=HORAS_DE_MARGEN_DEL_COBRO))
            estado.update({"siguiente_cobro": toca.isoformat(), "como_se_sabe": como,
                           "toca_hoy": toca == hoy, "cobro_pendiente": pendiente})
            if pendiente:
                cual = "de hoy" if toca == hoy else f"del {_ddmm(toca)}"
                texto = (f"El cobro de la racha {cual} no se ha hecho: tocaban "
                         f"{_euros(PREMIO)} € y no constan ni en el tablón ni en la "
                         f"última vuelta de Pepe.")
                if ultimo is not None:
                    texto += f" Último cobro: {_cuando(ultimo, ahora)}."
                if leida is not None:
                    texto += f" Racha leída: {leida[0]} de {PASOS} ({_cuando(leida[1], ahora)})."
                texto += " Se puede canjear a mano en la app de Biwenger («Canjear»)."
                alarmas.append({
                    "tipo": RACHA_SIN_COBRAR, "gravedad": URGENTE, "jugador_id": None,
                    "nombre": None, "texto": texto, "desde": _iso(_medianoche(toca)),
                    "clave": f"{RACHA_SIN_COBRAR}:{toca.isoformat()}",
                    "datos": {"tocaba": toca.isoformat(), "como_se_sabe": como,
                              "ultimo_cobro": _iso(ultimo) if ultimo is not None else None,
                              "racha_leida": leida[0] if leida is not None else None},
                })
    except Exception as error:                      # noqa: BLE001
        estado["sin_mirar"].append(f"{type(error).__name__}: {error}"[:300])
    return {"estado": estado, "alarmas": alarmas}


# ============================================================
# 2. LOS LIBROS (lo unico que toca el disco: solo lee)
# ============================================================

def _leer_json(ruta):
    """`(datos, motivo)`. Sin fichero, `(None, motivo)`. Nunca lanza."""
    try:
        ruta = Path(ruta)
        if not ruta.exists():
            return None, f"no existe {ruta.as_posix()}"
        return json.loads(ruta.read_text(encoding="utf-8")), None
    except Exception as error:                      # noqa: BLE001
        return None, f"{Path(str(ruta)).name}: {type(error).__name__}"[:200]


def las_entradas_de_la_bitacora(ruta=None) -> tuple:
    """`([(hora, "bitacora")], motivo)`: una por fila de la bitacora del
    saldo con `at` que se lee. Las lineas rotas se saltan. Nunca lanza."""
    try:
        ruta = Path(ruta or BITACORA)
        if not ruta.exists():
            return [], f"no existe {ruta.as_posix()}"
        filas = []
        for linea in ruta.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                fila = json.loads(linea)
            except Exception:                       # noqa: BLE001
                continue
            if isinstance(fila, dict) and _hora(fila.get("at")) is not None:
                filas.append((_hora(fila.get("at")), "bitacora"))
        return filas, (None if filas else f"{ruta.name}: ninguna fila con hora")
    except Exception as error:                      # noqa: BLE001
        return [], f"bitacora: {type(error).__name__}"[:200]


def los_cobros_del_tablon(ruta=None, nosotros=None) -> tuple:
    """`([(hora, "tablon")], motivo)`: los `bonus` de la racha
    («dailyStreak») de `nosotros` en el tablon. Nunca lanza."""
    try:
        try:
            nosotros = int(nosotros) if nosotros is not None and not isinstance(
                nosotros, bool) else NOSOTROS
        except (TypeError, ValueError):
            nosotros = NOSOTROS
        datos, motivo = _leer_json(ruta or TABLON)
        if motivo:
            return [], motivo
        lista = datos
        if isinstance(datos, dict):
            lista = datos.get("events") or datos.get("items") or []
        if not isinstance(lista, list):
            return [], "el tablon no es una lista de eventos"
        cobros = []
        for evento in lista:
            if not isinstance(evento, dict) or evento.get("type") != "bonus":
                continue
            contenido = evento.get("content")
            for c in (contenido if isinstance(contenido, list) else [contenido]):
                c = _dict(c)
                try:
                    quien = int(_dict(c.get("user")).get("id"))
                except (TypeError, ValueError):
                    continue
                if c.get("reason") == "dailyStreak" and quien == nosotros:
                    t = _hora(evento.get("date"))
                    if t is not None:
                        cobros.append((t, "tablon"))
        return cobros, None
    except Exception as error:                      # noqa: BLE001
        return [], f"tablon: {type(error).__name__}"[:200]


def la_ultima_vuelta(ruta=None) -> tuple:
    """`(entradas, cobros, lecturas, motivo)` de la ultima vuelta de V10:
    su hora es una entrada; `racha.cobrada`, un cobro; `racha.racha`, una
    lectura. Nunca lanza."""
    try:
        datos, motivo = _leer_json(ruta or LA_ULTIMA_V10)
        if motivo:
            return [], [], [], motivo
        if not isinstance(datos, dict):
            return [], [], [], "la ultima vuelta de V10 no es un JSON con piezas"
        t = _hora(datos.get("timestamp"))
        if t is None:
            return [], [], [], "la ultima vuelta de V10 no trae hora"
        racha = _dict(datos.get("racha"))
        cobros = [(t, "vuelta")] if racha.get("cobrada") is True else []
        lecturas = [(racha.get("racha"), t, "vuelta")] if _racha(racha.get("racha")) is not None else []
        return [(t, "vuelta")], cobros, lecturas, None
    except Exception as error:                      # noqa: BLE001
        return [], [], [], f"vuelta: {type(error).__name__}"[:200]


def la_entrada_de_la_vuelta_caida(caida) -> list:
    """El libro de la vuelta caida (ya leido) en `ok`: la primera vuelta que
    volvio a entrar. En `caida` no dice ninguna entrada. Nunca lanza."""
    try:
        caida = _dict(caida)
        if caida.get("estado") != "ok":
            return []
        t = _hora(caida.get("hora_utc"))
        return [(t, "vuelta_caida")] if t is not None else []
    except Exception:                               # noqa: BLE001
        return []


def la_raiz_de(caida_ruta=None) -> Path:
    """La raiz bajo la que vive el libro de la vuelta caida que se le pasa a
    `el_panel_si_cae_la_vuelta.correr` (`data/telemetry/la_vuelta_caida.json`
    bajo la raiz del repo, o bajo la carpeta temporal de una prueba). Si la
    ruta no acaba asi, su carpeta. Sin ruta, la raiz del repo (relativa)."""
    try:
        if caida_ruta is None:
            return Path()
        ruta = Path(caida_ruta)
        partes = LA_VUELTA_CAIDA.parts
        if tuple(ruta.parts[-len(partes):]) == tuple(partes):
            return Path(*ruta.parts[:-len(partes)]) if len(ruta.parts) > len(partes) else Path()
        return ruta.parent
    except Exception:                               # noqa: BLE001
        return Path()


def _nosotros(status) -> int:
    try:
        n = _dict(_dict(status).get("meta")).get("current_user_id")
        return int(n) if n is not None and not isinstance(n, bool) else NOSOTROS
    except (TypeError, ValueError):
        return NOSOTROS


# ============================================================
# 3. LOS DOS PANELES
# ============================================================

def _recontar(parte) -> dict:
    lista = [a for a in _lista(parte.get("alarmas")) if isinstance(a, dict)]
    parte.update({
        "alarmas": lista, "n": len(lista),
        "urgentes": sum(1 for a in lista if a.get("gravedad") == URGENTE),
        "avisos": sum(1 for a in lista if a.get("gravedad") == "aviso"),
        "infos": sum(1 for a in lista if a.get("gravedad") == "info"),
    })
    return parte


def _sin_las_de_la_racha(alarmas) -> list:
    return [a for a in _lista(alarmas)
            if not (isinstance(a, dict) and a.get("tipo") in TIPOS)]


def en_el_panel_de_la_vuelta(dashboard, snapshot, generado_en, *, raiz=None) -> dict:
    """
    El panel de cada vuelta (`dashboard_state`), ya montado. Apagado, el
    mismo `dashboard` sin leer nada. Encendido, las alarmas de la racha en
    `dashboard["alarmas"]` (con las de `las_alarmas`, si estan; si no, un
    parte con solo estas) y el estado en `dashboard["alarmas"]["racha"]`.
    `raiz`: donde estan los libros (las pruebas pasan su carpeta). Nunca
    lanza.
    """
    if not activa():
        return dashboard
    try:
        if not isinstance(dashboard, dict):
            return dashboard
        from src.telemetry import las_alarmas as _alarmas

        base = Path() if raiz is None else Path(raiz)
        sin_mirar = []
        foto = _dict(snapshot)
        ahora = _alarmas.la_hora_local(generado_en)
        # La foto de esta vuelta: su hora (local del proceso, sin zona) es
        # la de la vuelta que entro, y su racha, la leida.
        entradas, cobros, lecturas = [], [], []
        t_foto = _hora(foto.get("timestamp"), sin_zona=None)
        if t_foto is not None:
            entradas.append((t_foto, "foto"))
            if _racha(foto.get("daily_streak")) is not None:
                lecturas.append((foto.get("daily_streak"), t_foto, "foto"))
        else:
            sin_mirar.append("la foto no trae hora")
        e, c, lec, motivo = la_ultima_vuelta(base / LA_ULTIMA_V10)
        entradas += e
        cobros += c
        lecturas += lec
        if motivo:
            sin_mirar.append(motivo)
        caida, motivo = _leer_json(base / LA_VUELTA_CAIDA)
        entradas += la_entrada_de_la_vuelta_caida(caida)
        c, motivo = los_cobros_del_tablon(base / TABLON, _nosotros(dashboard))
        cobros += c
        if motivo:
            sin_mirar.append(motivo)
        parte = el_parte(ahora=ahora, entradas=entradas, cobros=cobros, lecturas=lecturas,
                         sin_mirar=sin_mirar)
        nuevo = dashboard.get("alarmas")
        if isinstance(nuevo, dict):
            nuevo = dict(nuevo)
            nuevo["alarmas"] = _sin_las_de_la_racha(nuevo.get("alarmas"))
            for alarma in parte["alarmas"]:
                nuevo = _alarmas.con_una_alarma_mas(nuevo, alarma)
        else:
            nuevo = {"ok": True, "version": _alarmas.VERSION_CON_ARREGLOS,
                     "at": parte["estado"].get("at"), "ronda_en_juego": None,
                     "solo_la_racha": True, "alarmas": list(parte["alarmas"]),
                     "sin_mirar": []}
        nuevo = _recontar(nuevo)
        nuevo["racha"] = parte["estado"]
        dashboard["alarmas"] = nuevo
        return dashboard
    except Exception as error:                      # noqa: BLE001
        try:
            print(f"LA ALARMA DE LA RACHA: no se pudo ({type(error).__name__}); el panel "
                  f"sigue sin ella.")
        except Exception:                           # noqa: BLE001
            pass
        return dashboard


def en_el_panel_caido(status, *, base=None, ahora=None, caida=None, caida_ruta=None,
                      ultima_v10=None) -> dict:
    """
    El panel de una vuelta caida (V7), ya montado por
    `el_panel_si_cae_la_vuelta.el_panel`: las alarmas de la racha justo
    detras del aviso de la vuelta caida (las de otra vuelta se quitan: no
    se apilan) y el estado en `status["alarmas"]["racha"]`. `base` es el
    panel de partida (el de la ultima vuelta buena), `caida` el libro de la
    vuelta caida ya leido, y los demas libros se leen bajo `la_raiz_de(
    caida_ruta)`. Apagado, el mismo `status` sin leer nada. Nunca lanza.
    """
    if not activa():
        return status
    try:
        if not isinstance(status, dict) or not isinstance(status.get("alarmas"), dict):
            return status
        raiz = la_raiz_de(caida_ruta)
        sin_mirar = []
        entradas, cobros, lecturas = [], [], []
        e, motivo = las_entradas_de_la_bitacora(raiz / BITACORA)
        entradas += e
        if motivo:
            sin_mirar.append(motivo)
        e, c, lec, motivo = la_ultima_vuelta(Path(ultima_v10) if ultima_v10 else
                                             raiz / LA_ULTIMA_V10)
        entradas += e
        cobros += c
        lecturas += lec
        if motivo:
            sin_mirar.append(motivo)
        entradas += la_entrada_de_la_vuelta_caida(caida)
        # El panel de la ultima vuelta buena: su hora (Madrid sin zona) y,
        # si no es el minimo, su racha.
        meta = _dict(_dict(base).get("meta"))
        t_panel = _hora(meta.get("generated_at"), sin_zona=MADRID)
        if t_panel is not None:
            entradas.append((t_panel, "panel"))
            if not meta.get("minimo") and _racha(meta.get("daily_streak")) is not None:
                lecturas.append((meta.get("daily_streak"), t_panel, "panel"))
        c, motivo = los_cobros_del_tablon(raiz / TABLON, _nosotros(base))
        cobros += c
        if motivo:
            sin_mirar.append(motivo)
        parte = el_parte(ahora=ahora, entradas=entradas, cobros=cobros, lecturas=lecturas,
                         sin_mirar=sin_mirar)
        nuevo = dict(status["alarmas"])
        lista = _sin_las_de_la_racha(nuevo.get("alarmas"))
        # Detras del aviso de la vuelta caida (el primero), delante del resto.
        cabeza = [a for a in lista[:1] if isinstance(a, dict)
                  and a.get("tipo") == "la_vuelta_caida"]
        nuevo["alarmas"] = cabeza + list(parte["alarmas"]) + lista[len(cabeza):]
        nuevo = _recontar(nuevo)
        nuevo["racha"] = parte["estado"]
        status["alarmas"] = nuevo
        for alarma in parte["alarmas"]:
            print(f"LA ALARMA DE LA RACHA: {alarma['texto']}")
        return status
    except Exception as error:                      # noqa: BLE001
        try:
            print(f"LA ALARMA DE LA RACHA: no se pudo ({type(error).__name__}); el panel "
                  f"sigue sin ella.")
        except Exception:                           # noqa: BLE001
            pass
        return status
