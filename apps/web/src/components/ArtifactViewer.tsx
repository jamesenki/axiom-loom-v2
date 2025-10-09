import { useState, useEffect } from 'react'
import axios from 'axios'
import { useAuthStore } from '../store/auth'
import {
  FileText,
  Code,
  Database,
  FileCode,
  Package,
  Shield,
  Download,
  ChevronDown,
  ChevronRight,
  Eye,
  X,
} from 'lucide-react'

interface ArtifactViewerProps {
  projectId: string
}

interface Artifact {
  id: string
  name: string
  file_path: string | null
  size_bytes: number
  created_by_agent: string
  created_at: string
}

interface ArtifactsByType {
  [key: string]: Artifact[]
}

const ARTIFACT_ICONS: Record<string, any> = {
  readme: FileText,
  api_docs: FileCode,
  architecture_diagram: FileText,
  adr: FileText,
  runbook: FileText,
  api_code: Code,
  database_schema: Database,
  test_code: Code,
  docker_compose: Package,
  terraform: Package,
  kubernetes: Package,
  quality_report: Shield,
  security_report: Shield,
  tier_assessment: Shield,
}

const ARTIFACT_LABELS: Record<string, string> = {
  readme: 'README',
  api_docs: 'API Documentation',
  architecture_diagram: 'Architecture Diagrams',
  adr: 'Architecture Decision Records',
  runbook: 'Runbooks',
  api_code: 'API Code',
  database_schema: 'Database Schema',
  test_code: 'Tests',
  docker_compose: 'Docker Compose',
  terraform: 'Terraform',
  kubernetes: 'Kubernetes',
  quality_report: 'Quality Reports',
  security_report: 'Security Reports',
  tier_assessment: 'Tier Assessment',
}

