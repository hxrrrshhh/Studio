## Local AI Studio (ComfyUI + FastAPI + React)

Desktop/web hybrid **local AI Studio** that:
- Runs **FastAPI** backend for job queue + model manager + system monitor
- Uses **ComfyUI** as the generation engine (managed by backend if configured)
- Provides a **React + Tailwind + Zustand** dashboard UI

### Project structure
- `backend/`: FastAPI service
- `frontend/`: React dashboard
- `models/`: model storage (`checkpoints/`, `video/`, `lora/`)
- `outputs/`: generated outputs (`images/`, `videos/`)
- `workflows/`: ComfyUI workflow JSON templates
- `scripts/`: helper start scripts

### Quick start (Windows PowerShell)

1. (Optional) Point the backend at your ComfyUI folder:

```powershell
$env:AISTUDIO_COMFYUI_DIR="C:\path\to\ComfyUI"
```

2. Start everything:

```powershell
.\scripts\start-all.ps1
```

- Frontend dev server: `http://127.0.0.1:5173`
- Backend API: `http://127.0.0.1:8787`

### Notes
- ComfyUI must have the nodes referenced by `workflows/*.json` installed.
- The sample video workflow is a template; adapt node `class_type` to your installed video nodes (Wan/LTX/etc).

