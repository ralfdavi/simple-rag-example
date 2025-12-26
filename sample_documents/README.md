# Simple RAG Example - Sample Documents

This directory contains sample documents for testing the RAG system.

## Documents Included

1. **Amazon Bedrock** - Overview of AWS's managed foundation model service
2. **AWS Lambda** - Serverless compute service documentation
3. **Amazon OpenSearch** - Managed search and analytics service
4. **RAG Concepts** - Explanation of Retrieval Augmented Generation
5. **Amazon SageMaker** - Machine learning platform overview
6. **Vector Embeddings** - Understanding vector representations

## How to Use

### Option 1: Use the upload script
```bash
python scripts/upload_documents.py
```

### Option 2: Upload individual documents
```python
import json
import boto3

lambda_client = boto3.client('lambda')

document = {
    "document": "Your document text here...",
    "metadata": {
        "source": "filename.txt",
        "topic": "Your Topic",
        "category": "Category"
    }
}

response = lambda_client.invoke(
    FunctionName='SimpleRAG-IngestFunction',
    InvocationType='RequestResponse',
    Payload=json.dumps(document)
)
```

## Adding Your Own Documents

Create a text file with your content and upload it using the same format:
- `document`: The full text content
- `metadata`: Any relevant metadata (source, topic, category, etc.)

## Document Chunking (Future Enhancement)

For production use, consider:
- Splitting large documents into smaller chunks (e.g., 500-1000 tokens)
- Maintaining chunk overlap for context preservation
- Adding chunk metadata (position, parent document, etc.)
