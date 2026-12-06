# Deploying Quantix to Render

Quantix runs as one Docker web service on Render and keeps using your own Supabase database.

1. Put the project on GitHub (your repo `ritsukasu/Quantix`). Never commit `.env`.
2. On render.com sign in with GitHub, then New > Blueprint, pick the repo. Render reads `render.yaml`.
   (Or New > Web Service > the repo > Language: Docker.)
3. Fill in the environment variables when asked:
   - `QUANTIX_DB_URL`: your Supabase Session pooler string with your database password
   - `SUPABASE_URL`: `https://pjtdacacvurmrqhbfxkl.supabase.co`
   - `SUPABASE_SERVICE_KEY`: the secret key from Supabase > Project Settings > API Keys
   Optional: `RESEND_API_KEY` and `MAIL_FROM` for real email.
4. Deploy. The first build takes several minutes. When it is live, open the `onrender.com` address, sign in as admin, and check the dashboard shows your products.

Notes
- The site's own address is filled in automatically at start-up from Render, so a changed `onrender.com` address needs no edits.
- The Docker build compiles the web frontend once, so the server starts in seconds and fits the free 512 MB plan.
- The free plan sleeps after a period of no visits, so the first visit afterwards is slow. A paid plan stays on.
- Uploaded photos, videos and avatars go to Supabase Storage, so they survive redeploys.
- Migrations run on start and are safe to repeat. Set the admin password with `python scripts/set_admin_password.py` on your computer before or after deploying.
