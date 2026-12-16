
import streamlit as st
import json
import pandas as pd
from datetime import date
# from io import BytesIO

# # Import project components
# from services.meeting_analyzer import analyze_meeting
# from services.action_extractor import extract_action_items
# from services.employee_mapper import employee_mapper
# from services.deadline_resolver import resolve_deadlines
# from services.priority_classifier import classify_priority
# # from services.intelligence_extractor import extract_intelligence
# from services.report_generator import generate_text_report


# --------------------------------
# Page Configuration
# --------------------------------

st.set_page_config(
    page_title="AI Meeting Intelligence",
    page_icon="📋",
    layout="wide"
)

st.title("AI-Powered Meeting Intelligence System")
st.write(
    "Upload meeting transcripts and employee details "
    "to automatically generate meeting intelligence."
)

st.divider()


# --------------------------------
# Sidebar - Input Files
# --------------------------------

st.sidebar.header("Meeting Inputs")

transcript_files = st.sidebar.file_uploader(
    "Upload Meeting Transcripts",
    type=["txt"],
    accept_multiple_files=True
)

employee_file = st.sidebar.file_uploader(
    "Upload Employee JSON",
    type=["json"]
)

reference_date = st.sidebar.date_input(
    "Reference Date",
    value=date.today()
)


# --------------------------------
# Load Employee Data
# --------------------------------

employees = []

if employee_file is not None:
    try:
        employees = json.load(employee_file)

        if not isinstance(employees, list):
            st.sidebar.error("Employee JSON must contain a list.")

    except json.JSONDecodeError:
        st.sidebar.error("Invalid employee JSON file.")


# --------------------------------
# Process Meetings
# --------------------------------

if st.button("Analyze Meetings", type="primary"):

    if not transcript_files:
        st.error("Please upload at least one meeting transcript.")

    elif not employee_file:
        st.error("Please upload employee details.")

    elif not isinstance(employees, list):
        st.error("Invalid employee data format.")

    else:

        all_meetings = []

        progress = st.progress(0)
        status = st.empty()

        try:

            for index, uploaded_file in enumerate(transcript_files):

                status.write(
                    f"Processing: {uploaded_file.name}"
                )

                transcript = uploaded_file.getvalue().decode(
                    "utf-8-sig"
                )

                # 1. Meeting Analysis
                meeting_analysis = analyze_meeting(transcript)

                # 2. Action Item Extraction
                action_items = extract_action_items(transcript)

                # 3. Employee Mapping
                action_items = employee_mapper(
                    action_items,
                    employees
                )

                # 4. Deadline Resolution
                action_items = resolve_deadlines(
                    action_items,
                    reference_date
                )

                # 5. Priority Classification
                action_items = classify_priority(action_items)

                # 6. Meeting Intelligence Extraction
                intelligence = extract_intelligence(transcript)

                # Combine all results
                meeting_data = {
                    "meeting_name": uploaded_file.name,
                    "summary": meeting_analysis,
                    "action_items": action_items,
                    "intelligence": intelligence
                }

                all_meetings.append(meeting_data)

                progress.progress(
                    (index + 1) / len(transcript_files)
                )

            # 7. Report Generation
            st.session_state["meetings"] = all_meetings

            status.success("All meetings processed successfully!")

        except Exception as e:
            st.error(f"Processing failed: {str(e)}")


# --------------------------------
# Display Results
# --------------------------------

if "meetings" in st.session_state:

    meetings = st.session_state["meetings"]

    st.divider()
    st.header("Meeting Analysis Results")

    for meeting in meetings:

        with st.expander(
            f"📋 {meeting['meeting_name']}",
            expanded=True
        ):

            tab1, tab2, tab3 = st.tabs(
                ["Summary", "Action Items", "Intelligence"]
            )

            # Summary
            with tab1:
                st.subheader("Meeting Summary")
                st.write(meeting["summary"])

            # Action Items
            with tab2:
                st.subheader("Extracted Action Items")

                action_items = meeting["action_items"]

                if action_items:
                    df = pd.DataFrame(action_items)
                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("No action items found.")

            # Intelligence
            with tab3:
                st.subheader("Meeting Intelligence")
                st.json(meeting["intelligence"])


    # --------------------------------
    # Download Reports
    # --------------------------------

    st.divider()
    st.header("Download Reports")

    json_data = json.dumps(
        meetings,
        indent=4,
        default=str
    )

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            label="Download JSON Report",
            data=json_data,
            file_name="meeting_report.json",
            mime="application/json"
        )

    with col2:

        report_text = "\n\n".join(
            generate_text_report(meeting)
            for meeting in meetings
        )

        st.download_button(
            label="Download Text Report",
            data=report_text,
            file_name="meeting_report.txt",
            mime="text/plain"
        )
