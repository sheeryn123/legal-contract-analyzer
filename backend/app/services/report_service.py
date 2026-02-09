import io
import os
from datetime import datetime, timezone
from typing import Dict, List, Optional

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)

from app.config import settings


class ReportService:
    """Generates PDF reports for contract analysis results."""

    COLORS = {
        "primary": HexColor("#1a365d"),
        "secondary": HexColor("#2b6cb0"),
        "danger": HexColor("#c53030"),
        "warning": HexColor("#d69e2e"),
        "success": HexColor("#2f855a"),
        "muted": HexColor("#718096"),
        "light_bg": HexColor("#f7fafc"),
        "border": HexColor("#e2e8f0"),
    }

    def generate_analysis_report(
        self,
        contract_title: str,
        contract_id: int,
        analysis_result: Dict,
        include_clauses: bool = True,
        include_entities: bool = True,
        include_risk_analysis: bool = True,
        include_recommendations: bool = True,
    ) -> str:
        os.makedirs(os.path.join(settings.UPLOAD_DIR, "reports"), exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"report_{contract_id}_{timestamp}.pdf"
        file_path = os.path.join(settings.UPLOAD_DIR, "reports", filename)

        doc = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
            leftMargin=20 * mm,
            rightMargin=20 * mm,
        )

        styles = self._get_styles()
        story = []

        story.extend(self._build_title_page(contract_title, styles))
        story.append(PageBreak())

        story.extend(self._build_executive_summary(analysis_result, styles))
        story.append(Spacer(1, 12))

        if include_risk_analysis:
            story.extend(self._build_risk_section(analysis_result, styles))
            story.append(Spacer(1, 12))

        if include_clauses:
            story.extend(self._build_clauses_section(analysis_result, styles))
            story.append(Spacer(1, 12))

        if include_entities:
            story.extend(self._build_entities_section(analysis_result, styles))
            story.append(Spacer(1, 12))

        if include_recommendations:
            story.extend(self._build_recommendations_section(analysis_result, styles))

        doc.build(story)
        return file_path

    def _get_styles(self) -> Dict:
        base = getSampleStyleSheet()
        styles = {
            "title": ParagraphStyle(
                "ReportTitle",
                parent=base["Title"],
                fontSize=24,
                textColor=self.COLORS["primary"],
                spaceAfter=6,
                alignment=TA_CENTER,
            ),
            "subtitle": ParagraphStyle(
                "ReportSubtitle",
                parent=base["Normal"],
                fontSize=14,
                textColor=self.COLORS["muted"],
                spaceAfter=20,
                alignment=TA_CENTER,
            ),
            "heading": ParagraphStyle(
                "SectionHeading",
                parent=base["Heading1"],
                fontSize=16,
                textColor=self.COLORS["primary"],
                spaceBefore=16,
                spaceAfter=8,
                borderWidth=1,
                borderColor=self.COLORS["primary"],
                borderPadding=4,
            ),
            "subheading": ParagraphStyle(
                "SubHeading",
                parent=base["Heading2"],
                fontSize=12,
                textColor=self.COLORS["secondary"],
                spaceBefore=10,
                spaceAfter=4,
            ),
            "body": ParagraphStyle(
                "BodyText",
                parent=base["Normal"],
                fontSize=10,
                leading=14,
                alignment=TA_JUSTIFY,
                spaceAfter=6,
            ),
            "small": ParagraphStyle(
                "SmallText",
                parent=base["Normal"],
                fontSize=8,
                textColor=self.COLORS["muted"],
            ),
            "risk_high": ParagraphStyle(
                "RiskHigh",
                parent=base["Normal"],
                fontSize=10,
                textColor=self.COLORS["danger"],
                fontName="Helvetica-Bold",
            ),
            "risk_low": ParagraphStyle(
                "RiskLow",
                parent=base["Normal"],
                fontSize=10,
                textColor=self.COLORS["success"],
            ),
        }
        return styles

    def _build_title_page(self, title: str, styles: Dict) -> List:
        elements = []
        elements.append(Spacer(1, 2 * inch))
        elements.append(Paragraph("CONTRACT ANALYSIS REPORT", styles["title"]))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph(title, styles["subtitle"]))
        elements.append(Spacer(1, 24))
        date_str = datetime.now(timezone.utc).strftime("%B %d, %Y")
        elements.append(Paragraph(f"Generated on {date_str}", styles["small"]))
        elements.append(Paragraph("Legal Contract Analyzer", styles["small"]))
        return elements

    def _build_executive_summary(self, result: Dict, styles: Dict) -> List:
        elements = []
        elements.append(Paragraph("Executive Summary", styles["heading"]))

        summary_text = result.get("summary", "No summary available.")
        elements.append(Paragraph(summary_text, styles["body"]))

        risk_score = result.get("overall_risk_score", 0)
        risk_level = result.get("risk_level", "low")

        risk_style = styles["risk_high"] if risk_level in ("high", "critical") else styles["risk_low"]
        elements.append(Spacer(1, 8))
        elements.append(
            Paragraph(
                f"Overall Risk Score: {risk_score}/10 ({risk_level.upper()})",
                risk_style,
            )
        )

        details = result.get("risk_details", {})
        summary_counts = details.get("summary", {})
        if summary_counts:
            data = [
                ["Severity", "Count"],
                ["Critical", str(summary_counts.get("critical", 0))],
                ["High", str(summary_counts.get("high", 0))],
                ["Medium", str(summary_counts.get("medium", 0))],
                ["Low", str(summary_counts.get("low", 0))],
            ]
            table = Table(data, colWidths=[120, 80])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), self.COLORS["primary"]),
                ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#ffffff")),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, self.COLORS["border"]),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#ffffff"), self.COLORS["light_bg"]]),
            ]))
            elements.append(Spacer(1, 8))
            elements.append(table)

        return elements

    def _build_risk_section(self, result: Dict, styles: Dict) -> List:
        elements = []
        elements.append(Paragraph("Risk Analysis", styles["heading"]))

        risk_details = result.get("risk_details", {})
        clause_scores = risk_details.get("clause_scores", [])

        for cs in clause_scores:
            if cs.get("risk_level") in ("high", "critical", "medium"):
                ctype = cs.get("clause_type", "").replace("_", " ").title()
                score = cs.get("risk_score", 0)
                level = cs.get("risk_level", "low")

                style = styles["risk_high"] if level in ("high", "critical") else styles["body"]
                elements.append(
                    Paragraph(f"{ctype} - Score: {score}/10 ({level.upper()})", style)
                )

                for factor in cs.get("factors", [])[:3]:
                    elements.append(
                        Paragraph(
                            f"  &bull; {factor.get('name', '')}: {factor.get('explanation', '')}",
                            styles["body"],
                        )
                    )
                elements.append(Spacer(1, 4))

        return elements

    def _build_clauses_section(self, result: Dict, styles: Dict) -> List:
        elements = []
        elements.append(Paragraph("Identified Clauses", styles["heading"]))

        clauses = result.get("clauses", [])
        if not clauses:
            elements.append(Paragraph("No clauses identified.", styles["body"]))
            return elements

        for clause in clauses:
            ctype = clause.get("clause_type", "").replace("_", " ").title()
            section = clause.get("section_number", "")
            title = clause.get("title", "")
            header = f"{ctype}"
            if section:
                header = f"Section {section} - {header}"
            if title:
                header += f": {title}"

            elements.append(Paragraph(header, styles["subheading"]))

            text = clause.get("text", "")
            if len(text) > 500:
                text = text[:500] + "..."
            text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            elements.append(Paragraph(text, styles["body"]))

            risk = clause.get("risk_level", "N/A")
            score = clause.get("risk_score", "N/A")
            elements.append(
                Paragraph(f"Risk: {risk} ({score}/10)", styles["small"])
            )
            elements.append(Spacer(1, 4))

        return elements

    def _build_entities_section(self, result: Dict, styles: Dict) -> List:
        elements = []
        elements.append(Paragraph("Extracted Entities", styles["heading"]))

        entities = result.get("entities", [])
        if not entities:
            elements.append(Paragraph("No entities extracted.", styles["body"]))
            return elements

        type_groups: Dict[str, List[str]] = {}
        for e in entities:
            etype = e.get("entity_type", "OTHER")
            text = e.get("text", "")
            if etype not in type_groups:
                type_groups[etype] = []
            if text not in type_groups[etype] and len(type_groups[etype]) < 10:
                type_groups[etype].append(text)

        for etype, examples in type_groups.items():
            label = etype.replace("_", " ").title()
            elements.append(Paragraph(f"{label} ({len(examples)})", styles["subheading"]))
            for ex in examples:
                safe_ex = ex.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                elements.append(Paragraph(f"  &bull; {safe_ex}", styles["body"]))

        return elements

    def _build_recommendations_section(self, result: Dict, styles: Dict) -> List:
        elements = []
        elements.append(Paragraph("Recommendations", styles["heading"]))

        recommendations = result.get("recommendations", [])
        if not recommendations:
            elements.append(Paragraph("No specific recommendations at this time.", styles["body"]))
            return elements

        for rec in recommendations:
            priority = rec.get("priority", "medium")
            issue = rec.get("issue", "")
            explanation = rec.get("explanation", "")
            suggestion = rec.get("suggestion", "")
            ctype = rec.get("clause_type", "").replace("_", " ").title()

            style = styles["risk_high"] if priority == "high" else styles["body"]
            elements.append(
                Paragraph(f"[{priority.upper()}] {ctype}: {issue}", style)
            )
            if explanation:
                elements.append(Paragraph(f"Issue: {explanation}", styles["body"]))
            if suggestion:
                elements.append(Paragraph(f"Suggestion: {suggestion}", styles["body"]))
            elements.append(Spacer(1, 6))

        return elements
