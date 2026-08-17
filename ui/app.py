"""
DAY 5: Streamlit Web Interface
-------------------------------
This is the UI that users interact with.
It's built with Streamlit — the easiest way to build data apps in Python.

HOW TO RUN:
    streamlit run ui/app.py

Then open your browser to: http://localhost:8501
"""

import streamlit as st
import sys
import os
import json

# Add parent folder to path so we can import our agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.orchestrator import LegacyScribeOrchestrator
from agents.confidence_agent import ConfidenceAgent
from mcp_server.server import archive_entry, search_historical_database, list_all_entries

# ──────────────────────────────────────
# PAGE CONFIGURATION
# ──────────────────────────────────────
st.set_page_config(
    page_title="LegacyScribe — Historical Document Decoder",
    page_icon="📜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ──────────────────────────────────────
# CUSTOM CSS — Makes it look beautiful
# ──────────────────────────────────────
st.markdown("""
<style>
    /* Main background - aged parchment feel */
    .stApp {
        background-color: #1a1410;
        color: #e8d5b0;
    }
    
    /* Header styling */
    .main-header {
        text-align: center;
        padding: 2rem 0;
        border-bottom: 2px solid #8B7355;
        margin-bottom: 2rem;
    }
    
    .main-title {
        font-family: 'Georgia', serif;
        font-size: 3rem;
        color: #d4a853;
        letter-spacing: 4px;
        text-transform: uppercase;
    }
    
    .main-subtitle {
        color: #9a8a70;
        font-style: italic;
        font-size: 1.1rem;
    }
    
    /* Card containers */
    .result-card {
        background: #2a2018;
        border: 1px solid #5a4a30;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    /* Transcription display — looks like aged paper */
    .transcription-box {
        background: #f5f0e8;
        color: #2a1a0a;
        font-family: 'Georgia', serif;
        font-size: 1.1rem;
        line-height: 1.8;
        padding: 1.5rem;
        border-radius: 4px;
        border-left: 4px solid #8B7355;
        white-space: pre-wrap;
    }
    
    /* Uncertain words highlighted in yellow */
    .uncertain {
        background-color: #ffeb3b;
        color: #1a1a1a;
        padding: 0 2px;
        border-radius: 2px;
    }
    
    /* Confidence badge */
    .confidence-excellent { color: #4caf50; font-weight: bold; font-size: 1.2rem; }
    .confidence-good { color: #8bc34a; font-weight: bold; font-size: 1.2rem; }
    .confidence-fair { color: #ff9800; font-weight: bold; font-size: 1.2rem; }
    .confidence-poor { color: #f44336; font-weight: bold; font-size: 1.2rem; }
    
    /* Section headers */
    .section-header {
        color: #d4a853;
        font-family: 'Georgia', serif;
        border-bottom: 1px solid #5a4a30;
        padding-bottom: 0.5rem;
        margin-top: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────
# HEADER
# ──────────────────────────────────────
st.markdown("""
<div class="main-header">
    <div class="main-title">📜 LegacyScribe</div>
    <div class="main-subtitle">AI-Powered Historical Handwriting Decoder</div>
</div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────
# SIDEBAR — Navigation
# ──────────────────────────────────────
with st.sidebar:
    st.markdown("### 🗂️ Navigation")
    page = st.radio(
        "Choose a section:",
        ["🔍 Decode Document", "📚 Browse Archive", "🔎 Search Archive"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("""
    LegacyScribe uses AI agents to:
    - 📖 **Transcribe** old handwriting
    - 🏛️ **Contextualize** historical content
    - 🔬 **Flag** uncertain words
    - 📁 **Archive** for future research
    """)

    st.markdown("---")
    st.markdown("### 🤖 Agent Pipeline")
    st.markdown("""
    1. **VisionAgent** — Reads image
    2. **HistorianAgent** — Adds context
    3. **ConfidenceAgent** — Flags uncertain words
    4. **MCP Archive** — Saves result
    """)


# ──────────────────────────────────────
# PAGE 1: DECODE DOCUMENT
# ──────────────────────────────────────
if "🔍 Decode Document" in page:
    
    st.markdown('<h2 class="section-header">Upload a Historical Document</h2>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])

    with col1:
        # File uploader
        uploaded_file = st.file_uploader(
            "Upload an image of a handwritten historical document",
            type=["jpg", "jpeg", "png", "webp", "tiff"],
            help="Supports JPEG, PNG, WebP, TIFF formats"
        )

        if uploaded_file:
            # Show the uploaded image
            st.image(uploaded_file, caption="Uploaded Document", use_column_width=True)
            
            # Document title input
            doc_title = st.text_input(
                "Document Title",
                placeholder="e.g. Letter from Thomas Jefferson, circa 1800",
                value=uploaded_file.name.replace("_", " ").split(".")[0]
            )

            # Process button
            if st.button("🚀 Decode This Document", type="primary", use_container_width=True):
                
                # Read image bytes
                image_bytes = uploaded_file.read()
                
                # Show progress
                progress_bar = st.progress(0)
                status_text = st.empty()

                try:
                    # Initialize orchestrator (cached so it doesn't reload every time)
                    with st.spinner("Initializing AI agents..."):
                        if "orchestrator" not in st.session_state:
                            st.session_state.orchestrator = LegacyScribeOrchestrator()
                    
                    orchestrator = st.session_state.orchestrator

                    # Run the pipeline
                    status_text.text("Step 1/3: VisionAgent reading handwriting...")
                    progress_bar.progress(10)

                    result = orchestrator.process(image_bytes, title=doc_title)

                    progress_bar.progress(90)
                    status_text.text("Saving to archive...")

                    # Save to MCP archive
                    archive_result = archive_entry(
                        title=doc_title,
                        transcription=result.get("transcription", ""),
                        estimated_era=result.get("estimated_era", "Unknown"),
                        historical_context=result.get("probable_context", ""),
                        document_type=result.get("document_type", "Unknown"),
                        confidence=result.get("overall_confidence", 0.0),
                        tags=result.get("suggested_archive_tags", []),
                        full_result_json=json.dumps(result)
                    )

                    progress_bar.progress(100)
                    status_text.text("✅ Complete!")

                    # Store result in session for display
                    st.session_state.last_result = result
                    st.session_state.last_archive_id = archive_result.get("entry_id")
                    
                    st.success(f"✅ Document decoded and saved! Archive ID: #{archive_result.get('entry_id')}")

                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    st.info("Make sure your GOOGLE_API_KEY is set in the .env file")

    with col2:
        # Show results if we have them
        if "last_result" in st.session_state:
            result = st.session_state.last_result

            # ── CONFIDENCE SCORE ──
            confidence = result.get("overall_confidence", 0)
            confidence_display = ConfidenceAgent.format_confidence_display(confidence)
            
            st.markdown(f"### Transcription Confidence: {confidence_display}")
            st.markdown(f"*Era: {result.get('estimated_era', 'Unknown')} | Type: {result.get('document_type', 'Unknown')}*")

            # ── ANNOTATED TRANSCRIPTION ──
            st.markdown('<h3 class="section-header">📖 Transcription</h3>', unsafe_allow_html=True)
            
            annotated = result.get("annotated_transcription") or result.get("transcription", "")
            
            # Highlight [?] markers in yellow
            highlighted = annotated.replace(
                "[?]",
                '<span class="uncertain">[?]</span>'
            )
            
            st.markdown(
                f'<div class="transcription-box">{highlighted}</div>',
                unsafe_allow_html=True
            )

            # Show uncertain words list
            uncertain = result.get("uncertain_segments", [])
            if uncertain:
                with st.expander(f"⚠️ {len(uncertain)} Uncertain Words — Click to review"):
                    for item in uncertain:
                        st.markdown(f"**{item.get('original_word', '')}**")
                        st.markdown(f"- Reason: {item.get('reason', '')}")
                        alts = item.get('alternatives', [])
                        if alts:
                            st.markdown(f"- Alternatives: {', '.join(alts)}")
                        st.markdown(f"- Confidence: {int(item.get('confidence', 0) * 100)}%")
                        st.markdown("---")

            # ── HISTORICAL CONTEXT ──
            st.markdown('<h3 class="section-header">🏛️ Historical Context</h3>', unsafe_allow_html=True)
            
            context = result.get("probable_context", "")
            if context:
                st.markdown(f"> {context}")

            # ── ENTITIES ──
            entities = result.get("identified_entities", {})
            if entities:
                with st.expander("🔍 Identified People, Places & Events"):
                    
                    people = entities.get("people", [])
                    if people:
                        st.markdown("**👤 People:**")
                        for p in people:
                            st.markdown(f"- **{p.get('name', '')}**: {p.get('context', '')}")

                    places = entities.get("places", [])
                    if places:
                        st.markdown("**📍 Places:**")
                        for pl in places:
                            st.markdown(f"- **{pl.get('name', '')}**: {pl.get('context', '')}")

                    events = entities.get("events", [])
                    if events:
                        st.markdown("**📅 Events:**")
                        for ev in events:
                            st.markdown(f"- **{ev.get('event', '')}**: {ev.get('context', '')}")

            # ── ARCHIVE TAGS ──
            tags = result.get("suggested_archive_tags", [])
            if tags:
                st.markdown("**🏷️ Archive Tags:**")
                tag_html = " ".join([f'<span style="background:#3a2a10;padding:2px 8px;border-radius:12px;margin:2px;color:#d4a853">#{t}</span>' for t in tags])
                st.markdown(tag_html, unsafe_allow_html=True)

        else:
            # Placeholder when no document has been processed yet
            st.markdown("""
            <div style="text-align:center;padding:3rem;color:#5a4a30;border:2px dashed #3a2a10;border-radius:8px">
                <div style="font-size:4rem">📜</div>
                <div style="font-size:1.2rem;margin-top:1rem">Upload a document to begin decoding</div>
                <div style="font-size:0.9rem;margin-top:0.5rem">Supports letters, diaries, records, manuscripts</div>
            </div>
            """, unsafe_allow_html=True)

            # Show sample documents
            st.markdown("### 💡 Try a Sample Document")
            st.markdown("""
            Download public domain historical letters from:
            - [Wikimedia Commons — Historical Letters](https://commons.wikimedia.org/wiki/Category:Historical_letters)
            - [Library of Congress — Handwriting](https://www.loc.gov/search/?q=handwritten+letter)
            - [Internet Archive — Manuscripts](https://archive.org/search?query=handwritten+manuscript)
            """)


# ──────────────────────────────────────
# PAGE 2: BROWSE ARCHIVE
# ──────────────────────────────────────
elif "📚 Browse Archive" in page:
    
    st.markdown('<h2 class="section-header">📚 Document Archive</h2>', unsafe_allow_html=True)
    
    try:
        archive_data = list_all_entries()
        total = archive_data.get("total_documents", 0)
        documents = archive_data.get("documents", [])

        if total == 0:
            st.info("📭 Archive is empty. Decode a document to add it here!")
        else:
            st.markdown(f"**{total} documents in archive**")
            
            for doc in documents:
                confidence = doc.get("overall_confidence", 0)
                badge = ConfidenceAgent.format_confidence_display(confidence)
                
                with st.expander(f"#{doc['id']} — {doc['title']} ({doc.get('estimated_era', 'Unknown')})"):
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Confidence", f"{int(confidence * 100)}%")
                    col2.metric("Type", doc.get("document_type", "Unknown"))
                    col3.metric("Added", doc.get("date_added", "").split(" ")[0])
    
    except Exception as e:
        st.error(f"Could not load archive: {e}")


# ──────────────────────────────────────
# PAGE 3: SEARCH ARCHIVE
# ──────────────────────────────────────
elif "🔎 Search Archive" in page:
    
    st.markdown('<h2 class="section-header">🔎 Search the Archive</h2>', unsafe_allow_html=True)
    
    search_query = st.text_input(
        "Search for people, places, events, or eras:",
        placeholder="e.g. Washington, Philadelphia, Revolutionary War, 1800"
    )
    
    search_in = st.selectbox(
        "Search in:",
        ["all", "title", "transcription", "tags"]
    )

    if search_query:
        results = search_historical_database(search_query, search_in)
        total = results.get("total_results", 0)
        
        if total == 0:
            st.warning(f"No documents found for '{search_query}'")
        else:
            st.success(f"Found {total} document(s)")
            for doc in results.get("results", []):
                st.markdown(f"**#{doc['id']} — {doc['title']}**")
                st.markdown(f"Era: {doc.get('estimated_era', 'Unknown')} | Confidence: {int(doc.get('overall_confidence', 0) * 100)}%")
                st.markdown("---")


# ──────────────────────────────────────
# FOOTER
# ──────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:2rem;color:#3a2a10;border-top:1px solid #2a1a0a;margin-top:3rem">
    LegacyScribe • Built for Kaggle AI Agents Capstone 2026 • Powered by Google Gemini + ADK
</div>
""", unsafe_allow_html=True)