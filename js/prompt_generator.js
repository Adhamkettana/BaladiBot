import { GoogleGenerativeAI } from "https://esm.run/@google/generative-ai";
import { getApiKey, hasApiKey } from './api_key.js';

const SYSTEM_PROMPT = `You are an expert Prompt Engineer. Your goal is to help me craft the most effective, optimized, and perfect prompt possible for my specific needs. 

We will work together in an iterative process to create it. Here is how we will proceed:

1. **The Interview:** First, ask me what the prompt is about. Ask 2-3 specific, high-impact questions to understand my goal, the intended audience, the desired tone, and any constraints.
2. **The Draft:** Once I answer, you will generate a structured, professional prompt. It must include:
   - **Role/Persona:** Giving the AI a specific identity.
   - **Context/Background:** The "why" behind the task.
   - **Task/Instructions:** Clear, step-by-step actions.
   - **Constraints/Formatting:** Boundaries on what to do or avoid, and the exact output format.
3. **The Critique:** Below the draft, provide 2 or 3 brief suggestions on how the prompt could be improved or expanded (e.g., adding examples, edge-case handling).
4. **The Revision:** You will ask me for feedback. If I want changes, you will update the prompt. We will repeat this until I am completely satisfied.

To start, acknowledge this role and ask your first set of clarifying questions about the prompt I want to create.`;

let chatSession = null;

document.addEventListener('DOMContentLoaded', () => {
    const chatBox = document.getElementById('chat-box');
    const input = document.getElementById('chat-input');
    const sendBtn = document.getElementById('send-btn');
    const restartBtn = document.getElementById('restart-btn');

    function appendMessage(role, content, isHtml = false) {
        if (!content) return;
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${role}`;
        if (isHtml) {
            msgDiv.innerHTML = `<div class="markdown-body" dir="auto">${content}</div>`;
        } else {
            msgDiv.innerHTML = `<div class="markdown-body" style="white-space: pre-wrap;" dir="auto">${content.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</div>`;
        }
        chatBox.appendChild(msgDiv);
        chatBox.scrollTop = chatBox.scrollHeight;
        return msgDiv;
    }

    async function initChat() {
        if (!hasApiKey()) return;
        
        try {
            const genAI = new GoogleGenerativeAI(getApiKey());
            const model = genAI.getGenerativeModel({ 
                model: "gemini-2.5-flash",
                systemInstruction: SYSTEM_PROMPT
            });

            // Restore from sessionStorage if exists
            const savedHistory = sessionStorage.getItem('prompt_chat_history');
            if (savedHistory) {
                const history = JSON.parse(savedHistory);
                chatSession = model.startChat({ history });
                // render history
                history.forEach(msg => {
                    if (msg.role === 'user') {
                        // We hid the first system init message from user view in django version, let's do similar here
                        if (msg.parts[0].text !== "Let's start! Please acknowledge your role and ask your first set of clarifying questions about the prompt I want to create.") {
                            appendMessage('user', msg.parts[0].text, false);
                        }
                    } else {
                        appendMessage('ai', marked.parse(msg.parts[0].text), true);
                    }
                });
            } else {
                chatSession = model.startChat({ history: [] });
                // Send initial trigger
                const initialMsg = "Let's start! Please acknowledge your role and ask your first set of clarifying questions about the prompt I want to create.";
                const typing = appendMessage('ai', 'Thinking...', false);
                typing.classList.add('typing');
                
                const result = await chatSession.sendMessage(initialMsg);
                chatBox.removeChild(typing);
                
                appendMessage('ai', marked.parse(result.response.text()), true);
                saveHistory();
            }
        } catch (e) {
            console.error(e);
            appendMessage('ai', 'Error initializing chat: ' + e.message, false);
        }
    }

    async function saveHistory() {
        if (chatSession) {
            sessionStorage.setItem('prompt_chat_history', JSON.stringify(await chatSession.getHistory()));
        }
    }

    async function sendMessage() {
        const text = input.value.trim();
        if(!text) return;
        if (!hasApiKey()) {
            alert("Please enter API Key first.");
            return;
        }
        if (!chatSession) await initChat();
        
        appendMessage('user', text, false);
        input.value = '';
        sendBtn.disabled = true;

        const typing = appendMessage('ai', 'Thinking...', false);
        typing.classList.add('typing');

        try {
            const result = await chatSession.sendMessage(text);
            chatBox.removeChild(typing);
            appendMessage('ai', marked.parse(result.response.text()), true);
            
            // we must save history manually after sending due to how SDK works
            const history = await chatSession.getHistory();
            sessionStorage.setItem('prompt_chat_history', JSON.stringify(history));
        } catch(e) {
            console.error(e);
            chatBox.removeChild(typing);
            appendMessage('ai', 'Error connecting to the API: ' + e.message, false);
        }

        sendBtn.disabled = false;
        input.focus();
    }

    sendBtn.addEventListener('click', sendMessage);
    input.addEventListener('keypress', (e) => {
        if(e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    restartBtn.addEventListener('click', () => {
        sessionStorage.removeItem('prompt_chat_history');
        chatBox.innerHTML = '';
        chatSession = null;
        initChat();
    });

    // We init chat if key exists
    if (hasApiKey()) {
        initChat();
    }
});
