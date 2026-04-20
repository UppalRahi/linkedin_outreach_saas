from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import Settings, get_settings
from app.models.campaign import (
    CampaignCreate,
    CampaignStatus,
    CampaignUpdate,
    SequenceStep,
    SequenceStepType,
)
from app.repositories.http_db import HttpCampaignRepository
from app.repositories.memory import InMemoryCampaignRepository
from app.repositories.protocol import CampaignRepository
from app.services.linkedin_provider import LinkedInProvider

BASE_DIR = Path(__file__).resolve().parent


def _make_repo(settings: Settings) -> CampaignRepository:
    if settings.campaign_db_api_base_url:
        return HttpCampaignRepository(settings)
    return InMemoryCampaignRepository()


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.settings = settings
    app.state.repo = _make_repo(settings)
    app.state.linkedin = LinkedInProvider(settings)
    yield


app = FastAPI(title="LinkedIn Outreach SaaS", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def get_repo(request: Request) -> CampaignRepository:
    return request.app.state.repo


def get_linkedin(request: Request) -> LinkedInProvider:
    return request.app.state.linkedin


@app.get("/", response_class=HTMLResponse)
async def root(request: Request, repo: CampaignRepository = Depends(get_repo)):
    campaigns = await repo.list_campaigns()
    return templates.TemplateResponse(
        request,
        "campaigns/list.html",
        {"campaigns": campaigns, "title": "Campaigns"},
    )


@app.get("/campaigns/new", response_class=HTMLResponse)
async def new_campaign_form(request: Request):
    return templates.TemplateResponse(
        request,
        "campaigns/new.html",
        {"title": "New campaign", "step_types": list(SequenceStepType)},
    )


@app.post("/campaigns")
async def create_campaign(
    request: Request,
    name: str = Form(...),
    description: str = Form(""),
    linkedin_account_id: str = Form(""),
    daily_action_cap: int = Form(50),
    working_hours_start: int = Form(9),
    working_hours_end: int = Form(18),
    timezone: str = Form("UTC"),
    repo: CampaignRepository = Depends(get_repo),
):
    payload = CampaignCreate(
        name=name.strip(),
        description=description.strip() or None,
        linkedin_account_id=linkedin_account_id.strip() or None,
        daily_action_cap=daily_action_cap,
        working_hours_start=working_hours_start,
        working_hours_end=working_hours_end,
        timezone=timezone,
        status=CampaignStatus.DRAFT,
        steps=[],
    )
    c = await repo.create_campaign(payload)
    return RedirectResponse(url=f"/campaigns/{c.id}", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/campaigns/{campaign_id}", response_class=HTMLResponse)
async def campaign_detail(
    request: Request,
    campaign_id: str,
    repo: CampaignRepository = Depends(get_repo),
    linkedin: LinkedInProvider = Depends(get_linkedin),
):
    c = await repo.get_campaign(campaign_id)
    if not c:
        raise HTTPException(status_code=404)
    steps = sorted(c.steps, key=lambda s: s.order)
    return templates.TemplateResponse(
        request,
        "campaigns/detail.html",
        {
            "campaign": c,
            "steps": steps,
            "title": c.name,
            "step_types": list(SequenceStepType),
            "provider_configured": linkedin.configured,
        },
    )


@app.post("/campaigns/{campaign_id}/status")
async def set_status(
    campaign_id: str,
    status_value: str = Form(..., alias="status"),
    repo: CampaignRepository = Depends(get_repo),
):
    try:
        st = CampaignStatus(status_value)
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid status") from e
    updated = await repo.update_campaign(campaign_id, CampaignUpdate(status=st))
    if not updated:
        raise HTTPException(status_code=404)
    return RedirectResponse(url=f"/campaigns/{campaign_id}", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/campaigns/{campaign_id}/steps")
async def add_step(
    campaign_id: str,
    step_type: str = Form(...),
    order: int = Form(0),
    body_template: str = Form(""),
    delay_hours: str = Form(""),
    subject_template: str = Form(""),
    repo: CampaignRepository = Depends(get_repo),
):
    c = await repo.get_campaign(campaign_id)
    if not c:
        raise HTTPException(status_code=404)
    try:
        st = SequenceStepType(step_type)
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid step type") from e
    delay_parsed: int | None = None
    if delay_hours.strip():
        try:
            delay_parsed = int(delay_hours)
        except ValueError as e:
            raise HTTPException(status_code=400, detail="delay_hours must be int") from e
    step = SequenceStep(
        step_type=st,
        order=order,
        body_template=body_template.strip() or None,
        delay_hours=delay_parsed,
        subject_template=subject_template.strip() or None,
    )
    new_steps = list(c.steps) + [step]
    updated = await repo.update_campaign(campaign_id, CampaignUpdate(steps=new_steps))
    if not updated:
        raise HTTPException(status_code=404)
    return RedirectResponse(url=f"/campaigns/{campaign_id}", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/campaigns/{campaign_id}/steps/{step_id}/delete")
async def delete_step(
    campaign_id: str,
    step_id: str,
    repo: CampaignRepository = Depends(get_repo),
):
    c = await repo.get_campaign(campaign_id)
    if not c:
        raise HTTPException(status_code=404)
    new_steps = [s for s in c.steps if s.id != step_id]
    updated = await repo.update_campaign(campaign_id, CampaignUpdate(steps=new_steps))
    if not updated:
        raise HTTPException(status_code=404)
    return RedirectResponse(url=f"/campaigns/{campaign_id}", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/campaigns/{campaign_id}/delete")
async def delete_campaign(campaign_id: str, repo: CampaignRepository = Depends(get_repo)):
    ok = await repo.delete_campaign(campaign_id)
    if not ok:
        raise HTTPException(status_code=404)
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


# --- JSON API (for your DB sync worker or future SPA) ---


@app.get("/api/campaigns")
async def api_list(repo: CampaignRepository = Depends(get_repo)):
    return [c.model_dump(mode="json") for c in await repo.list_campaigns()]


@app.get("/api/campaigns/{campaign_id}")
async def api_get(campaign_id: str, repo: CampaignRepository = Depends(get_repo)):
    c = await repo.get_campaign(campaign_id)
    if not c:
        raise HTTPException(status_code=404)
    return c.model_dump(mode="json")


@app.post("/api/campaigns", status_code=201)
async def api_create(payload: CampaignCreate, repo: CampaignRepository = Depends(get_repo)):
    c = await repo.create_campaign(payload)
    return c.model_dump(mode="json")


@app.patch("/api/campaigns/{campaign_id}")
async def api_patch(campaign_id: str, patch: CampaignUpdate, repo: CampaignRepository = Depends(get_repo)):
    c = await repo.update_campaign(campaign_id, patch)
    if not c:
        raise HTTPException(status_code=404)
    return c.model_dump(mode="json")


@app.delete("/api/campaigns/{campaign_id}", status_code=204)
async def api_delete(campaign_id: str, repo: CampaignRepository = Depends(get_repo)):
    ok = await repo.delete_campaign(campaign_id)
    if not ok:
        raise HTTPException(status_code=404)
