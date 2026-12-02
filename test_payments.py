"""Tests for Razorpay INR order creation, HMAC verification, webhook handling, and premium unlock."""

from __future__ import annotations

import hashlib
import hmac
import json

from backend.config import settings
from tests.test_auth import register_and_login


def test_razorpay_hmac_verification_webhook_and_unlock(client, monkeypatch):
    token, _ = register_and_login(client, "pay@example.com", "pay_user", "Pay User")
    headers = {"Authorization": f"Bearer {token}"}

    # Unconfigured by default -> honest 503 instead of fake success
    unconf = client.post(
        "/api/payments/create-order",
        headers=headers,
        json={"item_type": "pro_pass"},
    )
    assert unconf.status_code == 503

    # Configure Razorpay test keys & mock external Razorpay HTTP order creation
    monkeypatch.setattr(settings, "RAZORPAY_KEY_ID", "rzp_test_123456")
    monkeypatch.setattr(settings, "RAZORPAY_KEY_SECRET", "test_secret_xyz")
    monkeypatch.setattr(settings, "RAZORPAY_WEBHOOK_SECRET", "webhook_secret_abc")

    async def fake_create_order(amount_inr: int, receipt: str, notes: dict):
        return {
            "id": "order_test_999",
            "amount": amount_inr * 100,
            "currency": "INR",
            "receipt": receipt,
            "status": "created",
        }

    monkeypatch.setattr("backend.routes.payment_routes.create_razorpay_order", fake_create_order)

    prem_tpl = client.get("/api/marketplace/templates?pricing=premium&limit=1").json()["items"][0]
    order_res = client.post(
        "/api/payments/create-order",
        headers=headers,
        json={"item_type": "template", "template_id": prem_tpl["id"]},
    )
    assert order_res.status_code == 200, order_res.text
    order_id = order_res.json()["order_id"]
    assert order_id == "order_test_999"

    # Forged signature MUST be rejected and NOT unlock premium access
    forged = client.post(
        "/api/payments/verify",
        headers=headers,
        json={
            "razorpay_order_id": order_id,
            "razorpay_payment_id": "pay_test_111",
            "razorpay_signature": "forged_signature_value",
        },
    )
    assert forged.status_code == 400
    assert client.get(f"/api/marketplace/templates/{prem_tpl['id']}", headers=headers).json()["has_access"] is False

    # Valid HMAC-SHA256 signature unlocks premium template
    payment_id = "pay_test_111"
    valid_sig = hmac.new(
        b"test_secret_xyz",
        f"{order_id}|{payment_id}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    verified = client.post(
        "/api/payments/verify",
        headers=headers,
        json={
            "razorpay_order_id": order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": valid_sig,
        },
    )
    assert verified.status_code == 200
    assert verified.json()["access_granted"] is True

    # Template now unlocked for customization!
    unlocked_detail = client.get(f"/api/marketplace/templates/{prem_tpl['id']}", headers=headers).json()
    assert unlocked_detail["has_access"] is True
    assert unlocked_detail["canvas_schema"].get("locked") is not True

    # Webhook signature verification & refund status update
    refund_payload = json.dumps({
        "event": "refund.processed",
        "payload": {"refund": {"entity": {"id": "rfnd_001", "payment_id": payment_id}}},
    }).encode("utf-8")
    bad_wh = client.post("/api/payments/webhook", content=refund_payload, headers={"X-Razorpay-Signature": "bad"})
    assert bad_wh.status_code == 400

    good_wh_sig = hmac.new(b"webhook_secret_abc", refund_payload, hashlib.sha256).hexdigest()
    good_wh = client.post("/api/payments/webhook", content=refund_payload, headers={"X-Razorpay-Signature": good_wh_sig})
    assert good_wh.status_code == 200
    assert good_wh.json()["matched"] is True

    # History shows refunded status & access revoked
    hist = client.get("/api/payments/history", headers=headers).json()
    assert hist[0]["status"] == "refunded"
    assert hist[0]["refund_status"] == "processed"
    assert client.get(f"/api/marketplace/templates/{prem_tpl['id']}", headers=headers).json()["has_access"] is False
