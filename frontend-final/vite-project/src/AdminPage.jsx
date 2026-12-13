import { useCallback, useEffect, useState } from 'react'
import { Alert, App as AntdApp, Button, Checkbox, Form, Input, Modal, Select, Space, Table, Tabs, Tag } from 'antd'
import { PlusOutlined, ReloadOutlined } from '@ant-design/icons'
import { createDepartment, createUser, errorMessage, listDepartments, listRoles, listUsers, updateUser } from './api'
import { capitalise } from './format'

const ROLE_COLOR = { administrator: 'volcano', archive_manager: 'geekblue', department_user: 'default' }

export default function AdminPage({ user }) {
  const { message } = AntdApp.useApp()
  const [users, setUsers] = useState([])
  const [roles, setRoles] = useState([])
  const [departments, setDepartments] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [editing, setEditing] = useState(null) // null | {} (new) | user row
  const [depOpen, setDepOpen] = useState(false)

  const reload = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const [u, r, d] = await Promise.all([listUsers(), listRoles(), listDepartments()])
      setUsers(u.data.users || [])
      setRoles(r.data.roles || [])
      setDepartments(d.data.departments || [])
    } catch (err) {
      setError(errorMessage(err, 'Could not load administration data'))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { reload() }, [reload])

  const depName = (id) => departments.find((d) => d.id === id)?.name || id
  const isNew = editing && !editing.username

  const saveUser = async (values) => {
    try {
      if (isNew) {
        await createUser(values)
        message.success(`User ${values.username} created`)
      } else {
        const payload = { display_name: values.display_name, role: values.role, status: values.status, departments: values.departments }
        if (values.password) payload.password = values.password
        await updateUser(editing.username, payload)
        message.success(`User ${editing.username} updated`)
      }
      setEditing(null)
      reload()
    } catch (err) {
      message.error(errorMessage(err, 'Saving failed'))
    }
  }

  const saveDepartment = async (values) => {
    try {
      await createDepartment(values)
      message.success(`Department ${values.name} created`)
      setDepOpen(false)
      reload()
    } catch (err) {
      message.error(errorMessage(err, 'Saving failed'))
    }
  }

  const userColumns = [
    { title: 'Username', dataIndex: 'username', render: (v) => <><b>{v}</b>{v === user.username && <Tag style={{ marginLeft: 6 }}>you</Tag>}</> },
    { title: 'Name', dataIndex: 'display_name' },
    { title: 'Role', dataIndex: 'role', render: (v, r) => <Tag color={ROLE_COLOR[v]}>{r.role_label}</Tag> },
    { title: 'Departments', dataIndex: 'departments', render: (d = []) => (d.length ? d.map((x) => <Tag key={x}>{depName(x)}</Tag>) : <span className="muted">None</span>) },
    { title: 'Status', dataIndex: 'status', width: 100, render: (s) => <Tag color={s === 'active' ? 'green' : 'default'}>{capitalise(s)}</Tag> },
    { title: 'Last sign-in', dataIndex: 'last_login_at', render: (v) => (v ? new Date(v).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' }) : 'Never') },
    { title: '', key: 'edit', width: 80, render: (_, row) => <Button size="small" onClick={() => setEditing(row)}>Edit</Button> },
  ]

  const depColumns = [
    { title: 'ID', dataIndex: 'id', width: 140, render: (v) => <b>{v}</b> },
    { title: 'Name', dataIndex: 'name' },
    { title: 'Description', dataIndex: 'description' },
    { title: 'Collections', dataIndex: 'collections', render: (c = []) => c.map((x) => <Tag key={x}>{x}</Tag>) },
  ]

  return (
    <main className="page">
      <div className="page-head">
        <div>
          <h1 className="page-title">Administration</h1>
          <div className="page-sub">Roles define what a user may do; department grants define which collections they may access.</div>
        </div>
        <Button icon={<ReloadOutlined />} onClick={reload}>Refresh</Button>
      </div>
      {error && <Alert type="error" showIcon message={error} style={{ marginBottom: 16 }} />}
      <Tabs items={[
        {
          key: 'users', label: `Users (${users.length})`,
          children: (
            <>
              <div style={{ marginBottom: 12 }}><Button type="primary" icon={<PlusOutlined />} onClick={() => setEditing({})}>New user</Button></div>
              <Table rowKey="username" columns={userColumns} dataSource={users} loading={loading} pagination={false} size="middle" scroll={{ x: 900 }} />
            </>
          ),
        },
        {
          key: 'departments', label: `Departments (${departments.length})`,
          children: (
            <>
              <div style={{ marginBottom: 12 }}><Button type="primary" icon={<PlusOutlined />} onClick={() => setDepOpen(true)}>New department</Button></div>
              <Table rowKey="id" columns={depColumns} dataSource={departments} loading={loading} pagination={false} size="middle" />
            </>
          ),
        },
      ]} />

      <Modal title={isNew ? 'New user' : `Edit ${editing?.username || ''}`} open={!!editing} onCancel={() => setEditing(null)} footer={null} destroyOnClose>
        {editing && (
          <Form layout="vertical" onFinish={saveUser} initialValues={{
            username: editing.username, display_name: editing.display_name, role: editing.role || 'department_user',
            status: editing.status || 'active', departments: editing.departments || [],
          }}>
            {isNew && (
              <Form.Item label="Username" name="username" rules={[{ required: true, pattern: /^[a-z0-9][a-z0-9._-]{2,31}$/, message: '3–32 characters: a–z, 0–9, . _ -' }]}>
                <Input autoComplete="off" />
              </Form.Item>
            )}
            <Form.Item label="Display name" name="display_name"><Input /></Form.Item>
            <Form.Item label={isNew ? 'Password' : 'New password (leave empty to keep)'} name="password"
              rules={[{ required: isNew, min: 8, message: 'At least 8 characters' }]}>
              <Input.Password autoComplete="new-password" />
            </Form.Item>
            <Form.Item label="Role" name="role" rules={[{ required: true }]}>
              <Select options={roles.map((r) => ({ value: r.id, label: r.label }))} />
            </Form.Item>
            {!isNew && (
              <Form.Item label="Status" name="status">
                <Select options={[{ value: 'active', label: 'Active' }, { value: 'disabled', label: 'Disabled' }]} />
              </Form.Item>
            )}
            <Form.Item label="Department grants" name="departments">
              <Checkbox.Group options={departments.map((d) => ({ value: d.id, label: d.name }))} />
            </Form.Item>
            <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
              <Button onClick={() => setEditing(null)}>Cancel</Button>
              <Button type="primary" htmlType="submit">Save</Button>
            </Space>
          </Form>
        )}
      </Modal>

      <Modal title="New department" open={depOpen} onCancel={() => setDepOpen(false)} footer={null} destroyOnClose>
        <Form layout="vertical" onFinish={saveDepartment}>
          <Form.Item label="ID" name="id" rules={[{ required: true, pattern: /^[a-z][a-z0-9_-]{1,31}$/, message: 'Lowercase letters, digits, _ or -' }]}>
            <Input placeholder="weather" />
          </Form.Item>
          <Form.Item label="Name" name="name" rules={[{ required: true }]}><Input placeholder="Weather" /></Form.Item>
          <Form.Item label="Description" name="description"><Input.TextArea rows={2} /></Form.Item>
          <Button type="primary" htmlType="submit" block>Create</Button>
        </Form>
      </Modal>
    </main>
  )
}
