from document_loader import load_documents

from text_chunker import chunk_documents

from embedding_model import generate_embeddings


def embed_documents(chunks):

    texts = [
        chunk.page_content
        for chunk in chunks
    ]

    embeddings = generate_embeddings(texts)

    return embeddings


if __name__ == "__main__":

    documents = load_documents()

    chunks = chunk_documents(documents)

    embeddings = embed_documents(chunks)

    print("\nDOCUMENT EMBEDDING PIPELINE")

    print("Total documents:", len(documents))

    print("Total chunks:", len(chunks))

    print("Embedding shape:", embeddings.shape)

    print("Embedding dimensions:", embeddings.shape[1])

    print("\nFIRST CHUNK")

    print(chunks[0].page_content)

    print("\nFIRST CHUNK METADATA")

    print(chunks[0].metadata)

    print("\nFIRST 10 EMBEDDING VALUES")

    print(embeddings[0][:10])