"""
PDF report generator using ReportLab.
"""
from __future__ import annotations
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from schemas import ScanResult

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "../../reports")


def _risk_color(level: str) -> colors.Color:
    return {
        "Safe": colors.green,
        "Low Risk": colors.lightgreen,
        "Medium Risk": colors.orange,
        "High Risk": colors.red,
        "Critical": colors.darkred,
    }.get(level, colors.grey)


def generate_pdf_report(result: ScanResult) -> str:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"report_{result.scan_id}.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", parent=styles["Title"],
                                 fontSize=18, textColor=colors.HexColor("#1a1a2e"))
    h2 = ParagraphStyle("h2", parent=styles["Heading2"],
                        fontSize=13, textColor=colors.HexColor("#16213e"))
    normal = styles["Normal"]

    story = []

    # ── Title ─────────────────────────────────────────────────────────────────
    story.append(Paragraph("🛡 Phishing Email Detection Report", title_style))
    story.append(Spacer(1, 0.3*cm))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#e94560")))
    story.append(Spacer(1, 0.5*cm))

    # ── Summary table ─────────────────────────────────────────────────────────
    risk_col = _risk_color(result.risk_level)
    summary_data = [
        ["Field", "Value"],
        ["Scan ID", result.scan_id],
        ["Timestamp", result.created_at.strftime("%Y-%m-%d %H:%M:%S UTC")],
        ["Subject", result.subject or "(none)"],
        ["Sender", result.sender or "(unknown)"],
        ["Prediction", result.prediction.upper()],
        ["Confidence", f"{result.confidence*100:.1f}%"],
        ["Risk Score", f"{result.risk_score}/100"],
        ["Risk Level", result.risk_level],
    ]
    t = Table(summary_data, colWidths=[5*cm, 12*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16213e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("TEXTCOLOR", (1, 6), (1, 6), risk_col),
        ("FONTNAME", (1, 6), (1, 6), "Helvetica-Bold"),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.5*cm))

    # ── Threats ───────────────────────────────────────────────────────────────
    story.append(Paragraph("Detected Threats", h2))
    if result.threats:
        for threat in result.threats:
            story.append(Paragraph(f"• {threat}", normal))
    else:
        story.append(Paragraph("No threats detected.", normal))
    story.append(Spacer(1, 0.4*cm))

    # ── Header Analysis ───────────────────────────────────────────────────────
    story.append(Paragraph("Header Analysis", h2))
    ha = result.header_analysis
    header_data = [
        ["Check", "Result"],
        ["SPF", ha.spf],
        ["DKIM", ha.dkim],
        ["DMARC", ha.dmarc],
        ["Spoofing Detected", str(ha.spoofing_detected)],
        ["Display Name Mismatch", str(ha.display_name_mismatch)],
        ["Reply-To Mismatch", str(ha.reply_to_mismatch)],
    ]
    ht = Table(header_data, colWidths=[7*cm, 10*cm])
    ht.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16213e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
    ]))
    story.append(ht)
    story.append(Spacer(1, 0.4*cm))

    # ── URLs ──────────────────────────────────────────────────────────────────
    if result.urls:
        story.append(Paragraph("URL Analysis", h2))
        url_data = [["URL", "HTTPS", "Typosquatting", "Blacklisted", "Risk"]]
        for u in result.urls[:15]:
            url_data.append([
                u.url[:50] + ("…" if len(u.url) > 50 else ""),
                "✓" if u.is_https else "✗",
                "Yes" if u.is_typosquatting else "No",
                "Yes" if u.blacklisted else "No",
                u.risk.upper(),
            ])
        ut = Table(url_data, colWidths=[8*cm, 2*cm, 3*cm, 2.5*cm, 2.5*cm])
        ut.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16213e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
        ]))
        story.append(ut)
        story.append(Spacer(1, 0.4*cm))

    # ── Recommendations ───────────────────────────────────────────────────────
    story.append(Paragraph("Recommendations", h2))
    for rec in result.recommendations:
        story.append(Paragraph(f"✔ {rec}", normal))

    story.append(Spacer(1, 0.5*cm))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.lightgrey))
    story.append(Paragraph(
        "Generated by AI-Powered Phishing Email Detection System",
        ParagraphStyle("footer", parent=normal, fontSize=8, textColor=colors.grey)
    ))

    doc.build(story)
    return filepath
