import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { AppShell } from './app/AppShell'
import { GeneratePage } from './pages/GeneratePage'
import { ModelsPage } from './pages/ModelsPage'
import { WorkflowsPage } from './pages/WorkflowsPage'
import { MonitorPage } from './pages/MonitorPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppShell />}>
          <Route path="/" element={<GeneratePage />} />
          <Route path="/models" element={<ModelsPage />} />
          <Route path="/workflows" element={<WorkflowsPage />} />
          <Route path="/monitor" element={<MonitorPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
