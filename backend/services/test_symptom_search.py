
from backend.services.query_embedding import generate_query_embedding
from backend.services.medical_retrieval import search_medical_knowledge


def test_symptom_search():

    # Take symptom input from the user
    symptom = input("\nEnter your symptoms: ")

    if not symptom.strip():
        print("Please enter a symptom.")
        return

    print("\nGenerating symptom embedding using Gemini...")

    # Convert symptom text into a 3072-dimensional embedding
    query_embedding = generate_query_embedding(symptom)

    print("Embedding generated successfully!")
    print("Dimensions:", len(query_embedding))

    print("\nSearching medical knowledge in PostgreSQL...")

    # Retrieve the five most similar medical chunks
    results = search_medical_knowledge(query_embedding, top_k=5)

    if not results:
        print("No relevant medical information found.")
        return

    print("\nMedical Retrieval Results")
    print("=" * 60)

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Topic:", result["topic"])
        print("Chunk ID:", result["chunk_id"])
        print("Similarity:", round(result["similarity"], 4))
        print("Medical Guidance:")
        print(result["content"])
        print("-" * 60)


if __name__ == "__main__":
    test_symptom_search()
