# Architecture Overview

## Components

### 1. **Amazon Bedrock**
- **Titan Embeddings**: Converts text to 1536-dimensional vectors
- **Claude 3 Sonnet**: Generates natural language responses
- Both accessed via AWS SDK (boto3)

### 2. **AWS Lambda Functions**

#### Ingest Lambda (`ingest_lambda/`)
```
Input → Generate Embedding → Store in OpenSearch
```

**Flow:**
1. Receives document text + metadata
2. Calls Bedrock Titan to create vector embedding
3. Stores vector + text + metadata in OpenSearch
4. Returns document ID

**Environment Variables:**
- `OPENSEARCH_ENDPOINT`: Collection endpoint
- `INDEX_NAME`: Target index name
- `AWS_REGION`: AWS region

#### Query Lambda (`query_lambda/`)
```
Question → Retrieve Context → Generate Answer
```

**Flow:**
1. Receives user question
2. Generates question embedding via Bedrock
3. Performs k-NN search in OpenSearch
4. Sends retrieved context + question to Claude
5. Returns AI-generated answer with sources

### 3. **Amazon OpenSearch Serverless**

**Collection Type:** VECTORSEARCH

**Index Configuration:**
```json
{
  "mappings": {
    "properties": {
      "embedding": {
        "type": "knn_vector",
        "dimension": 1536,
        "method": {
          "name": "hnsw",
          "engine": "faiss"
        }
      },
      "text": {"type": "text"},
      "metadata": {"type": "object"}
    }
  }
}
```

**Search Method:** HNSW (Hierarchical Navigable Small World)
- Fast approximate nearest neighbor search
- Optimized for high-dimensional vectors

## Data Flow

### Ingestion Pipeline
```
Document Text
    ↓
[Bedrock Titan Embeddings]
    ↓
1536-dim Vector + Text
    ↓
[OpenSearch k-NN Index]
```

### Query Pipeline
```
User Question
    ↓
[Bedrock Titan Embeddings]
    ↓
Question Vector
    ↓
[OpenSearch k-NN Search] → Retrieved Documents
    ↓
Context + Question
    ↓
[Bedrock Claude 3 Sonnet]
    ↓
Generated Answer
```

## Security

### IAM Roles
- Separate roles for Ingest and Query Lambdas
- Principle of least privilege
- Managed policies for Lambda execution

### OpenSearch Serverless Policies
1. **Network Policy**: Controls network access
2. **Encryption Policy**: AWS-owned keys
3. **Data Access Policy**: Grants Lambda functions access

### Bedrock Access
- Model invocation via IAM permissions
- No API keys required
- Regional service

## Scalability Considerations

### Current Design (Learning/Development)
- Single OpenSearch collection
- No chunking (whole documents)
- Simple k-NN search

### Production Enhancements
- **Document Chunking**: Split large docs into 500-1000 token chunks
- **Hybrid Search**: Combine k-NN with keyword search
- **Caching**: Cache embeddings and common queries
- **Batch Processing**: Bulk ingest for large document sets
- **Multi-Index**: Separate indices per tenant/domain
- **API Gateway**: Add REST API layer
- **Authentication**: Cognito integration
- **Monitoring**: CloudWatch dashboards and alarms

## Cost Breakdown

### OpenSearch Serverless
- Minimum: 2 OCUs (OpenSearch Compute Units)
- ~$0.24/hour per OCU
- **Total: ~$345/month minimum**

💡 For learning, use OpenSearch Serverless. For production cost optimization, consider:
- OpenSearch Service (provisioned) for predictable workloads
- DynamoDB + Lambda for smaller datasets
- Aurora PostgreSQL with pgvector

### Lambda
- Free tier: 1M requests/month, 400,000 GB-seconds
- Beyond free tier: $0.20 per 1M requests
- Typical cost: < $1/month for development

### Bedrock
- Titan Embeddings: $0.0001 per 1K input tokens
- Claude 3 Sonnet: $0.003 per 1K input, $0.015 per 1K output
- Typical cost: < $1/month for development

## Extension Ideas

1. **Add SageMaker Endpoint**
   - Deploy custom embedding model
   - Replace Bedrock Titan with SageMaker inference
   - Useful for domain-specific embeddings

2. **Multi-Modal RAG**
   - Add image/document processing
   - Use Textract for PDF extraction
   - Store image embeddings

3. **Conversation Memory**
   - Add DynamoDB for chat history
   - Include conversation context in prompts
   - Session management

4. **Advanced Retrieval**
   - Implement reranking with Bedrock Cohere
   - Add metadata filtering
   - Hybrid search (semantic + keyword)

5. **Web UI**
   - React/Vue frontend
   - API Gateway + Lambda authorizer
   - Cognito authentication
