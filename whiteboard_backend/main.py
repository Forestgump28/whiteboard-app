from fastapi import FastAPI, Depends, UploadFile, File, Form, HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from pathlib import Path
from email.message import EmailMessage
import smtplib
import os
import uuid

import models, schemas
from database import engine, get_db
from swagger_cat_theme import SWAGGER_CAT_CSS, SWAGGER_CAT_JS

models.Base.metadata.create_all(bind=engine)

app = FastAPI(docs_url=None)

Path("assets").mkdir(exist_ok=True)
Path("captures").mkdir(exist_ok=True)

app.mount("/assets", StaticFiles(directory="assets"), name="assets")
app.mount("/captures", StaticFiles(directory="captures"), name="captures")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- email config ----------
SMTP_HOST   = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT   = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER   = os.environ.get("SMTP_USER", "")           # your Gmail address
SMTP_PASS   = os.environ.get("SMTP_PASS", "")           # Gmail App Password
PARENT_EMAIL = os.environ.get("PARENT_EMAIL", "")       # where to send


def send_expert_email(session: models.SessionRecord):
    """Send the session to the teacher/parent with the captured image attached."""
    if not (SMTP_USER and SMTP_PASS and PARENT_EMAIL):
        print("⚠ Email not configured — skipping send.")
        return

    msg = EmailMessage()
    msg["Subject"] = f"[Whiteboard] Help requested — {session.subject.upper()} — {session.child_id}"
    msg["From"] = SMTP_USER
    msg["To"] = PARENT_EMAIL

    body = (
        f"Child: {session.child_id}\n"
        f"Subject: {session.subject}\n"
        f"Verdict: {session.verdict}\n"
        f"Timestamp: {session.created_at.isoformat()}\n\n"
        f"AI note: {session.explanation or '(none)'}\n\n"
        f"Parent note: {session.parent_note or '(none)'}\n\n"
        f"You can reply directly to this email with your evaluation or notes for the child.\n"
    )
    msg.set_content(body)

    # attach the capture if we have one
    if session.image_path and Path(session.image_path).exists():
        with open(session.image_path, "rb") as f:
            img_bytes = f.read()
        msg.add_attachment(
            img_bytes, maintype="image", subtype="png",
            filename=Path(session.image_path).name
        )

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        print(f"✓ Email sent to {PARENT_EMAIL}")
    except Exception as e:
        print("⚠ Email send failed:", e)


# ---------- docs ----------
@app.get("/docs", include_in_schema=False)
def custom_docs():
    html = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title="Whiteboard API — Parent",
        swagger_js_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js",
        swagger_css_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css",
        swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png",
    ).body.decode("utf-8")
    html = html.replace("</head>", SWAGGER_CAT_CSS + "</head>")
    html = html.replace("</body>", SWAGGER_CAT_JS + "</body>")
    return HTMLResponse(html)


# ---------- sessions ----------
@app.post("/session", response_model=schemas.SessionOut)
async def create_session(
    child_id: str = Form(...),
    subject: str = Form(...),
    verdict: str = Form(...),
    explanation: str = Form(""),
    parent_note: str = Form(""),
    escalated: bool = Form(False),
    image: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    image_path = None
    if image is not None:
        data = await image.read()
        if data:
            filename = f"{uuid.uuid4().hex}.png"
            full_path = Path("captures") / filename
            full_path.write_bytes(data)
            image_path = str(full_path)

    row = models.SessionRecord(
        child_id=child_id, subject=subject, verdict=verdict,
        explanation=explanation, parent_note=parent_note,
        escalated=escalated, image_path=image_path,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@app.get("/child/{child_id}/today", response_model=list[schemas.SessionOut])
def today(child_id: str, db: Session = Depends(get_db)):
    cutoff = datetime.utcnow() - timedelta(days=1)
    return (db.query(models.SessionRecord)
            .filter(models.SessionRecord.child_id == child_id,
                    models.SessionRecord.created_at >= cutoff)
            .order_by(models.SessionRecord.created_at.desc()).all())


@app.get("/child/{child_id}/week", response_model=list[schemas.SessionOut])
def week(child_id: str, db: Session = Depends(get_db)):
    cutoff = datetime.utcnow() - timedelta(days=7)
    return (db.query(models.SessionRecord)
            .filter(models.SessionRecord.child_id == child_id,
                    models.SessionRecord.created_at >= cutoff)
            .order_by(models.SessionRecord.created_at.asc()).all())


# ---------- ask expert ----------
@app.post("/session/{session_id}/ask-expert")
def ask_expert(session_id: int, db: Session = Depends(get_db)):
    session = db.query(models.SessionRecord).filter(
        models.SessionRecord.id == session_id).first()
    if not session:
        raise HTTPException(404, "Session not found")
    send_expert_email(session)
    return {"status": "sent", "session_id": session_id}


# ---------- serve image ----------
@app.get("/capture/{session_id}")
def get_capture(session_id: int, db: Session = Depends(get_db)):
    session = db.query(models.SessionRecord).filter(
        models.SessionRecord.id == session_id).first()
    if not session or not session.image_path:
        raise HTTPException(404, "Image not found")
    p = Path(session.image_path)
    if not p.exists():
        raise HTTPException(404, "Image file missing")
    return FileResponse(p, media_type="image/png")