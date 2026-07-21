import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import { motion, AnimatePresence } from 'framer-motion'
import toast from 'react-hot-toast'
import { CloudArrowUpIcon, DocumentTextIcon, ShieldCheckIcon } from '@heroicons/react/24/outline'
import { scanEmail, uploadEmail } from '../utils/api'

type Tab = 'paste' | 'upload'

const SAMPLE_PHISHING = `From: "PayPal Security" <security@paypal-verify-account.com>
Reply-To: noreply@suspicious-domain.net
Subject: URGENT: Your account will be suspended in 24 hours

Dear Valued Customer,

We have detected unusual activity on your PayPal account. Your account will be SUSPENDED immediately unless you verify your identity.

Click here to verify your account now: http://bit.ly/paypal-verify-fake

Enter your password and credit card details to confirm your identity.

This is your FINAL NOTICE. Failure to act within 24 hours will result in permanent account termination and legal action.

PayPal Security Team`

export default function ScanPage() {
  const navigate = useNavigate()
  const [tab, setTab] = useState<Tab>('paste')
  const [text, setText] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)

  const onDrop = useCallback((accepted: File[]) => {
    if (accepted[0]) setFile(accepted[0])
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'text/plain': ['.txt', '.eml', '.msg'] },
    maxFiles: 1,
  })

  const handleScan = async () => {
    if (tab === 'paste' && !text.trim()) {
      toast.error('Please paste an email first')
      return
    }
    if (tab === 'upload' && !file) {
      toast.error('Please upload a file first')
      return
    }

    setLoading(true)
    try {
      const result = tab === 'paste'
        ? await scanEmail(text)
        : await uploadEmail(file!)
      toast.success('Scan complete!')
      navigate(`/result/${result.scan_id}`, { state: result })
    } catch (err: any) {
      toast.error(err?.response?.data?.detail ?? 'Scan failed. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Scan Email</h2>
        <p className="text-cyber-text text-sm mt-1">Paste raw email content or upload an .eml / .txt file</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 p-1 bg-cyber-card border border-cyber-border rounded-lg w-fit">
        {(['paste', 'upload'] as Tab[]).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-5 py-2 rounded-md text-sm font-medium transition-all ${
              tab === t ? 'bg-cyber-accent text-white' : 'text-cyber-text hover:text-white'
            }`}
          >
            {t === 'paste' ? '📋 Paste Email' : '📁 Upload File'}
          </button>
        ))}
      </div>

      <AnimatePresence mode="wait">
        {tab === 'paste' ? (
          <motion.div key="paste" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <div className="cyber-card space-y-3">
              <div className="flex items-center justify-between">
                <label className="text-white text-sm font-medium flex items-center gap-2">
                  <DocumentTextIcon className="w-4 h-4 text-cyber-accent" /> Raw Email Content
                </label>
                <button
                  onClick={() => setText(SAMPLE_PHISHING)}
                  className="text-xs text-cyber-accent hover:underline"
                >
                  Load sample phishing email
                </button>
              </div>
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Paste full email here including headers (From:, Subject:, etc.)..."
                rows={16}
                className="cyber-input font-mono text-sm resize-none"
              />
              <p className="text-cyber-text text-xs">{text.length} characters</p>
            </div>
          </motion.div>
        ) : (
          <motion.div key="upload" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <div className="cyber-card">
              <div
                {...getRootProps()}
                className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-colors ${
                  isDragActive ? 'border-cyber-accent bg-cyber-accent/5' : 'border-cyber-border hover:border-cyber-accent/50'
                }`}
              >
                <input {...getInputProps()} />
                <CloudArrowUpIcon className="w-12 h-12 text-cyber-text mx-auto mb-3" />
                {file ? (
                  <div>
                    <p className="text-white font-medium">{file.name}</p>
                    <p className="text-cyber-text text-sm mt-1">{(file.size / 1024).toFixed(1)} KB</p>
                    <button
                      onClick={(e) => { e.stopPropagation(); setFile(null) }}
                      className="text-cyber-accent text-sm mt-2 hover:underline"
                    >
                      Remove
                    </button>
                  </div>
                ) : (
                  <div>
                    <p className="text-white font-medium">Drop your email file here</p>
                    <p className="text-cyber-text text-sm mt-1">Supports .eml, .txt, .msg — max 10 MB</p>
                  </div>
                )}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Scan button */}
      <button
        onClick={handleScan}
        disabled={loading}
        className="cyber-btn-primary w-full flex items-center justify-center gap-3 py-4 text-base disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {loading ? (
          <>
            <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            Analyzing email…
          </>
        ) : (
          <>
            <ShieldCheckIcon className="w-5 h-5" />
            Scan for Threats
          </>
        )}
      </button>
    </div>
  )
}
