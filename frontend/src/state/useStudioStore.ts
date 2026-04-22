import { create } from 'zustand'
import { api, type Job } from '../lib/api'

type StudioState = {
  jobs: Job[]
  lastJobsRefreshAt?: number
  refreshJobs: () => Promise<void>
}

export const useStudioStore = create<StudioState>((set) => ({
  jobs: [],
  async refreshJobs() {
    const data = await api.jobs()
    set({ jobs: data.jobs, lastJobsRefreshAt: Date.now() })
  },
}))

