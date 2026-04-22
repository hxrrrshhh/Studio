import { useEffect, useMemo, useState } from 'react'
import { api, outputsUrl } from '../lib/api'
import { useStudioStore } from '../state/useStudioStore'

export function GeneratePage() {
  const { jobs, refreshJobs } = useStudioStore()
  const [workflow, setWorkflow] = useState('sample_image.json')
  const [mode, setMode] = useState<'image' | 'video'>('image')
  const [prompt, setPrompt] = useState('a cinematic photo of a futuristic city, ultra detailed')
  const [negativePrompt, setNegativePrompt] = useState('blurry, low quality')
  const [width, setWidth] = useState(768)
  const [height, setHeight] = useState(768)
  const [steps, setSteps] = useState(24)
  const [seed, setSeed] = useState(42)
  const [ckptName, setCkptName] = useState('model.safetensors')
  const [inputImageFile, setInputImageFile] = useState<File | null>(null)
  const [inputImageName, setInputImageName] = useState<string>('')
  const [fps, setFps] = useState(12)
  const [numFrames, setNumFrames] = useState(24)
  const [videoModelName, setVideoModelName] = useState('ltx-video')
  const [workflows, setWorkflows] = useState<string[]>([])
  const [err, setErr] = useState<string | null>(null)

  const lastGen = useMemo(() => jobs.find((j) => j.type === 'generate'), [jobs])
  const saved = (lastGen?.result?.saved as string[] | undefined) ?? []

  useEffect(() => {
    void (async () => {
      try {
        const wf = await api.listWorkflows()
        setWorkflows(wf.workflows)
      } catch (e) {
        setErr(String(e))
      }
    })()
  }, [])

  async function onRun() {
    setErr(null)
    try {
      let inputImage = inputImageName
      if (mode === 'video' && inputImageFile) {
        const up = await api.uploadAsset(inputImageFile)
        inputImage = up.filename
        setInputImageName(up.filename)
      }
      await api.generate({
        workflow_name: workflow,
        mode,
        template_values: {
          prompt,
          negative_prompt: negativePrompt,
          width,
          height,
          steps,
          seed,
          ckpt_name: ckptName,
          input_image: inputImage,
          fps,
          num_frames: numFrames,
          video_model_name: videoModelName,
        },
      })
      await refreshJobs()
    } catch (e) {
      setErr(String(e))
    }
  }

  return (
    <div className="grid grid-cols-1 gap-6 xl:grid-cols-[420px_1fr]">
      <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
        <div className="mb-4 text-lg font-semibold">Generate</div>

        <div className="grid gap-3">
          <label className="grid gap-1 text-sm">
            <span className="text-zinc-300">Workflow</span>
            <select
              value={workflow}
              onChange={(e) => setWorkflow(e.target.value)}
              className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
            >
              {workflows.map((w) => (
                <option key={w} value={w}>
                  {w}
                </option>
              ))}
            </select>
          </label>

          <div className="grid grid-cols-2 gap-3">
            <label className="grid gap-1 text-sm">
              <span className="text-zinc-300">Mode</span>
              <select
                value={mode}
                onChange={(e) => setMode(e.target.value as any)}
                className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
              >
                <option value="image">Image</option>
                <option value="video">Video</option>
              </select>
            </label>
            <label className="grid gap-1 text-sm">
              <span className="text-zinc-300">Checkpoint name</span>
              <input
                value={ckptName}
                onChange={(e) => setCkptName(e.target.value)}
                className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
                placeholder="e.g. sd15.safetensors"
              />
            </label>
          </div>

          <label className="grid gap-1 text-sm">
            <span className="text-zinc-300">Prompt</span>
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="min-h-28 rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
            />
          </label>

          <label className="grid gap-1 text-sm">
            <span className="text-zinc-300">Negative prompt</span>
            <input
              value={negativePrompt}
              onChange={(e) => setNegativePrompt(e.target.value)}
              className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
            />
          </label>

          <div className="grid grid-cols-2 gap-3">
            <label className="grid gap-1 text-sm">
              <span className="text-zinc-300">Width</span>
              <input
                type="number"
                value={width}
                onChange={(e) => setWidth(Number(e.target.value))}
                className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
              />
            </label>
            <label className="grid gap-1 text-sm">
              <span className="text-zinc-300">Height</span>
              <input
                type="number"
                value={height}
                onChange={(e) => setHeight(Number(e.target.value))}
                className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
              />
            </label>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <label className="grid gap-1 text-sm">
              <span className="text-zinc-300">Steps</span>
              <input
                type="number"
                value={steps}
                onChange={(e) => setSteps(Number(e.target.value))}
                className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
              />
            </label>
            <label className="grid gap-1 text-sm">
              <span className="text-zinc-300">Seed</span>
              <input
                type="number"
                value={seed}
                onChange={(e) => setSeed(Number(e.target.value))}
                className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
              />
            </label>
          </div>

          {mode === 'video' ? (
            <div className="grid gap-3 rounded-lg border border-zinc-800 bg-zinc-950/40 p-3">
              <div className="text-sm font-semibold text-zinc-200">Video inputs</div>
              <label className="grid gap-1 text-sm">
                <span className="text-zinc-300">Input image (upload)</span>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setInputImageFile(e.target.files?.[0] ?? null)}
                  className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-sm"
                />
                <div className="text-xs text-zinc-500">
                  Uploads into ComfyUI <span className="font-mono">input/</span> (when configured), then uses the
                  filename in the workflow.
                </div>
              </label>

              <div className="grid grid-cols-2 gap-3">
                <label className="grid gap-1 text-sm">
                  <span className="text-zinc-300">FPS</span>
                  <input
                    type="number"
                    value={fps}
                    onChange={(e) => setFps(Number(e.target.value))}
                    className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
                  />
                </label>
                <label className="grid gap-1 text-sm">
                  <span className="text-zinc-300">Frames</span>
                  <input
                    type="number"
                    value={numFrames}
                    onChange={(e) => setNumFrames(Number(e.target.value))}
                    className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
                  />
                </label>
              </div>

              <label className="grid gap-1 text-sm">
                <span className="text-zinc-300">Video model name</span>
                <input
                  value={videoModelName}
                  onChange={(e) => setVideoModelName(e.target.value)}
                  className="rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2"
                />
              </label>
            </div>
          ) : null}

          <button
            onClick={onRun}
            className="mt-2 rounded-lg bg-violet-600 px-4 py-2 text-sm font-semibold text-white hover:bg-violet-500"
          >
            Run (background)
          </button>

          {err ? <div className="text-sm text-red-300">{err}</div> : null}
        </div>
      </section>

      <section className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
        <div className="mb-4 flex items-center justify-between">
          <div className="text-lg font-semibold">Outputs</div>
          <div className="text-xs text-zinc-400">
            {lastGen ? `${lastGen.status} • job ${lastGen.id.slice(0, 8)}` : 'No jobs yet'}
          </div>
        </div>

        {saved.length === 0 ? (
          <div className="text-sm text-zinc-400">Generated files will appear here (from ComfyUI Save nodes).</div>
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
            {saved.map((p) => {
              const url = outputsUrl(p)
              const isVideo = p.toLowerCase().endsWith('.mp4') || p.toLowerCase().endsWith('.webm')
              return (
                <div key={p} className="overflow-hidden rounded-lg border border-zinc-800 bg-zinc-950">
                  <div className="border-b border-zinc-800 px-3 py-2 text-xs text-zinc-400">{p}</div>
                  <div className="p-3">
                    {isVideo ? (
                      <video src={url} controls className="w-full rounded-md" />
                    ) : (
                      <img src={url} className="w-full rounded-md" />
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </section>
    </div>
  )
}

