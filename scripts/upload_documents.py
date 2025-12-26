"""
Sample script to upload documents to the RAG system
"""

import json
import boto3

# Initialize Lambda client
lambda_client = boto3.client('lambda')
FUNCTION_NAME = 'SimpleRAG-IngestFunction'

# Sample documents about AWS services
sample_documents = [
    {
        "document": """Amazon Bedrock is a fully managed service that offers a choice of high-performing foundation models (FMs) 
from leading AI companies like AI21 Labs, Anthropic, Cohere, Meta, Stability AI, and Amazon via a single API, 
along with a broad set of capabilities you need to build generative AI applications with security, privacy, and responsible AI. 
With Amazon Bedrock, you can easily experiment with and evaluate top FMs for your use case, privately customize them with 
your data using techniques such as fine-tuning and Retrieval Augmented Generation (RAG), and build agents that execute 
tasks using your enterprise systems and data sources.""",
        "metadata": {
            "source": "AWS Documentation",
            "topic": "Amazon Bedrock",
            "category": "AI/ML"
        }
    },
    {
        "document": """AWS Lambda is a serverless, event-driven compute service that lets you run code for virtually any 
type of application or backend service without provisioning or managing servers. You can trigger Lambda from over 200 
AWS services and software as a service (SaaS) applications, and only pay for what you use. Lambda runs your code on 
high-availability compute infrastructure and performs all the administration of the compute resources, including 
server and operating system maintenance, capacity provisioning and automatic scaling, and logging.""",
        "metadata": {
            "source": "AWS Documentation",
            "topic": "AWS Lambda",
            "category": "Compute"
        }
    },
    {
        "document": """Amazon OpenSearch Service is a managed service that makes it easy to deploy, operate, and scale 
OpenSearch clusters in the AWS Cloud. OpenSearch is a popular open-source search and analytics engine for use cases 
such as log analytics, real-time application monitoring, and clickstream analysis. With OpenSearch Service, you get 
access to OpenSearch's easy-to-use APIs and real-time analytics capabilities. The service also supports vector search, 
which enables you to build intelligent search applications powered by machine learning.""",
        "metadata": {
            "source": "AWS Documentation",
            "topic": "Amazon OpenSearch",
            "category": "Analytics"
        }
    },
    {
        "document": """Retrieval Augmented Generation (RAG) is a technique that combines the power of large language models 
with external knowledge retrieval. Instead of relying solely on the knowledge encoded in the model's parameters during 
training, RAG systems retrieve relevant information from a knowledge base or document store and use that information to 
generate more accurate and contextual responses. This approach helps reduce hallucinations, keeps information up-to-date, 
and allows the model to access domain-specific knowledge without requiring expensive retraining.""",
        "metadata": {
            "source": "AI Documentation",
            "topic": "RAG",
            "category": "AI/ML Concepts"
        }
    },
    {
        "document": """Amazon SageMaker is a fully managed machine learning service. With SageMaker, data scientists and 
developers can quickly and easily build and train machine learning models, and then directly deploy them into a 
production-ready hosted environment. It provides an integrated Jupyter authoring notebook instance for easy access 
to your data sources for exploration and analysis. SageMaker also includes built-in algorithms that are optimized 
to work with extremely large data in distributed environments.""",
        "metadata": {
            "source": "AWS Documentation",
            "topic": "Amazon SageMaker",
            "category": "AI/ML"
        }
    },
    {
        "document": """Vector embeddings are numerical representations of data (text, images, audio) in a high-dimensional 
space. In the context of text, embeddings capture semantic meaning - similar concepts are positioned close to each other 
in the vector space. This allows for semantic search where you can find documents based on meaning rather than just 
keyword matching. Vector databases like OpenSearch with k-NN search capabilities enable efficient similarity searches 
across millions of embeddings.""",
        "metadata": {
            "source": "AI Documentation",
            "topic": "Vector Embeddings",
            "category": "AI/ML Concepts"
        }
    }
]


def upload_document(document_data):
    """Upload a single document to the RAG system"""
    try:
        response = lambda_client.invoke(
            FunctionName=FUNCTION_NAME,
            InvocationType='RequestResponse',
            Payload=json.dumps(document_data)
        )
        
        result = json.loads(response['Payload'].read())
        return result
        
    except Exception as e:
        return {'error': str(e)}


def main():
    """Upload all sample documents"""
    print(f"Uploading {len(sample_documents)} documents to RAG system...")
    print(f"Using Lambda function: {FUNCTION_NAME}\n")
    
    success_count = 0
    for i, doc in enumerate(sample_documents, 1):
        print(f"[{i}/{len(sample_documents)}] Uploading: {doc['metadata']['topic']}...")
        
        result = upload_document(doc)
        
        if result.get('statusCode') == 200:
            body = json.loads(result.get('body', '{}'))
            print(f"  ✓ Success! Document ID: {body.get('document_id')}")
            success_count += 1
        else:
            error_body = json.loads(result.get('body', '{}'))
            print(f"  ✗ Failed: {error_body.get('error', 'Unknown error')}")
        print()
    
    print(f"\nCompleted: {success_count}/{len(sample_documents)} documents uploaded successfully")


if __name__ == "__main__":
    main()
