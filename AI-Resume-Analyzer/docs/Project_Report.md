# ResumeIQ — AI Resume Analyzer
## Abstract
A full-stack educational application compares resume text with job requirements and offers optional LLM coaching. HTML, CSS and JavaScript provide the interface, Flask exposes REST endpoints and MongoDB stores accounts and analysis history.
## Objectives
Automate keyword comparison, identify gaps, offer truthful improvement suggestions, and isolate user history.
## Architecture
HTML/CSS/JavaScript → Flask REST API → text extraction and scoring → MongoDB. Optional Gemini provides coaching independently of the score.
## Methodology
Extract text from PDF, DOCX or TXT; tokenize and remove stop words; compare unique job keywords; check section presence and quantified evidence. Weighted score = 75% keyword coverage + 20% section presence + 5% evidence. LLM output is advisory, not used in scoring.
## Security
Passwords are hashed, JWTs expire, role checks protect admin endpoints, history is scoped to user IDs. Gemini transmits document text externally when selected. Local prototype requires additional hardening before deployment.
## Test plan
Register and log in; upload sample files; compare known keywords; test invalid files, missing provider, history isolation, admin authorization and export. Live integration remains to be verified.
## Limitations and future work
Heuristic scores are not official ATS scores; scanned PDFs are unsupported; add semantic embeddings, OCR, automated integration tests and deployment security in future.
## Conclusion
ResumeIQ demonstrates full-stack development and optional LLM integration for career coaching.
## Viva
1. Why MongoDB? Flexible document schema for analysis results.
2. Why JWT? Signed expiring authentication tokens.
3. Is the score official? No, it is a transparent heuristic.
4. Why Gemini? Hosted language model inference without a local model installation.
5. What if AI fails? Deterministic scoring still works.
6. Why hash passwords? Avoid storing plaintext credentials.
