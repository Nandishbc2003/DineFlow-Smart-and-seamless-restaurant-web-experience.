"""Generate AI 50 startup docs: Markdown, Excel tracker and two PDFs.

Run from project root:
    python scripts/generate_ai_docs.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("cc_ai_engine", ROOT / "backend/app/ai_engine.py")
ai = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ai)
FEATURES = ai.FEATURES


def write_markdown():
    lines = [
        "# Cluck & Crust AI 50 Features: Unique Startup Ready",
        "",
        "Positioning: **Bengaluru chicken QSR with an AI operating system**.",
        "Not only ordering. AI helps customer decide, kitchen prep, rider dispatch,",
        "owner control, accounting discipline and franchise expansion.",
        "",
        "## Live in this build",
        "",
        "- Web app page: `#/ai-lab` AI Startup Lab",
        "- Backend APIs: `/api/ai/features`, recommend, combo, forecast, pricing,",
        "  sentiment, chat, inventory, churn, CEO brief",
        "- Streamlit local mode: same AI APIs answered in browser",
        "- Demo engines are explainable scoring v1. Production upgrade: trained",
        "  models and LLM calls behind the same API contracts.",
        "",
        "## 50 features",
        "",
    ]
    current = ""
    for f in FEATURES:
        if f["category"] != current:
            current = f["category"]
            lines += [f"### {current}", ""]
        lines += [
            f"#### {f['id']} {f['name']} ({f['priority']})",
            f"- **User:** {f['user']}",
            f"- **Problem:** {f['problem']}",
            f"- **AI logic:** {f['ai_logic']}",
            f"- **Inputs:** {f['inputs']}",
            f"- **Outputs:** {f['outputs']}",
            f"- **Screen:** {f['screen']}",
            f"- **API:** `{f['api']}`",
            f"- **Data needed:** {f['data_needed']}",
            f"- **Revenue impact:** {f['revenue_impact']}",
            f"- **Status:** {f['status']}",
            f"- **Test:** {f['test']}",
            "",
        ]
    lines += [
        "## 90-day startup roadmap",
        "",
        "| Phase | Days | Focus | Exit proof |",
        "|---|---:|---|---|",
        "| MVP sell | 1-30 | AI recommend, combo, forecast, churn, CEO brief | 100 orders, repeat rate tracked |",
        "| Operations | 31-60 | Inventory, queue, sentiment, coupon optimizer | Wastage and ETA breach down |",
        "| Growth | 61-90 | Winback, locality scorer, franchise score | Second outlet or franchise lead pipeline |",
        "",
        "## Monetization",
        "",
        "- Own outlets: higher basket, repeat rate, lower waste.",
        "- Franchise: AI dashboard as franchise operating system fee.",
        "- SaaS later: sell AI Lab to small QSR brands per outlet per month.",
        "- Data moat: taste profile, locality demand, prep and churn signals.",
        "",
    ]
    path = ROOT / "docs/AI_50_FEATURES_STARTUP_READY.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_excel():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "AI_50_Features"
    headers = ["ID", "Feature", "Category", "User", "Problem", "AI Logic", "Inputs",
               "Outputs", "Screen", "API", "Data Needed", "Priority",
               "Revenue Impact", "Status", "Test", "Owner", "Due"]
    ws.append(headers)
    for f in FEATURES:
        ws.append([f["id"], f["name"], f["category"], f["user"], f["problem"],
                   f["ai_logic"], f["inputs"], f["outputs"], f["screen"], f["api"],
                   f["data_needed"], f["priority"], f["revenue_impact"], f["status"],
                   f["test"], "", ""])
    header_fill = PatternFill("solid", fgColor="E63924")
    thin = Side(style="thin", color="DDDDDD")
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=len(headers)):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
            if cell.row == 1:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = header_fill
    widths = [8, 28, 22, 18, 34, 42, 34, 34, 28, 24, 30, 12, 24, 22, 36, 14, 14]
    for i, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1

    road = wb.create_sheet("Roadmap_90_Days")
    road.append(["Phase", "Days", "Build", "Metric", "Exit Proof"])
    for row in [
        ["MVP sell", "1-30", "Recommend, combo, forecast, churn, CEO brief", "Conversion, repeat rate", "100 tracked orders"],
        ["Operations", "31-60", "Inventory, queue, sentiment, coupon optimizer", "Wastage, ETA breach", "Waste down 10%"],
        ["Growth", "61-90", "Winback, locality scorer, franchise score", "CAC, LTV, leads", "Franchise pipeline"],
    ]:
        road.append(row)

    kpi = wb.create_sheet("KPI_Dashboard")
    kpi.append(["KPI", "Formula", "Target", "AI Feature Link"])
    for row in [
        ["Conversion", "Orders / menu sessions", "Up 15%", "AI02, AI05"],
        ["Basket value", "Revenue / orders", "Up 12%", "AI03, AI06"],
        ["Repeat rate", "Repeat customers / customers", "Up 10 pts", "AI29, AI30"],
        ["Wastage", "Waste cost / food cost", "Down 20%", "AI11, AI15"],
        ["ETA breach", "Late orders / orders", "Below 5%", "AI18, AI23"],
        ["Coupon ROI", "Incremental margin / discount", "Above 2x", "AI31"],
    ]:
        kpi.append(row)
    for sheet in (road, kpi):
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = header_fill
        sheet.freeze_panes = "A2"
        for col in range(1, 6):
            sheet.column_dimensions[get_column_letter(col)].width = 34

    path = ROOT / "docs/AI_50_Features_Tracker.xlsx"
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path


def _pdf_styles():
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontSize=30,
                              leading=34, textColor=colors.HexColor("#E63924")))
    styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontSize=14,
                              leading=19, alignment=TA_CENTER))
    styles.add(ParagraphStyle(name="Small", parent=styles["Normal"], fontSize=8.5, leading=11))
    return styles


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColorRGB(0.35, 0.35, 0.35)
    canvas.drawString(36, 24, "Cluck & Crust AI Startup Ready")
    canvas.drawRightString(559, 24, f"Page {doc.page}")
    canvas.restoreState()


def write_feature_pdf():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                    TableStyle, PageBreak, KeepTogether)
    styles = _pdf_styles()
    path = ROOT / "docs/pdfs/21_AI_50_Features_Startup_Ready.pdf"
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=14*mm, rightMargin=14*mm,
                            topMargin=14*mm, bottomMargin=14*mm,
                            title="Cluck and Crust AI 50 Features Startup Ready")
    story = [Spacer(1, 42*mm),
             Paragraph("Cluck &amp; Crust", styles["CoverTitle"]),
             Paragraph("50 Advanced AI Restaurant Features", styles["CoverSub"]),
             Spacer(1, 6*mm),
             Paragraph("Unique startup ready: customer AI, kitchen AI, delivery AI,<br/>"
                       "marketing AI and founder intelligence in one operating system.",
                       styles["CoverSub"]),
             Spacer(1, 12*mm),
             Paragraph("Live page: #/ai-lab &nbsp;|&nbsp; APIs: /api/ai/* &nbsp;|&nbsp; "
                       "Streamlit + normal backend", styles["CoverSub"]),
             PageBreak(),
             Paragraph("How to read this document", styles["Heading1"]),
             Paragraph("Every feature has a user, problem, AI logic, inputs, outputs, "
                       "screen, API, data need, priority, revenue impact and test. "
                       "MVP features have live demo engines in this build. Phase 2 and "
                       "Scale features have demo logic plus a clear production roadmap.",
                       styles["Normal"]),
             Spacer(1, 4*mm)]
    summary = [["Category", "Features", "Startup value"]]
    values = {
        "Customer Experience": "Decision speed, basket value, repeat orders",
        "Kitchen Operations": "Prep accuracy, less waste, faster queue",
        "Delivery & Logistics": "ETA trust, lower delivery cost",
        "Marketing & Growth": "Churn saving, coupon ROI, local growth",
        "Business Intelligence": "Founder control, cash, franchise readiness",
    }
    for cat, value in values.items():
        summary.append([cat, str(sum(1 for f in FEATURES if f["category"] == cat)), value])
    table = Table(summary, colWidths=[52*mm, 24*mm, 92*mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E63924")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DDDDDD")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story += [table, PageBreak()]

    current = ""
    for f in FEATURES:
        if f["category"] != current:
            current = f["category"]
            story += [Paragraph(current, styles["Heading1"]), Spacer(1, 2*mm)]
        rows = [
            [Paragraph(f"<b>{f['id']} {f['name']}</b> ({f['priority']})", styles["Normal"]),
             Paragraph(f"<b>Impact:</b> {f['revenue_impact']}", styles["Small"])],
            [Paragraph(f"<b>User:</b> {f['user']}<br/><b>Problem:</b> {f['problem']}<br/>"
                       f"<b>AI logic:</b> {f['ai_logic']}", styles["Small"]),
             Paragraph(f"<b>API:</b> {f['api']}<br/><b>Screen:</b> {f['screen']}<br/>"
                       f"<b>Status:</b> {f['status']}", styles["Small"])],
            [Paragraph(f"<b>Inputs:</b> {f['inputs']}<br/><b>Outputs:</b> {f['outputs']}",
                       styles["Small"]),
             Paragraph(f"<b>Data:</b> {f['data_needed']}<br/><b>Test:</b> {f['test']}",
                       styles["Small"])],
        ]
        t = Table(rows, colWidths=[92*mm, 76*mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FFF1E8")),
            ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#E8C9B8")),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#EFEFEF")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story += [KeepTogether(t), Spacer(1, 3*mm)]

    story += [PageBreak(), Paragraph("Production AI upgrade path", styles["Heading1"])]
    for text in [
        "Stage 1 now: explainable scoring, works offline, no API key, full audit of reasons.",
        "Stage 2: train models on real orders for demand, churn, ETA and recommendation.",
        "Stage 3: LLM concierge with menu grounding, guardrails and human handoff.",
        "Stage 4: computer vision quality check and voice ordering in English, Kannada and Hindi.",
        "Rule: AI suggests, owner approves price, discount and campaign changes above guardrails.",
    ]:
        story.append(Paragraph("- " + text, styles["Normal"]))
    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return path


def write_pitch_pdf():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    styles = _pdf_styles()
    path = ROOT / "docs/pdfs/22_Startup_Pitch_Roadmap_Monetization.pdf"
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=15*mm, rightMargin=15*mm,
                            topMargin=14*mm, bottomMargin=14*mm,
                            title="Cluck and Crust Startup Pitch Roadmap Monetization")
    story = [Spacer(1, 40*mm), Paragraph("Cluck &amp; Crust", styles["CoverTitle"]),
             Paragraph("Startup Pitch, Roadmap and Monetization", styles["CoverSub"]),
             Spacer(1, 8*mm),
             Paragraph("A chicken QSR brand plus an AI operating system<br/>"
                       "for small restaurant chains.", styles["CoverSub"]), PageBreak()]
    sections = [
        ("Problem", ["Customers cannot decide, kitchens guess prep, owners see problems late.",
                     "Small QSR brands copy big-chain menus but not big-chain data systems.",
                     "Discounts, wastage and churn silently eat margin."]),
        ("Solution", ["41-page web app: ordering, tracking, reservations, loyalty, admin, kitchen.",
                      "AI Startup Lab: 50 features across customer, kitchen, delivery, growth and BI.",
                      "Two deploy modes: Streamlit demo and normal backend production."]),
        ("Unique wedge", ["Taste profile plus combo builder for Indian family ordering.",
                          "Demand forecast converted directly into prep and staff plan.",
                          "CEO daily brief and GST anomaly checker for owner-accountant control.",
                          "Franchise readiness score before selling franchise dreams."]),
        ("Revenue model", ["Own outlet sales and repeat orders.",
                           "Franchise fee plus AI operating system monthly fee.",
                           "SaaS for small QSR brands per outlet per month.",
                           "Supplier and locality data products later, with consent."]),
        ("90-day roadmap", ["Days 1-30: MVP AI engines, 100 tracked orders, repeat-rate baseline.",
                            "Days 31-60: inventory, sentiment, coupon optimizer, waste reduction proof.",
                            "Days 61-90: winback, locality scorer, franchise pipeline and investor KPI story."]),
        ("KPI proof", ["Conversion up, basket value up, repeat rate up.",
                       "Wastage down, ETA breach down, coupon ROI above 2x.",
                       "Every AI suggestion carries a reason and an owner guardrail."]),
        ("Ask", ["Pilot outlet partner, franchise enquiries and QSR SaaS pilot customers.",
                 "Use this pack as product demo, investor leave-behind and build tracker."]),
    ]
    for title, bullets in sections:
        story.append(Paragraph(title, styles["Heading1"]))
        for b in bullets:
            story.append(Paragraph("- " + b, styles["Normal"]))
        story.append(Spacer(1, 4*mm))
    story.append(Paragraph("Feature priority count", styles["Heading1"]))
    rows = [["Priority", "Count", "Meaning"]]
    for priority, meaning in [("MVP", "Live demo engine, sell first"),
                              ("Phase 2", "Build after order data grows"),
                              ("Scale", "Multi-outlet and franchise stage")]:
        rows.append([priority, str(sum(1 for f in FEATURES if f["priority"] == priority)), meaning])
    table = Table(rows, colWidths=[36*mm, 24*mm, 110*mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E63924")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DDDDDD")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(table)
    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return path


def main():
    outputs = [write_markdown(), write_excel(), write_feature_pdf(), write_pitch_pdf()]
    for path in outputs:
        print(path.relative_to(ROOT), path.stat().st_size)
    for pdf in outputs[2:]:
        txt = pdf.with_suffix(".pdf.txt")
        txt.write_text(
            f"{pdf.name}\nGenerated by scripts/generate_ai_docs.py from backend/app/ai_engine.py.\n"
            f"Features: {len(FEATURES)}. Categories: "
            + ", ".join(sorted({f['category'] for f in FEATURES})) + ".\n",
            encoding="utf-8")
        print(txt.relative_to(ROOT), txt.stat().st_size)


if __name__ == "__main__":
    main()
