import { useState, type ReactNode } from 'react'
import { Header } from '@/components/layout/Header'
import { Sidebar } from '@/components/layout/Sidebar'
import { InfoPanel } from '@/components/layout/InfoPanel'

export function AppShell({ children }: { children: ReactNode }) {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false)
  const [isInfoOpen, setIsInfoOpen] = useState(false)

  return (
    <div className="flex h-svh flex-col bg-slate-100 dark:bg-slate-950">
      <Header
        onToggleSidebar={() => setIsSidebarOpen((prev) => !prev)}
        onToggleInfoPanel={() => setIsInfoOpen((prev) => !prev)}
      />

      <div className="flex min-h-0 flex-1">
        <Sidebar isOpen={isSidebarOpen} onClose={() => setIsSidebarOpen(false)} />

        <main className="flex min-w-0 flex-1 flex-col">{children}</main>

        <InfoPanel isOpen={isInfoOpen} onClose={() => setIsInfoOpen(false)} />
      </div>
    </div>
  )
}
