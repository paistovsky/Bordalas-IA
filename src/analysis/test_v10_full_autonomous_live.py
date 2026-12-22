import io
import json
import os
import tempfile

from contextlib import ExitStack, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

import src.v10_full_autonomous_live as coordinator

from src.v10_full_autonomous_live import (
    _best_exit,
    _best_raise,
)


# MENOS ESCRITORES (05/12/2026, hito 4). Las pruebas de la vuelta miden lo
# de siempre con los dos interruptores QUITADOS, y los ponen ellas cuando
# miden lo que hacen (doctrina 104: el entorno no decide la guardia).
SIN_CARRIL = "BORDALAS_SIN_CARRIL"
SIN_COMPRA_V10 = coordinator.SIN_COMPRA_V10_ENV


def _sin_los_interruptores():
    """`patch.dict` del entorno sin los dos de menos escritores."""

    entorno = {
        k: v
        for k, v in os.environ.items()
        if k not in (SIN_CARRIL, SIN_COMPRA_V10)
    }

    return patch.dict(os.environ, entorno, clear=True)


def test_best_exit_ignores_hold():
    board = {
        "actionable": [
            {"action": "HOLD", "player_id": 1, "priority": 999},
            {"action": "TAKE_PROFIT", "player_id": 2, "priority": 80},
        ]
    }
    assert _best_exit(board)["player_id"] == 2


def test_best_raise_requires_original_offer():
    board = {
        "actions": [
            {
                "action": "RAISE_COUNTER",
                "incoming_offer_id": None,
                "recommended_counter": 1234567,
                "urgency_score": 100,
            }
        ]
    }
    assert _best_raise(board) is None


def test_best_raise_keeps_exact_euro():
    board = {
        "actions": [
            {
                "action": "RAISE_COUNTER",
                "incoming_offer_id": 9,
                "recommended_counter": 1463718,
                "urgency_score": 50,
                "raise_by": 1001,
            }
        ]
    }
    item = _best_raise(board)
    assert item["recommended_counter"] == 1463718


def test_full_cycle_reuses_initial_snapshot():
    cycle = {
        "execution": {"write_performed": False},
        "competitive_execution": {"write_performed": False},
        "post_action": None,
    }

    with tempfile.TemporaryDirectory() as tmp:
        with (
            _sin_los_interruptores(),
            patch.object(
                coordinator,
                "STATUS_PATH",
                Path(tmp) / "status.json",
            ),
            patch.object(
                coordinator,
                "run_cycle",
                return_value=cycle,
            ),
            patch.object(
                coordinator,
                "build_controlled_run",
                return_value={"writes_biwenger": False},
            ) as buy,
            patch.object(
                coordinator,
                "print_controlled_buy",
            ),
            patch.object(
                coordinator,
                "sync_position_manager",
                return_value={"board": {}},
            ) as position,
            patch.object(
                coordinator,
                "print_position_manager",
            ),
            patch.object(
                coordinator,
                "sync_counter_repricing",
                return_value={"board": {}},
            ) as counter,
            patch.object(
                coordinator,
                "print_counter_repricing",
            ),
            patch.object(
                coordinator,
                "refresh_snapshot",
            ) as refresh,
        ):
            payload = coordinator.run_full_autonomous_cycle()

    buy.assert_called_once_with(
        refresh=False,
        execute_live=True,
        live_confirmation="BORDALAS",
    )
    position.assert_called_once_with(refresh=False)
    counter.assert_called_once_with(refresh=False)
    refresh.assert_not_called()
    assert payload["snapshot_policy"]["maximum_full_reads"] == 2


