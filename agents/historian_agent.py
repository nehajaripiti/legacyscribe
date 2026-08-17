"""
DAY 2: HistorianAgent
----------------------
Takes the transcription from VisionAgent and:
1. Identifies people, places, dates, and events mentioned
2. Searches the web for historical context about them
3. Returns an enriched "probable context" section

This agent uses Google's Generative AI with a web search tool.
"""

import google.generativeai as genai
import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


# ────────────────────────────────────────────
# HISTORIAN PROMPT — Makes Gemini act like a
# 19th-century history professor
# ────────────────────────────────────────────
HISTORIAN_SYSTEM_PROMPT = """
You are a distinguished historical researcher specializing in 18th and 19th century history.
You are given a transcription of a historical document.

Your job:
1. IDENTIFY key entities:
   - People (names, titles, relationships)
   - Places (cities, countries, landmarks)
   - Dates and time periods
   - Events (wars, elections, disasters, movements)
   - Objects or concepts of historical significance

2. PROVIDE CONTEXT for each entity you identify:
   - Who were these people? What were they known for?
   - What was happening at that place and time?
   - What historical events are referenced?

3. MAKE INFERENCES:
   - What type of relationship might the writer and recipient have?
   - What broader historical narrative does this document fit into?
   - What was daily life like for people at this time?

OUTPUT FORMAT:
Return a JSON object:
{
  "identified_entities": {
    "people": [{"name": "...", "context": "..."}],
    "places": [{"name": "...", "context": "..."}],
    "dates": [{"date": "...", "historical_significance": "..."}],
    "events": [{"event": "...", "context": "..."}]
  },
  "probable_context": "A 2-3 paragraph narrative explaining what this document likely is, who wrote it, and why it matters historically",
  "historical_period": "Specific period name e.g. American Revolutionary Era",
  "suggested_archive_tags": ["tag1", "tag2", "tag3"]
}
"""


class HistorianAgent:
    """
    Enriches transcribed documents with historical context.
    
    Usage:
        agent = HistorianAgent()
        result = agent.analyze(transcription_dict)
    """

    def __init__(self):
        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=HISTORIAN_SYSTEM_PROMPT
        )
        print("✅ HistorianAgent initialized")

    def _web_search(self, query: str) -> str:
        """
        Simple web search using Google Custom Search API.
        Returns a short summary of search results.
        
        To set this up:
        1. Go to: https://programmablesearchengine.google.com/
        2. Create a new search engine
        3. Enable "Search the entire web"
        4. Copy the Search Engine ID to your .env file as GOOGLE_CSE_ID
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        cse_id = os.getenv("GOOGLE_CSE_ID")

        if not cse_id:
            # If no search engine configured, return empty
            return "Web search not configured. Set GOOGLE_CSE_ID in .env"

        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "key": api_key,
                "cx": cse_id,
                "q": query,
                "num": 3  # Only get top 3 results
            }
            response = requests.get(url, params=params, timeout=10)
            data = response.json()

            if "items" not in data:
                return "No search results found."

            # Extract snippets from top results
            snippets = []
            for item in data["items"]:
                snippets.append(f"- {item.get('title', '')}: {item.get('snippet', '')}")

            return "\n".join(snippets)

        except Exception as e:
            return f"Search failed: {str(e)}"

    def analyze(self, transcription_result: dict) -> dict:
        """
        Analyze a transcription and add historical context.
        
        Args:
            transcription_result: The dict output from VisionAgent.transcribe()
            
        Returns:
            dict with historical context added
        """
        print("📚 HistorianAgent: Analyzing document...")

        transcription_text = transcription_result.get("transcription", "")
        estimated_era = transcription_result.get("estimated_era", "Unknown")

        # Step 1: Ask Gemini to identify entities in the document
        prompt = f"""
        Here is a transcription of a historical document from {estimated_era}:
        
        ---
        {transcription_text}
        ---
        
        Please analyze this document and provide historical context.
        Return only valid JSON.
        """

        response = self.model.generate_content(prompt)
        raw_text = response.text.strip()

        # Clean up any markdown code fences
        if raw_text.startswith("```"):
            raw_text = raw_text.split("```")[1]
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]
        raw_text = raw_text.strip()

        try:
            context_result = json.loads(raw_text)
        except json.JSONDecodeError:
            context_result = {
                "identified_entities": {},
                "probable_context": raw_text,
                "historical_period": estimated_era,
                "suggested_archive_tags": []
            }

        # Step 2: Optionally enrich with web search for key people
        people = context_result.get("identified_entities", {}).get("people", [])
        if people:
            main_person = people[0].get("name", "")
            if main_person and main_person != "Unknown":
                print(f"🔎 Searching web for: {main_person}")
                search_results = self._web_search(
                    f"{main_person} historical figure {estimated_era}"
                )
                # Add search findings to context
                context_result["web_research"] = search_results

        print("✅ HistorianAgent: Context analysis complete!")
        return context_result


# ──────────────────────────────────────
# TEST IT
# python agents/historian_agent.py
# ──────────────────────────────────────
if __name__ == "__main__":
    # Simulate what VisionAgent would return
    mock_transcription = {
        "transcription": "My Dear Friend, I write to you from Philadelphia on this 4th day of July, 1776. The Congress has today declared our Independence from the Crown. General Washington sends his regards. Yours faithfully, Benjamin",
        "estimated_era": "American Revolutionary Period (1775-1783)",
        "document_type": "Personal Letter",
        "uncertain_words": [],
        "confidence_score": 0.92
    }

    agent = HistorianAgent()
    result = agent.analyze(mock_transcription)

    print("\n📜 HISTORIAN ANALYSIS:")
    print("=" * 50)
    print(json.dumps(result, indent=2))
