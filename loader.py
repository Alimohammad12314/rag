"""
Loads PDFs from docs/{program}/{doc_type}/file.pdf and attaches
program + doc_type metadata automatically, based on the file path.

This is the piece that makes the corpus scalable: to add a new
program or document type later, just create a new folder — no
code changes needed here.
"""

from pathlib import Path
from llama_index.core import SimpleDirectoryReader


def extract_metadata(file_path: str) -> dict:
    """
    Derives metadata from a file's path.
    Expects: docs/{program}/{doc_type}/filename.pdf
    """
    p = Path(file_path)
    parts = p.parts

    # parts[-1] = filename, parts[-2] = doc_type, parts[-3] = program
    doc_type = parts[-2] if len(parts) >= 2 else "unknown"
    program = parts[-3] if len(parts) >= 3 else "unknown"

    return {
        "program": program,          # e.g. "btech", "mtech_phd"
        "doc_type": doc_type,        # e.g. "regulations", "ordinances"
        "source_file": p.name,
        # Reserved for future use — populate once amendment tracking is needed.
        # Leaving these as None now avoids a schema migration later.
        "version": None,
        "effective_date": None,
        "source_url": None,
    }


def load_documents(docs_root: str):
    """
    Recursively loads every PDF under docs_root and attaches
    path-derived metadata to each Document object.
    """
    reader = SimpleDirectoryReader(
        input_dir=docs_root,
        recursive=True,
        required_exts=[".pdf"],
        file_metadata=extract_metadata,
    )
    documents = reader.load_data()
    return documents


if __name__ == "__main__":
    import yaml

    with open("config.yaml") as f:
        cfg = yaml.safe_load(f)

    docs = load_documents(cfg["paths"]["docs_root"])
    print(f"Loaded {len(docs)} document(s):")
    for d in docs:
        print(f"  - {d.metadata['source_file']} | program={d.metadata['program']} | doc_type={d.metadata['doc_type']}")
