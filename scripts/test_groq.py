
from src.knowly.llm.groq_provider import get_chat_model


def main():

    model = get_chat_model()

    response = model.invoke(
        "Explain what a RAG system is in two sentences."
    )

    print("\nGroq response:")
    print(response.content)


if __name__ == "__main__":
    main()
