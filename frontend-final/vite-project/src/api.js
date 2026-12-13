import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api'

const API = axios.create({
    baseURL: API_BASE,
    headers: {
        'Content-Type': 'application/json'
    }
})

// Session: the backend sets an HttpOnly cookie at sign-in, so same-origin requests (API
// calls and keyframe <img> requests) carry it automatically. A 401 anywhere ends the
// session in the UI.
API.interceptors.response.use(
    (response) => response,
    (error) => {
        const url = error?.config?.url || ''
        if (error?.response?.status === 401 && !url.startsWith('/auth/')) {
            window.dispatchEvent(new CustomEvent('auth:expired', { detail: error.response.data }))
        }
        return Promise.reject(error)
    }
)

// Authentication and administration
export const login = (data) => API.post('/auth/login', data)
export const logout = () => API.post('/auth/logout')
export const currentUser = () => API.get('/auth/me')
export const myCollections = () => API.get('/collections')
export const adminCollections = () => API.get('/admin/collections')
export const importCollection = (data) => API.post('/admin/collections/import', data)
export const publishCollection = (id, departmentId) => API.post(`/admin/collections/${id}/publish`, { department_id: departmentId })
export const withdrawCollection = (id) => API.post(`/admin/collections/${id}/withdraw`)
export const listUsers = () => API.get('/admin/users')
export const createUser = (data) => API.post('/admin/users', data)
export const updateUser = (username, data) => API.patch(`/admin/users/${encodeURIComponent(username)}`, data)
export const listRoles = () => API.get('/admin/roles')
export const listDepartments = () => API.get('/admin/departments')
export const createDepartment = (data) => API.post('/admin/departments', data)

// Error message helper shared by the pages
export const errorMessage = (err, fallback = 'Request failed') =>
    err?.response?.data?.error || err?.message || fallback

// Search
export const search = (data) => API.post('/search/collection', data)
export const searchImage = (data) => API.post('/search/image', data, {
    headers: { 'Content-Type': 'multipart/form-data' }
})
export const ocrSearch = (data) => API.post('/search/ocr', data)
export const asrSearch = (data) => API.post('/search/asr', data)
export const trakeSearch = (data) => API.post('/search/trake', data)
// Hybrid: keep only the frames of a visual top-K result that also match an OCR / ASR query
export const ocrFilter = (data) => API.post('/search/ocr_filter', data)
export const asrFilter = (data) => API.post('/search/asr_filter', data)
// Inspector, keyframe strip and ASR segments
export const frameDetail = (data) => API.post('/search/frame_detail', data)
export const searchinfo = (data) => API.post('/search/infoframes', data)
export const framesInRange = (data) => API.post('/search/framerange', data)
// One original frame decoded from the video file (404 when the server has no video files)
export const frameUrl = (L, V, frameId) =>
    `${API_BASE}/search/frame?L=${encodeURIComponent(L)}&V=${encodeURIComponent(V)}&frame_id=${frameId}`
