import { GoogleGenerativeAI } from "https://esm.run/@google/generative-ai";
import { getApiKey, hasApiKey } from './api_key.js';

const GEMINI_SYSTEM_PROMPT = `Please act as an expert educator who speaks fluent Egyptian Arabic. I want you to explain the text I will paste below. Follow these strict rules for your response:

1. Language: Write the entire explanation in natural, clear Egyptian Arabic (اللهجة المصرية العامية).
2. No Summarizing: Do NOT summarize, skip, or omit any information. Every single point, detail, and idea from the original text must be included and explained.
3. Tone: Make it easy to understand, engaging, and clear, as if you are explaining it to a friend, but maintain the technical or conceptual depth of the original content.`;

const OPENAI_SYSTEM_PROMPT = `You are a text formatting assistant. I will provide you with a piece of text. Your sole task is to format it and make it visually engaging using relevant emojis, bold text, and clean spacing. Strict Rules:

1. Do NOT summarize the text.
2. Do NOT rewrite, change, or delete any sentences, words, or details. Keep 100% of the original content.
3. Keep the original structure and meaning intact.
4. Only add emojis, bullet points, and text styling (like bolding key terms) to make it highly scannable and visually appealing.`;


document.addEventListener('DOMContentLoaded', () => {
    // Tab switching logic
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            e.target.classList.add('active');
            document.getElementById(e.target.dataset.target).classList.add('active');
        });
    });

    const runBtn = document.getElementById('run-btn');
    const clearBtn = document.getElementById('clear-btn');
    const sourceText = document.getElementById('source-text');
    const results = document.getElementById('results');
    const loading = document.getElementById('loading');
    const pasteBtn = document.getElementById('paste-btn');
    const copyMdBtn = document.getElementById('copy-md-btn');
    const copyTextBtn = document.getElementById('copy-text-btn');

    if (pasteBtn) {
        pasteBtn.addEventListener('click', async () => {
            try {
                const text = await navigator.clipboard.readText();
                sourceText.value = text;
            } catch (err) {
                alert('Failed to read clipboard contents. Please grant browser permissions or paste manually.');
            }
        });
    }

    async function handleCopy(button, isMarkdown) {
        const activeTabId = document.querySelector('.tab-btn.active').dataset.target;
        const activeContentDiv = document.getElementById(activeTabId);
        
        // Grab markdown from dataset if requested, else grab the rendered plain text
        const textToCopy = isMarkdown ? 
            (activeContentDiv.dataset.markdown || activeContentDiv.innerText) : 
            activeContentDiv.innerText;
        
        try {
            await navigator.clipboard.writeText(textToCopy);
            const originalText = button.innerHTML;
            button.innerHTML = '✅ Copied!';
            setTimeout(() => {
                button.innerHTML = originalText;
            }, 2000);
        } catch (err) {
            alert('Failed to copy text. Please select and copy manually.');
        }
    }

    if (copyMdBtn) {
        copyMdBtn.addEventListener('click', () => handleCopy(copyMdBtn, true));
    }
    
    if (copyTextBtn) {
        copyTextBtn.addEventListener('click', () => handleCopy(copyTextBtn, false));
    }

    clearBtn.addEventListener('click', () => {
        sourceText.value = '';
        results.classList.add('hidden');
    });

    runBtn.addEventListener('click', async () => {
        const text = sourceText.value.trim();
        if (!text) {
            alert('Please enter some text first.');
            return;
        }

        if (!hasApiKey()) {
            alert('API Key is missing. Please enter it in the sidebar.');
            return;
        }

        loading.classList.remove('hidden');
        results.classList.add('hidden');
        runBtn.disabled = true;

        try {
            const genAI = new GoogleGenerativeAI(getApiKey());
            
            // Step 1: Explain
            const explainModel = genAI.getGenerativeModel({ 
                model: "gemini-2.5-flash",
                systemInstruction: GEMINI_SYSTEM_PROMPT
            });
            const explainResult = await explainModel.generateContent(text);
            const explainedText = explainResult.response.text();

            // Step 2: Format
            const formatModel = genAI.getGenerativeModel({ 
                model: "gemini-2.5-flash",
                systemInstruction: OPENAI_SYSTEM_PROMPT
            });
            const formatResult = await formatModel.generateContent(explainedText);
            const formattedText = formatResult.response.text();

            // Render
            const rawDiv = document.getElementById('raw');
            const formattedDiv = document.getElementById('formatted');
            
            rawDiv.innerHTML = `<pre class="markdown-body">${explainedText}</pre>`;
            rawDiv.dataset.markdown = explainedText;
            
            formattedDiv.innerHTML = `<div dir="auto" class="markdown-body">${marked.parse(formattedText)}</div>`;
            formattedDiv.dataset.markdown = formattedText;
            
            results.classList.remove('hidden');

        } catch (error) {
            console.error(error);
            alert('Error connecting to Gemini API: ' + error.message);
        }

        loading.classList.add('hidden');
        runBtn.disabled = false;
    });
});
