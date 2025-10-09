import { useParams } from 'react-router-dom'
import WorkflowProgress from '../components/WorkflowProgress'

export default function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>()

  if (!id) {
    return <div>Project not found</div>
  }

  return (
    <div className="px-4 sm:px-0">
      <h1 className="text-3xl font-bold text-gray-900">Project Detail</h1>
      <p className="mt-2 text-gray-600">
        View project details and workflow status
      </p>

      {/* Project Info - Placeholder */}
      <div className="mt-8 bg-white shadow rounded-lg p-6">
        <h2 className="text-lg font-medium text-gray-900">Project Information</h2>
        <dl className="mt-4 grid grid-cols-1 gap-x-4 gap-y-4 sm:grid-cols-2">
          <div>
            <dt className="text-sm font-medium text-gray-500">Project ID</dt>
            <dd className="mt-1 text-sm text-gray-900 font-mono">{id}</dd>
          </div>
        </dl>
      </div>

      {/* Workflow Progress */}
      <div className="mt-8">
        <WorkflowProgress workflowId={id} />
      </div>

      {/* Artifacts - Placeholder */}
      <div className="mt-8 bg-white shadow rounded-lg p-6">
        <h2 className="text-lg font-medium text-gray-900">Generated Artifacts</h2>
        <p className="mt-2 text-sm text-gray-500">
          Artifacts will appear here as they are generated
        </p>
      </div>
    </div>
  )
}
