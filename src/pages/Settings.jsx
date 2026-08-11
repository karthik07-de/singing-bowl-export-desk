import { Search, Mail, Settings2, ShieldCheck, CheckCircle2, XCircle } from 'lucide-react'
import { useApp } from '../context/AppContext'

const API_SECTIONS = [
  {
    title: 'Search API',
    provider: 'SERPAPI',
    icon: Search,
    note: 'Search engine provider used to discover business contact pages.',
  },
  {
    title: 'Email Provider',
    provider: 'Gmail',
    icon: Mail,
    note: 'Sends catalog outreach emails to your leads.',
  },
]

export default function Settings() {
  const { integrations } = useApp()
  const statusFor = (key) => {
    const provider = integrations?.[key]
    if (!provider) return { label: 'Checking...', connected: false, loading: true }
    return {
      label: provider.connected ? 'Connected' : 'Not connected',
      connected: provider.connected,
      loading: false,
    }
  }
  const search = statusFor('search_api')
  const email = statusFor('email')
  const statuses = { 'Search API': search, 'Email Provider': email }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Settings</h2>
        <p className="mt-1 text-sm text-slate-500">
          Manage your integrations and application information.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {API_SECTIONS.map(({ title, provider, icon: Icon, note }) => {
          const status = statuses[title]
          return (
          <section key={title} className="card p-5 sm:p-6">
            <div className="flex items-center gap-3">
              <div className="rounded-xl bg-teal-50 p-3 text-teal-600">
                <Icon className="h-6 w-6" />
              </div>
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-700">{title}</h3>
            </div>
            <dl className="mt-5 space-y-3">
              <div className="flex items-center justify-between rounded-xl bg-slate-50 px-4 py-3">
                <dt className="text-sm text-slate-500">Provider</dt>
                <dd className="text-sm font-semibold text-slate-900">{provider}</dd>
              </div>
              <div className="flex items-center justify-between rounded-xl bg-slate-50 px-4 py-3">
                <dt className="text-sm text-slate-500">Status</dt>
                <dd
                  className={`inline-flex items-center gap-1.5 text-sm font-semibold ${
                    status.loading
                      ? 'text-slate-400'
                      : status.connected
                        ? 'text-emerald-600'
                        : 'text-red-600'
                  }`}
                >
                  {!status.loading &&
                    (status.connected ? (
                      <CheckCircle2 className="h-4 w-4" />
                    ) : (
                      <XCircle className="h-4 w-4" />
                    ))}
                  {status.label}
                </dd>
              </div>
            </dl>
            <p className="mt-3 text-xs text-slate-400">{note}</p>
          </section>
          )
        })}

        <section className="card p-5 sm:p-6 lg:col-span-2">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-amber-50 p-3 text-amber-600">
              <Settings2 className="h-6 w-6" />
            </div>
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-700">Application</h3>
          </div>
          <dl className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div className="rounded-xl bg-slate-50 px-4 py-3">
              <dt className="text-sm text-slate-500">Application</dt>
              <dd className="mt-0.5 text-sm font-semibold text-slate-900">
                Singing Bowl Export Desk
              </dd>
            </div>
            <div className="rounded-xl bg-slate-50 px-4 py-3">
              <dt className="text-sm text-slate-500">Version</dt>
              <dd className="mt-0.5 text-sm font-semibold text-slate-900">1.0.0</dd>
            </div>
          </dl>
        </section>
      </div>

      <div className="flex items-start gap-3 rounded-2xl border border-amber-100 bg-amber-50/70 px-5 py-4">
        <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
        <p className="text-sm text-amber-800">
          <span className="font-semibold">Credentials stay on the backend.</span> Your SERPAPI key
          and Gmail OAuth tokens live in <code className="font-mono">backend/.env</code> and{' '}
          <code className="font-mono">backend/credentials/</code> — they are never sent to the
          browser.
        </p>
      </div>
    </div>
  )
}
