\# LegacyScribe — AI-Powered Historical Handwriting Decoder



\*\*LegacyScribe\*\* is an AI-powered application that helps decode historical handwritten documents, generate readable transcriptions, provide historical context, identify uncertainty, and archive documents for future reference.



\### 🔗 Links



\* \*\*Live Demo:\*\* https://legacyscribe.streamlit.app

\* \*\*Source Code:\*\* https://github.com/nehajaripiti/legacyscribe



\---



\## 📌 Overview



Historical handwritten documents contain valuable information, but interpreting them can be challenging because of:



\* Difficult or unfamiliar handwriting

\* Faded or damaged documents

\* Historical terminology and language

\* Ambiguous or uncertain words

\* Lack of immediate historical context



LegacyScribe combines AI-based document vision, historical reasoning, confidence analysis, and archival functionality into one application.



\---



\## ✨ Features



\### 📝 Historical Document Decoding



Upload an image of a historical handwritten document and receive an AI-generated transcription and description.



\### 👁️ Vision Agent



Analyzes the uploaded document image and extracts information from the handwriting and document.



\### 📚 Historian Agent



Provides historical context and assists with interpreting the decoded content.



\### 🎯 Confidence Agent



Analyzes the generated result and helps identify uncertainty in the interpretation.



\### 🤖 Multi-Agent Orchestration



Coordinates the different AI agents and combines their outputs into a unified result.



\### 🗄️ Historical Archive



Stores decoded documents so they can be browsed later.



\### 🔎 Archive Search



Allows users to search previously archived historical documents.



\### 🔐 Secure API Configuration



API credentials are kept outside the public source code and configured through environment variables locally and Streamlit Secrets in deployment.



\---



\## 🧠 AI Agent Architecture



```mermaid

flowchart TD

&#x20;   A\[Streamlit UI] --> B\[LegacyScribe Orchestrator]



&#x20;   B --> C\[Vision Agent]

&#x20;   B --> D\[Historian Agent]

&#x20;   B --> E\[Confidence Agent]



&#x20;   C --> F\[Combined AI Result]

&#x20;   D --> F

&#x20;   E --> F



&#x20;   F --> G\[Historical Archive]

&#x20;   G --> H\[Browse Archive]

&#x20;   G --> I\[Search Archive]

```



\### Agent Responsibilities



| Agent                | Responsibility                                               |

| -------------------- | ------------------------------------------------------------ |

| \*\*Vision Agent\*\*     | Analyzes historical document images and extracts information |

| \*\*Historian Agent\*\*  | Provides historical context and interpretation               |

| \*\*Confidence Agent\*\* | Identifies uncertainty and evaluates confidence              |

| \*\*Orchestrator\*\*     | Coordinates the agents and combines their results            |



\---



\## 🛠️ Technologies



\* \*\*Python\*\*

\* \*\*Google Gemini API\*\*

\* \*\*Google ADK\*\*

\* \*\*Streamlit\*\*

\* \*\*Model Context Protocol (MCP)\*\*

\* \*\*SQLite\*\*

\* \*\*Pillow\*\*

\* \*\*Requests\*\*

\* \*\*python-dotenv\*\*



\---



\## 📂 Project Structure



```text

legacyscribe/

│

├── agents/

│   ├── confidence\_agent.py

│   ├── historian\_agent.py

│   ├── orchestrator.py

│   └── vision\_agent.py

│

├── mcp\_server/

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



\---



\## 🚀 Running Locally



\### 1. Clone the repository



```bash

git clone https://github.com/nehajaripiti/legacyscribe.git

cd legacyscribe

```



\### 2. Create a virtual environment



```bash

python -m venv venv

```



\### 3. Activate the virtual environment



\*\*Windows:\*\*



```powershell

.\\venv\\Scripts\\activate

```



\### 4. Install dependencies



```bash

pip install -r requirements.txt

```



\### 5. Configure the API key



Create a `.env` file in the project root:



```env

GOOGLE\_API\_KEY=your\_api\_key\_here

```



\*\*Never commit your `.env` file or API key to GitHub.\*\*



\### 6. Run the application



```bash

streamlit run ui/app.py

```



The application will then be available at:



```text

http://localhost:8501

```



\---



\## 🌐 Deployment



LegacyScribe is deployed using \*\*Streamlit Community Cloud\*\*.



\### Live Application



https://legacyscribe.streamlit.app



The Gemini API key is configured using \*\*Streamlit Secrets\*\* rather than being stored in the public repository.



\---



\## 🔒 Security



Sensitive credentials and local development files are excluded from the repository.



The project uses:



\* `.env` for local API configuration

\* Streamlit Secrets for deployment

\* `.gitignore` for sensitive and local files

\* Security-related validation in the application



\*\*API keys should never be exposed publicly.\*\*



\---



\## ⚠️ Limitations



LegacyScribe uses AI-generated transcription and historical interpretation.



Historical documents may contain:



\* Difficult handwriting

\* Missing or damaged text

\* Unclear words

\* Unusual spelling

\* Historical terminology



Therefore, AI-generated results should be \*\*reviewed by a human when high accuracy is required\*\*.



LegacyScribe is intended as an AI-assisted research and exploration tool and does not replace professional historical analysis.



\---



\## 🔮 Future Enhancements



Possible future improvements include:



\* Support for additional historical languages

\* Improved handwriting recognition

\* Human-in-the-loop transcription correction

\* User authentication

\* Cloud database integration

\* Advanced document metadata

\* OCR comparison and validation

\* PDF/CSV export

\* Historical source verification

\* Automated testing and CI/CD

\* Docker-based deployment



\---



\## 🎓 Project Purpose



LegacyScribe was developed as an AI-agent based capstone project to explore the practical application of:



\* Generative AI

\* Multi-agent systems

\* Computer vision

\* Document understanding

\* Historical reasoning

\* Archival search

\* AI-assisted research



The project demonstrates how multiple AI agents can work together to process and interpret complex historical documents.



\---



\## 👩‍💻 Author



\*\*Neha Jaripiti\*\*



CSE (AI \& ML) Student



\* GitHub: https://github.com/nehajaripiti



\---



\## 📄 Disclaimer



LegacyScribe provides AI-assisted results. Transcriptions and historical interpretations may contain errors and should be independently verified when used for academic, historical, or research purposes.



\---



\## 📜 License



This project is intended for educational and portfolio purposes.



