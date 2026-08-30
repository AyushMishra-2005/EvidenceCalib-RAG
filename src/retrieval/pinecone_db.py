import os

from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec

load_dotenv()

API_KEY = os.getenv("PINECONE_API_KEY")

INDEX_NAME = "evidencecalib-rag"

pc = Pinecone(api_key=API_KEY)

existing_indexes = [
    index["name"]
    for index in pc.list_indexes()
]

if INDEX_NAME not in existing_indexes:

    pc.create_index(
        name=INDEX_NAME,
        dimension=768,  
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )

index = pc.Index(INDEX_NAME)

print("Connected to Pinecone")