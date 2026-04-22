import { useEffect, useState } from 'react'
import { api } from '../lib/api'

type Stats = Awaited<ReturnType<typeof api.systemStats>>

function StatCard(props: { title: string; value: string; sub?: string }) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
      <div className="text-sm font-semibold text-zinc-200">{props.title}</div>
      <div className="mt-2 text-3xl font-semibold text-white">{props.value}</div>
      {props.sub ? <div className="mt-2 text-xs text-zinc-500">{props.sub}</div> : null}
    </div>
  )
}

export function MonitorPage() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [err, setErr] = useState<string | null>(null)

  useEffect(() => {
    let alive = true
    async function tick() {
      try {
        const s = await api.systemStats()
        if (alive) {
          setStats(s)
          setErr(null)
        }
      } catch (e) {
        if (alive) setErr(String(e))
      }
    }
    void tick()
    const t = window.setInterval(() => void tick(), 1200)
    return () => {
      alive = false
      window.clearInterval(t)
    }
  }, [])

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <div className="text-lg font-semibold">System Monitor</div>
          <div className="text-sm text-zinc-500">Auto-refresh ~1.2s</div>
        </div>
      </div>

      {err ? (
        <div className="rounded-xl border border-red-900/60 bg-red-950/30 p-4 text-sm text-red-200">{err}</div>
      ) : null}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
        <StatCard title="CPU" value={`${stats?.cpu?.percent ?? '-'}%`} />
        <StatCard
          title="RAM"
          value={`${stats?.ram?.percent ?? '-'}%`}
          sub={
            stats?.ram ? `${stats.ram.used_gb.toFixed(1)} / ${stats.ram.total_gb.toFixed(1)} GB` : undefined
          }
        />
        <StatCard
          title="Disk"
          value={`${stats?.disk?.percent ?? '-'}%`}
          sub={
            stats?.disk ? `${stats.disk.used_gb.toFixed(1)} / ${stats.disk.total_gb.toFixed(1)} GB` : 'n/a'
          }
        />
        <StatCard
          title="GPU"
          value={stats?.gpu ? `${stats.gpu.utilization_gpu}%` : 'n/a'}
          sub={
            stats?.gpu
              ? `${stats.gpu.name} • ${Math.round(stats.gpu.memory_used_mb)} / ${Math.round(
                  stats.gpu.memory_total_mb,
                )} MB • ${Math.round(stats.gpu.temperature_c)}°C`
              : 'nvidia-smi not available'
          }
        />
      </div>
    </div>
  )
}

