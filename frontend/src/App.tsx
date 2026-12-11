import { useEffect, useMemo, useState } from 'react'
import axios from 'axios'

import {
  Settings,
  FileUser,
  Send,
  Sparkles,
  SlidersHorizontal,
  RefreshCw,
} from 'lucide-react'

import Sidebar from './components/layout/Sidebar'
import Header from './components/layout/Header'
import JobCard from './components/jobs/JobCard'
import StatsCards from './components/dashboard/StatsCards'
import JobPreferences from './components/dashboard/JobPreferences'
import ProfileCard from './components/dashboard/ProfileCard'

import {
  getRecommendedJobs,
  mapRecommendationToJob,
} from './api/jobs'

import type { Job } from './types/job'

const USER_ID = 1
const RESUME_ID = 2

const dashboardStats = [
  {
    label: 'Recommended Jobs',
    value: '—',
    note: 'Matching jobs from your profile',
  },
  {
    label: 'Strong Matches',
    value: '—',
    note: 'Match score 80–100%',
  },
  {
    label: 'Applications',
    value: '—',
    note: 'Your application activity',
  },
  {
    label: 'Interviews',
    value: '—',
    note: 'Interview progress',
  },
]

function App() {
  const [activePage, setActivePage] = useState('Dashboard')
  const [search, setSearch] = useState('')
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const [jobs, setJobs] = useState<Job[]>([])
  const [totalJobs, setTotalJobs] = useState(0)

  const [savedJobs, setSavedJobs] = useState<number[]>([])

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Fetch recommended jobs from FastAPI.
  useEffect(() => {
    const controller = new AbortController()

    const fetchJobs = async () => {
      try {
        setLoading(true)
        setError(null)

        const response = await getRecommendedJobs(
          {
            user_id: USER_ID,
            resume_id: RESUME_ID,
            min_match: 65,
            skip: 0,
            limit: 20,
          },
          controller.signal,
        )

        const mappedJobs = response.items.map(mapRecommendationToJob)

        setJobs(mappedJobs)
        setTotalJobs(response.total)
      } catch (err) {
        if (controller.signal.aborted) {
          return
        }

        if (axios.isAxiosError(err)) {
          if (err.response) {
            setError(
              `API error (${err.response.status}): ${
                typeof err.response.data?.detail === 'string'
                  ? err.response.data.detail
                  : 'Unable to fetch recommended jobs.'
              }`,
            )
          } else if (err.request) {
            setError(
              'Unable to connect to the backend. Please check whether FastAPI is running.',
            )
          } else {
            setError(err.message || 'Something went wrong.')
          }
        } else {
          setError('An unexpected error occurred while loading jobs.')
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }

    fetchJobs()

    return () => {
      controller.abort()
    }
  }, [])

  // Search across live API results.
  const filteredJobs = useMemo(() => {
    const query = search.toLowerCase().trim()

    if (!query) {
      return jobs
    }

    return jobs.filter((job) =>
      [job.title, job.company, job.location, ...job.skills]
        .join(' ')
        .toLowerCase()
        .includes(query),
    )
  }, [jobs, search])

  const toggleSaved = (jobId: number) => {
    setSavedJobs((current) =>
      current.includes(jobId)
        ? current.filter((id) => id !== jobId)
        : [...current, jobId],
    )
  }

  const handleSearch = (value: string) => {
    setSearch(value)

    if (value.trim()) {
      setActivePage('Recommended Jobs')
    }
  }

  const handleNavigation = (page: string) => {
    setActivePage(page)
    setSidebarOpen(false)
  }

  const stats = [
    {
      ...dashboardStats[0],
      value: totalJobs,
    },
    {
      ...dashboardStats[1],
      value: jobs.filter((job) => job.match >= 80).length,
      note: 'Strong matches in loaded results',
    },
    dashboardStats[2],
    dashboardStats[3],
  ]

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Sidebar
        activePage={activePage}
        isOpen={sidebarOpen}
        onNavigate={handleNavigation}
        onClose={() => setSidebarOpen(false)}
      />

      <main className="min-h-screen lg:ml-64">
        <Header
          activePage={activePage}
          search={search}
          onSearchChange={handleSearch}
          onMenuClick={() => setSidebarOpen(true)}
        />

        <div className="mx-auto max-w-7xl space-y-7 p-5 sm:p-8">
          {activePage === 'Dashboard' ||
          activePage === 'Recommended Jobs' ? (
            <>
              <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
                <div>
                  <div className="flex items-center gap-2">
                    <h2 className="text-2xl font-bold tracking-tight">
                      {activePage === 'Dashboard'
                        ? 'Welcome back, Hari'
                        : 'Recommended Jobs'}
                    </h2>

                    <Sparkles size={21} className="text-indigo-500" />
                  </div>

                  <p className="mt-1 text-sm text-slate-500">
                    {activePage === 'Dashboard'
                      ? 'Here is an overview of your job search.'
                      : 'Opportunities ranked by your resume match score.'}
                  </p>
                </div>

                <button
                  onClick={() => setActivePage('Recommended Jobs')}
                  className="flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
                >
                  <SlidersHorizontal size={17} />
                  Explore jobs
                </button>
              </section>

              <JobPreferences
                roles={[
                  'Python Developer',
                  'React Developer',
                  'Full Stack Developer',
                ]}
                location="Hyderabad + Remote India"
              />

              {activePage === 'Dashboard' && (
                <StatsCards stats={stats} />
              )}

              <section className="grid gap-6 xl:grid-cols-3">
                <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm xl:col-span-2">
                  <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <h3 className="font-bold">
                        Recommended opportunities
                      </h3>

                      <p className="mt-1 text-xs text-slate-500">
                        Live recommendations from your FastAPI backend
                      </p>
                    </div>

                    <button
                      onClick={() =>
                        setActivePage('Recommended Jobs')
                      }
                      className="text-sm font-semibold text-indigo-600 hover:text-indigo-800"
                    >
                      View all
                    </button>
                  </div>

                  <div className="space-y-4">
                    {loading && (
                      <div className="flex items-center justify-center gap-3 py-12 text-sm text-slate-500">
                        <RefreshCw
                          size={18}
                          className="animate-spin text-indigo-600"
                        />
                        Loading recommended jobs...
                      </div>
                    )}

                    {!loading && error && (
                      <div className="rounded-lg border border-red-200 bg-red-50 p-5 text-center">
                        <p className="text-sm font-medium text-red-700">
                          {error}
                        </p>

                        <button
                          onClick={() => window.location.reload()}
                          className="mt-3 rounded-lg bg-red-600 px-4 py-2 text-sm font-semibold text-white hover:bg-red-700"
                        >
                          Retry
                        </button>
                      </div>
                    )}

                    {!loading &&
                      !error &&
                      filteredJobs.map((job) => (
                        <JobCard
                          key={job.id}
                          job={job}
                          isSaved={savedJobs.includes(job.id)}
                          onToggleSaved={toggleSaved}
                        />
                      ))}

                    {!loading &&
                      !error &&
                      filteredJobs.length === 0 && (
                        <p className="py-8 text-center text-sm text-slate-500">
                          {search
                            ? 'No jobs match your search.'
                            : 'No recommended jobs found. Try refreshing your job discovery data.'}
                        </p>
                      )}
                  </div>
                </div>

                <div className="space-y-6">
                  <ProfileCard
                    experience="4 years"
                    skills={[
                      'Python',
                      'React',
                      'Django',
                      'FastAPI',
                    ]}
                    location="Hyderabad / Remote India"
                    onEdit={() => setActivePage('Settings')}
                  />

                  <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
                    <h3 className="font-bold">Match score guide</h3>

                    <p className="mt-1 text-xs text-slate-500">
                      Our ranking categories
                    </p>

                    <div className="mt-4 space-y-3">
                      {[
                        ['Strong', '80–100%', 'bg-emerald-500'],
                        ['Good', '65–79%', 'bg-blue-500'],
                        ['Moderate', '50–64%', 'bg-amber-500'],
                        ['Low', 'Below 50%', 'bg-slate-400'],
                      ].map(([label, range, color]) => (
                        <div
                          key={label}
                          className="flex items-center justify-between text-sm"
                        >
                          <span className="flex items-center gap-2 text-slate-600">
                            <span
                              className={`h-2.5 w-2.5 rounded-full ${color}`}
                            />
                            {label}
                          </span>

                          <span className="text-xs text-slate-500">
                            {range}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </section>
            </>
          ) : (
            <section className="rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
              <div className="mx-auto max-w-lg py-10 text-center">
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
                  {activePage === 'My Resume' ? (
                    <FileUser size={26} />
                  ) : activePage === 'Applications' ? (
                    <Send size={26} />
                  ) : (
                    <Settings size={26} />
                  )}
                </div>

                <h3 className="mt-5 text-xl font-bold">
                  {activePage}
                </h3>

                <p className="mt-2 text-sm leading-6 text-slate-500">
                  This section will be implemented next and connected to
                  your FastAPI backend.
                </p>

                <button
                  onClick={() => setActivePage('Dashboard')}
                  className="mt-6 rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700"
                >
                  Back to dashboard
                </button>
              </div>
            </section>
          )}

          <footer className="border-t border-slate-200 pt-5 text-center text-xs text-slate-400">
            CareerPilot · AI-powered job discovery and matching
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App