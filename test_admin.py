"""Tests for Admin Dashboard RBAC, template management, revenue CSV/PDF reports, password reset, and SEO."""

from __future__ import annotations

import io
from PIL import Image

from backend.models import User
from tests.test_auth import register_and_login


def _make_png() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (100, 100), color=(250, 248, 244)).save(buf, format="PNG")
    return buf.getvalue()


def test_admin_rbac_templates_reports_and_settings(client):
    user_token, _ = register_and_login(client, "norm@example.com", "norm_user", "Normal User")
    admin_token, admin_user = register_and_login(client, "owner@pixora.in", "pixora_owner", "PIXORA Owner")

    # Promote owner in test DB via dependency override
    from backend.database import get_db
    from backend.main import app

    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    try:
        u = db.query(User).filter(User.id == admin_user["id"]).first()
        u.role = "admin"
        db.commit()
    finally:
        try:
            next(db_gen)
        except StopIteration:
            pass

    # Regular user is strictly forbidden (403)
    assert client.get("/api/admin/overview", headers={"Authorization": f"Bearer {user_token}"}).status_code == 403

    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    ov = client.get("/api/admin/overview", headers=admin_headers)
    assert ov.status_code == 200
    assert ov.json()["templates_count"] >= 100

    # Upload new template with preview image
    cats = client.get("/api/marketplace/categories").json()
    up = client.post(
        "/api/admin/templates",
        headers=admin_headers,
        data={
            "title": "Royal Udaipur Wedding Card",
            "category_id": str(cats[0]["id"]),
            "description": "Custom gold foil invitation",
            "is_premium": "true",
            "price_inr": "599",
            "collection_name": "Wedding & Celebrations",
            "template_type": "design",
            "is_featured": "true",
        },
        files={"preview_image": ("card.png", _make_png(), "image/png")},
    )
    assert up.status_code == 201, up.text
    tid = up.json()["id"]
    assert up.json()["price_inr"] == 599

    # Update price
    upd = client.patch(f"/api/admin/templates/{tid}", headers=admin_headers, json={"price_inr": 699})
    assert upd.status_code == 200
    assert upd.json()["price_inr"] == 699

    # Export CSV & PDF revenue reports
    csv_res = client.get("/api/admin/reports/revenue.csv", headers=admin_headers)
    assert csv_res.status_code == 200
    assert "Order ID" in csv_res.text

    pdf_res = client.get("/api/admin/reports/revenue.pdf", headers=admin_headers)
    assert pdf_res.status_code == 200
    assert pdf_res.content[:4] == b"%PDF"

    # Settings update
    set_res = client.put("/api/admin/settings", headers=admin_headers, json={"pro_pass_price_inr": 1199})
    assert set_res.status_code == 200


def test_password_reset_google_status_support_assets_and_seo(client):
    register_and_login(client, "reset@example.com", "reset_u", "Reset User")

    fp = client.post("/api/auth/forgot-password", json={"email": "reset@example.com"})
    assert fp.status_code == 200
    tok = fp.json()["dev_reset_token"]

    rp = client.post("/api/auth/reset-password", json={"token": tok, "new_password": "NewStrongPassword99"})
    assert rp.status_code == 200

    login = client.post("/api/auth/login", json={"identifier": "reset@example.com", "password": "NewStrongPassword99"})
    assert login.status_code == 200

    # Google OAuth honest unconfigured status
    gs = client.get("/api/auth/google/status").json()
    assert gs["configured"] is False
    assert client.get("/api/auth/google/login").status_code == 503

    # Support contact & media library & SEO
    sup = client.post(
        "/api/support/contact",
        json={"name": "Aarav", "email": "aarav@example.com", "subject": "Custom Wedding Card", "message": "Can I order a custom Gujarati wedding invite?"},
    )
    assert sup.status_code == 201

    lib = client.get("/api/assets/library?q=wedding")
    assert lib.status_code == 200
    assert len(lib.json()["vector_assets"]) >= 4

    assert client.get("/robots.txt").status_code == 200
    assert "urlset" in client.get("/sitemap.xml").text
