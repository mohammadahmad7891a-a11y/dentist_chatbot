# =============================================================
# slots.py — Appointment Slot Manager
# =============================================================
# This file manages available appointment slots.
# In a real production app, this would connect to a database.
# For this project, we use in-memory data (resets on server restart).
#
# CONCEPT:
# - We have a dictionary of dates → list of available times
# - When a slot is booked, it's removed from the available list
# - We can add more slots as needed
# =============================================================

from datetime import datetime, timedelta

# =============================================================
# GENERATE AVAILABLE SLOTS
# Create slots for the next 14 days dynamically
# =============================================================

def generate_slots() -> dict:
    """
    Generate appointment slots for the next 14 days.
    Monday–Friday: 9 AM to 5 PM (every hour)
    Saturday: 9 AM to 1 PM (every hour)
    Sunday: Closed

    Returns:
        dict: {date_string: [list of time slots]}
    """
    slots = {}
    today = datetime.now()

    for i in range(1, 15):  # Next 14 days (not today itself)
        date = today + timedelta(days=i)
        weekday = date.weekday()  # 0=Monday, 6=Sunday

        date_str = date.strftime("%Y-%m-%d")  # e.g., "2025-01-15"
        display_date = date.strftime("%A, %B %d")  # e.g., "Wednesday, January 15"

        if weekday == 6:  # Sunday — clinic closed
            continue

        elif weekday == 5:  # Saturday — half day
            times = ["9:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", "1:00 PM"]

        else:  # Monday to Friday — full day
            times = [
                "9:00 AM", "10:00 AM", "11:00 AM",
                "12:00 PM", "2:00 PM", "3:00 PM",
                "4:00 PM", "5:00 PM"
            ]

        slots[date_str] = {
            "display": display_date,
            "times": times
        }

    return slots


# =============================================================
# GLOBAL SLOTS STORE
# This is our in-memory store — lives as long as the server runs
# =============================================================

AVAILABLE_SLOTS = generate_slots()

# =============================================================
# get_available_slots() — Return formatted slot list
# =============================================================

def get_available_slots(days_ahead: int = 7) -> str:
    """
    Return a formatted string showing available slots for the next N days.

    Args:
        days_ahead: How many days to show (default: 7)

    Returns:
        Formatted string showing available appointment slots
    """
    if not AVAILABLE_SLOTS:
        return "😔 No appointment slots are currently available. Please call us directly!"

    response = "📅 **Available Appointment Slots:**\n\n"
    count = 0

    for date_str, slot_info in AVAILABLE_SLOTS.items():
        if count >= days_ahead:
            break

        if slot_info["times"]:  # Only show dates that have available times
            response += f"📆 **{slot_info['display']}**\n"
            times_str = " • ".join(slot_info["times"])
            response += f"   {times_str}\n\n"
            count += 1

    response += "Would you like to book one of these slots? Just tell me your preferred date and time!"
    return response


# =============================================================
# book_slot() — Mark a slot as taken
# =============================================================

def book_slot(date_str: str, time_str: str) -> bool:
    """
    Book a specific slot by removing it from available slots.

    Args:
        date_str: Date in format "YYYY-MM-DD"
        time_str: Time like "10:00 AM"

    Returns:
        True if booked successfully, False if slot not available
    """
    if date_str in AVAILABLE_SLOTS:
        slots_list = AVAILABLE_SLOTS[date_str]["times"]
        if time_str in slots_list:
            slots_list.remove(time_str)
            print(f"[Slots] Booked: {date_str} at {time_str}")
            return True

    return False


# =============================================================
# is_slot_available() — Check if a specific slot exists
# =============================================================

def is_slot_available(date_str: str, time_str: str) -> bool:
    """Check if a specific date/time slot is still available."""
    if date_str in AVAILABLE_SLOTS:
        return time_str in AVAILABLE_SLOTS[date_str]["times"]
    return False


# =============================================================
# format_slot_for_confirmation() — Pretty confirmation message
# =============================================================

def format_slot_for_confirmation(date_str: str, time_str: str) -> str:
    """Return a human-readable slot string for confirmations."""
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        display = date_obj.strftime("%A, %B %d, %Y")
        return f"{display} at {time_str}"
    except ValueError:
        return f"{date_str} at {time_str}"


# =============================================================
# TESTING
# python slots.py
# =============================================================

if __name__ == "__main__":
    print("Available slots for next 5 days:")
    print(get_available_slots(5))

    print("\nTesting slot booking...")
    dates = list(AVAILABLE_SLOTS.keys())
    if dates:
        first_date = dates[0]
        first_time = AVAILABLE_SLOTS[first_date]["times"][0]
        print(f"Booking: {first_date} at {first_time}")
        result = book_slot(first_date, first_time)
        print(f"Booking result: {'Success' if result else 'Failed'}")
        print(f"Slot still available: {is_slot_available(first_date, first_time)}")
