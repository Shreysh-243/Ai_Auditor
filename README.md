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