import math
import os
from dotenv import load_dotenv
import argparse
from dataclasses import dataclass
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "vector_store.json")

class TextColor:
    YELLOW = '\033[93m'
    GREEN = '\033[92m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

PROMPT_TEMPLATE = """
Answer the question based only on the following context:

{context}

---

Answer the question based on the above context: {question}
"""


def main():
    # Create CLI.
    parser = argparse.ArgumentParser()
    parser.add_argument("query_text", type=str, help="The query text.")
    args = parser.parse_args()
    query_text = args.query_text

    # Prepare the DB.
    embedding_function = OpenAIEmbeddings()
    db = InMemoryVectorStore.load(VECTOR_STORE_PATH, embedding_function)

    # Search the DB.
    results = db.similarity_search_with_score(query_text, k=3)
    # Convert cosine similarity to the relevance score ChromaDB used
    # (1 - squared L2 distance / sqrt(2)), so the 0.7 threshold is unchanged.
    results = [(doc, 1 - math.sqrt(2) * (1 - score)) for doc, score in results]
    if len(results) == 0 or results[0][1] < 0.7:
        print(f"Unable to find matching results.")
        return

    context_text = "\n\n---\n\n".join([doc.page_content for doc, _score in results])
    prompt_template = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    prompt = prompt_template.format(context=context_text, question=query_text)

    model = ChatOpenAI()
    response_text = model.invoke(prompt).content

    sources = [doc.metadata.get("source", None) for doc, _score in results]
    formatted_response = f"{TextColor.YELLOW}{TextColor.BOLD}Response{TextColor.ENDC}:" \
                      f"{TextColor.GREEN}{response_text}{TextColor.ENDC}"
    print(formatted_response)


if __name__ == "__main__":
    main()
