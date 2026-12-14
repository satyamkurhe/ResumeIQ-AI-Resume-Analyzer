# ResumeIQ – AI Resume Analyzer (keyword-based baseline)
Local educational full-stack mini project. HTML/CSS/JavaScript + Flask + MongoDB. Gemini API is optional; account quotas and charges may apply. The score combines keyword coverage, section presence and quantified evidence, not a validated ATS or AI prediction. JWT authentication and role-based admin access are included. Intended for local educational use. Resume text is processed in memory; filename, keyword results and score are stored in MongoDB.

## Setup (Windows / VS Code)
Install Python 3.10+, MongoDB Community Server. Start MongoDB service. Open a terminal in this folder.

Backend:
```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```
On macOS/Linux use `source .venv/bin/activate` and `cp .env.example .env`.

Open http://localhost:5000. Upload sample_resume.txt and paste sample_job.txt content. MongoDB creates resume_analyzer.analyses automatically. For Atlas, replace MONGO_URI in backend/.env with your connection string; never commit credentials.

## Architecture
HTML/CSS/JavaScript -> multipart REST POST /api/analyze -> Flask -> PDF/DOCX/TXT extraction -> keyword comparison -> MongoDB. GET /api/history returns the signed-in user’s latest 30 results. Scanned PDFs require OCR, which is not included. Do not expose this local demo publicly without HTTPS, rate limiting and further privacy controls.

## Viva
- Why MongoDB? Flexible document storage for analysis results.
- How is score calculated? 75% keyword coverage, 20% section presence, 5% quantified evidence.
- Why REST? Separates frontend and backend.
- Future scope: semantic embeddings, OCR and validated scoring.

## Accounts
Register in the browser. To create an administrator, run `python create_admin.py` from the backend environment. Sign in with those credentials. Admin can list accounts, see analysis counts and delete regular users and their histories. Set JWT_SECRET in backend/.env to a long random secret for persistent tokens; otherwise tokens expire on server restart. Existing anonymous analyses are not visible to accounts.

## Windows quick start
1. Install Python 3.12 with PATH enabled and MongoDB Community Server as a service.
2. Extract the ZIP. Double-click setup.bat to install libraries and generate a JWT secret.
3. In the Notepad window paste your NEW key after GEMINI_API_KEY= and save. Never share the key. Revoke any previously exposed key. Leave blank for ATS-only mode.
4. Double-click run.bat, then open http://localhost:5000. Register and sign in.
5. Select Gemini for AI feedback, or ATS only for local scoring. Gemini sends resume and job text to Google; use sample or authorized data only.
6. Optional: run create-admin.bat to create an admin account.
Model defaults to gemini-2.5-flash; change GEMINI_MODEL in .env if your account does not support it. No Ollama, React or Node.js needed. Windows batch execution and live database/API integration have not been tested.
