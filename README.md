# ASAD RAI — Premium Full-Stack Personal Portfolio Website

A production-ready, responsive, single-page personal portfolio built with **HTML5, CSS3, Vanilla JavaScript (ES6+), Django Templates, Python, Django, Django REST Framework, and PostgreSQL**.

Featuring an **Obsidian Black (`#08080C`)**, **Electric Purple (`#6D28D9`)**, and **Laser Neon Green (`#39FF14`)** glassmorphic design system, dual counter-rotating circular skills orbit around Asad's real portrait, GSAP scroll animations, interactive modal document previews (PDF.js & Mammoth.js), and a private custom CMS dashboard.

---

## Key Features

- **Single-Page Responsive Portfolio (7 Sections):** Home, Experience, Internships, Achievements, Certificates, Education, and Contact.
- **Actual Portrait in Navbar & Hero:** Optimized transparent-background WebP/PNG copies created strictly from the original `Main image.png` (original file untouched).
- **Signature Rotating Circular Skills Orbit:** Dual counter-rotating rings with upright, glassy, balanced skill badges managed via the Admin Dashboard; pauses on hover and respects `prefers-reduced-motion`.
- **Verified Initial Content Importer:** Automatically reads all 10 verified certificates in `Certificates Received/` (read-only), generates WebP preview thumbnails for PDFs and JPEGs, and imports verified profile, education, experience, and internship entries.
- **Zero Fabricated Credentials:** Unconfirmed items (such as the Salva Group draft internship, contact email, WhatsApp number, and social URLs) are left blank or unpublished drafts until verified in the dashboard.
- **Private Admin Dashboard (`/dashboard/`):** Full CRUD, publish/unpublish toggle, display reordering, centralized document upload/visibility control, profile & hero editor, contact message inbox, and SEO settings.
- **Hardened Security:**
  - Private document storage (`private_media/`) outside public `MEDIA_ROOT`.
  - Strict file upload validation: allowlisted extensions, 15 MB limit, magic-byte signatures, DOCX zip structure & zip-bomb guard, UUID randomized filenames, and safe `Content-Disposition` headers.
  - CSRF protection, `django-axes` brute-force login lockout, HttpOnly session cookies, CSP headers, `Permissions-Policy`, `X-Content-Type-Options: nosniff`, honeypot + rate-limited contact form.
- **SEO & Performance:** Semantic HTML5, Open Graph / Twitter metadata, Schema.org `Person` JSON-LD, `/sitemap.xml`, `/robots.txt`, WhiteNoise static compression, and WebP lazy-loaded previews.

---

## Technology Stack

- **Frontend:** HTML5, CSS3 (Custom Properties, Grid, Flexbox), Vanilla JS (ES6+), Django Templates, Lucide Icons, GSAP + ScrollTrigger, PDF.js, Mammoth.js.
- **Backend:** Python 3.13, Django 5.1, Django REST Framework, django-axes, django-csp, django-cors-headers.
- **Database:** PostgreSQL (production via `DATABASE_URL` / Docker), SQLite fallback for local development when Postgres is not running.
- **Media & PDF Rendering:** Pillow, pypdfium2 (first-page PDF thumbnail generation).
- **Deployment:** Gunicorn, WhiteNoise, Docker & Docker Compose, Nginx, Render.com Blueprint (`render.yaml`).

---

## Database Models Overview

| App | Model | Purpose |
|---|---|---|
| `core` | `WebsiteSettings` | Singleton global settings: branding, WhatsApp number, contact email, availability badge, SEO metadata. |
| `portfolio` | `Profile` | Primary identity, designation, hero intro, bio, portrait images, linked CV document, CTA labels. |
| `portfolio` | `Skill` | Technical & professional skills, stage (`Practical`, `Working`, `Learning`), orbit ring placement, accent color. |
| `portfolio` | `SocialLink` | Configurable social & professional profile links. |
| `experience` | `Experience` | Work/teaching timeline with role progression, responsibilities, highlights, and supporting docs. |
| `internships` | `Internship` | Institutional internships with category filtering, duration, reference number, skills gained, and certificate link. |
| `achievements` | `Achievement` | Verified awards, gold medals, distinctions, and recognitions with proof documents/images. |
| `certificates` | `Certificate` | Verified credentials linked to centralized `Document` records, credential ID, and external verification URLs. |
| `education` | `Education` | Academic degrees, period, CGPA/percentage, studied subject areas, and supporting documents. |
| `documents` | `Document` | Centralized validated file store under `private_media/` with Public/Private visibility enforcement. |
| `contact` | `ContactMessage` | Validated visitor inquiries with read/archive flags, IP/user-agent metadata, and email notification status. |

---

## Project Structure

