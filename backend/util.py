import time
import os
from pprint import pprint

from elasticsearch import Elasticsearch, re


def get_es_client(max_retires: int = 1, sleep_time: int = 5) -> Elasticsearch:
    i = 0
    while i < max_retires:
        try:
            es = Elasticsearch(os.getenv("ES_CLIENT_URL"))
            pprint(es.info())
            pprint("Conneted to Elasticsearch Successfully")
            return es
        except Exception as e:
            print(f"Error connecting to Elasticsearch: {e}")
            time.sleep(sleep_time)
            i += 1
    raise Exception("Failed to connect to Elasticsearch after multiple attempts")
