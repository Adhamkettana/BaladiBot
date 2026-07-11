# BaladiBot 🇪🇬

An AI-powered web application that explains academic or complex text in **Egyptian Arabic** and formats the output beautifully. Built purely with HTML, CSS, and Vanilla JavaScript, making it blindingly fast and free to host anywhere. Powered by Google's Gemini API directly from the browser.

## Features

- **Egyptian Arabic Explainer** — Paste any text and get a detailed, engaging explanation written in Egyptian Arabic dialect. The AI then formats the result with emojis, bold text, and clean structure.
- **Prompt Generator** — An interactive chat with an AI Prompt Engineer that helps you craft the perfect prompt through an iterative interview process.
- **No Backend Needed** — Each visitor enters their own Gemini API key. Keys are stored securely in the browser's `localStorage` and never touch a backend server. 
- **Premium UI** — Beautiful dark-mode glassmorphism design.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Architecture | Static Site (Client-Side Only) |
| AI | `@google/generative-ai` SDK |
| Frontend | Vanilla HTML, CSS, JavaScript |
| Markdown Parsing | `marked.js` |

## Getting Started (Local Development)

Because this is a static site, you don't even need to install Python, Node, or any dependencies!

1. Clone the repository or download the ZIP.
2. Open `index.html` in your web browser.
3. Paste your Gemini API Key in the sidebar.
4. Enjoy!

*(Note: If you run into CORS issues with local file loading in some strict browsers, you can run a simple local server: `python -m http.server 8000` and visit `http://localhost:8000`)*

## Deploying to Netlify (Free & Instant)

Since there is no backend, this site is perfectly suited for Netlify.

### Method 1: Drag and Drop
1. Go to [Netlify Drop](https://app.netlify.com/drop).
2. Drag and drop the `BaladiBot` folder onto the page.
3. Your site is live!

### Method 2: GitHub Integration
1. Push this code to a GitHub repository.
2. Log into [Netlify](https://www.netlify.com/).
3. Click **Add new site** -> **Import an existing project**.
4. Select GitHub, choose your repo.
5. Leave the Build Command and Publish directory blank (or set it to `/`).
6. Click **Deploy site**.

## Project Structure

```
BaladiBot/
├── index.html                  # The Egyptian Explainer page
├── prompt_generator.html       # The interactive Prompt Generator chat
├── css/
│   └── style.css               # Shared premium dark-mode styling
└── js/
    ├── api_key.js              # Manages saving/loading the API key
    ├── explainer.js            # Calls Gemini API and updates the Explainer UI
    └── prompt_generator.js     # Handles the interactive chat with Gemini
```

## License

MIT
