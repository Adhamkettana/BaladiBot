# 📘 BaladiBot

BaladiBot is a Streamlit application that acts as an expert educator. It takes any input text, explains it in fluent Egyptian Arabic, and beautifully formats the output with emojis, bullet points, and markdown styling for high scannability. It utilizes Google's Generative AI (Gemini) models to both explain and format the content seamlessly.

## Features
- **Egyptian Arabic Explainer**: Explains concepts natively in clear and easy-to-understand Egyptian Arabic.
- **Visual Formatter**: Transforms the explanation into a visually engaging format using Gemini.
- **Bi-directional Text Support**: Renders mixed Arabic (RTL) and English (LTR) text automatically.
- **Markdown Export**: Download your formatted explanations directly as a `.md` file.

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

