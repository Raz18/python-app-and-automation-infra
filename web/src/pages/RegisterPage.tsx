import { useNavigate } from 'react-router'
import { register } from '../api/users'
import CredentialsForm from '../components/CredentialsForm'

export default function RegisterPage() {
  const navigate = useNavigate()

  return (
    <CredentialsForm
      name="register"
      title="Register"
      newPassword
      onSubmit={async (credentials) => {
        await register(credentials)
        await navigate('/login', { state: { registered: true } })
      }}
    />
  )
}
