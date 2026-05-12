# =============================================================
# patient_data.py — Patient Information Collector & Storage
# =============================================================
# This file manages the multi-step process of collecting
# patient information when they want to book an appointment.
#
# COLLECTION FLOW:
# Step 1: Ask for name → save name
# Step 2: Ask for phone → save phone
# Step 3: Ask for preferred date → save date
# Step 4: Ask for dental issue → save issue → COMPLETE!
#
# All data is stored in a Python list (in-memory).
# In production, replace with a database (SQLite, PostgreSQL, etc.)
# =============================================================

import json
import os
from datetime import datetime

# =============================================================
# IN-MEMORY PATIENT STORAGE
# Stores all collected patient records
# =============================================================

patient_records = []

# =============================================================
# CONVERSATION STATE TRACKER
# Tracks what step each user is on during data collection
# Uses session_id to track individual users
# =============================================================

collection_sessions = {}
# Structure: {session_id: {"step": "name/phone/date/issue", "data": {...}}}

# =============================================================
# start_collection() — Begin data collection for a user
# =============================================================

def start_collection(session_id: str) -> str:
    """
    Start the patient data collection process.
    Sets the session to step 1: collecting the name.

    Args:
        session_id: Unique identifier for this user's session

    Returns:
        First question to ask the user
    """
    collection_sessions[session_id] = {
        "step": "collecting_name",
        "data": {
            "name": None,
            "phone": None,
            "date": None,
            "issue": None,
            "timestamp": datetime.now().isoformat()
        }
    }

    return (
        "📋 **Let's book your appointment!**\n\n"
        "I'll need a few details from you. This will take less than a minute.\n\n"
        "**Step 1 of 4:** What is your full name?"
    )


# =============================================================
# process_collection() — Handle each step of data collection
# =============================================================

def process_collection(session_id: str, user_message: str) -> tuple:
    """
    Process the user's response for the current collection step.

    Args:
        session_id: The user's session ID
        user_message: What the user typed

    Returns:
        tuple: (response_string, is_complete_bool)
        - response_string: The next question or confirmation
        - is_complete_bool: True when all data collected
    """

    # Safety check: if no active session, start one
    if session_id not in collection_sessions:
        return start_collection(session_id), False

    session = collection_sessions[session_id]
    current_step = session["step"]
    user_input = user_message.strip()

    # =============================================================
    # STEP 1: Collecting Name
    # =============================================================
    if current_step == "collecting_name":
        # Validate: name should be at least 2 characters
        if len(user_input) < 2:
            return "Please enter your full name (at least 2 characters).", False

        # Save the name
        session["data"]["name"] = user_input
        session["step"] = "collecting_phone"

        return (
            f"✅ Thank you, **{user_input}**!\n\n"
            "**Step 2 of 4:** What is your phone number?\n"
            "_(We'll use this to send appointment confirmations)_"
        ), False

    # =============================================================
    # STEP 2: Collecting Phone Number
    # =============================================================
    elif current_step == "collecting_phone":
        # Basic validation: remove spaces and check length
        phone_clean = user_input.replace(" ", "").replace("-", "").replace("+", "")

        if not phone_clean.isdigit() or len(phone_clean) < 7:
            return (
                "⚠️ That doesn't look like a valid phone number.\n"
                "Please enter your phone number (e.g., 03001234567 or +92-300-1234567)"
            ), False

        # Save the phone
        session["data"]["phone"] = user_input
        session["step"] = "collecting_date"

        return (
            f"✅ Got it!\n\n"
            "**Step 3 of 4:** What is your preferred appointment date?\n"
            "_(Please mention a date like: tomorrow, Monday, January 20, or 2025-01-20)_"
        ), False

    # =============================================================
    # STEP 3: Collecting Preferred Date
    # =============================================================
    elif current_step == "collecting_date":
        # Accept any reasonable date input (we don't validate strictly here)
        if len(user_input) < 2:
            return "Please provide a preferred date for your appointment.", False

        # Save the date
        session["data"]["date"] = user_input
        session["step"] = "collecting_issue"

        return (
            f"✅ Noted!\n\n"
            "**Step 4 of 4 (Last one!):** What dental issue or service are you looking for?\n"
            "_(Examples: tooth pain, cleaning, whitening, braces consultation, etc.)_"
        ), False

    # =============================================================
    # STEP 4: Collecting Dental Issue → COMPLETE!
    # =============================================================
    elif current_step == "collecting_issue":
        if len(user_input) < 2:
            return "Please describe your dental issue or the service you need.", False

        # Save the issue
        session["data"]["issue"] = user_input
        session["step"] = "complete"

        # Save to patient records
        patient_record = save_patient_record(session_id)

        # Clean up the session
        del collection_sessions[session_id]

        # Format confirmation
        data = patient_record
        return (
            f"🎉 **Appointment Request Received!**\n\n"
            f"Here's a summary of your details:\n"
            f"• **Name:** {data['name']}\n"
            f"• **Phone:** {data['phone']}\n"
            f"• **Preferred Date:** {data['date']}\n"
            f"• **Dental Issue:** {data['issue']}\n\n"
            f"Our team at **CDS Smile Dental Clinic** will contact you at **{data['phone']}** "
            f"to confirm your appointment.\n\n"
            f"Is there anything else I can help you with? 😊"
        ), True  # ← True means collection is complete


# =============================================================
# save_patient_record() — Store patient data
# =============================================================

def save_patient_record(session_id: str) -> dict:
    """
    Save the collected patient data to our records list.

    Args:
        session_id: The user's session ID

    Returns:
        The saved patient record dict
    """
    if session_id not in collection_sessions:
        return {}

    record = {
        "session_id": session_id,
        **collection_sessions[session_id]["data"],
        "saved_at": datetime.now().isoformat()
    }

    patient_records.append(record)

    # Also save to a JSON file for persistence
    save_records_to_file()

    print(f"[Patient] New record saved: {record['name']} - {record['phone']}")
    return record


# =============================================================
# save_records_to_file() — Persist data to JSON file
# =============================================================

def save_records_to_file():
    """Save all patient records to a JSON file."""
    try:
        filepath = os.path.join(os.path.dirname(__file__), "patient_records.json")
        with open(filepath, "w") as f:
            json.dump(patient_records, f, indent=2)
    except Exception as e:
        print(f"[Patient] Failed to save records: {e}")


# =============================================================
# load_records_from_file() — Load saved records on startup
# =============================================================

def load_records_from_file():
    """Load patient records from JSON file if it exists."""
    global patient_records
    try:
        filepath = os.path.join(os.path.dirname(__file__), "patient_records.json")
        if os.path.exists(filepath):
            with open(filepath, "r") as f:
                patient_records = json.load(f)
            print(f"[Patient] Loaded {len(patient_records)} existing records")
    except Exception as e:
        print(f"[Patient] Could not load records: {e}")


# =============================================================
# get_collection_state() — Check current step for a session
# =============================================================

def get_collection_state(session_id: str) -> str:
    """Return current collection step or 'idle' if not collecting."""
    if session_id in collection_sessions:
        return collection_sessions[session_id]["step"]
    return "idle"


# =============================================================
# is_collecting() — Quick check if user is in collection flow
# =============================================================

def is_collecting(session_id: str) -> bool:
    """Return True if user is currently being asked for info."""
    return session_id in collection_sessions


# Load records when module is imported
load_records_from_file()
