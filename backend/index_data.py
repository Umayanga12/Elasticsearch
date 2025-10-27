import pprint
import json
from typing import Any
from tqdm import tqdm
from typing import Any
from elasticsearch import Elasticsearch
from util import get_es_client
from config import INDEX_NAME


def index_Data(documents: list[dict[str, Any]]):
    es = get_es_client(max_retries=5, sleep_time=5)
    _ = _create_index(es=es, index_name=INDEX_NAME)
    _ = _insert_document(es=es, documents=documents)
    print(f'Indexed {len(documents)} into elastic search index "{INDEX_NAME}"')


def _create_index(es: Elasticsearch, index_name: str) -> dict[str, Any]:
    # create the index if it does not exist; ignore 400 (index already exists)
    return es.indices.create(index=index_name, ignore=400)


def _insert_document(
    es: Elasticsearch, documents: list[dict[str, Any]]
) -> dict[str, Any]:
    operations: list[dict[str, Any]] = []
    for document in tqdm(documents, total=len(documents), desc="Indexing documents"):
        operations.append(
            {
                "index": {
                    "_index": INDEX_NAME,
                },
            }
        )
        operations.append(document)

    return es.bulk(body=operations)


# if __name__ == "__main__":
#     with open("../data/apod.json", "r") as f:
#         documents = json.load(f)
#     index_Data(documents)
