import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import App from './App'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
      <Toaster
        position="top-right"
        toastOptions={{
          style: { background: '#0f0f2d', color: '#fff', border: '1px solid #1a1a4e' },
          success: { iconTheme: { primary: '#00ff88', secondary: '#0f0f2d' } },
          error: { iconTheme: { primary: '#e94560', secondary: '#0f0f2d' } },
        }}
      />
    </BrowserRouter>
  </React.StrictMode>
)
