// Generates a CSV file in the browser from the current leads and triggers a
// download. Frontend-only — no server involved.

export function exportLeadsToCsv(leads) {
  const headers = ['business', 'owner', 'email', 'phone', 'country', 'source', 'score', 'contacted']

  const rows = leads.map((lead) => [
    lead.business,
    lead.owner,
    lead.email,
    lead.phone,
    lead.country,
    lead.source,
    lead.score,
    lead.contacted ? 'Yes' : 'No',
  ])

  const escape = (value) => `"${String(value ?? '').replace(/"/g, '""')}"`
  const csv = [headers, ...rows].map((row) => row.map(escape).join(',')).join('\n')

  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = 'singing-bowl-leads.csv'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}
