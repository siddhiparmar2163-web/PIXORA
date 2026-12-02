"""Pydantic v2 schemas for strict request and response validation."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


# ------------------------------------------------------------------------------
# Auth & User Schemas
# ------------------------------------------------------------------------------
class UserRegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=40, pattern=r"^[a-zA-Z0-9_.-]+$")
    full_name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def lowercase_username(cls, v: str) -> str:
        return v.strip().lower()


class UserLoginRequest(BaseModel):
    identifier: str = Field(..., min_length=3, max_length=255)  # email or username
    password: str = Field(..., min_length=1, max_length=128)


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)
    avatar_color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")
    is_public_profile: Optional[bool] = None
    analytics_opt_in: Optional[bool] = None


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)


class UserPublic(BaseModel):
    id: int
    email: EmailStr
    username: str
    full_name: str
    bio: str
    avatar_color: str
    is_public_profile: bool
    analytics_opt_in: bool
    role: str = "user"
    is_premium_member: bool = False
    ai_requests_today: int
    ai_daily_quota: int = 40
    created_at: datetime


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic


# ------------------------------------------------------------------------------
# Shared AI Output Building Blocks
# ------------------------------------------------------------------------------
class ColorSwatch(BaseModel):
    name: str
    hex: str = Field(..., pattern=r"^#[0-9A-Fa-f]{6}$")
    role: str


class TypographyPair(BaseModel):
    heading_font: str
    body_font: str
    accent_font: str = ""
    rationale: str


# ------------------------------------------------------------------------------
# Feature 1: AI Identity DNA
# ------------------------------------------------------------------------------
class IdentityDNARequest(BaseModel):
    personality_traits: List[str] = Field(..., min_length=1, max_length=10)
    preferred_colors: List[str] = Field(..., min_length=1, max_length=10)
    liked_aesthetics: List[str] = Field(..., min_length=1, max_length=10)
    inspirations: List[str] = Field(..., min_length=1, max_length=10)
    desired_identity: str = Field(..., min_length=2, max_length=240)
    creative_interests: List[str] = Field(..., min_length=1, max_length=10)
    custom_note: str = Field(default="", max_length=500)
    save_to_universe: bool = True


class IdentityDNAOutput(BaseModel):
    creative_personality_summary: str
    aesthetic_identity: str
    color_palette: List[ColorSwatch]
    typography: TypographyPair
    creative_style_description: str
    personal_tagline: str
    social_bio_suggestions: List[str]
    design_recommendations: List[str]
    non_diagnostic_note: str = (
        "This creative reflection is an artistic inspiration guide, not a scientific or psychological assessment."
    )


class IdentityDNAResponse(BaseModel):
    id: Optional[int] = None
    saved_creation_id: Optional[int] = None
    title: str
    ai_mode: str
    provider_name: str
    demo_notice: Optional[str] = None
    result: IdentityDNAOutput
    created_at: datetime


# ------------------------------------------------------------------------------
# Feature 2: Brand in a Minute
# ------------------------------------------------------------------------------
class BrandStudioRequest(BaseModel):
    brand_name: str = Field(..., min_length=2, max_length=100)
    industry: str = Field(..., min_length=2, max_length=100)
    brand_personality: List[str] = Field(..., min_length=1, max_length=8)
    preferred_colors: List[str] = Field(..., min_length=1, max_length=8)
    target_audience: str = Field(..., min_length=2, max_length=250)
    design_preferences: str = Field(..., min_length=2, max_length=350)
    logo_style: str = Field(default="monogram", max_length=40)  # monogram | emblem | geometric | wordmark
    save_to_universe: bool = True


class BrandStudioOutput(BaseModel):
    brand_identity_concept: str
    logo_direction: str
    color_palette: List[ColorSwatch]
    typography: TypographyPair
    brand_tagline: str
    instagram_bio: str
    brand_description: str
    social_media_suggestions: List[str]


class BrandStudioResponse(BaseModel):
    id: Optional[int] = None
    saved_creation_id: Optional[int] = None
    brand_name: str
    industry: str
    logo_svg: str
    logo_image_url: str = ""
    ai_mode: str
    provider_name: str
    demo_notice: Optional[str] = None
    result: BrandStudioOutput
    created_at: datetime


# ------------------------------------------------------------------------------
# Feature 3: Dream to Design
# ------------------------------------------------------------------------------
class DreamToDesignRequest(BaseModel):
    idea_prompt: str = Field(..., min_length=8, max_length=1200)
    medium: str = Field(default="Digital Experience", max_length=80)
    mood_preference: str = Field(default="Refined Editorial", max_length=80)
    save_to_universe: bool = True


class DreamToDesignOutput(BaseModel):
    title: str
    design_concept: str
    moodboard_description: str
    color_palette: List[ColorSwatch]
    typography: TypographyPair
    layout_recommendations: List[str]
    visual_direction: str


class DreamToDesignResponse(BaseModel):
    id: Optional[int] = None
    saved_creation_id: Optional[int] = None
    moodboard_svg: str
    generated_image_url: str = ""
    ai_mode: str
    provider_name: str
    demo_notice: Optional[str] = None
    result: DreamToDesignOutput
    created_at: datetime


# ------------------------------------------------------------------------------
# Feature 4: Reality Glow-Up
# ------------------------------------------------------------------------------
class RealityGlowUpRequest(BaseModel):
    uploaded_file_id: int
    project_title: str = Field(default="Design Glow-Up", min_length=2, max_length=140)
    project_goal: str = Field(default="Elevate visual clarity and luxury balance", max_length=400)
    save_to_universe: bool = True


class RealityGlowUpOutput(BaseModel):
    analysis_summary: str
    visual_weaknesses: List[str]
    suggested_improvements: List[str]
    color_palette: List[ColorSwatch]
    typography: TypographyPair
    layout_improvements: List[str]
    improved_design_concept: str
    visual_direction: str


class RealityGlowUpResponse(BaseModel):
    id: Optional[int] = None
    saved_creation_id: Optional[int] = None
    uploaded_file_id: int
    original_image_url: str
    improved_preview_svg: str
    ai_mode: str
    provider_name: str
    demo_notice: Optional[str] = None
    result: RealityGlowUpOutput
    created_at: datetime


# ------------------------------------------------------------------------------
# Feature 5: Pixora Universe (Workspace)
# ------------------------------------------------------------------------------
class SavedCreationSummary(BaseModel):
    id: int
    project_type: str
    project_id: int
    title: str
    subtitle: str
    folder_name: str
    tags: List[str]
    preview_colors: List[str]
    download_count: int
    last_downloaded_at: Optional[datetime] = None
    is_favorite: bool
    created_at: datetime
    updated_at: datetime


class SavedCreationUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=180)
    folder_name: Optional[str] = Field(None, min_length=1, max_length=80)
    tags: Optional[List[str]] = Field(None, max_length=10)
    is_favorite: Optional[bool] = None


class SavedCreationDetail(BaseModel):
    summary: SavedCreationSummary
    payload: Dict[str, Any]


class DownloadRecordRequest(BaseModel):
    format_name: str = Field(default="json", pattern=r"^(json|svg|html)$")


# ------------------------------------------------------------------------------
# Feature 6: Community Gallery
# ------------------------------------------------------------------------------
class CommunityPublishRequest(BaseModel):
    saved_creation_id: int
    title: str = Field(..., min_length=3, max_length=180)
    caption: str = Field(..., min_length=5, max_length=800)
    category: str = Field(
        ...,
        pattern=r"^(Identity DNA|Brand Studio|Dream to Design|Reality Glow-Up)$",
    )
    consent_confirmed: bool

    @field_validator("consent_confirmed")
    @classmethod
    def must_confirm_consent(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Explicit user permission is required before publishing publicly.")
        return v


class CommunityAuthor(BaseModel):
    id: int
    username: str
    full_name: str
    bio: str
    avatar_color: str


class CommunityPostPublic(BaseModel):
    id: int
    title: str
    caption: str
    category: str
    preview_payload: Dict[str, Any]
    preview_svg: str
    is_featured: bool
    likes_count: int
    favorites_count: int
    liked_by_me: bool = False
    favorited_by_me: bool = False
    author: CommunityAuthor
    created_at: datetime


class CommunityReportRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=100)
    details: str = Field(default="", max_length=500)
