import { useState } from 'react'
import { Alert, Button, Form, Input } from 'antd'
import { LockOutlined, UserOutlined } from '@ant-design/icons'
import { errorMessage, login } from './api'
import { BrandMark } from './Shell'

export default function Login({ onSignedIn, notice }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const submit = async ({ username, password }) => {
    setLoading(true)
    setError('')
    try {
      const { data } = await login({ username, password })
      onSignedIn(data.user)
    } catch (err) {
      setError(errorMessage(err, 'Sign-in failed'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="login-page">
      <div className="login-card">
        <div className="login-brand">
          <BrandMark size={40} />
          <div>
            <h1 className="login-title" style={{ margin: 0 }}>Video Archive</h1>
            <div className="login-subtitle">Multimodal search for organizational video collections</div>
          </div>
        </div>
        {notice && <Alert type="warning" showIcon message={notice} style={{ marginBottom: 16 }} />}
        {error && <Alert type="error" showIcon message={error} style={{ marginBottom: 16 }} />}
        <Form layout="vertical" onFinish={submit} requiredMark={false} disabled={loading} size="large">
          <Form.Item label="Username" name="username" rules={[{ required: true, message: 'Enter your username' }]}>
            <Input prefix={<UserOutlined />} autoComplete="username" autoFocus />
          </Form.Item>
          <Form.Item label="Password" name="password" rules={[{ required: true, message: 'Enter your password' }]}>
            <Input.Password prefix={<LockOutlined />} autoComplete="current-password" />
          </Form.Item>
          <Button type="primary" htmlType="submit" block loading={loading}>Sign in</Button>
        </Form>
        <div className="login-footnote">Access is limited to the departments granted to your account.</div>
      </div>
    </main>
  )
}
