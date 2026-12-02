"""Tests for Resume Builder, AI writing assist, PDF generation, and premium paywall."""

from __future__ import annotations

from tests.test_auth import register_and_login


def test_resume_templates_ai_assist_save_and_pdf_export(client):
    token, _ = register_and_login(client, "res@example.com", "res_user", "Resume User")
    headers = {"Authorization": f"Bearer {token}"}

    tpls = client.get("/api/resumes/templates").json()
    assert len(tpls) >= 4
    free_tpl = next(t for t in tpls if not t["is_premium"])
    prem_tpl = next(t for t in tpls if t["is_premium"])

    # AI writing assist works in honest Demo Mode when no key is set
    assist = client.post(
        "/api/resumes/ai-assist",
        headers=headers,
        json={"task": "summary", "text": "built design systems for mobile apps", "target_role": "Product Designer"},
    )
    assert assist.status_code == 200
    assert assist.json()["ai_mode"] == "demo"
    assert len(assist.json()["result"]["improved_text"]) > 10

    sample_resume = {
        "style": "minimal",
        "personal": {"full_name": "Riya Kapoor", "headline": "Product Designer", "email": "riya@example.com"},
        "summary": assist.json()["result"]["improved_text"],
        "experience": [{"role": "Designer", "company": "Studio", "period": "2023", "highlights": ["Shipped UI kit"]}],
        "education": [{"degree": "B.Des", "institution": "NID", "year": "2021"}],
        "skills": ["Figma", "Design Systems"],
        "projects": [],
        "certifications": [],
        "languages": ["English"],
    }

    # Save free resume & export real A4 PDF
    save_res = client.post(
        "/api/resumes/projects",
        headers=headers,
        json={"title": "Riya CV", "template_id": free_tpl["id"], "resume_data": sample_resume},
    )
    assert save_res.status_code == 201
    pid = save_res.json()["id"]

    pdf_res = client.get(f"/api/resumes/projects/{pid}/export-pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.content[:4] == b"%PDF"

    # Premium resume template cannot be saved/exported without purchase
    blocked = client.post(
        "/api/resumes/projects",
        headers=headers,
        json={"title": "Blocked Executive CV", "template_id": prem_tpl["id"], "resume_data": sample_resume},
    )
    assert blocked.status_code == 402
