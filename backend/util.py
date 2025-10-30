import time
from elasticsearch import Elasticsearch
from elastic_transport import ObjectApiResponse
from typing import Dict, Any
from fastapi.responses import HTMLResponse


def get_es_client(max_retries: int = 1, sleep_time: int = 0) -> Elasticsearch:
    for i in range(max_retries):
        try:
            es = Elasticsearch("http://localhost:9200")
            # Sinfo = es.info()
            print("Connected to Elasticsearch Successfully")
            # print(info)
            return es
        except Exception as e:
            print(f"Error connecting to Elasticsearch: {e}")
            time.sleep(sleep_time)
    raise Exception("Failed to connect to Elasticsearch after multiple attempts")


def extract_docs_per_year(response: Dict[str, Any]) -> Dict[str, int]:
    """
    Extract a mapping of year (as string) -> doc_count from the aggregation response.
    Handles missing or unexpected structures gracefully.
    """
    aggregation = response.get("aggregations") or {}
    docs_per_year = aggregation.get("docs_per_year") or {}
    buckets = docs_per_year.get("buckets") or []

    result: Dict[str, int] = {}
    for bucket in buckets:
        # bucket may contain key_as_string or key; prefer key_as_string for formatted year
        key = bucket.get("key_as_string") or str(bucket.get("key"))
        try:
            count = int(bucket.get("doc_count", 0))
        except (TypeError, ValueError):
            count = 0
        if key is None:
            continue
        result[key] = count

    return result


def get_total_hits(response: ObjectApiResponse) -> int:
    return response["hits"]["total"]["value"]


def calculate_max_pages(total_hits: int, limit: int) -> int:
    return (total_hits + limit - 1) // limit


def handle_error(e: Exception) -> HTMLResponse:
    error_message = f"An error occurred: {str(e)}"
    return HTMLResponse(content=error_message, status_code=500)
