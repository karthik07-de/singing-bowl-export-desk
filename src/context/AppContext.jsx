import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import * as api from '../services/api'

// Global state for the app. UI components only read/write through this
// context; all API work is delegated to services/api.js, which calls the
// FastAPI backend (SERPAPI lead search, Gmail sending, PDF catalog uploads).

const AppContext = createContext(null)

const DEFAULT_TEMPLATE = `<p>Hello {{ownerName}},</p>

<p>We export handcrafted singing bowls and Tibetan wellness items for {{businessName}}.</p>

<p>I have attached our product catalog PDF for your review.</p>

<p>WhatsApp: {{whatsappNumber}}</p>

<p><a href="{{unsubscribeUrl}}">Unsubscribe</a></p>`

export function AppProvider({ children }) {
  const [leads, setLeads] = useState([])
  const [emailsSent, setEmailsSent] = useState(0)
  const [failed, setFailed] = useState(0)
  const [integrations, setIntegrations] = useState({ search_api: null, email: null })
  const [selectedIds, setSelectedIds] = useState([])
  const [toasts, setToasts] = useState([])
  const [campaign, setCampaign] = useState({
    subject: 'Handcrafted Singing Bowl Export Catalog',
    template: DEFAULT_TEMPLATE,
    catalog: null,
  })

  const refreshLeads = useCallback(async () => {
    try {
      const { leads: backendLeads } = await api.listLeads()
      setLeads(backendLeads)
    } catch {
      // Backend unreachable — keep whatever we currently have.
    }
  }, [])

  const refreshStats = useCallback(async () => {
    try {
      const stats = await api.getStats()
      setEmailsSent(stats.emails_sent)
      setFailed(stats.failed)
    } catch {
      // Backend unreachable — keep current counters.
    }
  }, [])

  useEffect(() => {
    refreshLeads()
    refreshStats()
    api
      .getIntegrationStatus()
      .then(setIntegrations)
      .catch(() => setIntegrations({ search_api: null, email: null }))
  }, [refreshLeads, refreshStats])

  const removeToast = useCallback((id) => {
    setToasts((prev) => prev.filter((toast) => toast.id !== id))
  }, [])

  const addToast = useCallback(
    (message, type = 'success') => {
      const id = `toast-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`
      setToasts((prev) => [...prev, { id, message, type }])
      setTimeout(() => removeToast(id), 4200)
    },
    [removeToast],
  )

  const stats = useMemo(
    () => ({
      totalLeads: leads.length,
      contacted: leads.filter((lead) => lead.contacted).length,
      emailsSent,
      failed,
    }),
    [leads, emailsSent, failed],
  )

  const searchLeads = useCallback(
    async (params) => {
      const { leads: newLeads } = await api.searchLeads(params)
      setLeads((prev) => {
        const known = new Set(prev.map((lead) => lead.email))
        const fresh = newLeads.filter((lead) => !known.has(lead.email))
        return [...prev, ...fresh]
      })
      refreshStats()
      return newLeads.length
    },
    [refreshStats],
  )

  const sendEmail = useCallback(
    async (leadId) => {
      const lead = leads.find((l) => l.id === leadId)
      if (!lead) throw new Error('Lead not found')
      // Make sure the backend uses the subject/template currently in the editor.
      await api.saveCampaign({ subject: campaign.subject, template: campaign.template })
      await api.sendEmail(lead)
      setLeads((prev) => prev.map((l) => (l.id === leadId ? { ...l, contacted: true } : l)))
      refreshLeads()
      refreshStats()
    },
    [leads, campaign.subject, campaign.template, refreshLeads, refreshStats],
  )

  const sendBulkEmail = useCallback(
    async (ids) => {
      const targets = leads.filter((lead) => ids.includes(lead.id))
      const result = await api.sendBulkEmail(targets, {
        subject: campaign.subject,
        template: campaign.template,
        catalogId: campaign.catalog?.id ?? null,
      })
      setLeads((prev) =>
        prev.map((lead) => (ids.includes(lead.id) ? { ...lead, contacted: true } : lead)),
      )
      setEmailsSent((n) => n + (result.sent || 0))
      setFailed((n) => n + (result.failed || 0))
      refreshLeads()
      refreshStats()
      return result.sent ?? 0
    },
    [leads, campaign.subject, campaign.template, campaign.catalog, refreshLeads, refreshStats],
  )

  const deleteLead = useCallback(
    async (id) => {
      await api.deleteLead(id)
      setLeads((prev) => prev.filter((lead) => lead.id !== id))
      setSelectedIds((prev) => prev.filter((selectedId) => selectedId !== id))
      refreshStats()
    },
    [refreshStats],
  )

  const resetDatabase = useCallback(async () => {
    await api.resetDatabase()
    setLeads([])
    setEmailsSent(0)
    setFailed(0)
    setSelectedIds([])
    setCampaign((prev) => ({ ...prev, catalog: null }))
  }, [])

  const toggleSelect = useCallback((id) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id],
    )
  }, [])

  const toggleSelectAll = useCallback((ids) => {
    setSelectedIds((prev) =>
      prev.length === ids.length && ids.every((id) => prev.includes(id)) ? [] : ids,
    )
  }, [])

  const clearSelection = useCallback(() => setSelectedIds([]), [])

  const updateCampaign = useCallback((patch) => {
    setCampaign((prev) => ({ ...prev, ...patch }))
  }, [])

  const value = {
    leads,
    stats,
    integrations,
    selectedIds,
    toasts,
    campaign,
    addToast,
    removeToast,
    searchLeads,
    sendEmail,
    sendBulkEmail,
    deleteLead,
    resetDatabase,
    toggleSelect,
    toggleSelectAll,
    clearSelection,
    updateCampaign,
  }

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>
}

export function useApp() {
  const context = useContext(AppContext)
  if (!context) throw new Error('useApp must be used within an AppProvider')
  return context
}
