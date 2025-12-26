#!/bin/bash

# Deployment script for Simple RAG Example

echo "🚀 Deploying Simple RAG Example to AWS"
echo "======================================"

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI not found. Please install it first."
    exit 1
fi

# Check if SAM CLI is installed
if ! command -v sam &> /dev/null; then
    echo "❌ SAM CLI not found. Please install it first."
    echo "   Visit: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html"
    exit 1
fi

# Check AWS credentials
echo "Checking AWS credentials..."
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS credentials not configured. Run 'aws configure' first."
    exit 1
fi

echo "✅ AWS credentials configured"
echo ""

# Build the SAM application
echo "📦 Building SAM application..."
sam build

if [ $? -ne 0 ]; then
    echo "❌ Build failed"
    exit 1
fi

echo "✅ Build successful"
echo ""

# Deploy the application
echo "☁️  Deploying to AWS..."
echo "This may take several minutes..."
sam deploy --guided

if [ $? -ne 0 ]; then
    echo "❌ Deployment failed"
    exit 1
fi

echo ""
echo "✅ Deployment successful!"
echo ""
echo "📋 Next Steps:"
echo "1. Upload sample documents:"
echo "   python scripts/upload_documents.py"
echo ""
echo "2. Test queries:"
echo "   python scripts/test_query.py"
echo ""
echo "3. Query with your own question:"
echo "   python scripts/test_query.py 'What is Amazon Bedrock?'"
