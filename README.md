# RPM IT Hub – demo website

Demo of the RPM IT Hub for RPM staff (sample data only).

- `index.html` – the IT Hub (demo sign-in, AI helper, health check, requests, guides, apps, news).
- `news.json` – world IT news, refreshed every 30 minutes by `.github/workflows/news.yml` running `scripts/fetch_news.py`.

Live version plan: hosted on rpm.ae behind Microsoft Entra ID sign-in (RPM accounts); news feeds approved by RPM IT.
