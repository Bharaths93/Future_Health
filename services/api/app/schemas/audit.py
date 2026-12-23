"""Audit log schemas."""

from __future__ import annotations

from typing import Any, Dict, Optional
from pydantic import BaseModel, ConfigDict, Field


class AuditLogEntrySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: Optional[str] = None
    actor: str
    action: str
    resource: str
    details: Dict[str, Any] = Field(default_factory=dict)
    created_at: str
