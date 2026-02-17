# Audit Agent App

Small assistant for IT compliance audits: compares uploaded policy documents with audit logs and helps generate audit reports.

Features
- Search compliance policy text
- Analyze pre-loaded audit logs via safe Python sandbox
- Build vector store for policy retrieval

Prerequisites
- Python 3.10+
- An OpenAI API key

Quick start

1. Create and activate a virtual environment

   Windows (PowerShell):

   ```powershell
   python -m venv venv
   venv\Scripts\Activate
   pip install -r requirements.txt
   ```

2. Run the app (Streamlit example)

   ```powershell
   streamlit run app.py
   ```

Repository layout
- app.py — entry point
- generate_data.py — helper to produce sample data
- requirements.txt — Python deps
- data/ — local data (ignored by git by default)
- src/ — application source code

Security & data
- The repository gitignore excludes `data/` to avoid committing sensitive logs. Add a `.gitkeep` if you need an empty folder tracked.
- Keep your API key in environment variables; do NOT commit `.env` files.

License

This project is available under the MIT License. See `LICENSE`.
