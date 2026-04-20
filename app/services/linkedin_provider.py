"""
Stub for LinkedIn action execution (HeyReach-class: visits, invites, DMs, InMail).

Wire to your provider (e.g. Unipile or other API) using LINKEDIN_PROVIDER_* settings.
This module intentionally performs no network I/O until you implement it.
"""

from __future__ import annotations

from typing import Any

from app.config import Settings


class LinkedInProvider:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def configured(self) -> bool:
        return bool(
            self._settings.linkedin_provider_base_url and self._settings.linkedin_provider_api_key
        )

    async def execute_step(
        self,
        *,
        step_type: str,
        lead_provider_id: str,
        body: str | None = None,
        subject: str | None = None,
    ) -> dict[str, Any]:
        """Placeholder: map step_type to provider endpoints."""
        _ = (lead_provider_id, body, subject)
        if not self.configured:
            return {"ok": False, "error": "LinkedIn provider not configured"}
        return {"ok": False, "error": "Not implemented — add HTTP calls to your provider"}
