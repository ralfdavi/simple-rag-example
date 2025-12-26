# Simple RAG Example with AWS

A beginner-friendly example of Retrieval Augmented Generation (RAG) using AWS services.

## Architecture

- **Amazon Bedrock**: LLM for generating responses (Claude 3 Sonnet)
- **AWS Lambda**: Serverless functions for ingestion and query
- **Amazon OpenSearch Serverless**: Vector database for document storage
- **SageMaker Endpoint** (Optional): For custom embeddings, or use Bedrock Embeddings

## Components

### 1. Document Ingestion (`ingest_lambda/`)
- Ingests documents into OpenSearch Vector Store
- Generates embeddings using Bedrock Titan Embeddings
- Stores vectors with metadata

### 2. RAG Query (`query_lambda/`)
- Receives user questions
- Searches OpenSearch for relevant context
- Sends context + question to Bedrock
- Returns AI-generated response

## Prerequisites

- AWS Account with access to:
  - Amazon Bedrock (Claude and Titan models enabled)
  - Amazon OpenSearch Serverless
  - AWS Lambda
- AWS CLI configured
- SAM CLI installed

## Setup

### 1. Enable Bedrock Models

Go to AWS Bedrock console and enable:
- Titan Embeddings G1 - Text
- Claude 3 Sonnet

### 2. Deploy Infrastructure

```bash
sam build
sam deploy --guided
```

### 3. Ingest Sample Documents

```bash
# Upload sample documents
python scripts/upload_documents.py
```

### 4. Query the RAG System

```bash
# Test query
python scripts/test_query.py "What is RAG?"
```

## Usage

### Ingest Documents

```python
import boto3
import json

lambda_client = boto3.client('lambda')
response = lambda_client.invoke(
    FunctionName='SimpleRAG-IngestFunction',
    InvocationType='RequestResponse',
    Payload=json.dumps({
        'document': 'Your document text here',
        'metadata': {'source': 'manual', 'topic': 'AWS'}
    })
)
```

### Query

```python
response = lambda_client.invoke(
    FunctionName='SimpleRAG-QueryFunction',
    InvocationType='RequestResponse',
    Payload=json.dumps({
        'question': 'What is Amazon Bedrock?'
    })
)
```

## How It Works

1. **Ingestion Flow**:
   - Document text is sent to Ingest Lambda
   - Lambda calls Bedrock Titan to generate embeddings
   - Embeddings + text stored in OpenSearch Vector Store

2. **Query Flow**:
   - User question is sent to Query Lambda
   - Lambda generates question embedding via Bedrock
   - Searches OpenSearch for similar documents (k-NN)
   - Retrieved context + question sent to Claude
   - Claude generates answer based on context

## Cost Optimization

This example uses:
- Lambda (pay per request)
- OpenSearch Serverless (pay per OCU)
- Bedrock (pay per token)

Expected cost for learning: < $5/month with light usage

## Next Steps

- Add authentication with Cognito
- Build a simple Web UI
- Add more document types (PDF, Word)
- Implement chunking for large documents
- Add conversation history
