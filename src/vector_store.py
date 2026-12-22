from pathlib import Path

import chromadb

from document_loader import load_documents

from text_chunker import chunk_documents

from embedding_pipeline import embed_documents


BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "vector_store"

COLLECTION_NAME = "operational_knowledge"

def get_client():

    client = chromadb.PersistentClient(
        path=str(DB_PATH)
    )

    return client


def get_collection():

    client = get_client()

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=None,
        configuration={
            "hnsw": {
                "space": "cosine"
            }
        }
    )

    return collection

def store_documents(chunks, embeddings):

    if len(chunks) != len(embeddings):

        raise ValueError(
            "Chunk and embedding counts do not match."
        )

    collection = get_collection()

    ids = [
        chunk.metadata["chunk_id"]
        for chunk in chunks
    ]

    documents = [
        chunk.page_content
        for chunk in chunks
    ]

    metadatas = [
        chunk.metadata
        for chunk in chunks
    ]

    collection.upsert(

        ids=ids,

        documents=documents,

        embeddings=embeddings.tolist(),

        metadatas=metadatas
    )

    return collection

if __name__ == "__main__":

    print("\nBUILDING VECTOR DATABASE")

    documents = load_documents()

    chunks = chunk_documents(documents)

    if not chunks:

        raise ValueError("No document chunks found.")

    embeddings = embed_documents(chunks)

    collection = store_documents(
        chunks,
        embeddings
    )

    print("\nINDEXING COMPLETED")

    print("Documents:", len(documents))

    print("Chunks:", len(chunks))

    print("Embedding shape:", embeddings.shape)

    print("Stored records:", collection.count())

    print("Database location:", DB_PATH)

    print("\nSAMPLE STORED RECORD")

    result = collection.peek(limit=1)

    print("ID:", result["ids"][0])

    print("Metadata:", result["metadatas"][0])

    print("Document:", result["documents"][0])