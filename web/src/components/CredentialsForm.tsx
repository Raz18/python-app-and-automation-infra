import { useState, type ReactNode, type SubmitEvent } from 'react'
import Alert from '@mui/material/Alert'
import Button from '@mui/material/Button'
import Stack from '@mui/material/Stack'
import TextField from '@mui/material/TextField'
import Typography from '@mui/material/Typography'
import { ApiError } from '../api/client'

type Props = {
  name: 'login' | 'register'
  title: string
  notice?: ReactNode
  newPassword?: boolean
  onSubmit: (credentials: { username: string; password: string }) => Promise<void>
}

export default function CredentialsForm({ name, title, notice, newPassword, onSubmit }: Props) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event: SubmitEvent) {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      await onSubmit({ username, password })
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : 'The server could not be reached.')
      setBusy(false)
    }
  }

  return (
    <Stack component="form" spacing={2} sx={{ maxWidth: 420 }} onSubmit={submit}>
      <Typography variant="h5" component="h2">
        {title}
      </Typography>
      {notice}
      {error && (
        <Alert severity="error" data-testid={`${name}-error`}>
          {error}
        </Alert>
      )}
      <TextField
        label="Username"
        autoComplete="username"
        required
        value={username}
        onChange={(event) => setUsername(event.target.value)}
        slotProps={{
          htmlInput: {
            'data-testid': `${name}-username`,
            minLength: 3,
            maxLength: 64,
            pattern: '[A-Za-z0-9._\\-]+',
            title: 'Letters, digits, dots, hyphens and underscores',
          },
        }}
      />
      <TextField
        label="Password"
        type="password"
        autoComplete={newPassword ? 'new-password' : 'current-password'}
        helperText={newPassword && 'At least 8 characters'}
        required
        value={password}
        onChange={(event) => setPassword(event.target.value)}
        slotProps={{
          htmlInput: {
            'data-testid': `${name}-password`,
            minLength: newPassword ? 8 : undefined,
            maxLength: 128,
          },
        }}
      />
      <Button type="submit" variant="contained" disabled={busy} data-testid={`${name}-submit`}>
        {title}
      </Button>
    </Stack>
  )
}
