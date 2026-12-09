#!/usr/bin/env python3
"""Small Business Compliance Tracker v1 — Flask web UI.

Defensive / legal only. A self-assessment checklist tracker for a small
business: Cyber Essentials basics, Morocco CNDP Law 09-08 and CIS IG1.
Not a legal audit — for Law 09-08 questions consult the CNDP or a lawyer.
"""
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

import compliance
import db as dbmod
from compliance_tool import seed_demo
from frameworks import FRAMEWORKS, STATUSES, STATUS_LABELS, controls_for, get_control, get_framework

app = Flask(__name__)
app.secret_key = "small-business-compliance-tracker-local-only-change-me"

BASE = Path(__file__).parent


def dashboard_context(business_id):
    business = dbmod.get_business(business_id)
    status_map = dbmod.get_status_map(business_id)
    scores = compliance.score_all(status_map)
    return {
        "business": business,
        "scores": scores,
        "grade": compliance.grade_for(scores["overall"]),
        "frameworks": FRAMEWORKS,
        "actions": compliance.next_actions(status_map),
        "tasks": dbmod.list_tasks(business_id, status="open"),
        "assessments": dbmod.list_assessments(business_id),
        "businesses": dbmod.list_businesses(),
    }


@app.route("/", methods=["GET"])
def index():
    businesses = dbmod.list_businesses()
    if not businesses:
        return render_template("index.html", business=None, businesses=[],
                               scores=None, grade=None, frameworks=FRAMEWORKS,
                               actions=[], tasks=[], assessments=[],
                               message=None)
    return redirect(url_for("business", business_id=businesses[0]["id"]))


@app.route("/business/<int:business_id>", methods=["GET"])
def business(business_id):
    ctx = dashboard_context(business_id)
    if not ctx["business"]:
        return "Business not found.", 404
    return render_template("index.html", message=None, **ctx)


@app.route("/business", methods=["POST"])
def create_business():
    name = (request.form.get("name") or "").strip()
    if not name:
        return redirect(url_for("index"))
    bid = dbmod.create_business(name, request.form.get("sector", "").strip(),
                                request.form.get("city", "").strip())
    return redirect(url_for("business", business_id=bid))


@app.route("/seed", methods=["POST"])
def seed():
    bid = seed_demo()
    return redirect(url_for("business", business_id=bid))


@app.route("/business/<int:business_id>/framework/<fw_id>", methods=["GET"])
def framework_page(business_id, fw_id):
    business = dbmod.get_business(business_id)
    fw = get_framework(fw_id)
    if not business or not fw:
        return "Not found.", 404
    status_map = dbmod.get_status_map(business_id)
    details = dbmod.get_control_details(business_id)
    fw_score = compliance.score_framework(fw_id, status_map)
    return render_template("framework.html", business=business, framework=fw,
                           controls=controls_for(fw_id),
                           details=details, fw_score=fw_score,
                           statuses=STATUSES, status_labels=STATUS_LABELS,
                           frameworks=FRAMEWORKS)


@app.route("/control", methods=["POST"])
def update_control():
    business_id = int(request.form["business_id"])
    control_id = request.form["control_id"]
    fw_id = request.form["framework_id"]
    status = request.form.get("status", "not_started")
    if status not in STATUSES:
        status = "not_started"
    dbmod.set_control(business_id, control_id, status,
                      request.form.get("evidence", "").strip(),
                      request.form.get("owner", "").strip(),
                      request.form.get("due_date", "").strip())
    return redirect(url_for("framework_page", business_id=business_id,
                            fw_id=fw_id))


@app.route("/task", methods=["POST"])
def add_task():
    business_id = int(request.form["business_id"])
    title = (request.form.get("title") or "").strip()
    if title:
        dbmod.add_task(business_id, title,
                       request.form.get("control_id", ""),
                       request.form.get("priority", "medium"),
                       request.form.get("due_date", ""))
    return redirect(url_for("business", business_id=business_id))


@app.route("/task/<int:task_id>/done", methods=["POST"])
def done_task(task_id):
    business_id = int(request.form["business_id"])
    dbmod.set_task_status(task_id, "done")
    return redirect(url_for("business", business_id=business_id))


@app.route("/assess/<int:business_id>", methods=["POST"])
def assess(business_id):
    business = dbmod.get_business(business_id)
    if not business:
        return "Business not found.", 404
    scores = compliance.score_all(dbmod.get_status_map(business_id))
    aid = dbmod.save_assessment(business_id, scores)
    return redirect(url_for("assessment", assessment_id=aid))


@app.route("/assessment/<int:assessment_id>", methods=["GET"])
def assessment(assessment_id):
    row = dbmod.get_assessment(assessment_id)
    if not row:
        return "Assessment not found.", 404
    business = dbmod.get_business(row["business_id"])
    return render_template("report.html", assessment=row, business=business,
                           grade=compliance.grade_for(row["overall"]))


@app.route("/report/<int:assessment_id>", methods=["GET"])
def report(assessment_id):
    row = dbmod.get_assessment(assessment_id)
    if not row:
        return "Assessment not found.", 404
    business = dbmod.get_business(row["business_id"])
    status_map = dbmod.get_status_map(row["business_id"])
    md = compliance.render_report_markdown(
        business, row["scores"], status_map,
        dbmod.get_evidence_map(row["business_id"]))
    return md, 200, {
        "Content-Type": "text/markdown; charset=utf-8",
        "Content-Disposition":
            f"attachment; filename=compliance-report-{assessment_id}.md",
    }


if __name__ == "__main__":
    print("Small Business Compliance Tracker v1 — http://127.0.0.1:3131")
    print("Self-assessment checklists: Cyber Essentials, CNDP 09-08, CIS IG1.")
    app.run(host="127.0.0.1", port=3131, debug=False)
