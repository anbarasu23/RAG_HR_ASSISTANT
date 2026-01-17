#get list of chunks and return embeddings
from typing import List
from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv()
openai = OpenAI(api_key=os.getenv("OPENAI_KEY"))

def get_embeddings(chunks: List[str], model="text-embedding-3-small", batch_size=100):
    embeddings = []
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i+batch_size]
        response = openai.embeddings.create(
            input=batch,
            model=model
        )
        # Response is sorted by input order
        for data in response.data:
            embeddings.append(data.embedding)
    return embeddings


def get_embedding(text: str, model="text-embedding-3-small"):
    response = openai.embeddings.create(
        input=[text],
        model=model
    )
    return response.data[0].embedding