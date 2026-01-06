#!/usr/bin/env python3
"""
Create OpenSearch index for RAG documents
"""
import boto3
import json
from opensearchpy import OpenSearch, RequestsHttpConnection
from requests_aws4auth import AWS4Auth

# Configuration
COLLECTION_ENDPOINT = "https://8jiw8bmwu64fg871il53.us-east-1.aoss.amazonaws.com"
INDEX_NAME = "rag-documents"
REGION = "us-east-1"

# Remove https:// prefix
opensearch_endpoint = COLLECTION_ENDPOINT.replace('https://', '').replace('http://', '')

# OpenSearch authentication
service = 'aoss'
credentials = boto3.Session().get_credentials()
awsauth = AWS4Auth(
    credentials.access_key,
    credentials.secret_key,
    REGION,
    service,
    session_token=credentials.token
)

# OpenSearch client
client = OpenSearch(
    hosts=[{'host': opensearch_endpoint, 'port': 443}],
    http_auth=awsauth,
    use_ssl=True,
    verify_certs=True,
    connection_class=RequestsHttpConnection,
    timeout=30
)

# Index settings optimized for vector search
index_body = {
    "settings": {
        "index": {
            "number_of_shards": 1,
            "number_of_replicas": 0,
            "knn": True,
            "knn.algo_param.ef_search": 100
        }
    },
    "mappings": {
        "properties": {
            "embedding": {
                "type": "knn_vector",
                "dimension": 1536,
                "method": {
                    "name": "hnsw",
                    "space_type": "l2",
                    "engine": "nmslib",
                    "parameters": {
                        "ef_construction": 128,
                        "m": 24
                    }
                }
            },
            "text": {
                "type": "text"
            },
            "metadata": {
                "type": "object",
                "enabled": True
            }
        }
    }
}

def main():
    print(f"Connecting to OpenSearch: {opensearch_endpoint}")
    
    # Check if index exists
    if client.indices.exists(index=INDEX_NAME):
        print(f"⚠️  Index '{INDEX_NAME}' already exists")
        response = input("Do you want to delete and recreate it? (yes/no): ")
        if response.lower() == 'yes':
            client.indices.delete(index=INDEX_NAME)
            print(f"✅ Deleted existing index '{INDEX_NAME}'")
        else:
            print("Skipping index creation")
            return
    
    # Create index
    print(f"Creating index '{INDEX_NAME}'...")
    response = client.indices.create(
        index=INDEX_NAME,
        body=index_body
    )
    
    print(f"✅ Successfully created index '{INDEX_NAME}'")
    print(json.dumps(response, indent=2))

if __name__ == "__main__":
    main()
