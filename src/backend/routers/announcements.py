"""Announcement endpoints for the High School Management System API."""

import logging
from datetime import date
from typing import Any, Dict, List, Optional

from bson import ObjectId
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field, model_validator

from ..database import announcements_collection, teachers_collection

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/announcements", tags=["announcements"])


class AnnouncementPayload(BaseModel):
    """The editable fields for an announcement."""

    message: str = Field(min_length=1, max_length=500)
    start_date: Optional[date] = None
    expiration_date: date

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.start_date and self.start_date > self.expiration_date:
            raise ValueError("Start date cannot be after the expiration date")
        return self


def require_signed_in_user(username: str) -> None:
    """Ensure the supplied user belongs to an existing teacher account."""
    if not teachers_collection.find_one({"_id": username}):
        logger.warning("Rejected announcement management request for %s", username)
        raise HTTPException(status_code=401, detail="Authentication required")


def serialize_announcement(announcement: Dict[str, Any]) -> Dict[str, Any]:
    """Convert Mongo-specific values into API-safe data."""
    return {
        "id": str(announcement["_id"]),
        "message": announcement["message"],
        "start_date": announcement.get("start_date"),
        "expiration_date": announcement["expiration_date"],
    }


@router.get("", response_model=List[Dict[str, Any]])
def get_active_announcements() -> List[Dict[str, Any]]:
    """Get announcements whose optional start date and expiration date include today."""
    today = date.today().isoformat()
    query = {
        "expiration_date": {"$gte": today},
        "$or": [{"start_date": None}, {"start_date": {"$lte": today}}],
    }
    return [
        serialize_announcement(announcement)
        for announcement in announcements_collection.find(query).sort("expiration_date", 1)
    ]


@router.get("/manage", response_model=List[Dict[str, Any]])
def get_all_announcements(username: str = Query(...)) -> List[Dict[str, Any]]:
    """Get every announcement for an authenticated manager."""
    require_signed_in_user(username)
    return [
        serialize_announcement(announcement)
        for announcement in announcements_collection.find().sort("expiration_date", 1)
    ]


@router.post("", response_model=Dict[str, Any], status_code=201)
def create_announcement(
    announcement: AnnouncementPayload, username: str = Query(...)
) -> Dict[str, Any]:
    """Create an announcement for an authenticated manager."""
    require_signed_in_user(username)
    result = announcements_collection.insert_one(announcement.model_dump(mode="json"))
    created = announcements_collection.find_one({"_id": result.inserted_id})
    return serialize_announcement(created)


@router.put("/{announcement_id}", response_model=Dict[str, Any])
def update_announcement(
    announcement_id: str, announcement: AnnouncementPayload, username: str = Query(...)
) -> Dict[str, Any]:
    """Update an announcement for an authenticated manager."""
    require_signed_in_user(username)
    if not ObjectId.is_valid(announcement_id):
        raise HTTPException(status_code=404, detail="Announcement not found")

    result = announcements_collection.update_one(
        {"_id": ObjectId(announcement_id)}, {"$set": announcement.model_dump(mode="json")}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Announcement not found")

    updated = announcements_collection.find_one({"_id": ObjectId(announcement_id)})
    return serialize_announcement(updated)


@router.delete("/{announcement_id}", response_model=Dict[str, str])
def delete_announcement(announcement_id: str, username: str = Query(...)) -> Dict[str, str]:
    """Delete an announcement for an authenticated manager."""
    require_signed_in_user(username)
    if not ObjectId.is_valid(announcement_id):
        raise HTTPException(status_code=404, detail="Announcement not found")

    result = announcements_collection.delete_one({"_id": ObjectId(announcement_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return {"message": "Announcement deleted"}