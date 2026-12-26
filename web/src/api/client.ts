export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

// Shared by requests that find the access token expired at the same moment,
// because a refresh token works only once.
let refreshing: Promise<Response> | null = null

function refreshTokens(): Promise<Response> {
  refreshing ??= send('POST', '/auth/refresh', {}).finally(() => {
    refreshing = null
  })
  return refreshing
}

function send(method: string, path: string, body?: object): Promise<Response> {
  return fetch(`/api/v1${path}`, {
    method,
    headers: body && { 'Content-Type': 'application/json' },
    body: body && JSON.stringify(body),
  })
}

// The tokens live in HttpOnly cookies, so the browser sends them by itself.
export async function request<T>(method: string, path: string, body?: object): Promise<T> {
  let response = await send(method, path, body)
  if (response.status === 401 && path !== '/auth/login') {
    // Retried even if the refresh fails: another tab may have just refreshed.
    await refreshTokens()
    response = await send(method, path, body)
  }
  if (!response.ok) {
    const error = (await response.json().catch(() => ({}))) as { message?: string }
    throw new ApiError(response.status, error.message ?? 'Something went wrong. Try again.')
  }
  return (response.status === 204 ? undefined : await response.json()) as T
}
