import io


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["database"] == "connected" and r.json()["model_trained"]


def test_login_and_roles(client, admin_headers):
    assert client.post("/api/auth/login", json={"email": "admin@test.local", "password": "wrong"}).status_code == 401
    assert client.get("/api/auth/me", headers=admin_headers).json()["role"] == "admin"
    assert client.get("/api/auth/me").status_code == 401


def test_write_endpoints_require_login(client):
    assert client.post("/api/posts", json={"text": "Need help in Delhi flood"}).status_code == 401
    assert client.patch("/api/posts/1/verification", json={"status": "under_review"}).status_code == 401
    assert client.put("/api/settings", json={"refresh_seconds": 20}).status_code == 401


def test_submit_and_process_post(client, reviewer_headers):
    r = client.post("/api/posts", headers=reviewer_headers,
                    json={"text": "SOS 15 people trapped in Patna flood, need boat urgently"})
    assert r.status_code == 201
    p = r.json()
    assert p["category"] == "rescue_request" and p["urgency"] == "critical" and p["location_name"] == "Patna"
    assert p["verification_status"] == "unverified" and p["is_simulated"] is False
    # same text again -> flagged as duplicate and hidden from the default list
    d = client.post("/api/posts", headers=reviewer_headers, json={"text": "SOS 15 people trapped in Patna flood, need boat urgently"}).json()
    assert d["is_duplicate"] and d["duplicate_of_id"] == p["id"]
    ids = [x["id"] for x in client.get("/api/posts?limit=200").json()["items"]]
    assert p["id"] in ids and d["id"] not in ids


def test_irrelevant_post_is_stored_but_hidden(client, reviewer_headers):
    p = client.post("/api/posts", headers=reviewer_headers, json={"text": "Fire sale! 50% off all shoes this weekend"}).json()
    assert p["is_relevant"] is False and p["category"] == "irrelevant"
    assert p["id"] not in [x["id"] for x in client.get("/api/posts?limit=200").json()["items"]]
    assert p["id"] in [x["id"] for x in client.get("/api/posts?only_hidden=irrelevant").json()["items"]]


def test_validation_error_is_readable(client, reviewer_headers):
    r = client.post("/api/posts", headers=reviewer_headers, json={"text": "ab"})
    assert r.status_code == 422 and "text" in r.json()["detail"]


def test_verification_workflow(client, reviewer_headers):
    p = client.post("/api/posts", headers=reviewer_headers, json={"text": "Building collapsed in Mumbai, 4 dead, people under debris"}).json()
    assert p["casualty_mentioned"] and p["verification_status"] == "unverified"
    # a note is mandatory when confirming or rejecting
    assert client.patch(f"/api/posts/{p['id']}/verification", headers=reviewer_headers, json={"status": "verified"}).status_code == 422
    r = client.patch(f"/api/posts/{p['id']}/verification", headers=reviewer_headers,
                     json={"status": "verified", "note": "Confirmed by district control room call"})
    assert r.status_code == 200 and r.json()["verification_status"] == "verified" and r.json()["verified_by"] == "rev@test.local"
    hist = client.get(f"/api/posts/{p['id']}/history").json()
    assert hist["verification"][0]["new_status"] == "verified"


def test_filters_and_search(client):
    r = client.get("/api/posts?category=rescue_request&urgency=critical&search=Patna").json()
    assert r["total"] >= 1 and all(i["category"] == "rescue_request" for i in r["items"])
    assert client.get("/api/posts?need=boat").json()["total"] >= 1
    assert client.get("/api/posts?sort=urgency&limit=3").json()["items"][0]["urgency_score"] >= 1


def test_map_only_contains_real_coordinates(client, reviewer_headers):
    client.post("/api/posts", headers=reviewer_headers, json={"text": "Need food urgently in Zzyzxville village, flood everywhere"})
    m = client.get("/api/map/markers").json()
    assert m["markers"] and all(-90 <= x["lat"] <= 90 and -180 <= x["lon"] <= 180 for x in m["markers"])
    assert m["unmapped"] >= 1  # the unknown place is counted, never given invented coordinates


