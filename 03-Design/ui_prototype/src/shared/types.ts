import type { LucideIcon } from 'lucide-react'

export type NavItem = {
  id: string
  label: string
  path: string
  icon: LucideIcon
  badge?: number
}

export type RoleKey =
  | 'guest'
  | 'school-rep'
  | 'sales'
  | 'tour-manager'
  | 'tour-operator'
  | 'admin'

export type RoleMeta = {
  key: RoleKey
  label: string
  tagline: string
  screenCount: number
  homePath: string
  icon: LucideIcon
}
