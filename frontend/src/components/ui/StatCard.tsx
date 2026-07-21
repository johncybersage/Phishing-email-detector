export default function StatCard({
  label,
  value,
  sub,
  color = 'text-white',
}: {
  label: string
  value: string | number
  sub?: string
  color?: string
}) {
  return (
    <div className="cyber-card">
      <p className="text-cyber-text text-sm mb-1">{label}</p>
      <p className={`text-3xl font-bold font-mono ${color}`}>{value}</p>
      {sub && <p className="text-cyber-text text-xs mt-1">{sub}</p>}
    </div>
  )
}
