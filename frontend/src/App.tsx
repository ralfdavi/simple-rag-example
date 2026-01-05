import { useState } from 'react'
import { Container, Box, AppBar, Toolbar, Typography, Tabs, Tab } from '@mui/material'
import { Authenticator } from '@aws-amplify/ui-react'
import '@aws-amplify/ui-react/styles.css'
import DocumentUpload from './components/DocumentUpload'
import QueryInterface from './components/QueryInterface'
import DocumentList from './components/DocumentList'

interface TabPanelProps {
  children?: React.ReactNode
  index: number
  value: number
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`tabpanel-${index}`}
      aria-labelledby={`tab-${index}`}
      {...other}
    >
      <Box sx={{ p: 3, display: value === index ? 'block' : 'none' }}>{children}</Box>
    </div>
  )
}

function App() {
  const [currentTab, setCurrentTab] = useState(0)

  const handleTabChange = (_event: React.SyntheticEvent, newValue: number) => {
    setCurrentTab(newValue)
  }

  return (
    <Authenticator>
      {({ signOut, user }) => (
        <Box sx={{ flexGrow: 1 }}>
          <AppBar position="static">
            <Toolbar>
              <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
                Simple RAG - Document Q&A System
              </Typography>
              <Typography variant="body1" sx={{ mr: 2 }}>
                {user?.username}
              </Typography>
              <Typography
                variant="body2"
                sx={{ cursor: 'pointer', textDecoration: 'underline' }}
                onClick={signOut}
              >
                Sign Out
              </Typography>
            </Toolbar>
          </AppBar>

          <Container maxWidth="lg" sx={{ mt: 4 }}>
            <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
              <Tabs value={currentTab} onChange={handleTabChange} aria-label="rag system tabs">
                <Tab label="Query Documents" />
                <Tab label="Upload Documents" />
                <Tab label="Document Library" />
              </Tabs>
            </Box>

            <TabPanel value={currentTab} index={0}>
              <QueryInterface />
            </TabPanel>

            <TabPanel value={currentTab} index={1}>
              <DocumentUpload />
            </TabPanel>

            <TabPanel value={currentTab} index={2}>
              <DocumentList />
            </TabPanel>
          </Container>
        </Box>
      )}
    </Authenticator>
  )
}

export default App
