import { request } from './client'

export const ROLES = ['admin', 'analyst', 'viewer'] as const
export type Role = (typeof ROLES)[number]

export type User = {
  id: number
  username: string
  role: Role
  is_active: boolean
}

type Credentials = { username: string; password: string }

export const register = (credentials: Credentials) =>
  request<User>('POST', '/auth/register', credentials)
export const login = (credentials: Credentials) => request('POST', '/auth/login', credentials)
export const logout = () => request<void>('POST', '/auth/logout')
export const fetchMe = () => request<User>('GET', '/auth/me')

export const listUsers = () =>
  request<{ users: User[] }>('GET', '/users').then((body) => body.users)
export const changeRole = (id: number, role: Role) =>
  request<User>('PUT', `/users/${id}/role`, { role })
export const deactivateUser = (id: number) => request<User>('POST', `/users/${id}/deactivate`)
