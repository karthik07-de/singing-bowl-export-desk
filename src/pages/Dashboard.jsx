import { Users, UserCheck, Mail, AlertCircle, Search, Send } from 'lucide-react'
import { useApp } from '../context/AppContext'
import StatCard from '../components/StatCard'
import ApiStatusCard from '../components/ApiStatusCard'
import SearchLeads from '../components/SearchLeads'
import LeadsTable from '../components/LeadsTable'

export default function Dashboard() {
  const { stats, integrations } = useApp()
  const searchStatus =
    integrations.search_api == null ? 'Checking...' : integrations.search_api.connected ? 'Connected' : 'Not connected'
  const emailStatus =
    integrations.email == null ? 'Checking...' : integrations.email.connected ? 'Connected' : 'Not connected'

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Dashboard</h2>
        <p className="mt-1 text-sm text-slate-500">
          Overview of your lead generation and outreach activity.
        </p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Total Leads" value={stats.totalLeads} icon={Users} tone="teal" />
        <StatCard label="Contacted" value={stats.contacted} icon={UserCheck} tone="emerald" />
        <StatCard label="Emails Sent" value={stats.emailsSent} icon={Mail} tone="sky" />
        <StatCard label="Failed" value={stats.failed} icon={AlertCircle} tone="red" />
      </div>

      {/* API status */}
      <div>
        <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500">API Status</h3>
        <div className="mt-3 grid grid-cols-1 gap-4 md:grid-cols-2">
          <ApiStatusCard title="Search API" provider="SERPAPI" icon={Search} status={searchStatus} />
          <ApiStatusCard title="Send Mail" provider="Gmail" icon={Send} status={emailStatus} />
        </div>
      </div>

      {/* Search + results */}
      <SearchLeads />
      <LeadsTable />
    </div>
  )
}
