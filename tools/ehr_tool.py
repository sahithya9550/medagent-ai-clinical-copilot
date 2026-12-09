from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain.tools import tool

def build_ehr_vectorstore(pdf_paths: list[str]) -> FAISS:
    """Load EHR PDFs and build FAISS vector store."""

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

    if not chunks:
        raise ValueError("The uploaded PDFs contain no extractable text.")
    return FAISS.from_documents(chunks, embeddings)


def search_patient_history_tool(vectorstore: FAISS | None = None):
    @tool
    def search_patient_history(query: str) -> str:
        """Search the active session's uploaded sample documents."""
        if vectorstore is None:
            return "No records loaded. Upload a sample PDF first."

        docs = vectorstore.similarity_search(query, k=4)
        return "Relevant document excerpts:\n" + "\n\n".join(doc.page_content for doc in docs)

    return search_patient_history
