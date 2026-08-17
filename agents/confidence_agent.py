"""
DAY 4: ConfidenceAgent (The "Antigravity" Moment!)
----------------------------------------------------
This is the WOW factor for judges.

The agent re-reads the transcription and assigns a confidence score
to EVERY word. Words it's uncertain about get flagged with [?].

This demonstrates:
- Multi-agent reasoning (agents checking each other's work)
- Practical usefulness (archivists need to know what's uncertain)
- "Antigravity" — an unexpected capability that surprises and delights
"""

import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


CONFIDENCE_SYSTEM_PROMPT = """
You are a meticulous paleography quality-control expert.
You receive a transcription of a historical handwritten document.

Your job is to:
1. Re-examine each word in the transcription
2. Identify words that are likely UNCERTAIN or MISREAD
3. Create an annotated version where uncertain words are marked [?]
4. Provide an overall confidence score

Common sources of uncertainty in historical handwriting:
- Letters that look similar in cursive (f/s, n/u, c/e, i/l)
- Archaic spellings (e.g. "ye" for "the", "colour" vs "color")
- Faded ink or damaged paper
- Unusual proper nouns (names of people/places)
- Abbreviations common in the era
- Words at the edge of the image

OUTPUT FORMAT (JSON only):
{
  "annotated_transcription": "The full text with [?] after uncertain words",
  "uncertain_segments": [
    {
      "original_word": "herewith",
      "reason": "Ink faded, could be 'herewith' or 'hereafter'",
      "alternatives": ["herewith", "hereafter"],
      "confidence": 0.65
    }
  ],
  "overall_confidence": 0.87,
  "confidence_breakdown": {
    "excellent": "90-100% — Clear, readable text",
    "good": "75-89% — Minor uncertainties",
    "fair": "60-74% — Several unclear sections",
    "poor": "Below 60% — Significant portions unreadable"
  },
  "archival_notes": "Any special notes for archivists about this document"
}
"""


class ConfidenceAgent:
    """
    Reviews a transcription and flags uncertain words.
    This is the "second opinion" agent that makes LegacyScribe trustworthy.
    
    Usage:
        agent = ConfidenceAgent()
        result = agent.review(transcription_dict)
    """

    def __init__(self):
        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=CONFIDENCE_SYSTEM_PROMPT
        )
        print("✅ ConfidenceAgent initialized")

    def review(self, transcription_result: dict, image_source=None) -> dict:
        """
        Review a transcription for confidence and flag uncertain words.
        
        Args:
            transcription_result: Output dict from VisionAgent
            image_source: Optionally re-examine the original image (for deeper analysis)
            
        Returns:
            dict with annotated transcription and confidence scores
        """
        print("🔬 ConfidenceAgent: Reviewing transcription quality...")

        transcription = transcription_result.get("transcription", "")
        era = transcription_result.get("estimated_era", "Unknown")
        existing_uncertain = transcription_result.get("uncertain_words", [])

        prompt = f"""
        Please review this transcription of a historical document from {era}.
        
        TRANSCRIPTION TO REVIEW:
        ---
        {transcription}
        ---
        
        Already flagged as uncertain by the first agent: {existing_uncertain}
        
        Please do your own independent analysis and flag any words YOU think are uncertain.
        Return only valid JSON.
        """

        # If we have the image, include it for even better analysis
        if image_source is not None:
            from PIL import Image
            import io

            if isinstance(image_source, bytes):
                image = Image.open(io.BytesIO(image_source))
            elif isinstance(image_source, str):
                image = Image.open(image_source)
            else:
                image = image_source

            response = self.model.generate_content([prompt, image])
        else:
            response = self.model.generate_content(prompt)

        raw_text = response.text.strip()

        # Clean markdown fences
        if raw_text.startswith("```"):
            raw_text = raw_text.split("```")[1]
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]
        raw_text = raw_text.strip()

        try:
            result = json.loads(raw_text)
        except json.JSONDecodeError:
            result = {
                "annotated_transcription": transcription,
                "uncertain_segments": [],
                "overall_confidence": transcription_result.get("confidence_score", 0.7),
                "archival_notes": "Confidence review parsing failed"
            }

        print(f"✅ ConfidenceAgent: Review complete. Overall confidence: {result.get('overall_confidence', 'N/A')}")
        return result

    @staticmethod
    def format_confidence_display(confidence_score: float) -> str:
        """
        Convert a 0-1 confidence score to a human-readable display.
        Used in the UI to show a colored badge.
        """
        if confidence_score >= 0.90:
            return "🟢 Excellent ({}%)".format(int(confidence_score * 100))
        elif confidence_score >= 0.75:
            return "🟡 Good ({}%)".format(int(confidence_score * 100))
        elif confidence_score >= 0.60:
            return "🟠 Fair ({}%)".format(int(confidence_score * 100))
        else:
            return "🔴 Poor ({}%)".format(int(confidence_score * 100))


# ──────────────────────────────────────
# TEST IT
# python agents/confidence_agent.py
# ──────────────────────────────────────
if __name__ == "__main__":
    mock_transcription = {
        "transcription": "Dear Sir, I am in reciept [?] of your lettter dated the 3rd inst. and hasten to reply. The consignment of goodes arrived in good order and I have deposited the sum of £47 10s with Messrs. Brown & Co. as per your instrucktions. Your obedient servant, Thos. Whitfield",
        "estimated_era": "Victorian Era (1850-1870)",
        "document_type": "Business Correspondence",
        "uncertain_words": ["reciept", "lettter"],
        "confidence_score": 0.78
    }

    agent = ConfidenceAgent()
    result = agent.review(mock_transcription)

    print("\n🔬 CONFIDENCE REVIEW:")
    print("=" * 50)
    print(json.dumps(result, indent=2))
    print("\nDisplay:", ConfidenceAgent.format_confidence_display(
        result.get("overall_confidence", 0.78)
    ))
