import axios from 'axios'
import { fetchAuthSession } from 'aws-amplify/auth'

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api'

// Create axios instance with auth interceptor
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
apiClient.interceptors.request.use(async (config) => {
  try {
    const session = await fetchAuthSession()
    const token = session.tokens?.idToken?.toString()
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
  } catch (error) {
    console.error('Error getting auth token:', error)
  }
  
  return config
})

export interface QueryResponse {
  answer: string
  sources: Array<{
    document_id: string
    score: number
    metadata?: Record<string, any>
  }>
}

export interface Document {
  id: string
  fileName: string
  fileType: string
  uploadDate: string
  chunks: number
  metadata?: Record<string, any>
}

export async function queryDocuments(question: string): Promise<QueryResponse> {
  const response = await apiClient.post('/query', { question })
  return response.data
}

export async function uploadDocument(
  file: File,
  onProgress?: (progress: number) => void
): Promise<void> {
  // Get pre-signed URL from backend
  const { data } = await apiClient.post('/upload/presigned-url', {
    fileName: file.name,
    fileType: file.type,
  })

  // Upload to S3 using pre-signed URL
  await axios.put(data.uploadUrl, file, {
    headers: {
      'Content-Type': file.type,
    },
    onUploadProgress: (progressEvent) => {
      if (onProgress && progressEvent.total) {
        const progress = (progressEvent.loaded / progressEvent.total) * 100
        onProgress(progress)
      }
    },
  })
}

export async function listDocuments(): Promise<Document[]> {
  const response = await apiClient.get('/documents')
  return response.data.documents || []
}

export default apiClient
