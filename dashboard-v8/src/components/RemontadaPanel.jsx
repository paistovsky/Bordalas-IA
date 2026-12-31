import Tarjeta, { SinDato } from "./Tarjeta";

/* EL MARCADOR DE LA REMONTADA (31/12/2026, V8)
 *
 * La estrategia del 31/12 (docs/LA-ESTRATEGIA.md) cambia de modo en los
 * hitos (J22, J28 y J33) según a cuántos puntos estemos de Pollo. Esta
 * tarjeta dice dónde estamos, en una línea:
 *
 *   «A 95 de Pollo · P(1.º) 3 % · P(top 2) 27 % · Modo: remontada»
 *
 * y debajo, en gris, la J23-2 estimada, lo que queda, las medias de las
 * últimas 8 y lo que diría el próximo hito. Sale de
 * `marcador_de_la_remontada` (src/analysis/el_marcador_de_la_remontada.py),
 * que solo se publica con su interruptor puesto: sin la clave, la tarjeta
 * no existe. Si falta algún dato, lo dice en una línea neutra.
 */

const PILL = {
  REMONTADA: "pill warn",
  SEGUIMOS: "pill ok",
  NORMAL: "pill ok",
  ULTIMO_EMPUJON: "pill warn",
  ASALTO: "pill warn",
  PLATA: "pill crit",
};

export default function RemontadaPanel({ data }) {
  const r = data.remontada;
  if (!r || !r.texto) return null;

  const modo = r.modo || {};
  const pill = modo.texto ? (
    <span className={PILL[modo.modo] || "pill idle"}>
      {String(modo.texto).toUpperCase()}
    </span>
  ) : null;
  const falta = (r.falta || []).filter(Boolean);

  return (
    <Tarjeta
      titulo="LA REMONTADA"
      pregunta="¿A cuánto estamos de Pollo y qué modo toca?"
      pill={pill}
    >
      <p className="c2-frase">{r.texto}</p>
      {r.detalle ? <p className="c2-pie">{r.detalle}</p> : null}
      {falta.length ? <SinDato>Falta: {falta.join(" · ")}</SinDato> : null}
    </Tarjeta>
  );
}
