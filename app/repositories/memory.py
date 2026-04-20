from __future__ import annotations

from app.models.campaign import Campaign, CampaignCreate, CampaignUpdate, apply_update, new_campaign


class InMemoryCampaignRepository:
    """Default until your DB HTTP API is wired in (`http_db.py`)."""

    def __init__(self) -> None:
        self._by_id: dict[str, Campaign] = {}

    async def list_campaigns(self) -> list[Campaign]:
        return sorted(self._by_id.values(), key=lambda c: c.updated_at, reverse=True)

    async def get_campaign(self, campaign_id: str) -> Campaign | None:
        return self._by_id.get(campaign_id)

    async def create_campaign(self, payload: CampaignCreate) -> Campaign:
        c = new_campaign(payload)
        self._by_id[c.id] = c
        return c

    async def update_campaign(self, campaign_id: str, patch: CampaignUpdate) -> Campaign | None:
        cur = self._by_id.get(campaign_id)
        if not cur:
            return None
        updated = apply_update(cur, patch)
        self._by_id[campaign_id] = updated
        return updated

    async def delete_campaign(self, campaign_id: str) -> bool:
        return self._by_id.pop(campaign_id, None) is not None
