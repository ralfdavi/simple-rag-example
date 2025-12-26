"""
Document Ingestion Lambda Function
Ingests documents into OpenSearch Vector Store with Bedrock embeddings
"""

import json
import os
import boto3
from opensearchpy import OpenSearch, RequestsHttpConnection
from requests_aws4auth import AWS4Auth

# Initialize clients
bedrock_runtime = boto3.client('bedrock-runtime', region_name=os.environ.get('AWS_DEFAULT_REGION', 'us-east-1'))
opensearch_endpoint = os.environ['OPENSEARCH_ENDPOINT']
# Remove https:// prefix if present (OpenSearch client adds it automatically)
opensearch_endpoint = opensearch_endpoint.replace('https://', '').replace('http://', '')
index_name = os.environ.get('INDEX_NAME', 'rag-documents')

# OpenSearch authentication
service = 'aoss'  # OpenSearch Serverless
credentials = boto3.Session().get_credentials()
awsauth = AWS4Auth(
    credentials.access_key,
    credentials.secret_key,
    os.environ.get('AWS_DEFAULT_REGION', 'us-east-1'),
    service,
    session_token=credentials.token
)

# OpenSearch client
opensearch_client = OpenSearch(
    hosts=[{'host': opensearch_endpoint, 'port': 443}],
    http_auth=awsauth,
    use_ssl=True,
    verify_certs=True,
    connection_class=RequestsHttpConnection,
    timeout=30
)


def get_embedding(text):
    """Generate embeddings using Bedrock Titan Embeddings"""
    body = json.dumps({
        "inputText": text
    })
    
    response = bedrock_runtime.invoke_model(
        modelId='amazon.titan-embed-text-v1',
        body=body,
        contentType='application/json',
        accept='application/json'
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['embedding']


def create_index_if_not_exists():
    """Create OpenSearch index with vector field if it doesn't exist"""
    if not opensearch_client.indices.exists(index=index_name):
        index_body = {
            "settings": {
                "index": {
                    "knn": True,
                    "knn.algo_param.ef_search": 512
                }
            },
            "mappings": {
                "properties": {
                    "embedding": {
                        "type": "knn_vector",
                        "dimension": 1536,  # Titan embeddings dimension
                        "method": {
                            "name": "hnsw",
                            "engine": "faiss",
                            "parameters": {
                                "ef_construction": 512,
                                "m": 16
                            }
                        }
                    },
                    "text": {"type": "text"},
                    "metadata": {"type": "object"},
                    "timestamp": {"type": "date"}
                }
            }
        }
        opensearch_client.indices.create(index=index_name, body=index_body)
        print(f"Created index: {index_name}")


def lambda_handler(event, context):
    """
    Ingest document into OpenSearch Vector Store
    
    Expected event format:
    {
        "document": "text content to ingest",
        "metadata": {
            "source": "filename or URL",
            "topic": "category",
            ...
        },
        "doc_id": "optional-unique-id"
    }
    """
    try:
        # Parse input
        if isinstance(event, str):
            event = json.loads(event)
        
        document_text = event.get('document', '')
        metadata = event.get('metadata', {})
        doc_id = event.get('doc_id', None)
        
        if not document_text:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'document field is required'})
            }
        
        # Ensure index exists
        create_index_if_not_exists()
        
        # Generate embedding
        print(f"Generating embedding for document: {document_text[:100]}...")
        embedding = get_embedding(document_text)
        
        # Prepare document
        doc_body = {
            'text': document_text,
            'embedding': embedding,
            'metadata': metadata,
            'timestamp': context.get_remaining_time_in_millis() if context else None
        }
        
        # Index document
        if doc_id:
            response = opensearch_client.index(
                index=index_name,
                id=doc_id,
                body=doc_body
            )
        else:
            response = opensearch_client.index(
                index=index_name,
                body=doc_body
            )
        
        print(f"Document indexed: {response['_id']}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Document ingested successfully',
                'document_id': response['_id'],
                'index': index_name
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
