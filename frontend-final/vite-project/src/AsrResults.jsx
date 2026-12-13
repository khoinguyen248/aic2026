import { useEffect, useState } from 'react'
import { Skeleton } from 'antd'
import { CaretRightFilled } from '@ant-design/icons'
import { framesInRange } from './api'
import { clock, frameSrc, videoLabel } from './format'
import { Highlight } from './Shell'

// The keyframes inside one speech segment, as a horizontal row. Fetched when the row is built.
function SegmentFrames({ segment, onOpenFrame }) {
  const [frames, setFrames] = useState(null)
  const [truncated, setTruncated] = useState(false)

  useEffect(() => {
    let alive = true
    framesInRange({
      video_id: segment.video_id, L: segment.L, V: segment.V,
      frame_start: segment.frame_start, frame_end: segment.frame_end,
    })
      .then((r) => {
        if (!alive) return
        setFrames(r.data?.results || [])
        setTruncated(Boolean(r.data?.truncated))
      })
      .catch(() => { if (alive) setFrames([]) })
    return () => { alive = false }
  }, [segment])

  if (frames === null) {
    return (
      <div className="row-track">
        {[0, 1, 2, 3, 4].map((i) => <div key={i} className="tile"><div className="skeleton skeleton-thumb" /></div>)}
      </div>
    )
  }
  if (frames.length === 0) return <div className="muted">No keyframes fall inside this segment.</div>

  return (
    <>
      <div className="row-track">
        {frames.map((f) => (
          <div className="tile" key={`${f.video_id}-${f.frame_id}`}>
            <button
              type="button"
              className="tile-frame"
              onClick={() => onOpenFrame({ ...f, video_id: f.video_id || segment.video_id, L: f.L ?? segment.L, V: f.V ?? segment.V })}
              aria-label={`Open keyframe ${f.frame_id} at ${clock(f.frame_stamp)}`}
            >
              <img src={frameSrc(f.path)} alt="" loading="lazy" />
            </button>
            <div className="tile-label"><b>{f.frame_id}</b><span>{clock(f.frame_stamp)}</span></div>
          </div>
        ))}
      </div>
      {truncated && <div className="muted" style={{ fontSize: 12 }}>Showing the first {frames.length} keyframes of this segment.</div>}
    </>
  )
}

export default function AsrResults({ results, query, onOpenFrame, onPlay }) {
  return (
    <div className="row-list">
      {results.map((s) => (
        <section key={`${s.video_id}-${s.frame_start}-${s.frame_end}`}>
          <div className="row-head">
            <h3 className="row-title">{videoLabel(s)}</h3>
            <span className="row-sub">
              {clock(s.t_start)}–{clock(s.t_end)} · frames {s.frame_start}–{s.frame_end}
            </span>
            {s.video_url && (
              <button
                type="button"
                className="icon-btn primary"
                style={{ width: 28, height: 28, fontSize: 12 }}
                aria-label={`Play ${videoLabel(s)} from ${clock(s.t_start)}`}
                title="Play this segment"
                onClick={() => onPlay({ video_url: s.video_url, frame_stamp: s.t_start, video_id: s.video_id })}
              ><CaretRightFilled /></button>
            )}
          </div>
          <p className="row-text"><Highlight text={s.text} query={query} /></p>
          <SegmentFrames segment={s} onOpenFrame={onOpenFrame} />
        </section>
      ))}
    </div>
  )
}

export function AsrSkeleton() {
  return (
    <div className="row-list">
      {[0, 1, 2].map((r) => (
        <div key={r}>
          <Skeleton active title={{ width: 220 }} paragraph={{ rows: 1 }} />
          <div className="row-track">
            {[0, 1, 2, 3, 4, 5].map((i) => <div key={i} className="tile"><div className="skeleton skeleton-thumb" /></div>)}
          </div>
        </div>
      ))}
    </div>
  )
}

