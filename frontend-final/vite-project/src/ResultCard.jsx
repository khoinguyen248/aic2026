import { useState } from 'react'
import { AppstoreOutlined, CaretRightFilled } from '@ant-design/icons'
import { clock, frameIdOf, frameSrc, secondsOf, videoLabel } from './format'
import { Highlight } from './Shell'

// One keyframe in the result grid. The thumbnail is the card; Enter or a click opens the
// inspector, and the two round buttons open the ±10 keyframe strip and the video.
export default function ResultCard({ item, kind, query, onOpen, onStrip, onPlay }) {
  const [failed, setFailed] = useState(false)
  const src = frameSrc(item.path || item.url)
  const seconds = secondsOf(item)
  const fid = frameIdOf(item)
  const score = typeof item.score === 'number' ? item.score : null
  const label = videoLabel(item)
  const text = kind === 'ocr' ? item.ocr_text : ''

  const onKeyDown = (e) => {
    if (e.target !== e.currentTarget) return
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onOpen(item) }
  }

  return (
    <article
      className="card"
      tabIndex={0}
      role="button"
      aria-label={`${label}, frame ${fid ?? 'unknown'}, at ${clock(seconds)}. Open details`}
      onClick={() => onOpen(item)}
      onKeyDown={onKeyDown}
    >
      <div className="card-thumb">
        {src && !failed
          ? <img src={src} alt="" loading="lazy" onError={() => setFailed(true)} />
          : <div className="noimg">Keyframe image unavailable</div>}
        {score != null && (
          <span className="card-score" title={kind === 'ocr' ? 'Text match score' : 'Similarity'}>
            {kind === 'ocr' ? score.toFixed(1) : score.toFixed(2)}
          </span>
        )}
        <span className="card-time">{clock(seconds)}</span>
        <div className="card-actions">
          <button
            type="button"
            className="icon-btn"
            aria-label="View the 10 keyframes before and after"
            title="View ±10 keyframes"
            onClick={(e) => { e.stopPropagation(); onStrip(item) }}
          ><AppstoreOutlined /></button>
          {item.video_url && (
            <button
              type="button"
              className="icon-btn primary"
              aria-label="Play the video at this moment"
              title="Play at this moment"
              onClick={(e) => { e.stopPropagation(); onPlay(item) }}
            ><CaretRightFilled /></button>
          )}
        </div>
      </div>
      <div className="card-meta">
        <div className="card-title">{label}<span>frame {fid ?? '—'}</span></div>
        {text && <div className="card-text"><Highlight text={text} query={query} /></div>}
      </div>
    </article>
  )
}
