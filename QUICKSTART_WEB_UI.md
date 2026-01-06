# Quick Start Guide - React Web UI

## Prerequisites

**Install Node.js** (required for frontend):
```bash
# macOS
brew install node

# Or download from https://nodejs.org (v18 or later)

# Verify installation
node --version  # Should show v18.x or higher
npm --version   # Should show 9.x or higher
```

## 1. Deploy Backend with Web UI

```bash
# Build SAM application
sam build

# Deploy (first time use --guided, subsequent deployments can omit it)
sam deploy --guided

# Answer prompts:
# - Stack Name: simple-rag-stack
# - AWS Region: us-east-1 (or your preferred region)
# - Parameter OpenSearchCollectionName: simple-rag-collection
# - Parameter IndexName: rag-documents
# - Parameter DocumentsBucketName: simple-rag-documents
# - Parameter FrontendDomain: localhost:3000
# - Confirm changes: y
# - Allow SAM CLI IAM role creation: y
# - Disable rollback: n
# - Save arguments to config file: y
```

**Important: Save these outputs from deployment:**
- UserPoolId
- UserPoolClientId
- ApiUrl

## 2. Setup Frontend

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.example .env.local

# Edit .env.local with your CloudFormation outputs
nano .env.local
```

**Update .env.local:**
```bash
VITE_USER_POOL_ID=us-east-1_XXXXXXXXX           # From CloudFormation output
VITE_USER_POOL_CLIENT_ID=XXXXXXXXXXXXXXXXXX     # From CloudFormation output
VITE_AWS_REGION=us-east-1
VITE_API_URL=https://XXXXXXXXXX.execute-api.us-east-1.amazonaws.com/prod
```

## 3. Run the Application

```bash
# Start development server
npm run dev

# Application will open at http://localhost:3000
```

## 4. Create Your First User

1. Open http://localhost:3000
2. Click **"Create Account"** on the sign-in screen
3. Enter:
   - Email address
   - Password (must have: 8+ chars, uppercase, lowercase, numbers, symbols)
4. Check your email for verification code
5. Enter the 6-digit code
6. Sign in with your new credentials

## 5. Use the Application

### Upload Documents
1. Click **"Upload Documents"** tab
2. Drag & drop files or click to browse
3. Supported formats: PDF, TXT, PNG, JPG
4. Click "Upload All" or upload individually
5. Files are automatically processed and indexed

### Ask Questions
1. Click **"Query Documents"** tab
2. Type your question in the input field
3. Press Enter to submit
4. View AI-generated answer with source citations
5. See which documents were used (with confidence scores)

### Browse Documents
1. Click **"Document Library"** tab
2. View all uploaded documents
3. Use search bar to filter by filename
4. See metadata: upload date, file type, number of chunks

## Troubleshooting

### "Command not found: npm"
→ Node.js is not installed. Run `brew install node` (macOS)

### "User pool not found"
→ Check `.env.local` values match CloudFormation outputs exactly

### CORS errors in browser console
→ Ensure `FrontendDomain` parameter matches (e.g., "localhost:3000")
→ Redeploy: `sam deploy` after changing parameter

### Upload fails
→ Check API URL is correct in `.env.local`
→ Verify you're signed in (check for JWT token in network tab)

### Can't sign in
→ Clear browser cookies/cache
→ Try incognito/private browsing mode
→ Verify user is confirmed in Cognito console

## Production Deployment

### Update FrontendDomain
```bash
# Redeploy with production domain
sam deploy --parameter-overrides FrontendDomain=yourdomain.com
```

### Build for Production
```bash
cd frontend
npm run build

# Output will be in frontend/dist/
```

### Host on S3 + CloudFront
See `FRONTEND_README.md` for detailed production deployment options.

## Next Steps

- Read `FRONTEND_README.md` for detailed architecture
- Check `ARCHITECTURE.md` for system overview  
- See `FEATURE_MULTIFORMAT.md` for document processing details

## Cost Warning

**OpenSearch Serverless** costs ~$345/month minimum. For learning:
- Monitor AWS billing dashboard
- Delete stack when done: `sam delete`
- Consider alternatives (DynamoDB + pgvector) for production
