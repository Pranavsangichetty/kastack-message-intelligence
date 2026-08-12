
from src.pipeline import classify_message, mask_sensitive

def test_sensitive_password():
    category, risk, _ = classify_message("Use password BlueRiver#29-81 to sign in.")
    assert category == "Sensitive Information"
    assert risk == "high"

def test_promotion():
    category, _, _ = classify_message("Upgrade your subscription and save 30%. Use code SAVE34.")
    assert category == "Promotional"

def test_meeting():
    category, _, _ = classify_message("Team meeting is scheduled for 2026-09-02 at 09:00.")
    assert category == "Meeting or Event"

def test_action():
    category, _, _ = classify_message("Please submit the report by 2026-09-10.")
    assert category == "Action Required"

def test_masking():
    masked = mask_sensitive("Your OTP is 483921.")
    assert "483921" not in masked
    assert "******" in masked
