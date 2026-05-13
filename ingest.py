#!/usr/bin/env python3
"""
Add texts to the Stoic Guide knowledge base.

Usage:
    python ingest.py                        # process all .txt files in texts/
    python ingest.py path/to/file.txt       # process one or more specific files

File naming convention:
    'Author Name - Work Title.txt'
    e.g.  'Marcus Aurelius - Meditations.txt'
          'Epictetus - Enchiridion.txt'
          'Lao Tzu - Tao Te Ching.txt'

The author and work names are parsed directly from the filename.
Drop any plain-text file (including raw Project Gutenberg downloads) into
the texts/ folder and run this script — it handles the rest.
"""

import os
import sys
import glob
import chromadb

CHROMA_PATH = os.path.join(os.path.dirname(__file__), "chroma_db")
COLLECTION_NAME = "stoic_texts"
TEXTS_DIR = os.path.join(os.path.dirname(__file__), "texts")


def parse_filename(filepath: str) -> tuple[str, str]:
    base = os.path.splitext(os.path.basename(filepath))[0]
    if " - " in base:
        author, work = base.split(" - ", 1)
        return author.strip(), work.strip()
    return base.strip(), "Unknown Work"


def clean_gutenberg(text: str) -> str:
    """Strip Project Gutenberg header and footer if present."""
    start = text.find("*** START OF")
    if start != -1:
        text = text[text.find("\n", start) + 1:]
    end = text.find("*** END OF")
    if end != -1:
        text = text[:end]
    return text.strip()


def chunk_text(text: str, max_words: int = 300, overlap_words: int = 30) -> list[str]:
    """Split text into overlapping word-count-bounded chunks, respecting paragraph breaks."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current: list[str] = []

    for para in paragraphs:
        words = para.split()
        if len(current) + len(words) > max_words:
            if current:
                chunks.append(" ".join(current))
            current = current[-overlap_words:] + words
        else:
            current.extend(words)

    if current:
        chunks.append(" ".join(current))

    return [c for c in chunks if len(c.split()) > 20]


def ingest_file(filepath: str, collection) -> int:
    author, work = parse_filename(filepath)
    source_file = os.path.basename(filepath)

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        raw = f.read()

    text = clean_gutenberg(raw)
    chunks = chunk_text(text)

    if not chunks:
        print(f"  ✗ {source_file}: no usable content found after cleaning")
        return 0

    # Remove any previously ingested chunks from this file
    existing = collection.get(where={"source_file": source_file})
    if existing["ids"]:
        collection.delete(ids=existing["ids"])
        print(f"  ~ removed {len(existing['ids'])} old chunks for {source_file}")

    base_id = source_file.replace(" ", "_").replace(".", "_")
    ids = [f"{base_id}_{i}" for i in range(len(chunks))]
    metadatas = [
        {"author": author, "work": work, "source_file": source_file}
        for _ in chunks
    ]

    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        collection.add(
            documents=chunks[i : i + batch_size],
            metadatas=metadatas[i : i + batch_size],
            ids=ids[i : i + batch_size],
        )

    print(f"  ✓ {author} — {work}  ({len(chunks)} chunks)")
    return len(chunks)


def main():
    if len(sys.argv) > 1:
        files = sys.argv[1:]
    else:
        os.makedirs(TEXTS_DIR, exist_ok=True)
        files = glob.glob(os.path.join(TEXTS_DIR, "*.txt"))
        if not files:
            print(f"No .txt files found in {TEXTS_DIR}/")
            print("Name your files like:  'Marcus Aurelius - Meditations.txt'")
            return

    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(COLLECTION_NAME)

    print(f"Ingesting {len(files)} file(s)...\n")
    total = sum(ingest_file(f, collection) for f in sorted(files))
    print(f"\nDone. {total} new chunks added. Total in DB: {collection.count()}")


if __name__ == "__main__":
    main()
