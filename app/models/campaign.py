from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class CampaignStatus(StrEnum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


class SequenceStepType(StrEnum):
    VISIT_PROFILE = "visit_profile"
    CONNECTION_REQUEST = "connection_request"
    CONNECTION_WITH_NOTE = "connection_with_note"
    MESSAGE = "message"
    INMAIL = "inmail"
    LIKE_RECENT_POST = "like_recent_post"
    DELAY = "delay"


class SequenceStep(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    step_type: SequenceStepType
    order: int = 0
    body_template: str | None = None
    delay_hours: int | None = Field(
        default=None,
        ge=0,
        description="For DELAY steps: wait N hours before next step.",
    )
    subject_template: str | None = Field(
        default=None,
        description="For INMAIL-style steps if provider supports subject.",
    )


class CampaignBase(BaseModel):
    name: str
    description: str | None = None
    status: CampaignStatus = CampaignStatus.DRAFT
    linkedin_account_id: str | None = Field(
        default=None,
        description="Provider account id (e.g. Unipile account id) sending actions.",
    )
    daily_action_cap: int | None = Field(default=50, ge=1, le=500)
    working_hours_start: int = Field(default=9, ge=0, le=23)
    working_hours_end: int = Field(default=18, ge=0, le=23)
    timezone: str = Field(default="UTC")
    steps: list[SequenceStep] = Field(default_factory=list)


class Campaign(CampaignBase):
    id: str
    created_at: datetime
    updated_at: datetime


class CampaignCreate(CampaignBase):
    pass


class CampaignUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: CampaignStatus | None = None
    linkedin_account_id: str | None = None
    daily_action_cap: int | None = Field(default=None, ge=1, le=500)
    working_hours_start: int | None = Field(default=None, ge=0, le=23)
    working_hours_end: int | None = Field(default=None, ge=0, le=23)
    timezone: str | None = None
    steps: list[SequenceStep] | None = None


def new_campaign(payload: CampaignCreate) -> Campaign:
    now = _utcnow()
    cid = str(uuid.uuid4())
    return Campaign(
        id=cid,
        created_at=now,
        updated_at=now,
        **payload.model_dump(),
    )


def apply_update(campaign: Campaign, patch: CampaignUpdate) -> Campaign:
    data = campaign.model_dump()
    for k, v in patch.model_dump(exclude_unset=True).items():
        data[k] = v
    data["updated_at"] = _utcnow()
    return Campaign.model_validate(data)
