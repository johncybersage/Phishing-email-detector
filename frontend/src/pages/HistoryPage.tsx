import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ShieldExclamationIcon, CheckCircleIcon, ArrowRightIcon } from '@heroicons/react/24/outline'
import RiskBadge from '../components/ui/RiskBadge'
import { getHistory } from '../utils/api'
import type { ScanSummary } from '../types'

export default function HistoryPage() {
  const [items, setItems] = useState<ScanSummary[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(0)
  const limit = 20

  useEffect(() => {
    setLoading(true)
    getHistory(page * limit, limit)
      .then(setItems)
      .finally(() => setLoading(false))
  }, [page])

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Scan History</h2>
        <p className="text-cyber-text text-sm mt-1">All previous email scans</p>
      </div>

      {loading ? (
        <div className="flex justify-center py-20">
          <div className="w-8 h-8 border-2 border-cyber-accent border-t-transparent rounded-full animate-spin" />
        </div>
      ) : items.length === 0 ? (
        <div className="cyber-card text-center py-20">
          <ShieldExclamationIcon className="w-12 h-12 text-cyber-text mx-auto mb-3" />
          <p className="text-white font-medium">No scans yet</p>
          <p className="text-cyber-text text-sm mt-1">
            <Link to="/scan" className="text-cyber-accent hover:underline">Run your first scan</Link>
          </p>
        </div>
      ) : (
        <div className="cyber-card overflow-hidden p-0">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-cyber-border">
                {['Subject', 'Sender', 'Prediction', 'Risk Level', 'Confidence', 'Threats', 'Date', ''].map((h) => (
                  <th key={h} className="text-left text-cyber-text font-medium px-4 py-3 first:pl-6 last:pr-6">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {items.map((s, i) => (
                <motion.tr
                  key={s.scan_id}
                  initial={{ opacity: 0, x: -8 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.03 }}
                  className="border-b border-cyber-border/50 hover:bg-cyber-border/30 transition-colors"
                >
                  <td className="px-4 py-3 pl-6 text-white max-w-[180px] truncate">{s.subject || '(no subject)'}</td>
                  <td className="px-4 py-3 text-cyber-text max-w-[160px] truncate">{s.sender}</td>
                  <td className="px-4 py-3">
                    <span className="flex items-center gap-1.5">
                      {s.prediction === 'phishing'
                        ? <ShieldExclamationIcon className="w-4 h-4 text-cyber-accent" />
                        : <CheckCircleIcon className="w-4 h-4 text-cyber-green" />}
                      <span className={s.prediction === 'phishing' ? 'text-cyber-accent' : 'text-cyber-green'}>
                        {s.prediction}
                      </span>
                    </span>
                  </td>
                  <td className="px-4 py-3"><RiskBadge label={s.risk_level} /></td>
                  <td className="px-4 py-3 font-mono text-white">{(s.confidence * 100).toFixed(1)}%</td>
                  <td className="px-4 py-3 text-cyber-text">{s.threats_found}</td>
                  <td className="px-4 py-3 text-cyber-text whitespace-nowrap">
                    {new Date(s.created_at).toLocaleDateString()}
                  </td>
                  <td className="px-4 py-3 pr-6">
                    <Link to={`/result/${s.scan_id}`} className="text-cyber-accent hover:text-white transition-colors">
                      <ArrowRightIcon className="w-4 h-4" />
                    </Link>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>

          {/* Pagination */}
          <div className="flex items-center justify-between px-6 py-3 border-t border-cyber-border">
            <button
              onClick={() => setPage((p) => Math.max(0, p - 1))}
              disabled={page === 0}
              className="cyber-btn-secondary text-sm py-1.5 px-4 disabled:opacity-40"
            >
              Previous
            </button>
            <span className="text-cyber-text text-sm">Page {page + 1}</span>
            <button
              onClick={() => setPage((p) => p + 1)}
              disabled={items.length < limit}
              className="cyber-btn-secondary text-sm py-1.5 px-4 disabled:opacity-40"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
