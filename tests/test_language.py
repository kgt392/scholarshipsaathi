"""Rule-based language helpers (no model involved)."""
from backend.utils.language import detect_language, split_description, split_name
from backend.utils.text_processing import build_chunks


def test_detect_scripts():
    assert detect_language("scholarship for masters") == "english"
    assert detect_language("मुझे उच्च शिक्षा के लिए छात्रवृत्ति चाहिए") == "hindi"
    assert detect_language("मला इंजिनिअरिंगच्या शिक्षणासाठी शिष्यवृत्ती हवी आहे") == "marathi"
    assert detect_language("আমার পড়াশোনার জন্য বৃত্তি") == "bengali"
    assert detect_language("படிப்புக்கு உதவித்தொகை") == "tamil"
    assert detect_language("ਵਜ਼ੀਫ਼ਾ ਚਾਹੀਦਾ") == "punjabi"
    assert detect_language("مجھے وظیفہ چاہیے") == "urdu"
    assert detect_language("") == "english"
    assert detect_language("12345 !!") == "english"


def test_split_name_and_description():
    assert split_name("Eklavya Scholarship — एकलव्य शिष्यवृत्ती") == ("Eklavya Scholarship", "एकलव्य शिष्यवृत्ती")
    assert split_name("Plain Name") == ("Plain Name", None)
    parts = split_description("English part. हिंदी: हिंदी सारांश। मराठी: मराठी सारांश.")
    assert parts == {"english": "English part.", "hindi": "हिंदी सारांश।", "marathi": "मराठी सारांश."}
    assert split_description(None) == {}
    assert split_description("Only English.") == {"english": "Only English."}


def test_build_chunks_separates_language_summaries():
    rec = {"name": "Test Scheme — चाचणी योजना", "description": "English overview. मराठी: मराठी माहिती आहे.",
           "eligibility": "Students.", "benefits": "Rs 1000."}
    chunks = build_chunks(rec)
    secs = {c.section: c.text for c in chunks}
    assert "summary_marathi" in secs and secs["summary_marathi"].startswith("चाचणी योजना.")
    assert "मराठी" not in secs["overview"]
