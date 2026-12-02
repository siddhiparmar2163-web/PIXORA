"""SQLAlchemy ORM database models for PIXORA."""

from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from backend.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(60), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    bio = Column(Text, default="", nullable=False)
    avatar_color = Column(String(16), default="#C5A46D", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_public_profile = Column(Boolean, default=True, nullable=False)
    analytics_opt_in = Column(Boolean, default=False, nullable=False)
    role = Column(String(20), default="user", nullable=False)  # user | admin
    is_premium_member = Column(Boolean, default=False, nullable=False)
    ai_requests_today = Column(Integer, default=0, nullable=False)
    ai_quota_reset_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    identity_profiles = relationship("IdentityProfile", back_populates="user", cascade="all, delete-orphan")
    brand_projects = relationship("BrandProject", back_populates="user", cascade="all, delete-orphan")
    design_projects = relationship("DesignProject", back_populates="user", cascade="all, delete-orphan")
    uploaded_files = relationship("UploadedFile", back_populates="user", cascade="all, delete-orphan")
    saved_creations = relationship("SavedCreation", back_populates="user", cascade="all, delete-orphan")
    community_posts = relationship("CommunityPost", back_populates="user", cascade="all, delete-orphan")
    likes = relationship("Like", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    download_history = relationship("DownloadHistory", back_populates="user", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="user", cascade="all, delete-orphan")
    purchases = relationship("Purchase", back_populates="user", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="user", cascade="all, delete-orphan")
    template_favorites = relationship("TemplateFavorite", back_populates="user", cascade="all, delete-orphan")
    downloads = relationship("Download", back_populates="user", cascade="all, delete-orphan")
    ai_usages = relationship("AIUsage", back_populates="user", cascade="all, delete-orphan")


class IdentityProfile(Base):
    __tablename__ = "identity_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(180), nullable=False)
    inputs_json = Column(Text, nullable=False)
    summary = Column(Text, nullable=False)
    aesthetic_identity = Column(String(180), nullable=False)
    color_palette_json = Column(Text, nullable=False)
    typography_json = Column(Text, nullable=False)
    style_description = Column(Text, nullable=False)
    tagline = Column(String(240), nullable=False)
    bio_suggestions_json = Column(Text, nullable=False)
    design_recommendations_json = Column(Text, nullable=False)
    ai_mode = Column(String(20), default="demo", nullable=False)
    provider_name = Column(String(60), default="demo", nullable=False)
    is_favorite = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="identity_profiles")


class BrandProject(Base):
    __tablename__ = "brand_projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    brand_name = Column(String(150), nullable=False)
    industry = Column(String(120), nullable=False)
    inputs_json = Column(Text, nullable=False)
    identity_concept = Column(Text, nullable=False)
    logo_direction = Column(Text, nullable=False)
    logo_svg = Column(Text, nullable=False)
    logo_image_url = Column(String(500), default="", nullable=False)
    color_palette_json = Column(Text, nullable=False)
    typography_json = Column(Text, nullable=False)
    tagline = Column(String(240), nullable=False)
    instagram_bio = Column(String(300), nullable=False)
    brand_description = Column(Text, nullable=False)
    social_suggestions_json = Column(Text, nullable=False)
    ai_mode = Column(String(20), default="demo", nullable=False)
    provider_name = Column(String(60), default="demo", nullable=False)
    is_favorite = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="brand_projects")


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), unique=True, nullable=False)
    content_type = Column(String(80), nullable=False)
    file_size = Column(Integer, nullable=False)
    sha256_hash = Column(String(64), nullable=False)
    storage_path = Column(String(500), nullable=False)
    width = Column(Integer, default=0, nullable=False)
    height = Column(Integer, default=0, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="uploaded_files")
    design_projects = relationship("DesignProject", back_populates="uploaded_file")


class DesignProject(Base):
    __tablename__ = "design_projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_type = Column(String(40), nullable=False, index=True)  # dream_to_design | reality_glow_up
    title = Column(String(180), nullable=False)
    prompt_or_notes = Column(Text, nullable=False)
    uploaded_file_id = Column(Integer, ForeignKey("uploaded_files.id", ondelete="SET NULL"), nullable=True)
    design_concept = Column(Text, nullable=False)
    moodboard_description = Column(Text, default="", nullable=False)
    visual_weaknesses_json = Column(Text, default="[]", nullable=False)
    improvements_json = Column(Text, default="[]", nullable=False)
    color_palette_json = Column(Text, nullable=False)
    typography_json = Column(Text, nullable=False)
    layout_recommendations_json = Column(Text, nullable=False)
    visual_direction = Column(Text, nullable=False)
    moodboard_svg = Column(Text, default="", nullable=False)
    generated_image_url = Column(String(500), default="", nullable=False)
    ai_mode = Column(String(20), default="demo", nullable=False)
    provider_name = Column(String(60), default="demo", nullable=False)
    is_favorite = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="design_projects")
    uploaded_file = relationship("UploadedFile", back_populates="design_projects")


