import { useState } from 'react'
import { Search, Globe, Hash, Link2, Loader2, Sparkles } from 'lucide-react'
import { useApp } from '../context/AppContext'

const FIELDS = [
  {
    key: 'keywords',
    label: 'Search Keywords',
    icon: Search,
    placeholder: 'singing bowls wholesale',
  },
  {
    key: 'countries',
    label: 'Countries',
    icon: Globe,
    placeholder: 'USA, UK',
  },
  {
    key: 'limit',
    label: 'Limit',
    icon: Hash,
    placeholder: '5',
    type: 'number',
    min: 1,
  },
  {
    key: 'seedUrls',
    label: 'Seed URLs',
    icon: Link2,
    placeholder: 'https://example.com/contact, https://example.org',
    spanFull: true,
  },
]

// Search form — results come from the backend's SERPAPI integration.
export default function SearchLeads() {
  const { searchLeads, addToast } = useApp()
  const [form, setForm] = useState({
    keywords: 'singing bowls wholesale',
    countries: 'USA, UK',
    limit: '5',
    seedUrls: 'https://example.com/contact, https://example.org',
  })
  const [loading, setLoading] = useState(false)

  const update = (key) => (event) => setForm((prev) => ({ ...prev, [key]: event.target.value }))

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (loading) return
    setLoading(true)
    try {
      const added = await searchLeads(form)
      addToast(
        added > 0 ? 'Search completed successfully.' : 'Search completed — no new leads found.',
        added > 0 ? 'success' : 'info',
      )
    } catch (error) {
      addToast(error?.message || 'Something went wrong.', 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card p-5 sm:p-6">
      <div className="flex items-center gap-3">
        <div className="rounded-xl bg-teal-50 p-3 text-teal-600">
          <Sparkles className="h-6 w-6" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-slate-900">Search Business Leads</h3>
          <p className="text-sm text-slate-500">
            Find new business contacts using keywords, countries, and seed URLs.
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {FIELDS.map(({ key, label, icon: Icon, placeholder, type = 'text', spanFull }) => (
            <div key={key} className={spanFull ? 'lg:col-span-2' : ''}>
              <label htmlFor={`search-${key}`} className="label">
                {label}
              </label>
              <div className="relative">
                <Icon className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  id={`search-${key}`}
                  type={type}
                  min={type === 'number' ? 1 : undefined}
                  value={form[key]}
                  onChange={update(key)}
                  placeholder={placeholder}
                  className="input pl-10"
                  disabled={loading}
                />
              </div>
            </div>
          ))}
        </div>

        <button type="submit" disabled={loading} className="btn-primary h-12 w-full text-base">
          {loading ? <Loader2 className="h-5 w-5 animate-spin" /> : <Search className="h-5 w-5" />}
          {loading ? 'Searching...' : 'Search Leads'}
        </button>
      </form>
    </section>
  )
}
