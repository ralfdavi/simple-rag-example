# React Web UI with Cognito Authentication

This branch adds a complete React web application with Material-UI and AWS Cognito authentication for the Simple RAG system.

## Features

### 🎨 User Interface
- **Material-UI** design system
- **Three main sections:**
  1. **Query Documents** - Chat interface for asking questions
  2. **Upload Documents** - Drag & drop file uploads (PDF, TXT, Images)
  3. **Document Library** - Browse and search uploaded documents

### 🔐 Authentication
- **AWS Cognito** user authentication
- Email-based signup and login
- Secure JWT token-based API access
- Password requirements: 8+ chars, uppercase, lowercase, numbers, symbols

### 🚀 API Integration
- **API Gateway** with Cognito authorizer
- **RESTful endpoints:**
  - `POST /query` - Ask questions about documents
  - `POST /upload/presigned-url` - Get S3 upload URL
  - `GET /documents` - List uploaded documents
- **CORS** enabled for frontend access

## Architecture

```
┌─────────────┐
│  React App  │
│ (Frontend)  │
└──────┬──────┘
       │
       │ HTTPS
       ↓
┌─────────────────┐
│  API Gateway    │
│  + Cognito Auth │
└──────┬──────────┘
       │
       ↓
┌─────────────────┐
│  API Lambda     │ ────→ Query Lambda
└──────┬──────────┘
       │
       ↓
┌─────────────────┐
│  S3 Bucket      │ ────→ Document Processor
└─────────────────┘
```

## Setup Instructions

### 1. Install Node.js (if not installed)

```bash
# macOS
brew install node

# Or download from https://nodejs.org
```

### 2. Deploy Backend

```bash
# Build and deploy CloudFormation stack
sam build
sam deploy --guided

# Note the outputs:
# - UserPoolId
# - UserPoolClientId  
# - ApiUrl
```

### 3. Configure Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.example .env.local

# Edit .env.local with values from CloudFormation outputs:
VITE_USER_POOL_ID=your-user-pool-id
VITE_USER_POOL_CLIENT_ID=your-user-pool-client-id
VITE_AWS_REGION=us-east-1
VITE_API_URL=https://your-api-gateway-url.execute-api.us-east-1.amazonaws.com/prod
```

### 4. Run Frontend

```bash
# Development mode
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

Open http://localhost:3000 in your browser.

### 5. Create Your First User

When you first open the app, you'll see the Cognito sign-in screen:
1. Click **"Create Account"**
2. Enter email and password (must meet requirements)
3. Check email for verification code
4. Enter code to verify account
5. Sign in with your credentials

## Frontend Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── DocumentUpload.tsx    # File upload component
│   │   ├── QueryInterface.tsx    # Chat/Q&A interface
│   │   └── DocumentList.tsx      # Document browser
│   ├── services/
│   │   └── api.ts                # API client with auth
│   ├── aws-config.ts             # Amplify configuration
│   ├── App.tsx                   # Main app with auth
│   └── main.tsx                  # Entry point
├── package.json
├── vite.config.ts
└── tsconfig.json
```

## Component Details

### DocumentUpload
- Drag & drop file upload
- Multi-file selection
- Upload progress tracking
- File type validation (PDF, TXT, PNG, JPG)
- Success/error status indicators

### QueryInterface
- Chat-style Q&A interface
- Markdown rendering for answers
- Source attribution with confidence scores
- Conversation history
- Keyboard shortcuts (Enter to send, Shift+Enter for new line)

### DocumentList
- Browse all uploaded documents
- Search functionality
- File metadata display (type, size, upload date)
- Chunk count indicators

## API Endpoints

### POST /query
**Request:**
```json
{
  "question": "What is AWS Lambda?"
}
```

**Response:**
```json
{
  "answer": "AWS Lambda is a serverless...",
  "sources": [
    {
      "document_id": "doc-123",
      "score": 0.92,
      "metadata": {
        "file_name": "aws-docs.pdf",
        "page_number": 5
      }
    }
  ]
}
```

### POST /upload/presigned-url
**Request:**
```json
{
  "fileName": "document.pdf",
  "fileType": "application/pdf"
}
```

**Response:**
```json
{
  "uploadUrl": "https://s3.amazonaws.com/...",
  "fileName": "document.pdf"
}
```

### GET /documents
**Response:**
```json
{
  "documents": [
    {
      "id": "doc-123",
      "fileName": "aws-docs.pdf",
      "fileType": "pdf",
      "uploadDate": "2025-01-02T10:30:00Z",
      "chunks": 15
    }
  ]
}
```

## Deployment to Production

### Option 1: AWS Amplify Hosting

```bash
# In CloudFormation, add Amplify app resource
# Connect to GitHub repository
# Auto-deploy on push to branch
```

### Option 2: S3 + CloudFront

```bash
# Build frontend
cd frontend
npm run build

# Upload to S3
aws s3 sync dist/ s3://your-frontend-bucket/ --delete

# Set up CloudFront distribution
# Point to S3 bucket
# Update CORS in API Gateway to allow CloudFront domain
```

### Option 3: Docker + ECS/Fargate

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build
RUN npm install -g serve
CMD ["serve", "-s", "dist", "-l", "3000"]
```

## Security Considerations

### Current Setup (Development)
- CORS allows all origins (`*`)
- Cognito user pool allows email signup

### Production Recommendations
1. **Update CORS** to specific domains:
   ```yaml
   AllowOrigin: "'https://yourdomain.com'"
   ```

2. **Disable self-service signup** (admin creates users):
   ```yaml
   UserPool:
     AdminCreateUserConfig:
       AllowAdminCreateUserOnly: true
   ```

3. **Add MFA** (Multi-Factor Authentication):
   ```yaml
   UserPool:
     MfaConfiguration: OPTIONAL
   ```

4. **Add CloudFront** for DDoS protection

5. **Enable CloudWatch alarms** for API throttling

## Cost Estimate

### Additional AWS Services
- **Cognito**: Free tier 50,000 MAU, then $0.0055/MAU
- **API Gateway**: $3.50 per million requests
- **Lambda (API Function)**: Minimal (included in free tier)

**Estimated monthly cost for development: < $1**

## Troubleshooting

### "User pool not found" error
- Check `VITE_USER_POOL_ID` in `.env.local`
- Ensure CloudFormation stack deployed successfully

### CORS errors
- Update `FrontendDomain` parameter in CloudFormation
- Redeploy stack after changing domain

### Upload fails
- Check S3 bucket permissions
- Verify pre-signed URL expiration (1 hour)
- Check file size limits

### Authentication redirect loop
- Clear browser cookies/localStorage
- Check User Pool Client settings
- Verify callback URLs

## Next Steps

- [ ] Add file preview in Document Library
- [ ] Implement document deletion
- [ ] Add conversation history persistence (DynamoDB)
- [ ] Add admin dashboard for user management
- [ ] Implement file categorization in upload
- [ ] Add dark mode toggle
- [ ] Create mobile-responsive design improvements
- [ ] Add websocket support for real-time processing updates

## Development Tips

**Hot reload:**
```bash
npm run dev
```

**Linting:**
```bash
npm run lint
```

**Type checking:**
```bash
npx tsc --noEmit
```

**Build optimization:**
The production build is optimized and minified automatically by Vite.
