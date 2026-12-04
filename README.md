# 🤖 Codenixia AI Business Automation Assistant

An intelligent, full-stack business automation assistant built for the **Codenixia AI / LLM / Automation Internship Assessment**. The application resolves domain-specific customer queries using a RAG knowledge engine (text + PDF), qualifies incoming leads with AI scoring, triggers automated personalized email workflows via SMTP, and provides a password-protected Admin CRM & Analytics Dashboard.

---

## 🚀 Key Features

1. **AI Business Assistant (RAG Chatbot):** Conversational assistant grounded on `knowledge_base.txt` and dynamically uploaded company PDFs to answer program, internship, and service queries accurately with smart buying-intent detection.
2. **Lead Capture & Callback System:** Interactive inquiry form capturing prospect details and service interests.
3. **AI Lead Qualification & Drafting:** Analyzes incoming messages using Google Gemini (`gemini-3.5-flash-lite`) to classify lead urgency (`Hot`, `Warm`, `Cold`), summarize intent, and draft a personalized follow-up email.
4. **Automated Email Workflows:** Dispatches instant confirmation emails to leads via Gmail SMTP and sends real-time high-priority email alerts to the admin for `Hot` leads.
5. **Persistent SQLite CRM Database:** Stores all lead records, AI classifications, intent summaries, email statuses, and CRM follow-up stages.
6. **Admin CRM & Analytics Dashboard:** Password-protected control center featuring KPI metrics, interactive Plotly Donut & Bar charts, multi-filter search, CRM status management (`Pending`, `Contacted`, `Converted`, `Closed`), dynamic PDF knowledge base uploader, and CSV export.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    User([User / Prospect]) --> UI[Streamlit Web Interface]
    
    subgraph Frontend Modules
        UI --> Chat[AI Chatbot Tab]
        UI --> Form[Lead Capture Form]
        UI --> Admin[Admin CRM & Analytics]
    end
    
    Chat <--> KB[(Text & PDF Knowledge Base)]
    Chat <--> Gemini[Google Gemini API]
    
    Form --> Workflow[Automation Engine]
    Workflow --> Gemini
    Workflow --> SMTP[Gmail SMTP Service]
    Workflow --> DB[(SQLite CRM Database)]
    
    Admin <--> DB
    Admin --> KB
```

---

## 🛠️ Technology Stack

* **Programming Language:** Python 3.13
* **Frontend & Framework:** Streamlit (Custom Dark Glassmorphism UI)
* **AI / LLM Integration:** Google GenAI SDK (`gemini-3.5-flash-lite`)
* **Database:** SQLite3
* **Automation & Notifications:** Python `smtplib` (SSL) + Structured JSON LLM Output
* **Analytics & Visualization:** Pandas, Plotly Express, PyPDF

---

## 📂 Project Structure

```text
codenixia-ai-business-assistant/
├── app.py                  # Main Streamlit UI (Chatbot, Lead Form, Admin CRM)
├── llm_service.py          # Gemini API integration for RAG Q&A and AI lead scoring
├── automation.py           # End-to-end automation pipeline & SMTP email dispatch
├── database.py             # SQLite database schema and CRM CRUD operations
├── knowledge_base.txt      # Company programs, services, and FAQ context
├── requirements.txt        # Python dependencies
├── .gitignore              # Excludes secrets, virtual environment, and local DB
└── README.md               # Project documentation & architecture diagram
```

---

## ⚙️ Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/DivyanshB18/codenixia-ai-business-assistant.git](https://github.com/DivyanshB18/codenixia-ai-business-assistant.git)
   cd codenixia-ai-business-assistant
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure secrets:**
   Create `.streamlit/secrets.toml` in the project root and add:
   ```toml
   GEMINI_API_KEY = "your_gemini_api_key"
   SENDER_EMAIL = "your_gmail_address"
   SENDER_APP_PASSWORD = "your_gmail_app_password"
   ADMIN_PASSWORD = "your_admin_password"
   ```

5. **Run the application:**
   ```bash
   streamlit run app.py
   ```