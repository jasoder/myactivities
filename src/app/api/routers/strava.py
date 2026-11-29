import hmac
import logging
import os
import secrets
from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.models.athlete import Athlete
from app.integrations.strava.client import StravaClient
from app.services.auth_service import get_current_athlete
from app.core.security import create_oauth_state_token, verify_oauth_state_token
from app.core.security_middleware import (
    audit_log,
    rate_limit,
    validate_strava_redirect_uri,
)

logger = logging.getLogger(__name__)
router = APIRouter()


class StravaWebhookEvent(BaseModel):
    object_type: Literal["activity", "athlete"]
    aspect_type: Literal["create", "update", "delete"]
    object_id: int
    owner_id: int
    subscription_id: Optional[int] = None
    event_time: Optional[int] = None


@router.get("/auth-url")
async def get_strava_auth_url(
    redirect_uri: str = Query(..., description="OAuth redirect URI"),
    nonce: Optional[str] = Query(None, max_length=128, description="Client CSRF nonce"),
    current_athlete: Athlete = Depends(get_current_athlete),
):
    """Get Strava OAuth authorization URL with signed state bound to the authenticated user."""
    client_id = os.getenv("STRAVA_CLIENT_ID")
    if not client_id:
        raise HTTPException(
            status_code=500, detail="Strava integration is not configured."
        )
    safe_redirect = validate_strava_redirect_uri(redirect_uri)
    state_token = create_oauth_state_token(
        str(current_athlete.id), nonce or secrets.token_urlsafe(16)
    )
    return {
        "auth_url": StravaClient.get_authorization_url(
            client_id, safe_redirect, state=state_token
        ),
        "state": state_token,
    }


@router.post("/oauth/callback")
async def strava_oauth_callback(
    code: str = Query(..., min_length=1, max_length=512, description="Authorization code from Strava"),
    state: Optional[str] = Query(None, max_length=512, description="Signed OAuth state token"),
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    """Handle Strava OAuth callback for the authenticated athlete."""
    if not state or not verify_oauth_state_token(state, str(current_athlete.id)):
        audit_log("strava_oauth_invalid_state", athlete_id=current_athlete.id)
        raise HTTPException(status_code=400, detail="Invalid or expired OAuth state.")
    try:
        from app.services import athlete_service
        result = await athlete_service.handle_strava_oauth_callback(db, current_athlete.id, code)
        audit_log("strava_connected", athlete_id=current_athlete.id)
        return result
    except ValueError:
        raise HTTPException(status_code=400, detail="Strava OAuth configuration error.")
    except Exception:
        logger.exception("Strava OAuth callback failed for athlete_id=%s", current_athlete.id)
        raise HTTPException(status_code=500, detail="Strava OAuth callback failed.")


@router.post("/sync", dependencies=[Depends(rate_limit(10, 60, "strava_sync"))])
async def sync_strava_activities(
    force: bool = Query(False, description="Force full sync ignoring last sync time"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of activities to sync"),
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    """Sync Strava activities for the authenticated athlete."""
    athlete_id = str(current_athlete.id)
    try:
        from app.services.strava_sync_service import sync_athlete_activities
        result = await sync_athlete_activities(athlete_id, db, force=force, limit=limit)
        audit_log("strava_sync", athlete_id=athlete_id, new=result.get("new", 0))
        return {
            "message": "Sync completed",
            "processed": result.get("processed", 0),
            "new": result.get("new", 0),
            "skipped": result.get("skipped", 0),
            "last_synced_at": result.get("last_synced_at"),
        }
    except ValueError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Strava account is not connected or tokens are invalid.")
    except Exception:
        await db.rollback()
        logger.exception("Strava sync failed for athlete_id=%s", athlete_id)
        raise HTTPException(status_code=500, detail="Strava sync failed.")


@router.get("/webhook")
async def strava_webhook_subscription(
    hub_mode: str = Query(..., alias="hub.mode"),
    hub_challenge: str = Query(..., alias="hub.challenge"),
    hub_verify_token: str = Query(..., alias="hub.verify_token"),
):
    """Strava Webhook subscription challenge verification."""
    expected_token = os.getenv("STRAVA_VERIFY_TOKEN", "")
    if not expected_token:
        raise HTTPException(status_code=503, detail="Webhook verification is not configured.")
    if hub_mode == "subscribe" and hmac.compare_digest(hub_verify_token, expected_token):
        return {"hub.challenge": hub_challenge}
    audit_log("strava_webhook_invalid_verify")
    raise HTTPException(status_code=403, detail="Invalid verification token")


@router.post("/webhook", dependencies=[Depends(rate_limit(60, 60, "strava_webhook"))])
async def strava_webhook_event(
    event: StravaWebhookEvent,
    db: AsyncSession = Depends(get_db),
):
    """Receive push events from Strava and trigger activity sync."""
    expected_sub_id = os.getenv("STRAVA_SUBSCRIPTION_ID", "").strip()
    if expected_sub_id:
        try:
            if event.subscription_id != int(expected_sub_id):
                audit_log("strava_webhook_bad_subscription", subscription_id=event.subscription_id)
                raise HTTPException(status_code=403, detail="Invalid subscription ID")
        except ValueError:
            pass

    if event.object_type == "activity" and event.aspect_type in ("create", "update"):
        res = await db.execute(select(Athlete).where(Athlete.strava_id == str(event.owner_id)))
        athlete = res.scalar_one_or_none()
        if athlete:
            from app.services.strava_sync_service import sync_athlete_activities
            await sync_athlete_activities(str(athlete.id), db, force=False, limit=5)
            audit_log("strava_webhook_synced", athlete_id=athlete.id, object_id=event.object_id)

    return {"status": "ok"}
