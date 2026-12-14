"""Build the index: PDF -> metadata -> chunks -> embeddings. Run: python -m kb_assistant.ingest"""
import hashlib
from datetime import date

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .config import (CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR, EMBEDDING_MODEL,
                     INDEX_PATH)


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


def build_index():
    docs = load_documents()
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
