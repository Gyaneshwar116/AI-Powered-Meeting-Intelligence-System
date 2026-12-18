import io
import json
import os
import tempfile

import pandas as pd
from langchain_community.document_loaders import CSVLoader, PyPDFLoader, TextLoader


def load_transcript(uploaded_file) -> str:
    """Load an uploaded TXT, PDF, CSV, or Excel meeting file into plain text."""
    filename = uploaded_file.name.lower()
    raw_bytes = uploaded_file.getvalue()

    if filename.endswith((".xlsx", ".xls")):
        sheets = pd.read_excel(io.BytesIO(raw_bytes), sheet_name=None)
        sections = []
        for sheet_name, dataframe in sheets.items():
            sections.append(f"--- Sheet: {sheet_name} ---")
            sections.append(dataframe.fillna("").to_string(index=False))
        return "\n".join(sections).strip()

    file_extension = os.path.splitext(filename)[1]
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
            temp_file.write(raw_bytes)
            temp_path = temp_file.name

        if filename.endswith(".txt"):
            loader = TextLoader(temp_path, encoding="utf-8")
        elif filename.endswith(".pdf"):
            loader = PyPDFLoader(temp_path)
        elif filename.endswith(".csv"):
            loader = CSVLoader(temp_path, encoding="utf-8")
        else:
            raise ValueError(f"Unsupported transcript format: {uploaded_file.name}")

        documents = loader.load()
        return "\n".join(doc.page_content for doc in documents).strip()

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def load_people_directory(uploaded_file) -> list[dict]:
    """Load an uploaded JSON, CSV, or Excel employee directory into a list of dicts."""
    filename = uploaded_file.name.lower()
    raw_bytes = uploaded_file.getvalue()

    if filename.endswith(".json"):
        return json.loads(raw_bytes.decode("utf-8"))
    elif filename.endswith(".csv"):
        dataframe = pd.read_csv(io.BytesIO(raw_bytes))
        return dataframe.fillna("").to_dict(orient="records")
    elif filename.endswith((".xlsx", ".xls")):
        dataframe = pd.read_excel(io.BytesIO(raw_bytes))
        return dataframe.fillna("").to_dict(orient="records")
    else:
        raise ValueError(f"Unsupported directory format: {uploaded_file.name}")