from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain.tools import tool

VECTORSTORE = None


def build_ehr_vectorstore(pdf_paths: list) -> None:
    """Load EHR PDFs and build FAISS vector store."""
    
    global VECTORSTORE
    all_docs = []

    for path in pdf_paths:
        loader = PyPDFLoader(path)
        all_docs.extend(loader.load())

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )

    chunks = splitter.split_documents(all_docs)

    embeddings = OpenAIEmbeddings()

    VECTORSTORE = FAISS.from_documents(chunks, embeddings)

    print(f"[EHR] Built vector store with {len(chunks)} chunks")


@tool
def search_patient_history(query: str) -> str:
    """Search patient medical history for relevant information."""

    if VECTORSTORE is None:
        return "No patient records loaded. Please upload EHR documents."

    docs = VECTORSTORE.similarity_search(query, k=4)

    context = "\n\n".join([d.page_content for d in docs])

    return f"Relevant patient history:\n{context}"