def test_full_cycle_reports_autopilot_write():
    execution = {
        "action": "REROLL_COMPUTER_OFFER",
        "status": "OFFER_REROLLED",
        "write_performed": True,
        "success": True,
        "http_status": 200,
        "reason": "Oferta Computer rechazada tras revalidacion fresca.",
        "offer": {
            "expires_at": datetime(
                2026,
                8,
                16,
                7,
                0,
                tzinfo=timezone.utc,
            ),
        },
    }
    cycle = {
        "execution": execution,
        "competitive_execution": {"write_performed": False},
        "post_action": {"snapshot_file": "post.json"},
    }

    with tempfile.TemporaryDirectory() as tmp:
        status_path = Path(tmp) / "status.json"
        with (
            _sin_los_interruptores(),
            patch.object(
                coordinator,
                "STATUS_PATH",
                status_path,
            ),
            patch.object(
                coordinator,
                "run_cycle",
                return_value=cycle,
            ),
            patch.object(
                coordinator,
                "build_controlled_run",
            ) as buy,
            patch.object(
                coordinator,
                "sync_position_manager",
                return_value={"board": {}},
            ),
            patch.object(
                coordinator,
                "print_position_manager",
            ),
            patch.object(
                coordinator,
                "sync_counter_repricing",
                return_value={"board": {}},
            ),
            patch.object(
                coordinator,
                "print_counter_repricing",
            ),
        ):
            payload = coordinator.run_full_autonomous_cycle()

        saved = json.loads(status_path.read_text(encoding="utf-8"))

    buy.assert_not_called()
    assert payload["action_taken"] == "REROLL_COMPUTER_OFFER"
    assert payload["execution"]["source"] == "AUTOPILOT"
    assert payload["execution"]["status"] == "OFFER_REROLLED"
    assert payload["execution"]["write_performed"] is True
    assert payload["execution"]["success"] is True
    assert saved["version"] == "V10.13.1"
    assert (
        saved["action_result"]["offer"]["expires_at"]
        == "2026-08-16T07:00:00+00:00"
    )


# ============================================================
# MENOS ESCRITORES: BORDALAS_SIN_COMPRA_V10 (05/12/2026, hito 4)
# ============================================================
#
#     Una vuelta entera y sin red: todo lo que escribe o lee fuera esta
#     interceptado. Solo se deja correr lo que decide V10 (BUY, salida de
#     V10.6, contraofertas de V10.7), que es lo que el interruptor toca.

SALIDA = {
    "actionable": [
        {
            "action": "TAKE_PROFIT",
            "player_id": 555,
            "name": "Fulano",
            "current_value": 1_234_000,
            "priority": 80,
        }
    ]
}

CANCELAR = {
    "actions": [
        {
            "action": "CANCEL_COUNTER",
            "counter_offer_id": 777,
            "player_id": 26271,
            "priority": 100,
            "urgency_score": 99,
        }
    ]
}

SUBIR = {
    "actions": [
        {
            "action": "RAISE_COUNTER",
            "incoming_offer_id": 9,
            "recommended_counter": 1_463_718,
            "urgency_score": 50,
        }
    ]
}


def _vuelta(env: dict | None, *, posiciones=None, contraofertas=None,
            buy=None):
    """
    Una vuelta de v10 con el entorno dado (sin los dos interruptores de
    menos escritores, mas `env`). Devuelve lo que paso.
    """

    cycle = {
        "execution": {"write_performed": False},
        "competitive_execution": {"write_performed": False},
        "post_action": None,
    }

    escritor = MagicMock()
    escritor.cancel_bid.return_value = {"sent": True, "success": True}
    escritor.counter_offer.return_value = {"sent": True, "success": True}

    nada = {"motivo": "PRUEBA", "acciones": [], "hechas": []}

    with tempfile.TemporaryDirectory() as tmp:
        status = Path(tmp) / "status.json"

        with ExitStack() as pila:
            pila.enter_context(_sin_los_interruptores())
            if env:
                pila.enter_context(patch.dict(os.environ, env))

            def p(*args, **kwargs):
                return pila.enter_context(patch.object(*args, **kwargs))

            p(coordinator, "STATUS_PATH", status)
            p(coordinator, "run_cycle", return_value=cycle)
            p(coordinator, "_la_hucha_de_la_vuelta", return_value=None)
            p(coordinator, "_pujar_en_el_reset", return_value={})
            p(coordinator, "_renovar_en_la_ventana", return_value={})
            p(coordinator, "_correr_el_carril",
              return_value={"bids": [], "reason": "PRUEBA"})
            p(coordinator, "_llenar_el_escaparate",
              return_value={"reason": "PRUEBA"})
            p(coordinator, "_temporal_block", return_value=None)
            p(coordinator, "_verify_v10_write",
              return_value={"attempted": True, "success": True,
                            "snapshot_file": None, "error": None})
            el_buy = p(coordinator, "build_controlled_run",
                       return_value=buy or {"writes_biwenger": False,
                                            "status": "PRUEBA"})
            p(coordinator, "print_controlled_buy")
            p(coordinator, "sync_position_manager",
              return_value={"board": posiciones or {}})
            p(coordinator, "print_position_manager")
            p(coordinator, "sync_counter_repricing",
              return_value={"board": contraofertas or {}})
            p(coordinator, "print_counter_repricing")
            p(coordinator, "BiwengerWriteClient", return_value=escritor)
            publicar = p(coordinator, "execute_sale_listing",
                         return_value={"sent": True, "success": True})

            for modulo, funcion in (
                ("src.actions.la_racha", "cobrar"),
                ("src.actions.la_revision_de_pujas", "correr"),
                ("src.actions.la_orden_del_gestor", "correr"),
                ("src.actions.los_chollos", "correr"),
                ("src.actions.la_ronda_de_la_manana", "correr"),
            ):
                pila.enter_context(
                    patch(f"{modulo}.{funcion}", return_value=dict(nada))
                )

            payload = coordinator.run_full_autonomous_cycle()

        guardado = json.loads(status.read_text(encoding="utf-8"))

    return {
        "payload": payload,
        "guardado": guardado,
        "buy": el_buy,
        "escritor": escritor,
        "publicar": publicar,
    }


