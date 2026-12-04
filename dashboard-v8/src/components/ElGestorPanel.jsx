import Tarjeta, { SinDato } from "./Tarjeta";

/* EL GESTOR (04/12/2026)
 *
 * El dueño, 04/12: «Todo al panel web». Lo que hacen los agentes
 * del gestor (el marcador de la carrera, el parte, la caza del
 * medio, el guardián del once, los laboratorios), lo más reciente
 * arriba. Sale de `gestor` (docs/EL-PANEL-DEL-GESTOR.json). Lo
 * urgente, además, va al chat.
 */

const ETIQUETA = {
  urgente: "URGENTE",
  marcador: "MARCADOR",
  parte: "PARTE",
  mercado: "MERCADO",
  once: "ONCE",
  lab: "LABORATORIO",
  hecho: "HECHO",
};

function cuando(iso) {
  try {
    return new Date(iso).toLocaleString("es-ES", {
      timeZone: "Europe/Madrid", weekday: "short", day: "2-digit",
      month: "2-digit", hour: "2-digit", minute: "2-digit",
    });
  } catch {
    return iso || "";
  }
}

export default function ElGestorPanel({ data }) {
  const g = data.gestor;
  if (!g) return null;
  const entradas = (g.entradas || []).filter((e) => e && (e.titulo || e.texto));

  return (
    <Tarjeta
      titulo="EL GESTOR"
      pregunta="¿Qué ha hecho y qué ha visto hoy?"
      pill={entradas.length ? <span className="c2-pill">{entradas.length}</span> : null}
    >
      {!entradas.length ? (
        <SinDato>{g.error ? "No se pudo leer el parte del gestor." : "Aún no hay entradas."}</SinDato>
      ) : (
        <ul className="c2-reglas">
          {entradas.map((e, i) => (
            <li key={`${e.fecha}-${i}`}>
              <span className="c2-punto" aria-hidden="true" />
              <span>
                <strong>{cuando(e.fecha)} · {ETIQUETA[e.tipo] || (e.tipo || "").toUpperCase()}</strong>
                {e.titulo ? <> — <strong>{e.titulo}</strong></> : null}
                {e.texto ? <div style={{ whiteSpace: "pre-line", opacity: 0.9 }}>{e.texto}</div> : null}
              </span>
            </li>
          ))}
        </ul>
      )}
    </Tarjeta>
  );
}
