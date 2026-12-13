export type Health = {
  status: 'ok' | 'degraded'
  database: 'up' | 'down'
  version: string
}

// The server answers 503 with the same body shape when it is degraded,
// so both 200 and 503 are read as a Health value.
export async function fetchHealth(): Promise<Health> {
  const response = await fetch('/api/v1/health')
  if (response.status !== 200 && response.status !== 503) {
    throw new Error(`Unexpected response ${response.status} from the health check`)
  }
  return (await response.json()) as Health
}
