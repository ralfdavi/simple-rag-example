import { useState } from 'react'
import {
  Box,
  Paper,
  TextField,
  Button,
  Typography,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Alert,
  Divider,
} from '@mui/material'
import { Send, SmartToy, Person } from '@mui/icons-material'
import ReactMarkdown from 'react-markdown'
import { queryDocuments } from '../services/api'

interface Message {
  role: 'user' | 'assistant'
  content: string
  sources?: Array<{
    document_id: string
    score: number
    metadata?: Record<string, any>
  }>
  timestamp: Date
}

export default function QueryInterface() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || loading) return

    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput('')
    setLoading(true)
    setError(null)

    try {
      const response = await queryDocuments(input)

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.answer,
        sources: response.sources,
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, assistantMessage])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to get response')
    } finally {
      setLoading(false)
    }
  }

  const handleClear = () => {
    setMessages([])
    setError(null)
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
        <Typography variant="h5">Ask Questions</Typography>
        {messages.length > 0 && (
          <Button onClick={handleClear} variant="outlined" size="small">
            Clear Conversation
          </Button>
        )}
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      <Paper
        sx={{
          height: '500px',
          overflow: 'auto',
          p: 2,
          mb: 2,
          bgcolor: 'grey.50',
        }}
      >
        {messages.length === 0 ? (
          <Box
            sx={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              height: '100%',
              color: 'text.secondary',
            }}
          >
            <SmartToy sx={{ fontSize: 64, mb: 2 }} />
            <Typography variant="h6">Ask me anything about your documents</Typography>
            <Typography variant="body2">
              I'll search through your uploaded documents and provide answers
            </Typography>
          </Box>
        ) : (
          <Box>
            {messages.map((message, index) => (
              <Box key={index} sx={{ mb: 3 }}>
                <Card
                  sx={{
                    bgcolor: message.role === 'user' ? 'primary.light' : 'background.paper',
                  }}
                >
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                      {message.role === 'user' ? (
                        <Person sx={{ mr: 1 }} />
                      ) : (
                        <SmartToy sx={{ mr: 1 }} />
                      )}
                      <Typography variant="subtitle2" sx={{ fontWeight: 'bold' }}>
                        {message.role === 'user' ? 'You' : 'Assistant'}
                      </Typography>
                      <Typography variant="caption" sx={{ ml: 'auto' }}>
                        {message.timestamp.toLocaleTimeString()}
                      </Typography>
                    </Box>

                    {message.role === 'user' ? (
                      <Typography>{message.content}</Typography>
                    ) : (
                      <>
                        <ReactMarkdown>{message.content}</ReactMarkdown>
                        
                        {message.sources && message.sources.length > 0 && (
                          <>
                            <Divider sx={{ my: 2 }} />
                            <Typography variant="caption" sx={{ fontWeight: 'bold' }}>
                              Sources:
                            </Typography>
                            <Box sx={{ mt: 1 }}>
                              {message.sources.map((source, idx) => (
                                <Chip
                                  key={idx}
                                  label={`${source.metadata?.file_name || source.metadata?.source} (${Math.round(source.score * 100)}%)`}
                                  size="small"
                                  sx={{ mr: 0.5, mb: 0.5 }}
                                  variant="outlined"
                                />
                              ))}
                            </Box>
                          </>
                        )}
                      </>
                    )}
                  </CardContent>
                </Card>
              </Box>
            ))}

            {loading && (
              <Box sx={{ display: 'flex', justifyContent: 'center', p: 2 }}>
                <CircularProgress />
              </Box>
            )}
          </Box>
        )}
      </Paper>

      <Box component="form" onSubmit={handleSubmit}>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <TextField
            fullWidth
            multiline
            maxRows={4}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a question about your documents..."
            disabled={loading}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault()
                handleSubmit(e)
              }
            }}
          />
          <Button
            type="submit"
            variant="contained"
            disabled={!input.trim() || loading}
            endIcon={<Send />}
          >
            Send
          </Button>
        </Box>
        <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
          Press Enter to send, Shift+Enter for new line
        </Typography>
      </Box>
    </Box>
  )
}
