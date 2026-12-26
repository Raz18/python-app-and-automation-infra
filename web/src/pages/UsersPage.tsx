import { useEffect, useState } from 'react'
import Alert from '@mui/material/Alert'
import Button from '@mui/material/Button'
import Chip from '@mui/material/Chip'
import Dialog from '@mui/material/Dialog'
import DialogActions from '@mui/material/DialogActions'
import DialogTitle from '@mui/material/DialogTitle'
import MenuItem from '@mui/material/MenuItem'
import Select from '@mui/material/Select'
import Table from '@mui/material/Table'
import TableBody from '@mui/material/TableBody'
import TableCell from '@mui/material/TableCell'
import TableHead from '@mui/material/TableHead'
import TableRow from '@mui/material/TableRow'
import Typography from '@mui/material/Typography'
import { changeRole, deactivateUser, listUsers, ROLES, type User } from '../api/users'

export default function UsersPage({ currentUser }: { currentUser: User }) {
  const [users, setUsers] = useState<User[]>([])
  const [error, setError] = useState('')
  const [deactivating, setDeactivating] = useState<User | null>(null)

  const showError = (reason: Error) => setError(reason.message)

  useEffect(() => {
    listUsers().then(setUsers).catch(showError)
  }, [])

  function apply(change: Promise<User>) {
    setError('')
    change
      .then((changed) =>
        setUsers((current) => current.map((user) => (user.id === changed.id ? changed : user))),
      )
      .catch(showError)
  }

  return (
    <>
      <Typography variant="h5" component="h2" gutterBottom>
        Users
      </Typography>
      {error && (
        <Alert severity="error" data-testid="users-error">
          {error}
        </Alert>
      )}
      <Table data-testid="users-table">
        <TableHead>
          <TableRow>
            <TableCell>Username</TableCell>
            <TableCell>Role</TableCell>
            <TableCell>Status</TableCell>
            <TableCell />
          </TableRow>
        </TableHead>
        <TableBody>
          {users.map((user) => (
            <TableRow key={user.id} data-testid={`users-row-${user.username}`}>
              <TableCell>{user.username}</TableCell>
              <TableCell>
                <Select
                  size="small"
                  value={user.role}
                  disabled={user.id === currentUser.id}
                  data-testid="users-role"
                  aria-label={`Role of ${user.username}`}
                  onChange={(event) => apply(changeRole(user.id, event.target.value))}
                >
                  {ROLES.map((role) => (
                    <MenuItem key={role} value={role} data-testid={`users-role-${role}`}>
                      {role}
                    </MenuItem>
                  ))}
                </Select>
              </TableCell>
              <TableCell>
                <Chip
                  size="small"
                  label={user.is_active ? 'active' : 'deactivated'}
                  color={user.is_active ? 'success' : 'default'}
                  data-testid="users-status"
                />
              </TableCell>
              <TableCell>
                {user.is_active && user.id !== currentUser.id && (
                  <Button
                    color="error"
                    data-testid="users-deactivate"
                    onClick={() => setDeactivating(user)}
                  >
                    Deactivate
                  </Button>
                )}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
      {deactivating && (
        <Dialog open onClose={() => setDeactivating(null)}>
          <DialogTitle>Deactivate {deactivating.username}?</DialogTitle>
          <DialogActions>
            <Button onClick={() => setDeactivating(null)}>Cancel</Button>
            <Button
              color="error"
              data-testid="users-deactivate-confirm"
              onClick={() => {
                apply(deactivateUser(deactivating.id))
                setDeactivating(null)
              }}
            >
              Deactivate
            </Button>
          </DialogActions>
        </Dialog>
      )}
    </>
  )
}
