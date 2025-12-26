# Quick Start Guide

## Prerequisites Checklist

- [ ] AWS Account with appropriate permissions
- [ ] AWS CLI installed and configured (`aws configure`)
- [ ] SAM CLI installed
- [ ] Python 3.11+ installed
- [ ] Bedrock models enabled (Titan Embeddings & Claude 3 Sonnet)

## Enable Bedrock Models

1. Go to AWS Console → Amazon Bedrock → Model access
2. Request access to:
   - **Titan Embeddings G1 - Text** (amazon.titan-embed-text-v1)
   - **Claude 3 Sonnet** (anthropic.claude-3-sonnet-20240229-v1:0)
3. Wait for approval (usually instant for Titan, may take a few minutes for Claude)

## Deployment Steps

### 1. Deploy Infrastructure

```bash
# Make deploy script executable
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

During `sam deploy --guided`, use these settings:
- Stack Name: `simple-rag-stack`
- AWS Region: `us-east-1` (or your preferred region)
- Confirm changes before deploy: `Y`
- Allow SAM CLI IAM role creation: `Y`
- Disable rollback: `N`
- Save arguments to configuration file: `Y`

### 2. Wait for Deployment

⏱️ Deployment takes ~5-10 minutes (OpenSearch Serverless provisioning is the slowest part)

### 3. Upload Sample Documents

```bash
python scripts/upload_documents.py
```

Expected output:
```
Uploading 6 documents to RAG system...
[1/6] Uploading: Amazon Bedrock...
  ✓ Success! Document ID: abc123
...
Completed: 6/6 documents uploaded successfully
```

### 4. Test Queries

```bash
# Run test with default questions
python scripts/test_query.py

# Or ask your own question
python scripts/test_query.py "What is Amazon Bedrock?"
```

## Example Output

```
Question: What is RAG and why is it useful?

📝 Answer:
Based on the provided context, RAG (Retrieval Augmented Generation) is a 
technique that combines large language models with external knowledge retrieval. 
Instead of relying only on the model's training data, RAG systems retrieve 
relevant information from a knowledge base and use it to generate responses. 
This approach reduces hallucinations, keeps information current, and provides 
access to domain-specific knowledge without expensive retraining.

📚 Sources (3 documents):
  1. Retrieval Augmented Generation (RAG) is a technique...
     Metadata: {'source': 'AI Documentation', 'topic': 'RAG'}
     Score: 0.8924
```

## Troubleshooting

### OpenSearch Connection Issues
- Ensure the OpenSearch collection is in "Active" state
- Check IAM roles have `aoss:APIAccessAll` permission
- Verify network and data access policies are created

### Bedrock Access Denied
- Confirm models are enabled in Bedrock console
- Check Lambda execution role has `bedrock:InvokeModel` permission
- Verify you're in a region where Bedrock is available

### Lambda Timeout
- Increase timeout in `template.yaml` if needed
- Check CloudWatch Logs for detailed error messages

## Clean Up

To delete all resources:
```bash
sam delete
```

This will remove:
- Lambda functions
- OpenSearch Serverless collection
- IAM roles and policies
- CloudWatch log groups

## Cost Estimate

With light testing usage (< 100 requests):
- Lambda: < $0.01/month
- OpenSearch Serverless: ~$2-3/month (minimum 2 OCUs)
- Bedrock: ~$0.10/month
- **Total: ~$2-3/month**

💡 Remember to delete the stack when done learning to avoid ongoing charges!
