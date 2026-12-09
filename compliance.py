#!/usr/bin/env python3
"""Compliance scoring and reporting.

Scoring: each control has a weight (1 or 2). Status values:
not_started = 0, in_progress = 0.5, done = 1, not_applicable = excluded.
Framework score = 100 * earned weight / applicable weight.
Overall score = 100 * total earned / total applicable across frameworks.
"""
from frameworks import CONTROLS, FRAMEWORKS, STATUS_VALUES, controls_for, get_framework


def score_framework(framework_id, status_map):
    """status_map: {control_id: status}. Returns a dict with score etc."""
    controls = controls_for(framework_id)
    earned, applicable = 0.0, 0.0
    done = in_progress = not_started = na = 0
    for c in controls:
        status = status_map.get(c["id"], "not_started")
        value = STATUS_VALUES.get(status, 0.0)
        if value is None:
            na += 1
            continue
        applicable += c["weight"]
        earned += c["weight"] * value
        if status == "done":
            done += 1
        elif status == "in_progress":
            in_progress += 1
        else:
            not_started += 1
    score = round(100 * earned / applicable) if applicable else 0
    return {"framework_id": framework_id, "score": score,
            "done": done, "in_progress": in_progress,
            "not_started": not_started, "not_applicable": na,
            "total": len(controls)}


def score_all(status_map):
    """Score every framework + overall. Returns dict."""
    per_fw = {fw["id"]: score_framework(fw["id"], status_map)
              for fw in FRAMEWORKS}
    earned = applicable = 0.0
    for c in CONTROLS:
        value = STATUS_VALUES.get(status_map.get(c["id"], "not_started"), 0.0)
        if value is None:
            continue
        applicable += c["weight"]
        earned += c["weight"] * value
    overall = round(100 * earned / applicable) if applicable else 0
    return {"overall": overall, "frameworks": per_fw}


def grade_for(score):
    return ("A" if score >= 90 else "B" if score >= 75 else "C"
            if score >= 60 else "D" if score >= 40 else "F")


def next_actions(status_map, limit=5):
    """Highest-weight unfinished controls first — what to do next."""
    pending = []
    for c in CONTROLS:
        status = status_map.get(c["id"], "not_started")
        if status in ("done", "not_applicable"):
            continue
        pending.append((c["weight"], 0 if status == "in_progress" else 1, c))
    pending.sort(key=lambda t: (-t[0], t[1], t[2]["id"]))
    return [{"control_id": c["id"], "title": c["title"],
             "framework": c["framework"], "status": status_map.get(c["id"], "not_started"),
             "guidance": c["guidance"]} for _, _, c in pending[:limit]]


def render_report_markdown(business, scores, status_map, evidence_map):
    lines = [
        "# Cybersecurity Compliance Report",
        "",
        f"- **Business:** {business['name']}",
        f"- **Sector:** {business.get('sector') or '—'}",
        f"- **City:** {business.get('city') or '—'}",
        f"- **Overall score:** {scores['overall']}/100 "
        f"(grade {grade_for(scores['overall'])})",
        "",
        "## Framework scores",
        "",
        "| Framework | Score | Done | In progress | Not started | N/A |",
        "|---|---|---|---|---|---|",
    ]
    for fw in FRAMEWORKS:
        s = scores["frameworks"][fw["id"]]
        lines.append(f"| {fw['name']} | {s['score']}/100 | {s['done']} | "
                     f"{s['in_progress']} | {s['not_started']} | {s['not_applicable']} |")
    lines += ["", "## Controls", ""]
    for fw in FRAMEWORKS:
        lines += [f"### {fw['name']}", ""]
        for c in controls_for(fw["id"]):
            status = status_map.get(c["id"], "not_started")
            ev = (evidence_map or {}).get(c["id"], "")
            mark = {"done": "✅", "in_progress": "🔶",
                    "not_started": "⬜", "not_applicable": "➖"}[status]
            lines.append(f"- {mark} **{c['id']} — {c['title']}** "
                         f"({status.replace('_', ' ')})")
            if ev:
                lines.append(f"  - Evidence: {ev}")
        lines.append("")
    actions = next_actions(status_map)
    if actions:
        lines += ["## Recommended next actions", ""]
        for a in actions:
            lines.append(f"1. **{a['title']}** ({a['control_id']}): {a['guidance']}")
    lines += ["",
              "> This report is a self-assessment checklist, not a legal audit. ",
              "For Law 09-08 questions, consult the CNDP (cndp.ma) or a lawyer."]
    return "\n".join(lines)
