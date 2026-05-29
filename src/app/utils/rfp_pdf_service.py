"""
RFP Response PDF Generation Service

Generates professional RFP response documents with proposed team composition,
pricing overview, and methodology sections. Follows the structure of a standard
technology consulting RFP response.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from io import BytesIO
from typing import List, Dict, Any, Optional

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


@dataclass
class TeamMember:
    """A single team member on the proposed engagement."""
    name: str = ""
    role_title: str = ""
    level: str = ""
    hours_per_week: int = 40
    cost_rate: float = 0.0
    skills: List[str] = field(default_factory=list)
    is_contractor: bool = False
    firm: str = ""


@dataclass
class SwapDetail:
    """A single resource swap on a project."""
    original_name: str = ""
    original_role: str = ""
    original_seniority: str = ""
    original_margin: float = 0.0
    new_name: str = ""
    new_seniority: str = ""
    new_margin: float = 0.0
    margin_improvement: float = 0.0


@dataclass
class StaffingChangeData:
    """Data needed to generate a Staffing Change Summary PDF."""
    project_name: str = ""
    client_name: str = ""
    partner_name: str = ""
    contract_value: float = 0.0
    original_margin: float = 0.0
    projected_margin: float = 0.0
    margin_target: float = 35.0
    swap_count: int = 0
    swaps: List[SwapDetail] = field(default_factory=list)
    submission_date: Optional[datetime] = None

    def __post_init__(self):
        if self.submission_date is None:
            self.submission_date = datetime.now()


@dataclass
class RFPResponseData:
    """Complete data needed to generate an RFP response PDF."""
    rfp_id: str = ""
    project_title: str = ""
    client_name: str = ""
    rfp_number: str = ""
    deal_value: float = 0.0
    duration_weeks: int = 16
    partner_name: str = ""
    required_skills: List[str] = field(default_factory=list)
    team_members: List[TeamMember] = field(default_factory=list)
    projected_margin: float = 0.0
    weekly_cost: float = 0.0
    executive_summary: str = ""
    scope_of_work: str = ""
    timeline: str = ""
    submission_date: Optional[datetime] = None

    def __post_init__(self):
        if self.submission_date is None:
            self.submission_date = datetime.now()


# Color scheme — professional blue accent
_PRIMARY_COLOR = colors.HexColor('#0f172a')
_ACCENT_COLOR = colors.HexColor('#2563EB')
_BODY_COLOR = colors.HexColor('#1e293b')
_META_COLOR = colors.HexColor('#64748b')
_GOLD_COLOR = colors.HexColor('#D4A017')
_SUCCESS_COLOR = colors.HexColor('#059669')
_LIGHT_BG = colors.HexColor('#f8fafc')
_WHITE = colors.HexColor('#ffffff')


def strip_html(text: str) -> str:
    """Remove HTML tags from a string."""
    if not text:
        return ""
    clean = re.sub(r'<[^>]+>', ' ', text)
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def generate_rfp_response_pdf(data: RFPResponseData) -> bytes:
    """Generate a professional RFP response PDF document."""
    styles = _initialize_styles()

    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=1.0 * inch,
        bottomMargin=0.75 * inch,
    )

    story = _build_rfp_story(data, styles)

    document.build(
        story,
        onFirstPage=lambda canvas, doc: _draw_header_footer(canvas, doc, data),
        onLaterPages=lambda canvas, doc: _draw_header_footer(canvas, doc, data),
    )

    payload = buffer.getvalue()
    buffer.close()
    return payload


def _initialize_styles() -> dict:
    """Create paragraph styles for the RFP response document."""
    base = getSampleStyleSheet()

    return {
        'title': ParagraphStyle(
            'RFPTitle',
            parent=base['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=20,
            leading=26,
            textColor=_PRIMARY_COLOR,
            alignment=TA_LEFT,
            spaceAfter=4,
        ),
        'subtitle': ParagraphStyle(
            'RFPSubtitle',
            parent=base['Normal'],
            fontName='Helvetica',
            fontSize=11,
            leading=15,
            textColor=_META_COLOR,
            alignment=TA_LEFT,
            spaceAfter=20,
        ),
        'section_header': ParagraphStyle(
            'RFPSectionHeader',
            parent=base['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            leading=18,
            textColor=_PRIMARY_COLOR,
            spaceBefore=18,
            spaceAfter=8,
        ),
        'body': ParagraphStyle(
            'RFPBody',
            parent=base['BodyText'],
            fontName='Helvetica',
            fontSize=10,
            leading=14,
            textColor=_BODY_COLOR,
            alignment=TA_JUSTIFY,
            spaceAfter=8,
        ),
        'body_bold': ParagraphStyle(
            'RFPBodyBold',
            parent=base['BodyText'],
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=14,
            textColor=_BODY_COLOR,
            spaceAfter=4,
        ),
        'meta': ParagraphStyle(
            'RFPMeta',
            parent=base['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=12,
            textColor=_META_COLOR,
            spaceAfter=4,
        ),
        'label': ParagraphStyle(
            'RFPLabel',
            parent=base['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=12,
            textColor=_META_COLOR,
        ),
        'bullet': ParagraphStyle(
            'RFPBullet',
            parent=base['BodyText'],
            fontName='Helvetica',
            fontSize=10,
            leading=14,
            textColor=_BODY_COLOR,
            leftIndent=20,
            spaceAfter=4,
            bulletIndent=10,
        ),
    }


def _build_rfp_story(data: RFPResponseData, styles: dict) -> list:
    """Build the complete RFP response document story."""
    story = []

    # --- Title ---
    title_text = f"{data.project_title} — RFP Response"
    story.append(Paragraph(title_text, styles['title']))
    story.append(Paragraph(
        f"Prepared for {data.client_name} | {data.rfp_number or data.rfp_id} | "
        f"{data.submission_date.strftime('%B %d, %Y') if data.submission_date else ''}",
        styles['subtitle']
    ))

    story.append(HRFlowable(
        width='100%', thickness=2, lineCap='round',
        color=_ACCENT_COLOR, spaceAfter=16,
    ))

    # --- 1. Executive Summary ---
    story.append(Paragraph('1. Executive Summary', styles['section_header']))

    internal_count = sum(1 for m in data.team_members if not m.is_contractor)
    contractor_count = sum(1 for m in data.team_members if m.is_contractor)
    total_members = len(data.team_members)

    story.append(Paragraph(
        f"Thank you for the opportunity to respond to your Request for Proposal regarding "
        f"<b>{data.project_title}</b>. Our team at Billable Brilliance Consulting brings "
        f"extensive experience in technology strategy, implementation, and innovation. We are "
        f"committed to delivering scalable and efficient solutions that meet {data.client_name}'s "
        f"business objectives and accelerate your digital transformation journey.",
        styles['body']
    ))
    story.append(Paragraph(
        f"We propose a team of <b>{total_members} professionals</b> — {internal_count} internal "
        f"consultants and {contractor_count} specialized contractor{'s' if contractor_count != 1 else ''} "
        f"— to deliver this ${data.deal_value:,.0f} engagement over {data.duration_weeks} weeks. "
        f"Our staffing model achieves a projected margin of <b>{data.projected_margin:.1f}%</b>, "
        f"balancing deep expertise with cost-effective delivery.",
        styles['body']
    ))
    story.append(Spacer(1, 8))

    # --- 2. Company Overview ---
    story.append(Paragraph('2. Company Overview', styles['section_header']))
    story.append(_build_info_table([
        ['Company Name:', 'Billable Brilliance Consulting'],
        ['Address:', '100 Park Avenue, Suite 4200, New York, NY 10017'],
        ['Contact:', f'{data.partner_name}, Senior Partner\nEmail: {data.partner_name.lower().replace(" ", ".")}@bbconsulting.com'],
        ['Website:', 'www.billablebrilliance.com'],
    ], styles))
    story.append(Spacer(1, 8))

    # --- 3. Understanding of Requirements ---
    story.append(Paragraph('3. Understanding of Requirements', styles['section_header']))

    exec_text = strip_html(data.executive_summary)
    if exec_text:
        # Truncate to a reasonable length for the response
        if len(exec_text) > 600:
            exec_text = exec_text[:600].rsplit(' ', 1)[0] + '...'
        story.append(Paragraph(
            f"We understand that {data.client_name} seeks a comprehensive solution as outlined "
            f"in the RFP. {exec_text}",
            styles['body']
        ))

    if data.required_skills:
        story.append(Paragraph(
            "Primary areas of focus and required capabilities include:",
            styles['body']
        ))
        for skill in data.required_skills:
            story.append(Paragraph(
                f"&bull; {skill}",
                styles['bullet']
            ))
    story.append(Spacer(1, 8))

    # --- 4. Proposed Approach & Methodology ---
    story.append(Paragraph('4. Proposed Approach &amp; Methodology', styles['section_header']))

    scope_text = strip_html(data.scope_of_work)
    if scope_text and len(scope_text) > 100:
        # Extract a condensed version
        story.append(Paragraph(
            f"Our approach is informed by the scope defined in the RFP and tailored to "
            f"{data.client_name}'s specific requirements. We follow a proven methodology:",
            styles['body']
        ))

    phases = [
        ("Discovery &amp; Assessment", "Conduct initial workshops and technical audits to assess current systems, processes, and stakeholder requirements."),
        ("Strategy Development", "Collaborate with stakeholders to define strategic goals, key deliverables, and success metrics aligned with business objectives."),
        ("Solution Design", f"Create a tailored technology roadmap with clear implementation phases and resource allocation across our {total_members}-person team."),
        ("Implementation &amp; Delivery", "Deploy solutions, manage project execution, and provide ongoing user training and support throughout the engagement."),
        ("Review &amp; Optimization", "Monitor outcomes and optimize solutions to ensure continued alignment with business goals and maximum ROI."),
    ]
    for i, (phase, desc) in enumerate(phases, 1):
        story.append(Paragraph(
            f"<b>{i}. {phase}:</b> {desc}",
            styles['body']
        ))
    story.append(Spacer(1, 8))

    # --- 5. Proposed Team ---
    story.append(Paragraph('5. Proposed Team &amp; Expertise', styles['section_header']))
    story.append(Paragraph(
        f"The following team has been assembled specifically for the {data.project_title} engagement, "
        f"combining deep domain expertise with cost-effective delivery:",
        styles['body']
    ))

    if data.team_members:
        story.append(_build_team_table(data.team_members))
    story.append(Spacer(1, 8))

    # --- 6. Timeline & Deliverables ---
    story.append(Paragraph('6. Timeline &amp; Deliverables', styles['section_header']))

    timeline_text = strip_html(data.timeline)
    if timeline_text and len(timeline_text) > 50:
        story.append(Paragraph(
            f"The engagement spans {data.duration_weeks} weeks with the following high-level milestones:",
            styles['body']
        ))

    weeks = data.duration_weeks
    timeline_rows = [
        ['Phase', 'Milestone', 'Timeline'],
        ['Discovery', 'Assessment Report & Requirements', f'Weeks 1-{max(2, weeks // 6)}'],
        ['Strategy', 'Solution Roadmap & Architecture', f'Weeks {max(2, weeks // 6)}-{max(4, weeks // 4)}'],
        ['Implementation', 'Technology Deployment & Integration', f'Weeks {max(4, weeks // 4)}-{weeks - max(2, weeks // 6)}'],
        ['Review', 'Optimization & Knowledge Transfer', f'Weeks {weeks - max(2, weeks // 6)}-{weeks}'],
    ]
    t = Table(timeline_rows, colWidths=[1.5 * inch, 3.0 * inch, 2.0 * inch])
    t.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TEXTCOLOR', (0, 0), (-1, 0), _WHITE),
        ('BACKGROUND', (0, 0), (-1, 0), _ACCENT_COLOR),
        ('TEXTCOLOR', (0, 1), (0, -1), _PRIMARY_COLOR),
        ('TEXTCOLOR', (1, 1), (-1, -1), _BODY_COLOR),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('ALIGN', (0, 1), (0, -1), 'LEFT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [_WHITE, _LIGHT_BG]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    # --- 7. Pricing Overview ---
    story.append(Paragraph('7. Pricing Overview', styles['section_header']))
    story.append(Paragraph(
        f"Our fee structure is based on the scope outlined in the RFP and final requirements. "
        f"The engagement is priced as a fixed-fee arrangement inclusive of all professional services:",
        styles['body']
    ))

    weekly_rate = data.deal_value / max(data.duration_weeks, 1)
    expense_allowance = round(data.deal_value * 0.05, -2)  # 5% of contract value, rounded
    pricing_items = [
        f"Total Engagement Fee: ${data.deal_value:,.0f}",
        f"Engagement Duration: {data.duration_weeks} weeks",
        f"Weekly Run Rate: ${weekly_rate:,.0f}/week",
        f"Travel &amp; Expenses: Included — flat fee of ${expense_allowance:,.0f} (capped at 5% of contract value)",
        f"Payment Terms: Monthly invoicing, net 30 days",
    ]
    for item in pricing_items:
        story.append(Paragraph(f"&bull; {item}", styles['bullet']))

    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "The fee above covers all professional services, deliverables, knowledge transfer, and "
        "hypercare support as described in the scope of work. Travel and expense charges are capped "
        "and will not exceed the stated allowance without prior written approval. A detailed "
        "breakdown by phase will be provided upon engagement kickoff.",
        styles['meta']
    ))
    story.append(Spacer(1, 8))

    # --- 8. References ---
    story.append(Paragraph('8. References', styles['section_header']))
    story.append(Paragraph(
        "References from previous clients are available upon request, demonstrating our success "
        "delivering similar technology consulting engagements across financial services, healthcare, "
        "and enterprise sectors.",
        styles['body']
    ))
    story.append(Spacer(1, 8))

    # --- 9. Conclusion ---
    story.append(Paragraph('9. Conclusion', styles['section_header']))
    story.append(Paragraph(
        f"We look forward to partnering with {data.client_name} to deliver a successful "
        f"{data.project_title} engagement. Our proposed team of {total_members} professionals "
        f"is well-positioned to meet your requirements within the {data.duration_weeks}-week timeline "
        f"while maintaining a projected margin of {data.projected_margin:.1f}%. "
        f"Please contact us if you need additional information or clarification.",
        styles['body']
    ))
    story.append(Spacer(1, 20))

    # --- Submitted By ---
    story.append(HRFlowable(
        width='100%', thickness=1, lineCap='round',
        color=colors.HexColor('#e2e8f0'), spaceAfter=12,
    ))
    story.append(Paragraph('<b>Submitted By:</b>', styles['body']))
    story.append(Paragraph(data.partner_name, styles['body']))
    story.append(Paragraph('Senior Partner', styles['meta']))
    story.append(Paragraph('Billable Brilliance Consulting', styles['meta']))
    email = f"{data.partner_name.lower().replace(' ', '.')}@bbconsulting.com"
    story.append(Paragraph(email, styles['meta']))

    return story


def _build_info_table(rows: list, styles: dict) -> Table:
    """Build a 2-column key-value info table."""
    t = Table(rows, colWidths=[1.8 * inch, 4.7 * inch])
    t.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), _PRIMARY_COLOR),
        ('TEXTCOLOR', (1, 0), (1, -1), _BODY_COLOR),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
    ]))
    return t


def _build_team_table(members: List[TeamMember]) -> Table:
    """Build the proposed team table with role details and proper text wrapping."""
    # Styles for cell content (Paragraph objects enable wrapping)
    cell_style = ParagraphStyle(
        'TeamCell', fontName='Helvetica', fontSize=9, leading=12,
        textColor=_BODY_COLOR, alignment=TA_LEFT,
    )
    cell_bold = ParagraphStyle(
        'TeamCellBold', fontName='Helvetica-Bold', fontSize=9, leading=12,
        textColor=_BODY_COLOR, alignment=TA_LEFT,
    )
    cell_contractor = ParagraphStyle(
        'TeamCellContractor', fontName='Helvetica-Bold', fontSize=9, leading=12,
        textColor=_GOLD_COLOR, alignment=TA_LEFT,
    )
    header_style = ParagraphStyle(
        'TeamHeader', fontName='Helvetica-Bold', fontSize=9, leading=12,
        textColor=_WHITE, alignment=TA_LEFT,
    )
    center_style = ParagraphStyle(
        'TeamCenter', fontName='Helvetica', fontSize=9, leading=12,
        textColor=_BODY_COLOR, alignment=TA_CENTER,
    )

    header = [
        Paragraph('Name', header_style),
        Paragraph('Role', header_style),
        Paragraph('Level', header_style),
        Paragraph('Hrs/Wk', ParagraphStyle('TeamHeaderC', parent=header_style, alignment=TA_CENTER)),
        Paragraph('Key Skills', header_style),
    ]
    rows = [header]

    for m in members:
        skills_str = ', '.join(m.skills[:4]) if m.skills else ''
        name_display = m.name
        if m.is_contractor and m.firm:
            name_display = f"{m.name}<br/><font size=7 color='#64748b'>{m.firm}</font>"

        name_style = cell_contractor if m.is_contractor else cell_bold

        rows.append([
            Paragraph(name_display, name_style),
            Paragraph(m.role_title or m.level, cell_style),
            Paragraph(m.level, cell_style),
            Paragraph(str(m.hours_per_week), center_style),
            Paragraph(skills_str, cell_style),
        ])

    col_widths = [1.4 * inch, 1.6 * inch, 1.0 * inch, 0.6 * inch, 1.9 * inch]
    t = Table(rows, colWidths=col_widths, repeatRows=1)

    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), _ACCENT_COLOR),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [_WHITE, _LIGHT_BG]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    return t


def _draw_header_footer(canvas, document, data: RFPResponseData):
    """Draw header/footer on each page."""
    canvas.saveState()
    width, height = LETTER

    # Header line
    canvas.setStrokeColor(colors.HexColor('#2563EB'))
    canvas.setLineWidth(2)
    canvas.line(
        0.75 * inch, height - 0.7 * inch,
        width - 0.75 * inch, height - 0.7 * inch
    )

    # Header text
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#64748b'))
    canvas.drawString(
        0.75 * inch, height - 0.6 * inch,
        f"CONFIDENTIAL — {data.project_title} RFP Response"
    )
    canvas.drawRightString(
        width - 0.75 * inch, height - 0.6 * inch,
        f"Billable Brilliance Consulting"
    )

    # Footer
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#94a3b8'))
    canvas.drawString(
        0.75 * inch, 0.5 * inch,
        f"{data.rfp_number or data.rfp_id} | {data.client_name}"
    )
    canvas.drawRightString(
        width - 0.75 * inch, 0.5 * inch,
        f"Page {document.page}"
    )

    canvas.restoreState()


# ===========================================================================
# STAFFING CHANGE SUMMARY PDF
# ===========================================================================

def generate_staffing_change_pdf(data: StaffingChangeData) -> bytes:
    """Generate a Staffing Change Summary PDF for record-keeping."""
    styles = _initialize_styles()

    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=1.0 * inch,
        bottomMargin=0.75 * inch,
    )

    story = _build_staffing_change_story(data, styles)

    document.build(
        story,
        onFirstPage=lambda canvas, doc: _draw_staffing_header(canvas, doc, data),
        onLaterPages=lambda canvas, doc: _draw_staffing_header(canvas, doc, data),
    )

    payload = buffer.getvalue()
    buffer.close()
    return payload


def _build_staffing_change_story(data: StaffingChangeData, styles: dict) -> list:
    """Build the Staffing Change Summary document."""
    story = []

    # Title
    story.append(Paragraph(
        f"Staffing Change Summary",
        styles['title']
    ))
    story.append(Paragraph(
        f"{data.project_name} | {data.client_name} | "
        f"{data.submission_date.strftime('%B %d, %Y') if data.submission_date else ''}",
        styles['subtitle']
    ))
    story.append(HRFlowable(
        width='100%', thickness=2, lineCap='round',
        color=_ACCENT_COLOR, spaceAfter=16,
    ))

    # Project Overview
    story.append(Paragraph('Project Overview', styles['section_header']))

    margin_delta = data.projected_margin - data.original_margin
    delta_str = f"+{margin_delta:.0f}pp" if margin_delta > 0 else f"{margin_delta:.0f}pp"

    overview_data = [
        ['Project:', data.project_name],
        ['Client:', data.client_name],
        ['Engagement Partner:', data.partner_name],
        ['Contract Value:', f"${data.contract_value:,.0f}"],
        ['Margin Target:', f"{data.margin_target:.0f}%"],
        ['Original Margin:', f"{data.original_margin:.0f}%"],
        ['Projected Margin (Post-Swap):', f"{data.projected_margin:.0f}% ({delta_str})"],
        ['Staffing Changes:', f"{data.swap_count} resource swap{'s' if data.swap_count != 1 else ''}"],
    ]
    t = Table(overview_data, colWidths=[2.2 * inch, 4.3 * inch])
    t.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), _PRIMARY_COLOR),
        ('TEXTCOLOR', (1, 0), (1, -1), _BODY_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        # Highlight the projected margin row in green
        ('TEXTCOLOR', (1, 6), (1, 6), _SUCCESS_COLOR),
    ]))
    story.append(t)
    story.append(Spacer(1, 16))

    # Staffing Changes Table
    story.append(Paragraph('Staffing Changes', styles['section_header']))
    story.append(Paragraph(
        "The following resource swaps have been approved to improve project margin performance:",
        styles['body']
    ))

    if data.swaps:
        # Use Paragraph objects for wrapping
        cell_style = ParagraphStyle(
            'SwapCell', fontName='Helvetica', fontSize=9, leading=12,
            textColor=_BODY_COLOR, alignment=TA_LEFT,
        )
        cell_bold = ParagraphStyle(
            'SwapCellBold', fontName='Helvetica-Bold', fontSize=9, leading=12,
            textColor=_BODY_COLOR, alignment=TA_LEFT,
        )
        header_style = ParagraphStyle(
            'SwapHeader', fontName='Helvetica-Bold', fontSize=9, leading=12,
            textColor=_WHITE, alignment=TA_LEFT,
        )
        center_style = ParagraphStyle(
            'SwapCenter', fontName='Helvetica', fontSize=9, leading=12,
            textColor=_BODY_COLOR, alignment=TA_CENTER,
        )
        green_center = ParagraphStyle(
            'SwapGreen', fontName='Helvetica-Bold', fontSize=9, leading=12,
            textColor=_SUCCESS_COLOR, alignment=TA_CENTER,
        )

        header = [
            Paragraph('Original Resource', header_style),
            Paragraph('Role', header_style),
            Paragraph('Prev Margin', ParagraphStyle('h', parent=header_style, alignment=TA_CENTER)),
            Paragraph('Replacement', header_style),
            Paragraph('New Margin', ParagraphStyle('h2', parent=header_style, alignment=TA_CENTER)),
            Paragraph('Improvement', ParagraphStyle('h3', parent=header_style, alignment=TA_CENTER)),
        ]
        rows = [header]

        for s in data.swaps:
            improvement = s.new_margin - s.original_margin
            rows.append([
                Paragraph(s.original_name, cell_bold),
                Paragraph(s.original_role, cell_style),
                Paragraph(f"{s.original_margin:.0f}%", center_style),
                Paragraph(s.new_name, cell_bold),
                Paragraph(f"{s.new_margin:.0f}%", center_style),
                Paragraph(f"+{improvement:.0f}pp", green_center),
            ])

        col_widths = [1.3 * inch, 1.2 * inch, 0.8 * inch, 1.3 * inch, 0.8 * inch, 0.9 * inch]
        swap_table = Table(rows, colWidths=col_widths, repeatRows=1)
        swap_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), _ACCENT_COLOR),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [_WHITE, _LIGHT_BG]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(swap_table)

    story.append(Spacer(1, 16))

    # Notification Summary
    story.append(Paragraph('Notifications', styles['section_header']))
    story.append(Paragraph(
        "The following stakeholders have been automatically notified of these staffing changes:",
        styles['body']
    ))
    notifications = [
        "Career advisors for all affected resources have been notified via email",
        "Project lead and engagement partner have received updated staffing assignments",
        "Resource management team has been alerted to update allocation records",
        "Billing and finance team has been notified of rate changes effective immediately",
    ]
    for note in notifications:
        story.append(Paragraph(f"&bull; {note}", styles['bullet']))

    story.append(Spacer(1, 16))

    # Approval & Signature
    story.append(HRFlowable(
        width='100%', thickness=1, lineCap='round',
        color=colors.HexColor('#e2e8f0'), spaceAfter=12,
    ))
    story.append(Paragraph('<b>Submitted By:</b>', styles['body']))
    story.append(Paragraph(data.partner_name, styles['body']))
    story.append(Paragraph('Senior Partner, Billable Brilliance Consulting', styles['meta']))
    story.append(Paragraph(
        f"Date: {data.submission_date.strftime('%B %d, %Y at %I:%M %p') if data.submission_date else ''}",
        styles['meta']
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "This document serves as a record of the approved staffing changes. "
        "All changes are subject to final confirmation by the engagement partner.",
        styles['meta']
    ))

    return story


def _draw_staffing_header(canvas, document, data: StaffingChangeData):
    """Draw header/footer for staffing change PDF."""
    canvas.saveState()
    width, height = LETTER

    canvas.setStrokeColor(colors.HexColor('#2563EB'))
    canvas.setLineWidth(2)
    canvas.line(0.75 * inch, height - 0.7 * inch, width - 0.75 * inch, height - 0.7 * inch)

    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#64748b'))
    canvas.drawString(0.75 * inch, height - 0.6 * inch, f"INTERNAL — Staffing Change Summary")
    canvas.drawRightString(width - 0.75 * inch, height - 0.6 * inch, "Billable Brilliance Consulting")

    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#94a3b8'))
    canvas.drawString(0.75 * inch, 0.5 * inch, f"{data.project_name} | {data.client_name}")
    canvas.drawRightString(width - 0.75 * inch, 0.5 * inch, f"Page {document.page}")

    canvas.restoreState()