def test_import_csv(client, reviewer_headers):
    csv_data = "text,author\n\"Earthquake tremors felt in Guwahati, people on the streets\",tester\nabc,x\n"
    r = client.post("/api/posts/import", headers=reviewer_headers, files={"file": ("posts.csv", io.BytesIO(csv_data.encode()), "text/csv")})
    assert r.status_code == 200 and r.json()["imported"] == 1 and r.json()["skipped"] == 1
    assert client.post("/api/posts/import", headers=reviewer_headers, files={"file": ("x.txt", io.BytesIO(b"hi"), "text/plain")}).status_code == 400


def test_analyze_preview_saves_nothing(client):
    before = client.get("/api/stats/overview").json()["cards"]["processed_total"]
    r = client.post("/api/nlp/analyze", json={"text": "ਭੂਚਾਲ ਦੇ ਝਟਕੇ ਸ਼੍ਰੀਨਗਰ ਵਿੱਚ ਮਹਿਸੂਸ ਕੀਤੇ ਗਏ"})
    assert r.status_code == 200 and r.json()["language"] == "pa" and r.json()["disaster_type"] == "earthquake"
    assert client.get("/api/stats/overview").json()["cards"]["processed_total"] == before


def test_dashboard_stats_are_consistent(client):
    o = client.get("/api/stats/overview").json()
    c = o["cards"]
    assert c["processed_total"] == c["monitored_posts"] + c["filtered_irrelevant"] + c["duplicates_filtered"]
    assert sum(o["priority_distribution"].values()) == c["monitored_posts"]
    assert len(o["timeline"]) == 24
    assert client.get("/api/stats/needs").status_code == 200 and client.get("/api/stats/resources").status_code == 200


def test_evaluation_endpoint(client, reviewer_headers):
    r = client.post("/api/evaluation/run", headers=reviewer_headers)
    assert r.status_code == 200
    m = r.json()["metrics"]
    assert m["dataset"]["posts"] >= 60 and 0 <= m["category"]["accuracy"] <= 1
    assert client.get("/api/evaluation").json()["id"] == r.json()["id"]
    assert client.get("/api/stats/analytics").json()["evaluation"]["id"] == r.json()["id"]


def test_settings_admin_only(client, admin_headers, reviewer_headers):
    assert client.put("/api/settings", headers=reviewer_headers, json={"refresh_seconds": 30}).status_code == 403
    r = client.put("/api/settings", headers=admin_headers, json={"refresh_seconds": 30})
    assert r.status_code == 200 and r.json()["refresh_seconds"] == 30
    assert client.put("/api/settings", headers=admin_headers, json={"enabled_languages": []}).status_code == 422


def test_disabled_language_is_filtered(client, admin_headers, reviewer_headers):
    client.put("/api/settings", headers=admin_headers, json={"enabled_languages": ["en", "hi"]})
    p = client.post("/api/posts", headers=reviewer_headers, json={"text": "ਹੜ੍ਹ ਕਾਰਨ ਪਿੰਡ ਵਿੱਚ ਪਾਣੀ ਭਰ ਗਿਆ ਹੈ, ਮਦਦ ਕਰੋ"}).json()
    client.put("/api/settings", headers=admin_headers, json={"enabled_languages": ["en", "hi", "pa"]})
    assert p["is_relevant"] is False


def test_simulation_is_labelled(client, reviewer_headers, admin_headers):
    assert client.post("/api/simulation/seed", headers=reviewer_headers, json={"scenario": "flood", "count": 3}).json()["released"] >= 1
    sim = client.get("/api/posts?simulated=true&limit=50").json()["items"]
    assert sim and all(p["is_simulated"] and p["source"] == "simulated" for p in sim)
    assert client.delete("/api/simulation", headers=reviewer_headers).status_code == 403
    assert client.delete("/api/simulation", headers=admin_headers).json()["deleted"] >= 1
    assert client.get("/api/posts?simulated=true").json()["total"] == 0


def test_websocket_receives_new_post(client, reviewer_headers):
    with client.websocket_connect("/ws") as ws:
        client.post("/api/posts", headers=reviewer_headers, json={"text": "Fire in factory in Surat, workers trapped, send fire brigade"})
        assert ws.receive_json()["type"] == "post"
