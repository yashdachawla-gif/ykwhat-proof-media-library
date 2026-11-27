# One-Time Setup (Required for Full Automation)

After these steps the system runs **completely automatically** every 4 hours.
You only do this once.

---

## Step 1 — Create Google Service Account

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use an existing one) → name it `ykwhat-proof`
3. Enable these two APIs:
   - **Google Drive API**
   - **Google Sheets API**
4. Go to **IAM & Admin → Service Accounts**
5. Click **Create Service Account**
   - Name: `proof-collector`
   - Role: Editor (or at least Drive + Sheets access)
6. After creation, open the service account → **Keys** tab → **Add Key** → JSON
7. Download the JSON file. Keep it safe.

Copy the **client_email** from the JSON (looks like `proof-collector@....iam.gserviceaccount.com`).

---

## Step 2 — Share your Drive folders & sheets with the Service Account

Share these with the **client_email** as **Editor**:

- YKWHAT - News Monitor sheet  
  https://docs.google.com/spreadsheets/d/1L5CBNjtvqcCx1RzFfzs2aUlHNq9D0CzWDISFAwOjQuM

- Proof Media INDEX sheet  
  https://docs.google.com/spreadsheets/d/1187pm0OYz7J0JDJFiKsIGdxZ7i_6vmO2GCO2ae1tUE8

- The whole folder **10 - Proof Media Library**  
  https://drive.google.com/drive/folders/1K07F9VYiJ7gPJg9aQ41e8lFyi5kgJdE4

(Just paste the service account email in the Share dialog.)

---

## Step 3 — Add Secrets in GitHub

Go to your repo:  
https://github.com/yashdachawla-gif/ykwhat-proof-media-library

**Settings → Secrets and variables → Actions → New repository secret**

Add these secrets:

| Secret Name                    | Value                                      |
|--------------------------------|--------------------------------------------|
| `GOOGLE_SERVICE_ACCOUNT_JSON`  | Entire content of the JSON key file you downloaded |
| `GOOGLE_CSE_API_KEY`           | Your Google Custom Search API key (see below) |
| `GOOGLE_CSE_CX`                | Your Custom Search Engine ID               |

### How to get Google Custom Search keys (free tier available)

1. Go to [Google Programmable Search Engine](https://programmablesearchengine.google.com/)
2. Create a new search engine
   - Search the entire web
   - Image search: ON
3. After creation, go to **Setup → Basic** and copy the **Search engine ID** (this is `GOOGLE_CSE_CX`)
4. Go to [Google Cloud Console → APIs & Services → Credentials](https://console.cloud.google.com/apis/credentials)
5. Create an API key and restrict it to "Custom Search API"
6. That key is `GOOGLE_CSE_API_KEY`

(Free quota is 100 searches/day. Enough for testing. Later you can switch to SerpAPI if needed.)

---

## Step 4 — Test it

1. Go to the repo → **Actions** tab
2. Select **Collect Proof Media**
3. Click **Run workflow** → Run workflow

Watch the logs. If everything is correct you will see proofs appearing in:
- Drive → 10 - Proof Media Library → 01_Photos
- Proof Media INDEX sheet

After that it runs automatically every 4 hours.

---

## Optional: SerpAPI (higher quality / more reliable)

If Google CSE free quota is too low, create an account at https://serpapi.com, get an API key, and add secret `SERPAPI_KEY`. Then change `SEARCH_PROVIDER = "serpapi"` in `config.py`.
