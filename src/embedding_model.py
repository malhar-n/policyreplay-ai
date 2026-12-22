from sentence_transformers import SentenceTransformer

from functools import lru_cache


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model():

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

    return model


def generate_embeddings(texts):

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return embeddings

if __name__ == "__main__":

    sentences = [

        "High-impact incidents must be resolved quickly.",

        "Severe operational incidents require rapid resolution.",

        "Employees must wear formal clothes."

    ]

    embeddings = generate_embeddings(sentences)

    print("\nEMBEDDING MODEL TEST")

    print("Number of sentences:", len(sentences))

    print("Embedding shape:", embeddings.shape)

    print("\nFirst 10 embedding values:")

    print(embeddings[0][:10])

    similarity_matrix = embeddings @ embeddings.T

    print("\nCOSINE SIMILARITY MATRIX")

    print(similarity_matrix.round(4))

    print("\nSentence A vs B:")

    print(similarity_matrix[0][1])

    print("\nSentence A vs C:")

    print(similarity_matrix[0][2])