"""
Upload documents (PDF, TXT, Images) to S3 for automatic processing
"""

import os
import boto3
import argparse
from pathlib import Path

# Initialize S3 client
s3_client = boto3.client('s3')

# Get bucket name from CloudFormation stack outputs
cf_client = boto3.client('cloudformation')

def get_bucket_name(stack_name='simple-rag-stack'):
    """Get the S3 bucket name from CloudFormation outputs"""
    try:
        response = cf_client.describe_stacks(StackName=stack_name)
        outputs = response['Stacks'][0]['Outputs']
        
        for output in outputs:
            if output['OutputKey'] == 'DocumentsBucketName':
                return output['OutputValue']
        
        raise ValueError(f"DocumentsBucketName output not found in stack {stack_name}")
    except Exception as e:
        print(f"Error getting bucket name: {str(e)}")
        print("Make sure the stack is deployed with the new changes")
        return None


def upload_file(file_path, bucket_name, prefix=''):
    """Upload a single file to S3"""
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"  ✗ File not found: {file_path}")
        return False
    
    # Check file extension
    supported_extensions = ['.pdf', '.txt', '.png', '.jpg', '.jpeg', '.tiff']
    if file_path.suffix.lower() not in supported_extensions:
        print(f"  ✗ Unsupported file type: {file_path.suffix}")
        print(f"    Supported: {', '.join(supported_extensions)}")
        return False
    
    try:
        # Create S3 key
        s3_key = f"{prefix}{file_path.name}" if prefix else file_path.name
        
        # Upload file
        print(f"  → Uploading {file_path.name} to s3://{bucket_name}/{s3_key}")
        s3_client.upload_file(
            str(file_path),
            bucket_name,
            s3_key
        )
        
        print(f"  ✓ Successfully uploaded! Processing will begin automatically.")
        return True
        
    except Exception as e:
        print(f"  ✗ Upload failed: {str(e)}")
        return False


def upload_directory(directory_path, bucket_name, prefix=''):
    """Upload all supported files from a directory"""
    directory = Path(directory_path)
    
    if not directory.is_dir():
        print(f"✗ Not a directory: {directory_path}")
        return
    
    supported_extensions = ['.pdf', '.txt', '.png', '.jpg', '.jpeg', '.tiff']
    files = [f for f in directory.iterdir() if f.is_file() and f.suffix.lower() in supported_extensions]
    
    if not files:
        print(f"No supported files found in {directory_path}")
        return
    
    print(f"\nFound {len(files)} files to upload from {directory_path}")
    
    success_count = 0
    for file_path in files:
        if upload_file(file_path, bucket_name, prefix):
            success_count += 1
        print()
    
    print(f"\nCompleted: {success_count}/{len(files)} files uploaded successfully")


def main():
    parser = argparse.ArgumentParser(
        description='Upload documents to S3 for RAG ingestion'
    )
    parser.add_argument(
        'path',
        help='Path to file or directory to upload'
    )
    parser.add_argument(
        '--bucket',
        help='S3 bucket name (optional, will auto-detect from CloudFormation)',
        default=None
    )
    parser.add_argument(
        '--prefix',
        help='S3 key prefix (folder path)',
        default=''
    )
    parser.add_argument(
        '--stack-name',
        help='CloudFormation stack name',
        default='simple-rag-stack'
    )
    
    args = parser.parse_args()
    
    # Get bucket name
    bucket_name = args.bucket
    if not bucket_name:
        print("Getting bucket name from CloudFormation stack...")
        bucket_name = get_bucket_name(args.stack_name)
        if not bucket_name:
            return
        print(f"Using bucket: {bucket_name}\n")
    
    # Ensure prefix ends with / if provided
    prefix = args.prefix
    if prefix and not prefix.endswith('/'):
        prefix += '/'
    
    # Upload file or directory
    path = Path(args.path)
    
    if path.is_file():
        print(f"Uploading file: {path.name}\n")
        upload_file(path, bucket_name, prefix)
    elif path.is_dir():
        upload_directory(path, bucket_name, prefix)
    else:
        print(f"✗ Path not found: {args.path}")


if __name__ == "__main__":
    main()
