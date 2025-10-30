import json
from pprint import pprint
from typing import Any

import torch
from elastic_transport import ObjectApiResponse
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

# Support both running as a script and being imported as a module
try:
    from config import INDEX_NAME_EMBEDDING
except ImportError:
    from .config import INDEX_NAME_EMBEDDING  # type: ignore

try:
    from util import get_es_client
except ImportError:
    from .util import get_es_client  # type: ignore


def index_data(documents: list[dict[str, Any]], model: SentenceTransformer) -> None:
    es = get_es_client(max_retries=1, sleep_time=0)
    _ = _create_index(es=es)
    _ = _insert_documents(es=es, documents=documents, model=model)

    pprint(
        f'Indexed {len(documents)} documents into Elasticsearch index "{INDEX_NAME_EMBEDDING}"'
    )


def _create_index(es: Elasticsearch) -> ObjectApiResponse[Any]:
    _ = es.indices.delete(index=INDEX_NAME_EMBEDDING, ignore_unavailable=True)
    return es.indices.create(
        index=INDEX_NAME_EMBEDDING,
        mappings={
            "properties": {
                "embedding": {
                    "type": "dense_vector",
                }
            }
        },
    )


def _insert_documents(
    es: Elasticsearch, documents: list[dict[str, Any]], model: SentenceTransformer
) -> ObjectApiResponse[Any]:
    operations: list[dict[str, Any]] = []
    for document in tqdm(documents, total=len(documents), desc="Indexing documents"):
        operations.append({"index": {"_index": INDEX_NAME_EMBEDDING}})
        text = str(document.get("explanation", ""))
        # Ensure we get a plain Python list of floats for Elasticsearch
        embedding = model.encode(text, convert_to_numpy=True)
        try:
            embedding_list = embedding.tolist()
        except AttributeError:
            # If encode already returned a list
            embedding_list = list(embedding)
        operations.append({**document, "embedding": embedding_list})
    # Use the `body` parameter for the low-level client bulk API
    return es.bulk(body=operations)


if __name__ == "__main__":
    with open("data/apod.json") as f:
        documents = json.load(f)

    device = torch.device("cpu")
    model = SentenceTransformer("all-MiniLM-L6-v2").to(device)
    index_data(documents=documents, model=model)
