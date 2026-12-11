
import { Bookmark, Clock3, MapPin } from 'lucide-react'
import type { Job } from '../../types/job'

type JobCardProps = {
  job: Job
  isSaved: boolean
  onToggleSaved: (jobId: number) => void
}

function JobCard({ job, isSaved, onToggleSaved }: JobCardProps) {
  return (
    <article className="rounded-lg border border-slate-100 p-4 transition hover:border-indigo-200 hover:bg-slate-50/60">
      <div className="flex flex-col justify-between gap-3 sm:flex-row">
        <div>
          <h4 className="font-semibold text-slate-900">{job.title}</h4>

          <p className="mt-1 text-sm text-slate-500">{job.company}</p>

          <div className="mt-3 flex flex-wrap gap-3 text-xs text-slate-500">
            <span className="flex items-center gap-1">
              <MapPin size={14} />
              {job.location}
            </span>

            <span className="flex items-center gap-1">
              <Clock3 size={14} />
              Preview listing
            </span>
          </div>
        </div>

        <div className="flex items-center justify-between gap-4 sm:flex-col sm:items-end">
          <div className="text-right">
            <p className="text-xl font-bold text-emerald-600">
              {job.match}%
            </p>
            <p className="text-xs text-slate-500">{job.category}</p>
          </div>

          <button
            onClick={() => onToggleSaved(job.id)}
            className={`rounded-lg border p-2 transition ${
              isSaved
                ? 'border-indigo-200 bg-indigo-50 text-indigo-600'
                : 'border-slate-200 text-slate-500 hover:bg-slate-100'
            }`}
            aria-label={isSaved ? 'Remove saved job' : 'Save job'}
          >
            <Bookmark
              size={17}
              fill={isSaved ? 'currentColor' : 'none'}
            />
          </button>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {job.skills.map((skill) => (
          <span
            key={skill}
            className="rounded-md bg-slate-100 px-2.5 py-1 text-xs text-slate-600"
          >
            {skill}
          </span>
        ))}
      </div>
    </article>
  )
}

export default JobCard
