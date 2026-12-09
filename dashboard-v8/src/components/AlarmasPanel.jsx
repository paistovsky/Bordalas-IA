import Tarjeta from "./Tarjeta";

/* LAS ALARMAS (05/12/2026, V2)
 *
 * Lo que Pepe marca como «pide criterio»: un hueco en el once guardado,
 * un titular tocado o por debajo del 50 %, una puja viva por uno que no
 * está ok, la caja justa a menos de 64 h, un candidato del criterio en el
 * mercado del Computer y una plantilla corta o sin recambio. Sale de
 * `alarmas` (src/telemetry/las_alarmas.py), que solo se publica con
 * BORDALAS_LAS_ALARMAS puesto.
 *
 * Va arriba del todo en INICIO y NO PINTA NADA si no hay alarmas: sin
 * la clave, con la clave vacía o sin ninguna con texto, el panel no
 * existe. Lo urgente primero (ya viene ordenado).
 *
 * V3 (09/12/2026): con la ronda en juego, lo del once llega como INFO
 * («el once no se toca») y se pinta en gris; lo que no se pudo mirar
 * llega como una alarma más («No se pudo mirar ...»), así que un fallo
 * ya no deja el panel callado.
 */

const COLOR = { urgente: "var(--crit)", aviso: "var(--warn)", info: "var(--dim)" };
const NOMBRE = { urgente: "URGENTE", aviso: "AVISO", info: "INFO" };

function cuando(iso) {
  try {
    if (!iso) return "";
    // Solo el día (el del parte médico): sin hora inventada.
    const dia = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
    if (dia) return `${dia[3]}/${dia[2]}`;
    return new Date(iso).toLocaleString("es-ES", {
      timeZone: "Europe/Madrid", weekday: "short", day: "2-digit",
      month: "2-digit", hour: "2-digit", minute: "2-digit",
    });
  } catch {
    return iso || "";
  }
}

export default function AlarmasPanel({ data }) {
  const parte = data.alarmas;
  const lista = (parte?.alarmas || []).filter((a) => a && a.texto);
  if (!lista.length) return null;

  const urgentes = lista.filter((a) => a.gravedad === "urgente").length;
  const avisos = lista.filter((a) => a.gravedad !== "urgente" && a.gravedad !== "info").length;
  const infos = lista.length - urgentes - avisos;

  let pill;
  if (urgentes) pill = <span className="pill crit">{`${urgentes} URGENTE${urgentes > 1 ? "S" : ""}`}</span>;
  else if (avisos) pill = <span className="pill warn">{`${avisos} AVISO${avisos > 1 ? "S" : ""}`}</span>;
  else pill = <span className="pill idle">{`${infos} INFO`}</span>;

  return (
    <Tarjeta
      titulo="ALARMAS"
      pregunta="¿Qué pide criterio ahora?"
      pill={pill}
    >
      <ul className="c2-reglas">
        {lista.map((a, i) => (
          <li key={`${a.clave || a.tipo}-${i}`}>
            <span
              className="c2-punto"
              aria-hidden="true"
              style={{ background: COLOR[a.gravedad] || "var(--warn)" }}
            />
            <span>
              <strong>{NOMBRE[a.gravedad] || "AVISO"}</strong>
              {" — "}
              {a.texto}
              {a.desde ? (
                <span style={{ opacity: 0.7 }}> · desde {cuando(a.desde)}</span>
              ) : null}
            </span>
          </li>
        ))}
      </ul>
    </Tarjeta>
  );
}
