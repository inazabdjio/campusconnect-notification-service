def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "UP"


def test_send_and_fetch_notification(client):
    payload = {
        "channel": "EMAIL",
        "recipient": "test@campusconnect.cm",
        "recipient_name": "Ina",
        "event_type": "PAYMENT_DONE",
        "subject": "Paiement validé",
        "message": "Votre paiement de scolarité est confirmé.",
    }
    create_res = client.post("/api/notifications/send", json=payload)
    assert create_res.status_code == 201
    created = create_res.json()
    notif_id = created["id"]
    assert created["channel"] == "EMAIL"

    get_res = client.get(f"/api/notifications/{notif_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == notif_id

    list_res = client.get("/api/notifications")
    assert list_res.status_code == 200
    assert any(item["id"] == notif_id for item in list_res.json())


def test_reject_invalid_channel(client):
    payload = {
        "channel": "TELEGRAM",
        "recipient": "test@campusconnect.cm",
    }
    res = client.post("/api/notifications/send", json=payload)
    assert res.status_code == 422