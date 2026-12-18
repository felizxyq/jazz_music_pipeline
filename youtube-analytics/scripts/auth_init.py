#!/usr/bin/env python3
"""One-time local OAuth 2.0 flow to obtain a long-lived YouTube REFRESH_TOKEN.

Usage:
    python3 scripts/auth_init.py --client-secret client_secret.json
"""

import argparse
import sys
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one-time YouTube OAuth 2.0 flow.")
    parser.add_argument(
        "--client-secret",
        default="client_secret.json",
        help="Path to OAuth Desktop App client_secret.json downloaded from Google Cloud.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=0,
        help="Local callback port (0 = pick any free port).",
    )
    args = parser.parse_args()

    secret_path = Path(args.client_secret)
    if not secret_path.exists():
        print(f"ERROR: {secret_path} not found. See OAUTH_SETUP.md first.", file=sys.stderr)
        sys.exit(1)

    flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), scopes=SCOPES)
    creds = flow.run_local_server(
        port=args.port,
        access_type="offline",
        prompt="consent",
    )

    if not creds.refresh_token:
        print(
            "WARNING: No refresh_token returned. Revoke the app in your Google Account "
            "permissions (https://myaccount.google.com/permissions) and re-run.",
            file=sys.stderr,
        )
        sys.exit(1)

    env_path = Path(__file__).resolve().parent.parent / ".env"
    env_path.write_text(
        f"YT_CLIENT_ID={creds.client_id}\n"
        f"YT_CLIENT_SECRET={creds.client_secret}\n"
        f"YT_REFRESH_TOKEN={creds.refresh_token}\n",
        encoding="utf-8",
    )
    env_path.chmod(0o600)

    print("\n=== Authorization Succeeded ===")
    print(f"Saved credentials locally to {env_path} (ignored by git).")
    print("You do NOT need to export them manually for local runs anymore.")
    print("For GitHub Actions cloud runs, copy these 3 values into Repository Secrets:\n")
    print(f"YT_CLIENT_ID={creds.client_id}")
    print(f"YT_CLIENT_SECRET={creds.client_secret}")
    print(f"YT_REFRESH_TOKEN={creds.refresh_token}")
    print("\nKeep these secret! Never commit them to git.")


if __name__ == "__main__":
    main()
