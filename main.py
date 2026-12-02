"""PIXORA FastAPI Main Application Entrypoint."""

from __future__ import annotations

import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.auth import hash_password
from backend.config import BASE_DIR, settings
from backend.database import SessionLocal, init_db
from backend.models import CommunityPost, User
from backend.routes import (
    admin_routes,
    ai_routes,
    assets_routes,
    auth_routes,
    dashboard_routes,
    editor_routes,
    gallery_routes,
    marketplace_routes,
    payment_routes,
    resume_routes,
    universe_routes,
    upload_routes,
    user_routes,
    website_routes,
)
from backend.schemas import ColorSwatch
from backend.services.svg_brand_service import generate_brand_logo_svg, generate_moodboard_svg
from backend.services.template_seed import seed_marketplace_catalog

logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("pixora")

FRONTEND_DIR = BASE_DIR / "frontend"


def _seed_sample_gallery() -> None:
    """Seed clearly labelled sample community posts on first run so the gallery isn't empty."""
    db = SessionLocal()
    try:
        if db.query(CommunityPost).count() > 0:
            return

        demo_creator = db.query(User).filter(User.username == "pixora_atelier").first()
        if not demo_creator:
            demo_creator = User(
                email="atelier@pixora.sample",
                username="pixora_atelier",
                full_name="PIXORA Editorial Atelier (Sample)",
                hashed_password=hash_password("PixoraSampleAtelier!2026"),
                bio="Curated sample creations demonstrating PIXORA's editorial aesthetic.",
                avatar_color="#C5A46D",
                is_public_profile=True,
            )
            db.add(demo_creator)
            db.flush()

        gold_palette = [
            ColorSwatch(name="Alabaster", hex="#FAF8F4", role="Base"),
            ColorSwatch(name="Linen", hex="#F2EDE4", role="Surface"),
            ColorSwatch(name="Champagne", hex="#C5A46D", role="Accent"),
            ColorSwatch(name="Soft Sand", hex="#E8DDCE", role="Neutral"),
            ColorSwatch(name="Charcoal", hex="#302C27", role="Ink"),
        ]
        sage_palette = [
            ColorSwatch(name="Porcelain", hex="#F8F9F6", role="Base"),
            ColorSwatch(name="Sage Mist", hex="#ECEFE8", role="Surface"),
            ColorSwatch(name="Olive", hex="#6B7F6E", role="Accent"),
            ColorSwatch(name="Eucalyptus", hex="#D7DFD4", role="Neutral"),
            ColorSwatch(name="Deep Moss", hex="#2A332C", role="Ink"),
        ]
        rose_palette = [
            ColorSwatch(name="Blush Cream", hex="#FBF7F5", role="Base"),
            ColorSwatch(name="Silk Petal", hex="#F3EAE6", role="Surface"),
            ColorSwatch(name="Terracotta", hex="#B97B6E", role="Accent"),
            ColorSwatch(name="Cashmere", hex="#E9D8D2", role="Neutral"),
            ColorSwatch(name="Cocoa Ink", hex="#342826", role="Ink"),
        ]

        samples = [
            CommunityPost(
                user_id=demo_creator.id,
                title="Solstice Botanicals — Brand Kit (Sample)",
                caption="Warm linen minimalism and serif elegance tailored for an artisanal skincare studio.",
                category="Brand Studio",
                preview_payload_json=json.dumps({
                    "colors": [c.hex for c in sage_palette],
                    "tagline": "Quiet rituals crafted from earth and light.",
                    "aesthetic_identity": "Solstice Botanicals",
                    "typography": {"heading_font": "Playfair Display", "body_font": "Inter"},
                    "concept_excerpt": "Botanical poise meets modern apothecary clarity with soft eucalyptus neutrals.",
                    "ai_mode": "sample",
                }),
                preview_svg=generate_brand_logo_svg("Solstice", "Quiet rituals in light", sage_palette, "emblem"),
                consent_confirmed=True,
                is_featured=True,
                likes_count=28,
                favorites_count=14,
            ),
            CommunityPost(
                user_id=demo_creator.id,
                title="The Quiet Editorialist — Identity DNA (Sample)",
                caption="A calm creative archetype blending literary warmth, cream parchment, and champagne accents.",
                category="Identity DNA",
                preview_payload_json=json.dumps({
                    "colors": [c.hex for c in gold_palette],
                    "tagline": "Designing calm digital spaces with intentional craft.",
                    "aesthetic_identity": "The Quiet Editorialist",
                    "typography": {"heading_font": "Playfair Display", "body_font": "Poppins"},
                    "concept_excerpt": "Editorial restraint, generous negative space, and timeless tactile typography.",
                    "ai_mode": "sample",
                }),
                preview_svg=generate_moodboard_svg("Quiet Editorialist", gold_palette, "Playfair Display", "Poppins"),
                consent_confirmed=True,
                is_featured=True,
                likes_count=34,
                favorites_count=19,
            ),
            CommunityPost(
                user_id=demo_creator.id,
                title="Sunlit Ceramic Studio — Dream to Design (Sample)",
                caption="Natural-language prompt transformed into a warm terracotta & travertine digital moodboard.",
                category="Dream to Design",
                preview_payload_json=json.dumps({
                    "colors": [c.hex for c in rose_palette],
                    "tagline": "Tactile clay forms bathed in morning light.",
                    "aesthetic_identity": "Sunlit Ceramic Studio",
                    "typography": {"heading_font": "Cormorant Garamond", "body_font": "Inter"},
                    "concept_excerpt": "Asymmetric gallery framing with breathable parchment margins and subtle rose accents.",
                    "ai_mode": "sample",
                }),
                preview_svg=generate_moodboard_svg("Sunlit Ceramic Studio", rose_palette, "Cormorant Garamond", "Inter"),
                consent_confirmed=True,
                is_featured=True,
                likes_count=21,
                favorites_count=11,
            ),
            CommunityPost(
                user_id=demo_creator.id,
                title="Vela Architecture — Monogram Identity (Sample)",
                caption="Geometric 4-tile mark paired with high-contrast charcoal & champagne gold proportions.",
                category="Brand Studio",
                preview_payload_json=json.dumps({
                    "colors": [c.hex for c in gold_palette],
                    "tagline": "Spaces shaped by stillness and proportion.",
                    "aesthetic_identity": "Vela Studio",
                    "typography": {"heading_font": "DM Serif Display", "body_font": "Inter"},
                    "concept_excerpt": "Architectural precision softened by warm cream paper backgrounds.",
                    "ai_mode": "sample",
                }),
                preview_svg=generate_brand_logo_svg("Vela Studio", "Spaces in stillness", gold_palette, "geometric"),
                consent_confirmed=True,
                is_featured=False,
                likes_count=17,
                favorites_count=8,
            ),
        ]
        db.add_all(samples)
        db.commit()
    except Exception as exc:
        logger.warning("Sample gallery seed skipped: %s", exc)
        db.rollback()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    settings.generated_path.mkdir(parents=True, exist_ok=True)
    _seed_sample_gallery()
    db = SessionLocal()
    try:
        seed_marketplace_catalog(db)
        if settings.ADMIN_BOOTSTRAP_EMAIL.strip() and settings.ADMIN_BOOTSTRAP_PASSWORD.strip():
            admin_email = settings.ADMIN_BOOTSTRAP_EMAIL.strip().lower()
            existing_admin = db.query(User).filter(User.email == admin_email).first()
            if not existing_admin:
                db.add(
                    User(
                        email=admin_email,
                        username="pixora_admin",
                        full_name="PIXORA Administrator",
                        hashed_password=hash_password(settings.ADMIN_BOOTSTRAP_PASSWORD.strip()),
                        bio="PIXORA Platform Administrator",
                        avatar_color="#302C27",
                        role="admin",
                        is_premium_member=True,
                    )
                )
                db.commit()
    finally:
        db.close()
    logger.info("PIXORA started (AI provider mode: %s)", settings.resolved_ai_provider())
    yield


