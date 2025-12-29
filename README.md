1. Backend:
   cd ai-auditor-backend
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn main:app --reload

2. Frontend:
   cd Ai_Auditor
   npm install
   npm run dev

3. Login credentials (frontend):
   Username: admin
   Password: admin

3. Test
   Open Swagger UI: http://127.0.0.1:8000/docs
   Use POST /api/v1/audit to run a sample audit
   - Example JSON request:

```json
{
  "text": "This is a test audit.",
  "client": "TestClient",
  "model_name": "gpt-3.5-turbo"
}

# Hi, I'm Shreyash Gharge 👋  

🚀 Backend Engineer | AI Systems | FastAPI | Python  

I’m a backend-focused developer working on **AI monitoring, auditing, and compliance systems**.  
Currently building an **AI Auditor platform** inspired by tools like **Google STAX**, focused on:

- LLM auditing & safety analysis  
- Risk scoring & compliance checks  
- FastAPI-based scalable backend systems  
- Clean API design & backend–frontend integration  

---

## 🧠 What I’m Working On

🔹 **AI Auditor Platform**
- FastAPI backend with modular audit engine  
- Model evaluation using test prompts  
- Risk & severity calculation (safety, misuse, compliance)  
- REST APIs consumed by a Next.js frontend  

🔹 **Backend Architecture**
- Async APIs with FastAPI & Uvicorn  
- Clean service & router separation  
- Production-ready API patterns  

---

## 🛠 Tech Stack

**Backend**
- Python  
- FastAPI  
- Uvicorn  
- Pydantic  
- REST APIs  

**AI / LLM**
- OpenAI APIs  
- Prompt testing & evaluation  
- AI safety & compliance concepts  

**Tools**
- Git & GitHub  
- Postman / Swagger  
- VS Code  

---

## 📌 Featured Project

### 🔍 AI Auditor Backend
> An AI auditing system to evaluate LLM behavior, risks, and policy violations.

**Key Features**
- `/api/v1/audit` – Run AI audits using test prompts  
- Model-based risk analysis  
- Extensible audit rules engine  
- Swagger API documentation  

📂 Repo: *(add link once pushed)*

---

## 📈 What I Care About

- Writing **clean, debuggable backend code**
- Building **real-world AI infrastructure**
- Understanding systems end-to-end (API → logic → data → UI)
- Making backend demos **CEO-ready** ✨  

---

## 📫 Connect With Me

- GitHub: https://github.com/ShreyashGharge  

---

⭐ Always learning. Always building.
