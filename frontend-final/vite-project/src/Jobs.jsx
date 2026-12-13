import { useEffect, useMemo, useRef, useState } from 'react'
import { Alert, Button, Checkbox, Input, InputNumber, Pagination, Popover, Segmented, Select, Upload } from 'antd'
import {
  CaretDownOutlined, CloseOutlined, ExclamationOutlined, PictureOutlined, SearchOutlined, SlidersOutlined,
} from '@ant-design/icons'
import { asrFilter, asrSearch, errorMessage, ocrFilter, ocrSearch, search, searchImage } from './api'
import { frameIdOf, locate, secondsOf, videoLabel, withTime } from './format'
import ResultCard from './ResultCard'
import Inspector from './Inspector'
import Infor from './Infor'
import YoutubePlayer from './YoutubePlayer'
import TrakePanel from './TrakePanel'
import AsrResults, { AsrSkeleton } from './AsrResults'

const MODELS = [
  { value: 'beit3', label: 'BEiT-3' },
  { value: 'jina', label: 'Jina' },
  { value: 'pe', label: 'PE' },
]
const modelName = (m) => MODELS.find((x) => x.value === m)?.label || m

const PLACEHOLDER = {
  visual: 'Describe one moment, e.g. a reporter standing on a flooded street',
  ocr: 'Type on-screen text, e.g. a name, a headline or a score',
  asr: 'Type spoken words, e.g. mưa lớn gây ngập',
}
const KIND_LABEL = { visual: 'visual description', image: 'image', ocr: 'on-screen text', asr: 'speech' }
const FILTER_NAME = { ocr: 'OCR', asr: 'ASR' }
const frameKey = (f) => `${f.video_id}|${frameIdOf(f)}`

