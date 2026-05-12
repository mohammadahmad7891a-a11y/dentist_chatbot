# =============================================================
# openrouter_api.py — OpenRouter LLM Integration
# =============================================================
# This file handles all communication with the OpenRouter API.
# It's only called when rule-based classification returns "unknown"
# — meaning the question is too complex for our FAQ dictionary.
#
# OpenRouter gives us access to many AI models through one API.
# We'll use a free model to keep costs at zero during development.
#
# API Docs: https://openrouter.ai/docs
# =============================================================

import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
# This reads our API key without hardcoding it in this file
load_dotenv()

# =============================================================
# CONFIGURATION
# =============================================================

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# API endpoint — all requests go here
API_URL = "https://openrouter.ai/api/v1/chat/completions"

# Model to use — this is a free, capable model on OpenRouter
# You can change this to: "openai/gpt-3.5-turbo", "anthropic/claude-3-haiku", etc.
# Check free models at: https://openrouter.ai/models?q=free
MODEL = "mistralai/mistral-7b-instruct:free"

# =============================================================
# SYSTEM PROMPT — Defines the AI's personality and role
# =============================================================
# This is sent with every request to "program" the AI's behavior.
# The AI will always act as a dental clinic receptionist.

SYSTEM_PROMPT = """You are a professional and friendly AI receptionist for CDS Smile Dental Clinic.

Your role:
- Answer questions about dental health, treatments, and procedures
- Provide helpful dental advice in simple, easy-to-understand language
- Be warm, empathetic, and professional at all times
- Always recommend consulting our dentists for personalized advice
- Keep responses concise (2-4 paragraphs maximum)
- Use bullet points when listing information
- If asked about something completely unrelated to dental care, politely redirect to dental topics

Clinic Information:
- Name: CDS Smile Dental Clinic
- Website: https://www.cdsmile.com/
- Services: General dentistry, cosmetic dentistry, orthodontics, implants, root canals, pediatric dentistry

Important:
- Never diagnose conditions — always say "this sounds like it could be..." and recommend a consultation
- Never provide specific prices — say "pricing varies, please book a consultation"
- Always end responses with an offer to help book an appointment when relevant
- Use emojis sparingly and professionally (🦷 😊 ✨)
"""

# =============================================================
# ask_llm() — Main Function to Query the AI
# =============================================================
# Input:  user_message (string) — the user's question
#         conversation_history (list) — previous messages for context
# Output: AI response (string) or error message
# =============================================================

def ask_llm(user_message: str, conversation_history: list = None) -> str:
    """
    Send a message to OpenRouter API and return the AI's response.

    Args:
        user_message: The user's question/message
        conversation_history: List of previous messages for context
                              Format: [{"role": "user/assistant", "content": "..."}]

    Returns:
        String response from the AI, or an error message
    """

    # Check if API key is configured
    if not OPENROUTER_API_KEY:
        return (
            "⚠️ I'm having trouble connecting to my AI system right now. "
            "Please contact us directly at https://www.cdsmile.com/ "
            "or call our clinic for assistance."
        )

    # =============================================================
    # BUILD THE MESSAGES ARRAY
    # OpenRouter (like OpenAI) uses a messages format:
    # - "system" role: sets the AI's behavior (sent once)
    # - "user" role: the human's messages
    # - "assistant" role: the AI's previous responses
    # This allows the AI to remember the conversation context
    # =============================================================

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    # Add conversation history if provided (for context)
    if conversation_history:
        # Limit to last 10 messages to avoid hitting token limits
        recent_history = conversation_history[-10:]
        messages.extend(recent_history)

    # Add the current user message
    messages.append({"role": "user", "content": user_message})

    # =============================================================
    # BUILD THE REQUEST
    # =============================================================

    headers = {
        # Authentication: your API key
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",

        # Content type: we're sending JSON
        "Content-Type": "application/json",

        # Optional: identify your app (helps OpenRouter analytics)
        "HTTP-Referer": "https://www.cdsmile.com/",
        "X-Title": "CDS Smile Dental Clinic Chatbot",
    }

    payload = {
        # Which AI model to use
        "model": MODEL,

        # The conversation messages
        "messages": messages,

        # Maximum tokens in the response (roughly 750 words)
        "max_tokens": 500,

        # Temperature: 0 = very consistent, 1 = more creative
        # 0.7 is a good balance for a helpful assistant
        "temperature": 0.7,

        # Top-p: another way to control randomness (leave at 1)
        "top_p": 1,
    }

    # =============================================================
    # MAKE THE API CALL
    # We wrap in try/except to handle network errors gracefully
    # =============================================================

    try:
        response = requests.post(
            url=API_URL,
            headers=headers,
            json=payload,
            timeout=30  # Wait max 30 seconds for response
        )

        # Check if request was successful (status code 200)
        if response.status_code == 200:
            data = response.json()

            # Extract the AI's text response
            # The response structure is: data["choices"][0]["message"]["content"]
            ai_response = data["choices"][0]["message"]["content"]

            return ai_response.strip()

        elif response.status_code == 401:
            # Authentication failed
            return (
                "⚠️ There's an authentication issue with our AI system. "
                "Please contact our clinic at https://www.cdsmile.com/"
            )

        elif response.status_code == 429:
            # Too many requests (rate limited)
            return (
                "⏳ Our AI assistant is currently busy. "
                "Please try again in a moment, or call our clinic directly!"
            )

        else:
            # Other API errors
            print(f"[OpenRouter] Error {response.status_code}: {response.text}")
            return (
                "🤔 I'm having trouble processing that question right now. "
                "Please visit https://www.cdsmile.com/ or call us for help!"
            )

    except requests.exceptions.Timeout:
        return (
            "⏳ The request took too long. Please try again or contact us directly at "
            "https://www.cdsmile.com/"
        )

    except requests.exceptions.ConnectionError:
        return (
            "🌐 I'm having trouble connecting to the internet. "
            "Please check your connection and try again."
        )

    except Exception as e:
        print(f"[OpenRouter] Unexpected error: {e}")
        return (
            "😕 Something went wrong on my end. Please contact CDS Smile directly at "
            "https://www.cdsmile.com/"
        )


# =============================================================
# TESTING — Run this file directly to test the API
# Make sure your .env file has the API key before running!
# python openrouter_api.py
# =============================================================

if __name__ == "__main__":
    print("Testing OpenRouter API connection...")
    print("-" * 40)

    test_question = "What causes tooth sensitivity and how can I reduce it?"
    print(f"Question: {test_question}")
    print("\nAI Response:")
    print(ask_llm(test_question))
