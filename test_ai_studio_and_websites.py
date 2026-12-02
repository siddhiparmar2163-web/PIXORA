"""Tests for 8 AI Creative Studio tools and AI Website Builder generation/publishing."""

from __future__ import annotations

from tests.test_auth import register_and_login


def test_creative_studio_tools_and_ai_usage_logging(client):
    token, _ = register_and_login(client, "ai8@example.com", "ai8_user", "AI User")
    headers = {"Authorization": f"Bearer {token}"}

    for tool in ("logo_concept", "poster_creator", "social_post", "presentation", "product_ad"):
        res = client.post(
            "/api/ai/creative-tool",
            headers=headers,
            json={
                "tool": tool,
                "prompt": "Minimalist ivory and champagne gold botanical skincare launch",
                "brand_or_topic": "Veda Botanics",
                "tone": "Refined Editorial",
            },
        )
        assert res.status_code == 200, res.text
        data = res.json()
        assert data["ai_mode"] == "demo"
        assert len(data["result"]["palette"]) == 5
        assert "<svg" in data["result"]["preview_svg"]
        assert "elements" in data["result"]["canvas_schema"]

    dash = client.get("/api/dashboard/overview", headers=headers).json()
    assert len(dash["ai_usages"]) >= 5


def test_website_builder_generate_save_publish_and_download(client):
    token, _ = register_and_login(client, "web@example.com", "web_user", "Web User")
    headers = {"Authorization": f"Bearer {token}"}

    gen = client.post(
        "/api/websites/generate",
        headers=headers,
        json={
            "prompt": "Create a premium website for an Ayurvedic business with cream and green colors.",
            "site_type": "Business Website",
            "brand_name": "Prana Ayurveda",
        },
    )
    assert gen.status_code == 200, gen.text
    gdata = gen.json()
    assert gdata["ai_mode"] == "demo"
    assert "<!DOCTYPE html>" in gdata["html_code"]
    assert "Prana Ayurveda" in gdata["html_code"]

    save = client.post(
        "/api/websites/projects",
        headers=headers,
        json={"title": "Prana Ayurveda", "blueprint": gdata["blueprint"]},
    )
    assert save.status_code == 201
    pid = save.json()["id"]

    pub = client.post(f"/api/websites/projects/{pid}/publish", headers=headers)
    assert pub.status_code == 200
    pub_url = pub.json()["public_url"]
    assert pub_url.startswith("/sites/")

    live = client.get(pub_url)
    assert live.status_code == 200
    assert "Prana Ayurveda" in live.text

    dl = client.get(f"/api/websites/projects/{pid}/download", headers=headers)
    assert dl.status_code == 200
    assert "<!DOCTYPE html>" in dl.text