```text
professional-portfolio/
├── config/
│   ├── settings/           # base.py, development.py, production.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   ├── core/               # WebsiteSettings, validators, middleware, sitemap, management commands
│   ├── portfolio/          # Profile, Skill, SocialLink, single-page view & DRF API
│   ├── experience/
│   ├── internships/
│   ├── achievements/
│   ├── certificates/
│   ├── education/
│   ├── documents/          # Secure preview/download endpoints & private storage
│   ├── contact/            # Contact form, spam protection, rate limiting, email alerts
│   └── dashboard/          # Custom Obsidian/Purple/Neon CMS dashboard
├── templates/              # Base, portfolio partials, dashboard, errors, robots.txt
├── static/                 # Modular CSS (variables..dashboard), JS, optimized portraits
├── tests/                  # Models, views, security, and upload validation tests
├── nginx/nginx.conf
├── Dockerfile
├── docker-compose.yml
├── gunicorn.conf.py
├── render.yaml
├── requirements.txt
└── .env.example
```

---

## Local Setup (Windows PowerShell)

```powershell
# 1. Navigate to the project folder
cd "professional-portfolio"

# 2. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 3. Copy environment template and adjust values if needed
Copy-Item .env.example .env

# 4. Run database migrations
python manage.py migrate

# 5. Import verified profile content & all 10 certificates (read-only)
python manage.py import_initial_content

# 6. Create your private administrator account (never committed to Git!)
python manage.py create_initial_admin --username admin --email you@example.com --password "YourStrongPassword!123"

# 7. Start the development server
python manage.py runserver
```

- **Public Portfolio:** `http://127.0.0.1:8000/`
- **Custom Admin Dashboard:** `http://127.0.0.1:8000/dashboard/`
- **Django Admin (Superuser):** `http://127.0.0.1:8000/admin/`
- **Public Read-Only API:** `http://127.0.0.1:8000/api/v1/portfolio/`
- **Health Check:** `http://127.0.0.1:8000/health/`

---

## Managing Content & Uploading Files

Sign in at `/dashboard/`:

1. **Profile & Hero:** Update your name, headline, bio, hero image, navbar avatar, or link an approved public CV uploaded in **Documents**.
2. **Skills & Orbit:** Add, edit, reorder, or assign skills to Inner Ring (1) or Outer Ring (2), and choose Purple or Laser Neon Green accents.
3. **Certificates & Internships:** Upload PDF/DOCX/JPG/PNG files under **Documents** (`Public` for visitors, `Private` for admin-only records), then attach them to Certificates, Internships, Experience, or Education entries.
4. **Salva Group Internship Draft:** Review and confirm completed responsibilities under **Internships**, then toggle **Draft → Published** when ready.
5. **Contact Email & WhatsApp:** Configure both inside **Settings & SEO**. The floating WhatsApp button automatically activates the official `https://wa.me/<number>` link once set.

---

## Configuring Email Notifications

In `.env` (or your hosting provider's environment variables):

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-gmail-app-password
DEFAULT_FROM_EMAIL=your-email@gmail.com
ADMIN_NOTIFICATION_EMAIL=your-email@gmail.com
```

> Use an **App Password** (never your primary account password) and never commit `.env` to Git.

---

## Running Automated Tests

```powershell
python manage.py test tests --verbosity=2
```

---

## Production Deployment

### Option A: Render.com (Recommended — Built-in PostgreSQL & HTTPS)
1. Push `professional-portfolio/` to a private or public GitHub repository (ensure `.env`, `db.sqlite3`, and `private_media/` stay ignored by `.gitignore`).
2. Create a new **Blueprint** on Render using `render.yaml` — it provisions PostgreSQL, runs migrations, collects static assets, and starts Gunicorn with HTTPS automatically.
3. Set `DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `SITE_URL`, and SMTP email variables in the Render dashboard.
4. Run `python manage.py create_initial_admin` and upload your persistent media (for ephemeral cloud disks, consider attaching a Render Persistent Disk or switching Django `STORAGES` to S3 / Cloudflare R2).

### Option B: Docker Compose (VPS / Self-Hosted with PostgreSQL & Nginx)
```bash
cp .env.example .env
# Edit .env: set DJANGO_ENV=production, DJANGO_DEBUG=False, DJANGO_SECRET_KEY, POSTGRES_PASSWORD, ALLOWED_HOSTS, SITE_URL
docker compose up --build -d
docker compose exec web python manage.py create_initial_admin --username admin --email you@example.com --password "YourStrongPassword!123"
```
Configure HTTPS termination with Certbot / Caddy / Cloudflare in front of Nginx, then verify `SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`, and `CSRF_COOKIE_SECURE=True`.

---

## Security Checklist Before Going Live

- [ ] `DJANGO_ENV=production` and `DJANGO_DEBUG=False`
- [ ] Strong unique `DJANGO_SECRET_KEY` (50+ random characters)
- [ ] Real `DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and `SITE_URL`
- [ ] HTTPS enabled with valid TLS certificate (`SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`)
- [ ] PostgreSQL backups scheduled (`pg_dump`)
- [ ] `.env` and `private_media/` excluded from Git and public web directories
- [ ] Private documents marked **Private** in the Admin Dashboard

---

## Design Customization

All brand colors, typography, radii, shadows, and animation timings live in one file:
`static/css/variables.css`. Update `--accent-purple`, `--accent-green`, or `--bg-obsidian` there to re-theme the entire site instantly.
