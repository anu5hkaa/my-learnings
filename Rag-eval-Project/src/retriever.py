
import os
import re
import glob
import time

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

load_dotenv()

DATA_DIR = "data"
DB_DIR = "chroma_store"

BATCH_SIZE = 10
DELAY_BETWEEN_BATCHES = 20
MAX_RETRIES = 5


def load_transcripts():
    docs = []

    for path in glob.glob(os.path.join(DATA_DIR, "*.vtt")):
        lines = []

        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if (
                    not line
                    or line == "WEBVTT"
                    or "-->" in line
                    or line.isdigit()
                ):
                    continue

                lines.append(line)

        text = " ".join(lines)

        match = re.search(r"Session[ _]*(\d+)", os.path.basename(path))

        if not match:
            print(f"Skipping file with no session number: {path}")
            continue

        session = match.group(1)

        if text:
            docs.append(
                Document(
                    page_content=text,
                    metadata={"session": session, "source": os.path.basename(path)}
                )
            )

    return docs


def create_embeddings():
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "API key not found. Add GOOGLE_API_KEY or GEMINI_API_KEY to your .env file."
        )

    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        task_type="RETRIEVAL_DOCUMENT",
        google_api_key=api_key,
    )


def add_batch_with_retry(vectorstore, batch, embeddings):
    for attempt in range(MAX_RETRIES):
        try:
            if vectorstore is None:
                vectorstore = Chroma(
                    collection_name="transcripts",
                    persist_directory=DB_DIR,
                    embedding_function=embeddings,
                )

            vectorstore.add_documents(batch)
            return vectorstore

        except Exception as error:
            message = str(error).lower()

            is_rate_limit = (
                "429" in message
                or "resource_exhausted" in message
                or "quota" in message
                or "rate limit" in message
            )

            if not is_rate_limit or attempt == MAX_RETRIES - 1:
                raise

            wait_time = min(30 * (2 ** attempt), 120)

            print(
                f"Rate limit reached. Waiting {wait_time} seconds. "
                f"Retry {attempt + 1}/{MAX_RETRIES}"
            )

            time.sleep(wait_time)

    return vectorstore


def load_store():
    embeddings = create_embeddings()

    # Reuse an existing database if it already contains documents.
    if os.path.exists(DB_DIR):
        existing_store = Chroma(
            collection_name="transcripts",
            persist_directory=DB_DIR,
            embedding_function=embeddings,
        )

        if existing_store._collection.count() > 0:
            print("Existing vector database found. Reusing it.")
            return existing_store

    # Load and split transcript files.
    docs = load_transcripts()

    if not docs:
        raise ValueError(
            "No transcripts found. Put your .vtt files inside the data folder."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
    )

    chunks = splitter.split_documents(docs)

    print(f"Loaded {len(docs)} transcripts.")
    print(f"Created {len(chunks)} chunks.")

    # Start with a fresh collection for a new build.
    vectorstore = Chroma(
        collection_name="transcripts",
        persist_directory=DB_DIR,
        embedding_function=embeddings,
    )

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]

        print(
            f"Embedding chunks {start + 1} to "
            f"{start + len(batch)} of {len(chunks)}"
        )

        vectorstore = add_batch_with_retry(
            vectorstore,
            batch,
            embeddings,
        )

        print("Batch completed.")

        if start + BATCH_SIZE < len(chunks):
            time.sleep(DELAY_BETWEEN_BATCHES)

    print("Vector database created successfully.")
    return vectorstore


def build_retriever():
    vectorstore = load_store()

    return vectorstore.as_retriever(
        search_kwargs={"k": 5}
    )


if __name__ == "__main__":
    retriever = build_retriever()

    query = "What is regression testing?"

    results = retriever.invoke(query)

    print("\nRetrieved Results:\n")

    for result in results:
        print(f"Session: {result.metadata.get('session', 'Unknown')}")
        print(f"Source: {result.metadata.get('source', 'Unknown')}")
        print(f"Content: {result.page_content[:300]}")
        print("-" * 60)
