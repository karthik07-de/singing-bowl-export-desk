import SearchLeads from '../components/SearchLeads'
import LeadsTable from '../components/LeadsTable'

export default function Leads() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Leads</h2>
        <p className="mt-1 text-sm text-slate-500">
          Search for new businesses and manage your buyer leads.
        </p>
      </div>

      <SearchLeads />
      <LeadsTable />
    </div>
  )
}
