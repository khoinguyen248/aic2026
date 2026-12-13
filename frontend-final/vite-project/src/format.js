// Shared labels and formatting, so every page names videos, times and scores the same way.

export const PAGES = [
  { value: 'search', label: 'Search', permission: 'search' },
  { value: 'collections', label: 'Collections', permission: 'collection.manage' },
  { value: 'admin', label: 'Administration', permission: 'user.manage' },
]

export const MODE_LABEL = { visual: 'Visual', ocr: 'OCR', asr: 'ASR', ordered_events: 'Ordered events' }

const titleCase = (id) => String(id).replace(/[-_]/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())

// Department ids come from the session; names come from the collections the API returned.
export const departmentName = (id, collections = []) =>
  collections.find((c) => c.department_id === id)?.department_name || titleCase(id)

export const capitalise = (s) => (s ? String(s).charAt(0).toUpperCase() + String(s).slice(1) : '')

// "L21_V029" -> { L: "21", V: "029" }; also accepts explicit L / V fields.
export const locate = (item = {}) => {
  const m = String(item.video_id || item.path || '').match(/[KL]?(\d+)_V(\d+)/i)
  const L = String(item.L ?? m?.[1] ?? '').replace(/^[KL]/i, '')
  const V = String(item.V ?? m?.[2] ?? '').replace(/^V/i, '')
  return { L, V }
}

export const videoLabel = (item = {}) => {
  const { L, V } = locate(item)
  if (L && V) return `L${L} · V${V}`
  return item.video_id || 'Unknown video'
}

export const frameIdOf = (item = {}) => item.frame_id ?? item.frame_mid ?? null

export const secondsOf = (item = {}) => {
  const t = Number(item.frame_stamp ?? item.t_start ?? 0)
  return Number.isFinite(t) ? t : 0
}

export const clock = (seconds) => {
  const s = Math.max(0, Math.floor(Number(seconds) || 0))
  const h = Math.floor(s / 3600)
  const m = Math.floor((s % 3600) / 60)
  const ss = String(s % 60).padStart(2, '0')
  return h ? `${h}:${String(m).padStart(2, '0')}:${ss}` : `${m}:${ss}`
}

export const frameSrc = (path) => {
  if (!path) return null
  const p = String(path)
  return p.startsWith('http') ? p : `/frames/${p.replace(/^\/+/, '')}`
}

export const withTime = (url, seconds) =>
  url ? `${url}${url.includes('?') ? '&' : '?'}t=${Math.floor(Number(seconds) || 0)}s` : null

// Marks the first occurrence of query in text (case-insensitive); only real matches are marked.
export const highlightParts = (text, query) => {
  const t = String(text || '')
  const q = String(query || '').trim()
  if (!q) return [t]
  const i = t.toLowerCase().indexOf(q.toLowerCase())
  if (i < 0) return [t]
  return [t.slice(0, i), { mark: t.slice(i, i + q.length) }, t.slice(i + q.length)]
}
