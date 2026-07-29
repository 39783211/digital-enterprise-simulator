import { NavLink } from 'react-router-dom'
import {
  BarChart3,
  Menu,
  MessageSquare,
  PanelRightOpen,
} from 'lucide-react'

import { Logo } from '@/components/layout/Logo'
import { SettingsMenu } from '@/components/layout/SettingsMenu'
import { StatusDot } from '@/components/common/StatusDot'
import { Avatar } from '@/components/common/Avatar'
import { IconButton } from '@/components/ui/IconButton'
import { useAuth } from '@/hooks/useAuth'
import { useHealth } from '@/hooks/useHealth'

interface HeaderProps {
  onToggleSidebar: () => void
  onToggleInfoPanel: () => void
}

export function Header({
  onToggleSidebar,
  onToggleInfoPanel,
}: HeaderProps) {
  const { user } = useAuth()
  const { status } = useHealth()

  return (
    <header className="relative z-30 flex h-16 shrink-0 items-center justify-between border-b border-slate-200 bg-white/80 px-4 backdrop-blur-sm dark:border-slate-800 dark:bg-slate-950/80">

      {/* Logo */}
      <div className="flex items-center gap-3">
        <IconButton
          icon={<Menu className="size-5" />}
          label="Mostrar historial"
          onClick={onToggleSidebar}
          className="lg:hidden"
        />

        <Logo />
      </div>

      {/* Navegación principal */}
      <nav className="hidden items-center gap-8 lg:flex">
        <NavLink
          to="/"
          className={({ isActive }) =>
            `flex items-center gap-2 text-sm font-medium transition-colors ${
              isActive
                ? 'text-brand-600'
                : 'text-slate-500 hover:text-brand-600'
            }`
          }
        >
          <MessageSquare className="size-4" />
          Asistente IA
        </NavLink>

        <NavLink
          to="/dashboard"
          className={({ isActive }) =>
            `flex items-center gap-2 text-sm font-medium transition-colors ${
              isActive
                ? 'text-brand-600'
                : 'text-slate-500 hover:text-brand-600'
            }`
          }
        >
          <BarChart3 className="size-4" />
          Dashboard Ejecutivo
        </NavLink>

        <StatusDot status={status} />
      </nav>

      {/* Usuario */}
      <div className="flex items-center gap-3">
        {user && (
          <div className="hidden items-center gap-2.5 rounded-xl border border-slate-200 py-1.5 pl-1.5 pr-3 sm:flex dark:border-slate-800">
            <Avatar name={user.nombre} size="sm" />

            <div className="flex flex-col leading-tight text-left">
              <span className="text-xs font-semibold text-slate-800 dark:text-slate-100">
                {user.nombre}
              </span>

              <span className="text-[11px] text-slate-400">
                {user.rol}
              </span>
            </div>
          </div>
        )}

        <IconButton
          icon={<PanelRightOpen className="size-5" />}
          label="Mostrar panel de información"
          onClick={onToggleInfoPanel}
          className="xl:hidden"
        />

        <SettingsMenu />
      </div>
    </header>
  )
}