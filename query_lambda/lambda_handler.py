"""
RAG Query Lambda Function
Retrieves relevant documents from OpenSearch and generates answers using Bedrock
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
service = 'aoss'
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


def search_similar_documents(query_embedding, k=3):
    """Search for similar documents using k-NN"""
    search_query = {
        "size": k,
        "_source": ["text", "metadata"],
        "query": {
            "knn": {
                "embedding": {
                    "vector": query_embedding,
                    "k": k
                }
            }
        }
    }
    
    response = opensearch_client.search(
        index=index_name,
        body=search_query
    )
    
    return response['hits']['hits']


def generate_answer_with_bedrock(question, context_documents):
    """Generate answer using Bedrock Claude with retrieved context"""
    
    # Prepare context from retrieved documents
    context = "\n\n".join([
        f"Document {i+1}:\n{doc['_source']['text']}"
        for i, doc in enumerate(context_documents)
    ])
    
    # Create prompt for Claude
    prompt = f"""You are a helpful AI assistant. Answer the question based on the provided context.

Context:
{context}

Question: {question}

Instructions:
- Answer the question using only information from the context above
- If the context doesn't contain relevant information, say "I don't have enough information to answer this question"
- Be concise and accurate
- Cite which document(s) you're referencing if applicable

Answer:"""
    
    # Call Bedrock Claude
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1000,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.7
    })
    
    response = bedrock_runtime.invoke_model(
        modelId='anthropic.claude-3-sonnet-20240229-v1:0',
        body=body,
        contentType='application/json',
        accept='application/json'
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['content'][0]['text']


def lambda_handler(event, context):
    """
    Query RAG system with a question
    
    Expected event format:
    {
        "question": "What is Amazon Bedrock?",
        "top_k": 3  # optional, number of documents to retrieve
    }
    """
    try:
        # Parse input
        if isinstance(event, str):
            event = json.loads(event)
        
        question = event.get('question', '')
        top_k = event.get('top_k', 3)
        
        if not question:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'question field is required'})
            }
        
        print(f"Processing question: {question}")
        
        # Generate embedding for the question
        question_embedding = get_embedding(question)
        
        # Search for similar documents
        similar_docs = search_similar_documents(question_embedding, k=top_k)
        
        if not similar_docs:
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'answer': 'No relevant documents found in the knowledge base.',
                    'question': question,
                    'sources': []
                })
            }
        
        print(f"Found {len(similar_docs)} relevant documents")
        
        # Generate answer using Bedrock
        answer = generate_answer_with_bedrock(question, similar_docs)
        
        # Prepare sources
        sources = [
            {
                'document_id': doc.get('_id', f"doc_{i}"),
                'text': doc['_source']['text'][:200] + '...',
                'metadata': doc['_source'].get('metadata', {}),
                'score': doc['_score']
            }
            for i, doc in enumerate(similar_docs)
        ]
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'answer': answer,
                'question': question,
                'sources': sources,
                'num_sources': len(similar_docs)
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
