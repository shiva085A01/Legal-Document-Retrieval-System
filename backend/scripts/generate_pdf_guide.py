import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

pdf_path = Path(c:/LegalGPT_Dataset_support/LegalGPT_Execution_Guide.pdf)

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont(Helvetica, 8.5)
        self.setFillColor(colors.HexColor(#6B7280))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 750, LegalGPT — Complete System Execution & Run Manual)
            self.setStrokeColor(colors.HexColor(#E5E7EB))
            self.setLineWidth(0.5)
            self.line(54, 742, 558, 742)
            
        # Footer
        page_text = fPage {self._pageNumber} of {page_count}
        self.drawRightString(558, 36, page_text)
        self.drawString(54, 36, LegalGPT Project — AI Legal Document Assistant)
        self.setStrokeColor(colors.HexColor(#E5E7EB))
        self.setLineWidth(0.5)
        self.line(54, 48, 558, 48)
        self.restoreState()

doc = SimpleDocTemplate(
    str(pdf_path),
    pagesize=letter,
    leftMargin=54,
    rightMargin=54,
    topMargin=54,
    bottomMargin=54
)

styles = getSampleStyleSheet()

primary = colors.HexColor(#1E3A5F)
secondary = colors.HexColor(#0F766E)
accent = colors.HexColor(#2563EB)
dark_text = colors.HexColor(#1F2937)
bg_code = colors.HexColor(#F8FAFC)
border_code = colors.HexColor(#CBD5E1)

title_style = ParagraphStyle(
    DocTitle,
    parent=styles[Normal],
    fontName=Helvetica-Bold,
    fontSize=22,
    leading=26,
    textColor=primary,
    spaceAfter=4
)

subtitle_style = ParagraphStyle(
    DocSubTitle,
    parent=styles[Normal],
    fontName=Helvetica,
    fontSize=11,
    leading=15,
    textColor=colors.HexColor(#4B5563),
    spaceAfter=10
)

h1_style = ParagraphStyle(
    SectionH1,
    parent=styles[Normal],
    fontName=Helvetica-Bold,
    fontSize=13,
    leading=17,
    textColor=primary,
    spaceBefore=12,
    spaceAfter=6,
    keepWithNext=True
)

h2_style = ParagraphStyle(
    SectionH2,
    parent=styles[Normal],
    fontName=Helvetica-Bold,
    fontSize=10.5,
    leading=14,
    textColor=secondary,
    spaceBefore=8,
    spaceAfter=4,
    keepWithNext=True
)

body_style = ParagraphStyle(
    BodyDark,
    parent=styles[Normal],
    fontName=Helvetica,
    fontSize=9,
    leading=13,
    textColor=dark_text,
    spaceAfter=5
)

bullet_style = ParagraphStyle(
    BulletDark,
    parent=body_style,
    leftIndent=12,
    firstLineIndent=-8,
    spaceAfter=3
)

code_style = ParagraphStyle(
    CodeSnippet,
    parent=styles[Normal],
    fontName=Courier,
    fontSize=8,
    leading=11,
    textColor=colors.HexColor(#0F172A),
    backColor=bg_code,
    borderColor=border_code,
    borderWidth=0.5,
    borderPadding=6,
    spaceBefore=3,
    spaceAfter=5
)

story = []

# Title & Metadata
story.append(Paragraph(LegalGPT — System Execution & Run Manual, title_style))
story.append(Paragraph(A Complete Guide to Setup, Configure, Run, and Test LegalGPT, subtitle_style))
story.append(HRFlowable(width=100%, thickness=1.5, color=primary, spaceBefore=2, spaceAfter=10))

# Summary Box
summary_html = "<b>System Overview & Architecture:</b><br/>
• <b>Backend Framework:</b> FastAPI (Python 3.11+) with Async SQLAlchemy & SQLite metadata storage.<br/>
• <b>Vector Database & Embeddings:</b> ChromaDB (local persistence) + Sentence Transformers (all-MiniLM-L6-v2).<br/>
• <b>LLM Inference:</b> Ollama with Llama3 (local & private, zero API costs) with pluggable OpenAI/Anthropic support.<br/>
• <b>Frontend Client:</b> React 18, TypeScript, Tailwind CSS, Lucide Icons, Vite development & production build.<br/>
• <b>Authentication:</b> JWT sessions, Bcrypt hashing, and Confidential 6-Digit Email OTP Password Recovery via Gmail SMTP.
"
story.append(Table([[Paragraph(summary_html, body_style)]], colWidths=[504], style=[
    (BACKGROUND, (0,0), (-1,-1), colors.HexColor(#EFF6FF)),
    (BOX, (0,0), (-1,-1), 1, colors.HexColor(#93C5FD)),
    (PADDING, (0,0), (-1,-1), 7),
]))
story.append(Spacer(1, 8))

# 1. Prerequisites
story.append(Paragraph(1. System Prerequisites, h1_style))
prereq_table = [
    [Paragraph(<b>Component</b>, body_style), Paragraph(<b>Version / Source</b>, body_style), Paragraph(<b>Description</b>, body_style)],
    [Paragraph(Python, body_style), Paragraph(3.11.x (python.org), body_style), Paragraph(Backend runtime & API server, body_style)],
    [Paragraph(Node.js, body_style), Paragraph(18.x or 20.x LTS, body_style), Paragraph(Frontend package manager & Vite server, body_style)],
    [Paragraph(Ollama, body_style), Paragraph(ollama.com, body_style), Paragraph(Local LLM inference runner for legal Q&A, body_style)]
]
t1 = Table(prereq_table, colWidths=[90, 130, 284])
t1.setStyle(TableStyle([
    (BACKGROUND, (0,0), (-1,0), colors.HexColor(#E2E8F0)),
    (GRID, (0,0), (-1,-1), 0.5, colors.HexColor(#CBD5E1)),
    (PADDING, (0,0), (-1,-1), 4),
]))
story.append(t1)
story.append(Spacer(1, 4))
story.append(Paragraph(Pull the local LLM model in terminal once:, body_style))
story.append(Paragraph(ollama pull llama3, code_style))

# 2. Backend Startup
story.append(Paragraph(2. Backend Setup & Startup (Terminal 1), h1_style))
story.append(Paragraph(<b>Step 2.1 — Navigate & Activate Virtual Environment:</b>, body_style))
story.append(Paragraph(cd backend<br/>python -m venv venv<br/>.\\venv\\Scripts\\activate<br/>pip install -r requirements.txt, code_style))

story.append(Paragraph(<b>Step 2.2 — Configure Environment Settings (<code>backend/.env</code>):</b>, body_style))
env_code = (
    ENVIRONMENT=development<br/>
    DEBUG=true<br/>
    LLM_PROVIDER=ollama<br/>
    EMBEDDING_PROVIDER=local<br/>
    SECRET_KEY=your_random_secret_key_here<br/><br/>
    # --- Free Email OTP via Gmail SMTP ---<br/>
    OTP_CHANNEL=email<br/>
    SMTP_HOST=smtp.gmail.com<br/>
    SMTP_PORT=587<br/>
    SMTP_USERNAME=your_email@gmail.com<br/>
    SMTP_PASSWORD=xxxx xxxx xxxx xxxx<br/>
    SMTP_FROM_NAME=LegalGPT Support
)
story.append(Paragraph(env_code, code_style))

story.append(Paragraph(<b>Step 2.3 — Start the FastAPI Server:</b>, body_style))
story.append(Paragraph(uvicorn app.main:app --reload --host 127.0.0.1 --port 8000, code_style))
story.append(Paragraph(• <b>API Endpoint:</b> http://127.0.0.1:8000<br/>• <b>Interactive OpenAPI Docs:</b> http://127.0.0.1:8000/docs, bullet_style))

story.append(Spacer(1, 8))

# 3. Frontend Startup
story.append(Paragraph(3. Frontend Setup & Startup (Terminal 2), h1_style))
story.append(Paragraph(In a second terminal window, launch the React client application:, body_style))
story.append(Paragraph(cd frontend<br/>npm install<br/>npm run dev, code_style))
story.append(Paragraph(• <b>Application Web UI:</b> http://localhost:5173, bullet_style))

story.append(Spacer(1, 8))

# 4. Email OTP Setup
story.append(Paragraph(4. Email OTP Setup & Password Recovery (Free), h1_style))
story.append(Paragraph(
    LegalGPT includes an enterprise-grade password reset flow using free Gmail SMTP:<br/>
    1. <b>Enable 2-Step Verification:</b> Visit <u>https://myaccount.google.com/security</u> and turn on 2FA.<br/>
    2. <b>Generate App Password:</b> Go to <u>https://myaccount.google.com/apppasswords</u>, type App Name <i>LegalGPT</i>, and click Create.<br/>
    3. <b>Add to backend/.env:</b> Set <code>SMTP_USERNAME</code> and <code>SMTP_PASSWORD</code>.<br/>
    4. <b>Delivery:</b> When users request a password reset at <code>/forgot-password</code>, a 6-digit OTP is delivered straight to their email inbox under the official sender name <b>LegalGPT Support</b>.,
    body_style
))

story.append(Spacer(1, 8))

# 5. Testing & Verification
story.append(Paragraph(5. Testing & Quality Verification, h1_style))
story.append(Paragraph(Run the automated test suite across all modules (18/18 tests):, body_style))
story.append(Paragraph(pytest tests/ -v, code_style))
story.append(Paragraph(Run the frontend production build verification:, body_style))
story.append(Paragraph(npm run build, code_style))

story.append(Spacer(1, 8))

# 6. Bulk Ingestion
story.append(Paragraph(6. Bulk Corpus Ingestion (Supreme Court Judgments), h1_style))
story.append(Paragraph(To bulk-index legal PDF judgments into ChromaDB for all users:, body_style))
story.append(Paragraph(python scripts/ingest_legal_corpus.py --source "C:\\Path\\To\\Judgments" --limit 50, code_style))

doc.build(story, canvasmaker=NumberedCanvas)
print(PDF generated successfully at:, str(pdf_path))
