import Alert from '@mui/material/Alert'
import AppBar from '@mui/material/AppBar'
import Button from '@mui/material/Button'
import Container from '@mui/material/Container'
import Toolbar from '@mui/material/Toolbar'
import Typography from '@mui/material/Typography'
import SecurityIcon from '@mui/icons-material/Security'
import { Link, Route, Routes, useNavigate } from 'react-router'
import { logout } from './api/users'
import { useCurrentUser } from './hooks/useCurrentUser'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import UsersPage from './pages/UsersPage'

export default function App() {
  const { user, reload } = useCurrentUser()
  const navigate = useNavigate()

  async function signOut() {
    await logout()
    await reload()
    await navigate('/login')
  }

  return (
    <>
      <AppBar position="static" data-testid="app-navbar">
        <Toolbar>
          <SecurityIcon sx={{ mr: 1 }} aria-hidden />
          <Typography variant="h6" component="h1" data-testid="app-navbar-title" sx={{ mr: 2 }}>
            Security Log Management
          </Typography>
          <Button color="inherit" component={Link} to="/">
            Home
          </Button>
          {user?.role === 'admin' && (
            <Button color="inherit" component={Link} to="/users" data-testid="app-navbar-users">
              Users
            </Button>
          )}
          <Typography data-testid="app-navbar-user" sx={{ ml: 'auto', mr: 1 }}>
            {user && `${user.username} (${user.role})`}
          </Typography>
          {user && (
            <Button color="inherit" onClick={signOut} data-testid="app-navbar-logout">
              Sign out
            </Button>
          )}
          {user === null && (
            <>
              <Button color="inherit" component={Link} to="/login" data-testid="app-navbar-login">
                Sign in
              </Button>
              <Button color="inherit" component={Link} to="/register">
                Register
              </Button>
            </>
          )}
        </Toolbar>
      </AppBar>
      <Container component="main" sx={{ py: 4 }}>
        <Routes>
          <Route path="/login" element={<LoginPage onLogin={reload} />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route
            path="/users"
            element={
              user?.role === 'admin' ? (
                <UsersPage currentUser={user} />
              ) : (
                user !== undefined && (
                  <Alert severity="warning" data-testid="users-denied">
                    Only Admins can manage users.
                  </Alert>
                )
              )
            }
          />
          <Route path="*" element={<HomePage />} />
        </Routes>
      </Container>
    </>
  )
}
