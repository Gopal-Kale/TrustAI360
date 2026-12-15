from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def generate_compliance_pdf(report_data: dict) -> bytes:
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()
    story = []

    title_style = styles["Title"]
    heading_style = styles["Heading2"]
    normal_style = styles["BodyText"]

    story.append(Paragraph("TrustAI 360", title_style))
    story.append(Paragraph("AI Compliance Report", heading_style))
    story.append(Spacer(1, 0.25 * inch))

    story.append(Paragraph(
        f"Generated At: {report_data.get('generated_at', 'N/A')}",
        normal_style
    ))
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("Evaluation Summary", heading_style))

    summary = [
        ["Metric", "Value"],
        ["Total Evaluations", str(report_data.get("total_evaluations", 0))],
        ["Compliant", str(report_data.get("compliant", 0))],
        ["Non-Compliant", str(report_data.get("non_compliant", 0))],
        ["Pending", str(report_data.get("pending", 0))],
        ["Compliance Percentage",
         f"{report_data.get('compliance_percentage', 0)}%"],
    ]

    summary_table = Table(summary, colWidths=[3 * inch, 2 * inch])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(summary_table)
    story.append(Spacer(1, 0.3 * inch))

    story.append(Paragraph("Risk Level Breakdown", heading_style))

    risk_breakdown = report_data.get("risk_breakdown", {})

    risk_rows = [["Risk Level", "Count"]]
    for level in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
        risk_rows.append([level, str(risk_breakdown.get(level, 0))])

    risk_table = Table(risk_rows, colWidths=[3 * inch, 2 * inch])
    risk_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(risk_table)
    story.append(Spacer(1, 0.3 * inch))

    story.append(Paragraph("Recent Evaluations", heading_style))

    evaluations = report_data.get("recent_evaluations", [])
    evaluation_rows = [[
        "Evaluation ID",
        "Status",
        "Risk",
        "Findings"
    ]]

    for evaluation in evaluations:
        evaluation_rows.append([
            str(evaluation.get("id", "N/A"))[:12],
            str(evaluation.get("compliance_status", "N/A")),
            str(evaluation.get("risk_level", "N/A")),
            str(len(evaluation.get("findings", []))),
        ])

    if len(evaluation_rows) == 1:
        evaluation_rows.append(["No evaluations", "-", "-", "-"])

    evaluation_table = Table(
        evaluation_rows,
        colWidths=[2.0 * inch, 1.3 * inch, 0.9 * inch, 0.8 * inch],
        repeatRows=1,
    )

    evaluation_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ]))

    story.append(evaluation_table)

    document.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
