# step06_rag.py

"""
Step 6: Basic RAG using Ollama

Flow:

1. Load local text file
2. Split text into chunks
3. Create embeddings for each chunk using Ollama
4. Store chunks and embeddings in JSON
5. Embed user question
6. Retrieve most similar chunks
7. Send retrieved context + question to Ollama LLM
8. Generate answer

This is normal RAG.
GraphRAG will come in the next step.
"""


import json
import math
from pathlib import Path

from ollama import Client, ResponseError


# -----------------------------
# 1. Model configuration
# -----------------------------

OLLAMA_HOST = "http://localhost:11434"

EMBEDDING_MODEL = "all-minilm"
LLM_MODEL = "llama3.2:latest"

DATA_FILE = Path("data/rag_notes.txt")
VECTOR_STORE_FILE = Path("data/step06_vector_store.json")


# -----------------------------
# 2. Create Ollama client
# -----------------------------

client = Client(host=OLLAMA_HOST)


# -----------------------------
# 3. Load document
# -----------------------------

def load_document(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    return file_path.read_text(encoding="utf-8")


# -----------------------------
# 4. Split text into chunks
# -----------------------------

def chunk_text(text):
    """
    Simple chunking by paragraph.

    For learning, paragraph chunking is enough.
    Later, we can use token-based chunking.
    """

    raw_chunks = text.split("\n\n")

    chunks = []

    for chunk in raw_chunks:
        clean_chunk = chunk.strip()

        if clean_chunk:
            chunks.append(clean_chunk)

    return chunks


# -----------------------------
# 5. Create embedding
# -----------------------------

def create_embedding(text):
    """
    Sends text to Ollama embedding model.
    Returns one vector.
    """

    try:
        response = client.embed(
            model=EMBEDDING_MODEL,
            input=text
        )

        return response["embeddings"][0]

    except ResponseError as error:
        print("\nOLLAMA MODEL ERROR")
        print(error)
        print("\nCheck that the model is pulled:")
        print(f"ollama pull {EMBEDDING_MODEL}")
        raise

    except Exception as error:
        print("\nOLLAMA CONNECTION ERROR")
        print(error)
        print("\nCheck that Ollama is running.")
        raise


# -----------------------------
# 6. Build vector store
# -----------------------------

def build_vector_store(chunks):
    """
    Each vector store item contains:
    1. chunk_id
    2. text
    3. embedding
    """

    vector_store = []

    for index, chunk in enumerate(chunks):
        embedding = create_embedding(chunk)

        item = {
            "chunk_id": index,
            "text": chunk,
            "embedding": embedding
        }

        vector_store.append(item)

    VECTOR_STORE_FILE.parent.mkdir(exist_ok=True)

    with VECTOR_STORE_FILE.open("w", encoding="utf-8") as file:
        json.dump(vector_store, file, indent=2)

    return vector_store


# -----------------------------
# 7. Load vector store
# -----------------------------

def load_vector_store():
    if not VECTOR_STORE_FILE.exists():
        return None

    with VECTOR_STORE_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


# -----------------------------
# 8. Cosine similarity
# -----------------------------

def cosine_similarity(vector_a, vector_b):
    """
    Cosine similarity checks how close two vectors are.

    Higher score = more similar.
    """

    dot_product = 0.0
    norm_a = 0.0
    norm_b = 0.0

    for a, b in zip(vector_a, vector_b):
        dot_product += a * b
        norm_a += a * a
        norm_b += b * b

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (math.sqrt(norm_a) * math.sqrt(norm_b))


# -----------------------------
# 9. Retrieve relevant chunks
# -----------------------------

def retrieve_chunks(question, vector_store, top_k=3):
    question_embedding = create_embedding(question)

    scored_chunks = []

    for item in vector_store:
        score = cosine_similarity(
            question_embedding,
            item["embedding"]
        )

        scored_chunks.append({
            "chunk_id": item["chunk_id"],
            "text": item["text"],
            "score": score
        })

    scored_chunks.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return scored_chunks[:top_k]


# -----------------------------
# 10. Generate answer
# -----------------------------

def generate_answer(question, retrieved_chunks):
    context = "\n\n".join(
        [chunk["text"] for chunk in retrieved_chunks]
    )

    prompt = f"""
You are answering using only the given context.

Context:
{context}

Question:
{question}

Instructions:
- Answer clearly.
- Use only the context.
- If the answer is not present in the context, say: "The provided context does not contain this answer."
"""

    try:
        response = client.generate(
            model=LLM_MODEL,
            prompt=prompt,
            stream=False
        )

        return response["response"]

    except ResponseError as error:
        print("\nOLLAMA MODEL ERROR")
        print(error)
        print("\nCheck that the model is pulled:")
        print(f"ollama pull {LLM_MODEL}")
        raise

    except Exception as error:
        print("\nOLLAMA CONNECTION ERROR")
        print(error)
        print("\nCheck that Ollama is running.")
        raise


# -----------------------------
# 11. Main program
# -----------------------------

def main():
    print("\nSTEP 6: BASIC RAG\n")

    vector_store = load_vector_store()

    if vector_store is None:
        print("Vector store not found. Creating vector store...")

        document_text = load_document(DATA_FILE)
        chunks = chunk_text(document_text)

        print(f"Chunks created: {len(chunks)}")

        vector_store = build_vector_store(chunks)

        print(f"Vector store saved to: {VECTOR_STORE_FILE}")

    else:
        print(f"Loaded vector store from: {VECTOR_STORE_FILE}")
        print(f"Chunks loaded: {len(vector_store)}")

    question = input("\nAsk a question: ").strip()

    if not question:
        print("No question entered.")
        return

    retrieved_chunks = retrieve_chunks(
        question=question,
        vector_store=vector_store,
        top_k=3
    )

    print("\nRETRIEVED CHUNKS\n")

    for chunk in retrieved_chunks:
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Score: {chunk['score']:.4f}")
        print(chunk["text"])
        print("-" * 60)

    answer = generate_answer(
        question=question,
        retrieved_chunks=retrieved_chunks
    )

    print("\nANSWER\n")
    print(answer)


if __name__ == "__main__":
    main()
    
    