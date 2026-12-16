# JustFly Backend - REAL Flight Scraper API

This is the REAL backend API for JustFly Nigeria, featuring actual web scrapers for all 12 Nigerian airlines.

## Features

- ✅ REAL scrapers for 12 Nigerian airlines
- ✅ Actual flight data from airline websites
- ✅ Cloudflare bypass with 2Captcha
- ✅ Proxy support for Air Peace
- ✅ Streaming responses
- ✅ Concurrent scraping

## Airlines Supported

1. Air Peace (with proxy + captcha)
2. Arik Air
3. Aero Contractors
4. Ibom Air
5. NG Eagle
6. Max Air
7. United Nigeria
8. Rano Air
9. XeJet
10. Overland Airways
11. ValueJet
12. Green Africa

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy .env file and configure
cp .env.example .env

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
API Endpoints
GET /api/health/ - Health check

GET /api/airlines/ - List all airlines

GET /api/routes/ - List all cities

GET /api/search/stream/ - Stream REAL flight search results

GET /api/schedule/ - Get REAL flight schedules