import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import {
  Box,
  Paper,
  Typography,
  Button,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  LinearProgress,
  Alert,
  Chip,
  IconButton,
} from '@mui/material'
import {
  CloudUpload,
  InsertDriveFile,
  Delete,
  CheckCircle,
  Error as ErrorIcon,
} from '@mui/icons-material'
import { uploadDocument } from '../services/api'

interface FileWithStatus {
  file: File
  status: 'pending' | 'uploading' | 'success' | 'error'
  progress: number
  error?: string
}

export default function DocumentUpload() {
  const [files, setFiles] = useState<FileWithStatus[]>([])

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const newFiles: FileWithStatus[] = acceptedFiles.map((file) => ({
      file,
      status: 'pending',
      progress: 0,
    }))
    setFiles((prev) => [...prev, ...newFiles])
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'text/plain': ['.txt'],
      'image/png': ['.png'],
      'image/jpeg': ['.jpg', '.jpeg'],
    },
  })

  const handleUpload = async (index: number) => {
    const fileWithStatus = files[index]
    
    setFiles((prev) =>
      prev.map((f, i) =>
        i === index ? { ...f, status: 'uploading', progress: 0 } : f
      )
    )

    try {
      await uploadDocument(fileWithStatus.file, (progress) => {
        setFiles((prev) =>
          prev.map((f, i) =>
            i === index ? { ...f, progress } : f
          )
        )
      })

      setFiles((prev) =>
        prev.map((f, i) =>
          i === index ? { ...f, status: 'success', progress: 100 } : f
        )
      )
    } catch (error) {
      setFiles((prev) =>
        prev.map((f, i) =>
          i === index
            ? {
                ...f,
                status: 'error',
                error: error instanceof Error ? error.message : 'Upload failed',
              }
            : f
        )
      )
    }
  }

  const handleUploadAll = () => {
    files.forEach((_, index) => {
      if (files[index].status === 'pending') {
        handleUpload(index)
      }
    })
  }

  const handleRemove = (index: number) => {
    setFiles((prev) => prev.filter((_, i) => i !== index))
  }

  const handleClearCompleted = () => {
    setFiles((prev) => prev.filter((f) => f.status !== 'success'))
  }

  const getStatusIcon = (status: FileWithStatus['status']) => {
    switch (status) {
      case 'success':
        return <CheckCircle color="success" />
      case 'error':
        return <ErrorIcon color="error" />
      default:
        return <InsertDriveFile />
    }
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
  }

  return (
    <Box>
      <Paper
        {...getRootProps()}
        sx={{
          p: 4,
          textAlign: 'center',
          border: '2px dashed',
          borderColor: isDragActive ? 'primary.main' : 'grey.300',
          bgcolor: isDragActive ? 'action.hover' : 'background.paper',
          cursor: 'pointer',
          mb: 3,
        }}
      >
        <input {...getInputProps()} />
        <CloudUpload sx={{ fontSize: 64, color: 'primary.main', mb: 2 }} />
        <Typography variant="h6" gutterBottom>
          {isDragActive ? 'Drop files here' : 'Drag & drop files here'}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          or click to select files
        </Typography>
        <Typography variant="caption" display="block" sx={{ mt: 2 }}>
          Supported: PDF, TXT, PNG, JPG
        </Typography>
      </Paper>

      {files.length > 0 && (
        <>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
            <Typography variant="h6">
              Files ({files.length})
            </Typography>
            <Box>
              <Button
                onClick={handleClearCompleted}
                sx={{ mr: 1 }}
                disabled={!files.some((f) => f.status === 'success')}
              >
                Clear Completed
              </Button>
              <Button
                variant="contained"
                onClick={handleUploadAll}
                disabled={!files.some((f) => f.status === 'pending')}
              >
                Upload All
              </Button>
            </Box>
          </Box>

          <List>
            {files.map((fileWithStatus, index) => (
              <ListItem
                key={index}
                secondaryAction={
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    {fileWithStatus.status === 'pending' && (
                      <Button onClick={() => handleUpload(index)} size="small">
                        Upload
                      </Button>
                    )}
                    <IconButton edge="end" onClick={() => handleRemove(index)}>
                      <Delete />
                    </IconButton>
                  </Box>
                }
              >
                <ListItemIcon>{getStatusIcon(fileWithStatus.status)}</ListItemIcon>
                <ListItemText
                  primary={
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      {fileWithStatus.file.name}
                      <Chip
                        label={fileWithStatus.file.type.split('/')[1].toUpperCase()}
                        size="small"
                      />
                    </Box>
                  }
                  secondary={
                    <Box>
                      <Typography variant="caption" display="block">
                        {formatFileSize(fileWithStatus.file.size)}
                      </Typography>
                      {fileWithStatus.status === 'uploading' && (
                        <LinearProgress
                          variant="determinate"
                          value={fileWithStatus.progress}
                          sx={{ mt: 1 }}
                        />
                      )}
                      {fileWithStatus.status === 'error' && (
                        <Alert severity="error" sx={{ mt: 1 }}>
                          {fileWithStatus.error}
                        </Alert>
                      )}
                      {fileWithStatus.status === 'success' && (
                        <Typography variant="caption" color="success.main">
                          Successfully uploaded and processing
                        </Typography>
                      )}
                    </Box>
                  }
                />
              </ListItem>
            ))}
          </List>
        </>
      )}
    </Box>
  )
}
