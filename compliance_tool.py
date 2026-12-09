#!/usr/bin/env python3
"""CLI for the Small Business Compliance Tracker.

Usage:
    python compliance_tool.py --seed            create the demo business
    python compliance_tool.py --list            list businesses + scores
    python compliance_tool.py --score ID        show the score of business ID
    python compliance_tool.py --report ID       write a Markdown report
    python compliance_tool.py --assess ID       save an assessment snapshot
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import compliance  # noqa: E402
import db as dbmod  # noqa: E402
from frameworks import FRAMEWORKS  # noqa: E402


def seed_demo(path=None):
    demo_path = Path(__file__).parent / "demo_data" / "demo_business.json"
    demo = json.loads(demo_path.read_text(encoding="utf-8"))
    bid = dbmod.create_business(demo["name"], demo.get("sector", ""),
                                demo.get("city", ""), path=path)
    for cid, entry in demo["controls"].items():
        dbmod.set_control(bid, cid, entry["status"],
                          entry.get("evidence", ""), entry.get("owner", ""),
                          entry.get("due_date", ""), path=path)
    for task in demo.get("tasks", []):
        dbmod.add_task(bid, task["title"], task.get("control_id", ""),
                       task.get("priority", "medium"),
                       task.get("due_date", ""), path=path)
    return bid


def show_score(business_id, path=None):
    business = dbmod.get_business(business_id, path=path)
    if not business:
        print(f"No business #{business_id}.")
        return 1
    scores = compliance.score_all(dbmod.get_status_map(business_id, path=path))
    print(f"{business['name']} — overall {scores['overall']}/100 "
          f"(grade {compliance.grade_for(scores['overall'])})")
    for fw in FRAMEWORKS:
        s = scores["frameworks"][fw["id"]]
        print(f"  {fw['name']}: {s['score']}/100 "
              f"(done {s['done']}/{s['total']})")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Small business cybersecurity compliance tracker.")
    parser.add_argument("--seed", action="store_true",
                        help="Create the demo business (Atlas IT Services)")
    parser.add_argument("--list", action="store_true",
                        help="List businesses with their scores")
    parser.add_argument("--score", type=int, metavar="ID",
                        help="Show the score of business ID")
    parser.add_argument("--report", type=int, metavar="ID",
                        help="Write a Markdown report for business ID")
    parser.add_argument("--assess", type=int, metavar="ID",
                        help="Save an assessment snapshot for business ID")
    args = parser.parse_args(argv)

    if args.seed:
        bid = seed_demo()
        print(f"Demo business created: #{bid}")
        return show_score(bid)
    if args.list:
        businesses = dbmod.list_businesses()
        if not businesses:
            print("No businesses yet. Run --seed for the demo.")
            return 0
        for b in businesses:
            show_score(b["id"])
        return 0
    if args.score:
        return show_score(args.score)
    if args.assess:
        business = dbmod.get_business(args.assess)
        if not business:
            print(f"No business #{args.assess}.")
            return 1
        scores = compliance.score_all(dbmod.get_status_map(args.assess))
        aid = dbmod.save_assessment(args.assess, scores)
        print(f"Assessment #{aid} saved: {business['name']} "
              f"{scores['overall']}/100")
        return 0
    if args.report:
        business = dbmod.get_business(args.report)
        if not business:
            print(f"No business #{args.report}.")
            return 1
        status_map = dbmod.get_status_map(args.report)
        scores = compliance.score_all(status_map)
        md = compliance.render_report_markdown(
            business, scores, status_map,
            dbmod.get_evidence_map(args.report))
        out = Path(f"compliance-report-{args.report}.md")
        out.write_text(md, encoding="utf-8")
        print(f"Report written to {out} ({scores['overall']}/100)")
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
