"""Tests for Template Marketplace, 16 categories, previews, favorites, and Dashboard overview."""

from __future__ import annotations

from backend.services.template_seed import seed_marketplace_catalog
from tests.conftest import client as _client  # noqa: F401
from tests.test_auth import register_and_login


def test_marketplace_catalog_seeded_and_searchable(client):
    # Ensure lifespan/seed populated 18 categories and 100+ templates
    cats_res = client.get("/api/marketplace/categories")
    assert cats_res.status_code == 200
    cats = cats_res.json()
    assert len(cats) >= 16
    assert all(c["template_count"] >= 3 for c in cats)

    tpls_res = client.get("/api/marketplace/templates?limit=150")
    assert tpls_res.status_code == 200
    data = tpls_res.json()
    assert data["total"] >= 100
    assert len(data["items"]) >= 100

    # Filter by category & free pricing
    resume_res = client.get("/api/marketplace/templates?category=resume-cv&pricing=free")
    assert resume_res.status_code == 200
    assert len(resume_res.json()["items"]) >= 1
    assert all(not item["is_premium"] for item in resume_res.json()["items"])

    # Search
    ayur_res = client.get("/api/marketplace/templates?search=Ayurveda")
    assert ayur_res.status_code == 200
    assert any("Ayurveda" in i["title"] for i in ayur_res.json()["items"])

    # SVG preview endpoint works
    first = data["items"][0]
    svg_res = client.get(f"/api/marketplace/templates/{first['slug']}/preview.svg")
    assert svg_res.status_code == 200
    assert "image/svg+xml" in svg_res.headers["content-type"]
    assert "<svg" in svg_res.text


def test_marketplace_favorites_and_dashboard_overview(client):
    token, user = register_and_login(client, "mkt@example.com", "mkt_user", "Mkt User")
    headers = {"Authorization": f"Bearer {token}"}

    tpls = client.get("/api/marketplace/templates?limit=5").json()["items"]
    tid = tpls[0]["id"]

    fav = client.post(f"/api/marketplace/templates/{tid}/favorite", headers=headers)
    assert fav.status_code == 200
    assert fav.json()["favorited"] is True

    my_favs = client.get("/api/marketplace/favorites", headers=headers)
    assert my_favs.status_code == 200
    assert any(t["id"] == tid for t in my_favs.json())

    # Premium template detail locks full canvas_schema when unpurchased
    prem_list = client.get("/api/marketplace/templates?pricing=premium&limit=5").json()["items"]
    assert len(prem_list) >= 1
    prem_detail = client.get(f"/api/marketplace/templates/{prem_list[0]['id']}", headers=headers).json()
    assert prem_detail["has_access"] is False
    assert prem_detail["canvas_schema"].get("locked") is True

    # Dashboard overview returns private workspace data
    dash = client.get("/api/dashboard/overview", headers=headers)
    assert dash.status_code == 200
    djson = dash.json()
    assert djson["user"]["username"] == "mkt_user"
    assert djson["stats"]["favorites_count"] == 1

    # Logout endpoint returns clean 200 JSON
    logout_res = client.post("/api/auth/logout", headers=headers)
    assert logout_res.status_code == 200
