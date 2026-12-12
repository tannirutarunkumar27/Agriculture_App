#!/usr/bin/env python3
"""Build the Tokenscope pitch deck (10 slides). Run: python3 build_deck.py"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
INK, MUT, ACC, WARN = RGBColor(0x1B, 0x1F, 0x23), RGBColor(0x5F, 0x6B, 0x73), RGBColor(0x2F, 0x7D, 0x4F), RGBColor(0xC4, 0x56, 0x1A)
BG, CARD = RGBColor(0xF6, 0xF5, 0xF0), RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def box(slide, x, y, w, h, fill=None, line=None):
    s = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, lines, size=20, color=INK, bold=False, align=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, ln in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln
        p.font.size, p.font.bold, p.font.color.rgb = Pt(size), bold, color
        p.space_after = Pt(8)
        if align:
            p.alignment = align
    return tb


def slide(title, notes="", n=None):
    s = prs.slides.add_slide(BLANK)
    box(s, 0, 0, 13.333, 7.5, BG)
    box(s, 0, 0, 0.25, 7.5, ACC)
    text(s, 0.7, 0.4, 12, 1, title, 34, INK, True)
    if n:
        text(s, 12.2, 6.9, 1, 0.4, f"{n}/10", 12, MUT, align=PP_ALIGN.RIGHT)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def bullets(s, items, x=0.7, y=1.7, w=12, size=24):
    text(s, x, y, w, 5, ["•  " + i for i in items], size)


def source(s, t):
    text(s, 0.7, 6.85, 11.3, 0.5, t, 11, MUT)


# 1 Title
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 7.5, INK)
box(s, 0, 5.2, 13.333, 0.08, ACC)
text(s, 0.9, 2.0, 11.5, 1.2, "Tokenscope", 66, RGBColor(255, 255, 255), True)
text(s, 0.9, 3.4, 11.5, 1.4, "Know where your AI tokens go. Then get them back.", 32, RGBColor(0xDD, 0xE6, 0xDF))
text(s, 0.9, 5.5, 11.5, 1, ["Working name  ·  Draft for discussion  ·  December 2026",
                           "Services-led AI cost audits, fixes with approval, savings proven"], 18, RGBColor(0xAA, 0xB4, 0xB0))
s.notes_slide.notes_text_frame.text = "One sentence: we find where a company's AI tokens are wasted, fix it with a person approving each change, and prove the saving."

# 2 Problem
s = slide("Companies spend on AI and can't see who or what drives it", n=2, notes=(
    "Figures are from the research report and come from search summaries. Verify against the primary sources before presenting."))
bullets(s, [
    "Enterprise AI spend is growing fast and often overruns budget (Menlo: about 2.5x budgeted; Gartner: 50%+ of GenAI projects may overrun).",
    "Provider dashboards stop at the user, key or workspace. Nothing shows cost per task.",
    "Seat plans (Claude Team, ChatGPT Business, Cursor, Copilot) have no common view, and each vendor uses different units.",
    "Agents multiply the problem: one task can cost up to 30x another in tokens (Stanford study).",
])
source(s, "Sources: Menlo Ventures (Nov 2026), Gartner (Jun 2026), Stanford Digital Economy Lab. Search-summary based; verify before use.")

# 3 Solution
s = slide("We find the waste, fix it with approval, and prove the saving", n=3,
          notes="The human approval step is a feature, not a limitation: customers keep control and trust.")
for i, (h, t) in enumerate([
    ("1. See", "Cost per user, per task, per model. Read-only. Metadata only, never prompts."),
    ("2. Fix", "Caching, model choice, context trimming, loop control. A person applies each fix with your approval."),
    ("3. Prove", "Measure each saving against a baseline and keep the evidence."),
]):
    x = 0.7 + i * 4.1
    box(s, x, 1.9, 3.8, 3.6, CARD, RGBColor(0xDD, 0xDA, 0xCE))
    text(s, x + 0.2, 2.1, 3.4, 0.7, h, 28, ACC, True)
    text(s, x + 0.2, 2.9, 3.4, 2.6, t, 19)
text(s, 0.7, 5.9, 12, 0.8, "Across vendors: Claude, ChatGPT, Gemini, Cursor, Copilot.", 22, MUT)

# 4 Product
s = slide("The MVP is built: one command, one report", n=4,
          notes="Screenshot is the real report generated from synthetic demo data, not customer data.")
s.shapes.add_picture(str(HERE / "report_preview.png"), Inches(0.7), Inches(1.6), width=Inches(7.6))
text(s, 8.6, 1.7, 4.3, 5, [
    "•  Reads Claude Code logs or a CSV export",
    "•  Cost per user, task, model, day",
    "•  Six waste detectors, each with a fix",
    "•  Every fix marked 'needs human approval'",
    "•  Tested on real logs; 9 unit tests",
], 19)
source(s, "Screenshot: sample report from synthetic demo data. Dollar figures are list-price estimates, not invoices.")

# 5 Why now
s = slide("Why now", n=5, notes="Be careful: unit price falling means we cannot sell on price alone. We sell control and proof.")
bullets(s, [
    "Agentic coding uses far more tokens than chat, and runs of the same task vary widely.",
    "Total spend rises even as price per token falls (Vercel gateway: price -47%, spend about 13x).",
    "Observability and gateway vendors were acquired in 2026 (Langfuse, Helicone, Portkey, Arize), leaving fewer neutral options.",
    "Finance teams now ask for showback and chargeback of AI cost (FinOps Foundation: 98% of respondents manage AI spend).",
])
source(s, "Sources: research report (search summaries); verify before use.")

# 6 Market
s = slide("Market: an illustrative bottom-up view", n=6,
          notes="Assumptions, not facts. Replace each with real data from the first 10 customer calls. No independent source sizes AI cost governance as a category.")
rows = [("Companies spending $5k+/month on AI (India)", "15,000  (assumption)"),
        ("Average annual AI spend", "$120k  (assumption)"),
        ("Total spend", "$1.8B"),
        ("Recoverable waste", "20%  (assumption, unaudited)"),
        ("Savings pool", "$360M"),
        ("Fee at 15% of verified savings", "$54M ceiling"),
        ("At 5% share", "about $2.7M a year in India alone")]
for i, (a, b) in enumerate(rows):
    y = 1.6 + i * 0.7
    box(s, 0.7, y, 12, 0.6, CARD, RGBColor(0xDD, 0xDA, 0xCE))
    text(s, 0.9, y + 0.08, 6.6, 0.5, a, 18)
    text(s, 7.5, y + 0.08, 5.1, 0.5, b, 18, ACC, True)
source(s, "Global is the real market. These figures are placeholders until customer calls confirm them.")

# 7 Business model
s = slide("Business model: services first, software later", n=7,
          notes="Savings-share pricing has precedent in cloud FinOps (Vantage Autopilot, ProsperOps). Nobody found doing it for AI tokens with human delivery, but the search was light.")
for i, (h, t) in enumerate([
    ("Free audit", "Read-only. Shows spend, waste and the top fixes. Earns the right to a pilot."),
    ("Paid pilot (30 days)", "Flat fee (for example $500) or a share of verified savings. We apply up to 3 fixes."),
    ("Retainer", "Monthly review, new tools covered, savings tracked. Repeated fixes become software."),
]):
    x = 0.7 + i * 4.1
    box(s, x, 1.9, 3.8, 3.8, CARD, RGBColor(0xDD, 0xDA, 0xCE))
    text(s, x + 0.2, 2.1, 3.4, 0.9, h, 24, ACC, True)
    text(s, x + 0.2, 3.1, 3.4, 2.6, t, 19)
text(s, 0.7, 6.0, 12, 0.8, "Prices are starting hypotheses to test in the two-week sprint.", 20, MUT)

# 8 Competition
s = slide("Competition: crowded on visibility, thin on applied fixes", n=8,
          notes="Funding figures and savings claims are self-reported. The FDE-style gap needs checking against consultancies and YC listings that were not searched.")
data = [("Who", "What they do", "Gap we target"),
        ("PointFive ($60M B)", "Finds waste, opens fix PRs", "Cloud-first; AI seats less covered"),
        ("Crystil ($6M seed)", "Team attribution, trims context", "Early; routing and trimming only"),
        ("Revenium / Ascerta", "Cost per outcome, ROI", "Measure more than fix"),
        ("LiteLLM, Portkey, OpenRouter", "Gateway: budgets and routing", "Needs a proxy; seats uncovered"),
        ("Ramp, Datadog, Vantage", "Spend visibility", "Show cost; few fixes; Ramp skips Team plans"),
        ("CodeBurn, ccusage (OSS)", "Local usage and waste", "One machine; nobody applies or proves")]
tbl = s.shapes.add_table(len(data), 3, Inches(0.7), Inches(1.6), Inches(12), Inches(4.8)).table
tbl.columns[0].width, tbl.columns[1].width, tbl.columns[2].width = Inches(3.4), Inches(4.2), Inches(4.4)
for r, row in enumerate(data):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        para = cell.text_frame.paragraphs[0]
        para.font.size, para.font.bold = Pt(15), r == 0
        para.font.color.rgb = RGBColor(255, 255, 255) if r == 0 else INK
        cell.fill.solid()
        cell.fill.fore_color.rgb = ACC if r == 0 else CARD
source(s, "Source: research report (Dec 2026). Funding and claims are self-reported.")

# 9 Traction / plan
s = slide("Traction: a two-week sprint decides it", n=9,
          notes="Do NOT present results until the sprint ends. Replace the box below with real numbers.")
box(s, 0.7, 1.6, 12, 1.5, RGBColor(0xFF, 0xF7, 0xE0), RGBColor(0xEC, 0xD5, 0x8A))
text(s, 0.9, 1.7, 11.6, 1.3, ["[Fill in after the sprint]  Calls held: __ / 10   Teams shared data: __ / 5",
                              "Paid pilots or letters of intent: __ / 3   Waste found in __ teams"], 22, WARN, True)
bullets(s, [
    "Days 1–3: scope, competitors, 40 prospects",
    "Days 4–10: outreach, calls, free audits on real data",
    "Days 11–14: pilot offer, asks, decision",
    "Pass only if all four targets are met. Otherwise pivot or stop.",
], y=3.4, size=22)

# 10 Ask
s = slide("The ask and the team", n=10, notes="Fill in honestly. Specific asks beat general ones.")
text(s, 0.7, 1.6, 5.8, 4, ["The ask", "•  Introductions to engineering leaders at teams of 20–200 using AI tools",
                          "•  [Optional: pre-seed amount and what it buys, with milestones]"], 21)
text(s, 7.0, 1.6, 5.8, 4, ["Team", "•  [Founder name and relevant background]",
                          "•  [Why you are the right person for this]"], 21)
text(s, 0.7, 6.0, 12, 0.8, "Next 90 days: validated pilots, 3 repeated fixes turned into software, first retainers.", 20, MUT)

out = HERE / "Tokenscope_pitch_deck.pptx"
prs.save(out)
print("saved", out)
