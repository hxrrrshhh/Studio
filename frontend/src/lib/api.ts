const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://127.0.0.1:8787'

export type JobStatus = 'queued' | 'running' | 'succeeded' | 'failed' | 'cancelled'
export type JobType = 'download_model' | 'generate' | 'install_requirements'

export type Job = {
  id: string
  type: JobType
  status: JobStatus
  created_at: string
  started_at?: string | null
  finished_at?: string | null
  progress?: number | null
  message?: string | null
  error?: { message: string; details?: unknown } | null
  input?: Record<string, unknown> | null
  result?: Record<string, unknown> | null
}

async function http<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
  })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(`${res.status} ${res.statusText}${text ? ` - ${text}` : ''}`)
  }
  return (await res.json()) as T
}

export const api = {
  health: () => http<{ ok: boolean }>('/health'),

  systemStats: () => http<{ cpu: any; ram: any; disk: any; gpu: any }>('/system/stats'),

  listWorkflows: () => http<{ workflows: string[] }>('/workflows'),
  getWorkflow: (name: string) => http<Record<string, any>>(`/workflows/${encodeURIComponent(name)}`),

  searchModels: (query: string) =>
    http<Array<{ repo_id: string; likes?: number; downloads?: number; last_modified?: string }>>(
      `/models/search?query=${encodeURIComponent(query)}`,
    ),
  localModels: () => http<{ models: Array<{ kind: string; path: string; name: string; size_mb: number }> }>('/models/local'),
  downloadModel: (body: { repo_id: string; kind: 'checkpoints' | 'lora' | 'video'; revision?: string | null }) =>
    http<Job>('/models/download', { method: 'POST', body: JSON.stringify(body) }),

  uploadAsset: async (file: File) => {
    const fd = new FormData()
    fd.append('file', file)
    const res = await fetch(`${API_BASE}/assets/upload`, { method: 'POST', body: fd })
    if (!res.ok) {
      const text = await res.text().catch(() => '')
      throw new Error(`${res.status} ${res.statusText}${text ? ` - ${text}` : ''}`)
    }
    return (await res.json()) as { filename: string; bytes: number; saved_to: string; hint: string }
  },

  generate: (body: { workflow_name: string; mode: 'image' | 'video'; template_values: Record<string, any> }) =>
    http<Job>('/generate', { method: 'POST', body: JSON.stringify(body) }),

  jobs: () => http<{ jobs: Job[] }>('/jobs'),
  job: (id: string) => http<Job>(`/jobs/${encodeURIComponent(id)}`),
  cancelJob: (id: string) => http<{ ok: boolean }>(`/jobs/${encodeURIComponent(id)}/cancel`, { method: 'POST' }),
}

export function outputsUrl(relPath: string) {
  // Backend serves /static/outputs/<...> relative to workspace outputs folder
  const p = relPath.replaceAll('\\', '/')
  const idx = p.indexOf('outputs/')
  const suffix = idx >= 0 ? p.slice(idx + 'outputs/'.length) : p
  return `${API_BASE}/static/outputs/${suffix}`
}

