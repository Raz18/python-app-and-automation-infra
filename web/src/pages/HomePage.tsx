import { useEffect, useState } from 'react'
import Alert from '@mui/material/Alert'
import Card from '@mui/material/Card'
import CardContent from '@mui/material/CardContent'
import Chip from '@mui/material/Chip'
import CircularProgress from '@mui/material/CircularProgress'
import Stack from '@mui/material/Stack'
import Typography from '@mui/material/Typography'
import { fetchHealth, type Health } from '../api/health'

type State =
  | { kind: 'loading' }
  | { kind: 'loaded'; health: Health }
  | { kind: 'unreachable' }

export default function HomePage() {
  const [state, setState] = useState<State>({ kind: 'loading' })

  useEffect(() => {
    let cancelled = false
    fetchHealth()
      .then((health) => !cancelled && setState({ kind: 'loaded', health }))
      .catch(() => !cancelled && setState({ kind: 'unreachable' }))
    return () => {
      cancelled = true
    }
  }, [])

  return (
    <Card data-testid="home-health-card" sx={{ maxWidth: 420 }}>
      <CardContent>
        <Typography variant="h6" component="h2" gutterBottom>
          System status
        </Typography>

        {state.kind === 'loading' && (
          <CircularProgress size={24} data-testid="home-health-loading" aria-label="Checking system status" />
        )}

        {state.kind === 'unreachable' && (
          <Alert severity="error" data-testid="home-health-error">
            The server could not be reached.
          </Alert>
        )}

        {state.kind === 'loaded' && (
          <Stack spacing={1.5}>
            <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
              <Typography>Service</Typography>
              <Chip
                data-testid="home-health-status"
                label={state.health.status}
                color={state.health.status === 'ok' ? 'success' : 'warning'}
                size="small"
              />
            </Stack>
            <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
              <Typography>Database</Typography>
              <Chip
                data-testid="home-health-database"
                label={state.health.database}
                color={state.health.database === 'up' ? 'success' : 'error'}
                size="small"
              />
            </Stack>
            <Typography variant="body2" color="text.secondary" data-testid="home-health-version">
              Server version {state.health.version}
            </Typography>
          </Stack>
        )}
      </CardContent>
    </Card>
  )
}
