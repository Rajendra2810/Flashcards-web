import google.generativeai as genai
import json
from django.conf import settings

# Configure Gemini
def configure_gemini():
    if not settings.GEMINI_API_KEY or 'your_api_key' in settings.GEMINI_API_KEY:
        return False
    genai.configure(api_key=settings.GEMINI_API_KEY)
    return True

def generate_flashcards_ai(source_text):
    """Generates a list of flashcards from source text using Gemini."""
    if not configure_gemini():
        return {"error": "Gemini API Key not configured in .env"}

    model = genai.GenerativeModel(settings.GEMINI_MODEL)
    
    prompt = f"""
    You are an expert educator. Create a JSON list of flashcards from the following text or topic.
    Each flashcard must have 'question' and 'answer' fields.
    Return ONLY a raw JSON array of objects.
    Structure: [{{"question": "...", "answer": "..."}}, ...]
    
    Source: {source_text}
    """

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:-3].strip()
        elif text.startswith("```"):
            text = text[3:-3].strip()
        
        data = json.loads(text)
        return data if isinstance(data, list) else data.get("flashcards", data.get("cards", []))
    except Exception as e:
        return {"error": f"Gemini Error: {str(e)}"}

def get_ai_explanation(question, user_answer, correct_answer):
    """Provides an explanation for a wrong answer using Gemini."""
    if not configure_gemini():
        return "AI Explanation unavailable: API Key not configured."

    model = genai.GenerativeModel(settings.GEMINI_MODEL)
    
    prompt = f"""
    The student is learning. Explain why the correct answer is "{correct_answer}" and why "{user_answer}" might be incorrect or is a common mistake.
    Keep it concise (2-3 sentences).
    
    Question: {question}
    """

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Gemini Error: {str(e)}"

def get_ai_chat_response(query, context=None):
    """Chatbot response for the study assistant using Gemini with specialized handlers."""
    if not configure_gemini():
        return "I'm ready to help, but your Gemini API Key is not set up! Please add it to the .env file."

    model = genai.GenerativeModel(settings.GEMINI_MODEL)
    
    # Prefix based on context or type of request
    system_intro = "You are 'FlashCard AI', a friendly and knowledgeable study assistant for students. "
    
    if "quiz" in query.lower():
        system_intro += "The user wants a quiz. Create a 5-question multiple choice quiz. Clearly label questions and options."
    elif "summarize" in query.lower():
        system_intro += "The user wants a summary. Provide a clear, bulleted summary of the key concepts."
    elif "trick" in query.lower() or "mnemonic" in query.lower():
        system_intro += "The user wants a memory trick. Create a catchy mnemonic or association to help them remember."
    else:
        system_intro += "Answer the student's question concisely and helpfully."

    if context:
        system_intro += f" Current study context: {context}"
    
    try:
        # Use a more direct generation for better chat feel
        response = model.generate_content(f"Instruction: {system_intro}\n\nStudent Query: {query}")
        return response.text.strip()
    except Exception as e:
        return f"Gemini encountered an error: {str(e)}"
