import { Link } from 'react-router-dom'
import { Plus } from 'lucide-react'

export default function ProjectsPage() {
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

      {/* Project list - to be implemented */}
      <div className="mt-8 bg-white shadow rounded-lg p-6 text-center">
        <p className="text-gray-500">
          No projects yet. Create your first project to get started!
        </p>
        <Link
          to="/projects/create"
          className="mt-4 inline-flex items-center text-indigo-600 hover:text-indigo-500"
        >
          <Plus className="h-4 w-4 mr-1" />
          Create Project
        </Link>
      </div>
    </div>
  )
}
