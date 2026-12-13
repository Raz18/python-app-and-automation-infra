import AppBar from '@mui/material/AppBar'
import Container from '@mui/material/Container'
import Toolbar from '@mui/material/Toolbar'
import Typography from '@mui/material/Typography'
import SecurityIcon from '@mui/icons-material/Security'
import HomePage from './pages/HomePage'

export default function App() {
  return (
    <>
      <AppBar position="static" data-testid="app-navbar">
        <Toolbar>
          <SecurityIcon sx={{ mr: 1 }} aria-hidden />
          <Typography variant="h6" component="h1" data-testid="app-navbar-title">
            Security Log Management
          </Typography>
        </Toolbar>
      </AppBar>
      <Container component="main" sx={{ py: 4 }}>
        <HomePage />
      </Container>
    </>
  )
}
