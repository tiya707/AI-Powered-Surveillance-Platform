from services.ingestion.services.minio_client import client

print(client.list_buckets())