def test_sin_compra_v10_quitado_es_la_vuelta_de_siempre():
    """Quitado (o vacio, o "0"): el BUY en vivo y sin bloque nuevo."""

    for env in (None, {SIN_COMPRA_V10: ""}, {SIN_COMPRA_V10: "0"},
                {SIN_COMPRA_V10: "no"}):
        r = _vuelta(env)

        r["buy"].assert_called_once()
        kwargs = r["buy"].call_args.kwargs
        assert kwargs["execute_live"] is True, (env, kwargs)
        assert kwargs["live_confirmation"] == "BORDALAS", (env, kwargs)
        assert "sin_compra_v10" not in r["payload"], env
        assert "sin_compra_v10" not in r["guardado"], env


def test_sin_compra_v10_el_buy_va_en_sombra():
    """Puesto: el BUY se calcula, sin escribir y sin la palabra de paso."""

    for valor in ("1", "true", "si", "yes", " TRUE "):
        r = _vuelta(
            {SIN_COMPRA_V10: valor},
            buy={"writes_biwenger": False, "status": "LIVE_CHECK_PASSED_REPRICED",
                 "ready": True},
        )

        r["buy"].assert_called_once()
        kwargs = r["buy"].call_args.kwargs
        assert kwargs["execute_live"] is False, (valor, kwargs)
        assert "live_confirmation" not in kwargs, (valor, kwargs)
        assert kwargs["refresh"] is False, kwargs

        bloque = r["guardado"]["sin_compra_v10"]
        assert bloque["activo"] is True and bloque["interruptor"] == SIN_COMPRA_V10
        assert bloque["buy"]["status"] == "LIVE_CHECK_PASSED_REPRICED", bloque
        assert bloque["buy"]["writes_biwenger"] is False, bloque
        assert r["payload"]["action_taken"] is None, r["payload"]["action_taken"]


def test_sin_compra_v10_la_sombra_que_falla_no_tumba_la_vuelta():
    """Nunca lanza: si la sombra revienta, la vuelta sigue y lo dice."""

    with patch.object(coordinator, "_lo_de_la_cesta_para_el_buy",
                      side_effect=RuntimeError("roto")):
        r = _vuelta({SIN_COMPRA_V10: "1"})

    r["buy"].assert_not_called()
    assert r["guardado"]["sin_compra_v10"]["buy"]["status"] == "SOMBRA_SIN_CALCULAR"


def test_sin_compra_v10_la_salida_no_se_publica():
    """Puesto: EXIT_LISTING no llama al escritor de ventas; se apunta."""

    r = _vuelta({SIN_COMPRA_V10: "1"}, posiciones=SALIDA)

    r["publicar"].assert_not_called()
    assert r["payload"]["action_taken"] is None, r["payload"]["action_taken"]
    assert r["payload"]["write_used"] is False
    saltada = r["guardado"]["sin_compra_v10"]["exit_listing"]
    assert saltada["player_id"] == 555 and saltada["action"] == "TAKE_PROFIT", saltada
    assert saltada["name"] == "Fulano", saltada


# Lo que de verdad emite V10.6 (`evaluate_open_position`): el nombre va
# en `player_name`, no en `name`.
SALIDA_DE_V106 = {
    "actionable": [
        {
            "action": "TAKE_PROFIT",
            "player_id": 555,
            "player_name": "Fulano",
            "current_value": 1_234_000,
            "priority": 80,
        }
    ]
}


