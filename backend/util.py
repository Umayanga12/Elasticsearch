import time
from elasticsearch import Elasticsearch


def get_es_client(max_retries: int = 3, sleep_time: int = 5) -> Elasticsearch:
    for i in range(max_retries):
        try:
            es = Elasticsearch("http://localhost:9200")
            info = es.info()
            print("Connected to Elasticsearch Successfully")
            print(info)
            return es
        except Exception as e:
            print(f"Error connecting to Elasticsearch: {e}")
            time.sleep(sleep_time)
    raise Exception("Failed to connect to Elasticsearch after multiple attempts")
