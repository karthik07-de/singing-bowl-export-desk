import { useRef } from 'react'
import { Plus } from 'lucide-react'
import { useApp } from '../context/AppContext'

const VARIABLES = ['{{ownerName}}', '{{businessName}}', '{{whatsappNumber}}', '{{unsubscribeUrl}}']

// Email subject + HTML template editor with click-to-insert variables.
export default function EmailEditor() {
  const { campaign, updateCampaign } = useApp()
  const textareaRef = useRef(null)

  const insertVariable = (variable) => {
    const el = textareaRef.current
    if (!el) {
      updateCampaign({ template: campaign.template + variable })
      return
    }
    const start = el.selectionStart
    const end = el.selectionEnd
    updateCampaign({ template: campaign.template.slice(0, start) + variable + campaign.template.slice(end) })
    requestAnimationFrame(() => {
      el.focus()
      el.selectionStart = el.selectionEnd = start + variable.length
    })
  }

  return (
    <div className="space-y-5">
      <div>
        <label htmlFor="campaign-subject" className="label">
          Email Subject
        </label>
        <input
          id="campaign-subject"
          type="text"
          value={campaign.subject}
          onChange={(event) => updateCampaign({ subject: event.target.value })}
          className="input"
          placeholder="Campaign subject line"
        />
      </div>

      <div>
        <label htmlFor="campaign-template" className="label">
          HTML Template
        </label>
        <textarea
          id="campaign-template"
          ref={textareaRef}
          value={campaign.template}
          onChange={(event) => updateCampaign({ template: event.target.value })}
          rows={14}
          spellCheck={false}
          className="w-full resize-y rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 font-mono text-xs leading-relaxed text-slate-800 shadow-sm outline-none transition placeholder:text-slate-400 focus:border-teal-500 focus:bg-white focus:ring-2 focus:ring-teal-100"
        />
      </div>

      <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
        <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          Available variables
        </p>
        <div className="mt-2.5 flex flex-wrap gap-2">
          {VARIABLES.map((variable) => (
            <button
              key={variable}
              onClick={() => insertVariable(variable)}
              className="inline-flex cursor-pointer items-center gap-1 rounded-lg border border-teal-200 bg-white px-2.5 py-1 font-mono text-xs text-teal-700 shadow-sm transition hover:border-teal-400 hover:bg-teal-50"
            >
              <Plus className="h-3 w-3" />
              {variable}
            </button>
          ))}
        </div>
        <p className="mt-2 text-xs text-slate-400">
          Click a variable to insert it at the cursor position.
        </p>
      </div>
    </div>
  )
}
