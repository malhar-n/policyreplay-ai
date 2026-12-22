from retriever import retrieve_documents


def build_context(query, top_k=3):

    retrieved_documents = retrieve_documents(
        query,
        top_k=top_k
    )

    context_sections = []

    for document in retrieved_documents:

        source = document["metadata"]["source"]

        chunk_id = document["chunk_id"]

        content = document["content"]

        section = (
            f"Source: {source}\n"
            f"Chunk ID: {chunk_id}\n"
            f"Content:\n{content}"
        )

        context_sections.append(section)

    context = "\n\n---\n\n".join(
        context_sections
    )

    return context, retrieved_documents

if __name__ == "__main__":

    policy = input("\nEnter a policy:\n")

    context, evidence = build_context(policy)

    print("\nRETRIEVED CONTEXT")

    print("=" * 60)

    print(context)

    print("\nRETRIEVAL SOURCES")

    for document in evidence:

        print(
            document["metadata"]["source"],
            document["chunk_id"],
            round(document["similarity"], 4)
        )