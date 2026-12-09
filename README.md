# Small Business Compliance Tracker v1 — BIG

**A small shop in Agadir has no idea if it is "compliant". This tracker shows it — control by control.**

A defensive Python platform that tracks a small business's cybersecurity
compliance against three frameworks, with evidence notes, tasks, progress
history and a Markdown report:

- **Cyber Essentials (basics)** — 10 controls: firewalls, secure settings, access, malware, patching, passwords, backups, training, incident plan, inventory.
- **CNDP — Law 09-08 (Morocco)** — 10 controls: purpose, minimisation, consent, CNDP declaration, rights, retention, security, breach process, contracts, awareness.
- **CIS Controls v8 — IG1** — 12 controls: inventories, data protection, accounts, vulnerabilities, logs, recovery, network.

![KADIM Mohamed signature](static/signature.svg)

BY: KADIM Mohamed

> ⚠️ **Note — read this first.**
> This is a **self-assessment checklist**, not a legal audit. For Law 09-08
> questions, consult the CNDP (cndp.ma) or a lawyer. Defensive use only — it
> contains no exploit code and no attack features.

## How scoring works

Each control has a weight (1 or 2 — critical controls weigh more). Status:
**Done** = full weight, **In progress** = half, **Not started** = 0,
**Not applicable** = excluded from the score. Overall score is 0–100 across
all 32 controls, with a grade A–F.

## Run it

```bash
cd small-business-compliance-tracker
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
# Open http://127.0.0.1:3131
```

Click **Load demo business** (Atlas IT Services, Agadir — partially
compliant, 45/100) or add your own business. Open a framework, set each
control's status, attach evidence ("what proves this is done?"), owner and
due date. The dashboard shows the next actions, open tasks and assessment
history — save a snapshot each month to see progress over time.

## CLI

```bash
python compliance_tool.py --seed        # create the demo business
python compliance_tool.py --list        # all businesses with scores
python compliance_tool.py --score 1     # score of business #1
python compliance_tool.py --assess 1    # save an assessment snapshot
python compliance_tool.py --report 1    # write compliance-report-1.md
```

## Data

Everything lives in SQLite (`compliance.db`): businesses, control status,
tasks and assessment snapshots. No data leaves your machine.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

16 tests, all offline and deterministic — including a full Flask
dashboard test (create → update a control → snapshot → report).
