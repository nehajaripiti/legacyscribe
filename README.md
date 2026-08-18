# LegacyScribe — AI-Powered Historical Handwriting Decoder

**LegacyScribe** is an AI-powered application designed to decode historical handwritten documents, generate readable transcriptions, provide historical context, estimate confidence, and organize decoded documents for future reference.

🔴 **Live Demo:** https://legacyscribe.streamlit.app
💻 **Source Code:** https://github.com/nehajaripiti/legacyscribe

---

## 📌 Overview

Historical handwritten documents contain valuable information, but reading and interpreting them can be difficult because of:

* Unfamiliar handwriting styles
* Faded or damaged documents
* Historical language and terminology
* Uncertain or ambiguous words
* Lack of contextual information

LegacyScribe addresses these challenges by combining document vision, historical reasoning, confidence analysis, and archival functionality into a single application.

---

## ✨ Key Features

### 📝 Historical Document Decoding

Upload an image of a historical handwritten document and generate an AI-assisted transcription and description.

### 👁️ Vision Agent

Analyzes the uploaded document image and extracts readable text and visual information.

### 📚 Historian Agent

Provides historical context and helps interpret the document based on the decoded content.

### 🎯 Confidence Analysis

Identifies uncertainty in the generated interpretation and provides confidence-related information.

### 🤖 Multi-Agent Orchestration

An orchestrator coordinates the different AI agents and combines their outputs into a unified result.

### 🗄️ Historical Archive

Decoded documents can be stored and browsed for future reference.

### 🔎 Archive Search

Search previously archived historical documents through the application.

### 🔐 Security

The application keeps API credentials outside the source code and uses environment/secret-based configuration.

---

## 🧠 AI Agent Architecture

LegacyScribe follows a multi-agent architecture:

```text
                    ┌─────────────────────┐
                    │    Streamlit UI     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    Orchestrator     │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
       ┌─────────────┐  ┌─────────────┐  ┌───────────────┐
       │ VisionAgent │  │ Historian   │  │ Confidence    │
       │             │  │ Agent       │  │ Agent         │
       └──────┬──────┘  └──────┬──────┘  └───────┬───────┘
              │                │                 │
              └────────────────┼─────────────────┘
                               ▼
                    ┌─────────────────────┐
                    │ Combined AI Result  │
                    └──────────┬──────────┘
                               ▼
                    ┌─────────────────────┐
                    │ Historical Archive  │
                    └─────────────────────┘
```

---

## 🛠️ Technologies Used

* **Python**
* **Google Gemini API**
* **Google ADK**
* **Streamlit**
* **Model Context Protocol (MCP)**
* **SQLite / local archival storage**
* **Pillow**
* **Requests**
* **python-dotenv**

---

## 📂 Project Structure

```text
legacyscribe/
│
├── agents/
│   ├── confidence_agent.py
│   ├── historian_agent.py
│   ├── orchestrator.py
│   └── vision_agent.py
│
├── mcp_server/
│   └── server.py
│
├── ui/
│   └── app.py
│
├── security.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/nehajaripiti/legacyscribe.git
cd legacyscribe
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

**Windows:**

```powershell
.\venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file:

```env
GOOGLE_API_KEY=your_api_key_here
```

**Never commit `.env` or your API key to GitHub.**

### 6. Run the application

```bash
streamlit run ui/app.py
```

The application will be available locally at:

```text
http://localhost:8501
```

---

## 🌐 Deployment

LegacyScribe is deployed using **Streamlit Community Cloud**.

**Live application:**

https://legacyscribe.streamlit.app

The Gemini API key is configured through Streamlit Secrets rather than being stored in the public repository.

---

## 🔒 Security

Sensitive credentials are intentionally excluded from the repository.

The project uses:

* `.env` for local secret configuration
* Streamlit Secrets for deployed applications
* `.gitignore` to prevent sensitive/local files from being committed
* Input validation and security checks

API keys should never be exposed publicly.

---

## ⚠️ Limitations

LegacyScribe uses AI-generated transcription and interpretation. Historical handwriting can be ambiguous, damaged, or difficult to read.

Therefore:

> AI-generated transcriptions and historical interpretations should be reviewed by a qualified human when accuracy is critical.

The application is intended as an AI-assisted research and exploration tool rather than a replacement for professional historical analysis.

---

## 🔮 Future Enhancements

Potential future improvements include:

* Support for additional historical languages
* Improved handwriting recognition
* Human-in-the-loop transcription correction
* User authentication
* Cloud database integration
* Advanced document metadata management
* OCR comparison and validation
* Export to PDF/CSV
* Improved historical source verification
* Automated testing and CI/CD
* Containerized deployment with Docker

---

## 🎓 Project Purpose

LegacyScribe was developed as an AI-agent based capstone project to explore the practical application of generative AI, multi-agent systems, document understanding, historical reasoning, and archival search.

---

## 👩‍💻 Author

**Neha Jaripiti**

CSE (AI & ML) Student

GitHub: https://github.com/nehajaripiti

---

## 📄 License

This project is intended for educational and portfolio purposes.
