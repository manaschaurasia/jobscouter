# Job Scout Agent

A starter Python agent for scraping job postings from multiple sources and sending WhatsApp alerts when a `gmail.com` contact or a Google Form link is found.

## Features

- daily job source scanning
- filters job posts with a Gmail contact email or Google Forms link
- WhatsApp alert support via Twilio
- configurable source list and notification settings

## Setup

1. Create a Python virtual environment:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Copy `config.example.yaml` to `config.yaml` and update your sources and WhatsApp settings.

4. Run the agent:
   ```bash
   python main.py
   ```

## Notes

- This repository provides starter scaffolding. Each source scraper should be implemented in `sources.py`.
- Supported source types:
  - `example`
  - `naukri`
  - `indeed`
  - `x_jobs`
  - `generic_html`
  - `rss`
  - `json_api`
- Set `gmail_only: false` and `google_form_only: false` to scrape and alert on general job postings instead of only Gmail/Form-based posts.
- The `profile` section in `config.yaml` can be used to match job posts to a specific candidate profile like Manas Chaurasia.
- WhatsApp alerts require a configured provider. Twilio is included as an example.
- Twilio WhatsApp template messages are supported via `content_sid` and optional `content_variables`.
- Meta WhatsApp Business API is also supported; set `provider: meta` and provide `access_token`, `phone_number_id`, and `to_number`.
- Use a scheduler such as Windows Task Scheduler, cron, or GitHub Actions to run daily.

## Run locally

From the repo root:

```bash
python main.py
```

The script will fetch enabled sources, filter posts, and send WhatsApp alerts only when `whatsapp.enabled: true` and your secrets are configured.

## Notes

- `remoteok_jobs` and `weworkremotely_jobs` are the most reliable sources in this setup.
- `indeed_jobs` and `x_jobs` are disabled by default because those sites often block automated requests.
- GitHub Actions will only work after you push the repo to GitHub and configure secrets.

## GitHub Actions

A workflow file is included at `.github/workflows/job-scraper.yml`.
It checks out the repo, installs dependencies, copies `config.example.yaml` to `config.yaml` if needed, and runs `python main.py`.
Set WhatsApp secrets in GitHub repository settings: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `WHATSAPP_FROM`, `WHATSAPP_TO`, `META_WHATSAPP_ACCESS_TOKEN`, and `META_PHONE_NUMBER_ID`.
