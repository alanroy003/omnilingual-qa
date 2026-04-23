# src/ingest.py  — Part 1: Text Extraction
import fitz  # PyMuPDF
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
from src.utils import load_config


def extract_text_from_pdf(pdf_path: str) -> list[dict]:
    """
    Opens a PDF and extracts text from every page.
    Returns a list of dicts: [{page: int, text: str}, ...]
    """
    doc = fitz.open(pdf_path)
    pages = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text")   # "text" mode preserves Unicode
        text = text.strip()

        if text:  # skip blank pages
            pages.append({
                "page": page_num + 1,
                "text": text,
            })

    doc.close()
    return pages


def chunk_pages(
    pages: list[dict],
    source_file: str,
    language_code: str,
    chunk_size: int = 400,
    chunk_overlap: int = 60,
) -> list[dict]:
    """
    Splits extracted page text into overlapping chunks.
    Each chunk carries metadata: source, language, page number.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", "। ", ". ", " ", ""],
        # Note: "। " is the Devanagari danda (sentence terminator for Hindi)
    )

    chunks = []
    for page_data in pages:
        splits = splitter.split_text(page_data["text"])
        for i, split in enumerate(splits):
            if len(split.strip()) < 30:  # skip very short fragments
                continue
            chunks.append({
                "text": split.strip(),
                "source": Path(source_file).name,
                "language": language_code,
                "page": page_data["page"],
                "chunk_index": len(chunks),
            })

    return chunks


# Maps filename prefix to language code
# Filename convention: {lang_code}_{document_name}.pdf
def detect_language_from_filename(filename: str) -> str:
    prefix = Path(filename).stem.split("_")[0].lower()
    valid = {"en", "ml", "ta", "hi", "de"}
    return prefix if prefix in valid else "en"

def ingest_all(data_dir: str = "data/") -> list[dict]:
    """
    Reads all PDFs in data_dir, extracts and chunks text.
    Returns a flat list of all chunks across all documents.
    """
    config = load_config()
    chunk_size = config["retrieval"]["chunk_size"]
    chunk_overlap = config["retrieval"]["chunk_overlap"]

    all_chunks = []
    pdf_files = [f for f in os.listdir(data_dir) if f.endswith(".pdf")]

    if not pdf_files:
        raise FileNotFoundError(f"No PDF files found in {data_dir}")

    for pdf_file in sorted(pdf_files):
        pdf_path = os.path.join(data_dir, pdf_file)
        lang_code = detect_language_from_filename(pdf_file)

        print(f"  📄 {pdf_file} [{lang_code.upper()}]", end=" ... ")
        pages = extract_text_from_pdf(pdf_path)
        chunks = chunk_pages(pages, pdf_file, lang_code, chunk_size, chunk_overlap)
        all_chunks.extend(chunks)
        print(f"{len(chunks)} chunks from {len(pages)} pages")

    print(f"\n✅ Total chunks: {len(all_chunks)} across {len(pdf_files)} documents")
    return all_chunks


if __name__ == "__main__":
    print("Running ingestion pipeline...\n")
    chunks = ingest_all()