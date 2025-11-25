import yaml
import random
import smtplib
import argparse
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

SMTP_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("EMAIL_PORT", 587))
SMTP_USER = os.getenv("EMAIL_USER", "")
SMTP_PASS = os.getenv("EMAIL_PASSWORD", "")


# -----------------------------
# CONFIG LOADING
# -----------------------------
def normalize_group(name, group):
    """
    Assign a unique group for singles if:
    - group is missing
    - group is empty or 'single'
    """
    if group is None:
        return f"group_{name}"

    g = str(group).strip().lower()
    if g in ("", "single"):
        return f"group_{name}"

    return group


def load_config(path):
    with open(path, "r") as f:
        cfg = yaml.safe_load(f)

    participants = cfg["participants"]

    # ---- Normalize groups automatically ----
    for p in participants:
        name = p["name"]
        raw_group = p.get("group")
        p["group"] = normalize_group(name, raw_group)

    # ----------------------------------------

    rules = cfg.get("rules", {})
    forbidden_pairs = set(tuple(pair) for pair in rules.get("forbidden_pairs", []))
    disallow_same_group = rules.get("disallow_same_group", False)

    return {
        "event_name": cfg.get("event_name", "Secret Santa"),
        "participants": participants,
        "forbidden_pairs": forbidden_pairs,
        "disallow_same_group": disallow_same_group,
        "email_cfg": cfg.get("email", {}),
    }


# -----------------------------
# RULE CHECKING
# -----------------------------
def is_forbidden(giver, receiver, participants, forbidden_pairs, disallow_same_group):
    # 1. Explicit forbidden pair
    if (giver, receiver) in forbidden_pairs:
        return True

    # 2. No gifting in the same group (e.g. couples)
    if disallow_same_group:
        giver_group = next(p["group"] for p in participants if p["name"] == giver)
        receiver_group = next(p["group"] for p in participants if p["name"] == receiver)
        if giver_group == receiver_group:
            return True

    return False


# -----------------------------
# PAIR GENERATION
# -----------------------------
def generate_pairs(participants, forbidden_pairs, disallow_same_group):
    names = [p["name"] for p in participants]

    while True:
        receivers = names[:]
        random.shuffle(receivers)
        pairs = list(zip(names, receivers))

        # Must satisfy:
        # - no self-assignment
        # - no rule violations
        valid = True
        for giver, receiver in pairs:
            if giver == receiver:
                valid = False
                break
            if is_forbidden(
                giver, receiver, participants, forbidden_pairs, disallow_same_group
            ):
                valid = False
                break

        if valid:
            return pairs


# -----------------------------
# EMAIL SENDING
# -----------------------------
def send_emails(pairs, participants, event_name):
    email_map = {p["name"]: p["email"] for p in participants}

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
        smtp.starttls()
        smtp.login(SMTP_USER, SMTP_PASS)

        for giver, receiver in pairs:
            recipient_email = email_map[giver]

            if recipient_email == "unknown":
                print(f"[SKIP] {giver} has no email. Assigned: {receiver}")
                continue

            body = (
                f"Salut {giver},\n\n"
                f"Cette année pour {event_name} tu offres un cadeau à :\n\n"
                f"🎁 {receiver} 🎁\n\n"
                "Garde le secret !\n"
                "Bisous !\n"
                "Secret Santa"
            )

            msg = MIMEText(body)
            msg["Subject"] = f"{event_name} – Ton Secret Santa"
            msg["From"] = SMTP_USER
            msg["To"] = recipient_email

            smtp.send_message(msg)
            print(f"Email sent to {giver}")


# -----------------------------
# MAIN ENTRY POINT
# -----------------------------
def run(config_path, dry_run=False):
    cfg = load_config(config_path)

    pairs = generate_pairs(
        cfg["participants"],
        cfg["forbidden_pairs"],
        cfg["disallow_same_group"],
    )

    if dry_run:
        print("\nGenerated pairs [DRY RUN = NO email sent]:")
        for g, r in pairs:
            print(f"  {g} → {r}")
        return

    send_emails(pairs, cfg["participants"], cfg["event_name"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Secret Santa assignment generator")

    parser.add_argument(
        "config", help="Path to the YAML configuration file (e.g. config/event.yaml)"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate assignments but do NOT send emails.",
    )

    args = parser.parse_args()

    run(args.config, dry_run=args.dry_run)
