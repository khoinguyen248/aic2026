import { Modal } from 'antd'

// Builds a YouTube embed URL that starts at the requested second, or null for other links.
function embedUrl(url) {
  if (!url) return null
  const match = url.match(/(?:youtu\.be\/|v\/|u\/\w\/|embed\/|watch\?v=|&v=)([^#&?]{11})/)
  if (!match) return null
  let start = 0
  try {
    const params = new URL(url).searchParams
    start = parseInt(String(params.get('start') || params.get('t') || '0').replace('s', ''), 10) || 0
  } catch { /* keep 0 */ }
  return `https://www.youtube.com/embed/${match[1]}?autoplay=1&start=${start}`
}

export default function YoutubePlayer({ url, title, onClose }) {
  const src = embedUrl(url)
  return (
    <Modal open={!!url} onCancel={onClose} footer={null} width={960} title={title} destroyOnClose centered>
      <div className="player-frame">
        {src
          ? <iframe src={src} title={title || 'Video player'} allow="autoplay; encrypted-media; picture-in-picture" allowFullScreen />
          : <div className="player-empty">This video's link cannot be played here.</div>}
      </div>
    </Modal>
  )
}
