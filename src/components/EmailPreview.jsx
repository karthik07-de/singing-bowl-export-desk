import { useApp } from '../context/AppContext'

// Demo values used to fill template variables in the preview.
const DEMO_VALUES = {
  ownerName: 'John',
  businessName: 'Soundtopia',
  whatsappNumber: '+91 XXXXX XXXXX',
  unsubscribeUrl: '#',
}

const SUBSTITUTIONS = [
  ['ownerName', DEMO_VALUES.ownerName],
  ['businessName', DEMO_VALUES.businessName],
  ['whatsappNumber', DEMO_VALUES.whatsappNumber],
  ['unsubscribeUrl', DEMO_VALUES.unsubscribeUrl],
]

// Renders the campaign HTML template as an actual email using demo values.
export default function EmailPreview() {
  const { campaign } = useApp()

  let html = campaign.template
  SUBSTITUTIONS.forEach(([key, value]) => {
    html = html.replace(new RegExp(`\\{\\{\\s*${key}\\s*\\}\\}`, 'g'), value)
  })
  // Never execute scripts embedded in the template.
  html = html.replace(/<script[\s\S]*?<\/script>/gi, '')

  return (
    <div>
      <div className="mb-4 grid gap-2 rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs text-slate-500 sm:grid-cols-2">
        <p>
          <span className="font-semibold text-slate-700">From:</span> Singing Bowl Export Desk
        </p>
        <p>
          <span className="font-semibold text-slate-700">To:</span> John · Soundtopia
        </p>
        <p className="sm:col-span-2">
          <span className="font-semibold text-slate-700">Subject:</span>{' '}
          {campaign.subject || '(no subject)'}
        </p>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-slate-100 p-4 sm:p-6">
        <div className="mx-auto max-w-xl overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
          {/* Fake email client chrome */}
          <div className="flex items-center gap-1.5 border-b border-slate-100 bg-slate-50 px-4 py-2.5">
            <span className="h-2.5 w-2.5 rounded-full bg-red-400" />
            <span className="h-2.5 w-2.5 rounded-full bg-amber-400" />
            <span className="h-2.5 w-2.5 rounded-full bg-emerald-400" />
            <span className="ml-2 truncate text-[11px] text-slate-400">Email Preview</span>
          </div>

          {/* Email body */}
          <div className="px-5 py-6 sm:px-8 sm:py-8">
            <div
              className="space-y-3 text-sm leading-relaxed text-slate-800"
              dangerouslySetInnerHTML={{ __html: html }}
            />
            <div className="mt-8 border-t border-slate-100 pt-4 text-center text-[11px] text-slate-400">
              Sent via Singing Bowl Export Desk · You are receiving this because your business was
              identified as a potential buyer of handcrafted singing bowls.
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
