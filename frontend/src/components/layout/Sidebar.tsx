import {
  LayoutDashboard,
  BriefcaseBusiness,
  FileUser,
  Send,
  Settings,
  Sparkles,
  X,
} from 'lucide-react'

type SidebarProps = {
  activePage: string
  isOpen: boolean
  onNavigate: (page: string) => void
  onClose: () => void
}

const navigation = [
  { label: 'Dashboard', icon: LayoutDashboard },
  { label: 'Recommended Jobs', icon: BriefcaseBusiness },
  { label: 'My Resume', icon: FileUser },
  { label: 'Applications', icon: Send },
  { label: 'Settings', icon: Settings },
]

function Sidebar({
  activePage,
  isOpen,
  onNavigate,
  onClose,
}: SidebarProps) {
  return (
    <>
      {isOpen && (
        <button
          className="fixed inset-0 z-30 bg-slate-950/40 lg:hidden"
          aria-label="Close navigation"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col bg-slate-950 text-white transition-transform lg:translate-x-0 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex h-20 items-center justify-between border-b border-white/10 px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-500">
              <BriefcaseBusiness size={21} />
            </div>

            <div>
              <h1 className="text-base font-bold">CareerPilot</h1>
              <p className="text-xs text-slate-400">
                AI Job Hunting Agent
              </p>
            </div>
          </div>

          <button
            className="lg:hidden"
            onClick={onClose}
            aria-label="Close sidebar"
          >
            <X size={20} />
          </button>
        </div>

        <div className="px-4 py-7">
          <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
            Workspace
          </p>

          <nav className="space-y-1">
            {navigation.map((item) => {
              const Icon = item.icon
              const active = activePage === item.label

              return (
                <button
                  key={item.label}
                  onClick={() => onNavigate(item.label)}
                  className={`flex w-full items-center gap-3 rounded-lg px-3 py-3 text-sm font-medium transition ${
                    active
                      ? 'bg-indigo-500 text-white'
                      : 'text-slate-400 hover:bg-white/5 hover:text-white'
                  }`}
                >
                  <Icon size={19} />
                  {item.label}
                </button>
              )
            })}
          </nav>
        </div>

        <div className="mt-auto border-t border-white/10 p-5">
          <div className="rounded-xl bg-white/5 p-4">
            <div className="mb-2 flex items-center gap-2 text-indigo-300">
              <Sparkles size={17} />
              <span className="text-sm font-semibold">
                AI Assistant
              </span>
            </div>

            <p className="text-xs leading-5 text-slate-400">
              Your job search assistant will help identify opportunities
              that match your experience.
            </p>
          </div>

          <div className="mt-5 flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-500 text-sm font-bold">
              HK
            </div>

            <div>
              <p className="text-sm font-medium">Hari Krishna</p>
              <p className="text-xs text-slate-400">Job Seeker</p>
            </div>
          </div>
        </div>
      </aside>
    </>
  )
}

export default Sidebar
