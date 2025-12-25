from __future__ import annotations

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from app.backend_client import BackendError

bp = Blueprint("conversations", __name__)


@bp.get("/conversations")
def conversations_index():
    """List all conversations (optionally filter by document_id)."""
    doc_id = request.args.get("document_id")
    params = {}
    if doc_id:
        try:
            params["document_id"] = int(doc_id)
        except ValueError:
            params = {}
            flash("Invalid document_id filter.", "warning")

    conversations = []
    docs = []
    try:
        docs = current_app.backend.get_json("/api/documents")
    except BackendError:
        docs = []

    try:
        conversations = current_app.backend.get_json("/api/conversations", params=params or None)
    except BackendError as e:
        flash(str(e), "danger")

    return render_template(
        "conversations.html",
        documents=docs,
        conversations=conversations,
        selected_document_id=doc_id,
    )


@bp.get("/conversations/<int:conversation_id>")
def conversation_detail(conversation_id: int):
    """View messages for a conversation."""
    try:
        convo = current_app.backend.get_json(f"/api/conversations/{conversation_id}")
        return render_template("conversation_detail.html", convo=convo)
    except BackendError as e:
        flash(str(e), "danger")
        return redirect(url_for("conversations.conversations_index"))


@bp.post("/conversations/<int:conversation_id>/delete")
def delete_conversation(conversation_id: int):
    """Delete a single conversation."""
    try:
        current_app.backend.delete(f"/api/conversations/{conversation_id}")
        flash(f"Deleted conversation {conversation_id}", "success")
    except BackendError as e:
        flash(str(e), "danger")
    return redirect(url_for("conversations.conversations_index"))


@bp.post("/conversations/delete_by_document")
def delete_by_document():
    """Delete all conversations for a document."""
    doc_id = request.form.get("document_id")
    if not doc_id:
        flash("Please choose a document.", "warning")
        return redirect(url_for("conversations.conversations_index"))

    try:
        doc_id_int = int(doc_id)
    except ValueError:
        flash("Invalid document_id.", "warning")
        return redirect(url_for("conversations.conversations_index"))

    try:
        out = current_app.backend.delete("/api/conversations", params={"document_id": doc_id_int})
        flash(
            f"Deleted {out.get('deleted_conversations', 0)} conversations for document_id={doc_id_int}",
            "success",
        )
    except BackendError as e:
        flash(str(e), "danger")

    return redirect(url_for("conversations.conversations_index", document_id=doc_id_int))
