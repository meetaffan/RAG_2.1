# flake8: noqa

from dotenv import load_dotenv
load_dotenv()

from langchain_qdrant import QdrantVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from google import genai
import os

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Vector Embeddings
embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=os.environ.get("GEMINI_API_KEY")
)

# Lazy initialization — vector_db connects on first query, not at import
vector_db = None


def get_vector_db():
    global vector_db
    if vector_db is None:
        qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
        vector_db = QdrantVectorStore.from_existing_collection(
            url=qdrant_url,
            collection_name="learning_vectors",
            embedding=embedding_model
        )
    return vector_db


def process_query(query: str):
    print("Searching Chunks", query)
    db = get_vector_db()
    search_results = db.similarity_search(
        query=query
    )

    context = "\n\n\n".join(
        [f"Page Content: {result.page_content}\nPage Number: {result.metadata.get('page_label', result.metadata.get('page', 'N/A'))}\nFile Location: {result.metadata.get('source', 'N/A')}" for result in search_results])

    SYSTEM_PROMPT = f"""
        You are a helpfull AI Assistant who asnweres user query based on the
        available context
        retrieved from a PDF file along with page_contents and page number.

        You should only ans the user based on the following context and navigate
        the user
        to open the right page number to know more.

        Context:
        {context}
    """

    prompt = f"{SYSTEM_PROMPT}\n\nUser: {query}"

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )

    print(f"🤖: {query}", response.text, "\n\n\n")
    return response.text
