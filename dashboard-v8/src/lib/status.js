export async function fetchStatus() {
  const response = await fetch(`/data/status.json?t=${Date.now()}`, {
    cache: "no-store"
  });

  if (!response.ok) {
    throw new Error(`Telemetría HTTP ${response.status}`);
  }

  return response.json();
}

export function normalizeStatus(raw = {}) {
  const summary = raw.summary || {};
  const lineup = raw.lineup || {};
  const competitive = raw.competitive || {};
  const league = raw.league_center || {};
  const competition = raw.competition || league.competition || { standings: [] };
  const activity = raw.activity || [];
  const providedLastExecution = raw.last_execution || {};
  const lastExecution = providedLastExecution.action
    ? providedLastExecution
    : activity.find((item) => item.write_performed) || {};

  const activeOffers = competitive.offers || [];
  const activeKeys = new Set(
    activeOffers.map((offer) => `${offer.player_id}|${offer.rival_name}`)
  );

  const recentClosed = (competitive.recent_closed || []).filter(
    (offer) => !activeKeys.has(`${offer.player_id}|${offer.rival_name}`)
  );

  return {
    raw,
    meta: raw.meta || {},
    summary,
    solvency: raw.solvency || {},
    lineup,
    roster: raw.roster || { starters: lineup.players || [], substitutes: [], players: lineup.players || [] },
    competitive: {
      ...competitive,
      offers: activeOffers,
      recentClosed
    },
    now: raw.pepe_now || {},
    offers: raw.offers || [],
    listings: raw.listings || {},
    speculation: raw.speculation || {},
    activity,
    cycle: raw.cycle || {},
    lastExecution,
    nextAction: raw.next_action || {},

    // LA COLA DE DECISIONES SALIA VACIA (20/08/2026)
    //
    // `priorities` llega en el JSON con las entradas del ciclo y
    // este normalizador no la copiaba. La columna "COLA DE
    // DECISIONES" se pintaba en blanco, y es justo la que
    // explica por que Pepe hace una cosa y no otra.
    //
    // Septima vez en dos dias que un dato se calcula, se publica
    // y se pierde en el ultimo metro.
    priorities: raw.priorities || [],

    decision: raw.decision || {},
    league,
    competition,
    laliga: league.laliga || {},

    // V10.14: telemetria nueva. Cada bloque se declara disponible
    // o no, para que la interfaz no invente lo que no ha medido.
    marketClock: raw.market_clock || { available: false },
    guardrail: raw.position_guardrail || { available: false },
    exposure: raw.exposure || { available: false },
    acquisition: raw.acquisition || { available: false },
    pointsMarket: raw.points_market || { calibrated: false },
    ledgerAudit: raw.ledger_audit || { available: false },
    rivalIntel: raw.rival_intelligence || { managers: [] },
    backoff: raw.backoff || { blocked: [], blocked_count: 0 },

    // LAS PLANTILLAS DE LA LIGA (20/08/2026)
    //
    // La propia y las seis de los rivales, con la misma ficha:
    // jerarquia, pronostico de titularidad, lesion y sancion.
    // Salen de `standings[].lineup.players + discarded`, que ya
    // venia en el snapshot y no miraba nadie.
    rivalSquads: raw.rival_squads || { available: false, managers: [] },

    // EL MARCADOR (20/08/2026)
    //
    // La nota del once jornada a jornada: lo que puntuo contra lo
    // que podia haber puntuado con la misma plantilla. Llega
    // siempre, aunque no haya ninguna jornada cerrada, para que
    // la seccion pueda decir "todavia no hay nada" en vez de
    // desaparecer.
    marcador: raw.marcador || { available: false },

    // EL LIBRO DE PUJAS (05/09/2026)
    //
    // Se escribe desde el 03/09 y no lo leia esta pantalla. Es lo
    // unico que contesta a "¿por cuanto nos ganan?". Llega
    // siempre, aunque venga a cero, para poder decir "todavia no
    // hay nada" en vez de desaparecer.
    bidOutcomes: raw.bid_outcomes || { available: false, placed: 0 },

    // EN QUE CARRERA VA PEPE (05/09/2026)
    //
    // Puesto, distancia al lider, ritmo necesario y brecha de
    // plantilla. FASE OBSERVADOR: ningun motor lo lee, y esta
    // pantalla tampoco decide con ello.
    race: raw.race || { available: false, managers: [] },

    // La segunda opinion: que vale cada candidato de aqui a la
    // jornada 38, al lado de lo que vale hoy.
    seasonHorizon: raw.season_horizon || { available: false, rows: [] },

    // A quien ficharia si pudiera llenar un hueco de plantilla.
    rosterExpansion: raw.roster_expansion || {
      available: false,
      candidates: []
    },

    // EL OJEADOR (06/09/2026)
    //
    // Lo que tres webs dicen del precio de cada jugador, con su
    // libro de acierto y los que no se pudieron emparejar.
    // FASE OBSERVADOR: ningun motor lo lee, y esta pantalla
    // tampoco decide con ello.
    scout: raw.scout || { available: false, sources: {}, unmatched: [] },

    // EL OJEADOR DE PRENSA (05/09/2026)
    //
    // Lo unico que no copia el precio de Biwenger. Observador:
    // se publica al lado, no decide.
    press: raw.press || {
      available: false,
      sources: {},
      items: [],
      unmatched: []
    },

    // LA CONCENTRACION (10/09/2026)
    //
    // Cuanto pesa el jugador mas caro y cuantos hay del
    // mismo club. Yamal son el 41 % de la plantilla.
    concentration: raw.concentration || {
      available: false,
      players: [],
      teams: [],
      breaches: []
    },

    // EL ORDEN DE VENTA (11/09/2026)
    //
    // A quien le toca salir cuando haga falta caja. Observador:
    // se calcula y se enseña, no vende.
    saleOrder: raw.sale_order || {
      available: false,
      queue: [],
      excluded: [],
      blocked: []
    },

    // LA DOCTRINA (20/09/2026)
    //
    // Las dieciocho reglas de docs/DOCTRINA.md aplicadas a lo que
    // Pepe decide: que decisiones citan una y CUALES NO CITAN
    // NINGUNA, los recien ascendidos, el embudo del mercado y el
    // activo que pesa demasiado.
    doctrina: raw.doctrina || {
      available: false,
      citations: { available: false },
      funnel: { available: false }
    },

    // LOS CUPOS CADUCAN, Y LA FECHA SE VE (19/09/2026)
    //
    // Los cupos por familia se pusieron con n=5 resets y hay que
    // volver a medirlos el 26/09. El recordatorio se publica en
    // `status.revisionDelCupo` para que salga en la pantalla: uno
    // que hay que acordarse de leer no es un recordatorio, y si
    // esta lista no lo nombra, muere en `raw` sin decir por que.
    revisionDelCupo: raw.revisionDelCupo || {
      fecha: null,
      toca: null,
      dias: null,
      cupos: {},
      reason: "La telemetría no publicó `revisionDelCupo` en este ciclo."
    },

    // LA VARA DEL ONCE (18/09/2026)
    //
    // Los factores por posicion, de cuantas fichas sale cada uno,
    // el once que sale con ellos y el que salia sin ellos, y la
    // linea para apagarlos. Esto SI decide: elige el once.
    vara: raw.vara || { available: false, rows: [], active: null },

    // ¿SIGUE RESPALDADA LA VIA TENER? (17/09/2026)
    //
    // El tramo que la sostiene, comprobado en cada ciclo contra
    // el almacen de produccion. Si deja de rendir el liston, la
    // via se apaga sola y aqui se ve por que.
    holdRoute: raw.hold_route || { available: false, on: null, buckets: [] },

    // EL ONCE (17/09/2026)
    //
    // Los puntos que se quedaron sentados, si la vara con la que
    // se ordena el once mide igual en las cuatro posiciones, y en
    // que se diferencia nuestro equipo del de Mex -que va segundo
    // con nuestras mismas catorce fichas-.
    //
    // FASE OBSERVADOR: ningun motor lo lee.
    once: raw.once || {
      available: false,
      bench: { available: false, jornadas: [] },
      position_bias: { available: false, rows: [] },
      rival: { available: false }
    },

    // EL ARBITRO (16/09/2026)
    //
    // Quien tenia razon: el marcador de los rivales, el libro de
    // nuestros rechazos y los dias de historico que hay de verdad.
    arbiter: raw.arbiter || {
      available: false,
      managers: {},
      history: {}
    },

    // EL RELOJ DE LA SOLVENCIA (12/09/2026)
    //
    // Cuanto queda para el plazo -T-6h del primer partido-, si
    // la deuda llega tapada y quien gana el desempate.
    solvencyClock: raw.solvency_clock || {
      available: false,
      state: null,
      recommended_sale: null
    },

    // LO QUE SE CONSTRUYO EL 10/09 Y NO LLEGABA A NINGUNA
    // PANTALLA. Se calculaba en cada vuelta y no se veia.

    // Por quien va a pujar el ciclo en la ventana del reset, y
    // que gano o perdio despues.
    subasta: raw.subasta || { available: false, bids: [] },

    // Cuanto dinero nuestro esta comprometido en pujas vivas,
    // aunque las haya puesto el dueno a mano.
    pujasDelDueno: raw.pujas_del_dueno || {
      available: false,
      committed: 0,
      sources: {}
    },

    // Que se renovaria, que no llega vivo a la proxima ventana,
    // y cuando se entro por ultima vez en la ventana.
    renovacion: raw.renovacion || {
      available: false,
      renewals: [],
      at_risk: [],
      ventana: null
    },

    // Si Pepe esta en la franja en la que no escribe, y que se
    // quedo sin hacer por ella.
    silencio: raw.silencio || { available: false, allowed: true },
    rendija: raw.rendija || { available: false },
    // `posibles_cambios` ya no se copia (29/09/2026): el dueño
    // quito el panel de INICIO. Se sigue publicando y queda en
    // NO_SE_PINTAN de test_la_lista_blanca_v1 con su motivo.

    // EL TABLON DE HOY (29/09/2026). Lo que ha pasado en la liga
    // en las ultimas 24 h, en frases. Sin la clave se queda en
    // `null` y INICIO no pinta la seccion: no es "no ha pasado
    // nada", es que no se publico.
    tablon: raw.tablon ?? null,

    // LA SEMANA DEL TABLÓN Y LAS REGLAS ENCENDIDAS (30/09/2026).
    // Misma regla que el tablón: sin la clave se quedan en `null`
    // y su cuadro no se pinta -no es "no hay nada", es que no se
    // publicó-. La semana es el tablón a 168 h; las reglas, los
    // interruptores de producción con lo que hace cada uno.
    tablonSemana: raw.tablon_semana ?? null,
    reglas: raw.reglas ?? null,
    // El panel del gestor (04/12/2026, «todo al panel web»).
    gestor: raw.gestor ?? null,
    // LAS ALARMAS (05/12/2026, V2): lo que pide criterio. Solo viaja
    // con BORDALAS_LAS_ALARMAS puesto; sin la clave se queda en `null`
    // y AlarmasPanel no pinta nada.
    alarmas: raw.alarmas ?? null,
    // QUE SE VEA SI FF FALLA (30/12/2026, V7, sin interruptor): como quedo
    // el pronostico de FF en la ultima vuelta y lo que dice el fichero del
    // tablero. Lo pinta Diagnostico solo si `nivel` es AVISO.
    pronosticoDeFf: raw.pronostico_de_ff ?? null,
    // EL MARCADOR DE LA REMONTADA (31/12/2026, V8): a cuánto estamos de
    // Pollo, P(1.º), P(top 2) y el modo de los hitos de LA-ESTRATEGIA.
    // Solo viaja con su interruptor puesto; sin la clave se queda en
    // `null` y RemontadaPanel no pinta nada.
    remontada: raw.marcador_de_la_remontada ?? null,

    // LA ORDEN DEL GESTOR (30/09/2026). A por quién va Pepe, a
    // quién vende para pagarlo y a quién no toca. La leen la
    // CRONOLOGÍA de INICIO y EL PLAN. Sin la clave se queda en
    // `null` y los cuadros dicen que no se publicó.
    orden: raw.orden ?? null,
    cambios: raw.cambios ?? null,

    // Que trae la tanda nueva del Computer en cada reset.
    censoDelReset: raw.censo_del_reset || { available: false },

    // Los veinte del escaparate de cada reset, apuntados con
    // precio, puntos, partidos y pronostico. Una linea al dia que
    // dentro de un mes contesta si nos mejoraba alguno de los que
    // dejamos pasar.
    libroDelEscaparate: raw.libro_del_escaparate || {
      available: false
    },

    // LA LISTA DE LA NOCHE (22/09/2026)
    //
    //   Por quien y cuanto pujaria Pepe si la moneda de la liga
    //   estuviera puesta -en produccion esta quitada-. De mayor
    //   a menor puja, "porque es el que mas duele equivocarse".
    //   La ventana del reset es a las 04:45, y a esa hora el
    //   dueño esta dormido.
    //
    //   No decide nada y no escribe nada: es una sombra.
    listaDeLaNoche: raw.lista_de_la_noche || {
      available: false,
      n: 0,
      mirados: 0,
      filas: []
    },

    // La auditoria que el generador hace de si mismo. Si esto
    // dice que no cuadra, no se decide mirando la pantalla.
    consistency: raw.consistency || { available: false, ok: true, checks: [] },

    /* LOS DOS CUADROS NUEVOS DE MERCADO (13/09/2026, noche)
     *
     * SÍNTOMA
     *
     *   `todaLaLiga` se publicaba con `available: true` y 570
     *   jugadores dentro, y el cuadro enseñaba «No se ha podido
     *   montar la lista de la liga».
     *
     * CAUSA
     *
     *   Esto es una LISTA BLANCA. Copia clave por clave y tira
     *   todo lo que no esté nombrado aquí. El dato llegaba al
     *   navegador, entraba en `raw`, y moría en esta función.
     *
     *   Y peor: `liga.reason` también se perdía, así que el
     *   cuadro ni siquiera podía decir por qué estaba vacío. Se
     *   veía igual que una avería de datos.
     *
     * CONSECUENCIA
     *
     *   Dos cuadros construidos, medidos y con guardias, que en
     *   pantalla no existían. Nadie se entera hasta que alguien
     *   abre la página.
     *
     * Mismo nombre que publica la telemetría, sin traducir: un
     * dato, un nombre (doctrina 39). */
    todaLaLiga: raw.todaLaLiga || {
      available: false,
      players: [],
      reason:
        "La telemetría no publicó `todaLaLiga` en este ciclo."
    },

    /* EL VESTUARIO LIBRE (14/09/2026). La lista de la compra:
       catálogo menos las ocho plantillas.

       Sin dato, `available: false` y los recuentos a cero — NUNCA
       una lista vacía que parezca "no hay nadie libre". Que no se
       pudiera calcular y que no haya libres son cosas distintas,
       y la segunda sería falsa: hay 450. */
    elVestuarioLibre: raw.elVestuarioLibre || {
      available: false,
      players: [],
      vigilados: [],
      total_catalogo: 0,
      con_dueno: 0,
      libres: 0,
      candidatos: 0,
      recuento: {},
      cortes: {},
      reason:
        "La telemetría no publicó `elVestuarioLibre` en este ciclo."
    },

    /* LOS SENTIDOS Y EL CALENDARIO (13/09/2026, noche).

       Mismo nombre que publica la telemetria. Esta funcion es
       una lista blanca: lo que no se nombre aqui muere en `raw`
       y el cuadro sale vacio sin poder decir por que — ya pasó
       con `todaLaLiga`. Hay guardia. */
    /* LA PUERTA DE LOS MÁNAGERS. Sin dato, `available: false`
       y `puerta_cerrada: null` — nunca `true`: «no se pudo
       contar» y «en esta liga nadie vende» son cosas distintas,
       y la segunda cierra el 71 % de la lista de objetivos. */
    laPuertaDeLosManagers: raw.laPuertaDeLosManagers || {
      available: false,
      traspasos: [],
      cuantos: 0,
      puerta_cerrada: null,
      reason:
        "La telemetría no publicó `laPuertaDeLosManagers` en este " +
        "ciclo."
    },

    losRivales: raw.losRivales || {
      available: false,
      managers: [],
      lectura: {},
      reason: "La telemetría no publicó `losRivales` en este ciclo."
    },

    losSentidos: raw.losSentidos || {
      available: false,
      sentidos: [],
      ciego: { hay: false },
      alarma: { hay: false, cuantos: 0, sentidos: [] },
      reason: "La telemetría no publicó `losSentidos` en este ciclo."
    },

    /* ¿LLEGAN LOS LIBROS A GIT? (15/09/2026)

       Es la misma fila que sale en el cuadro de los sentidos, no
       una copia. Sin dato se queda en `null` y la línea de
       AUDITORÍA dice SIN DATO: una telemetría que no lo publicó
       no es "se están guardando". */
    librosGuardados:
      raw.librosGuardados ||
      ((raw.losSentidos || {}).sentidos || []).find(
        (f) => f && f.sentido === "El guardado de los libros"
      ) ||
      null,

    /* LA ALARMA DE LOS SENTIDOS, EN LA BANDA DE ARRIBA.
       Sube al primer nivel a propósito: dentro de `losSentidos`
       sólo la vería quien abriera ese cuadro, y la avería que
       duró 27 días es justo la que nadie va a buscar.

       Sin dato, `hay: false` — nunca `undefined`: una telemetría
       que no publicó la alarma no es "todo bien", pero tampoco
       se inventa un grito. Lo que falta lo dice `reason`. */
    alarmaDeLosSentidos: raw.alarmaDeLosSentidos ||
      (raw.losSentidos || {}).alarma || {
        hay: false,
        cuantos: 0,
        sentidos: [],
        reason:
          "La telemetría no publicó la alarma de los sentidos en " +
          "este ciclo."
      },

    elCalendario: raw.elCalendario || {
      available: false,
      equipos: [],
      reason: "La telemetría no publicó `elCalendario` en este ciclo."
    },

    loNuestroALaVenta: raw.loNuestroALaVenta || {
      available: false,
      players: [],
      reason:
        "La telemetría no publicó `loNuestroALaVenta` en este " +
        "ciclo."
    }
  };
}
