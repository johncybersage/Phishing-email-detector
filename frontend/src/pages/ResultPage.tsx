import { useEffect, useState } from 'react'
import { useParams, useLocation, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  ShieldExclamationIcon, CheckCircleIcon, ExclamationTriangleIcon,
  ArrowDownTrayIcon, ArrowLeftIcon, LinkIcon, PaperClipIcon,
} from '@heroicons/react/24/outline'
import { RadialBarChart, RadialBar, ResponsiveContainer, Tooltip } from 'recharts'
import RiskBadge from '../components/ui/RiskBadge'
import { downloadReport } from '../utils/api'
import type { ScanResult } from '../types'

// Fetch result from history if not passed via router state
async function fetchResult(scanId: string): Promise<ScanResult | null> {
  try {
    const res = await fetch(`/api/history?limit=100`)
    const list = await res.json()
    const row = list.find((r: any) => r.scan_id === scanId)
    if (!row) return null
    // history endpoint returns summary only — re-fetch full result via a workaround
    // (in production you'd add GET /scan/:id — for now use stored state)
    return null
  } catch {
    return null
  }
}

const RISK_COLOR: Record<string, string> = {
  Safe: '#00ff88',
  'Low Risk': '#ffd700',
  'Medium Risk': '#ff8c00',
  'High Risk': '#ff4757',
  Critical: '#c0392b',
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="cyber-card space-y-4">
      <h3 className="text-white font-semibold text-base border-b border-cyber-border pb-3">{title}</h3>
      {children}
    </div>
  )
}

function Check({ label, value, danger }: { label: string; value: string | boolean; danger?: boolean }) {
  const isTrue = value === true || value === 'true'
  const isFail = danger ? isTrue : false
  return (
    <div className="flex items-center justify-between py-1.5 border-b border-cyber-border/30 last:border-0">
      <span className="text-cyber-text text-sm">{label}</span>
      <span className={`text-sm font-medium font-mono ${isFail ? 'text-cyber-accent' : typeof value === 'boolean' ? (value ? 'text-cyber-accent' : 'text-cyber-green') : 'text-white'}`}>
        {typeof value === 'boolean' ? (value ? '✗ Yes' : '✓ No') : value}
      </span>
    </div>
  )
}

