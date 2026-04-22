import { useEffect, useMemo, useState } from 'react'
import { api } from '../lib/api'
import { useStudioStore } from '../state/useStudioStore'

export function ModelsPage() {
  const { refreshJobs } = useStudioStore()
  const [q, setQ] = useState('stable diffusion')
  const [results, setResults] = useState<Array<{ repo_id: string; likes?: number; downloads?: number }>>([])
  const [local, setLocal] = useState<Array<{ kind: string; path: string; name: string; size_mb: number }>>([])
  const [kind, setKind] = useState<'checkpoints' | 'lora' | 'video'>('checkpoints')
  const [err, setErr] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  async function refreshLocal() {
    const r = await api.localModels()
    setLocal(r.models)
  }

  useEffect(() => {
    void refreshLocal()
  }, [])

  async function search() {
    setErr(null)
    setBusy(true)
    try {
      const r = await api.searchModels(q)
      setResults(r)
    } catch (e) {
      setErr(String(e))
    } finally {
      setBusy(false)
    }
  }

  async function download(repo_id: string) {
    setErr(null)
    setBusy(true)
    try {
      await api.downloadModel({ repo_id, kind })
      await refreshJobs()
      await refreshLocal()
    } catch (e) {
      setErr(String(e))
    } finally {
      setBusy(false)
    }
  }

  const localByKind = useMemo(() => {
    const map = new Map<string, typeof local>()
    for (const m of local) map.set(m.kind, [...(map.get(m.kind) ?? []), m])
    return map
  }, [local])

  return (
    <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
      <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
        <div className="mb-4 text-lg font-semibold">Model Marketplace (Hugging Face)</div>
        <div className="flex flex-col gap-3">
          <div className="grid grid-cols-1 gap-3 md:grid-cols-[1fr_180px_120px]">
            <input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-sm"
              placeholder="Search models…"
            />
            <select
              value={kind}
              onChange={(e) => setKind(e.target.value as any)}
              className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-sm"
            >
              <option value="checkpoints">Image (checkpoint)</option>
              <option value="lora">LoRA</option>
              <option value="video">Video</option>
            </select>
            <button
              onClick={search}
              disabled={busy}
              className="rounded-lg bg-zinc-200 px-4 py-2 text-sm font-semibold text-zinc-950 hover:bg-white disabled:opacity-50"
            >
              Search
            </button>
          </div>

          {err ? <div className="text-sm text-red-300">{err}</div> : null}

          <div className="max-h-[60vh] overflow-auto rounded-lg border border-zinc-800">
            <table className="w-full text-left text-sm">
              <thead className="sticky top-0 bg-zinc-950 text-zinc-300">
                <tr>
                  <th className="px-3 py-2">Repo</th>
                  <th className="px-3 py-2">Likes</th>
                  <th className="px-3 py-2">Downloads</th>
                  <th className="px-3 py-2"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800">
                {results.map((m) => (
                  <tr key={m.repo_id} className="bg-zinc-900/10">
                    <td className="px-3 py-2 font-mono text-xs text-zinc-200">{m.repo_id}</td>
                    <td className="px-3 py-2 text-zinc-400">{m.likes ?? '-'}</td>
                    <td className="px-3 py-2 text-zinc-400">{m.downloads ?? '-'}</td>
                    <td className="px-3 py-2 text-right">
                      <button
                        onClick={() => download(m.repo_id)}
                        disabled={busy}
                        className="rounded-lg bg-violet-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-violet-500 disabled:opacity-50"
                      >
                        Download
                      </button>
                    </td>
                  </tr>
                ))}
                {results.length === 0 ? (
                  <tr>
                    <td className="px-3 py-3 text-zinc-500" colSpan={4}>
                      Run a search to see results.
                    </td>
                  </tr>
                ) : null}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
        <div className="mb-4 flex items-center justify-between">
          <div className="text-lg font-semibold">Local Models</div>
          <button
            onClick={() => void refreshLocal()}
            className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-1.5 text-xs font-semibold text-zinc-200 hover:bg-zinc-900"
          >
            Refresh
          </button>
        </div>

        {(['checkpoints', 'lora', 'video'] as const).map((k) => (
          <div key={k} className="mb-5">
            <div className="mb-2 text-sm font-semibold text-zinc-200">{k}</div>
            <div className="space-y-2">
              {(localByKind.get(k) ?? []).map((m) => (
                <div key={m.path} className="rounded-lg border border-zinc-800 bg-zinc-950 px-3 py-2">
                  <div className="flex items-center justify-between">
                    <div className="font-mono text-xs text-zinc-200">{m.name}</div>
                    <div className="text-xs text-zinc-500">{m.size_mb} MB</div>
                  </div>
                  <div className="mt-1 text-xs text-zinc-500">{m.path}</div>
                </div>
              ))}
              {(localByKind.get(k) ?? []).length === 0 ? (
                <div className="text-sm text-zinc-500">No files detected.</div>
              ) : null}
            </div>
          </div>
        ))}
      </section>
    </div>
  )
}

