
import { Sparkles } from 'lucide-react'

type JobPreferencesProps = {
  roles: string[]
  location: string
}

function JobPreferences({
  roles,
  location,
}: JobPreferencesProps) {
  return (
    <section className="rounded-xl border border-indigo-100 bg-indigo-50/70 p-4">
      <div className="flex items-start gap-3">
        <Sparkles
          className="mt-0.5 shrink-0 text-indigo-600"
          size={20}
        />

        <div>
          <p className="text-sm font-semibold text-indigo-950">
            Your job search preferences
          </p>

          <div className="mt-2 flex flex-wrap gap-2">
            {[...roles, location].map((preference) => (
              <span
                key={preference}
                className="rounded-full bg-white px-3 py-1 text-xs font-medium text-slate-700"
              >
                {preference}
              </span>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}

export default JobPreferences
