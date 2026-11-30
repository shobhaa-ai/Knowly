from src.knowly.vectorstore.search import semantic_search

query = "Give the details of the Fieldnote project"

results = semantic_search(query, top_k=10)

for i, result in enumerate(results, start=1):
    print(f"\nRESULT {i}")
    print("Distance:", result["distance"])
    print("Metadata:", result["metadata"])
    print("Content:", result["content"])