class SavedCreation(Base):
    __tablename__ = "saved_creations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_type = Column(String(40), nullable=False, index=True)  # identity | brand | dream | glow_up
    project_id = Column(Integer, nullable=False)
    title = Column(String(180), nullable=False)
    subtitle = Column(String(240), default="", nullable=False)
    folder_name = Column(String(80), default="General", nullable=False, index=True)
    tags_json = Column(Text, default="[]", nullable=False)
    preview_colors_json = Column(Text, default="[]", nullable=False)
    download_count = Column(Integer, default=0, nullable=False)
    last_downloaded_at = Column(DateTime(timezone=True), nullable=True)
    is_favorite = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="saved_creations")
    community_posts = relationship("CommunityPost", back_populates="saved_creation")

    __table_args__ = (
        Index("ix_saved_creations_user_type", "user_id", "project_type"),
    )


class CommunityPost(Base):
    __tablename__ = "community_posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    saved_creation_id = Column(Integer, ForeignKey("saved_creations.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(180), nullable=False)
    caption = Column(Text, nullable=False)
    category = Column(String(60), nullable=False, index=True)  # Identity DNA | Brand Studio | Dream to Design | Reality Glow-Up
    preview_payload_json = Column(Text, nullable=False)
    preview_svg = Column(Text, default="", nullable=False)
    consent_confirmed = Column(Boolean, default=False, nullable=False)
    is_featured = Column(Boolean, default=False, nullable=False, index=True)
    moderation_status = Column(String(30), default="approved", nullable=False, index=True)  # approved | flagged | removed
    report_count = Column(Integer, default=0, nullable=False)
    likes_count = Column(Integer, default=0, nullable=False)
    favorites_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="community_posts")
    saved_creation = relationship("SavedCreation", back_populates="community_posts")
    likes = relationship("Like", back_populates="post", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="post", cascade="all, delete-orphan")
    reports = relationship("ContentReport", back_populates="post", cascade="all, delete-orphan")


