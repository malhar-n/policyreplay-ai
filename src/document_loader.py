from pathlib import Path
from langchain_core.documents import Document

BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_PATH = BASE_DIR / "knowledge_base"

def load_documents():

    documents = []

    for file_path in sorted(
        KNOWLEDGE_PATH.glob("*.txt")
    ):

        content = file_path.read_text(
            encoding="utf-8"
        )

        if not content.strip():
            continue

        document = Document(

            page_content=content,

            metadata={
                "source": file_path.name,
                "document_type": "synthetic_reference"
            }
        )

        documents.append(document)

    return documents

if __name__ == "__main__":

    documents = load_documents()

    print(f"Total documents: {len(documents)}")

    for document in documents:

        print("\n" + "=" * 50)

        print("Source:", document.metadata["source"])

        print("Characters:", len(document.page_content))

        print("\nPreview:")

        print(document.page_content[:200])