from src.telemetry.dashboard_state import (
    build_dashboard_state,
    save_dashboard_state,
)

from src.telemetry.el_cronometro import Cronometro


def main() -> None:
    print()
    print("=" * 78)
    print("BORDALAS IA - SALA DE OPERACIONES - TELEMETRIA V2.0")
    print("=" * 78)

    # EL RELOJ DEL PANEL (21/09/2026)
    #
    #     La vuelta #1737 gasto 6 m 19 s en este paso y el
    #     registro no decia en que. Con esto queda partido en las
    #     dos mitades que hay aqui -montar el estado y
    #     guardarlo-, que es hasta donde llega este fichero.
    #
    #     Lo de dentro de `build_dashboard_state` no se parte
    #     aqui: medido el 21/09 con perfilador en el portatil,
    #     montarlo entero son 97,5 s y el reparto esta en el
    #     informe del encargo. Partirlo por dentro seria tocar
    #     1.300 lineas para medir, y este bloque mide sin tocar.
    cronometro = Cronometro("EL PANEL")

    with cronometro.etapa("build_dashboard_state"):
        state = build_dashboard_state()

    with cronometro.etapa("save_dashboard_state"):
        path = save_dashboard_state(state)

    rivals = (
        state.get("rival_intelligence", {})
        .get("managers", [])
        or []
    )

    lineup = state.get("lineup", {}) or {}

    print(f"Archivo:       {path}")
    print(f"Rivales:       {len(rivals)} managers")
    print(f"XI:            {lineup.get('playable', 0)}/11")
    print(
        "Ledger rival: "
        f"{state.get('rival_intelligence', {}).get('ledger_status')}"
    )
    print(
        "Decision:      "
        f"{state.get('decision', {}).get('label')}"
    )
    print(
        "Ultima accion: "
        f"{state.get('last_execution', {}).get('label') or 'Sin escritura'}"
    )
    print(
        "Verificada:    "
        f"{'SI' if state.get('last_execution', {}).get('verified_post_action') else 'NO'}"
    )
    print()

    for linea in cronometro.cuadro():
        print(linea)

    # EL ONCE SE BUSCA UNA VEZ (24/09/2026). Solo con su
    # interruptor puesto; apagado no imprime nada.
    from src.analysis.el_once_se_busca_una_vez import (
        linea as linea_del_once,
    )

    if linea_del_once():
        print(linea_del_once())

    # CUALQUIER 403 PARA EL PANEL (V8.3, decision del gestor). Solo con
    # `BORDALAS_UN_SOLO_LOGIN`. Aqui solo se llega con el 403 del saldo
    # fresco (GET /market de `_saldo_fresco`, dentro de un `try`): un 403
    # al entrar (login, GET /account), en el tablon o en lo que va con el
    # (GET /league, perfiles GET /user/{id}, finanzas) tumba el panel antes,
    # en `build_dashboard_state`, SIN escribir el status. Con el del saldo,
    # el status ya esta escrito, con la nota en `meta.biwenger_frena`, y el
    # paso sale con 1: «Build Sala de Operaciones telemetry» queda en rojo
    # y GitHub se salta los pasos de despues que no llevan `if: always()`
    # («Guardar los libros», que si sube los libros de la vuelta a git,
    # «Prune persisted state» y «Upload diagnostic log» si corren): la
    # mejora, el cierre,
    # el parte y la rotacion (que volverian a entrar en Biwenger justo
    # despues de un «no»), y tambien «El informe de la manana» y «Update
    # Cloudflare dashboard» (solo tiene `continue-on-error`, no `if:
    # always()`): el panel no se sube a Cloudflare y el dueño ve la ultima
    # vuelta buena SIN aviso. «El panel si cae la vuelta» no corre (va
    # antes del panel), con el job en rojo la cache del estado de esa
    # vuelta no se guarda (y V10 pudo haber pujado o vendido en ella) y la
    # nota solo queda en el artefacto de diagnostico (este status) y en el
    # log de Actions. Antes de encender el interruptor hay que decidir si
    # el panel se sube a Cloudflare aunque el paso caiga (cambio en el
    # YAML, aparte). El freno del 429 no para (un 429 dos veces sale 0,
    # como siempre). Apagado no hay freno y no se imprime nada nuevo. Ver
    # `el_403_que_para_el_panel` en dashboard_state.
    from src.telemetry.dashboard_state import el_403_que_para_el_panel

    parado = el_403_que_para_el_panel()

    if parado is not None:
        print(parado)
        print(
            "El status ya esta escrito, con la nota. El panel sale con 1 "
            "para que GitHub se salte los pasos de despues."
        )
        print()
        print("# DASHBOARD TELEMETRY V2.0: PARADO (Biwenger frena con 403)")
        print("=" * 78)
        raise SystemExit(1)

    print()
    print("# DASHBOARD TELEMETRY V2.0: OK")
    print("=" * 78)


if __name__ == "__main__":
    main()
