// Ordered events: describe 2+ moments in the order they happen; the backend returns videos
// whose keyframes match them in that order. Each returned frame can be nudged by ±1/±5/±10.
import { useState } from 'react'
import { Alert, Button, Checkbox, Input, InputNumber, Select, Skeleton } from 'antd'
import { CloseOutlined, LinkOutlined, PlusOutlined, SearchOutlined } from '@ant-design/icons'
import { trakeSearch, frameUrl } from './api'
import { clock, frameSrc, videoLabel, withTime } from './format'

const NUDGES = [-10, -5, -1, 1, 5, 10]
const emptyEvent = () => ({ q: '', ocr: '', asr: '' })

// One frame of a returned sequence. A nudged frame is decoded from the video file; when the
// server has no video files that request fails, and the tile says so and keeps showing the
// nearest keyframe (the one the search returned).
function FrameTile({ vid, eventIdx, origFrameId, frameId, score, onNudge, onReset, onStrip }) {
  const [failed, setFailed] = useState(() => new Set())
  const adjusted = frameId !== origFrameId
  const keyframePath = vid.frame_paths?.[String(origFrameId)]
  const decoded = frameUrl(vid.L, vid.V, frameId)
  const wanted = adjusted || !keyframePath ? decoded : frameSrc(keyframePath)
  const fallback = Boolean(adjusted && failed.has(wanted) && keyframePath)
  const src = fallback ? frameSrc(keyframePath) : wanted
  const markFailed = (s) => setFailed((prev) => new Set(prev).add(s))
  const seconds = vid.fps ? frameId / vid.fps : null
  const link = seconds != null ? withTime(vid.video_url, seconds) : null

  return (
    <div className="tile">
      <div className="tile-event">Event {eventIdx + 1}</div>
      <button
        type="button"
        className="tile-frame"
        onClick={() => onStrip({ L: vid.L, V: vid.V, video_id: vid.video_id, frame_id: origFrameId })}
        aria-label={`Open the keyframes around frame ${origFrameId}`}
      >
        {failed.has(src)
          ? <div className="noimg">No image for frame {frameId}</div>
          : <img key={src} src={src} alt="" loading="lazy" onError={() => markFailed(src)} />}
        {fallback && <span className="tile-badge">Keyframe {origFrameId}</span>}
      </button>
      <div className="tile-label">
        <b>Frame {frameId}</b>
        {seconds != null && <span>{clock(seconds)}</span>}
        {link && (
          <a href={link} target="_blank" rel="noopener noreferrer" aria-label={`Open the video at ${clock(seconds)} in a new tab`}>
            <LinkOutlined />
          </a>
        )}
      </div>
      {adjusted
        ? <div className="tile-note">
            Moved from {origFrameId}{fallback ? '; no preview of this exact frame on this server' : ''}.{' '}
            <Button type="link" size="small" style={{ padding: 0, height: 'auto' }} onClick={onReset}>Reset</Button>
          </div>
        : score != null && <div className="tile-score">Similarity {Number(score).toFixed(3)}</div>}
      <div className="nudge" role="group" aria-label={`Move event ${eventIdx + 1} by frames`}>
        {NUDGES.map((d) => (
          <button key={d} type="button" onClick={() => onNudge(d)} aria-label={`${d > 0 ? 'Forward' : 'Back'} ${Math.abs(d)} frames`}>
            {d > 0 ? `+${d}` : d}
          </button>
        ))}
      </div>
    </div>
  )
}

