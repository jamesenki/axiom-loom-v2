import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Search, FolderKanban, Calendar, Filter } from 'lucide-react'
import axios from 'axios'
import { useAuthStore } from '../store/auth'

interface Project {
  id: string
  name: string
  description: string | null
  domain: string
  tier: string | null
  created_at: string
  source_type: string
}

const DOMAIN_COLORS: Record<string, string> = {
  automotive: 'bg-blue-100 text-blue-800',
  iot: 'bg-green-100 text-green-800',
  manufacturing: 'bg-orange-100 text-orange-800',
  universal: 'bg-gray-100 text-gray-800',
}

const TIER_COLORS: Record<string, string> = {
  platinum: 'bg-purple-100 text-purple-800',
  gold: 'bg-yellow-100 text-yellow-800',
  silver: 'bg-gray-100 text-gray-800',
  bronze: 'bg-amber-100 text-amber-800',
}

export default function ProjectsPage() {
  const { token } = useAuthStore()
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [filterDomain, setFilterDomain] = useState<string>('all')

  useEffect(() => {
    fetchProjects()
  }, [])

  const fetchProjects = async () => {
    try {
      const response = await axios.get('/api/v1/projects/', {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })
      setProjects(response.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load projects')
    } finally {
      setLoading(false)
    }
  }

  const filteredProjects = projects.filter((project) => {
    const matchesSearch =
      searchQuery === '' ||
      project.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (project.description?.toLowerCase() || '').includes(searchQuery.toLowerCase())

    const matchesDomain =
      filterDomain === 'all' || project.domain === filterDomain

    return matchesSearch && matchesDomain
  })

  return (
    <div className="px-4 sm:px-0">
      <div className="sm:flex sm:items-center sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Projects</h1>
          <p className="mt-2 text-gray-600">
            Manage your architecture generation projects
          </p>
        </div>
        <div className="mt-4 sm:mt-0">
          <Link
            to="/projects/create"
            className="inline-flex items-center rounded-md bg-indigo-600 px-3 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600"
          >
            <Plus className="h-4 w-4 mr-2" />
            New Project
          </Link>
        </div>
      </div>

      {/* Search and Filter */}
      <div className="mt-6 flex flex-col sm:flex-row gap-4">
        <div className="flex-1">
          <div className="relative">
            <div className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3">
              <Search className="h-5 w-5 text-gray-400" />
            </div>
            <input
              type="text"
              placeholder="Search projects..."
              className="block w-full rounded-md border-0 py-2 pl-10 pr-3 text-gray-900 ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
        </div>
        <div>
          <div className="relative">
            <div className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3">
              <Filter className="h-5 w-5 text-gray-400" />
            </div>
            <select
              className="block w-full rounded-md border-0 py-2 pl-10 pr-10 text-gray-900 ring-1 ring-inset ring-gray-300 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6"
              value={filterDomain}
              onChange={(e) => setFilterDomain(e.target.value)}
            >
              <option value="all">All Domains</option>
              <option value="automotive">Automotive</option>
              <option value="iot">IoT</option>
              <option value="manufacturing">Manufacturing</option>
              <option value="universal">Universal</option>
            </select>
          </div>
        </div>
      </div>

      {/* Project List */}
      {loading ? (
        <div className="mt-8 flex items-center justify-center py-12">
          <div className="text-gray-500">Loading projects...</div>
        </div>
      ) : error ? (
        <div className="mt-8 rounded-md bg-red-50 p-4">
          <p className="text-sm text-red-800">{error}</p>
        </div>
      ) : filteredProjects.length === 0 ? (
        <div className="mt-8 bg-white shadow rounded-lg p-6 text-center">
          <FolderKanban className="mx-auto h-12 w-12 text-gray-400" />
          <h3 className="mt-2 text-sm font-semibold text-gray-900">
            {searchQuery || filterDomain !== 'all' ? 'No projects found' : 'No projects yet'}
          </h3>
          <p className="mt-1 text-sm text-gray-500">
            {searchQuery || filterDomain !== 'all'
              ? 'Try adjusting your search or filters'
              : 'Get started by creating a new project'}
          </p>
          {!searchQuery && filterDomain === 'all' && (
            <div className="mt-6">
              <Link
                to="/projects/create"
                className="inline-flex items-center rounded-md bg-indigo-600 px-3 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500"
              >
                <Plus className="h-4 w-4 mr-2" />
                New Project
              </Link>
            </div>
          )}
        </div>
      ) : (
        <div className="mt-8 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {filteredProjects.map((project) => (
            <Link
              key={project.id}
              to={`/projects/${project.id}`}
              className="group relative rounded-lg border border-gray-300 bg-white p-6 shadow-sm hover:border-gray-400 hover:shadow-md transition-all"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <h3 className="text-lg font-semibold text-gray-900 group-hover:text-indigo-600 truncate">
                    {project.name}
                  </h3>
                  {project.description && (
                    <p className="mt-1 text-sm text-gray-500 line-clamp-2">
                      {project.description}
                    </p>
                  )}
                </div>
              </div>

              <div className="mt-4 flex items-center gap-2">
                <span
                  className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${
                    DOMAIN_COLORS[project.domain] || DOMAIN_COLORS.universal
                  }`}
                >
                  {project.domain}
                </span>
                {project.tier && (
                  <span
                    className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${
                      TIER_COLORS[project.tier.toLowerCase()] || TIER_COLORS.bronze
                    }`}
                  >
                    {project.tier}
                  </span>
                )}
              </div>

              <div className="mt-4 flex items-center text-xs text-gray-500">
                <Calendar className="h-4 w-4 mr-1" />
                {new Date(project.created_at).toLocaleDateString()}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