def test_sin_compra_v10_la_salida_apunta_el_nombre_de_v106():
    """
    Puesto: la salida saltada lleva el nombre de V10.6 (`player_name`)
    en el estado y en el log. Antes decia «EXIT_LISTING de None».
    """

    consola = io.StringIO()
    with redirect_stdout(consola):
        r = _vuelta({SIN_COMPRA_V10: "1"}, posiciones=SALIDA_DE_V106)

    r["publicar"].assert_not_called()
    saltada = r["guardado"]["sin_compra_v10"]["exit_listing"]
    assert saltada["name"] == "Fulano", saltada
    assert saltada["player_id"] == 555 and saltada["price"] == 1_234_000, saltada
    log = consola.getvalue()
    assert "EXIT_LISTING de Fulano" in log, log[-2000:]
    assert "EXIT_LISTING de None" not in log, log[-2000:]


def test_quitado_la_salida_de_v106_se_publica_como_siempre():
    """Quitado: con el tablero de V10.6, la misma escritura de hoy."""

    r = _vuelta(None, posiciones=SALIDA_DE_V106)

    r["publicar"].assert_called_once_with(
        player_id=555, price=1_234_000, execute=True,
    )
    assert r["payload"]["action_taken"] == "EXIT_LISTING"
    assert "sin_compra_v10" not in r["guardado"]


def test_quitado_la_salida_se_publica_como_siempre():
    """Quitado: la misma escritura de hoy, con el mismo precio."""

    r = _vuelta(None, posiciones=SALIDA)

    r["publicar"].assert_called_once_with(
        player_id=555, price=1_234_000, execute=True,
    )
    assert r["payload"]["action_taken"] == "EXIT_LISTING"
    assert "sin_compra_v10" not in r["guardado"]


def test_sin_compra_v10_la_guardia_de_las_contraofertas_sigue():
    """
    CANCEL_COUNTER es una guardia (NEVER_SELL): corre igual con el
    interruptor puesto y quitado, y va antes que la salida.
    """

    for env in (None, {SIN_COMPRA_V10: "1"}):
        r = _vuelta(env, posiciones=SALIDA, contraofertas=CANCELAR)

        r["escritor"].cancel_bid.assert_called_once_with(
            offer_id=777, execute=True,
        )
        r["publicar"].assert_not_called()
        assert r["payload"]["action_taken"] == "CANCEL_COUNTER", env
        assert r["payload"]["write_used"] is True, env


def test_sin_compra_v10_no_toca_la_subida_de_la_contraoferta():
    """RAISE_COUNTER no es compra ni publicacion: sigue (decision del hito)."""

    r = _vuelta({SIN_COMPRA_V10: "1"}, contraofertas=SUBIR)

    r["escritor"].counter_offer.assert_called_once_with(
        offer_id=9, amount=1_463_718, execute=True,
    )
    assert r["payload"]["action_taken"] == "RAISE_COUNTER"


def test_sin_compra_v10_quitado_el_estado_tiene_las_mismas_claves():
    """Quitado, el estado de la vuelta trae las mismas claves y en orden."""

    quitado = _vuelta(None)
    puesto = _vuelta({SIN_COMPRA_V10: "1"})

    claves_quitado = list(quitado["guardado"])
    claves_puesto = [k for k in puesto["guardado"] if k != "sin_compra_v10"]

    assert claves_quitado == claves_puesto, (claves_quitado, claves_puesto)


def main():
    tests = [
        test_best_exit_ignores_hold,
        test_best_raise_requires_original_offer,
        test_best_raise_keeps_exact_euro,
        test_full_cycle_reuses_initial_snapshot,
        test_full_cycle_reports_autopilot_write,
        test_sin_compra_v10_quitado_es_la_vuelta_de_siempre,
        test_sin_compra_v10_el_buy_va_en_sombra,
        test_sin_compra_v10_la_sombra_que_falla_no_tumba_la_vuelta,
        test_sin_compra_v10_la_salida_no_se_publica,
        test_sin_compra_v10_la_salida_apunta_el_nombre_de_v106,
        test_quitado_la_salida_de_v106_se_publica_como_siempre,
        test_quitado_la_salida_se_publica_como_siempre,
        test_sin_compra_v10_la_guardia_de_las_contraofertas_sigue,
        test_sin_compra_v10_no_toca_la_subida_de_la_contraoferta,
        test_sin_compra_v10_quitado_el_estado_tiene_las_mismas_claves,
    ]
    for fn in tests:
        fn()
        print("OK ", fn.__name__)
    print(f"V10.13.1 FULL AUTONOMOUS LIVE: {len(tests)}/{len(tests)} OK")


if __name__ == "__main__":
    main()
