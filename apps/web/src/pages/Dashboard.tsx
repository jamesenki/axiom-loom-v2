import { Link } from 'react-router-dom'
import { FolderKanban, Plus } from 'lucide-react'

export default function DashboardPage() {
  return (
    <div className="px-4 sm:px-0">
      <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
      <p className="mt-2 text-gray-600">
        Welcome to AXIOM-LOOM v2.0 - Autonomous Architecture Generation System
      </p>

      {/* Quick stats */}
      <div className="mt-8 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <FolderKanban className="h-6 w-6 text-gray-400" />
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">
                    Total Projects
                  </dt>
                  <dd className="text-lg font-medium text-gray-900">0</dd>
                </dl>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Quick actions */}
      <div className="mt-8">
        <h2 className="text-lg font-medium text-gray-900">Quick Actions</h2>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
          <Link
            to="/projects"
            className="relative rounded-lg border border-gray-300 bg-white px-6 py-5 shadow-sm flex items-center space-x-3 hover:border-gray-400 focus-within:ring-2 focus-within:ring-offset-2 focus-within:ring-indigo-500"
          >
            <div className="flex-shrink-0">
              <Plus className="h-6 w-6 text-indigo-600" />
            </div>
            <div className="flex-1 min-w-0">
              <span className="absolute inset-0" aria-hidden="true" />
              <p className="text-sm font-medium text-gray-900">
                Create New Project
              </p>
              <p className="text-sm text-gray-500">
                Start a new architecture generation project
              </p>
            </div>
          </Link>

          <Link
            to="/projects"
            className="relative rounded-lg border border-gray-300 bg-white px-6 py-5 shadow-sm flex items-center space-x-3 hover:border-gray-400 focus-within:ring-2 focus-within:ring-offset-2 focus-within:ring-indigo-500"
          >
            <div className="flex-shrink-0">
              <FolderKanban className="h-6 w-6 text-indigo-600" />
            </div>
            <div className="flex-1 min-w-0">
              <span className="absolute inset-0" aria-hidden="true" />
              <p className="text-sm font-medium text-gray-900">
                View All Projects
              </p>
              <p className="text-sm text-gray-500">
                Browse your existing projects
              </p>
            </div>
          </Link>
        </div>
      </div>

      {/* System info */}
      <div className="mt-8 bg-blue-50 p-4 rounded-lg">
        <h3 className="text-sm font-medium text-blue-900">About AXIOM-LOOM v2.0</h3>
        <div className="mt-2 text-sm text-blue-700">
          <p>
            AXIOM-LOOM v2.0 is an autonomous architecture generation platform that uses 6 specialized AI agents to create complete architecture packages from product requirements.
          </p>
          <ul className="mt-2 list-disc list-inside space-y-1">
            <li>Project Architect Agent - Requirements analysis & architecture design</li>
            <li>Code Generator Agent - API code & database schemas</li>
            <li>Infrastructure Agent - Docker Compose & Terraform templates</li>
            <li>Documentation Agent - README, API docs & runbooks</li>
            <li>QA Agent - Testing & tier classification</li>
            <li>Repository Management Agent - GitHub operations</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
