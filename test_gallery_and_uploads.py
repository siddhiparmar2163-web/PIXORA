"""Tests for secure uploads, Reality Glow-Up, explicit consent publishing, and moderation."""

from __future__ import annotations

import io
from PIL import Image

from tests.test_auth import register_and_login


def _make_png_bytes(width=120, height=90) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (width, height), color=(242, 237, 228))
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_upload_validation_glow_up_and_deletion(client):
    token_a, _ = register_and_login(client, "up_a@example.com", "up_a", "Upload A")
    token_b, _ = register_and_login(client, "up_b@example.com", "up_b", "Upload B")
    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # Reject non-image payload
    bad = client.post(
        "/api/uploads",
        headers=headers_a,
        files={"file": ("malware.exe", b"not-an-image", "application/octet-stream")},
    )
    assert bad.status_code == 400

    # Accept valid PNG
    good = client.post(
        "/api/uploads",
        headers=headers_a,
        files={"file": ("poster.png", _make_png_bytes(), "image/png")},
    )
    assert good.status_code == 201, good.text
    file_id = good.json()["id"]

    # Owner can view; other user cannot
    assert client.get(f"/api/uploads/{file_id}", headers=headers_a).status_code == 200
    assert client.get(f"/api/uploads/{file_id}", headers=headers_b).status_code == 403

    # Run Reality Glow-Up
    glow = client.post(
        "/api/ai/reality-glow-up",
        headers=headers_a,
        json={
            "uploaded_file_id": file_id,
            "project_title": "Poster Glow-Up",
            "project_goal": "Improve spacing and hierarchy",
            "save_to_universe": True,
        },
    )
    assert glow.status_code == 200, glow.text
    assert len(glow.json()["result"]["suggested_improvements"]) >= 3

    # Owner can delete uploaded file
    del_res = client.delete(f"/api/uploads/{file_id}", headers=headers_a)
    assert del_res.status_code == 200


def test_gallery_consent_and_interactions(client):
    token, _ = register_and_login(client, "pub@example.com", "pub_user", "Pub User")
    headers = {"Authorization": f"Bearer {token}"}

    brand = client.post(
        "/api/ai/brand-studio",
        headers=headers,
        json={
            "brand_name": "Linen Note",
            "industry": "Stationery",
            "brand_personality": ["Warm"],
            "preferred_colors": ["Cream"],
            "target_audience": "Writers",
            "design_preferences": "Minimalist",
            "save_to_universe": True,
        },
    ).json()

    saved_id = brand["saved_creation_id"]

    # Must fail without explicit consent
    no_consent = client.post(
        "/api/gallery/publish",
        headers=headers,
        json={
            "saved_creation_id": saved_id,
            "title": "Linen Note Brand",
            "caption": "Soft paper stationery aesthetic",
            "category": "Brand Studio",
            "consent_confirmed": False,
        },
    )
    assert no_consent.status_code == 422

    # Succeeds with explicit consent
    pub = client.post(
        "/api/gallery/publish",
        headers=headers,
        json={
            "saved_creation_id": saved_id,
            "title": "Linen Note Brand",
            "caption": "Soft paper stationery aesthetic",
            "category": "Brand Studio",
            "consent_confirmed": True,
        },
    )
    assert pub.status_code == 201, pub.text
    post_id = pub.json()["id"]

    like = client.post(f"/api/gallery/posts/{post_id}/like", headers=headers)
    assert like.status_code == 200
    assert like.json()["liked"] is True

    fav = client.post(f"/api/gallery/posts/{post_id}/favorite", headers=headers)
    assert fav.status_code == 200
    assert fav.json()["favorited"] is True
