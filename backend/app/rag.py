from pathlib import Path
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .config import settings

COLLECTION = "moroccan_admin_docs"


def _clients():
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Set it in your .env file.")
    embeddings = OpenAIEmbeddings(model=settings.openai_embedding_model, api_key=settings.openai_api_key)
    store = Chroma(collection_name=COLLECTION, embedding_function=embeddings, persist_directory=settings.chroma_path)
    return store


def index_pdf(path: Path, document_id: str) -> int:
    pages = PyPDFLoader(str(path)).load()
    for page in pages:
        page.metadata.update({"document_id": document_id, "document": path.name})
    chunks = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150).split_documents(pages)
    if not chunks:
        raise ValueError("No extractable text found in this PDF. Scanned PDFs need OCR before ingestion.")
    _clients().add_documents(chunks, ids=[f"{document_id}-{i}" for i in range(len(chunks))])
    return len(chunks)


def delete_document(document_id: str) -> None:
    _clients().delete(where={"document_id": document_id})


def list_indexed_documents() -> list[dict]:
    result = _clients().get(include=["metadatas"])
    documents = {}
    for meta in result.get("metadatas", []):
        if meta:
            documents[meta["document_id"]] = meta.get("document", "Document")
    return [{"id": key, "filename": value} for key, value in documents.items()]


def answer_question(question: str, language: str = "auto") -> tuple[str, list[dict]]:
    store = _clients()
    docs = store.similarity_search(question, k=settings.top_k)
    if not docs:
        return "No relevant documents were found. Aucun document pertinent n'a été trouvé.", []
    context = "\n\n".join(f"[Source {i+1}: {d.metadata.get('document', 'Document')}, page {d.metadata.get('page', 0) + 1}]\n{d.page_content}" for i, d in enumerate(docs))
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You answer questions about Moroccan administrative documents. Use only the supplied context. If it does not contain the answer, say so clearly. Answer in the same language as the question unless the requested language is fr (French) or ar (Arabic). Cite supporting source numbers inline, such as [1]. Do not invent legal or administrative facts.\n\nContext:\n{context}"),
        ("human", "Requested language: {language}\nQuestion: {question}"),
    ])
    chain = prompt | ChatOpenAI(model=settings.openai_chat_model, api_key=settings.openai_api_key, temperature=0)
    answer = chain.invoke({"context": context, "question": question, "language": language}).content
    citations = [{"document": d.metadata.get("document", "Document"), "page": d.metadata.get("page", 0) + 1, "excerpt": d.page_content[:280]} for d in docs]
    return str(answer), citations
