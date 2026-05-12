# =============================================================
# intents.py — Rule-Based Intent Classifier
# =============================================================
# This file detects WHAT the user wants (their "intent") by
# scanning their message for specific keywords.
#
# HOW IT WORKS:
# 1. User types a message
# 2. We convert it to lowercase
# 3. We check it against keyword lists
# 4. We return the matching intent name
# 5. app.py uses the intent to pick the right response
#
# This runs BEFORE the LLM — saving API costs for simple questions!
# =============================================================

import re

# =============================================================
# INTENT KEYWORD MAP
# Each key = intent name (matches FAQ keys or special handlers)
# Each value = list of keywords/phrases that trigger that intent
# =============================================================

INTENT_KEYWORDS = {
    # Greetings
    "greeting": [
        "hello", "hi", "hey", "good morning", "good afternoon",
        "good evening", "howdy", "greetings", "salam", "assalam",
        "start", "help me", "what can you do"
    ],

    # Farewells
    "goodbye": [
        "bye", "goodbye", "see you", "take care", "later",
        "exit", "quit", "that's all", "no more questions"
    ],

    # Thank you
    "thanks": [
        "thank", "thanks", "thank you", "thankyou", "appreciated",
        "great help", "helpful", "awesome", "perfect"
    ],

    # Clinic hours
    "hours": [
        "hour", "hours", "open", "opening", "timing", "timings",
        "time", "when", "schedule", "working hours", "office hours",
        "close", "closing", "available"
    ],

    # Location/Address
    "location": [
        "location", "address", "where", "directions", "how to get",
        "map", "clinic address", "find you", "situated", "near"
    ],

    # Contact
    "contact": [
        "contact", "phone", "call", "email", "reach", "number",
        "telephone", "whatsapp", "message you"
    ],

    # Services overview
    "services": [
        "services", "service", "offer", "treatment", "treatments",
        "procedure", "procedures", "what do you", "what can you treat",
        "speciality", "specialty"
    ],

    # Teeth whitening
    "whitening": [
        "whiten", "whitening", "bleach", "bleaching", "bright",
        "brighter teeth", "stain", "yellow teeth", "white teeth"
    ],

    # Dental implants
    "implants": [
        "implant", "implants", "missing tooth", "missing teeth",
        "replace tooth", "artificial tooth", "permanent tooth"
    ],

    # Braces / Orthodontics
    "braces": [
        "brace", "braces", "orthodont", "invisalign", "aligner",
        "aligners", "crooked", "straighten", "teeth alignment",
        "gap teeth", "overbite", "underbite"
    ],

    # Root canal
    "root_canal": [
        "root canal", "root treatment", "nerve", "pulp",
        "infected tooth", "abscess", "severe pain", "tooth infection"
    ],

    # Dental cleaning
    "cleaning": [
        "clean", "cleaning", "scaling", "polish", "polishing",
        "tartar", "plaque", "prophylaxis", "routine checkup"
    ],

    # Emergency
    "emergency": [
        "emergency", "urgent", "broken tooth", "knocked out",
        "swelling", "jaw pain", "bleeding", "accident",
        "chipped tooth", "fell", "trauma"
    ],

    # Pricing / Cost
    "cost": [
        "cost", "price", "fee", "fees", "charge", "charges",
        "how much", "rate", "rates", "expensive", "affordable",
        "budget", "pricing", "payment"
    ],

    # Insurance
    "insurance": [
        "insurance", "insure", "coverage", "covered", "panel",
        "plan", "cashless", "reimburse", "medical card"
    ],

    # Parking
    "parking": [
        "park", "parking", "car park", "vehicle", "where to park"
    ],

    # Pain / Toothache
    "pain": [
        "pain", "ache", "toothache", "hurt", "hurts", "sore",
        "sensitive", "sensitivity", "throbbing", "painful"
    ],

    # Children / Pediatric
    "children": [
        "child", "children", "kid", "kids", "baby", "infant",
        "pediatric", "paediatric", "toddler", "young"
    ],

    # Appointment booking
    "appointment": [
        "appointment", "book", "booking", "schedule", "slot",
        "visit", "consult", "consultation", "reserve", "available slot",
        "see a doctor", "see a dentist", "meet"
    ],

    # Reminder
    "reminder": [
        "remind", "reminder", "reminders", "notify", "notification",
        "don't forget", "send reminder", "appointment reminder"
    ],
}

# =============================================================
# PATIENT DATA COLLECTION STATES
# These track what info we've already collected from the patient
# =============================================================

COLLECTING_STATES = [
    "collecting_name",
    "collecting_phone",
    "collecting_date",
    "collecting_issue",
]

# =============================================================
# classify_intent() — Main Function
# =============================================================
# Input:  user_message (string) — what the user typed
# Output: intent name (string) — e.g., "hours", "appointment", "unknown"
#
# Returns "unknown" if no keyword match found → goes to LLM
# =============================================================

def classify_intent(user_message: str) -> str:
    """
    Classify user message into a known intent using keyword matching.
    Returns the intent name or 'unknown' if no match is found.
    """

    # Step 1: Clean the message
    # Convert to lowercase so "HOURS" and "hours" both match
    message = user_message.lower().strip()

    # Step 2: Remove punctuation to improve matching
    # e.g., "hours?" becomes "hours"
    message = re.sub(r'[^\w\s]', ' ', message)

    # Step 3: Check each intent's keywords
    for intent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            # Use word boundary matching for accuracy
            # This prevents "brace" from matching "embrace"
            if re.search(r'\b' + re.escape(keyword) + r'\b', message):
                return intent  # Found a match! Return intent name immediately

    # Step 4: No keyword matched → return "unknown"
    # app.py will send "unknown" intents to the LLM
    return "unknown"


# =============================================================
# is_collecting_patient_info() — Check if we're mid-collection
# =============================================================
# When booking an appointment, we ask questions one by one.
# This checks if we're still in that collection process.
# =============================================================

def is_collecting_patient_info(session_state: str) -> bool:
    """Check if the chatbot is currently collecting patient details."""
    return session_state in COLLECTING_STATES


# =============================================================
# TESTING — Run this file directly to test classification
# python intents.py
# =============================================================

if __name__ == "__main__":
    test_messages = [
        "Hello there!",
        "What are your opening hours?",
        "I need teeth whitening",
        "How much do braces cost?",
        "I have severe toothache",
        "Can I book an appointment?",
        "Do you accept insurance?",
        "What is quantum dentistry?",  # Unknown → goes to LLM
    ]

    print("=" * 50)
    print("INTENT CLASSIFIER TEST")
    print("=" * 50)
    for msg in test_messages:
        intent = classify_intent(msg)
        print(f"Message: '{msg}'")
        print(f"Intent : {intent}")
        print("-" * 30)
