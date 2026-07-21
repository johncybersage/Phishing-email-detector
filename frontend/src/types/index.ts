// Shared TypeScript types mirroring backend schemas

export interface HeaderAnalysis {
  sender: string
  display_name: string
  reply_to: string
  return_path: string
  spf: string
  dkim: string
  dmarc: string
  spoofing_detected: boolean
  display_name_mismatch: boolean
  reply_to_mismatch: boolean
  issues: string[]
}

export interface URLResult {
  url: string
  is_https: boolean
  domain: string
  is_ip_address: boolean
  is_shortener: boolean
  is_typosquatting: boolean
  entropy: number
  virustotal_malicious: number | null
  phishtank_hit: boolean
  openphish_hit: boolean
  blacklisted: boolean
  risk: 'safe' | 'suspicious' | 'malicious'
}

export interface AttachmentResult {
  filename: string
  extension: string
  is_executable: boolean
  is_zip: boolean
  is_macro_enabled: boolean
  risk: string
}

export interface ContentAnalysis {
  urgent_language: boolean
  credential_request: boolean
  threatening_language: boolean
  fake_login_request: boolean
  grammar_score: number
  suspicious_keywords: string[]
  has_html_form: boolean
  has_javascript: boolean
  has_tracking_pixel: boolean
  has_hidden_urls: boolean
  unicode_attack: boolean
  homograph_attack: boolean
}

export interface MLResult {
  model_used: string
  prediction: string
  confidence: number
  top_features: { word: string; weight: number }[]
}

export interface ScanResult {
  scan_id: string
  subject: string
  sender: string
  prediction: 'phishing' | 'legitimate'
  confidence: number
  risk_score: number
  risk_level: 'Safe' | 'Low Risk' | 'Medium Risk' | 'High Risk' | 'Critical'
  header_analysis: HeaderAnalysis
  content_analysis: ContentAnalysis
  urls: URLResult[]
  attachments: AttachmentResult[]
  ml_result: MLResult
  threats: string[]
  recommendations: string[]
  highlighted_text: string
  created_at: string
}

export interface ScanSummary {
  scan_id: string
  subject: string
  sender: string
  prediction: string
  risk_level: string
  confidence: number
  risk_score: number
  threats_found: number
  created_at: string
}

export interface StatsResponse {
  total_scans: number
  phishing_count: number
  legitimate_count: number
  avg_confidence: number
  risk_distribution: Record<string, number>
  top_keywords: { keyword: string; count: number }[]
  top_domains: { domain: string; count: number }[]
  daily_scans: { date: string; count: number }[]
}
