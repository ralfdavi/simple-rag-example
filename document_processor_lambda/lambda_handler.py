"""
Document Processor Lambda Function
Processes PDF, TXT, and image files from S3 and sends to ingest pipeline
"""

import json
import os
import boto3
import PyPDF2
from io import BytesIO
from PIL import Image
from urllib.parse import unquote_plus

# Initialize clients
s3_client = boto3.client('s3')
textract_client = boto3.client('textract')
lambda_client = boto3.client('lambda')

INGEST_FUNCTION_NAME = os.environ.get('INGEST_FUNCTION_NAME', 'SimpleRAG-IngestFunction')


def extract_text_from_pdf(file_content):
    """Extract text from PDF file"""
    try:
        pdf_reader = PyPDF2.PdfReader(BytesIO(file_content))
        text_chunks = []
        
        for page_num, page in enumerate(pdf_reader.pages):
            text = page.extract_text()
            if text.strip():
                text_chunks.append({
                    'text': text,
                    'page_number': page_num + 1
                })
        
        return text_chunks
    except Exception as e:
        raise Exception(f"Error extracting PDF text: {str(e)}")


def extract_text_from_txt(file_content):
    """Extract text from TXT file"""
    try:
        text = file_content.decode('utf-8')
        return [{'text': text, 'chunk_index': 0}]
    except UnicodeDecodeError:
        # Try other encodings
        try:
            text = file_content.decode('latin-1')
            return [{'text': text, 'chunk_index': 0}]
        except Exception as e:
            raise Exception(f"Error decoding text file: {str(e)}")


def extract_text_from_image(bucket, key):
    """Extract text from image using Amazon Textract"""
    try:
        response = textract_client.detect_document_text(
            Document={
                'S3Object': {
                    'Bucket': bucket,
                    'Name': key
                }
            }
        )
        
        # Combine all detected text
        text_blocks = []
        for block in response.get('Blocks', []):
            if block['BlockType'] == 'LINE':
                text_blocks.append(block['Text'])
        
        full_text = '\n'.join(text_blocks)
        return [{'text': full_text, 'extracted_via': 'textract'}]
        
    except Exception as e:
        raise Exception(f"Error extracting text from image: {str(e)}")


def chunk_text(text, chunk_size=1000, overlap=100):
    """Split text into overlapping chunks"""
    chunks = []
    words = text.split()
    
    if len(words) <= chunk_size:
        return [text]
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = ' '.join(words[i:i + chunk_size])
        chunks.append(chunk)
        
        if i + chunk_size >= len(words):
            break
    
    return chunks


def send_to_ingest(text_content, metadata):
    """Send processed text to ingest Lambda"""
    payload = {
        'document': text_content,
        'metadata': metadata
    }
    
    response = lambda_client.invoke(
        FunctionName=INGEST_FUNCTION_NAME,
        InvocationType='Event',  # Async
        Payload=json.dumps(payload)
    )
    
    return response


def lambda_handler(event, context):
    """
    Main handler for S3 triggered document processing
    """
    try:
        # Parse S3 event
        if 'Records' in event:
            # S3 trigger
            record = event['Records'][0]
            bucket = record['s3']['bucket']['name']
            # URL-decode the key (S3 sends keys URL-encoded)
            key = unquote_plus(record['s3']['object']['key'])
        else:
            # Direct invocation
            bucket = event.get('bucket')
            key = event.get('key')
        
        if not bucket or not key:
            raise ValueError("Missing bucket or key in event")
        
        print(f"Processing file: s3://{bucket}/{key}")
        
        # Get file from S3
        response = s3_client.get_object(Bucket=bucket, Key=key)
        file_content = response['Body'].read()
        
        # Determine file type
        file_extension = key.lower().split('.')[-1]
        file_name = key.split('/')[-1]
        
        # Extract text based on file type
        if file_extension == 'pdf':
            text_chunks = extract_text_from_pdf(file_content)
            doc_type = 'pdf'
        elif file_extension == 'txt':
            text_chunks = extract_text_from_txt(file_content)
            doc_type = 'text'
        elif file_extension in ['png', 'jpg', 'jpeg', 'tiff']:
            text_chunks = extract_text_from_image(bucket, key)
            doc_type = 'image'
        else:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': f'Unsupported file type: {file_extension}'
                })
            }
        
        # Process and send each chunk to ingest Lambda
        ingestion_results = []
        total_chunks = len(text_chunks)
        
        for idx, chunk_data in enumerate(text_chunks):
            text = chunk_data['text']
            
            # Further chunk if needed (for large pages)
            sub_chunks = chunk_text(text, chunk_size=1000, overlap=100)
            
            for sub_idx, sub_chunk in enumerate(sub_chunks):
                metadata = {
                    'source': 's3',
                    'bucket': bucket,
                    'key': key,
                    'file_name': file_name,
                    'file_type': doc_type,
                    'chunk_index': idx,
                    'sub_chunk_index': sub_idx,
                    'total_chunks': total_chunks
                }
                
                # Add page number for PDFs
                if 'page_number' in chunk_data:
                    metadata['page_number'] = chunk_data['page_number']
                
                # Send to ingest
                result = send_to_ingest(sub_chunk, metadata)
                ingestion_results.append({
                    'chunk': f"{idx}.{sub_idx}",
                    'status': 'sent'
                })
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': f'Successfully processed {file_name}',
                'file_type': doc_type,
                'total_chunks': len(ingestion_results),
                'chunks_ingested': ingestion_results
            })
        }
        
    except Exception as e:
        print(f"Error processing document: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e)
            })
        }
