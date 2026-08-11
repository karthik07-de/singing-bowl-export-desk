// API connection status card — green when connected, red when not.
export default function ApiStatusCard({ title, provider, icon: Icon, status = 'Connected' }) {
  const connected = status === 'Connected'

  return (
    <div className="flex items-center justify-between gap-4 rounded-2xl border border-slate-200/70 bg-white p-5 shadow-sm transition-all duration-200 hover:shadow-md">
      <div className="flex items-center gap-4">
        <div className="rounded-xl bg-teal-50 p-3 text-teal-600">
          <Icon className="h-6 w-6" />
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</p>
          <p className="mt-0.5 text-sm font-medium text-slate-800">{provider}</p>
        </div>
      </div>
      <span
        className={`inline-flex shrink-0 items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold ${
          connected ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-600'
        }`}
      >
        {connected ? (
          <span className="relative flex h-2 w-2">
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
            <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500" />
          </span>
        ) : (
          <span className="inline-flex h-2 w-2 rounded-full bg-red-500" />
        )}
        {status}
      </span>
    </div>
  )
}
