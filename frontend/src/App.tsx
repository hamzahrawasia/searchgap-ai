import { useState } from 'react'
import { AuditApiError, runDigitalAudit, runLocalAudit } from './api/client'
import { AuditResults } from './components/AuditResults'
import {
  DEFAULT_DIGITAL_AUDIT_FORM,
  DigitalAuditForm,
} from './components/DigitalAuditForm'
import { DigitalAuditResults } from './components/DigitalAuditResults'
import {
  DEFAULT_LOCAL_AUDIT_FORM,
  LocalAuditForm,
} from './components/LocalAuditForm'
import { ModeToggle } from './components/ModeToggle'
import type {
  AuditMode,
  DigitalAuditRequest,
  DigitalAuditResponse,
  LocalAuditRequest,
  LocalAuditResponse,
} from './types/audit'

export default function App() {
  const [mode, setMode] = useState<AuditMode>('local_physical')
  const [localForm, setLocalForm] = useState<LocalAuditRequest>(DEFAULT_LOCAL_AUDIT_FORM)
  const [digitalForm, setDigitalForm] = useState<DigitalAuditRequest>(
    DEFAULT_DIGITAL_AUDIT_FORM,
  )
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [localResult, setLocalResult] = useState<LocalAuditResponse | null>(null)
  const [digitalResult, setDigitalResult] = useState<DigitalAuditResponse | null>(null)

  const handleModeChange = (nextMode: AuditMode) => {
    setMode(nextMode)
    setError(null)
  }

  const handleRunLocalAudit = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await runLocalAudit(localForm)
      setLocalResult(response)
    } catch (err) {
      const message =
        err instanceof AuditApiError
          ? err.message
          : err instanceof Error
            ? err.message
            : 'Unexpected error'
      setError(message)
      setLocalResult(null)
    } finally {
      setLoading(false)
    }
  }

  const handleRunDigitalAudit = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await runDigitalAudit(digitalForm)
      setDigitalResult(response)
    } catch (err) {
      const message =
        err instanceof AuditApiError
          ? err.message
          : err instanceof Error
            ? err.message
            : 'Unexpected error'
      setError(message)
      setDigitalResult(null)
    } finally {
      setLoading(false)
    }
  }

  const isLocal = mode === 'local_physical'
  const hasResult = isLocal ? localResult != null : digitalResult != null

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950">
      <header className="border-b border-slate-800 bg-slate-950/80 backdrop-blur">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-5">
          <div>
            <p className="text-xs font-semibold uppercase tracking-widest text-emerald-400">
              SearchGap AI
            </p>
            <h1 className="text-2xl font-bold text-white">
              {isLocal ? 'Local SEO Audit' : 'Digital SEO Audit'}
            </h1>
          </div>
          <ModeToggle mode={mode} onChange={handleModeChange} />
        </div>
      </header>

      <main className="mx-auto grid max-w-6xl gap-8 px-4 py-8 lg:grid-cols-[360px_1fr]">
        <aside>
          {isLocal ? (
            <LocalAuditForm
              value={localForm}
              loading={loading}
              onChange={setLocalForm}
              onSubmit={handleRunLocalAudit}
            />
          ) : (
            <DigitalAuditForm
              value={digitalForm}
              loading={loading}
              onChange={setDigitalForm}
              onSubmit={handleRunDigitalAudit}
            />
          )}
          {error && (
            <div className="mt-4 rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
              {error}
            </div>
          )}
        </aside>

        <section>
          {loading && (
            <div className="flex min-h-[320px] items-center justify-center rounded-2xl border border-dashed border-slate-700 bg-slate-900/30">
              <p className="animate-pulse text-slate-400">
                {isLocal
                  ? 'Scanning grid, enriching competitors, synthesizing gaps…'
                  : 'Fetching SERP, crawling pages, synthesizing gaps…'}
              </p>
            </div>
          )}
          {!loading && isLocal && localResult && <AuditResults result={localResult} />}
          {!loading && !isLocal && digitalResult && (
            <DigitalAuditResults result={digitalResult} />
          )}
          {!loading && !hasResult && !error && (
            <div className="flex min-h-[320px] items-center justify-center rounded-2xl border border-dashed border-slate-700 bg-slate-900/30 p-8 text-center text-slate-500">
              {isLocal
                ? "Submit the form to run a local audit. Default values use the Manhattan plumber mock scenario (Joe's Plumbing vs Ace)."
                : 'Submit the form to run a digital audit. Default values use the TaskFlow vs Asana/monday.com mock scenario.'}
            </div>
          )}
        </section>
      </main>
    </div>
  )
}
