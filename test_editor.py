"""Tests for Design Editor project persistence, premium gating, PNG/PDF/SVG exports."""

from __future__ import annotations

from tests.test_auth import register_and_login


def test_design_editor_save_update_and_exports(client):
    token_a, _ = register_and_login(client, "ed_a@example.com", "ed_a", "Editor A")
    token_b, _ = register_and_login(client, "ed_b@example.com", "ed_b", "Editor B")
    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # Free template can be used to create a project
    free_tpl = client.get("/api/marketplace/templates?pricing=free&limit=1").json()["items"][0]

    create_res = client.post(
        "/api/editor/projects",
        headers=headers_a,
        json={
            "title": "Atelier Poster",
            "project_type": "design",
            "template_id": free_tpl["id"],
            "canvas_width": 800,
            "canvas_height": 1000,
            "background_color": "#FAF8F4",
            "elements": [
                {"type": "rect", "x": 40, "y": 40, "width": 720, "height": 920, "fill": "#FFFFFF", "stroke": "#C5A46D", "strokeWidth": 2, "rx": 14},
                {"type": "circle", "x": 400, "y": 300, "radius": 60, "fill": "#C5A46D", "opacity": 40},
                {"type": "text", "x": 400, "y": 520, "text": "PIXORA STUDIO", "fontFamily": "Playfair Display", "fontSize": 36, "fill": "#302C27", "textAlign": "center"},
            ],
        },
    )
    assert create_res.status_code == 201, create_res.text
    proj = create_res.json()
    pid = proj["id"]
    assert "<svg" in proj["preview_svg"]

    # Owner isolation check
    assert client.get(f"/api/editor/projects/{pid}", headers=headers_b).status_code == 404

    # Export PNG, PDF, SVG
    png_res = client.get(f"/api/editor/projects/{pid}/export?format=png", headers=headers_a)
    assert png_res.status_code == 200
    assert png_res.content[:4] == b"\x89PNG"

    pdf_res = client.get(f"/api/editor/projects/{pid}/export?format=pdf", headers=headers_a)
    assert pdf_res.status_code == 200
    assert pdf_res.content[:4] == b"%PDF"

    svg_res = client.get(f"/api/editor/projects/{pid}/export?format=svg", headers=headers_a)
    assert svg_res.status_code == 200
    assert "<svg" in svg_res.text

    # Unpurchased premium template blocked from creating/customizing project
    prem_tpl = client.get("/api/marketplace/templates?pricing=premium&limit=1").json()["items"][0]
    blocked = client.post(
        "/api/editor/projects",
        headers=headers_a,
        json={
            "title": "Blocked Premium",
            "project_type": "design",
            "template_id": prem_tpl["id"],
            "elements": [],
        },
    )
    assert blocked.status_code == 402
