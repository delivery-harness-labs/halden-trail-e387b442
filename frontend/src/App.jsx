import { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL || "";

// The backend first; the snapshot written at release when the backend is asleep or not deployed.
async function load() {
  if (API) {
    try {
      const r = await fetch(`${API}/api/product`, { signal: AbortSignal.timeout(8000) });
      if (r.ok) return { data: await r.json(), source: "live backend" };
    } catch (e) { /* fall through to the snapshot */ }
  }
  const r = await fetch("/product.json");
  return { data: await r.json(), source: "release snapshot" };
}

function Section({ title, count, children }) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
      <h2 className="mb-4 flex items-baseline gap-2 text-lg font-semibold">
        {title}
        {count !== undefined && <span className="text-sm font-normal text-slate-500">{count}</span>}
      </h2>
      {children}
    </section>
  );
}

function Pill({ children, tone = "slate" }) {
  const tones = {
    slate: "bg-slate-100 text-slate-700", green: "bg-emerald-100 text-emerald-800",
    amber: "bg-amber-100 text-amber-800",
  };
  return <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${tones[tone]}`}>{children}</span>;
}

export default function App() {
  const [state, setState] = useState({ data: null, source: "", error: "" });
  useEffect(() => {
    load().then((s) => setState({ ...s, error: "" }))
      .catch((e) => setState({ data: null, source: "", error: String(e) }));
  }, []);
  const p = state.data;
  if (state.error) return <p className="p-10 text-red-700">Could not load the product: {state.error}</p>;
  if (!p) return <p className="p-10 text-slate-500">Loading…</p>;
  const live = p.releases?.[p.releases.length - 1];

  return (
    <main className="mx-auto max-w-5xl space-y-6 px-4 py-10">
      <header className="space-y-2">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-3xl font-bold tracking-tight">{p.client}</h1>
          {live && <Pill tone="green">live: v{live.version}</Pill>}
          <Pill>{state.source}</Pill>
        </div>
        <p className="max-w-3xl text-slate-600">{p.summary}</p>
        <p className="text-xs text-slate-400">Product {p.product_id} · built and released by the Verified Delivery Harness</p>
      </header>

      <Section title="Rules the software follows" count={p.rules.length}>
        <ul className="divide-y divide-slate-100">
          {p.rules.map((r) => (
            <li key={r.id} className="flex gap-4 py-3">
              <span className="w-12 shrink-0 font-mono text-sm font-semibold text-indigo-700">{r.id}</span>
              <div>
                <p className="text-sm">{r.text}</p>
                <p className="mt-1 text-xs text-slate-400">source: {r.source}</p>
              </div>
            </li>
          ))}
        </ul>
      </Section>

      <div className="grid gap-6 md:grid-cols-2">
        <Section title="Numbers" count={Object.keys(p.params).length}>
          <dl className="space-y-2 text-sm">
            {Object.entries(p.params).map(([k, v]) => (
              <div key={k} className="flex justify-between gap-4">
                <dt className="font-mono text-slate-600">{k}</dt>
                <dd className="font-semibold">{typeof v === "object" ? JSON.stringify(v) : String(v)}</dd>
              </div>
            ))}
          </dl>
        </Section>
        <Section title="Decisions taken where nobody answered" count={p.defaults.length}>
          <ul className="space-y-3 text-sm">
            {p.defaults.map((d) => (
              <li key={d.id}>
                <p>{d.decision}</p>
                <p className="mt-0.5 text-xs text-slate-400">{d.reason}</p>
              </li>
            ))}
          </ul>
        </Section>
      </div>

      <Section title="Releases" count={p.releases.length}>
        <table className="w-full text-left text-sm">
          <thead className="text-xs uppercase text-slate-400">
            <tr><th className="py-2">Version</th><th>Gate</th><th>Planted bugs caught</th><th>Commit</th><th>Run</th></tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {p.releases.map((r) => (
              <tr key={r.version}>
                <td className="py-2 font-semibold">v{r.version}</td>
                <td><Pill tone={r.checks_passed === r.checks_total ? "green" : "amber"}>
                  {r.checks_passed} of {r.checks_total} checks</Pill></td>
                <td>{r.bugs_planted ? `${r.bugs_caught} of ${r.bugs_planted}` : "not run"}</td>
                <td className="font-mono text-xs">{(r.commit || "").slice(0, 10)}</td>
                <td className="text-xs text-slate-500">{r.run_id}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {live?.known_gaps?.length > 0 && (
          <div className="mt-4 rounded-lg bg-amber-50 p-4 text-sm text-amber-900">
            <p className="font-semibold">Known gaps in v{live.version}</p>
            <ul className="mt-1 list-disc pl-5">
              {live.known_gaps.map((g, i) => <li key={i}>rule {g.rule}: the app {g.miss}</li>)}
            </ul>
          </div>
        )}
      </Section>
    </main>
  );
}
