# 📘 BaladiBot

BaladiBot is a Streamlit multi-page application that provides useful AI tools powered by Google's Generative AI (Gemini). It currently features an Egyptian Arabic Explainer and an interactive Prompt Generator.

## Features
- **Egyptian Arabic Explainer**: Explains concepts natively in clear and easy-to-understand Egyptian Arabic. Includes a visual formatter that transforms the explanation into an engaging format using emojis, bullet points, and markdown styling.
- **Bi-directional Text Support**: Renders mixed Arabic (RTL) and English (LTR) text automatically.
- **Markdown Export**: Download your formatted explanations directly as a `.md` file.
- **Interactive Prompt Generator**: Work iteratively with an AI Prompt Engineer to craft the perfect prompt for your needs. Includes a conversational chat interface.

## Setup Instructions

### 1. Prerequisites
- Python 3.8 or higher.
- A valid [Google Gemini API Key](https://aistudio.google.com/app/apikey).

### 2. Installation
Navigate into the project directory:

```bash
cd BaladiBot
```

Install the required dependencies:
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the root directory and add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

### 4. Running the App
Start the Streamlit application by running:

```bash
streamlit run app.py
```

The application should automatically open in your default web browser.

## Tech Stack
- [Streamlit](https://streamlit.io/) for the frontend UI.
- [Google Generative AI](https://ai.google.dev/) for the underlying language models (`gemini-2.5-flash`).
- [python-dotenv](https://pypi.org/project/python-dotenv/) for managing environment variables.

