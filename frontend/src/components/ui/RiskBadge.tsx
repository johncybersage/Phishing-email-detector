import clsx from 'clsx'

const LEVEL_STYLES: Record<string, string> = {
  Safe: 'bg-green-500/10 text-green-400 border-green-500/20',
  'Low Risk': 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20',
  'Medium Risk': 'bg-orange-500/10 text-orange-400 border-orange-500/20',
  'High Risk': 'bg-red-500/10 text-red-400 border-red-500/20',
  Critical: 'bg-red-900/30 text-red-300 border-red-500/40',
  phishing: 'bg-red-500/10 text-red-400 border-red-500/20',
  legitimate: 'bg-green-500/10 text-green-400 border-green-500/20',
}

export default function RiskBadge({ label }: { label: string }) {
  return (
    <span className={clsx('risk-badge border', LEVEL_STYLES[label] ?? 'bg-gray-500/10 text-gray-400 border-gray-500/20')}>
      {label}
    </span>
  )
}
