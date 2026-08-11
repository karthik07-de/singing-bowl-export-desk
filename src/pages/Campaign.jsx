import { useState } from 'react'
import { Code2, Eye, Users, Send, Inbox } from 'lucide-react'
import { useApp } from '../context/AppContext'
import EmailEditor from '../components/EmailEditor'
import EmailPreview from '../components/EmailPreview'
import CatalogUpload from '../components/CatalogUpload'
import BulkEmailModal from '../components/BulkEmailModal'

const TABS = [
  { id: 'editor', label: 'Editor', icon: Code2 },
  { id: 'preview', label: 'Preview', icon: Eye },
]

export default function Campaign() {
  const { selectedIds, stats } = useApp()
  const [tab, setTab] = useState('editor')
  const [bulkOpen, setBulkOpen] = useState(false)
  const selectedCount = selectedIds.length

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Create New Campaign</h2>
        <p className="mt-1 text-sm text-slate-500">
          Build your catalog outreach email, attach the product catalog, and send it to selected
          leads.
        </p>
      </div>

      {/* Editor / Preview */}
      <section className="card">
        <div className="flex items-center gap-1 border-b border-slate-100 px-4 pt-4 sm:px-6">
          {TABS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => setTab(id)}
              className={`inline-flex cursor-pointer items-center gap-2 rounded-t-lg border-b-2 px-4 py-2.5 text-sm font-semibold transition-colors ${
                tab === id
                  ? 'border-teal-600 text-teal-700'
                  : 'border-transparent text-slate-500 hover:text-slate-800'
              }`}
            >
              <Icon className="h-4 w-4" />
              {label}
            </button>
          ))}
        </div>
        <div className="p-4 sm:p-6">{tab === 'editor' ? <EmailEditor /> : <EmailPreview />}</div>
      </section>

      <CatalogUpload />

      {/* Bulk send */}
      <section className="card p-5 sm:p-6">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-teal-50 p-3 text-teal-600">
            <Users className="h-6 w-6" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-slate-900">Selected Leads</h3>
            <p className="text-sm text-slate-500">
              {selectedCount > 0 ? (
                <>
                  <span className="font-semibold text-teal-700">{selectedCount}</span> lead
                  {selectedCount === 1 ? '' : 's'} selected
                </>
              ) : (
                'No leads selected yet'
              )}
            </p>
          </div>
        </div>

        {selectedCount === 0 && (
          <div className="mt-4 flex items-start gap-2.5 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-500">
            <Inbox className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
            <p>
              Select leads with the checkboxes on the <span className="font-semibold">Leads</span>{' '}
              page to include them in this campaign.
            </p>
          </div>
        )}

        <button
          onClick={() => setBulkOpen(true)}
          disabled={selectedCount === 0 || stats.totalLeads === 0}
          className="btn-primary mt-5"
        >
          <Send className="h-4 w-4" />
          Send Bulk Email
        </button>
      </section>

      <BulkEmailModal open={bulkOpen} onClose={() => setBulkOpen(false)} />
    </div>
  )
}
