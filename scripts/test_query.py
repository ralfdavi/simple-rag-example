"""
Test script to query the RAG system
"""

import json
import sys
import boto3

# Initialize Lambda client
lambda_client = boto3.client('lambda')
FUNCTION_NAME = 'SimpleRAG-QueryFunction'


def query_rag(question, top_k=3):
    """Query the RAG system with a question"""
    try:
        payload = {
            "question": question,
            "top_k": top_k
        }
        
        response = lambda_client.invoke(
            FunctionName=FUNCTION_NAME,
            InvocationType='RequestResponse',
            Payload=json.dumps(payload)
        )
        
        result = json.loads(response['Payload'].read())
        return result
        
    except Exception as e:
        return {'error': str(e)}


def main():
    """Test the RAG system with sample questions"""
    
    # Check if question provided as argument
    if len(sys.argv) > 1:
        questions = [' '.join(sys.argv[1:])]
    else:
        # Default test questions
        questions = [
            "What is Amazon Bedrock?",
            "How does AWS Lambda work?",
            "What is RAG and why is it useful?",
            "Tell me about vector embeddings",
            "What can I do with Amazon SageMaker?"
        ]
    
    print(f"Testing RAG system using Lambda function: {FUNCTION_NAME}\n")
    print("=" * 80)
    
    for i, question in enumerate(questions, 1):
        print(f"\nQuestion {i}: {question}")
        print("-" * 80)
        
        result = query_rag(question)
        
        if result.get('statusCode') == 200:
            body = json.loads(result.get('body', '{}'))
            
            print(f"\n📝 Answer:")
            print(body.get('answer', 'No answer provided'))
            
            print(f"\n📚 Sources ({body.get('num_sources', 0)} documents):")
            for j, source in enumerate(body.get('sources', []), 1):
                print(f"  {j}. {source.get('text', '')[:150]}...")
                print(f"     Metadata: {source.get('metadata', {})}")
                print(f"     Score: {source.get('score', 0):.4f}")
            
        else:
            error_body = json.loads(result.get('body', '{}'))
            print(f"❌ Error: {error_body.get('error', 'Unknown error')}")
        
        print("=" * 80)
    
    print("\n✅ Testing complete!")


if __name__ == "__main__":
    main()