function Jobs({ header = null, availableModes = null, collectionsLoaded = true }) {
  // A mode is offered only if at least one collection the user may search supports it.
  // availableModes === null means the stand-alone workbench (no access control).
  const gated = Array.isArray(availableModes)
  const modeAvailable = (m) => !gated || availableModes.some((c) => (c.modes || []).includes(m))
  const noCollections = gated && collectionsLoaded && availableModes.length === 0

  const [mode, setMode] = useState('visual')
  const [query, setQuery] = useState('')
  const [image, setImage] = useState(null) // { file, preview }
  const [hint, setHint] = useState('')
  const [model, setModel] = useState('beit3')
  const [topk, setTopk] = useState(100)
  const [translate, setTranslate] = useState(false)

  // Hybrid filters: OCR / ASR text that the visual top-K must also match (AND, order kept).
  const [filters, setFilters] = useState({ ocr: '', asr: '' })
  const [pop, setPop] = useState(null) // 'ocr' | 'asr' | null
  const [popChoice, setPopChoice] = useState('only')
  const [popText, setPopText] = useState('')

  const [req, setReq] = useState({ status: 'idle', error: '' })
  const [slow, setSlow] = useState(false)
  const [last, setLast] = useState(null) // { kind, text, imageName, model }
  const [frames, setFrames] = useState([])
  const [segments, setSegments] = useState([])
  const [keep, setKeep] = useState({ ocr: null, asr: null, loading: false, error: '' })

  const [sortBy, setSortBy] = useState('relevance')
  const [filterLs, setFilterLs] = useState([])
  const [filterVideos, setFilterVideos] = useState([])
  const [excluded, setExcluded] = useState([])
  const [keepScope, setKeepScope] = useState(true)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(24)

  const [inspect, setInspect] = useState(null) // { item, kind }
  const [strip, setStrip] = useState(null)
  const [play, setPlay] = useState(null) // { url, title }

  const reqId = useRef(0)
  const inputRef = useRef(null)

  // Model loading on the backend can take up to a minute; say so instead of looking frozen.
  useEffect(() => {
    if (req.status !== 'loading') { setSlow(false); return undefined }
    const t = setTimeout(() => setSlow(true), 4000)
    return () => clearTimeout(t)
  }, [req.status])

  useEffect(() => () => { if (image?.preview) URL.revokeObjectURL(image.preview) }, [image])

  const clearScope = () => { setFilterLs([]); setFilterVideos([]); setExcluded([]); setPage(1) }

  const runSearch = async (nextMode = mode) => {
    const text = query.trim()
    if (nextMode === 'trake' || noCollections) return
    const byImage = nextMode === 'visual' && image
    if (!text && !byImage) {
      setHint(nextMode === 'visual' ? 'Type a description or add an image first.' : `Type the ${nextMode === 'ocr' ? 'on-screen text' : 'spoken words'} to find first.`)
      inputRef.current?.focus()
      return
    }
    setHint('')
    const id = ++reqId.current
    setReq({ status: 'loading', error: '' })
    setInspect(null)
    if (!keepScope) clearScope(); else setPage(1)
    const k = Number(topk) || 100
    try {
      let resp
      let kind
      if (byImage) {
        const form = new FormData()
        form.append('image', image.file)
        form.append('model', model)
        form.append('top_k', String(k))
        resp = await searchImage(form)
        kind = 'image'
      } else if (nextMode === 'visual') {
        resp = await search({ query1: text, k, model })
        kind = 'visual'
      } else if (nextMode === 'ocr') {
        resp = await ocrSearch({ query: text, k })
        kind = 'ocr'
      } else {
        resp = await asrSearch({ query: text, k })
        kind = 'asr'
      }
      if (id !== reqId.current) return
      if (resp.data?.ok === false) throw new Error(resp.data.error || 'The search failed.')
      const rows = (resp.data?.results || []).filter(Boolean)
      if (kind === 'asr') { setSegments(rows); setFrames([]) } else { setFrames(rows); setSegments([]) }
      setLast({ kind, text: byImage ? '' : text, imageName: byImage ? image.file.name : '', model })
      setReq({ status: 'done', error: '' })
    } catch (err) {
      if (id !== reqId.current) return
      setReq({ status: 'error', error: errorMessage(err, 'The search service could not be reached.') })
    }
  }

  // Recompute the hybrid filter whenever the visual result or a filter changes. The original
  // result is kept, so removing a filter restores it.
  const visualKind = last?.kind === 'visual' || last?.kind === 'image'
  useEffect(() => {
    if (!visualKind || (!filters.ocr && !filters.asr) || !frames.length) {
      setKeep({ ocr: null, asr: null, loading: false, error: '' })
      return undefined
    }
    let alive = true
    const pairs = frames
      .map((f) => ({ video_id: f.video_id, frame_id: frameIdOf(f) }))
      .filter((f) => f.video_id && f.frame_id != null)
    setKeep((s) => ({ ...s, loading: true, error: '' }))
    const run = (kind) => {
      if (!filters[kind]) return Promise.resolve(null)
      const call = kind === 'ocr' ? ocrFilter : asrFilter
      return call({ frames: pairs, query: filters[kind] })
        .then((r) => new Set((r.data?.results || []).map(frameKey)))
    }
    Promise.all([run('ocr'), run('asr')])
      .then(([ocr, asr]) => { if (alive) setKeep({ ocr, asr, loading: false, error: '' }) })
      .catch((err) => {
        if (alive) setKeep({ ocr: null, asr: null, loading: false, error: errorMessage(err, 'The filter could not be applied.') })
      })
    return () => { alive = false }
  }, [frames, filters, visualKind])

  const hybridFrames = useMemo(() => (
    visualKind && !keep.error
      ? frames.filter((f) => (!keep.ocr || keep.ocr.has(frameKey(f))) && (!keep.asr || keep.asr.has(frameKey(f))))
      : frames
  ), [frames, keep, visualKind])

  const videoOptions = useMemo(() => {
    const seen = new Map()
    hybridFrames.forEach((f) => {
      const { L, V } = locate(f)
      if (L && V) seen.set(`${L}_${V}`, { L, V })
    })
    return [...seen.entries()].sort(([a], [b]) => a.localeCompare(b, undefined, { numeric: true }))
  }, [hybridFrames])
  const collectionOptions = [...new Set(videoOptions.map(([, { L }]) => L))]

  const shown = useMemo(() => {
    const list = hybridFrames.filter((f) => {
      const { L, V } = locate(f)
      if (filterLs.length && !filterLs.includes(L)) return false
      if (filterVideos.length && !filterVideos.includes(`${L}_${V}`)) return false
      if (excluded.includes(`l:${L}`) || excluded.includes(`v:${L}_${V}`)) return false
      return true
    })
    if (sortBy === 'video') {
      return [...list].sort((a, b) => {
        const la = locate(a)
        const lb = locate(b)
        return `${la.L}_${la.V}`.localeCompare(`${lb.L}_${lb.V}`, undefined, { numeric: true }) || secondsOf(a) - secondsOf(b)
      })
    }
    return list
  }, [hybridFrames, filterLs, filterVideos, excluded, sortBy])
  const paged = shown.slice((page - 1) * pageSize, page * pageSize)
  const scoped = filterLs.length + filterVideos.length + excluded.length > 0

  // Chip popover for OCR / ASR: "only" searches that index with the search-bar text;
  // "hybrid" filters the visual result by that index.
  const openPop = (kind, open) => {
    if (!open) { setPop(null); return }
    setPop(kind)
    setPopChoice(filters[kind] ? 'hybrid' : 'only')
    setPopText(filters[kind] || '')
  }
  const chooseOnly = (kind) => {
    setPop(null)
    setFilters({ ocr: '', asr: '' })
    setMode(kind)
    if (query.trim()) runSearch(kind)
    else { setHint(''); setTimeout(() => inputRef.current?.focus(), 0) }
  }
  const applyFilter = (kind) => {
    const text = popText.trim()
    if (!text) return
    setFilters((f) => ({ ...f, [kind]: text }))
    setPop(null)
    if (mode !== 'visual') {
      setMode('visual')
      if (!visualKind && (query.trim() || image)) runSearch('visual')
    }
  }
  const removeFilter = (kind) => { setFilters((f) => ({ ...f, [kind]: '' })); setPop(null) }

  const pickImage = (file) => {
    if (!file?.type?.startsWith('image/')) { setHint('Choose a JPG, PNG or WEBP image.'); return false }
    setImage({ file, preview: URL.createObjectURL(file) })
    setMode('visual')
    setHint('')
    return false
  }
  const onDrop = (e) => {
    const file = e.dataTransfer?.files?.[0]
    if (!file || mode !== 'visual') return
    e.preventDefault()
    pickImage(file)
  }

  const openStrip = (item) => {
    const { L, V } = locate(item)
    setStrip({ idx: item.idx, frame_id: frameIdOf(item), L: Number(L), V: Number(V), video_id: item.video_id })
  }
  const openPlayer = (item) => {
    const url = withTime(item.video_url, secondsOf(item))
    if (url) setPlay({ url, title: videoLabel(item) })
  }

  const popover = (kind) => (
    <div className="pop-form">
      <Segmented
        block
        value={popChoice}
        onChange={setPopChoice}
        options={[{ value: 'only', label: `${FILTER_NAME[kind]} only` }, { value: 'hybrid', label: 'Hybrid filter' }]}
      />
      {popChoice === 'only' ? (
        <>
          <div className="pop-help">
            Searches {kind === 'ocr' ? 'on-screen text' : 'speech transcripts'} for the words in the search bar.
          </div>
          <Button type="primary" block onClick={() => chooseOnly(kind)}>Search {FILTER_NAME[kind]} only</Button>
        </>
      ) : (
        <>
          <div className="pop-help">
            Keeps the visual results whose {kind === 'ocr' ? 'on-screen text' : 'speech'} matches, in their original order.
          </div>
          <Input
            value={popText}
            autoFocus
            aria-label={`${FILTER_NAME[kind]} filter text`}
            placeholder={kind === 'ocr' ? 'Text on screen, e.g. ngập' : 'Spoken words'}
            onChange={(e) => setPopText(e.target.value)}
            onPressEnter={() => applyFilter(kind)}
          />
          <Button type="primary" block disabled={!popText.trim()} onClick={() => applyFilter(kind)}>Apply filter</Button>
          {filters[kind] && <Button block onClick={() => removeFilter(kind)}>Remove filter</Button>}
        </>
      )}
    </div>
  )

  const chip = (value, label, gate = value) => {
    const available = modeAvailable(gate)
    const common = {
      type: 'button',
      className: 'chip',
      disabled: !available || noCollections,
      title: available ? undefined : 'Not offered by the collections you can search',
    }
    if (value === 'ocr' || value === 'asr') {
      return (
        <Popover
          key={value}
          trigger="click"
          placement="bottom"
          open={pop === value}
          onOpenChange={(open) => openPop(value, open)}
          content={popover(value)}
        >
          <button {...common} aria-pressed={mode === value} aria-haspopup="dialog">
            {label}{filters[value] ? ' · filter' : ''} <CaretDownOutlined className="chip-caret" />
          </button>
        </Popover>
      )
    }
    return (
      <button key={value} {...common} aria-pressed={mode === value} onClick={() => { setMode(value); setHint('') }}>
        {label}
      </button>
    )
  }

  const advanced = (
    <div className="pop-form">
      <label className="pop-help">
        Model for visual and image search
        <Select value={model} onChange={setModel} options={MODELS} style={{ width: '100%', marginTop: 6 }} />
      </label>
      <label className="pop-help">
        Results per search (top-K)
        <InputNumber value={topk} min={1} max={1000} onChange={(v) => setTopk(v || 100)} style={{ width: '100%', marginTop: 6 }} />
      </label>
    </div>
  )

  const filterTags = (filters.ocr || filters.asr) && mode !== 'trake' && (
    <div className="filter-tags" aria-label="Active hybrid filters">
      {['ocr', 'asr'].filter((k) => filters[k]).map((k) => (
        <span className="filter-tag" key={k}>
          {FILTER_NAME[k]} filter <b>“{filters[k]}”</b>
          <button type="button" onClick={() => removeFilter(k)} aria-label={`Remove the ${FILTER_NAME[k]} filter`}><CloseOutlined /></button>
        </span>
      ))}
    </div>
  )

  const summary = () => {
    if (!last) return ''
    const what = last.kind === 'image' ? `“${last.imageName}”` : `“${last.text}”`
    const parts = [`${KIND_LABEL[last.kind]} · ${what}`]
    if (last.kind === 'visual' || last.kind === 'image') parts.push(modelName(last.model))
    if (shown.length !== frames.length) parts.push(`of ${frames.length} returned`)
    return parts.join(' · ')
  }

  const renderResults = () => {
    if (noCollections) {
      return (
        <div className="state">
          <div className="state-icon"><SearchOutlined /></div>
          <h2>No collections are shared with your account</h2>
          <p>Search covers only the collections published to your departments. Ask an administrator to grant you a department.</p>
        </div>
      )
    }
    if (req.status === 'loading') {
      return (
        <div aria-live="polite" aria-busy="true">
          <div className="loading-note">
            {slow
              ? `Still working. The first search after switching to ${modelName(model)} loads the model, which can take up to a minute.`
              : 'Searching…'}
          </div>
          {mode === 'asr'
            ? <AsrSkeleton />
            : (
              <div className="result-grid">
                {Array.from({ length: 12 }, (_, i) => (
                  <div key={i}><div className="skeleton skeleton-thumb" /><div className="skeleton skeleton-line" /></div>
                ))}
              </div>
            )}
        </div>
      )
    }
    if (req.status === 'error') {
      return (
        <div className="state" role="alert">
          <div className="state-icon error"><ExclamationOutlined /></div>
          <h2>The search did not complete</h2>
          <p>{req.error}</p>
          <div className="state-actions"><Button type="primary" onClick={() => runSearch()}>Try again</Button></div>
        </div>
      )
    }
    if (!last) {
      return (
        <div className="mode-guide">
          <div><b>Visual</b><span>Describe one moment in words, or add an image to find frames that look like it.</span></div>
          <div><b>ASR</b><span>Find what is said. Use it alone, or as a Hybrid filter on visual results.</span></div>
          <div><b>OCR</b><span>Find text shown on screen. Use it alone, or as a Hybrid filter on visual results.</span></div>
          <div><b>Ordered events</b><span>Describe two or more moments in order to find the video where they happen.</span></div>
        </div>
      )
    }
    if (last.kind === 'asr') {
      if (!segments.length) {
        return (
          <div className="state">
            <h2>No speech matched “{last.text}”</h2>
            <p>Try fewer or different words.</p>
          </div>
        )
      }
      return (
        <>
          <div className="toolbar">
            <div className="toolbar-count">{segments.length} speech segments<small>{summary()}</small></div>
          </div>
          <AsrResults
            results={segments}
            query={last.text}
            onOpenFrame={(item) => setInspect({ item, kind: 'asr' })}
            onPlay={openPlayer}
          />
        </>
      )
    }
    if (!frames.length) {
      return (
        <div className="state">
          <h2>No frames matched {last.kind === 'image' ? 'this image' : `“${last.text}”`}</h2>
          <p>Try different words{last.kind === 'ocr' ? '' : ', another model'} or more results per search.</p>
        </div>
      )
    }
    return (
      <>
        <div className="toolbar">
          <div className="toolbar-count">{shown.length} {shown.length === 1 ? 'frame' : 'frames'}<small>{summary()}</small></div>
          <div className="toolbar-controls">
          <Select
            value={sortBy}
            onChange={(v) => { setSortBy(v); setPage(1) }}
            aria-label="Sort results"
            options={[{ value: 'relevance', label: 'Sort: relevance' }, { value: 'video', label: 'Sort: video, then time' }]}
          />
          <Select
            mode="multiple" allowClear maxTagCount="responsive" placeholder="Collection" aria-label="Filter by collection"
            value={filterLs}
            onChange={(v) => { setFilterLs(v); setFilterVideos([]); setPage(1) }}
            options={collectionOptions.map((L) => ({ value: L, label: `L${L}` }))}
          />
          <Select
            mode="multiple" allowClear showSearch maxTagCount="responsive" placeholder="Video" aria-label="Filter by video"
            value={filterVideos}
            onChange={(v) => { setFilterVideos(v); setPage(1) }}
            options={videoOptions
              .filter(([, { L }]) => !filterLs.length || filterLs.includes(L))
              .map(([key, { L, V }]) => ({ value: key, label: `L${L} · V${V}` }))}
          />
          <Select
            mode="multiple" allowClear showSearch maxTagCount="responsive" placeholder="Exclude" aria-label="Exclude a collection or video"
            className="toolbar-exclude"
            value={excluded}
            onChange={(v) => { setExcluded(v); setPage(1) }}
            options={[
              ...collectionOptions.map((L) => ({ value: `l:${L}`, label: `All of L${L}` })),
              ...videoOptions.map(([key, { L, V }]) => ({ value: `v:${key}`, label: `L${L} · V${V}` })),
            ]}
          />
          <Checkbox checked={keepScope} onChange={(e) => setKeepScope(e.target.checked)}>Keep for next search</Checkbox>
          {scoped && <Button type="text" onClick={clearScope}>Clear</Button>}
          </div>
        </div>
        {keep.error && <Alert type="warning" showIcon style={{ marginBottom: 16 }} message={`The hybrid filter could not be applied, so all visual results are shown. ${keep.error}`} />}
        {keep.loading ? (
          <div className="result-grid" aria-busy="true">
            {Array.from({ length: 12 }, (_, i) => <div key={i}><div className="skeleton skeleton-thumb" /><div className="skeleton skeleton-line" /></div>)}
          </div>
        ) : shown.length === 0 ? (
          <div className="state">
            {hybridFrames.length === 0 ? (
              <>
                <h2>None of the {frames.length} visual results passed the filter</h2>
                <p>{['ocr', 'asr'].filter((k) => filters[k]).map((k) => `${FILTER_NAME[k]} “${filters[k]}”`).join(' and ')} matched no frame in this result.</p>
                <div className="state-actions">
                  {['ocr', 'asr'].filter((k) => filters[k]).map((k) => (
                    <Button key={k} onClick={() => removeFilter(k)}>Remove {FILTER_NAME[k]} filter</Button>
                  ))}
                </div>
              </>
            ) : (
              <>
                <h2>No result in the chosen collections or videos</h2>
                <p>The collection, video and exclude filters hide every result.</p>
                <div className="state-actions"><Button onClick={clearScope}>Clear filters</Button></div>
              </>
            )}
          </div>
        ) : (
          <>
            <div className="result-grid">
              {paged.map((item, i) => (
                <ResultCard
                  key={`${frameKey(item)}-${i}`}
                  item={item}
                  kind={last.kind}
                  query={last.text}
                  onOpen={(it) => setInspect({ item: it, kind: last.kind })}
                  onStrip={openStrip}
                  onPlay={openPlayer}
                />
              ))}
            </div>
            {shown.length > 24 ? (
              <div style={{ display: 'flex', justifyContent: 'center', marginTop: 32 }}>
                <Pagination
                  current={page}
                  pageSize={pageSize}
                  total={shown.length}
                  showSizeChanger
                  pageSizeOptions={[24, 48, 96]}
                  onChange={(p, ps) => { setPage(ps !== pageSize ? 1 : p); setPageSize(ps) }}
                />
              </div>
            ) : null}
          </>
        )}
      </>
    )
  }

  return (
    <>
      {header}
      <main className="search-page">
        <div className="search-top">
          {!last && mode !== 'trake' && req.status === 'idle' && (
            <div className="search-intro">
              <h1>Search the video archive</h1>
              <p>Find a moment by what it shows, what is said, or the text on screen.</p>
            </div>
          )}

          {mode !== 'trake' && (
            <div className="searchbar" onDragOver={(e) => { if (mode === 'visual') e.preventDefault() }} onDrop={onDrop}>
              <SearchOutlined className="searchbar-icon" aria-hidden="true" />
              {image && mode === 'visual' ? (
                <div className="image-query">
                  <img src={image.preview} alt="" />
                  <span className="image-query-name">{image.file.name}</span>
                  <span className="image-query-hint">Search by image</span>
                  <Button type="text" size="small" icon={<CloseOutlined />} aria-label="Remove the image" onClick={() => setImage(null)} />
                </div>
              ) : (
                <Input
                  ref={inputRef}
                  variant="borderless"
                  value={query}
                  disabled={noCollections}
                  aria-label="Search query"
                  placeholder={PLACEHOLDER[mode]}
                  onChange={(e) => { setQuery(e.target.value); if (hint) setHint('') }}
                  onPressEnter={() => runSearch()}
                />
              )}
              {mode === 'visual' && !image && (
                <Upload accept="image/jpeg,image/png,image/webp" showUploadList={false} beforeUpload={pickImage} disabled={noCollections}>
                  <Button type="text" icon={<PictureOutlined />} aria-label="Search by image" title="Search by image (or drop one here)" disabled={noCollections} />
                </Upload>
              )}
              <Popover trigger="click" placement="bottomRight" content={advanced}>
                <Button type="text" icon={<SlidersOutlined />} disabled={noCollections} aria-label="Advanced settings"><span className="btn-label">Advanced</span></Button>
              </Popover>
              <Button type="primary" icon={<SearchOutlined />} loading={req.status === 'loading'} disabled={noCollections} onClick={() => runSearch()} aria-label="Search">
                <span className="btn-label">Search</span>
              </Button>
            </div>
          )}
          {hint && <div className="pop-help" role="status" style={{ marginTop: 8, textAlign: 'center' }}>{hint}</div>}

          <div className="mode-row" role="group" aria-label="Search mode">
            {chip('visual', 'Visual')}
            {chip('asr', 'ASR')}
            {chip('ocr', 'OCR')}
            {chip('trake', 'Ordered events', 'ordered_events')}
          </div>
          {filterTags}
        </div>

        {mode === 'trake' ? (
          <TrakePanel
            model={model}
            onModelChange={setModel}
            translate={translate}
            onTranslateChange={setTranslate}
            onStrip={setStrip}
          />
        ) : (
          <div className="results">{renderResults()}</div>
        )}
      </main>

      <Inspector
        item={inspect?.item || null}
        kind={inspect?.kind}
        query={last?.text || ''}
        filters={filters}
        onClose={() => setInspect(null)}
        onStrip={openStrip}
        onPlay={openPlayer}
      />
      <Infor selectedFrame={strip} onClose={() => setStrip(null)} />
      <YoutubePlayer url={play?.url} title={play?.title} onClose={() => setPlay(null)} />
    </>
  )
}

export default Jobs