export default function ArtifactViewer({ projectId }: ArtifactViewerProps) {
  const { token } = useAuthStore()
  const [artifacts, setArtifacts] = useState<ArtifactsByType>({})
  const [totalArtifacts, setTotalArtifacts] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [expandedTypes, setExpandedTypes] = useState<Set<string>>(new Set())
  const [selectedArtifact, setSelectedArtifact] = useState<string | null>(null)
  const [artifactContent, setArtifactContent] = useState<string>('')
  const [loadingContent, setLoadingContent] = useState(false)

  useEffect(() => {
    fetchArtifacts()
  }, [projectId])

  const fetchArtifacts = async () => {
    try {
      const response = await axios.get(`/api/v1/artifacts/project/${projectId}`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })
      setArtifacts(response.data.artifacts_by_type || {})
      setTotalArtifacts(response.data.total_artifacts || 0)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load artifacts')
    } finally {
      setLoading(false)
    }
  }

  const toggleType = (type: string) => {
    const newExpanded = new Set(expandedTypes)
    if (newExpanded.has(type)) {
      newExpanded.delete(type)
    } else {
      newExpanded.add(type)
    }
    setExpandedTypes(newExpanded)
  }

  const viewArtifact = async (artifactId: string) => {
    setSelectedArtifact(artifactId)
    setLoadingContent(true)

    try {
      const response = await axios.get(`/api/v1/artifacts/${artifactId}`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })
      setArtifactContent(response.data.content || 'No content available')
    } catch (err: any) {
      setArtifactContent('Failed to load artifact content')
    } finally {
      setLoadingContent(false)
    }
  }

  const downloadArtifacts = async () => {
    try {
      const response = await axios.get(`/api/v1/artifacts/project/${projectId}/download`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
        responseType: 'blob',
      })

      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `project-${projectId}-artifacts.zip`)
      document.body.appendChild(link)
      link.click()
      link.remove()
    } catch (err: any) {
      setError('Failed to download artifacts')
    }
  }

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  if (loading) {
    return (
      <div className="bg-white shadow rounded-lg p-6">
        <div className="flex items-center justify-center py-12">
          <div className="text-gray-500">Loading artifacts...</div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-white shadow rounded-lg p-6">
        <div className="rounded-md bg-red-50 p-4">
          <p className="text-sm text-red-800">{error}</p>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white shadow rounded-lg">
      <div className="px-4 py-5 sm:p-6">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Generated Artifacts</h3>
            <p className="mt-1 text-sm text-gray-500">
              {totalArtifacts} artifact{totalArtifacts !== 1 ? 's' : ''} generated
            </p>
          </div>
          {totalArtifacts > 0 && (
            <button
              onClick={downloadArtifacts}
              className="inline-flex items-center rounded-md bg-indigo-600 px-3 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500"
            >
              <Download className="h-4 w-4 mr-2" />
              Download All
            </button>
          )}
        </div>

        {totalArtifacts === 0 ? (
          <div className="mt-6 text-center py-12">
            <Package className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-semibold text-gray-900">No artifacts yet</h3>
            <p className="mt-1 text-sm text-gray-500">
              Artifacts will appear here as the workflow progresses
            </p>
          </div>
        ) : (
          <div className="mt-6 space-y-2">
            {Object.entries(artifacts).map(([type, typeArtifacts]) => {
              const Icon = ARTIFACT_ICONS[type] || FileText
              const isExpanded = expandedTypes.has(type)

              return (
                <div key={type} className="border border-gray-200 rounded-lg">
                  <button
                    onClick={() => toggleType(type)}
                    className="w-full flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex items-center">
                      <Icon className="h-5 w-5 text-gray-400 mr-3" />
                      <span className="font-medium text-gray-900">
                        {ARTIFACT_LABELS[type] || type}
                      </span>
                      <span className="ml-2 text-sm text-gray-500">
                        ({typeArtifacts.length})
                      </span>
                    </div>
                    {isExpanded ? (
                      <ChevronDown className="h-5 w-5 text-gray-400" />
                    ) : (
                      <ChevronRight className="h-5 w-5 text-gray-400" />
                    )}
                  </button>

                  {isExpanded && (
                    <div className="border-t border-gray-200 bg-gray-50 px-4 py-2">
                      <div className="space-y-2">
                        {typeArtifacts.map((artifact) => (
                          <div
                            key={artifact.id}
                            className="flex items-center justify-between py-2 px-3 bg-white rounded border border-gray-200"
                          >
                            <div className="flex-1 min-w-0">
                              <p className="text-sm font-medium text-gray-900 truncate">
                                {artifact.name}
                              </p>
                              {artifact.file_path && (
                                <p className="text-xs text-gray-500 font-mono truncate">
                                  {artifact.file_path}
                                </p>
                              )}
                              <div className="flex items-center gap-3 mt-1 text-xs text-gray-500">
                                <span>{formatSize(artifact.size_bytes)}</span>
                                <span>•</span>
                                <span>{artifact.created_by_agent}</span>
                              </div>
                            </div>
                            <button
                              onClick={() => viewArtifact(artifact.id)}
                              className="ml-3 inline-flex items-center text-sm text-indigo-600 hover:text-indigo-500"
                            >
                              <Eye className="h-4 w-4 mr-1" />
                              View
                            </button>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        )}
      </div>

      {/* Artifact Content Modal */}
      {selectedArtifact && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="flex min-h-screen items-center justify-center p-4">
            <div
              className="fixed inset-0 bg-black bg-opacity-25 transition-opacity"
              onClick={() => setSelectedArtifact(null)}
            />

            <div className="relative w-full max-w-4xl bg-white rounded-lg shadow-xl">
              <div className="flex items-center justify-between p-6 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">Artifact Content</h3>
                <button
                  onClick={() => setSelectedArtifact(null)}
                  className="text-gray-400 hover:text-gray-500"
                >
                  <X className="h-6 w-6" />
                </button>
              </div>

              <div className="p-6 max-h-[70vh] overflow-auto">
                {loadingContent ? (
                  <div className="flex items-center justify-center py-12">
                    <div className="text-gray-500">Loading content...</div>
                  </div>
                ) : (
                  <pre className="text-sm bg-gray-50 p-4 rounded border border-gray-200 overflow-x-auto">
                    <code>{artifactContent}</code>
                  </pre>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
