"""Build the index: PDF -> metadata -> chunks -> embeddings. Run: python -m kb_assistant.ingest"""
import hashlib
import re
from datetime import date

import requests
from bs4 import BeautifulSoup
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .config import (CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR, EMBEDDING_MODEL,
                     INDEX_PATH, WEB_SOURCES)


def get_embeddings():
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def file_hash(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_documents():
    """Load every PDF once. Identical files under several folders are de-duplicated
    by content hash, and all their categories are kept as metadata."""
    seen: dict[str, dict] = {}
    for path in sorted(DATA_DIR.rglob("*")):
        if path.suffix.lower() != ".pdf":
            continue
        digest = file_hash(path)
        category = "/".join(path.relative_to(DATA_DIR).parts[:-1])
        if digest in seen:
            seen[digest]["categories"].append(category)
            continue
        seen[digest] = {"path": path, "categories": [category]}

    docs = []
    for digest, info in seen.items():
        path = info["path"]
        try:
            pages = PyPDFLoader(str(path)).load()
        except Exception as e:  # keep going, report at the end
            print(f"SKIP {path.name}: {e}")
            continue
        for page in pages:
            page.metadata.update(
                doc_id=digest[:12],
                title=path.stem,
                file=path.name,
                categories=info["categories"],
                status="approved",              # assumption: content owner approved
                version=digest[:8],             # no version in source: content hash
                indexed_on=date.today().isoformat(),
            )
        docs.extend(pages)
    return docs


def load_web_documents():
    """Fetch each configured page and keep its text. The version is a hash of the
    text, so a changed page gets a new version; retrieved_on records the snapshot date."""
    docs = []
    for src in WEB_SOURCES:
        try:
            resp = requests.get(src["url"], timeout=30,
                                headers={"User-Agent": "Mozilla/5.0 (kb-assistant prototype)"})
            resp.raise_for_status()
        except Exception as e:
            print(f"SKIP {src['url']}: {e}")
            continue
        soup = BeautifulSoup(resp.text, "html.parser")
        # Phone lines live in footer links; keep only those, drop the rest of the footer.
        contacts = []
        for a in soup.find_all("a"):
            t = " ".join(a.get_text(" ", strip=True).split())
            if re.search(r"\d{4}\s?\d{3}\s?\d{4}|\+65\s?\d{4}\s?\d{4}", t) and t not in contacts:
                contacts.append(t)
        for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "svg"]):
            tag.decompose()
        root = soup.find("main") or soup.body
        text = "\n".join(l.strip() for l in root.get_text("\n").splitlines() if l.strip())
        digest = hashlib.sha256((text + "".join(contacts)).encode()).hexdigest()
        meta = dict(doc_id=digest[:12], title=src["title"], file=src["url"], source_url=src["url"],
                    page_label="web", categories=[src["category"]], status="approved",
                    version=digest[:8], indexed_on=date.today().isoformat(),
                    retrieved_on=date.today().isoformat())
        docs.append(Document(page_content=text, metadata=dict(meta)))
        if contacts:  # own chunk so phone-number questions retrieve it directly
            docs.append(Document(
                page_content="Prudential Contact Centre phone number and customer service hours:\n"
                             + "\n".join(contacts),
                metadata={**meta, "page_label": "web (contact)"}))
    return docs


def build_index():
    docs = load_documents() + load_web_documents()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP, add_start_index=True)
    chunks = [c for c in splitter.split_documents(docs) if len(c.page_content.strip()) > 50]
    for i, c in enumerate(chunks):
        c.metadata["chunk_id"] = f"{c.metadata['doc_id']}-{i}"
        # Contextual header: lets product names in questions match the right brochure.
        c.page_content = f"Product document: {c.metadata['title']}\n{c.page_content}"
    store = InMemoryVectorStore(embedding=get_embeddings())
    store.add_documents(chunks)
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    store.dump(str(INDEX_PATH))
    n_docs = len({d.metadata["doc_id"] for d in docs})
    print(f"Indexed {n_docs} unique documents, {len(chunks)} chunks -> {INDEX_PATH}")


if __name__ == "__main__":
    build_index()
