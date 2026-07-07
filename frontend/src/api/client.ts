import type {
  ApiErrorBody,
  DigitalAuditRequest,
  DigitalAuditResponse,
  LocalAuditRequest,
  LocalAuditResponse,
} from '../types/audit'

const API_BASE =
  import.meta.env.VITE_API_BASE_URL ??
  (import.meta.env.DEV ? '/api' : 'http://localhost:8000')

export class AuditApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'AuditApiError'
    this.status = status
  }
}

export async function runLocalAudit(
  payload: LocalAuditRequest,
): Promise<LocalAuditResponse> {
  const response = await fetch(`${API_BASE}/audit/local`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const body = (await response.json()) as ApiErrorBody
      if (body.detail) message = body.detail
    } catch {
      // ignore parse errors
    }
    throw new AuditApiError(message, response.status)
  }

  return (await response.json()) as LocalAuditResponse
}

export async function runDigitalAudit(
  payload: DigitalAuditRequest,
): Promise<DigitalAuditResponse> {
  const response = await fetch(`${API_BASE}/audit/digital`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const body = (await response.json()) as ApiErrorBody
      if (body.detail) message = body.detail
    } catch {
      // ignore parse errors
    }
    throw new AuditApiError(message, response.status)
  }

  return (await response.json()) as DigitalAuditResponse
}
