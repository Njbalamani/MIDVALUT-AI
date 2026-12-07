import os, uuid, json, re
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.document import MedicalDocument, DocumentProcessingJob

# Simple rule-based "AI" pipeline with explainable outputs and safe fallback.
# Designed so a real model/OCR service can be plugged in via env config later.

TERM_PATTERNS = {
    "conditions": ["diabetes", "hypertension", "asthma", "cancer", "covid", "pneumonia", "anemia", "arthritis", "infection"],
    "medications": ["metformin", "aspirin", "ibuprofen", "amoxicillin", "lisinopril", "atorvastatin", "insulin", "paracetamol"],
    "symptoms": ["fever", "cough", "pain", "fatigue", "headache", "nausea", "shortness of breath", "dizziness"],
    "labs": ["glucose", "hemoglobin", "cholesterol", "blood pressure", "creatinine", "wbc", "rbc", "hba1c"],
}

def _extract_text(file_path: str, content_type: str) -> str:
    text = ""
    try:
        if content_type == "application/pdf" or file_path.lower().endswith(".pdf"):
            from pypdf import PdfReader
            reader = PdfReader(file_path)
            for page in reader.pages[:10]:
                text += (page.extract_text() or "") + "\n"
        elif (content_type or "").startswith("image/"):
            # Fallback: no OCR binary bundled. We record a clear note.
            # A real deployment can plug in pytesseract/Tesseract or cloud OCR.
            text = "[Image document uploaded. OCR text extraction not configured in this environment. Configure Tesseract/pytesseract or an OCR API for full extraction.]"
        else:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read(20000)
    except Exception as e:
        text = f"[Text extraction failed: {e}]"
    return text.strip()

def _classify(text: str, filename: str) -> str:
    name = (filename + " " + text[:500]).lower()
    if any(k in name for k in ["lab", "blood", "glucose", "cbc", "test result"]): return "Lab Report"
    if any(k in name for k in ["discharge", "summary"]): return "Discharge Summary"
    if any(k in name for k in ["prescription", "rx", "medication"]): return "Prescription"
    if any(k in name for k in ["radiology", "x-ray", "ct", "mri", "scan"]): return "Radiology Report"
    if any(k in name for k in ["note", "consult", "progress"]): return "Clinical Note"
    return "General Medical Document"

def _extract_entities(text: str) -> dict:
    lower = text.lower()
    found = {}
    for cat, terms in TERM_PATTERNS.items():
        hits = sorted({t for t in terms if re.search(r"\b" + re.escape(t) + r"\b", lower)})
        if hits:
            found[cat] = hits
    # simple vitals/values
    measures = re.findall(r"\b(\d{2,3}/\d{2,3})\b", text)  # bp-like
    if measures: found["vital_readings"] = measures[:5]
    return found

def _summarize(text: str, entities: dict, classification: str) -> str:
    if not text or text.startswith("[Image document uploaded. OCR"):
        base = f"Document classified as {classification}. "
        if entities:
            parts = [f"{k}: {', '.join(v)}" for k,v in entities.items()]
            base += "Identified clinical mentions: " + "; ".join(parts) + ". "
        base += "Summary is based on available extracted metadata; original document is preserved for clinician review. No diagnosis is inferred."
        return base
    # build extractive summary from key sentences
    sentences = re.split(r'(?<=[.!?])\s+', text.replace("\n", " ").strip())
    keywords = ["diagnos", "medicat", "treat", "follow", "result", "history", "allerg", "assessment", "plan", "complain"]
    picked = []
    for s in sentences:
        if len(s) < 25: continue
        if any(k in s.lower() for k in keywords):
            picked.append(s.strip())
        if len(picked) >= 4: break
    if not picked:
        picked = [s.strip() for s in sentences[:3] if len(s) > 25]
    summary = " ".join(picked)[:1200]
    ent_str = "; ".join([f"{k}: {', '.join(v)}" for k,v in entities.items()]) if entities else "none detected by rule-based extractor"
    return (f"[AI-assisted extractive summary | Not a diagnosis] {summary} "
            f" | Extracted entities: {ent_str}. Source: original uploaded document.")

def process_document(db: Session, document: MedicalDocument) -> DocumentProcessingJob:
    job = document.processing_job
    if not job:
        job = DocumentProcessingJob(document_id=document.id, status="pending")
        db.add(job); db.commit(); db.refresh(job)
    job.status = "running"
    db.commit()
    try:
        text = _extract_text(document.file_path, document.content_type or "")
        classification = _classify(text, document.original_filename)
        entities = _extract_entities(text)
        summary = _summarize(text, entities, classification)
        confidence = "high" if len(text) > 200 else "low"
        job.ocr_text = text[:15000]
        job.summary = summary
        job.extracted_entities = json.dumps(entities)
        job.classification = classification
        job.confidence = confidence
        job.status = "completed"
        job.completed_at = datetime.utcnow()
        document.status = "processed"
        document.doc_type = classification
    except Exception as e:
        job.status = "failed"
        job.error_message = str(e)
        document.status = "failed"
    db.commit(); db.refresh(job)
    return job

