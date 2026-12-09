#!/usr/bin/env python3
"""Tests for Small Business Compliance Tracker v1 (BIG).
All deterministic, offline."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import compliance  # noqa: E402
import db as dbmod  # noqa: E402
from compliance_tool import seed_demo  # noqa: E402
from frameworks import CONTROLS, FRAMEWORKS, controls_for, get_control, get_framework  # noqa: E402


def test_three_frameworks_and_32_controls():
    assert len(FRAMEWORKS) == 3
    assert len(CONTROLS) == 32
    ids = [c["id"] for c in CONTROLS]
    assert len(set(ids)) == 32  # unique ids
    assert all(c["weight"] in (1, 2) for c in CONTROLS)
    assert all(c["framework"] in {f["id"] for f in FRAMEWORKS} for c in CONTROLS)


def test_framework_control_counts():
    assert len(controls_for("cyber-essentials")) == 10
    assert len(controls_for("cndp-09-08")) == 10
    assert len(controls_for("cis-ig1")) == 12


def test_empty_status_map_scores_zero():
    scores = compliance.score_all({})
    assert scores["overall"] == 0
    for fw in FRAMEWORKS:
        assert scores["frameworks"][fw["id"]]["score"] == 0


def test_all_done_scores_100():
    status_map = {c["id"]: "done" for c in CONTROLS}
    scores = compliance.score_all(status_map)
    assert scores["overall"] == 100
    for fw in FRAMEWORKS:
        assert scores["frameworks"][fw["id"]]["done"] == len(controls_for(fw["id"]))


def test_in_progress_is_half():
    # Only one weight-2 control in progress, everything else done
    status_map = {c["id"]: "done" for c in CONTROLS}
    status_map["ce-01"] = "in_progress"
    scores = compliance.score_all(status_map)
    # ce-01 weight 2 of total weight 48 -> loses 1/48 of 100
    assert scores["overall"] == 98


def test_not_applicable_excluded():
    status_map = {c["id"]: "not_applicable" for c in CONTROLS}
    status_map["ce-01"] = "done"
    scores = compliance.score_all(status_map)
    assert scores["overall"] == 100  # only applicable control is done


def test_next_actions_prioritise_weight():
    status_map = {c["id"]: "done" for c in CONTROLS}
    status_map["ce-07"] = "not_started"   # weight 2
    status_map["ce-08"] = "not_started"   # weight 1
    actions = compliance.next_actions(status_map, limit=5)
    assert actions[0]["control_id"] == "ce-07"
    assert actions[1]["control_id"] == "ce-08"


def test_next_actions_empty_when_all_done():
    status_map = {c["id"]: "done" for c in CONTROLS}
    assert compliance.next_actions(status_map) == []


def test_get_framework_and_control():
    assert get_framework("cndp-09-08")["name"].startswith("CNDP")
    assert get_framework("nope") is None
    assert get_control("cis-11")["title"] == "Data recovery"
    assert get_control("nope") is None


def test_grade_boundaries():
    assert compliance.grade_for(90) == "A"
    assert compliance.grade_for(75) == "B"
    assert compliance.grade_for(60) == "C"
    assert compliance.grade_for(40) == "D"
    assert compliance.grade_for(39) == "F"


def test_db_business_and_controls(tmp_path):
    path = tmp_path / "test.db"
    bid = dbmod.create_business("Shop Test", "Retail", "Guelmim", path=path)
    assert dbmod.get_business(bid, path=path)["name"] == "Shop Test"
    dbmod.set_control(bid, "ce-01", "done", "firewall on", "Mohamed", path=path)
    dbmod.set_control(bid, "ce-02", "in_progress", path=path)
    status_map = dbmod.get_status_map(bid, path=path)
    assert status_map == {"ce-01": "done", "ce-02": "in_progress"}
    assert dbmod.get_evidence_map(bid, path=path) == {"ce-01": "firewall on"}
    # Update keeps one row per control
    dbmod.set_control(bid, "ce-01", "in_progress", "rechecking", path=path)
    assert dbmod.get_status_map(bid, path=path)["ce-01"] == "in_progress"


def test_db_tasks(tmp_path):
    path = tmp_path / "test.db"
    bid = dbmod.create_business("Shop Test", path=path)
    tid = dbmod.add_task(bid, "Set up backups", "ce-07", "high", "2026-12-31", path=path)
    assert len(dbmod.list_tasks(bid, status="open", path=path)) == 1
    dbmod.set_task_status(tid, "done", path=path)
    assert dbmod.list_tasks(bid, status="open", path=path) == []
    assert len(dbmod.list_tasks(bid, path=path)) == 1


def test_db_assessment_snapshot(tmp_path):
    path = tmp_path / "test.db"
    bid = dbmod.create_business("Shop Test", path=path)
    dbmod.set_control(bid, "ce-01", "done", path=path)
    scores = compliance.score_all(dbmod.get_status_map(bid, path=path))
    aid = dbmod.save_assessment(bid, scores, path=path)
    row = dbmod.get_assessment(aid, path=path)
    assert row["overall"] == scores["overall"]
    assert row["scores"]["frameworks"]["cyber-essentials"]["done"] == 1
    assert len(dbmod.list_assessments(bid, path=path)) == 1


def test_demo_seed_scores_between_20_and_60(tmp_path):
    path = tmp_path / "test.db"
    bid = seed_demo(path=path)
    business = dbmod.get_business(bid, path=path)
    assert business["name"].startswith("Atlas IT Services")
    scores = compliance.score_all(dbmod.get_status_map(bid, path=path))
    assert 20 <= scores["overall"] <= 60
    assert len(dbmod.list_tasks(bid, path=path)) == 4


def test_report_markdown(tmp_path):
    path = tmp_path / "test.db"
    bid = seed_demo(path=path)
    business = dbmod.get_business(bid, path=path)
    status_map = dbmod.get_status_map(bid, path=path)
    scores = compliance.score_all(status_map)
    md = compliance.render_report_markdown(
        business, scores, status_map, dbmod.get_evidence_map(bid, path=path))
    assert "Atlas IT Services" in md
    assert "Overall score" in md
    assert "ce-01" in md
    assert "Recommended next actions" in md
    assert "CNDP" in md


def test_flask_dashboard_and_framework_page(tmp_path, monkeypatch):
    import app as appmod
    monkeypatch.setattr(dbmod, "DB_PATH", tmp_path / "web.db")
    monkeypatch.setattr(appmod.dbmod, "DB_PATH", tmp_path / "web.db")
    bid = seed_demo(path=tmp_path / "web.db")
    client = appmod.app.test_client()
    assert client.get("/").status_code in (200, 302)
    resp = client.get(f"/business/{bid}")
    assert resp.status_code == 200
    assert b"Atlas IT Services" in resp.data
    assert b"KADIM Mohamed" in resp.data
    resp = client.get(f"/business/{bid}/framework/cndp-09-08")
    assert resp.status_code == 200
    assert b"CNDP" in resp.data
    # Update a control through the form
    resp = client.post("/control", data={
        "business_id": bid, "control_id": "ce-07",
        "framework_id": "cyber-essentials", "status": "done",
        "evidence": "USB backup weekly", "owner": "Mohamed",
        "due_date": ""}, follow_redirects=True)
    assert resp.status_code == 200
    assert dbmod.get_status_map(bid, path=tmp_path / "web.db")["ce-07"] == "done"
    # Assessment snapshot + report download
    resp = client.post(f"/assess/{bid}", follow_redirects=True)
    assert resp.status_code == 200
    resp = client.get("/report/1")
    assert resp.status_code == 200
    assert b"Overall score" in resp.data
