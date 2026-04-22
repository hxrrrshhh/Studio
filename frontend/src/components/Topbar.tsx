import { useEffect } from 'react'
import { useStudioStore } from '../state/useStudioStore'

export function Topbar() {
  const { jobs, refreshJobs } = useStudioStore()
  const running = jobs.filter((j) => j.status === 'running' || j.status === 'queued').length

  useEffect(() => {
    void refreshJobs()
    const t = window.setInterval(() => void refreshJobs(), 1500)
    return () => window.clearInterval(t)
  }, [refreshJobs])

  return (
    <header className="flex items-center justify-between border-b border-zinc-800 bg-zinc-950 px-5 py-3">
      <div className="text-sm text-zinc-300">
        Jobs: <span className="font-semibold text-white">{running}</span> running/queued
      </div>
      <div className="text-xs text-zinc-500">Backend: http://127.0.0.1:8787</div>
    </header>
  )
}

