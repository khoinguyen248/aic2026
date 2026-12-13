import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { ConfigProvider, App as AntdApp } from 'antd'
import App from './App.jsx'
import { aicTheme } from './theme'

// Honour the reduced-motion preference in antd's own transitions too.
const reduceMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
const themeConfig = { ...aicTheme, token: { ...aicTheme.token, motion: !reduceMotion } }

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ConfigProvider theme={themeConfig}>
      <AntdApp>
        <App />
      </AntdApp>
    </ConfigProvider>
  </StrictMode>,
)
