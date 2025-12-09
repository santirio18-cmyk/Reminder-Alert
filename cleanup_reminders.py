"""
Utility script to clean scheduled reminders from the Alerts System database.

Usage:
    python cleanup_reminders.py --scope pending

Scopes:
    pending - remove all unsent reminders (default)
    future  - remove unsent reminders scheduled for the future
    all     - remove every scheduled reminder (keeps history entries)
"""
import argparse
from database import Database


def main():
    parser = argparse.ArgumentParser(description="Clean scheduled reminders from the Alerts System database.")
    parser.add_argument(
        "--scope",
        choices=["pending", "future", "all"],
        default="pending",
        help="Which reminders to clear (default: pending)"
    )

    args = parser.parse_args()

    db = Database()
    deleted = db.clear_alerts(args.scope)

    if deleted == 0:
        print(f"No reminders matched scope '{args.scope}'. Nothing deleted.")
    else:
        print(f"Deleted {deleted} reminders with scope '{args.scope}'.")


if __name__ == "__main__":
    main()


