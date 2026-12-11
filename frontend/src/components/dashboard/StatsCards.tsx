
import {
  BriefcaseBusiness,
  Sparkles,
  Send,
  ArrowUpRight,
} from 'lucide-react'

type StatItem = {
  label: string
  value: string | number
  note: string
}

type StatsCardsProps = {
  stats: StatItem[]
}

const icons = [
  BriefcaseBusiness,
  Sparkles,
  Send,
  ArrowUpRight,
]

function StatsCards({ stats }: StatsCardsProps) {
  return (
    <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {stats.map((metric, index) => {
        const Icon = icons[index % icons.length]

        return (
          <div
            key={metric.label}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
          >
            <div className="flex items-center justify-between">
              <p className="text-sm font-medium text-slate-500">
                {metric.label}
              </p>

              <div className="rounded-lg bg-indigo-50 p-2 text-indigo-600">
                <Icon size={19} />
              </div>
            </div>

            <p className="mt-4 text-3xl font-bold">
              {metric.value}
            </p>

            <p className="mt-1 text-xs text-slate-400">
              {metric.note}
            </p>
          </div>
        )
      })}
    </section>
  )
}

export default StatsCards
