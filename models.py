"""Data models for the email response system."""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class EmailStatus(str, Enum):
    """Status of email processing."""
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    SENT = "sent"


class EmailMessage(BaseModel):
    """Email message structure."""
    sender: str = Field(..., description="Email sender")
    recipient: str = Field(..., description="Email recipient")
    subject: str = Field(..., description="Email subject")
    body: str = Field(..., description="Email body content")
    timestamp: datetime = Field(default_factory=datetime.now)
    message_id: Optional[str] = Field(None, description="Unique message identifier")


class EmailResponse(BaseModel):
    """Email response draft."""
    original_message: EmailMessage = Field(..., description="Original email message")
    draft_response: str = Field(..., description="Drafted response content")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence in the response")
    reasoning: str = Field(..., description="Reasoning behind the response")
    status: EmailStatus = Field(default=EmailStatus.DRAFT)
    created_at: datetime = Field(default_factory=datetime.now)


class HumanFeedback(BaseModel):
    """Human feedback on email response."""
    response_id: str = Field(..., description="ID of the response being reviewed")
    approved: bool = Field(..., description="Whether the response was approved")
    edits: Optional[str] = Field(None, description="Human edits to the response")
    feedback_notes: Optional[str] = Field(None, description="Additional feedback notes")
    reviewer: str = Field(..., description="Name of the reviewer")
    reviewed_at: datetime = Field(default_factory=datetime.now)


class MemoryEntry(BaseModel):
    """Memory entry for learning preferences."""
    context: str = Field(..., description="Context of the interaction")
    preference: str = Field(..., description="Learned preference")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in the preference")
    source: str = Field(..., description="Source of the preference (human_feedback, etc.)")
    created_at: datetime = Field(default_factory=datetime.now)


class AgentState(BaseModel):
    """State of the email agent workflow."""
    email_input: Optional[EmailMessage] = Field(None, description="Input email")
    response_draft: Optional[EmailResponse] = Field(None, description="Drafted response")
    human_feedback: Optional[HumanFeedback] = Field(None, description="Human feedback")
    memory_context: List[MemoryEntry] = Field(default_factory=list, description="Relevant memory entries")
    test_results: Optional[Dict[str, Any]] = Field(None, description="Test results from LangSmith")
    workflow_status: str = Field(default="started", description="Current workflow status")
    error_message: Optional[str] = Field(None, description="Any error messages")
