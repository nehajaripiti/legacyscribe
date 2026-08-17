"""
DAY 1: VisionAgent
------------------
This agent takes an image of a handwritten historical document
and transcribes it using Google Gemini's vision (multimodal) capability.

It is prompt-engineered to handle 18th/19th century cursive handwriting.
"""

import google.generativeai as genai
from PIL import Image
import base64
import io
import os
from dotenv import load_dotenv

# Load your API key from the .env file
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


# ──────────────────────────────────────────────
# THE PROMPT — This is the "brain" of the agent
# ──────────────────────────────────────────────
VISION_SYSTEM_PROMPT = """
You are an expert paleographer (a scholar who reads ancient and historical handwriting).
Your specialty is 18th and 19th century cursive scripts including:
- English Roundhand and Copperplate cursive
- American colonial handwriting
- Victorian-era correspondence
- Old German Kurrent script
- Latin ecclesiastical documents

Your job is to TRANSCRIBE the handwritten text in the image as accurately as possible.

RULES:
1. Transcribe EXACTLY what you see — do not modernize spelling or grammar.
2. If a word is unclear, write it followed by [?] — for example: "herewith [?]"
3. If a section is completely unreadable, write [ILLEGIBLE]
4. Preserve original line breaks where possible
5. Note any crossed-out words as ~~word~~
6. If you see a date, preserve it exactly as written

OUTPUT FORMAT:
Return a JSON object with these fields:
{
  "transcription": "the full transcribed text here",
  "language": "English / Latin / German / etc.",
  "estimated_era": "e.g. Early 19th Century (1800-1830)",
  "document_type": "e.g. Personal Letter / Legal Document / Church Record",
  "uncertain_words": ["list", "of", "words", "marked", "with", "[?]"],
  "confidence_score": 0.85
}
"""


class VisionAgent:
    """
    Transcribes historical handwritten documents using Gemini Vision.
    
    Usage:
        agent = VisionAgent()
        result = agent.transcribe("path/to/image.jpg")
    """

    def __init__(self):
        # Use Gemini 1.5 Flash — it's free tier friendly and has vision
        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=VISION_SYSTEM_PROMPT
        )
        print("✅ VisionAgent initialized")

    def transcribe(self, image_source) -> dict:
        """
        Transcribe a handwritten document image.
        
        Args:
            image_source: Either a file path (string) OR raw bytes from file upload
            
        Returns:
            dict with transcription, era, type, confidence etc.
        """
        print("🔍 VisionAgent: Reading image...")

        # Handle both file paths and raw bytes (for Streamlit uploads)
        if isinstance(image_source, str):
            # It's a file path
            image = Image.open(image_source)
        elif isinstance(image_source, bytes):
            # It's raw bytes (from Streamlit file uploader)
            image = Image.open(io.BytesIO(image_source))
        else:
            # It's already a PIL Image
            image = image_source

        # Send image to Gemini with our expert prompt
        response = self.model.generate_content([
            "Please transcribe this historical handwritten document. Return only valid JSON.",
            image
        ])

        # Parse the JSON response
        import json
        raw_text = response.text.strip()

        # Sometimes Gemini wraps JSON in markdown code blocks — strip those
        if raw_text.startswith("```"):
            raw_text = raw_text.split("```")[1]
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]
        raw_text = raw_text.strip()

        try:
            result = json.loads(raw_text)
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            result = {
                "transcription": raw_text,
                "language": "Unknown",
                "estimated_era": "Unknown",
                "document_type": "Unknown",
                "uncertain_words": [],
                "confidence_score": 0.5
            }

        print(f"✅ VisionAgent: Transcribed! Confidence: {result.get('confidence_score', 'N/A')}")
        return result


# ──────────────────────────────────────
# TEST IT — Run this file directly to test
# python agents/vision_agent.py
# ──────────────────────────────────────
if __name__ == "__main__":
    # Test with a sample image
    # Download a test image first from Wikimedia Commons:
    # https://commons.wikimedia.org/wiki/File:Letter_from_George_Washington.jpg

    agent = VisionAgent()
    
    # Change this path to your test image
    TEST_IMAGE = "test_letter.jpg"
    
    if os.path.exists(TEST_IMAGE):
        result = agent.transcribe(TEST_IMAGE)
        print("\n📄 TRANSCRIPTION RESULT:")
        print("=" * 50)
        for key, value in result.items():
            print(f"{key}: {value}")
    else:
        print(f"⚠️  Test image not found at: {TEST_IMAGE}")
        print("Download a historical letter image and update TEST_IMAGE path")
