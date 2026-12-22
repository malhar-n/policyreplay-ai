from embedding_model import generate_embeddings

from vector_store import get_collection


def retrieve_documents(query, top_k=3):

    if not query.strip():

        raise ValueError("Query cannot be empty.")

    if top_k < 1:

        raise ValueError("top_k must be positive.")

    collection = get_collection()

    total_records = collection.count()

    if total_records == 0:

        raise ValueError(
            "Vector database is empty. "
            "Run vector_store.py first."
        )

    query_embedding = generate_embeddings(
        [query]
    )

    results = collection.query(

        query_embeddings=query_embedding.tolist(),

        n_results=min(top_k, total_records),

        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved = []

    for index in range(len(results["ids"][0])):

        distance = results["distances"][0][index]

        record = {

            "chunk_id": results["ids"][0][index],

            "content": results["documents"][0][index],

            "metadata": results["metadatas"][0][index],

            "distance": float(distance),

            "similarity": float(1 - distance)
        }

        retrieved.append(record)

    return retrieved

if __name__ == "__main__":

    print("\nPOLICYREPLAY AI - SEMANTIC SEARCH")

    query = input("\nEnter your query:\n")

    results = retrieve_documents(query)

    for index, result in enumerate(results, start=1):

        print("\n" + "=" * 60)

        print("Rank:", index)

        print("Chunk ID:", result["chunk_id"])

        print("Source:", result["metadata"]["source"])

        print(
            "Similarity:",
            round(result["similarity"], 4)
        )

        print(
            "Distance:",
            round(result["distance"], 4)
        )

        print("\nRetrieved content:")

        print(result["content"])