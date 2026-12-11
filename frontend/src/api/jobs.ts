import apiClient from './client'
import type { Job } from '../types/job'

export type JobRecommendationItem = {
  ranking_position: number
  job_id: number
  title: string
  company: string
  location: string | null
  source: string
  job_url: string
  description: string | null
  experience: string | null
  salary: string | null
  status: string
  job_created_at: string | null
  match_id: number
  match_percentage: number
  match_category: string
  matched_skills: string[]
  missing_skills: string[]
  required_experience: number | null
  candidate_experience: number | null
  experience_gap: number | null
  score_breakdown: Record<string, number> | null
  recommendation: string | null
  location_type: string
}

export type JobRecommendationResponse = {
  total: number
  skip: number
  limit: number
  items: JobRecommendationItem[]
}

export type RecommendedJobsParams = {
  user_id: number
  resume_id: number
  min_match?: number
  skip?: number
  limit?: number
}

export async function getRecommendedJobs(
  params: RecommendedJobsParams,
  signal?: AbortSignal,
): Promise<JobRecommendationResponse> {
  const response = await apiClient.get<JobRecommendationResponse>(
    '/api/jobs/recommended',
    {
      params,
      signal,
    },
  )

  return response.data
}

export function mapRecommendationToJob(
  item: JobRecommendationItem,
): Job {
  return {
    id: item.job_id,
    title: item.title,
    company: item.company,
    location: item.location ?? 'Location not specified',
    match: item.match_percentage,
    category: `${item.match_category} match`,
    skills: item.matched_skills,
  }
}
