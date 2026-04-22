import { useEffect, useState } from 'react'
import { api } from '../lib/api'

export function WorkflowsPage() {
  const [workflows, setWorkflows] = useState<string[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [json, setJson] = useState<string>('')
  const [err, setErr] = useState<string | null>(null)

  async function refresh() {
    const r = await api.listWorkflows()
    setWorkflows(r.workflows)
    if (!selected && r.workflows.length) setSelected(r.workflows[0])
  }

  useEffect(() => {
    void refresh().catch((e) => setErr(String(e)))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    if (!selected) return
    void (async () => {
      try {
        setErr(null)
        const wf = await api.getWorkflow(selected)
        setJson(JSON.stringify(wf, null, 2))
      } catch (e) {
        setErr(String(e))
      }
    })()
  }, [selected])

  return (
    <div className="grid grid-cols-1 gap-6 xl:grid-cols-[320px_1fr]">
      <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
        <div className="mb-4 flex items-center justify-between">
          <div className="text-lg font-semibold">Workflows</div>
          <button
            onClick={() => void refresh()}
            className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-1.5 text-xs font-semibold text-zinc-200 hover:bg-zinc-900"
          >
            Refresh
          </button>
        </div>

        <div className="space-y-2">
          {workflows.map((w) => (
            <button
              key={w}
              onClick={() => setSelected(w)}
              className={`w-full rounded-lg border px-3 py-2 text-left text-sm ${
                selected === w
                  ? 'border-violet-500 bg-violet-500/10 text-white'
                  : 'border-zinc-800 bg-zinc-950 text-zinc-300 hover:bg-zinc-900'
              }`}
            >
              {w}
            </button>
          ))}
          {workflows.length === 0 ? <div className="text-sm text-zinc-500">No workflows found.</div> : null}
        </div>
      </section>

      <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
        <div className="mb-4 text-lg font-semibold">Workflow JSON</div>
        {err ? <div className="mb-3 text-sm text-red-300">{err}</div> : null}
        <textarea
          value={json}
          readOnly
          className="h-[70vh] w-full rounded-lg border border-zinc-800 bg-zinc-950 p-3 font-mono text-xs text-zinc-200"
        />
      </section>
    </div>
  )
}

