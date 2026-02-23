"""
Index a PDF into Qdrant vector store using Gemini embeddings.
Run this ONCE before starting the server.

Usage: python3 index_pdf.py <path_to_pdf>
"""
from dotenv import load_dotenv
load_dotenv()

import sys
import os
import time
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_qdrant import QdrantVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings

pdf_path = sys.argv[1] if len(sys.argv) > 1 else "nodejs.pdf"

print(f"Loading PDF: {pdf_path}")
loader = PyPDFLoader(pdf_path)
docs = loader.load()
print(f"Loaded {len(docs)} pages")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
split_docs = text_splitter.split_documents(documents=docs)
print(f"Split into {len(split_docs)} chunks")

embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=os.environ.get("GEMINI_API_KEY")
)

qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")

# Index in batches of 50 to stay within Gemini free tier rate limit (100 req/min)
BATCH_SIZE = 50
total = len(split_docs)

print(f"Indexing {total} chunks into Qdrant at {qdrant_url} (batch size: {BATCH_SIZE})...")

for i in range(0, total, BATCH_SIZE):
    batch = split_docs[i:i + BATCH_SIZE]
    batch_num = i // BATCH_SIZE + 1
    total_batches = (total + BATCH_SIZE - 1) // BATCH_SIZE

    if i == 0:
        # First batch: create collection
        vector_store = QdrantVectorStore.from_documents(
            documents=batch,
            url=qdrant_url,
            collection_name="learning_vectors",
            embedding=embedding_model
        )
    else:
        # Subsequent batches: add to existing
        vector_store.add_documents(batch)

    print(f"  Batch {batch_num}/{total_batches} done ({min(i + BATCH_SIZE, total)}/{total} chunks)")

    if i + BATCH_SIZE < total:
        print("  Waiting 60s for rate limit reset...")
        time.sleep(60)

print(f"✓ Done! {total} chunks indexed into 'learning_vectors' collection")