app = FastAPI(
    title="PIXORA — The AI Creative Universe API",
    description="Luxury-light AI creative platform backend built with FastAPI & SQLAlchemy.",
    version="1.0.0",
    lifespan=lifespan,
)

# Strict CORS (supports both same-origin FastAPI serving and separate local frontend servers)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


# Register API routers
app.include_router(auth_routes.router)
app.include_router(user_routes.router)
app.include_router(upload_routes.router)
app.include_router(ai_routes.router)
app.include_router(universe_routes.router)
app.include_router(gallery_routes.router)
app.include_router(marketplace_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(editor_routes.router)
app.include_router(resume_routes.router)
app.include_router(website_routes.router)
app.include_router(payment_routes.router)
app.include_router(admin_routes.router)
app.include_router(assets_routes.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "ai_provider": settings.resolved_ai_provider()}


@app.get("/robots.txt")
def robots_txt():
    body = f"User-agent: *\nAllow: /\nDisallow: /api/admin/\nSitemap: {settings.APP_BASE_URL.rstrip('/')}/sitemap.xml\n"
    return Response(content=body, media_type="text/plain")


@app.get("/sitemap.xml")
def sitemap_xml():
    base = settings.APP_BASE_URL.rstrip("/")
    pages = ["/", "/marketplace.html", "/editor.html", "/resume-builder.html", "/website-builder.html", "/3d-studio.html", "/studio.html", "/ai-creative-studio.html", "/gallery.html", "/pricing.html", "/support.html", "/about.html"]
    urls = "".join(f"<url><loc>{base}{p}</loc></url>" for p in pages)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
    return Response(content=xml, media_type="application/xml")


@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    if exc.status_code == 404 and (FRONTEND_DIR / "404.html").exists():
        return FileResponse(str(FRONTEND_DIR / "404.html"), status_code=404)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


# Mount frontend static assets & HTML pages cleanly
if FRONTEND_DIR.exists():
    for sub in ("css", "js", "assets"):
        sub_path = FRONTEND_DIR / sub
        if sub_path.exists():
            app.mount(f"/{sub}", StaticFiles(directory=str(sub_path)), name=sub)

    @app.get("/")
    def serve_index():
        return FileResponse(str(FRONTEND_DIR / "index.html"))

    @app.get("/{page_name}")
    def serve_html_page(page_name: str):
        safe_name = Path(page_name).name
        if not safe_name.endswith(".html"):
            candidate = FRONTEND_DIR / f"{safe_name}.html"
        else:
            candidate = FRONTEND_DIR / safe_name
        if candidate.exists() and candidate.is_file():
            return FileResponse(str(candidate))
        not_found = FRONTEND_DIR / "404.html"
        if not_found.exists():
            return FileResponse(str(not_found), status_code=404)
        return JSONResponse(status_code=404, content={"detail": "Page not found."})
