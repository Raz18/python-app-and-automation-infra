import { useCallback, useEffect, useState } from 'react'
import { fetchMe, type User } from '../api/users'

// undefined while loading, null when nobody is signed in.
export function useCurrentUser() {
  const [user, setUser] = useState<User | null>()

  const reload = useCallback(
    () =>
      fetchMe()
        .then(setUser)
        .catch(() => setUser(null)),
    [],
  )

  useEffect(() => {
    void reload()
  }, [reload])

  return { user, reload }
}
