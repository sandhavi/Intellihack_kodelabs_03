# This test will be used for setup.py
import os
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore

load_dotenv()

os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "vector_store.json")
DATA_PATH = os.getenv("DATA_PATH")

def main():
    generate_data_store()


def generate_data_store():
    documents = load_documents()
    chunks = split_text(documents)
    save_to_vector_store(chunks)


def load_documents():
    loader = DirectoryLoader(DATA_PATH, glob="*.md")
    documents = loader.load()
    return documents


def split_text(documents: list[Document]):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=100,
        length_function=len,
        add_start_index=True,
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Split {len(documents)} documents into {len(chunks)} chunks.")

    return chunks

def save_to_vector_store(chunks: list[Document]):
    # Create a new store from the documents and save it to disk,
    # replacing any previous one.
    db = InMemoryVectorStore.from_documents(chunks, OpenAIEmbeddings())
    db.dump(VECTOR_STORE_PATH)
    print(f"Saved {len(chunks)} chunks to {VECTOR_STORE_PATH}.")


if __name__ == "__main__":
    main()
