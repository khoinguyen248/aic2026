import { useCallback, useEffect, useState } from 'react'
import { Spin } from 'antd'
import './App.css'
import Jobs from './Jobs'
import Login from './Login'
import CollectionsPage from './CollectionsPage'
import AdminPage from './AdminPage'
import { AppHeader } from './Shell'
import { currentUser, logout, myCollections } from './api'

function App() {
  const [state, setState] = useState({ loading: true, authEnabled: true, user: null })
  const [collections, setCollections] = useState([])
  const [collectionsLoaded, setCollectionsLoaded] = useState(false)
  const [page, setPage] = useState('search')
  const [notice, setNotice] = useState('')

  const loadCollections = useCallback(async () => {
    try {
      const { data } = await myCollections()
      setCollections(data.collections || [])
    } catch {
      setCollections([])
    } finally {
      setCollectionsLoaded(true)
    }
  }, [])

  useEffect(() => {
    currentUser()
      .then(({ data }) => setState({ loading: false, authEnabled: data.auth_enabled !== false, user: data.user }))
      .catch(() => setState({ loading: false, authEnabled: true, user: null }))
  }, [])

  useEffect(() => {
    if (state.user) loadCollections()
  }, [state.user, loadCollections])

  // A 401 anywhere (see api.js) ends the session and returns to sign-in.
  useEffect(() => {
    const onExpired = () => {
      setNotice('Your session has ended. Sign in again to continue.')
      setState((s) => ({ ...s, user: null }))
    }
    window.addEventListener('auth:expired', onExpired)
    return () => window.removeEventListener('auth:expired', onExpired)
  }, [])

  const signOut = async () => {
    try { await logout() } catch { /* the session is cleared locally anyway */ }
    setNotice('')
    setPage('search')
    setCollectionsLoaded(false)
    setState((s) => ({ ...s, user: null }))
  }

  if (state.loading) {
    return <div style={{ display: 'grid', placeItems: 'center', height: '100vh' }}><Spin size="large" /></div>
  }
  // Authentication disabled on the backend: stand-alone retrieval workbench, no access control.
  if (!state.authEnabled) return <Jobs header={<AppHeader />} />
  if (!state.user) {
    return <Login notice={notice} onSignedIn={(user) => { setNotice(''); setState((s) => ({ ...s, user })) }} />
  }

  const header = (
    <AppHeader session={{ user: state.user, collections, page, setPage, onLogout: signOut }} />
  )
  return (
    <>
      {/* The search page stays mounted so its query and results survive navigation. */}
      <div style={{ display: page === 'search' ? 'block' : 'none' }}>
        <Jobs header={header} availableModes={collectionsLoaded ? collections : []} collectionsLoaded={collectionsLoaded} />
      </div>
      {page === 'collections' && <>{header}<CollectionsPage user={state.user} /></>}
      {page === 'admin' && <>{header}<AdminPage user={state.user} /></>}
    </>
  )
}

export default App
