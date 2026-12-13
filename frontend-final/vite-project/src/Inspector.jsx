import { useEffect, useState } from 'react'
import { Button, Drawer, Skeleton } from 'antd'
import { AppstoreOutlined, CaretRightFilled } from '@ant-design/icons'
import { frameDetail } from './api'
import { clock, frameIdOf, frameSrc, secondsOf, videoLabel } from './format'
import { Highlight } from './Shell'

// Result inspector: the frame large, then why it was returned, then its on-screen text and
// speech. "Matched by" lists only what really selected this frame in the last search.
export default function Inspector({ item, kind, query, filters, onClose, onStrip, onPlay }) {
  const [detail, setDetail] = useState(null)
  const [loading, setLoading] = useState(false)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    setDetail(null)
    setFailed(false)
    if (!item?.video_id || frameIdOf(item) == null) return undefined
    let alive = true
    setLoading(true)
    frameDetail({ video_id: item.video_id, frame_id: frameIdOf(item) })
      .then((r) => { if (alive && r.data?.ok) setDetail(r.data.detail || null) })
      .catch(() => { if (alive) setDetail(null) })
      .finally(() => { if (alive) setLoading(false) })
    return () => { alive = false }
  }, [item])

  const it = item ? { ...(detail || {}), ...item } : null
  const seconds = it ? secondsOf(it) : 0
  const score = it && typeof it.score === 'number' ? it.score : null
  const ocrText = it?.ocr_text || detail?.ocr_text || ''
  const asrText = detail?.asr_text || ''
  const fps = it?.fps

  const matched = []
  if (kind === 'visual') matched.push({ label: 'Visual description' })
  if (kind === 'image') matched.push({ label: 'Image similarity' })
  if (kind === 'ocr') matched.push({ label: 'On-screen text (OCR)' })
  if (kind === 'asr') matched.push({ label: 'Speech (ASR)' })
  if (kind === 'visual' || kind === 'image') {
    if (filters.ocr) matched.push({ label: `OCR filter “${filters.ocr}”`, filter: true })
    if (filters.asr) matched.push({ label: `ASR filter “${filters.asr}”`, filter: true })
  }
  const ocrQuery = kind === 'ocr' ? query : filters.ocr
  const src = it ? frameSrc(it.path || it.url) : null

  return (
    <Drawer
      open={!!item}
      onClose={onClose}
      placement="right"
      width={460}
      className="inspector"
      title={null}
      closable
    >
      {it && (
        <>
          <div className="insp-hero">
            {src && !failed
              ? <img src={src} alt={`Keyframe ${frameIdOf(it)} of ${videoLabel(it)}`} onError={() => setFailed(true)} />
              : <div className="noimg">Keyframe image unavailable</div>}
            <span className="insp-hero-time">{clock(seconds)}</span>
          </div>
          <div className="insp-body">
            <div>
              <h2 className="insp-title">{videoLabel(it)}</h2>
              <div className="insp-sub">
                Frame {frameIdOf(it)} · {clock(seconds)}{fps ? ` · ${fps} fps` : ''}
              </div>
            </div>

            <div className="insp-actions">
              <Button
                type="primary"
                size="large"
                icon={<CaretRightFilled />}
                disabled={!it.video_url}
                title={it.video_url ? undefined : 'This video has no playback link'}
                onClick={() => onPlay(it)}
              >Play at {clock(seconds)}</Button>
              <Button size="large" icon={<AppstoreOutlined />} onClick={() => onStrip(it)}>±10 keyframes</Button>
            </div>

            {score != null && (
              <div>
                <div className="score-row">
                  <span className="insp-label" style={{ margin: 0 }}>
                    {kind === 'ocr' ? 'Text match score' : 'Similarity (cosine)'}
                  </span>
                  <span className="score-value">{kind === 'ocr' ? score.toFixed(2) : score.toFixed(3)}</span>
                </div>
                {kind !== 'ocr' && (
                  <div className="score-bar" role="img" aria-label={`Similarity ${score.toFixed(3)} of 1`}>
                    <div style={{ width: `${Math.max(0, Math.min(1, score)) * 100}%` }} />
                  </div>
                )}
              </div>
            )}

            <div>
              <div className="insp-label">Matched by</div>
              <div className="match-tags">
                {matched.map((m) => <span key={m.label} className={m.filter ? 'match-tag filter' : 'match-tag'}>{m.label}</span>)}
              </div>
            </div>

            <div className="insp-divider" />

            <div>
              <div className="insp-label">On-screen text (OCR)</div>
              {loading && !ocrText
                ? <Skeleton active paragraph={{ rows: 1 }} title={false} />
                : <div className={ocrText ? 'insp-text' : 'insp-text muted'}>
                    {ocrText ? <Highlight text={ocrText} query={ocrQuery} /> : 'No on-screen text recorded for this frame.'}
                  </div>}
            </div>
            <div>
              <div className="insp-label">Speech at this moment (ASR)</div>
              {loading
                ? <Skeleton active paragraph={{ rows: 2 }} title={false} />
                : <div className={asrText ? 'insp-text' : 'insp-text muted'}>
                    {asrText ? <Highlight text={asrText} query={kind === 'asr' ? query : filters.asr} /> : 'No speech recorded at this frame.'}
                  </div>}
            </div>
          </div>
        </>
      )}
    </Drawer>
  )
}
