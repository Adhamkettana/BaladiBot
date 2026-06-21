import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import google.generativeai as genai
import markdown

GEMINI_EXPLAIN_MODEL = "gemini-2.5-flash"
GEMINI_FORMAT_MODEL = "gemini-2.5-flash"

GEMINI_SYSTEM_PROMPT = """Please act as an expert educator who speaks fluent Egyptian Arabic. I want you to explain the text I will paste below. Follow these strict rules for your response:

1. Language: Write the entire explanation in natural, clear Egyptian Arabic (اللهجة المصرية العامية).
2. No Summarizing: Do NOT summarize, skip, or omit any information. Every single point, detail, and idea from the original text must be included and explained.
3. Tone: Make it easy to understand, engaging, and clear, as if you are explaining it to a friend, but maintain the technical or conceptual depth of the original content."""

OPENAI_SYSTEM_PROMPT = """You are a text formatting assistant. I will provide you with a piece of text. Your sole task is to format it and make it visually engaging using relevant emojis, bold text, and clean spacing. Strict Rules:

1. Do NOT summarize the text.
2. Do NOT rewrite, change, or delete any sentences, words, or details. Keep 100% of the original content.
3. Keep the original structure and meaning intact.
4. Only add emojis, bullet points, and text styling (like bolding key terms) to make it highly scannable and visually appealing."""

PROMPT_GEN_SYSTEM_PROMPT = """You are an expert Prompt Engineer. Your goal is to help me craft the most effective, optimized, and perfect prompt possible for my specific needs. 

We will work together in an iterative process to create it. Here is how we will proceed:

1. **The Interview:** First, ask me what the prompt is about. Ask 2-3 specific, high-impact questions to understand my goal, the intended audience, the desired tone, and any constraints.
2. **The Draft:** Once I answer, you will generate a structured, professional prompt. It must include:
   - **Role/Persona:** Giving the AI a specific identity.
   - **Context/Background:** The "why" behind the task.
   - **Task/Instructions:** Clear, step-by-step actions.
   - **Constraints/Formatting:** Boundaries on what to do or avoid, and the exact output format.
3. **The Critique:** Below the draft, provide 2 or 3 brief suggestions on how the prompt could be improved or expanded (e.g., adding examples, edge-case handling).
4. **The Revision:** You will ask me for feedback. If I want changes, you will update the prompt. We will repeat this until I am completely satisfied.

To start, acknowledge this role and ask your first set of clarifying questions about the prompt I want to create."""

def explainer_view(request):
    api_key = request.session.get('gemini_api_key', '')
    return render(request, 'core/explainer.html', {'api_key': api_key})

def prompt_generator_view(request):
    api_key = request.session.get('gemini_api_key', '')
    if 'prompt_chat_history' not in request.session:
        request.session['prompt_chat_history'] = []
    return render(request, 'core/prompt_generator.html', {
        'api_key': api_key,
        'chat_history': request.session.get('prompt_chat_history', [])
    })

@csrf_exempt
def set_api_key(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        api_key = data.get('api_key', '').strip()
        request.session['gemini_api_key'] = api_key
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

@csrf_exempt
def api_explain(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid method'}, status=400)
    
    data = json.loads(request.body)
    user_text = data.get('text', '').strip()
    api_key = request.session.get('gemini_api_key')

    if not api_key:
        return JsonResponse({'error': 'API Key is missing. Please set it in the sidebar.'}, status=403)
    if not user_text:
        return JsonResponse({'error': 'Please provide text to explain.'}, status=400)

    try:
        genai.configure(api_key=api_key)
        
        # Step 1
        explain_model = genai.GenerativeModel(
            model_name=GEMINI_EXPLAIN_MODEL,
            system_instruction=GEMINI_SYSTEM_PROMPT,
        )
        explanation_response = explain_model.generate_content(user_text)
        explained_text = explanation_response.text

        # Step 2
        format_model = genai.GenerativeModel(
            model_name=GEMINI_FORMAT_MODEL,
            system_instruction=OPENAI_SYSTEM_PROMPT,
        )
        format_response = format_model.generate_content(explained_text)
        formatted_text = format_response.text
        
        # Convert markdown to html for frontend rendering if needed, 
        # but we can return raw markdown and let frontend handle it,
        # or we return both. We will return html as well.
        
        return JsonResponse({
            'raw_output': explained_text,
            'final_output': formatted_text,
            'html_output': markdown.markdown(formatted_text, extensions=['extra', 'nl2br'])
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
def api_chat(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid method'}, status=400)
        
    data = json.loads(request.body)
    user_message = data.get('message', '').strip()
    action = data.get('action', 'chat') # 'clear' or 'chat' or 'init'
    api_key = request.session.get('gemini_api_key')
    
    if not api_key:
        return JsonResponse({'error': 'API Key is missing.'}, status=403)
        
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=PROMPT_GEN_SYSTEM_PROMPT,
        )
        
        if action == 'clear':
            request.session['prompt_chat_history'] = []
            return JsonResponse({'status': 'cleared'})
            
        history = request.session.get('prompt_chat_history', [])
        
        if action == 'init' and not history:
            initial_msg = "Let's start! Please acknowledge your role and ask your first set of clarifying questions about the prompt I want to create."
            chat = model.start_chat(history=[])
            response = chat.send_message(initial_msg)
            
            history = [
                {"role": "user", "parts": [initial_msg], "hidden": True},
                {"role": "model", "parts": [response.text], "hidden": False}
            ]
            request.session['prompt_chat_history'] = history
            return JsonResponse({'history': history})
            
        if action == 'chat' and user_message:
            # Build history for gemini
            gemini_history = [{"role": msg["role"], "parts": msg["parts"]} for msg in history]
            chat = model.start_chat(history=gemini_history)
            response = chat.send_message(user_message)
            
            history.append({"role": "user", "parts": [user_message], "hidden": False})
            history.append({"role": "model", "parts": [response.text], "hidden": False})
            request.session['prompt_chat_history'] = history
            
            # also return the converted HTML for easier display
            html_text = markdown.markdown(response.text, extensions=['extra', 'nl2br'])
            return JsonResponse({
                'text': response.text,
                'html': html_text,
                'role': 'model'
            })
            
        return JsonResponse({'history': history})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
