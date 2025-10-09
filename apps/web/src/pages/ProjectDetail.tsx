import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import axios from 'axios'
import { useAuthStore } from '../store/auth'
import WorkflowProgress from '../components/WorkflowProgress'
import ArtifactViewer from '../components/ArtifactViewer'
import { ArrowLeft, Calendar, GitBranch, Package } from 'lucide-react'

interface Project {
  id: string
  name: string
  description: string | null
  source_type: string
  source_url: string | null
  requirements: string
  domain: string
  tier: string | null
  tier_score: any
  repository_url: string | null
  created_at: string
  updated_at: string | null
}

const TIER_COLORS: Record<string, string> = {
  platinum: 'bg-purple-100 text-purple-800 border-purple-200',
  gold: 'bg-yellow-100 text-yellow-800 border-yellow-200',
  silver: 'bg-gray-100 text-gray-800 border-gray-200',
  bronze: 'bg-amber-100 text-amber-800 border-amber-200',
}

const TIER_EMOJIS: Record<string, string> = {
  platinum: '💎',
  gold: '🥇',
  silver: '🥈',
  bronze: '🥉',
}

export default function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { token } = useAuthStore()
  const [project, setProject] = useState<Project | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (id) {
      fetchProject()
    }
  }, [id])

  const fetchProject = async () => {
    try {
      const response = await axios.get(`/api/v1/projects/${id}`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })
      setProject(response.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load project')
    } finally {
      setLoading(false)
    }
  }

  if (!id) {
    return <div>Project not found</div>
  }

  if (loading) {
    return (
      <div className="px-4 sm:px-0">
        <div className="flex items-center justify-center py-12">
          <div className="text-gray-500">Loading project...</div>
        </div>
      </div>
    )
  }

  if (error || !project) {
    return (
      <div className="px-4 sm:px-0">
        <div className="rounded-md bg-red-50 p-4">
          <p className="text-sm text-red-800">{error || 'Project not found'}</p>
        </div>
      </div>
    )
  }

  return (
    <div className="px-4 sm:px-0">
      {/* Breadcrumb */}
      <nav className="flex" aria-label="Breadcrumb">
        <ol className="flex items-center space-x-2">
          <li>
            <Link
              to="/projects"
              className="flex items-center text-sm text-gray-500 hover:text-gray-700"
            >
              <ArrowLeft className="h-4 w-4 mr-1" />
              Projects
            </Link>
          </li>
          <li className="flex items-center">
            <span className="mx-2 text-gray-400">/</span>
            <span className="text-sm text-gray-900">{project.name}</span>
          </li>
        </ol>
      </nav>

      {/* Project Header */}
      <div className="mt-4">
        <div className="sm:flex sm:items-center sm:justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{project.name}</h1>
            {project.description && (
              <p className="mt-2 text-gray-600">{project.description}</p>
            )}
          </div>
          {project.tier && (
            <div className="mt-4 sm:mt-0">
              <div
                className={`inline-flex items-center gap-2 rounded-lg border-2 px-4 py-2 text-lg font-semibold ${
                  TIER_COLORS[project.tier.toLowerCase()] || TIER_COLORS.bronze
                }`}
              >
                <span className="text-2xl">
                  {TIER_EMOJIS[project.tier.toLowerCase()] || '🏆'}
                </span>
                <span className="uppercase">{project.tier}</span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Project Info */}
      <div className="mt-8 bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h2 className="text-lg font-semibold text-gray-900">Project Information</h2>
          <dl className="mt-4 grid grid-cols-1 gap-x-6 gap-y-4 sm:grid-cols-2 lg:grid-cols-3">
            <div>
              <dt className="text-sm font-medium text-gray-500">Domain</dt>
              <dd className="mt-1">
                <span className="inline-flex items-center rounded-full bg-blue-100 px-2.5 py-0.5 text-xs font-medium text-blue-800">
                  {project.domain}
                </span>
              </dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-gray-500">Source Type</dt>
              <dd className="mt-1 text-sm text-gray-900 capitalize">{project.source_type}</dd>
            </div>
            {project.source_url && (
              <div>
                <dt className="text-sm font-medium text-gray-500">Source URL</dt>
                <dd className="mt-1 text-sm">
                  <a
                    href={project.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-indigo-600 hover:text-indigo-500"
                  >
                    {project.source_url}
                  </a>
                </dd>
              </div>
            )}
            {project.repository_url && (
              <div>
                <dt className="text-sm font-medium text-gray-500 flex items-center">
                  <GitBranch className="h-4 w-4 mr-1" />
                  Generated Repository
                </dt>
                <dd className="mt-1 text-sm">
                  <a
                    href={project.repository_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-indigo-600 hover:text-indigo-500"
                  >
                    {project.repository_url}
                  </a>
                </dd>
              </div>
            )}
            <div>
              <dt className="text-sm font-medium text-gray-500 flex items-center">
                <Calendar className="h-4 w-4 mr-1" />
                Created
              </dt>
              <dd className="mt-1 text-sm text-gray-900">
                {new Date(project.created_at).toLocaleString()}
              </dd>
            </div>
          </dl>

          {/* Requirements */}
          <div className="mt-6 border-t border-gray-200 pt-6">
            <h3 className="text-sm font-medium text-gray-900">Requirements</h3>
            <div className="mt-2 text-sm text-gray-700 whitespace-pre-wrap bg-gray-50 p-4 rounded border border-gray-200">
              {project.requirements}
            </div>
          </div>

          {/* Tier Score Breakdown */}
          {project.tier_score && (
            <div className="mt-6 border-t border-gray-200 pt-6">
              <h3 className="text-sm font-medium text-gray-900 mb-4">Quality Score Breakdown</h3>
              <div className="grid grid-cols-2 sm:grid-cols-5 gap-4">
                {Object.entries(project.tier_score).map(([key, value]) => (
                  <div key={key} className="text-center">
                    <div className="text-2xl font-bold text-indigo-600">{value as number}</div>
                    <div className="text-xs text-gray-500 capitalize">{key.replace('_', ' ')}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Workflow Progress */}
      <div className="mt-8">
        <WorkflowProgress workflowId={id} />
      </div>

      {/* Artifacts */}
      <div className="mt-8">
        <ArtifactViewer projectId={id} />
      </div>
    </div>
  )
}
