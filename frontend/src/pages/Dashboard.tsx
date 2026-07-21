import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, LineChart, Line, CartesianGrid,
} from 'recharts'
import { ShieldExclamationIcon, CheckCircleIcon, ChartBarIcon, ClockIcon } from '@heroicons/react/24/outline'
import StatCard from '../components/ui/StatCard'
import RiskBadge from '../components/ui/RiskBadge'
import { getStats, getHistory } from '../utils/api'
import type { StatsResponse, ScanSummary } from '../types'

const RISK_COLORS: Record<string, string> = {
  Safe: '#00ff88',
  'Low Risk': '#ffd700',
  'Medium Risk': '#ff8c00',
  'High Risk': '#ff4757',
  Critical: '#c0392b',
}

export default function Dashboard() {
  const [stats, setStats] = useState<StatsResponse | null>(null)
  const [history, setHistory] = useState<ScanSummary[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([getStats(), getHistory(0, 5)])
      .then(([s, h]) => { setStats(s); setHistory(h) })
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-cyber-accent border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  const pieData = stats
    ? Object.entries(stats.risk_distribution).map(([name, value]) => ({ name, value }))
    : []

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white">Security Dashboard</h2>
          <p className="text-cyber-text text-sm mt-1">Real-time phishing threat intelligence</p>
        </div>
        <Link to="/scan" className="cyber-btn-primary">
          + New Scan
        </Link>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}>
          <StatCard label="Total Scans" value={stats?.total_scans ?? 0} sub="All time" />
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
          <StatCard label="Phishing Detected" value={stats?.phishing_count ?? 0} color="text-cyber-accent" sub="Threats blocked" />
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }}>
          <StatCard label="Legitimate" value={stats?.legitimate_count ?? 0} color="text-cyber-green" sub="Clean emails" />
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
          <StatCard
            label="Avg Confidence"
            value={stats ? `${(stats.avg_confidence * 100).toFixed(1)}%` : '—'}
            color="text-yellow-400"
            sub="Model accuracy"
          />
        </motion.div>
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Risk distribution pie */}
        <div className="cyber-card">
          <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
            <ChartBarIcon className="w-5 h-5 text-cyber-accent" /> Risk Distribution
          </h3>
          {pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={50} outerRadius={80} dataKey="value" label={({ name }) => name}>
                  {pieData.map((entry) => (
                    <Cell key={entry.name} fill={RISK_COLORS[entry.name] ?? '#888'} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ background: '#0f0f2d', border: '1px solid #1a1a4e', borderRadius: 8 }} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-cyber-text text-sm text-center py-16">No data yet — run your first scan</p>
          )}
        </div>

        {/* Daily scans line chart */}
        <div className="cyber-card lg:col-span-2">
          <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
            <ClockIcon className="w-5 h-5 text-cyber-accent" /> Daily Scans
          </h3>
          {stats && stats.daily_scans.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={stats.daily_scans}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1a1a4e" />
                <XAxis dataKey="date" tick={{ fill: '#a8b2d8', fontSize: 11 }} />
                <YAxis tick={{ fill: '#a8b2d8', fontSize: 11 }} />
                <Tooltip contentStyle={{ background: '#0f0f2d', border: '1px solid #1a1a4e', borderRadius: 8 }} />
                <Line type="monotone" dataKey="count" stroke="#e94560" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-cyber-text text-sm text-center py-16">No scan history yet</p>
          )}
        </div>
      </div>

      {/* Top keywords + recent scans */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Top keywords */}
        <div className="cyber-card">
          <h3 className="text-white font-semibold mb-4">Top Phishing Keywords</h3>
          {stats && stats.top_keywords.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={stats.top_keywords} layout="vertical">
                <XAxis type="number" tick={{ fill: '#a8b2d8', fontSize: 11 }} />
                <YAxis dataKey="keyword" type="category" tick={{ fill: '#a8b2d8', fontSize: 11 }} width={80} />
                <Tooltip contentStyle={{ background: '#0f0f2d', border: '1px solid #1a1a4e', borderRadius: 8 }} />
                <Bar dataKey="count" fill="#e94560" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-cyber-text text-sm text-center py-16">No keyword data yet</p>
          )}
        </div>

        {/* Recent scans */}
        <div className="cyber-card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-white font-semibold">Recent Scans</h3>
            <Link to="/history" className="text-cyber-accent text-sm hover:underline">View all</Link>
          </div>
          {history.length === 0 ? (
            <p className="text-cyber-text text-sm text-center py-16">No scans yet</p>
          ) : (
            <div className="space-y-3">
              {history.map((s) => (
                <Link
                  key={s.scan_id}
                  to={`/result/${s.scan_id}`}
                  className="flex items-center justify-between p-3 rounded-lg bg-cyber-bg hover:bg-cyber-border transition-colors"
                >
                  <div className="min-w-0">
                    <p className="text-white text-sm font-medium truncate">{s.subject || '(no subject)'}</p>
                    <p className="text-cyber-text text-xs truncate">{s.sender}</p>
                  </div>
                  <div className="flex items-center gap-2 ml-3 shrink-0">
                    {s.prediction === 'phishing'
                      ? <ShieldExclamationIcon className="w-4 h-4 text-cyber-accent" />
                      : <CheckCircleIcon className="w-4 h-4 text-cyber-green" />}
                    <RiskBadge label={s.risk_level} />
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
