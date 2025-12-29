# Multi-Format Document Ingestion Feature

This branch adds support for ingesting PDF, TXT, and image files into the RAG system.

## New Features

### 1. Document Processor Lambda
- **Location**: `document_processor_lambda/`
- **Purpose**: Processes uploaded files from S3 and extracts text
- **Supported formats**:
  - PDF files (using PyPDF2)
  - Text files (.txt)
  - Images (.png, .jpg, .jpeg, .tiff) - using Amazon Textract

### 2. S3 Document Upload Bucket
- Automatically created via CloudFormation
- Triggers Document Processor Lambda on file upload
- Supports multiple file types

### 3. Text Chunking
- Automatically splits large documents into 1000-word chunks
- 100-word overlap between chunks for context preservation
- Maintains metadata: page numbers, chunk indices, file information

### 4. Upload Script
- **Location**: `scripts/upload_files.py`
- Upload single files or entire directories
- Auto-detects S3 bucket from CloudFormation stack

## How to Use

### Deploy the New Features

```bash
# Build and deploy
sam build
sam deploy
```

### Upload Documents

**Single file:**
```bash
python3 scripts/upload_files.py /path/to/document.pdf
```

**Entire directory:**
```bash
python3 scripts/upload_files.py /path/to/documents/
```

**With custom prefix (folder):**
```bash
python3 scripts/upload_files.py document.pdf --prefix technical-docs/
```

### How It Works

1. Upload file to S3 bucket
2. S3 triggers Document Processor Lambda
3. Lambda extracts text based on file type:
   - PDF: Extracts text per page using PyPDF2
   - TXT: Reads text content
   - Images: Uses Amazon Textract OCR
4. Text is chunked into manageable sizes
5. Each chunk is sent to Ingest Lambda
6. Ingest Lambda creates embeddings and stores in OpenSearch

### Metadata Stored

Each document chunk includes:
```python
{
    'source': 's3',
    'bucket': 'bucket-name',
    'key': 'document.pdf',
    'file_name': 'document.pdf',
    'file_type': 'pdf',  # or 'text', 'image'
    'chunk_index': 0,
    'sub_chunk_index': 0,
    'total_chunks': 5,
    'page_number': 1  # for PDFs
}
```

## Architecture Changes

### New Components

- **DocumentsBucket**: S3 bucket for file uploads
- **DocumentProcessorFunction**: Lambda for file processing
- **DocumentProcessorFunctionRole**: IAM role with S3, Textract, Lambda invoke permissions

### Updated Components

- **OpenSearchDataAccessPolicy**: Added DocumentProcessorFunctionRole principal
- **CloudFormation Outputs**: Added DocumentsBucket and DocumentProcessorFunction outputs

## Testing

### Test with Sample Files

Create some test files:

```bash
# Create sample directory
mkdir -p sample_files

# Create a text file
echo "This is a test document about AWS Lambda serverless computing." > sample_files/test.txt

# Download or add PDF files
# Add image files with text
```

Upload them:
```bash
python3 scripts/upload_files.py sample_files/
```

Query the system:
```bash
python3 scripts/test_query.py "What is in the test document?"
```

## Costs

**Additional AWS Services Used:**
- **S3**: $0.023 per GB/month (first 50TB)
- **Textract**: $1.50 per 1,000 pages for DetectDocumentText
- **Lambda**: Increased timeout (300s) and memory (1024MB) for processor

**Estimated additional cost**: < $2/month for light usage

## Next Steps

- [ ] Add support for DOCX files
- [ ] Implement async processing status tracking
- [ ] Add CloudWatch metrics and monitoring
- [ ] Create Web UI for file uploads
- [ ] Add document versioning
- [ ] Implement batch processing for large files
