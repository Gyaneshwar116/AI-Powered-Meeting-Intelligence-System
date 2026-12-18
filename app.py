import sys
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from file_loader import load_people_directory, load_transcript  # noqa: E402
from workflow import run_meeting_intelligence_pipeline  # noqa: E402

st.set_page_config(page_title="AI-Powered Meeting Intelligence System", layout="wide")


def _badge_color(val: str) -> str:
    colors = {
        "Confirmed": "background-color: #e6f4ea; color: #137333;",
        "Tentative": "background-color: #fef3c7; color: #b45309;",
        "Unassigned": "background-color: #f1f5f9; color: #475569;",
        "Critical": "background-color: #fee2e2; color: #b91c1c;",
        "High": "background-color: #fce8e6; color: #d93025;",
        "Medium": "background-color: #e8f0fe; color: #1d4ed8;",
        "Low": "background-color: #e6f4ea; color: #137333;",
        "Needs Review": "background-color: #fef3c7; color: #b45309;",
    }
    return colors.get(val, "")


st.title("AI-Powered Meeting Intelligence System")
st.caption("Convert multi-participant meeting transcripts into traceable summaries, action items, decisions, and risks.")

# --- Section 1: Input ---
st.subheader("Section 1: Input")
col1, col2, col3 = st.columns([1.2, 1.0, 1.0])

with col1:
    with st.container(border=True):
        uploaded_transcripts = st.file_uploader(
            "Upload Meeting Transcripts",
            type=["txt", "pdf", "csv", "xlsx", "xls"],
            accept_multiple_files=True,
            help="Supports TXT, PDF, CSV, and Excel files.",
        )

with col2:
    with st.container(border=True):
        uploaded_people = st.file_uploader(
            "Upload Employee Directory (Optional)",
            type=["json", "csv", "xlsx", "xls"],
            help="Supports JSON, CSV, and Excel files.",
        )

with col3:
    with st.container(border=True):
        reference_date = st.date_input("Reference Date", value=date(2026, 12, 16), format="DD/MM/YYYY")
        run_btn = st.button("Process Meetings", type="primary", width="stretch")
        status_box = st.empty()

if run_btn:
    if not uploaded_transcripts:
        st.error("Please upload at least one meeting transcript.")
    else:
        try:
            if uploaded_people is not None:
                people_data = load_people_directory(uploaded_people)
            else:
                people_data = []

            transcripts = [
                (f.name, load_transcript(f)) for f in uploaded_transcripts
            ]

            with st.spinner("Processing meetings..."):
                report, md_report = run_meeting_intelligence_pipeline(
                    transcripts=transcripts,
                    people_data=people_data,
                    reference_date=reference_date,
                    progress_callback=lambda msg: status_box.info(msg),
                )

            st.session_state["report"] = report
            st.session_state["md_report"] = md_report
            status_box.success(
                f"Done! {report.total_meetings_processed} meeting(s), {report.total_action_items} action item(s)."
            )
        except Exception as e:
            status_box.empty()
            st.error(f"Error: {e}")

# --- Section 2: Results ---
if "report" in st.session_state:
    report = st.session_state["report"]
    md_report = st.session_state["md_report"]

    st.subheader("Section 2: Results")
    tab_summary, tab_actions, tab_intel = st.tabs(["Meeting Summary", "Action Items", "Decisions & Risks"])

    with tab_summary:
        for m in report.meetings:
            s = m.summary
            with st.expander(f"{s.meeting_name} ({m.source_file})", expanded=True):
                st.write(f"**Participants:** {', '.join(s.participants)}")
                st.write(s.summary)
                c1, c2 = st.columns(2)
                c1.markdown("**Main Topics**\n" + "\n".join(f"- {t}" for t in s.main_topics))
                c2.markdown("**Key Points**\n" + "\n".join(f"- {p}" for p in s.important_discussion_points))

    with tab_actions:
        rows = [
            {
                "Task ID": item.task_id,
                "Meeting": item.meeting_name,
                "Task": item.task_description,
                "Owner": item.employee_full_name,
                "Email": item.employee_email,
                "Role": item.employee_role,
                "Status": item.assignment_status,
                "Original Deadline": item.original_deadline,
                "Resolved Deadline": item.resolved_deadline,
                "Priority": item.priority,
                "Urgency": item.urgency,
                "Timestamp": item.timestamp,
            }
            for m in report.meetings
            for item in m.action_items
        ]
        if rows:
            df = pd.DataFrame(rows)
            styled = df.style.map(_badge_color, subset=["Status", "Priority", "Urgency"])
            st.dataframe(styled, width="stretch", hide_index=True)

            with st.expander("Evidence & Classification Reasons"):
                for m in report.meetings:
                    for item in m.action_items:
                        st.markdown(
                            f"**{item.task_id}** — {item.classification_reason}  \n"
                            f"> *[{item.timestamp}]* \"{item.supporting_evidence}\""
                        )
        else:
            st.info("No action items found.")

    with tab_intel:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Decisions", sum(len(m.intelligence.decisions) for m in report.meetings))
        c2.metric("Risks", sum(len(m.intelligence.risks) for m in report.meetings))
        c3.metric("Dependencies", sum(len(m.intelligence.dependencies) for m in report.meetings))
        c4.metric("Open Questions", sum(len(m.intelligence.open_questions) for m in report.meetings))

        for m in report.meetings:
            intel = m.intelligence
            with st.expander(f"{m.summary.meeting_name} ({m.source_file})", expanded=True):
                for title, records in [
                    ("Decisions", intel.decisions),
                    ("Risks", intel.risks),
                    ("Dependencies", intel.dependencies),
                    ("Open Questions", intel.open_questions),
                ]:
                    st.markdown(f"**{title}**")
                    if records:
                        st.dataframe(pd.DataFrame([r.model_dump() for r in records]), width="stretch", hide_index=True)
                    else:
                        st.caption("None identified.")

    # --- Section 3: Download Results ---
    st.subheader("Section 3: Download Results")
    d1, d2, _ = st.columns([1.2, 1.4, 2.4])
    d1.download_button(
        "Download JSON Output",
        data=report.model_dump_json(indent=2),
        file_name="consolidated_meeting_report.json",
        mime="application/json",
        width="stretch",
    )
    d2.download_button(
        "Download Markdown Report",
        data=md_report,
        file_name="consolidated_meeting_report.md",
        mime="text/markdown",
        width="stretch",
    )


    