import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { useAuthStore } from '../store/auth'

const DOMAINS = [
  { value: 'automotive', label: 'Automotive', description: 'Vehicle systems, SOVD standards, fleet management' },
  { value: 'iot', label: 'IoT', description: 'Sensor networks, edge computing, real-time data' },
  { value: 'manufacturing', label: 'Manufacturing', description: 'MES, production control, quality management' },
  { value: 'universal', label: 'Universal', description: 'General-purpose applications' },
]

const SOURCE_TYPES = [
  { value: 'greenfield', label: 'Greenfield', description: 'Start a new project from scratch' },
  { value: 'github', label: 'GitHub', description: 'Analyze and enhance an existing repository' },
]

export default function ProjectCreatePage() {
  const { token } = useAuthStore()
  const navigate = useNavigate()

  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [sourceType, setSourceType] = useState('greenfield')
  const [sourceUrl, setSourceUrl] = useState('')
  const [requirements, setRequirements] = useState('')
  const [domain, setDomain] = useState('universal')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      // Create project
      const projectResponse = await axios.post(
        '/api/v1/projects/',
        {
          name,
          description: description || null,
          source_type: sourceType,
          source_url: sourceType === 'github' ? sourceUrl : null,
          requirements,
          domain,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      )

      const projectId = projectResponse.data.id

      // Start workflow
      await axios.post(
        `/api/v1/workflows/start/${projectId}`,
        {},
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      )

      // Navigate to project detail page
      navigate(`/projects/${projectId}`)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create project')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="px-4 sm:px-0">
      <div className="md:flex md:items-center md:justify-between">
        <div className="min-w-0 flex-1">
          <h2 className="text-2xl font-bold leading-7 text-gray-900 sm:truncate sm:text-3xl sm:tracking-tight">
            Create New Project
          </h2>
          <p className="mt-1 text-sm text-gray-500">
            Generate a complete architecture package with AI agents
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="mt-8 space-y-8">
        {error && (
          <div className="rounded-md bg-red-50 p-4">
            <p className="text-sm text-red-800">{error}</p>
          </div>
        )}

        {/* Basic Information */}
        <div className="bg-white shadow sm:rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-base font-semibold leading-6 text-gray-900">
              Basic Information
            </h3>
            <div className="mt-6 grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-6">
              <div className="sm:col-span-4">
                <label htmlFor="name" className="block text-sm font-medium leading-6 text-gray-900">
                  Project Name *
                </label>
                <input
                  type="text"
                  name="name"
                  id="name"
                  required
                  className="mt-2 block w-full rounded-md border-0 py-1.5 text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6 px-3"
                  placeholder="my-awesome-project"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                />
              </div>

              <div className="sm:col-span-6">
                <label htmlFor="description" className="block text-sm font-medium leading-6 text-gray-900">
                  Description (optional)
                </label>
                <input
                  type="text"
                  name="description"
                  id="description"
                  className="mt-2 block w-full rounded-md border-0 py-1.5 text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6 px-3"
                  placeholder="A brief description of your project"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                />
              </div>
            </div>
          </div>
        </div>

        {/* Source Type */}
        <div className="bg-white shadow sm:rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-base font-semibold leading-6 text-gray-900">
              Source Type *
            </h3>
            <div className="mt-4 space-y-4">
              {SOURCE_TYPES.map((type) => (
                <div key={type.value} className="flex items-start">
                  <div className="flex h-6 items-center">
                    <input
                      id={type.value}
                      name="source-type"
                      type="radio"
                      checked={sourceType === type.value}
                      onChange={() => setSourceType(type.value)}
                      className="h-4 w-4 border-gray-300 text-indigo-600 focus:ring-indigo-600"
                    />
                  </div>
                  <div className="ml-3 text-sm leading-6">
                    <label htmlFor={type.value} className="font-medium text-gray-900">
                      {type.label}
                    </label>
                    <p className="text-gray-500">{type.description}</p>
                  </div>
                </div>
              ))}
            </div>

            {sourceType === 'github' && (
              <div className="mt-4">
                <label htmlFor="sourceUrl" className="block text-sm font-medium leading-6 text-gray-900">
                  GitHub Repository URL *
                </label>
                <input
                  type="url"
                  name="sourceUrl"
                  id="sourceUrl"
                  required={sourceType === 'github'}
                  className="mt-2 block w-full rounded-md border-0 py-1.5 text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6 px-3"
                  placeholder="https://github.com/username/repo"
                  value={sourceUrl}
                  onChange={(e) => setSourceUrl(e.target.value)}
                />
              </div>
            )}
          </div>
        </div>

        {/* Domain */}
        <div className="bg-white shadow sm:rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-base font-semibold leading-6 text-gray-900">
              Domain *
            </h3>
            <p className="mt-1 text-sm text-gray-500">
              Select the domain that best matches your project
            </p>
            <div className="mt-4 space-y-4">
              {DOMAINS.map((d) => (
                <div key={d.value} className="flex items-start">
                  <div className="flex h-6 items-center">
                    <input
                      id={d.value}
                      name="domain"
                      type="radio"
                      checked={domain === d.value}
                      onChange={() => setDomain(d.value)}
                      className="h-4 w-4 border-gray-300 text-indigo-600 focus:ring-indigo-600"
                    />
                  </div>
                  <div className="ml-3 text-sm leading-6">
                    <label htmlFor={d.value} className="font-medium text-gray-900">
                      {d.label}
                    </label>
                    <p className="text-gray-500">{d.description}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Requirements */}
        <div className="bg-white shadow sm:rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <h3 className="text-base font-semibold leading-6 text-gray-900">
              Product Requirements *
            </h3>
            <p className="mt-1 text-sm text-gray-500">
              Describe what you want to build. Include key features, user stories, and any specific requirements.
            </p>
            <div className="mt-4">
              <textarea
                id="requirements"
                name="requirements"
                rows={10}
                required
                className="block w-full rounded-md border-0 py-1.5 text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600 sm:text-sm sm:leading-6 px-3"
                placeholder={`Example:

Build a task management application for teams.

Key features:
- User authentication and authorization
- Create, update, delete tasks
- Assign tasks to team members
- Task status tracking (todo, in progress, done)
- Task comments and attachments
- Email notifications
- RESTful API
- Web interface

Non-functional requirements:
- Support 1000 concurrent users
- 99.9% uptime
- GDPR compliant
- Mobile responsive`}
                value={requirements}
                onChange={(e) => setRequirements(e.target.value)}
              />
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="flex justify-end gap-x-3">
          <button
            type="button"
            onClick={() => navigate('/projects')}
            className="rounded-md bg-white px-3 py-2 text-sm font-semibold text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 hover:bg-gray-50"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={loading}
            className="rounded-md bg-indigo-600 px-3 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600 disabled:opacity-50"
          >
            {loading ? 'Creating...' : 'Create Project'}
          </button>
        </div>
      </form>
    </div>
  )
}
