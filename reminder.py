# =============================================================
# reminder.py — Appointment Reminder Simulator
# =============================================================
# In a real production app, this would send actual SMS or emails.
# For this project, we simulate the reminder system and log it.
#
# WHAT THIS SIMULATES:
# - Sending a confirmation SMS after booking
# - Sending a 24-hour reminder before appointment
# - Sending a 2-hour reminder before appointment
#
# To make this REAL, you'd integrate:
# - SMS: Twilio API (twilio.com)
# - Email: SendGrid, Gmail SMTP, or AWS SES
# =============================================================

from datetime import datetime, timedelta

# In-memory log of all reminders sent
reminder_log = []

# =============================================================
# send_confirmation() — Send booking confirmation
# =============================================================

def send_confirmation(patient_name: str, phone: str,
                      appointment_date: str, dental_issue: str) -> str:
    """
    Simulate sending a booking confirmation to the patient.

    Args:
        patient_name: Patient's full name
        phone: Patient's phone number
        appointment_date: Date of appointment
        dental_issue: What they're coming in for

    Returns:
        Confirmation message string
    """

    # Create the simulated SMS message
    sms_message = (
        f"Hi {patient_name}! 🦷\n"
        f"Your appointment at CDS Smile Dental Clinic has been requested!\n"
        f"Date: {appointment_date}\n"
        f"Issue: {dental_issue}\n"
        f"We'll confirm shortly. Questions? Visit https://www.cdsmile.com/"
    )

    # Log the reminder
    log_entry = {
        "type": "confirmation",
        "patient": patient_name,
        "phone": phone,
        "message": sms_message,
        "sent_at": datetime.now().isoformat(),
        "status": "simulated"  # Change to "sent" when using real SMS API
    }
    reminder_log.append(log_entry)

    # Print to terminal (simulating a log)
    print(f"\n{'='*50}")
    print(f"[REMINDER SIM] Confirmation SMS would be sent to: {phone}")
    print(f"[REMINDER SIM] Message:\n{sms_message}")
    print(f"{'='*50}\n")

    return (
        f"📱 **Confirmation Sent!**\n\n"
        f"A confirmation message has been sent to **{phone}**.\n\n"
        f"You will receive reminders:\n"
        f"• 24 hours before your appointment\n"
        f"• 2 hours before your appointment\n\n"
        f"Our team will call you to confirm the exact time. See you soon! 😊"
    )


# =============================================================
# send_reminder() — Simulate a pre-appointment reminder
# =============================================================

def send_reminder(patient_name: str, phone: str,
                  appointment_datetime: str, hours_before: int) -> dict:
    """
    Simulate sending a reminder SMS before the appointment.

    Args:
        patient_name: Patient's full name
        phone: Patient's phone number
        appointment_datetime: Full datetime string of appointment
        hours_before: How many hours before appointment to send (24 or 2)

    Returns:
        dict with reminder details
    """

    if hours_before == 24:
        timing_text = "tomorrow"
    elif hours_before == 2:
        timing_text = "in 2 hours"
    else:
        timing_text = f"in {hours_before} hours"

    sms_message = (
        f"Reminder from CDS Smile! 🦷\n"
        f"Hi {patient_name}, your dental appointment is {timing_text}.\n"
        f"Date/Time: {appointment_datetime}\n"
        f"Please arrive 10 minutes early.\n"
        f"To reschedule, visit https://www.cdsmile.com/"
    )

    log_entry = {
        "type": f"reminder_{hours_before}h",
        "patient": patient_name,
        "phone": phone,
        "message": sms_message,
        "would_send_at": (
            datetime.now() + timedelta(hours=1)
        ).isoformat(),  # Simulated send time
        "status": "scheduled"
    }
    reminder_log.append(log_entry)

    print(f"[REMINDER SIM] {hours_before}h reminder scheduled for {patient_name} at {phone}")

    return log_entry


# =============================================================
# get_reminder_message() — Format reminder for chat response
# =============================================================

def get_reminder_message(patient_name: str = None,
                         appointment_date: str = None) -> str:
    """
    Return a chat response explaining how our reminder system works.
    Called when user asks about reminders.
    """

    if patient_name and appointment_date:
        return (
            f"⏰ **Reminder System Active for {patient_name}!**\n\n"
            f"You'll receive automatic reminders for your appointment on **{appointment_date}**:\n\n"
            f"📱 **SMS Reminders:**\n"
            f"• 24 hours before: 'Your appointment is tomorrow!'\n"
            f"• 2 hours before: 'Your appointment is in 2 hours!'\n\n"
            f"📞 **Phone Call:** Our staff may also call to confirm.\n\n"
            f"Make sure your phone ({patient_name}'s number) is available. "
            f"You can also call us anytime at https://www.cdsmile.com/"
        )
    else:
        return (
            "⏰ **Our Reminder System:**\n\n"
            "Once you book an appointment, you'll receive:\n\n"
            "📱 **Automatic SMS reminders:**\n"
            "• 24 hours before your appointment\n"
            "• 2 hours before your appointment\n\n"
            "📞 **Our team will also call you** to confirm the appointment details.\n\n"
            "Would you like to book an appointment so we can set up your reminders?"
        )


# =============================================================
# get_reminder_log() — View all logged reminders (for admin)
# =============================================================

def get_reminder_log() -> list:
    """Return all simulated reminders (useful for debugging/admin)."""
    return reminder_log
