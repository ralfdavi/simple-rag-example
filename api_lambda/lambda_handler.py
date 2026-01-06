"""
API Gateway Lambda Handler
Provides REST API for frontend application
"""

import json
import os
import boto3
from typing import Dict, Any

lambda_client = boto3.client('lambda')
s3_client = boto3.client('s3')

QUERY_FUNCTION_NAME = os.environ.get('QUERY_FUNCTION_NAME')
BUCKET_NAME = os.environ.get('DOCUMENTS_BUCKET_NAME')

def cors_headers():
    """Return CORS headers"""
    return {
        'Access-Control-Allow-Origin': 'http://localhost:3000',  # Match single origin from FrontendDomain
        'Access-Control-Allow-Headers': 'Content-Type,Authorization,X-Amz-Date,X-Api-Key,X-Amz-Security-Token',
        'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS',
        'Access-Control-Allow-Credentials': 'false'
    }

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Main API Gateway handler"""
    
    print(f"Event: {json.dumps(event)}")  # Debug logging
    
    try:
        http_method = event.get('httpMethod', '')
        path = event.get('path', '')
        
        # Handle OPTIONS for CORS
        if http_method == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': cors_headers(),
                'body': ''
            }
        
        # Route requests
        if path == '/query' and http_method == 'POST':
            return handle_query(event)
        elif path == '/upload/presigned-url' and http_method == 'POST':
            return handle_presigned_url(event)
        elif path == '/documents' and http_method == 'GET':
            return handle_list_documents(event)
        else:
            return {
                'statusCode': 404,
                'headers': cors_headers(),
                'body': json.dumps({'error': 'Not found'})
            }
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': cors_headers(),
            'body': json.dumps({'error': str(e)})
        }


def handle_query(event: Dict[str, Any]) -> Dict[str, Any]:
    """Handle query requests"""
    try:
        body = json.loads(event.get('body', '{}'))
        question = body.get('question')
        
        if not question:
            return {
                'statusCode': 400,
                'headers': cors_headers(),
                'body': json.dumps({'error': 'Question is required'})
            }
        
        # Invoke query Lambda
        response = lambda_client.invoke(
            FunctionName=QUERY_FUNCTION_NAME,
            InvocationType='RequestResponse',
            Payload=json.dumps({'question': question})
        )
        
        result = json.loads(response['Payload'].read())
        
        # The query Lambda returns body as a JSON string, need to parse it
        if result.get('statusCode') == 200:
            body_data = json.loads(result.get('body', '{}'))
            return {
                'statusCode': 200,
                'headers': cors_headers(),
                'body': json.dumps(body_data)
            }
        else:
            return {
                'statusCode': result.get('statusCode', 500),
                'headers': cors_headers(),
                'body': result.get('body')
            }
            
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': cors_headers(),
            'body': json.dumps({'error': str(e)})
        }


def handle_presigned_url(event: Dict[str, Any]) -> Dict[str, Any]:
    """Generate pre-signed URL for S3 upload"""
    try:
        body = json.loads(event.get('body', '{}'))
        file_name = body.get('fileName')
        file_type = body.get('fileType')
        
        if not file_name:
            return {
                'statusCode': 400,
                'headers': cors_headers(),
                'body': json.dumps({'error': 'fileName is required'})
            }
        
        # Generate pre-signed URL
        presigned_url = s3_client.generate_presigned_url(
            'put_object',
            Params={
                'Bucket': BUCKET_NAME,
                'Key': file_name,
                'ContentType': file_type or 'application/octet-stream'
            },
            ExpiresIn=3600  # 1 hour
        )
        
        return {
            'statusCode': 200,
            'headers': cors_headers(),
            'body': json.dumps({
                'uploadUrl': presigned_url,
                'fileName': file_name
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': cors_headers(),
            'body': json.dumps({'error': str(e)})
        }


def handle_list_documents(event: Dict[str, Any]) -> Dict[str, Any]:
    """List uploaded documents from S3"""
    try:
        response = s3_client.list_objects_v2(Bucket=BUCKET_NAME)
        
        documents = []
        for obj in response.get('Contents', []):
            key = obj['Key']
            file_extension = key.split('.')[-1].lower()
            
            documents.append({
                'id': key,
                'fileName': key.split('/')[-1],
                'fileType': file_extension,
                'uploadDate': obj['LastModified'].isoformat(),
                'chunks': 1,  # Placeholder - would need to query OpenSearch for actual count
            })
        
        return {
            'statusCode': 200,
            'headers': cors_headers(),
            'body': json.dumps({'documents': documents})
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': cors_headers(),
            'body': json.dumps({'error': str(e)})
        }
