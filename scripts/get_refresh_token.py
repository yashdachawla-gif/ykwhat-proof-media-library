#!/usr/bin/env python3
"""
One-time script to get GOOGLE_REFRESH_TOKEN for GitHub Actions.
Run this on your computer (not in GitHub).
"""

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

def main():
    print("\n=== YKWHAT OAuth Setup ===")
    print("This will open a browser window. Login with yashdachawla@gmail.com\n")

    # You will put your client_secret.json here (downloaded from Google Cloud)
    flow = InstalledAppFlow.from_client_secrets_file(
        "client_secret.json", scopes=SCOPES
    )
    creds = flow.run_local_server(port=0)

    print("\n" + "="*60)
    print("SUCCESS! Copy these 3 values into GitHub Secrets:")
    print("="*60)
    print(f"\nGOOGLE_CLIENT_ID:\n{creds.client_id}")
    print(f"\nGOOGLE_CLIENT_SECRET:\n{creds.client_secret}")
    print(f"\nGOOGLE_REFRESH_TOKEN:\n{creds.refresh_token}")
    print("\n" + "="*60)
    print("Done. You can close this window.")

if __name__ == "__main__":
    main()
