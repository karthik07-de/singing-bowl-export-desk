import { useState } from 'react'
import { Link, Route, Routes } from 'react-router-dom'
import Header from './components/Header'
import Navigation from './components/Navigation'
import Toast from './components/Toast'
import ConfirmModal from './components/ConfirmModal'
import Dashboard from './pages/Dashboard'
import Leads from './pages/Leads'
import Campaign from './pages/Campaign'
import Settings from './pages/Settings'
import { useApp } from './context/AppContext'

function NotFound() {
  return (
    <div className="card flex flex-col items-center px-6 py-16 text-center">
      <h2 className="text-2xl font-bold text-slate-900">Page not found</h2>
      <p className="mt-2 text-sm text-slate-500">The page you are looking for doesn&apos;t exist.</p>
      <Link to="/" className="btn-primary mt-6">
        Back to Dashboard
      </Link>
    </div>
  )
}

export default function App() {
  const { resetDatabase, addToast } = useApp()
  const [resetOpen, setResetOpen] = useState(false)
  const [resetting, setResetting] = useState(false)

  const handleReset = async () => {
    setResetting(true)
    try {
      await resetDatabase()
      addToast('Database reset successfully.')
      setResetOpen(false)
    } catch (error) {
      addToast(error?.message || 'Something went wrong.', 'error')
    } finally {
      setResetting(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <div className="sticky top-0 z-40">
        <Header onReset={() => setResetOpen(true)} />
        <Navigation />
      </div>

      <main className="mx-auto w-full max-w-7xl px-4 py-6 sm:px-6 sm:py-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/leads" element={<Leads />} />
          <Route path="/campaign" element={<Campaign />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>

      <footer className="border-t border-slate-200 py-6 text-center text-xs text-slate-400">
        Singing Bowl Export Desk · v1.0.0
      </footer>

      <Toast />

      <ConfirmModal
        open={resetOpen}
        onClose={() => setResetOpen(false)}
        onConfirm={handleReset}
        loading={resetting}
        loadingLabel="Resetting..."
        title="Reset Database"
        message="Are you sure you want to reset the database?"
        warning="This will remove all leads, campaigns, and catalog records."
        confirmLabel="Reset Database"
      />
    </div>
  )
}
