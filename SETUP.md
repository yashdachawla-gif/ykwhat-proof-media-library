# One-Time Setup (Required for Full Automation)

After these steps the system runs **completely automatically** every 4 hours with **zero cost** and no API limits.

---

## What is already done

- Google Service Account created (`proof-collector@ykwhat-proof.iam.gserviceaccount.com`)
- Drive + Sheets APIs enabled
- Sheets and Proof Media Library folder shared with the service account as Editor

---

## Final Step — Add the Secret in GitHub

1. Go to:  
   https://github.com/yashdachawla-gif/ykwhat-proof-media-library/settings/secrets/actions

2. Click **New repository secret**

3. Name exactly:  
   `GOOGLE_SERVICE_ACCOUNT_JSON`

4. Value: Paste the **entire** content of the JSON key file you downloaded (the one that starts with `{"type": "service_account", ...}`)

5. Click **Add secret**

That’s the only secret needed. No Google Custom Search keys, no paid APIs.

---

## Test it

1. Go to the **Actions** tab of the repo  
   https://github.com/yashdachawla-gif/ykwhat-proof-media-library/actions

2. Select **Collect Proof Media** on the left

3. Click **Run workflow** → **Run workflow**

4. Wait 1–3 minutes and open the run to see the logs.

If successful you will see new files appear in:
- Drive → 10 - Proof Media Library → 01_Photos
- Proof Media INDEX sheet

After the first successful run, it will continue automatically every 4 hours.

---

## Notes

- Search is done with the free `ddgs` library (DuckDuckGo metasearch). No API key, no daily limits.
- A small delay is added between requests to stay polite.
- Only photos for now (video clips can be added later if needed).
