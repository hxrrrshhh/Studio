import { NavLink } from 'react-router-dom'

const linkBase =
  'flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-zinc-300 hover:bg-zinc-800 hover:text-white'
const linkActive = 'bg-zinc-800 text-white'

export function Sidebar() {
  return (
    <aside className="flex h-full w-64 flex-col border-r border-zinc-800 bg-zinc-950">
      <div className="px-4 py-4">
        <div className="text-lg font-semibold text-white">AI Studio</div>
        <div className="text-xs text-zinc-400">Local ComfyUI + HF Hub</div>
      </div>

      <nav className="flex flex-1 flex-col gap-1 px-3">
        <NavLink to="/" end className={({ isActive }) => `${linkBase} ${isActive ? linkActive : ''}`}>
          Generate
        </NavLink>
        <NavLink to="/models" className={({ isActive }) => `${linkBase} ${isActive ? linkActive : ''}`}>
          Models
        </NavLink>
        <NavLink to="/workflows" className={({ isActive }) => `${linkBase} ${isActive ? linkActive : ''}`}>
          Workflows
        </NavLink>
        <NavLink to="/monitor" className={({ isActive }) => `${linkBase} ${isActive ? linkActive : ''}`}>
          System Monitor
        </NavLink>
      </nav>

      <div className="border-t border-zinc-800 px-4 py-3 text-xs text-zinc-500">
        Tip: set <span className="font-mono">VITE_API_BASE</span> if needed
      </div>
    </aside>
  )
}

