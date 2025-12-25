from __future__ import annotations

from typing import Any, Dict, Optional

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from app.backend_client import BackendError

bp = Blueprint("documents", __name__)


def _get_doc_meta(docs: list[dict], doc_id: int) -> Optional[dict]:
    for d in docs:
        if int(d.get("document_id")) == int(doc_id):
            return d
    return None


@bp.route("/upload", methods=["GET", "POST"])
def upload():
    """Upload PDF/DOCX and ingest via backend."""
    if request.method == "POST":
        f = request.files.get("file")
        if not f or not f.filename:
            flash("Please choose a PDF/DOCX file.", "warning")
            return redirect(url_for("documents.upload"))

        try:
            out = current_app.backend.post_file("/api/documents/upload", file_obj=f.stream, filename=f.filename)
            doc_id = out.get("document_id")
            flash(f"Uploaded and ingested: {f.filename} (document_id={doc_id})", "success")
            return redirect(url_for("documents.list_documents"))
        except BackendError as e:
            flash(str(e), "danger")
            return redirect(url_for("documents.upload"))

    return render_template("upload.html")


@bp.get("/documents")
def list_documents():
    """List uploaded documents."""
    try:
        docs = current_app.backend.get_json("/api/documents")
    except BackendError as e:
        docs = []
        flash(f"Could not load documents: {e}", "danger")

    return render_template("documents.html", documents=docs)


@bp.route("/documents/<int:doc_id>/qa", methods=["GET", "POST"])
def qa(doc_id: int):
    """Q&A interface for a single document.

    Stores the latest conversation_id per document in Flask session.
    """
    docs = []
    doc = None
    try:
        docs = current_app.backend.get_json("/api/documents")
        doc = _get_doc_meta(docs, doc_id)
    except BackendError:
        pass

    convo_key = f"conversation_id:{doc_id}"
    conversation_id = session.get(convo_key)

    latest_sources = None

    if request.method == "POST":
        question = (request.form.get("question") or "").strip()
        if not question:
            flash("Please type a question.", "warning")
            return redirect(url_for("documents.qa", doc_id=doc_id))

        payload: Dict[str, Any] = {"document_id": doc_id, "question": question}
        # Only include conversation_id if we actually have one
        if conversation_id:
            payload["conversation_id"] = int(conversation_id)

        try:
            out = current_app.backend.post_json("/api/qa", payload)
            conversation_id = out.get("conversation_id")
            session[convo_key] = conversation_id
            latest_sources = out.get("sources") or []
        except BackendError as e:
            flash(str(e), "danger")

    # Fetch conversation messages (if any)
    messages = []
    if conversation_id:
        try:
            msg_resp = current_app.backend.get_json(f"/api/conversations/{int(conversation_id)}")
            messages = msg_resp.get("messages", [])
        except BackendError as e:
            flash(f"Could not load conversation messages: {e}", "danger")

    return render_template(
        "qa.html",
        documents=docs,
        document=doc,
        document_id=doc_id,
        conversation_id=conversation_id,
        messages=messages,
        latest_sources=latest_sources,
    )


@bp.post("/documents/<int:doc_id>/qa/reset")
def reset_conversation(doc_id: int):
    """Start a new conversation for this document (frontend-side)."""
    convo_key = f"conversation_id:{doc_id}"
    session.pop(convo_key, None)
    flash("Started a new conversation.", "info")
    return redirect(url_for("documents.qa", doc_id=doc_id))


@bp.get("/documents/<int:doc_id>/summary")
def summary(doc_id: int):
    """Show document summary."""
    docs = []
    doc = None
    try:
        docs = current_app.backend.get_json("/api/documents")
        doc = _get_doc_meta(docs, doc_id)
    except BackendError:
        pass

    summary_text = None
    try:
        out = current_app.backend.get_json(f"/api/summary/{doc_id}")
        summary_text = out.get("summary")
    except BackendError as e:
        flash(str(e), "danger")

    return render_template(
        "summary.html",
        documents=docs,
        document=doc,
        document_id=doc_id,
        summary_text=summary_text,
    )
