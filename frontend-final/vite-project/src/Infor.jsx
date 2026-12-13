import { useEffect, useRef, useState } from 'react'
import { Alert, Modal, Segmented, Skeleton } from 'antd'
import { LinkOutlined } from '@ant-design/icons'
import { searchinfo } from './api'
import { clock, frameSrc, videoLabel, withTime } from './format'

// Keyframe strip: the 10 keyframes before and after the selected one (or the whole video),
// the selected keyframe outlined in red.
export default function Infor({ selectedFrame, onClose }) {
  const [frames, setFrames] = useState(null)
  const [targetIdx, setTargetIdx] = useState(null)
  const [error, setError] = useState('')
  const [range, setRange] = useState('window')
  const targetRef = useRef(null)

  useEffect(() => {
    if (!selectedFrame) return undefined
    let cancelled = false
    setFrames(null)
    setError('')
    searchinfo({ ...selectedFrame, full: range === 'all', window: 10 })
      .then(({ data }) => {
        if (cancelled) return
        setFrames(data.results || [])
        setTargetIdx(data.target_idx ?? selectedFrame?.idx ?? null)
      })
      .catch((err) => {
        if (cancelled) return
        setFrames([])
        setError(err.response?.data?.error || 'The neighbouring keyframes could not be loaded.')
      })
    return () => { cancelled = true }
  }, [selectedFrame, range])

  useEffect(() => {
    if (frames?.length) targetRef.current?.scrollIntoView({ block: 'center' })
  }, [frames])

  const title = selectedFrame
    ? `${videoLabel(selectedFrame.video_id ? { video_id: selectedFrame.video_id } : selectedFrame)} · around frame ${selectedFrame.frame_id}`
    : ''

  return (
    <Modal open={!!selectedFrame} onCancel={onClose} footer={null} width={1080} title={title} destroyOnClose>
      <div className="strip-bar">
        <Segmented
          value={range}
          onChange={setRange}
          options={[{ value: 'window', label: '±10 keyframes' }, { value: 'all', label: 'Whole video' }]}
        />
        {frames?.length > 0 && <span>{frames.length} keyframes · the selected one is outlined in red</span>}
      </div>
      {error && <Alert type="error" showIcon message={error} />}
      {frames === null && <Skeleton active paragraph={{ rows: 6 }} />}
      {frames?.length === 0 && !error && <div className="muted">No keyframes were found around this frame.</div>}
      {frames?.length > 0 && (
        <div className="strip-grid" style={{ maxHeight: '68vh', overflowY: 'auto', padding: 4 }}>
          {frames.map((f) => {
            const isTarget = Number(f.idx) === Number(targetIdx)
            const link = withTime(f.video_url, f.frame_stamp)
            return (
              <div className="tile" key={`${f.video_id}-${f.frame_id}`} ref={isTarget ? targetRef : undefined}>
                <div className={isTarget ? 'tile-frame target' : 'tile-frame'} style={{ cursor: 'default' }}>
                  <img src={frameSrc(f.path)} alt={`Keyframe ${f.frame_id}`} loading="lazy" />
                </div>
                <div className="tile-label">
                  <b>{f.frame_id}</b>
                  <span>{clock(f.frame_stamp)}</span>
                  {link && (
                    <a href={link} target="_blank" rel="noopener noreferrer" aria-label={`Open the video at ${clock(f.frame_stamp)} in a new tab`}>
                      <LinkOutlined />
                    </a>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </Modal>
  )
}
