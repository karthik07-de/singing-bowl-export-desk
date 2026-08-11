// ---------------------------------------------------------------------------
// Real API layer — talks to the FastAPI backend on port 8000.
//
// The backend holds all credentials (SERPAPI key, Gmail OAuth) and never
// exposes them to the browser. These functions keep the same signatures the
// UI already uses, so components needed no changes.
// ---------------------------------------------------------------------------

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

async function request(path, options = {}) {
  const isForm = options.body instanceof FormData
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: isForm ? {} : { 'Content-Type': 'application/json', ...(options.headers || {}) },
  })

  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const data = await response.json()
      if (data?.message) message = data.message
      else if (data?.detail) message = typeof data.detail === 'string' ? data.detail : 'Invalid request'
    } catch {
      /* non-JSON error body — keep the generic message */
    }
    throw new Error(message)
  }

  return response.json()
}

// Map the backend's snake_case lead fields to the shape the UI renders.
function mapLead(lead) {
  return {
    id: lead.id,
    business: lead.business_name,
    owner: lead.owner_name || '-',
    email: lead.email,
    phone: lead.phone,
    country: lead.country,
    website: lead.website,
    source: lead.source,
    score: lead.score,
    contacted: lead.contacted,
  }
}

function toList(value) {
  if (Array.isArray(value)) return value
  return (value || '')
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
}

export async function listLeads() {
  const data = await request('/leads')
  return { leads: (data.leads || []).map(mapLead) }
}

export async function searchLeads({ keywords, countries, limit, seedUrls } = {}) {
  const data = await request('/leads/search', {
    method: 'POST',
    body: JSON.stringify({
      keywords,
      countries: toList(countries),
      limit: Math.min(Math.max(parseInt(limit, 10) || 5, 1), 20),
      seed_urls: toList(seedUrls),
    }),
  })
  return { leads: (data.leads || []).map(mapLead) }
}

// Save the current subject + template as the backend's active campaign so
// single-lead sends use exactly what is shown in the editor.
export async function saveCampaign({ subject, template }) {
  return request('/campaign', {
    method: 'POST',
    body: JSON.stringify({ subject, template }),
  })
}

export async function sendEmail(lead) {
  const data = await request(`/leads/${lead.id}/send-email`, { method: 'POST' })
  return { success: data.success, recipient: lead?.email }
}

export async function sendBulkEmail(leads, { subject, template, catalogId } = {}) {
  const data = await request('/campaign/send', {
    method: 'POST',
    body: JSON.stringify({
      subject,
      template,
      lead_ids: leads.map((lead) => lead.id),
      catalog_id: catalogId ?? null,
    }),
  })
  return {
    success: data.success,
    total: data.total,
    sent: data.sent,
    failed: data.failed,
    skipped: data.skipped,
    results: data.results,
  }
}

export async function uploadCatalog(file) {
  const form = new FormData()
  form.append('file', file)
  const data = await request('/catalog/upload', { method: 'POST', body: form })
  return { success: data.success, catalogId: data.catalog_id, fileName: data.filename, size: file.size }
}

export async function deleteLead(id) {
  return request(`/leads/${id}`, { method: 'DELETE' })
}

export async function resetDatabase() {
  return request('/database/reset', {
    method: 'POST',
    body: JSON.stringify({ confirm: true }),
  })
}

export async function getStats() {
  return request('/stats')
}

export async function getIntegrationStatus() {
  return request('/settings/status')
}
