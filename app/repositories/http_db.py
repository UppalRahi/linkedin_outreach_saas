"""
HTTP-backed campaign persistence. Implement once your DB API contract is defined.

Expected env (see .env.example):
  CAMPAIGN_DB_API_BASE_URL
  CAMPAIGN_DB_API_KEY (optional, sent as Bearer or header you choose)

Replace `get_repository()` in app/main.py to use HttpCampaignRepository when ready.
"""

from __future__ import annotations

import httpx

from app.config import Settings
from app.models.campaign import Campaign, CampaignCreate, CampaignUpdate


class HttpCampaignRepository:
    def __init__(self, settings: Settings) -> None:
        base = settings.campaign_db_api_base_url
        if not base:
            raise ValueError("CAMPAIGN_DB_API_BASE_URL is required for HttpCampaignRepository")
        self._base = base.rstrip("/")
        self._headers: dict[str, str] = {}
        if settings.campaign_db_api_key:
            self._headers["Authorization"] = f"Bearer {settings.campaign_db_api_key}"

    async def list_campaigns(self) -> list[Campaign]:
        async with httpx.AsyncClient(base_url=self._base, headers=self._headers, timeout=30.0) as client:
            r = await client.get("/campaigns")
            r.raise_for_status()
            return [Campaign.model_validate(x) for x in r.json()]

    async def get_campaign(self, campaign_id: str) -> Campaign | None:
        async with httpx.AsyncClient(base_url=self._base, headers=self._headers, timeout=30.0) as client:
            r = await client.get(f"/campaigns/{campaign_id}")
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return Campaign.model_validate(r.json())

    async def create_campaign(self, payload: CampaignCreate) -> Campaign:
        async with httpx.AsyncClient(base_url=self._base, headers=self._headers, timeout=30.0) as client:
            r = await client.post("/campaigns", json=payload.model_dump(mode="json"))
            r.raise_for_status()
            return Campaign.model_validate(r.json())

    async def update_campaign(self, campaign_id: str, patch: CampaignUpdate) -> Campaign | None:
        async with httpx.AsyncClient(base_url=self._base, headers=self._headers, timeout=30.0) as client:
            r = await client.patch(
                f"/campaigns/{campaign_id}",
                json=patch.model_dump(mode="json", exclude_unset=True),
            )
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return Campaign.model_validate(r.json())

    async def delete_campaign(self, campaign_id: str) -> bool:
        async with httpx.AsyncClient(base_url=self._base, headers=self._headers, timeout=30.0) as client:
            r = await client.delete(f"/campaigns/{campaign_id}")
            if r.status_code == 404:
                return False
            r.raise_for_status()
            return True
