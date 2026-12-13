import { useCallback, useEffect, useState } from 'react'
import { Alert, App as AntdApp, Button, Form, Input, Modal, Select, Space, Table, Tag, Tooltip } from 'antd'
import { ReloadOutlined, UploadOutlined } from '@ant-design/icons'
import { adminCollections, errorMessage, importCollection, listDepartments, publishCollection, withdrawCollection } from './api'
import { MODE_LABEL, capitalise } from './format'

const STATE_COLOR = { published: 'green', ready: 'blue', validating: 'gold', preparing: 'gold', failed: 'red' }

export default function CollectionsPage({ user }) {
  const { message, modal } = AntdApp.useApp()
  const [rows, setRows] = useState([])
  const [departments, setDepartments] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [importOpen, setImportOpen] = useState(false)
  const [importing, setImporting] = useState(false)
  const [report, setReport] = useState(null)
  const [publishing, setPublishing] = useState(null) // collection row being published

  const reload = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const [cols, deps] = await Promise.all([adminCollections(), listDepartments()])
      setRows(cols.data.collections || [])
      setDepartments(deps.data.departments || [])
    } catch (err) {
      setError(errorMessage(err, 'Could not load collections'))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { reload() }, [reload])

  const grantedDepartments = departments.filter((d) => user.departments.includes(d.id))
  const depName = (id) => departments.find((d) => d.id === id)?.name || id || '—'
  // The backend refuses changes to a collection owned by a department the user holds no grant for.
  const ownsRow = (row) => !row.department_id || user.departments.includes(row.department_id)

  const runImport = async (values) => {
    setImporting(true)
    try {
      const { data } = await importCollection(values)
      setReport(data.report)
      message.success(`Collection ${data.report.collection_id} validated`)
      setImportOpen(false)
      reload()
    } catch (err) {
      const rep = err?.response?.data?.report
      if (rep) { setReport(rep); setImportOpen(false); reload() }
      else message.error(errorMessage(err, 'Import failed'))
    } finally {
      setImporting(false)
    }
  }

  const runPublish = async ({ department_id }) => {
    try {
      await publishCollection(publishing.id, department_id)
      message.success(`${publishing.id} published to ${depName(department_id)}`)
      setPublishing(null)
      reload()
    } catch (err) {
      message.error(errorMessage(err, 'Publication failed'))
    }
  }

  const runWithdraw = (row) => {
    modal.confirm({
      title: `Withdraw ${row.id}?`,
      content: 'Users will no longer find this collection. Its data is kept and it can be published again.',
      okText: 'Withdraw',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await withdrawCollection(row.id)
          message.success(`${row.id} withdrawn`)
          reload()
        } catch (err) {
          message.error(errorMessage(err, 'Withdrawal failed'))
        }
      },
    })
  }

  const outside = 'This collection belongs to a department you hold no grant for'
  const columns = [
    { title: 'Collection', dataIndex: 'id', width: 110, render: (v) => <b>{v}</b> },
    { title: 'Department', dataIndex: 'department_id', render: depName },
    { title: 'State', dataIndex: 'state', width: 120, render: (s) => <Tag color={STATE_COLOR[s] || 'default'}>{capitalise(s)}</Tag> },
    { title: 'Videos', dataIndex: 'videos', width: 90, align: 'right' },
    { title: 'Search modes', dataIndex: 'modes', render: (m = []) => m.map((x) => <Tag key={x}>{MODE_LABEL[x] || x}</Tag>) },
    { title: 'Models', dataIndex: 'models', width: 150, render: (m = []) => <span style={{ whiteSpace: 'nowrap' }}>{m.join(', ')}</span> },
    { title: 'Version', dataIndex: 'version', width: 80, align: 'right' },
    {
      title: 'Actions', key: 'actions', width: 210,
      render: (_, row) => {
        const allowed = ownsRow(row)
        const wrap = (node) => (allowed ? node : <Tooltip title={outside}>{node}</Tooltip>)
        return (
          <Space>
            {(row.state === 'ready' || row.state === 'published') && wrap(
              <Button size="small" type={row.state === 'ready' ? 'primary' : 'default'} disabled={!allowed} onClick={() => setPublishing(row)}>
                {row.state === 'published' ? 'Reassign' : 'Publish'}
              </Button>,
            )}
            {row.state === 'published' && wrap(
              <Button size="small" danger disabled={!allowed} onClick={() => runWithdraw(row)}>Withdraw</Button>,
            )}
            {row.state === 'failed' && (
              <Button size="small" onClick={() => setReport({ collection_id: row.id, state: 'failed', errors: row.errors })}>View errors</Button>
            )}
          </Space>
        )
      },
    },
  ]

  return (
    <main className="page">
      <div className="page-head">
        <div>
          <h1 className="page-title">Collections</h1>
          <div className="page-sub">Import prepared collection packages, validate them, and publish them to a department.</div>
        </div>
        <Space>
          <Button icon={<ReloadOutlined />} onClick={reload}>Refresh</Button>
          <Button type="primary" icon={<UploadOutlined />} onClick={() => setImportOpen(true)}>Import collection</Button>
        </Space>
      </div>
      {error && <Alert type="error" showIcon message={error} style={{ marginBottom: 16 }} />}
      <Table rowKey="id" columns={columns} dataSource={rows} loading={loading} pagination={false} size="middle" scroll={{ x: 900 }} />

      <Modal title="Import collection package" open={importOpen} onCancel={() => setImportOpen(false)} footer={null} destroyOnClose>
        <Form layout="vertical" onFinish={runImport} disabled={importing}>
          <Form.Item label="Collection ID" name="collection_id" rules={[{ required: true, pattern: /^[A-Za-z]+\d+$/, message: 'For example L29' }]}>
            <Input placeholder="L29" />
          </Form.Item>
          <Form.Item label="Package folder" name="package" rules={[{ required: true, message: 'Folder name inside the package directory' }]}
            extra="A folder under the server's package directory containing ocr/ (keyframe records), and optionally asr/ and keyframes/.">
            <Input placeholder="L29_v2" />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={importing} block>Import and validate</Button>
        </Form>
      </Modal>

      <Modal title={`Publish ${publishing?.id || ''}`} open={!!publishing} onCancel={() => setPublishing(null)} footer={null} destroyOnClose>
        <Form layout="vertical" onFinish={runPublish} initialValues={{ department_id: publishing?.department_id }}>
          <Form.Item label="Department" name="department_id" rules={[{ required: true, message: 'Choose a department' }]}
            extra="Only departments granted to you are listed.">
            <Select options={grantedDepartments.map((d) => ({ value: d.id, label: d.name }))} />
          </Form.Item>
          <Button type="primary" htmlType="submit" block>Publish</Button>
        </Form>
      </Modal>

      <Modal title={`Validation report — ${report?.collection_id || ''}`} open={!!report} onCancel={() => setReport(null)} footer={null} width={640}>
        {report && (
          <>
            <Space wrap style={{ marginBottom: 12 }}>
              <Tag color={STATE_COLOR[report.state] || 'default'}>{capitalise(report.state)}</Tag>
              {report.videos != null && <Tag>{report.videos} videos</Tag>}
              {report.keyframes != null && <Tag>{report.keyframes} keyframes</Tag>}
              {report.asr_segments != null && <Tag>{report.asr_segments} speech segments</Tag>}
            </Space>
            {(report.errors || []).length === 0
              ? <Alert type="success" showIcon message="All validation rules passed." />
              : (
                <Alert type="error" showIcon message={`${report.errors.length} problem(s) found — nothing was changed`}
                  description={<ul style={{ margin: 0, paddingLeft: 18 }}>{report.errors.map((e, i) => <li key={i}>{e}</li>)}</ul>} />
              )}
          </>
        )}
      </Modal>
    </main>
  )
}