export default function ResultPage() {
  const { scanId } = useParams<{ scanId: string }>()
  const location = useLocation()
  const [result, setResult] = useState<ScanResult | null>(location.state as ScanResult ?? null)
  const [loading, setLoading] = useState(!result)

  useEffect(() => {
    if (!result && scanId) {
      fetchResult(scanId).then((r) => {
        setResult(r)
        setLoading(false)
      })
    }
  }, [scanId, result])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-cyber-accent border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  if (!result) {
    return (
      <div className="cyber-card text-center py-20">
        <p className="text-white font-medium">Result not found</p>
        <Link to="/history" className="text-cyber-accent hover:underline text-sm mt-2 block">Back to history</Link>
      </div>
    )
  }

  const isPhishing = result.prediction === 'phishing'
  const riskColor = RISK_COLOR[result.risk_level] ?? '#888'
  const gaugeData = [{ name: 'Risk', value: result.risk_score, fill: riskColor }]

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Back */}
      <Link to="/history" className="flex items-center gap-2 text-cyber-text hover:text-white text-sm transition-colors w-fit">
        <ArrowLeftIcon className="w-4 h-4" /> Back to History
      </Link>

      {/* Hero verdict */}
      <motion.div
        initial={{ opacity: 0, scale: 0.97 }}
        animate={{ opacity: 1, scale: 1 }}
        className={`cyber-card border-2 ${isPhishing ? 'border-cyber-accent/40' : 'border-cyber-green/30'}`}
      >
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="flex items-center gap-4">
            {isPhishing
              ? <ShieldExclamationIcon className="w-14 h-14 text-cyber-accent shrink-0" />
              : <CheckCircleIcon className="w-14 h-14 text-cyber-green shrink-0" />}
            <div>
              <p className="text-cyber-text text-sm">Verdict</p>
              <h2 className={`text-3xl font-bold ${isPhishing ? 'text-cyber-accent' : 'text-cyber-green'}`}>
                {isPhishing ? '⚠ PHISHING DETECTED' : '✓ LEGITIMATE EMAIL'}
              </h2>
              <p className="text-cyber-text text-sm mt-1">
                {result.subject || '(no subject)'} · {result.sender}
              </p>
            </div>
          </div>

          {/* Risk gauge */}
          <div className="flex items-center gap-6 shrink-0">
            <div className="text-center">
              <ResponsiveContainer width={120} height={120}>
                <RadialBarChart cx="50%" cy="50%" innerRadius="60%" outerRadius="90%" data={gaugeData} startAngle={90} endAngle={-270}>
                  <RadialBar dataKey="value" cornerRadius={6} background={{ fill: '#1a1a4e' }} />
                  <Tooltip formatter={(v: number) => [`${v}/100`, 'Risk Score']} contentStyle={{ background: '#0f0f2d', border: '1px solid #1a1a4e', borderRadius: 8 }} />
                </RadialBarChart>
              </ResponsiveContainer>
              <p className="text-white font-bold text-xl -mt-2">{result.risk_score}/100</p>
              <RiskBadge label={result.risk_level} />
            </div>
            <div className="text-center">
              <p className="text-cyber-text text-xs mb-1">Confidence</p>
              <p className="text-white font-bold text-2xl font-mono">{(result.confidence * 100).toFixed(1)}%</p>
              <p className="text-cyber-text text-xs mt-1">{result.ml_result.model_used}</p>
            </div>
          </div>
        </div>

        {/* Download report */}
        <div className="mt-4 pt-4 border-t border-cyber-border flex justify-end">
          <button
            onClick={() => downloadReport(result.scan_id)}
            className="cyber-btn-secondary flex items-center gap-2 text-sm py-2"
          >
            <ArrowDownTrayIcon className="w-4 h-4" /> Download PDF Report
          </button>
        </div>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Threats */}
        <Section title={`🚨 Detected Threats (${result.threats.length})`}>
          {result.threats.length === 0 ? (
            <p className="text-cyber-green text-sm">No threats detected</p>
          ) : (
            <ul className="space-y-2">
              {result.threats.map((t, i) => (
                <li key={i} className="flex items-start gap-2 text-sm">
                  <ExclamationTriangleIcon className="w-4 h-4 text-cyber-accent shrink-0 mt-0.5" />
                  <span className="text-cyber-text">{t}</span>
                </li>
              ))}
            </ul>
          )}
        </Section>

        {/* Header analysis */}
        <Section title="📧 Header Analysis">
          <Check label="SPF" value={result.header_analysis.spf} />
          <Check label="DKIM" value={result.header_analysis.dkim} />
          <Check label="DMARC" value={result.header_analysis.dmarc} />
          <Check label="Spoofing Detected" value={result.header_analysis.spoofing_detected} danger />
          <Check label="Display Name Mismatch" value={result.header_analysis.display_name_mismatch} danger />
          <Check label="Reply-To Mismatch" value={result.header_analysis.reply_to_mismatch} danger />
        </Section>

        {/* Content analysis */}
        <Section title="🔍 Content Analysis">
          <Check label="Urgent Language" value={result.content_analysis.urgent_language} danger />
          <Check label="Credential Request" value={result.content_analysis.credential_request} danger />
          <Check label="Threatening Language" value={result.content_analysis.threatening_language} danger />
          <Check label="Fake Login Request" value={result.content_analysis.fake_login_request} danger />
          <Check label="Embedded HTML Form" value={result.content_analysis.has_html_form} danger />
          <Check label="JavaScript in Body" value={result.content_analysis.has_javascript} danger />
          <Check label="Tracking Pixel" value={result.content_analysis.has_tracking_pixel} danger />
          <Check label="Unicode/Homograph Attack" value={result.content_analysis.unicode_attack || result.content_analysis.homograph_attack} danger />
          <Check label="Grammar Score" value={`${(result.content_analysis.grammar_score * 100).toFixed(0)}%`} />
          {result.content_analysis.suspicious_keywords.length > 0 && (
            <div className="pt-2">
              <p className="text-cyber-text text-xs mb-2">Suspicious keywords:</p>
              <div className="flex flex-wrap gap-1">
                {result.content_analysis.suspicious_keywords.map((kw) => (
                  <span key={kw} className="px-2 py-0.5 bg-cyber-accent/10 text-cyber-accent text-xs rounded border border-cyber-accent/20">{kw}</span>
                ))}
              </div>
            </div>
          )}
        </Section>

        {/* ML features */}
        <Section title="🤖 AI Explanation">
          <p className="text-cyber-text text-xs mb-3">Top contributing features to this prediction:</p>
          <div className="space-y-2">
            {result.ml_result.top_features.slice(0, 8).map((f) => (
              <div key={f.word} className="flex items-center gap-3">
                <span className="text-cyber-text text-xs w-28 truncate font-mono">{f.word}</span>
                <div className="flex-1 bg-cyber-border rounded-full h-1.5">
                  <div
                    className="h-1.5 rounded-full bg-cyber-accent"
                    style={{ width: `${Math.min(Math.abs(f.weight) * 500, 100)}%` }}
                  />
                </div>
                <span className="text-cyber-text text-xs font-mono w-14 text-right">{f.weight.toFixed(4)}</span>
              </div>
            ))}
          </div>
        </Section>
      </div>

      {/* URLs */}
      {result.urls.length > 0 && (
        <Section title={`🔗 URL Analysis (${result.urls.length} found)`}>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-cyber-border">
                  {['URL', 'HTTPS', 'Shortener', 'Typosquatting', 'Blacklisted', 'Entropy', 'Risk'].map((h) => (
                    <th key={h} className="text-left text-cyber-text font-medium py-2 pr-4">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {result.urls.map((u, i) => (
                  <tr key={i} className="border-b border-cyber-border/30">
                    <td className="py-2 pr-4 max-w-[200px]">
                      <a href={u.url} target="_blank" rel="noopener noreferrer" className="text-cyber-accent hover:underline flex items-center gap-1 truncate">
                        <LinkIcon className="w-3 h-3 shrink-0" />
                        <span className="truncate">{u.domain}</span>
                      </a>
                    </td>
                    <td className="py-2 pr-4">{u.is_https ? <span className="text-cyber-green">✓</span> : <span className="text-cyber-accent">✗</span>}</td>
                    <td className="py-2 pr-4">{u.is_shortener ? <span className="text-yellow-400">Yes</span> : <span className="text-cyber-text">No</span>}</td>
                    <td className="py-2 pr-4">{u.is_typosquatting ? <span className="text-cyber-accent">Yes</span> : <span className="text-cyber-text">No</span>}</td>
                    <td className="py-2 pr-4">{u.blacklisted ? <span className="text-cyber-accent">Yes</span> : <span className="text-cyber-text">No</span>}</td>
                    <td className="py-2 pr-4 font-mono text-cyber-text">{u.entropy}</td>
                    <td className="py-2">
                      <RiskBadge label={u.risk === 'safe' ? 'Safe' : u.risk === 'suspicious' ? 'Low Risk' : 'High Risk'} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      {/* Attachments */}
      {result.attachments.length > 0 && (
        <Section title={`📎 Attachments (${result.attachments.length})`}>
          <div className="space-y-2">
            {result.attachments.map((a, i) => (
              <div key={i} className="flex items-center justify-between p-3 bg-cyber-bg rounded-lg">
                <div className="flex items-center gap-2">
                  <PaperClipIcon className="w-4 h-4 text-cyber-text" />
                  <span className="text-white text-sm">{a.filename}</span>
                  <span className="text-cyber-text text-xs font-mono">{a.extension}</span>
                </div>
                <div className="flex items-center gap-2">
                  {a.is_executable && <span className="text-xs text-red-400 bg-red-400/10 px-2 py-0.5 rounded">Executable</span>}
                  {a.is_macro_enabled && <span className="text-xs text-orange-400 bg-orange-400/10 px-2 py-0.5 rounded">Macro</span>}
                  {a.is_zip && <span className="text-xs text-yellow-400 bg-yellow-400/10 px-2 py-0.5 rounded">Archive</span>}
                  <RiskBadge label={a.risk === 'critical' ? 'Critical' : a.risk === 'high' ? 'High Risk' : a.risk === 'medium' ? 'Medium Risk' : 'Safe'} />
                </div>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* Highlighted email body */}
      {result.highlighted_text && (
        <Section title="📄 Email Body (Highlighted)">
          <div
            className="text-cyber-text text-sm font-mono whitespace-pre-wrap bg-cyber-bg rounded-lg p-4 max-h-64 overflow-y-auto leading-relaxed"
            dangerouslySetInnerHTML={{ __html: result.highlighted_text }}
          />
        </Section>
      )}

      {/* Recommendations */}
      <Section title="✅ Recommendations">
        <ul className="space-y-2">
          {result.recommendations.map((r, i) => (
            <li key={i} className="flex items-start gap-2 text-sm text-cyber-text">
              <span className="text-cyber-green mt-0.5">→</span> {r}
            </li>
          ))}
        </ul>
      </Section>
    </div>
  )
}