class Like(Base):
    __tablename__ = "likes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("community_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="likes")
    post = relationship("CommunityPost", back_populates="likes")

    __table_args__ = (
        UniqueConstraint("user_id", "post_id", name="uq_like_user_post"),
    )


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("community_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="favorites")
    post = relationship("CommunityPost", back_populates="favorites")

    __table_args__ = (
        UniqueConstraint("user_id", "post_id", name="uq_favorite_user_post"),
    )


class ContentReport(Base):
    __tablename__ = "content_reports"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("community_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    reason = Column(String(100), nullable=False)
    details = Column(Text, default="", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    post = relationship("CommunityPost", back_populates="reports")

    __table_args__ = (
        UniqueConstraint("post_id", "reporter_id", name="uq_report_post_user"),
    )


class DownloadHistory(Base):
    __tablename__ = "download_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    saved_creation_id = Column(Integer, ForeignKey("saved_creations.id", ondelete="CASCADE"), nullable=False, index=True)
    format_name = Column(String(30), nullable=False)  # json | svg | html
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="download_history")


# ==============================================================================
# PIXORA Platform Upgrade Models: Marketplace, Editor, Resume, Website, Payments
# ==============================================================================
class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    description = Column(Text, default="", nullable=False)
    icon = Column(String(40), default="✦", nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    templates = relationship("Template", back_populates="category", cascade="all, delete-orphan")


class Template(Base):
    __tablename__ = "templates"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(180), nullable=False)
    slug = Column(String(180), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=False)
    preview_image_url = Column(String(500), default="", nullable=False)
    preview_svg = Column(Text, default="", nullable=False)
    is_premium = Column(Boolean, default=False, nullable=False, index=True)
    price_inr = Column(Integer, default=0, nullable=False)
    collection_name = Column(String(120), default="Editorial Atelier", nullable=False, index=True)
    template_type = Column(String(40), default="design", nullable=False, index=True)  # design | resume | website
    aspect_ratio = Column(String(40), default="800x1000", nullable=False)
    canvas_schema_json = Column(Text, default="{}", nullable=False)
    tags_json = Column(Text, default="[]", nullable=False)
    is_featured = Column(Boolean, default=False, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    popularity_score = Column(Integer, default=0, nullable=False)
    favorites_count = Column(Integer, default=0, nullable=False)
    downloads_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    category = relationship("Category", back_populates="templates")
    favorites = relationship("TemplateFavorite", back_populates="template", cascade="all, delete-orphan")
    purchases = relationship("Purchase", back_populates="template")
    projects = relationship("Project", back_populates="template")


class TemplateFavorite(Base):
    __tablename__ = "template_favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id = Column(Integer, ForeignKey("templates.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="template_favorites")
    template = relationship("Template", back_populates="favorites")

    __table_args__ = (
        UniqueConstraint("user_id", "template_id", name="uq_template_favorite_user"),
    )


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id = Column(Integer, ForeignKey("templates.id", ondelete="SET NULL"), nullable=True, index=True)
    project_type = Column(String(40), default="design", nullable=False, index=True)  # design | resume | website
    title = Column(String(180), nullable=False)
    description = Column(Text, default="", nullable=False)
    canvas_width = Column(Integer, default=800, nullable=False)
    canvas_height = Column(Integer, default=1000, nullable=False)
    background_color = Column(String(30), default="#FAF8F4", nullable=False)
    project_data_json = Column(Text, default="{}", nullable=False)
    preview_svg = Column(Text, default="", nullable=False)
    is_published = Column(Boolean, default=False, nullable=False)
    published_slug = Column(String(160), unique=True, nullable=True, index=True)
    is_favorite = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="projects")
    template = relationship("Template", back_populates="projects")
    elements = relationship(
        "DesignElement",
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="DesignElement.layer_order",
    )


class DesignElement(Base):
    __tablename__ = "design_elements"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    element_type = Column(String(40), nullable=False)  # text | rect | circle | line | icon | image | badge
    layer_order = Column(Integer, default=0, nullable=False)
    x = Column(Integer, default=0, nullable=False)
    y = Column(Integer, default=0, nullable=False)
    width = Column(Integer, default=100, nullable=False)
    height = Column(Integer, default=100, nullable=False)
    rotation = Column(Integer, default=0, nullable=False)
    opacity = Column(Integer, default=100, nullable=False)  # 0..100
    props_json = Column(Text, default="{}", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    project = relationship("Project", back_populates="elements")


class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id = Column(Integer, ForeignKey("templates.id", ondelete="SET NULL"), nullable=True, index=True)
    item_type = Column(String(40), default="template", nullable=False)  # template | pro_pass
    item_title = Column(String(200), nullable=False)
    amount_inr = Column(Integer, nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    status = Column(String(30), default="pending", nullable=False, index=True)  # pending | paid | failed | refunded
    razorpay_order_id = Column(String(120), unique=True, nullable=False, index=True)
    access_granted = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="purchases")
    template = relationship("Template", back_populates="purchases")
    payments = relationship("Payment", back_populates="purchase", cascade="all, delete-orphan")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    purchase_id = Column(Integer, ForeignKey("purchases.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    razorpay_order_id = Column(String(120), nullable=False, index=True)
    razorpay_payment_id = Column(String(120), default="", nullable=False, index=True)
    razorpay_signature = Column(String(255), default="", nullable=False)
    amount_paise = Column(Integer, nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    status = Column(String(30), default="created", nullable=False, index=True)  # created | captured | verified | failed | refunded
    method = Column(String(40), default="", nullable=False)
    webhook_verified = Column(Boolean, default=False, nullable=False)
    refund_status = Column(String(30), default="none", nullable=False)  # none | requested | processed
    refund_id = Column(String(120), default="", nullable=False)
    raw_payload_json = Column(Text, default="{}", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    purchase = relationship("Purchase", back_populates="payments")
    user = relationship("User", back_populates="payments")


class Download(Base):
    __tablename__ = "downloads"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id = Column(Integer, ForeignKey("templates.id", ondelete="SET NULL"), nullable=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True)
    item_title = Column(String(200), nullable=False)
    format_name = Column(String(30), nullable=False)  # png | pdf | svg | html | json
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="downloads")


class AIUsage(Base):
    __tablename__ = "ai_usages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    tool_name = Column(String(60), nullable=False, index=True)
    ai_mode = Column(String(20), default="demo", nullable=False)
    provider_name = Column(String(60), default="demo", nullable=False)
    prompt_excerpt = Column(String(280), default="", nullable=False)
    tokens_estimate = Column(Integer, default=0, nullable=False)
    status = Column(String(30), default="success", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="ai_usages")


class AdminActivityLog(Base):
    __tablename__ = "admin_activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    admin_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(120), nullable=False)
    target = Column(String(180), default="", nullable=False)
    details = Column(Text, default="", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class PlatformSetting(Base):
    __tablename__ = "platform_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(80), unique=True, nullable=False, index=True)
    value = Column(Text, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = Column(String(128), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SupportMessage(Base):
    __tablename__ = "support_messages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), nullable=False)
    subject = Column(String(180), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(30), default="open", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
