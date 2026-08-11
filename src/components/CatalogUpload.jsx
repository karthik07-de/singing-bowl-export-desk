import { useRef, useState } from 'react'
import { UploadCloud, FileText, X, Loader2, CheckCircle2 } from 'lucide-react'
import { useApp } from '../context/AppContext'
import * as api from '../services/api'

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

// PDF catalog upload with drag & drop — stored on the backend.
export default function CatalogUpload() {
  const { addToast, updateCampaign } = useApp()
  const [file, setFile] = useState(null)
  const [dragOver, setDragOver] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [uploaded, setUploaded] = useState(null)
  const inputRef = useRef(null)

  const acceptFile = (selected) => {
    if (!selected) return
    const isPdf = selected.type === 'application/pdf' || selected.name.toLowerCase().endsWith('.pdf')
    if (!isPdf) {
      addToast('Only PDF files are supported.', 'error')
      return
    }
    setFile(selected)
    setUploaded(null)
  }

  const handleUpload = async () => {
    if (!file || uploading) return
    setUploading(true)
    try {
      const result = await api.uploadCatalog(file)
      setUploaded({ name: result.fileName, size: result.size })
      updateCampaign({ catalog: { name: result.fileName, size: result.size, id: result.catalogId } })
      addToast('Catalog uploaded successfully.')
    } catch (error) {
      addToast(error?.message || 'Something went wrong.', 'error')
    } finally {
      setUploading(false)
    }
  }

  const removeFile = (event) => {
    event.stopPropagation()
    setFile(null)
    setUploaded(null)
  }

  return (
    <section className="card p-5 sm:p-6">
      <div className="flex items-center gap-3">
        <div className="rounded-xl bg-amber-50 p-3 text-amber-600">
          <FileText className="h-6 w-6" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-slate-900">Product Catalog</h3>
          <p className="text-sm text-slate-500">
            Attach your PDF catalog to include in outgoing campaign emails.
          </p>
        </div>
      </div>

      <div
        onDragOver={(event) => {
          event.preventDefault()
          setDragOver(true)
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(event) => {
          event.preventDefault()
          setDragOver(false)
          acceptFile(event.dataTransfer.files[0])
        }}
        onClick={() => inputRef.current?.click()}
        className={`mt-5 flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-10 text-center transition-colors ${
          dragOver
            ? 'border-teal-500 bg-teal-50/60'
            : 'border-slate-200 bg-slate-50/60 hover:border-teal-400 hover:bg-teal-50/30'
        }`}
      >
        <UploadCloud
          className={`h-10 w-10 transition-colors ${dragOver ? 'text-teal-600' : 'text-slate-400'}`}
        />
        <p className="mt-3 text-sm font-semibold text-slate-700">Upload your PDF catalog</p>
        <p className="mt-1 text-xs text-slate-500">Drag &amp; drop a file here, or click to browse</p>
        <span className="mt-3 rounded-full border border-slate-200 bg-white px-3 py-1 text-xs font-medium text-slate-500 shadow-sm">
          Supported format: PDF
        </span>
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf,.pdf"
          className="hidden"
          onChange={(event) => {
            acceptFile(event.target.files[0])
            event.target.value = ''
          }}
        />
      </div>

      {file && (
        <div className="mt-4 flex items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3">
          <FileText className="h-5 w-5 shrink-0 text-teal-600" />
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-medium text-slate-800">{file.name}</p>
            <p className="text-xs text-slate-500">
              {formatSize(file.size)} · PDF
              {uploaded && (
                <span className="ml-2 inline-flex items-center gap-1 font-semibold text-emerald-600">
                  <CheckCircle2 className="h-3.5 w-3.5" /> Uploaded
                </span>
              )}
            </p>
          </div>
          {!uploaded && (
            <button
              onClick={removeFile}
              className="cursor-pointer rounded-lg p-1.5 text-slate-400 transition hover:bg-red-50 hover:text-red-500"
              aria-label="Remove file"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>
      )}

      <div className="mt-5 flex flex-wrap items-center justify-between gap-3">
        <p className="text-xs text-slate-400">
          PDFs are stored on the backend and attached to outgoing campaign emails.
        </p>
        <button
          onClick={handleUpload}
          disabled={!file || uploading || !!uploaded}
          className="btn-primary"
        >
          {uploading ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <UploadCloud className="h-4 w-4" />
          )}
          {uploading ? 'Uploading...' : 'Upload PDF'}
        </button>
      </div>
    </section>
  )
}
