# AI-Powered Meeting Intelligence System

> **An end-to-end GenAI pipeline that turns raw meeting transcripts into structured, evidence-backed summaries, assigned action items, resolved deadlines, and risk reports.**

## Why This Project Exists
Teams spend hours in meetings, but critical decisions, task owners, and deadlines routinely get buried in long transcripts. Manual note-taking is slow, inconsistent, and hard to audit.

This application automates post-meeting reporting by ingesting multi-participant transcripts and an optional employee directory, running a modular **7-component LLM + deterministic Python pipeline**, and delivering traceable outputs through an interactive **Streamlit** dashboard.

---

## Key Engineering Highlights
- **Modular 7-Component Architecture:** Separates concerns across dedicated pipeline stages rather than relying on a single monolithic prompt.
- **Type-Safe LLM Orchestration:** Uses **LangChain Expression Language (LCEL)** (`prompt | model | parser`) with **Pydantic** schemas (`PydanticOutputParser`) to enforce strict, validated JSON outputs at every stage.
- **Traceability & Hallucination Control:** Every extracted action item includes its **source timestamp**, **verbatim supporting evidence quote**, and **priority classification reasoning**.
- **Deterministic Post-Processing:** Combines LLM reasoning with deterministic Python logic for **employee directory mapping** (role, email, assignment status: `Confirmed`, `Tentative`, or `Unassigned`) and **relative deadline resolution** against a configurable reference date.
- **Multi-Format Enterprise Input:** Supports batch uploads of transcripts (`TXT`, `PDF`, `CSV`, `XLSX`, `XLS`) and employee directories (`JSON`, `CSV`, `XLSX`, `XLS`).
- **Downloadable Deliverables:** Exports consolidated outputs in both machine-readable **JSON** (`consolidated_meeting_report.json`) and executive-ready **Markdown** (`consolidated_meeting_report.md`).

---

## System Architecture

```text
Meeting Transcripts (TXT / PDF / CSV / Excel) + Employee Directory (Optional)
                                │
                                ▼
                    file_loader.py (Ingestion)
                                │
                                ▼
                src/workflow.py (Pipeline Orchestrator)
                                │
   ┌────────────────────────────┼────────────────────────────┐
   ▼                            ▼                            ▼
1. Meeting Analysis      2. Action Extraction      6. Intelligence Extraction
   (Summary, Topics,        (Tasks, Timestamps,       (Decisions, Risks,
    Key Points)              Evidence Quotes)          Dependencies, Questions)
                                │
                                ▼
                     3. Employee Mapping
                        (Owner, Email, Role, Status)
                                │
                                ▼
                     4. Deadline Resolution
                        (Relative Date -> Exact Date)
                                │
                                ▼
                     5. Priority Classification
                        (Critical / High / Medium / Low + Reason)
                                │
                                ▼
                     7. Report Generation
                        (Consolidated JSON & Markdown)
                                │
                                ▼
              app.py (Streamlit Dashboard & Downloads)

```


## Project Structure

```text
AI-Powered-Meeting-Intelligence-System/
├── app.py                        # Streamlit web interface
├── file_loader.py                # Transcript & employee directory loaders
├── Requirements.txt              # Python dependencies
├── data/                         # Sample transcripts & directory
│   ├── incident_review.txt
│   ├── people.json
│   ├── product_sync.txt
│   └── sprint_planning.txt
└── src/
    ├── llm_client.py             # Gemini LLM initialization
    ├── schemas.py                # Pydantic data schemas
    ├── workflow.py               # End-to-end pipeline orchestration
    └── components/
        ├── meeting_analysis.py
        ├── action_extraction.py
        ├── employee_mapping.py
        ├── deadline_resolution.py
        ├── priority_classification.py
        ├── intelligence_extraction.py
        └── report_generation.py
```

## Tech Stack
Language: Python 

Frontend: Streamlit

LLM & Orchestration: LangChain (LCEL), langchain-google-genai (Gemini) & Groq

Data Validation & Processing: Pydantic, Pandas

File uploader: Document Loader using langchain and pandas
