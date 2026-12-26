import Alert from '@mui/material/Alert'
import { useLocation, useNavigate } from 'react-router'
import { login } from '../api/users'
import CredentialsForm from '../components/CredentialsForm'

export default function LoginPage({ onLogin }: { onLogin: () => Promise<void> }) {
  const navigate = useNavigate()
  const registered = (useLocation().state as { registered?: boolean } | null)?.registered

  return (
    <CredentialsForm
      name="login"
      title="Sign in"
      notice={
        registered && (
          <Alert severity="success" data-testid="login-registered">
            You are registered. Sign in to continue.
          </Alert>
        )
      }
      onSubmit={async (credentials) => {
        await login(credentials)
        await onLogin()
        await navigate('/')
      }}
    />
  )
}
