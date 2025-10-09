import { useEffect, useState } from 'react'
import axios from 'axios'
import { useAuthStore } from '../store/auth'
import { CheckCircle, Circle, Loader, XCircle } from 'lucide-react'

interface WorkflowProgressProps {
  workflowId: string
}

interface WorkflowStatus {
  workflow_id: string
  temporal_workflow_id: string
  status: string
  current_phase: string | null
  progress_percentage: string | null
  project_id: string
  created_at: string
}

const PHASES = [
  { key: 'requirements_analysis', label: 'Requirements Analysis', description: 'Analyzing product requirements' },
  { key: 'architecture_design', label: 'Architecture Design', description: 'Generating C4 diagrams and ADRs' },
  { key: 'code_generation', label: 'Code Generation', description: 'Creating API code and tests' },
  { key: 'infrastructure_generation', label: 'Infrastructure', description: 'Generating Docker & Terraform' },
  { key: 'documentation_generation', label: 'Documentation', description: 'Creating README and guides' },
  { key: 'quality_assessment', label: 'Quality Assessment', description: 'Running tests and security scans' },
  { key: 'completed', label: 'Completed', description: 'All phases complete' },
]

export default function WorkflowProgress({ workflowId }: WorkflowProgressProps) {
  const { token } = useAuthStore()
  const [status, setStatus] = useState<WorkflowStatus | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const response = await axios.get(`/api/v1/workflows/${workflowId}`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })
        setStatus(response.data)
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to fetch workflow status')
      }
    }

    // Fetch initial status
    fetchStatus()

    // Poll for updates every 5 seconds if workflow is running
    const interval = setInterval(() => {
      if (status?.status === 'RUNNING' || status?.status === 'PENDING') {
        fetchStatus()
      }
    }, 5000)

    return () => clearInterval(interval)
  }, [workflowId, token, status?.status])

  if (error) {
    return (
      <div className="rounded-md bg-red-50 p-4">
        <p className="text-sm text-red-800">{error}</p>
      </div>
    )
  }

  if (!status) {
    return (
      <div className="flex items-center justify-center py-12">
        <Loader className="h-8 w-8 animate-spin text-indigo-600" />
      </div>
    )
  }

  const currentPhaseIndex = PHASES.findIndex((p) => p.key === status.current_phase)
  const progress = parseInt(status.progress_percentage || '0')

  return (
    <div className="bg-white shadow sm:rounded-lg">
      <div className="px-4 py-5 sm:p-6">
        <h3 className="text-base font-semibold leading-6 text-gray-900">
          Workflow Progress
        </h3>

        {/* Overall Progress Bar */}
        <div className="mt-4">
          <div className="flex items-center justify-between text-sm">
            <span className="font-medium text-gray-700">
              {status.current_phase ? PHASES.find((p) => p.key === status.current_phase)?.label : 'Starting...'}
            </span>
            <span className="text-gray-500">{progress}%</span>
          </div>
          <div className="mt-2 h-2 w-full bg-gray-200 rounded-full overflow-hidden">
            <div
              className={`h-full transition-all duration-500 ${
                status.status === 'FAILED' ? 'bg-red-600' :
                status.status === 'COMPLETED' ? 'bg-green-600' :
                'bg-indigo-600'
              }`}
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>

        {/* Phase List */}
        <div className="mt-6 space-y-4">
          {PHASES.map((phase, index) => {
            const isCompleted = index < currentPhaseIndex || status.status === 'COMPLETED'
            const isCurrent = phase.key === status.current_phase
            const isFailed = status.status === 'FAILED' && isCurrent

            return (
              <div key={phase.key} className="flex items-start">
                <div className="flex-shrink-0">
                  {isFailed ? (
                    <XCircle className="h-6 w-6 text-red-600" />
                  ) : isCompleted ? (
                    <CheckCircle className="h-6 w-6 text-green-600" />
                  ) : isCurrent ? (
                    <Loader className="h-6 w-6 text-indigo-600 animate-spin" />
                  ) : (
                    <Circle className="h-6 w-6 text-gray-300" />
                  )}
                </div>
                <div className="ml-3 flex-1">
                  <p className={`text-sm font-medium ${
                    isCurrent ? 'text-indigo-600' :
                    isCompleted ? 'text-gray-900' :
                    'text-gray-500'
                  }`}>
                    {phase.label}
                  </p>
                  <p className="text-sm text-gray-500">{phase.description}</p>
                </div>
              </div>
            )
          })}
        </div>

        {/* Status Message */}
        {status.status === 'COMPLETED' && (
          <div className="mt-6 rounded-md bg-green-50 p-4">
            <p className="text-sm text-green-800">
              ✓ Architecture generation completed successfully!
            </p>
          </div>
        )}

        {status.status === 'FAILED' && (
          <div className="mt-6 rounded-md bg-red-50 p-4">
            <p className="text-sm text-red-800">
              ✗ Workflow failed. Please check logs or try again.
            </p>
          </div>
        )}

        {/* Metadata */}
        <div className="mt-6 border-t border-gray-200 pt-4">
          <dl className="grid grid-cols-1 gap-x-4 gap-y-4 sm:grid-cols-2">
            <div className="sm:col-span-1">
              <dt className="text-sm font-medium text-gray-500">Workflow ID</dt>
              <dd className="mt-1 text-sm text-gray-900 font-mono text-xs">
                {status.workflow_id}
              </dd>
            </div>
            <div className="sm:col-span-1">
              <dt className="text-sm font-medium text-gray-500">Status</dt>
              <dd className="mt-1">
                <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${
                  status.status === 'COMPLETED' ? 'bg-green-100 text-green-800' :
                  status.status === 'RUNNING' ? 'bg-blue-100 text-blue-800' :
                  status.status === 'FAILED' ? 'bg-red-100 text-red-800' :
                  'bg-gray-100 text-gray-800'
                }`}>
                  {status.status}
                </span>
              </dd>
            </div>
          </dl>
        </div>
      </div>
    </div>
  )
}
