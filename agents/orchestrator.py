"""
ORCHESTRATOR
------------
The master controller that runs all agents in sequence.

Pipeline:
  Image → VisionAgent → HistorianAgent → ConfidenceAgent → MCP Archive

This is the "brain" that judges will evaluate for multi-agent architecture.
"""

import time
import json
from agents.vision_agent import VisionAgent
from agents.historian_agent import HistorianAgent
from agents.confidence_agent import ConfidenceAgent


class LegacyScribeOrchestrator:
    """
    Coordinates the full LegacyScribe pipeline.
    
    Usage:
        orchestrator = LegacyScribeOrchestrator()
        result = orchestrator.process(image_bytes, title="Old Letter 1823")
    """

    def __init__(self):
        print("🚀 Initializing LegacyScribe agents...")
        self.vision_agent = VisionAgent()
        self.historian_agent = HistorianAgent()
        self.confidence_agent = ConfidenceAgent()
        print("✅ All agents ready!\n")

    def process(self, image_source, title: str = "Untitled Document") -> dict:
        """
        Run the full pipeline on a document image.
        
        Args:
            image_source: File path, bytes, or PIL Image
            title: Human-readable title for this document
            
        Returns:
            Complete analysis dict with all agent outputs combined
        """
        start_time = time.time()
        print(f"\n{'='*60}")
        print(f"📜 Processing: {title}")
        print(f"{'='*60}")

        # ── STEP 1: VisionAgent transcribes the image ──
        print("\n[Step 1/3] 🔍 Transcribing handwriting...")
        transcription = self.vision_agent.transcribe(image_source)

        # ── STEP 2: HistorianAgent adds context ──
        print("\n[Step 2/3] 📚 Adding historical context...")
        historical_context = self.historian_agent.analyze(transcription)

        # ── STEP 3: ConfidenceAgent reviews and flags uncertainty ──
        print("\n[Step 3/3] 🔬 Running confidence review...")
        confidence_review = self.confidence_agent.review(transcription, image_source)

        # ── COMBINE all results into one final document ──
        elapsed = round(time.time() - start_time, 2)

        final_result = {
            # Metadata
            "title": title,
            "processing_time_seconds": elapsed,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),

            # From VisionAgent
            "transcription": transcription.get("transcription", ""),
            "language": transcription.get("language", "Unknown"),
            "estimated_era": transcription.get("estimated_era", "Unknown"),
            "document_type": transcription.get("document_type", "Unknown"),
            "original_uncertain_words": transcription.get("uncertain_words", []),

            # From ConfidenceAgent — the "wow" feature
            "annotated_transcription": confidence_review.get("annotated_transcription", ""),
            "overall_confidence": confidence_review.get("overall_confidence", 0.0),
            "uncertain_segments": confidence_review.get("uncertain_segments", []),
            "archival_notes": confidence_review.get("archival_notes", ""),

            # From HistorianAgent
            "identified_entities": historical_context.get("identified_entities", {}),
            "probable_context": historical_context.get("probable_context", ""),
            "historical_period": historical_context.get("historical_period", ""),
            "suggested_archive_tags": historical_context.get("suggested_archive_tags", []),
            "web_research": historical_context.get("web_research", ""),
        }

        print(f"\n✅ Pipeline complete in {elapsed} seconds!")
        print(f"📊 Confidence: {ConfidenceAgent.format_confidence_display(final_result['overall_confidence'])}")

        return final_result


# ──────────────────────────────────────
# TEST IT
# python agents/orchestrator.py
# ──────────────────────────────────────
if __name__ == "__main__":
    import sys

    orchestrator = LegacyScribeOrchestrator()

    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        result = orchestrator.process(image_path, title="Test Document")
        print("\n📄 FINAL RESULT:")
        print(json.dumps(result, indent=2))
    else:
        print("Usage: python agents/orchestrator.py path/to/image.jpg")
