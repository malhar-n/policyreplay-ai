from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from document_loader import load_documents


def chunk_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=80,
        separators=["\n\n", "\n", " ", ""],
        add_start_index=True
    )

    chunks = splitter.split_documents(documents)

    for index, chunk in enumerate(chunks):

        chunk.metadata["chunk_id"] = (
            f"chunk_{index + 1:04d}"
        )

    return chunks


if __name__ == "__main__":

    documents = load_documents()

    chunks = chunk_documents(documents)

    print("Original documents:", len(documents))

    print("Total chunks:", len(chunks))

    for chunk in chunks:

        print("\n" + "=" * 60)

        print("Chunk ID:", chunk.metadata["chunk_id"])

        print("Source:", chunk.metadata["source"])

        print("Start index:", chunk.metadata["start_index"])

        print("Characters:", len(chunk.page_content))

        print("\nContent:")

        print(chunk.page_content)