import { Button, Popover, Segmented, Tag } from 'antd'
import { LogoutOutlined, UserOutlined } from '@ant-design/icons'
import { PAGES, departmentName, highlightParts } from './format'

export function BrandMark({ size = 30 }) {
  return (
    <svg className="brand-mark" width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
      <rect width="32" height="32" rx="6" fill="#e3262e" />
      <path d="M6 8h20M6 24h20" stroke="#fff" strokeOpacity=".55" strokeWidth="2" strokeDasharray="2 3" />
      <path d="M13 11.5v9l7.5-4.5z" fill="#fff" />
    </svg>
  )
}

export function Highlight({ text, query }) {
  return highlightParts(text, query).map((part, i) =>
    typeof part === 'string' ? <span key={i}>{part}</span> : <mark key={i}>{part.mark}</mark>)
}

function UserArea({ user, collections, page, setPage, onLogout }) {
  const pages = PAGES.filter((p) => user.permissions.includes(p.permission))
  const scope = (
    <div className="scope-pop">
      <div className="scope-pop-role">{user.role_label}</div>
      <div className="scope-pop-name">{user.display_name}</div>
      <div>
        <div className="scope-pop-label">Departments</div>
        {user.departments.length
          ? user.departments.map((d) => <Tag key={d}>{departmentName(d, collections)}</Tag>)
          : <span className="muted">None granted</span>}
      </div>
      <div>
        <div className="scope-pop-label">Searchable collections</div>
        {collections.length
          ? collections.map((c) => <Tag key={c.id}>{c.id}</Tag>)
          : <span className="muted">None</span>}
      </div>
    </div>
  )
  return (
    <div className="header-right">
      {pages.length > 1 && (
        <Segmented value={page} onChange={setPage} options={pages.map(({ value, label }) => ({ value, label }))} />
      )}
      <Popover content={scope} placement="bottomRight" trigger="click">
        <Button type="text" className="user-button" icon={<UserOutlined />} aria-label={`${user.display_name}: departments and collections`}>
          <span className="user-label">{user.display_name}</span>
          <span className="user-dept">
            {user.departments.length} {user.departments.length === 1 ? 'department' : 'departments'}
          </span>
        </Button>
      </Popover>
      <Button type="text" icon={<LogoutOutlined />} onClick={onLogout} aria-label="Sign out" title="Sign out" />
    </div>
  )
}

export function AppHeader({ session }) {
  return (
    <header className="app-header">
      <div className="brand">
        <BrandMark />
        <span className="brand-name">Video Archive</span>
        <span className="brand-sub">Multimodal search</span>
      </div>
      {session && <UserArea {...session} />}
    </header>
  )
}
