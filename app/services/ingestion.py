from typing import Iterable
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from docx import Document as DocxDocument
from pathlib import Path

supported_docs = ["pdf", "txt", "docx","md", "csv", "json", "html", "xml"]

def load_documents(file_path: Path| str) -> list[Document]:
    file_path = Path(file_path)
    file_extension = file_path.suffix.lower()

    if file_extension == ".pdf":
        loader = PyPDFLoader(file_path)
    elif file_extension == ".txt":
        loader = TextLoader(file_path)
    elif file_extension == ".docx":
        loader = DocxDocument(file_path)
        text = "\n".join([para.text for para in loader.paragraphs])
        return [Document(page_content=text)]
    elif file_extension == ".md":
        loader = TextLoader(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_extension}")

    return loader.load()


def chunk_documents(docs: Iterable[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size = 900, chunk_overlap=120, add_start_index=True)
    return splitter.split_documents(list(docs))