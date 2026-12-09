#!/usr/bin/env python3
"""Compliance frameworks and their controls.

Three frameworks, 32 controls total. Each control has a weight (1 or 2);
critical controls weigh more. Guidance is written for a small business
owner, not a lawyer.
"""
FRAMEWORKS = [
    {
        "id": "cyber-essentials",
        "name": "Cyber Essentials (basics)",
        "description": "The 10 basic technical controls every small business needs: firewalls, secure settings, access control, malware protection and patching.",
        "source": "Based on the UK Cyber Essentials scheme, adapted for a small Moroccan business.",
    },
    {
        "id": "cndp-09-08",
        "name": "CNDP — Law 09-08 (Morocco)",
        "description": "Moroccan personal-data protection law 09-08: what a shop or small company must do with customer and employee data.",
        "source": "Based on Law 09-08 on the protection of individuals with regard to the processing of personal data (CNDP).",
    },
    {
        "id": "cis-ig1",
        "name": "CIS Controls v8 — IG1",
        "description": "The essential CIS Controls for a small organisation (Implementation Group 1): inventory, data protection, accounts and recovery.",
        "source": "Based on CIS Controls v8, Implementation Group 1 (essential cyber hygiene).",
    },
]

# control: id, framework, title, category, description, guidance, weight
CONTROLS = [
    # --- Cyber Essentials ---
    {"id": "ce-01", "framework": "cyber-essentials", "title": "Boundary firewalls",
     "category": "Network", "weight": 2,
     "description": "A firewall protects the boundary between your network and the internet.",
     "guidance": "Turn on the firewall on the router and on every PC. Block incoming connections you did not ask for."},
    {"id": "ce-02", "framework": "cyber-essentials", "title": "Secure configuration",
     "category": "Devices", "weight": 2,
     "description": "Devices and software are configured securely; defaults are removed.",
     "guidance": "Change every default password, remove accounts you do not use, turn off services you do not need."},
    {"id": "ce-03", "framework": "cyber-essentials", "title": "Access control",
     "category": "Accounts", "weight": 2,
     "description": "Each person has their own account with only the access they need.",
     "guidance": "No shared logins. Give admin rights only to people who really need them."},
    {"id": "ce-04", "framework": "cyber-essentials", "title": "Malware protection",
     "category": "Devices", "weight": 2,
     "description": "Anti-malware is installed on every device and kept updated.",
     "guidance": "Install antivirus / anti-malware on all PCs and phones, turn on automatic updates."},
    {"id": "ce-05", "framework": "cyber-essentials", "title": "Patch management",
     "category": "Devices", "weight": 2,
     "description": "Security updates are installed quickly (within 14 days).",
     "guidance": "Turn on automatic updates for Windows, phones, router and apps. Check once a month."},
    {"id": "ce-06", "framework": "cyber-essentials", "title": "Password policy + MFA",
     "category": "Accounts", "weight": 2,
     "description": "Strong, unique passwords everywhere, with MFA on important accounts.",
     "guidance": "Use a password manager. Turn on two-factor authentication for email, bank and cloud accounts."},
    {"id": "ce-07", "framework": "cyber-essentials", "title": "Backups",
     "category": "Recovery", "weight": 2,
     "description": "Important data is backed up regularly and the backup is tested.",
     "guidance": "Back up every week to a separate drive or cloud. Try restoring a file once a month."},
    {"id": "ce-08", "framework": "cyber-essentials", "title": "Staff security training",
     "category": "People", "weight": 1,
     "description": "Staff know how to spot phishing and what to do when something looks wrong.",
     "guidance": "Do a 30-minute session: phishing emails, safe passwords, who to call when hacked."},
    {"id": "ce-09", "framework": "cyber-essentials", "title": "Incident response plan",
     "category": "People", "weight": 1,
     "description": "A written plan says what to do first when something goes wrong.",
     "guidance": "Write one page: who to call, how to disconnect, how to report. Keep a printed copy."},
    {"id": "ce-10", "framework": "cyber-essentials", "title": "Device & software inventory",
     "category": "Devices", "weight": 1,
     "description": "You know every device and program in the business.",
     "guidance": "Keep a simple list: device, owner, software, last update date."},
    # --- CNDP Law 09-08 ---
    {"id": "cndp-01", "framework": "cndp-09-08", "title": "Declared purpose",
     "category": "Data", "weight": 1,
     "description": "Every processing of personal data has a clear, declared purpose.",
     "guidance": "Write down why you collect each type of data (clients, employees, loyalty cards)."},
    {"id": "cndp-02", "framework": "cndp-09-08", "title": "Data minimisation",
     "category": "Data", "weight": 1,
     "description": "You only collect the personal data you really need.",
     "guidance": "Stop asking for CIN copies or extra details you never use."},
    {"id": "cndp-03", "framework": "cndp-09-08", "title": "Consent recorded",
     "category": "Data", "weight": 2,
     "description": "Consent is collected and recorded where the law requires it.",
     "guidance": "Keep a record of who agreed to what and when (form, checkbox, message)."},
    {"id": "cndp-04", "framework": "cndp-09-08", "title": "CNDP declaration",
     "category": "Legal", "weight": 2,
     "description": "Processing is declared to the CNDP where required, or covered by an exemption.",
     "guidance": "Check cndp.ma: most businesses must declare their processing, or use the standard declarations."},
    {"id": "cndp-05", "framework": "cndp-09-08", "title": "Data subject rights",
     "category": "Data", "weight": 1,
     "description": "People can ask to see, correct or delete their data — and you answer.",
     "guidance": "Decide who handles these requests and answer within the legal deadline."},
    {"id": "cndp-06", "framework": "cndp-09-08", "title": "Retention limits",
     "category": "Data", "weight": 1,
     "description": "Personal data is deleted when its purpose is over.",
     "guidance": "Set a rule: invoices 10 years (tax law), marketing lists until the person unsubscribes, CVs 6 months."},
    {"id": "cndp-07", "framework": "cndp-09-08", "title": "Security of personal data",
     "category": "Security", "weight": 2,
     "description": "Personal data is protected: access control, encryption, locked storage.",
     "guidance": "Limit who can open client files, encrypt laptops, lock paper files."},
    {"id": "cndp-08", "framework": "cndp-09-08", "title": "Breach notification process",
     "category": "Security", "weight": 1,
     "description": "You know what to do if personal data leaks: who to tell and how fast.",
     "guidance": "Write the steps: stop the leak, note what leaked, notify the CNDP and the people affected."},
    {"id": "cndp-09", "framework": "cndp-09-08", "title": "Processor contracts",
     "category": "Legal", "weight": 1,
     "description": "Contracts with anyone who handles your data (accountant, delivery, cloud) cover data protection.",
     "guidance": "Add a clause: they only use the data for your job and keep it safe."},
    {"id": "cndp-10", "framework": "cndp-09-08", "title": "Staff awareness on personal data",
     "category": "People", "weight": 1,
     "description": "Staff know the rules: no sharing client data on WhatsApp, no USB copies.",
     "guidance": "Short training: what is personal data, what is forbidden, who to ask."},
    # --- CIS IG1 ---
    {"id": "cis-01", "framework": "cis-ig1", "title": "Inventory of devices",
     "category": "Assets", "weight": 2,
     "description": "Every device connected to the network is listed and tracked.",
     "guidance": "List PCs, phones, printers, cameras, routers — with owner and location."},
    {"id": "cis-02", "framework": "cis-ig1", "title": "Inventory of software",
     "category": "Assets", "weight": 1,
     "description": "Every program in use is listed; unauthorised software is removed.",
     "guidance": "List installed software per device. Remove what nobody uses."},
    {"id": "cis-03", "framework": "cis-ig1", "title": "Data protection",
     "category": "Data", "weight": 2,
     "description": "Sensitive data is identified, protected and backed up.",
     "guidance": "Mark your important data (client list, accounts), encrypt it, back it up."},
    {"id": "cis-04", "framework": "cis-ig1", "title": "Secure configuration",
     "category": "Devices", "weight": 2,
     "description": "Devices and software follow a secure baseline configuration.",
     "guidance": "Use a checklist for new PCs: updates on, firewall on, disk encryption on, no default passwords."},
    {"id": "cis-05", "framework": "cis-ig1", "title": "Account management",
     "category": "Accounts", "weight": 2,
     "description": "Accounts are created, reviewed and removed when people leave.",
     "guidance": "When someone leaves, disable their accounts the same day. Review the list every 3 months."},
    {"id": "cis-06", "framework": "cis-ig1", "title": "Access control management",
     "category": "Accounts", "weight": 1,
     "description": "Access is granted by role and reviewed regularly.",
     "guidance": "Decide who can see money, client data and admin panels. Check it twice a year."},
    {"id": "cis-07", "framework": "cis-ig1", "title": "Vulnerability management",
     "category": "Devices", "weight": 1,
     "description": "Known weaknesses are found and fixed on a schedule.",
     "guidance": "Run a scan (or check updates) monthly. Fix the critical ones first."},
    {"id": "cis-08", "framework": "cis-ig1", "title": "Audit log management",
     "category": "Monitoring", "weight": 1,
     "description": "Important events are logged and the logs are checked.",
     "guidance": "Keep login and admin logs. Look at them weekly — failed logins, new accounts."},
    {"id": "cis-09", "framework": "cis-ig1", "title": "Email & browser protections",
     "category": "Devices", "weight": 1,
     "description": "Email filtering and safe browser settings block common attacks.",
     "guidance": "Turn on spam/phishing filtering, block dangerous attachments, keep browsers updated."},
    {"id": "cis-10", "framework": "cis-ig1", "title": "Malware defences",
     "category": "Devices", "weight": 2,
     "description": "Anti-malware runs on all devices, with automatic updates and scans.",
     "guidance": "Same as Cyber Essentials ce-04 — one tool can cover both controls."},
    {"id": "cis-11", "framework": "cis-ig1", "title": "Data recovery",
     "category": "Recovery", "weight": 2,
     "description": "Backups exist, are isolated from the network, and restore is tested.",
     "guidance": "Keep one backup offline (USB or separate cloud). Test a full restore every 3 months."},
    {"id": "cis-12", "framework": "cis-ig1", "title": "Network infrastructure management",
     "category": "Network", "weight": 1,
     "description": "Network devices are inventoried, updated and securely configured.",
     "guidance": "Change the router admin password, update its firmware, disable remote admin."},
]

STATUSES = ["not_started", "in_progress", "done", "not_applicable"]
STATUS_LABELS = {"not_started": "Not started", "in_progress": "In progress",
                 "done": "Done", "not_applicable": "Not applicable"}
STATUS_VALUES = {"not_started": 0.0, "in_progress": 0.5,
                 "done": 1.0, "not_applicable": None}


def get_framework(framework_id):
    for fw in FRAMEWORKS:
        if fw["id"] == framework_id:
            return fw
    return None


def controls_for(framework_id):
    return [c for c in CONTROLS if c["framework"] == framework_id]


def get_control(control_id):
    for c in CONTROLS:
        if c["id"] == control_id:
            return c
    return None
