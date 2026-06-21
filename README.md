# BaladiBot 🇪🇬

An AI-powered web application that explains academic or complex text in **Egyptian Arabic** and formats the output beautifully. Built with Django and powered by Google's Gemini API.

## Features

- **Egyptian Arabic Explainer** — Paste any text and get a detailed, engaging explanation written in Egyptian Arabic dialect. The AI then formats the result with emojis, bold text, and clean structure.
- **Prompt Generator** — An interactive chat with an AI Prompt Engineer that helps you craft the perfect prompt through an iterative interview process.
- **Per-session API Key** — Each visitor enters their own Gemini API key. Keys are stored securely in the user's session, never on disk.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 6 |
| AI | Google Gemini 2.5 Flash |
| Frontend | Vanilla HTML, CSS, JavaScript |
| Static Files | WhiteNoise |
| Production Server | Gunicorn |

## Getting Started (Local Development)

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/BaladiBot.git
cd BaladiBot

# 2. Create a virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create a .env file for local development
echo "DEBUG=True" > .env
echo "DJANGO_SECRET_KEY=your-random-secret-key-here" >> .env

# 5. Run migrations
python manage.py migrate

# 6. Start the development server
python manage.py runserver
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000) and enter your Gemini API key in the sidebar.

## Deploying to Render (Free)

1. Push this repo to GitHub.
2. Go to [render.com](https://render.com) → **New Web Service**.
3. Connect your GitHub repo.
4. Set the following:
   - **Build Command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
   - **Start Command:** `gunicorn baladi_project.wsgi`
5. Add these **Environment Variables**:
   - `DJANGO_SECRET_KEY` — Generate one at [djecrety.ir](https://djecrety.ir/)
   - `ALLOWED_HOSTS` — Your Render URL, e.g. `baladibot.onrender.com`
   - `CSRF_TRUSTED_ORIGINS` — `https://baladibot.onrender.com`
   - `DEBUG` — `False`
6. Click **Deploy**. Your site will be live in a few minutes.

## Project Structure

```
BaladiBot/
├── baladi_project/       # Django project settings & config
│   ├── settings.py       # Production-ready settings (env-based)
│   ├── urls.py           # Root URL config
│   └── wsgi.py           # WSGI entry point
├── core/                 # Main application
│   ├── views.py          # All views & API endpoints
│   └── urls.py           # App URL routes
├── templates/core/       # HTML templates
│   ├── base.html         # Base layout (sidebar + nav)
│   ├── explainer.html    # Explainer page
│   └── prompt_generator.html  # Chat page
├── static/core/css/      # CSS styles
│   └── style.css         # Dark mode glassmorphism design
├── Procfile              # Deployment start command
├── runtime.txt           # Python version
├── requirements.txt      # Dependencies
└── manage.py             # Django management script
```

## License

MIT
