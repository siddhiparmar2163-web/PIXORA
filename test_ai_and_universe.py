"""Tests for AI Studio endpoints (Demo Mode transparency) and Pixora Universe isolation."""

from __future__ import annotations

from tests.test_auth import register_and_login


def test_ai_status_honest_demo_mode(client):
    res = client.get("/api/ai/status")
    assert res.status_code == 200
    body = res.json()
    assert body["ai_mode"] == "demo"
    assert "Demo Mode" in body["message"]


def test_identity_brand_dream_and_universe_isolation(client):
    token_a, _ = register_and_login(client, "a@example.com", "user_a", "User A")
    token_b, _ = register_and_login(client, "b@example.com", "user_b", "User B")
    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 1. Identity DNA
    id_res = client.post(
        "/api/ai/identity-dna",
        headers=headers_a,
        json={
            "personality_traits": ["Intentional", "Calm"],
            "preferred_colors": ["Cream & Champagne Gold"],
            "liked_aesthetics": ["Luxury Editorial"],
            "inspirations": ["Architecture & Light"],
            "desired_identity": "Minimalist Design Director",
            "creative_interests": ["Personal Branding"],
            "save_to_universe": True,
        },
    )
    assert id_res.status_code == 200, id_res.text
    id_data = id_res.json()
    assert id_data["ai_mode"] == "demo"
    assert id_data["demo_notice"] is not None
    assert len(id_data["result"]["color_palette"]) == 5

    # 2. Brand Studio
    brand_res = client.post(
        "/api/ai/brand-studio",
        headers=headers_a,
        json={
            "brand_name": "Atelier Lumiere",
            "industry": "Architecture",
            "brand_personality": ["Refined"],
            "preferred_colors": ["Champagne & Cream"],
            "target_audience": "Boutique homeowners",
            "design_preferences": "Quiet editorial luxury",
            "logo_style": "monogram",
            "save_to_universe": True,
        },
    )
    assert brand_res.status_code == 200, brand_res.text
    assert "<svg" in brand_res.json()["logo_svg"]

    # 3. Dream to Design
    dream_res = client.post(
        "/api/ai/dream-to-design",
        headers=headers_a,
        json={
            "idea_prompt": "I want a luxury cream and gold personal workspace.",
            "medium": "Digital Workspace / Web",
            "mood_preference": "Luxury Minimalism",
            "save_to_universe": True,
        },
    )
    assert dream_res.status_code == 200, dream_res.text
    assert "<svg" in dream_res.json()["moodboard_svg"]

    # User A sees 3 creations; User B sees 0 (strict privacy isolation)
    list_a = client.get("/api/universe/creations", headers=headers_a).json()
    list_b = client.get("/api/universe/creations", headers=headers_b).json()
    assert len(list_a) == 3
    assert len(list_b) == 0

    # User B cannot access User A's saved creation
    cid = list_a[0]["id"]
    forbidden = client.get(f"/api/universe/creations/{cid}", headers=headers_b)
    assert forbidden.status_code == 404

    # Rename & favorite work for User A
    upd = client.patch(
        f"/api/universe/creations/{cid}",
        headers=headers_a,
        json={"title": "Renamed Concept", "is_favorite": True, "folder_name": "Client Work"},
    )
    assert upd.status_code == 200
    assert upd.json()["title"] == "Renamed Concept"
    assert upd.json()["is_favorite"] is True

    # Delete works for User A
    rem = client.delete(f"/api/universe/creations/{cid}", headers=headers_a)
    assert rem.status_code == 200