export default function TrakePanel({ model, onModelChange, translate, onTranslateChange, onStrip }) {
  const [events, setEvents] = useState([emptyEvent(), emptyEvent()])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [maxGapS, setMaxGapS] = useState(null)
  const [topVideos, setTopVideos] = useState(2) // candidate videos searched in stage 1
  const [frameAdj, setFrameAdj] = useState({}) // `${video}-${sequence}-${event}` -> nudged frame id

  const keyOf = (vi, ci, ei) => `${vi}-${ci}-${ei}`
  const curFrame = (vi, ci, ei, orig) => frameAdj[keyOf(vi, ci, ei)] ?? orig
  const nudge = (vi, ci, ei, orig, delta) => setFrameAdj((prev) => {
    const k = keyOf(vi, ci, ei)
    return { ...prev, [k]: Math.max(0, (prev[k] ?? orig) + delta) }
  })
  const resetFrame = (vi, ci, ei) => setFrameAdj((prev) => {
    const next = { ...prev }
    delete next[keyOf(vi, ci, ei)]
    return next
  })
  const scoreOf = (vid, ei, frame) =>
    (vid.event_candidates?.[ei] || []).find((c) => Number(c.frame_id) === Number(frame))?.score ?? null

  const setField = (i, field, val) => setEvents((prev) => prev.map((e, idx) => (idx === i ? { ...e, [field]: val } : e)))
  const addEvent = () => setEvents((prev) => [...prev, emptyEvent()])
  const removeEvent = (i) => setEvents((prev) => (prev.length <= 2 ? prev : prev.filter((_, idx) => idx !== i)))

  const runSearch = async () => {
    // An event counts when it has a visual description, an OCR cue or an ASR cue.
    const picked = events.filter((e) => e.q.trim() || e.ocr.trim() || e.asr.trim())
    if (picked.length < 2) {
      setError('Describe at least two events. Each needs a visual description, an on-screen text cue or a speech cue.')
      return
    }
    const payload = { events: picked.map((e) => e.q.trim()), language: translate, model, top_videos: topVideos }
    if (maxGapS) payload.max_event_gap_s = Number(maxGapS)
    const ocr = picked.map((e) => e.ocr.trim())
    const asr = picked.map((e) => e.asr.trim())
    if (ocr.some(Boolean)) payload.events_ocr = ocr
    if (asr.some(Boolean)) payload.events_asr = asr
    setError(''); setLoading(true); setResult(null); setFrameAdj({})
    try {
      const resp = await trakeSearch(payload)
      if (!resp.data?.ok) setError(resp.data?.error || 'The search failed. Try again.')
      else setResult(resp.data)
    } catch (err) {
      setError(err?.response?.data?.error || 'The search service could not be reached. Try again in a moment.')
    } finally { setLoading(false) }
  }

  const videos = result?.per_video || []
  const sequenceCount = videos.reduce((n, v) => n + (v.combos?.length || 0), 0)

  return (
    <div className="events">
      <div className="events-form">
        <p className="events-help">
          Describe the moments in the order they happen. Each event needs a visual description, an on-screen text cue or a speech cue.
        </p>
        {events.map((ev, i) => (
          <div className="event" key={i}>
            <span className="event-num" aria-hidden="true">{i + 1}</span>
            <div className="event-fields">
              <Input
                value={ev.q}
                aria-label={`Event ${i + 1}: visual description`}
                placeholder={`Event ${i + 1}: what is on screen`}
                onChange={(e) => setField(i, 'q', e.target.value)}
                onPressEnter={runSearch}
              />
              <div className="event-cues">
                <Input
                  addonBefore="OCR"
                  value={ev.ocr}
                  aria-label={`Event ${i + 1}: on-screen text (optional)`}
                  placeholder="On-screen text (optional)"
                  onChange={(e) => setField(i, 'ocr', e.target.value)}
                  onPressEnter={runSearch}
                />
                <Input
                  addonBefore="ASR"
                  value={ev.asr}
                  aria-label={`Event ${i + 1}: spoken words (optional)`}
                  placeholder="Spoken words (optional)"
                  onChange={(e) => setField(i, 'asr', e.target.value)}
                  onPressEnter={runSearch}
                />
              </div>
            </div>
            <Button
              type="text"
              icon={<CloseOutlined />}
              disabled={events.length <= 2}
              onClick={() => removeEvent(i)}
              aria-label={`Remove event ${i + 1}`}
              title={events.length <= 2 ? 'At least two events are needed' : `Remove event ${i + 1}`}
            />
          </div>
        ))}
        <div className="events-controls">
          <Button icon={<PlusOutlined />} onClick={addEvent}>Add event</Button>
          <label>
            Max gap between events
            <InputNumber min={1} value={maxGapS} onChange={setMaxGapS} placeholder="No limit" aria-label="Max gap between events, in seconds" addonAfter="s" style={{ width: 150 }} />
          </label>
          <label>
            Candidate videos
            <InputNumber min={1} max={20} value={topVideos} onChange={(v) => setTopVideos(v || 2)} aria-label="Number of candidate videos" style={{ width: 80 }} />
          </label>
          <label>
            Model
            <Select
              value={model}
              onChange={onModelChange}
              style={{ width: 110 }}
              options={[{ value: 'beit3', label: 'BEiT-3' }, { value: 'jina', label: 'Jina' }, { value: 'pe', label: 'PE' }]}
            />
          </label>
          <Checkbox checked={translate} onChange={(e) => onTranslateChange(e.target.checked)}>
            Translate Vietnamese descriptions to English
          </Checkbox>
          <span className="toolbar-spacer" />
          <Button type="primary" icon={<SearchOutlined />} loading={loading} onClick={runSearch}>Search sequence</Button>
        </div>
      </div>

      <div className="events-results" aria-live="polite">
        {error && <Alert type="error" showIcon message={error} />}
        {loading && <Skeleton active paragraph={{ rows: 6 }} />}
        {result && !loading && sequenceCount === 0 && (
          <div className="state">
            <h2>No sequence matched these events in order</h2>
            <p>Loosen a description, remove a cue, or raise the max gap.</p>
          </div>
        )}
        {result && !loading && sequenceCount > 0 && (
          <>
            <div className="events-summary">
              {sequenceCount} {sequenceCount === 1 ? 'sequence' : 'sequences'} in {videos.length} {videos.length === 1 ? 'video' : 'videos'}
              {result.ocr_asr_applied ? ` · the OCR/ASR cues matched ${result.ocr_asr_boosted_frames || 0} frames` : ''}
            </div>
            {videos.map((vid, vi) => (
              <section className="seq-video" key={vid.video_id}>
                <div className="row-head">
                  <h3 className="row-title">{videoLabel(vid)}</h3>
                  {vid.fps ? <span className="row-sub">{vid.fps} fps</span> : null}
                </div>
                {(vid.combos || []).map((combo, ci) => (
                  <div className="seq" key={ci}>
                    <div className="seq-head">
                      <span className="seq-rank">#{ci + 1}</span>
                      <span className="seq-frames">Frames {combo.map((fid, ei) => curFrame(vi, ci, ei, fid)).join(' → ')}</span>
                    </div>
                    <div className="seq-track">
                      {combo.map((fid, ei) => (
                        <FrameTile
                          key={ei}
                          vid={vid}
                          eventIdx={ei}
                          origFrameId={fid}
                          frameId={curFrame(vi, ci, ei, fid)}
                          score={scoreOf(vid, ei, fid)}
                          onNudge={(d) => nudge(vi, ci, ei, fid, d)}
                          onReset={() => resetFrame(vi, ci, ei)}
                          onStrip={onStrip}
                        />
                      ))}
                    </div>
                  </div>
                ))}
              </section>
            ))}
          </>
        )}
      </div>
    </div>
  )
}
