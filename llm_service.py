import os
import json
from pypdf import PdfReader
from google import genai
from google.genai import types

def get_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    return genai.Client(api_key=api_key)

def load_knowledge_base():
    context = ""
    if os.path.exists("knowledge_base.txt"):
        with open("knowledge_base.txt", "r", encoding="utf-8") as f:
            context += f.read() + "\n\n"
    if os.path.exists("uploaded_docs.pdf"):
        try:
            reader = PdfReader("uploaded_docs.pdf")
            for page in reader.pages:
                context += (page.extract_text() or "") + "\n"
        except Exception:
            pass
    return context if context.strip() else "We are Codenixia, an AI and Software Development training and automation company."

def generate_chat_response(chat_history, user_query):
    client = get_client()
    kb = load_knowledge_base()
    
    system_instruction = (
        "You are an intelligent AI Business Assistant for Codenixia. "
        "Use the KNOWLEDGE BASE below to answer questions accurately. "
        "If the user shows buying/enrollment intent (asking about fees, joining, callbacks, or custom projects), "
        "answer helpfully AND add '[SHOW_LEAD_FORM]' at the very end of your response.\n\n"
        f"KNOWLEDGE BASE:\n{kb}"
    )

    formatted_contents = []
    for msg in chat_history:
        role = "user" if msg["role"] == "user" else "model"
        formatted_contents.append(
            types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])])
        )
    formatted_contents.append(
        types.Content(role="user", parts=[types.Part.from_text(text=user_query)])
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=formatted_contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.3,
        )
    )
    return response.text

def analyze_and_draft_lead(name, interest, message):
    client = get_client()
    prompt = f"""
    Analyze this incoming business lead and return a JSON object with:
    1. "lead_score": "Hot", "Warm", or "Cold"
    2. "ai_summary": 1-sentence summary of user intent
    3. "suggested_action": Best next step for sales team (e.g., "Call within 2 hours", "Send brochure")
    4. "email_body": Professional 3-4 line personalized follow-up email to {name} regarding {interest}.

    Lead Message: "{message}"
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.3
        )
    )
    return json.loads(response.text)