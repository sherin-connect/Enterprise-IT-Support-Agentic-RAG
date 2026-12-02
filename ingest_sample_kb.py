
import argparse
import hashlib
import logging
from pathlib import Path

from pinecone import Pinecone

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
    CSVLoader,
    BSHTMLLoader,
)
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore

from app.core.config import get_settings


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

settings = get_settings()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".md",
    ".docx",
    ".csv",
    ".json",
    ".html",
    ".xml",
}

BATCH_SIZE = 100

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 2. Initialize embedding model
# --------------------------------------------------

def get_embedding_model():

    logger.info(
        "Loading embedding model: %s",
        settings.EMBEDDING_MODEL
    )

    return HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


# --------------------------------------------------
# 3. Load individual files
# --------------------------------------------------

def load_file(file_path: Path):

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        loader = PyPDFLoader(str(file_path))

    elif extension == ".docx":
        loader = Docx2txtLoader(str(file_path))

    elif extension == ".csv":
        loader = CSVLoader(str(file_path))

    elif extension == ".html":
        loader = BSHTMLLoader(str(file_path))

    elif extension in {".txt", ".md", ".json", ".xml"}:
        loader = TextLoader(
            str(file_path),
            encoding="utf-8",
        )

    else:
        return []

    documents = loader.load()

    # Attach useful metadata to every document.
    for document in documents:
        document.metadata["source"] = str(
            file_path.relative_to(BASE_DIR)
        )
        document.metadata["file_name"] = file_path.name
        document.metadata["file_type"] = extension

    return documents


# --------------------------------------------------
# 4. Scan data directory and load documents
# --------------------------------------------------

def load_all_documents():

    if not DATA_DIR.exists():
        raise FileNotFoundError(
            f"Data directory not found: {DATA_DIR}"
        )

    all_documents = []
    successful_files = 0
    failed_files = 0

    files = sorted(
        path
        for path in DATA_DIR.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    logger.info("Found %d supported files.", len(files))

    for file_path in files:

        try:
            documents = load_file(file_path)

            if documents:
                all_documents.extend(documents)
                successful_files += 1

                logger.info(
                    "Loaded: %s (%d document pages/records)",
                    file_path.name,
                    len(documents),
                )

        except Exception:
            failed_files += 1
            logger.exception("Failed to load: %s", file_path)

    logger.info("Files loaded successfully: %d", successful_files)
    logger.info("Files failed: %d", failed_files)
    logger.info("Total document objects: %d", len(all_documents))

    return all_documents


# --------------------------------------------------
# 5. Split documents into chunks
# --------------------------------------------------

def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=120,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    # Remove empty chunks.
    chunks = [
        chunk for chunk in chunks
        if chunk.page_content.strip()
    ]

    logger.info("Total chunks created: %d", len(chunks))

    return chunks


# --------------------------------------------------
# 6. Generate deterministic chunk IDs
# --------------------------------------------------

def generate_chunk_id(document, chunk_index):

    source = document.metadata.get("source", "unknown")

    unique_string = f"{source}:{chunk_index}"

    return hashlib.sha256(
        unique_string.encode("utf-8")
    ).hexdigest()


# --------------------------------------------------
# 7. Connect to Pinecone and validate index
# --------------------------------------------------

def connect_to_pinecone():

    pc = Pinecone(
        api_key=settings.PINECONE_API_KEY
    )

    index_description = pc.describe_index(
        settings.PINECONE_INDEX_NAME
    )

    index_dimension = index_description.dimension

    logger.info(
        "Pinecone index: %s",
        settings.PINECONE_INDEX_NAME
    )

    logger.info(
        "Pinecone dimension: %s",
        index_dimension
    )

    return pc, index_description, pc.Index(
        settings.PINECONE_INDEX_NAME
    )


# --------------------------------------------------
# 8. Push chunks into Pinecone
# --------------------------------------------------

def push_to_vector_db(
    chunks,
    vector_store,
    batch_size=BATCH_SIZE,
):

    total_chunks = len(chunks)

    for start in range(0, total_chunks, batch_size):

        batch = chunks[start:start + batch_size]

        ids = [
            generate_chunk_id(chunk, start + i)
            for i, chunk in enumerate(batch)
        ]

        vector_store.add_documents(
            documents=batch,
            ids=ids,
        )

        logger.info(
            "Uploaded %d / %d chunks",
            min(start + len(batch), total_chunks),
            total_chunks,
        )


# --------------------------------------------------
# 9. Main ingestion pipeline
# --------------------------------------------------

def main(reset=False):

    logger.info("Starting ingestion pipeline.")

    # Load files.
    documents = load_all_documents()

    if not documents:
        logger.warning("No documents found. Nothing to ingest.")
        return

    # Split documents.
    chunks = split_documents(documents)

    if not chunks:
        logger.warning("No usable chunks found.")
        return

    # Initialize embeddings.
    embeddings = get_embedding_model()

    # Connect to Pinecone.
    pc, index_description, index = connect_to_pinecone()

    # Validate embedding dimension against index dimension.
    test_vector = embeddings.embed_query("dimension check")
    embedding_dimension = len(test_vector)

    logger.info(
        "Embedding model dimension: %d",
        embedding_dimension
    )

    if embedding_dimension != index_description.dimension:
        raise ValueError(
            f"Dimension mismatch! Embedding model produces "
            f"{embedding_dimension} dimensions, but Pinecone "
            f"index expects {index_description.dimension}."
        )

    # Optional: delete all vectors in this namespace.
    if reset:
        logger.warning(
            "Deleting all vectors in namespace: %s",
            settings.PINECONE_NAMESPACE
        )

        index.delete(
            delete_all=True,
            namespace=settings.PINECONE_NAMESPACE,
        )

    # Initialize vector store.
    vector_store = PineconeVectorStore(
        index=index,
        embedding=embeddings,
        namespace=settings.PINECONE_NAMESPACE,
    )

    # Upload in batches.
    push_to_vector_db(
        chunks=chunks,
        vector_store=vector_store,
    )

    logger.info("Ingestion completed successfully.")

    # Verify with a test query.
    results = vector_store.similarity_search(
        "What is the IT support policy?",
        k=3,
    )

    logger.info("Verification results: %d", len(results))

    for result in results:
        print("\n------------------------------")
        print("SOURCE:", result.metadata.get("source"))
        print("CONTENT:", result.page_content[:300])


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Ingest files from the data directory into Pinecone."
    )

    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete all vectors in the configured namespace before ingestion.",
    )

    args = parser.parse_args()

    main(reset=args.reset)
