'use client'

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  Clock,
  FileText,
  Image,
  Database,
  CheckCircle,
  XCircle,
  Download,
  Eye,
  RefreshCw,
  ArrowLeft
} from 'lucide-react'
import Link from 'next/link'
import axios from 'axios'

interface Pipeline {
  pipeline_id: string
  file_count: number
  last_upload: string
  file_types: string[]
}

interface PipelineFile {
  id: number
  pipeline_id: string
  file_name: string
  file_path: string
  file_hash: string
  file_type: string
  file_size: number
  upload_date: string
}

interface Extraction {
  id: number
  pipeline_id: string
  extraction_cache_id: number
  document_type: string
  result_data: any
  created_at: string
  file_name: string
  file_type: string
  extraction_type: string
  extracted_data: any
}

interface GeneratedDocument {
  id: number
  pipeline_id: string
  document_type: string
  file_name: string
  file_path: string
  file_size: number
  quality_score: number | null
  generated_at: string
}

export default function HistoryPage() {
  const [pipelines, setPipelines] = useState<Pipeline[]>([])
  const [selectedPipeline, setSelectedPipeline] = useState<string | null>(null)
  const [pipelineFiles, setPipelineFiles] = useState<PipelineFile[]>([])
  const [extractions, setExtractions] = useState<Extraction[]>([])
  const [generatedDocs, setGeneratedDocs] = useState<GeneratedDocument[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    loadPipelines()
  }, [])

  const loadPipelines = async () => {
    try {
      setLoading(true)
      const response = await axios.get('http://localhost:8000/api/pipelines/list')
      if (response.data.success) {
        setPipelines(response.data.pipelines)
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load pipelines')
    } finally {
      setLoading(false)
    }
  }

  const loadPipelineDetails = async (pipelineId: string) => {
    try {
      setLoading(true)
      
      // Load files
      const filesResponse = await axios.get(`http://localhost:8000/api/pipelines/${pipelineId}/files`)
      if (filesResponse.data.success) {
        setPipelineFiles(filesResponse.data.files)
      }
      
      // Load extractions
      const extractionsResponse = await axios.get(`http://localhost:8000/api/pipelines/${pipelineId}/extractions`)
      if (extractionsResponse.data.success) {
        setExtractions(extractionsResponse.data.extractions)
      }
      
      // Load generated documents
      const docsResponse = await axios.get(`http://localhost:8000/api/pipelines/${pipelineId}/documents`)
      if (docsResponse.data.success) {
        setGeneratedDocs(docsResponse.data.documents)
      }
      
      setSelectedPipeline(pipelineId)
    } catch (err: any) {
      setError(err.message || 'Failed to load pipeline details')
    } finally {
      setLoading(false)
    }
  }

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(2)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString()
  }

  const getFileTypeIcon = (fileType: string) => {
    if (fileType === 'wir_image') return <Image className="w-5 h-5" />
    if (fileType === 'boq') return <FileText className="w-5 h-5" />
    if (fileType === 'project_details') return <FileText className="w-5 h-5" />
    return <FileText className="w-5 h-5" />
  }

  const getFileTypeColor = (fileType: string) => {
    if (fileType === 'wir_image') return 'bg-blue-100 text-blue-700'
    if (fileType === 'boq') return 'bg-green-100 text-green-700'
    if (fileType === 'project_details') return 'bg-purple-100 text-purple-700'
    return 'bg-gray-100 text-gray-700'
  }

  if (loading && pipelines.length === 0) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center">
        <div className="text-center">
          <RefreshCw className="w-12 h-12 animate-spin text-blue-600 mx-auto mb-4" />
          <p className="text-slate-600">Loading history...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <Link href="/" className="inline-flex items-center gap-2 text-slate-600 hover:text-slate-900 mb-4">
            <ArrowLeft className="w-5 h-5" />
            <span>Back to Dashboard</span>
          </Link>
          
          <div className="flex items-center gap-4">
            <div className="p-4 bg-white rounded-2xl shadow-lg">
              <Database className="w-8 h-8 text-blue-600" />
            </div>
            <div>
              <h1 className="text-4xl font-bold text-slate-900">Processing History</h1>
              <p className="text-lg text-slate-600 mt-1">
                View all uploaded files and extraction results
              </p>
            </div>
          </div>
        </motion.div>

        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8 p-4 bg-red-50 border-l-4 border-red-500 rounded-xl flex items-start gap-3"
          >
            <XCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold text-red-900 text-sm">Error</p>
              <p className="text-red-700 text-sm">{error}</p>
            </div>
          </motion.div>
        )}

        {!selectedPipeline ? (
          /* Pipeline List View */
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-white rounded-2xl border-2 border-slate-200 shadow-xl overflow-hidden"
          >
            <div className="p-6 border-b border-slate-200 bg-gradient-to-r from-blue-50 to-indigo-50">
              <h2 className="text-2xl font-bold text-slate-900">All Pipelines</h2>
              <p className="text-slate-600 mt-1">Click on a pipeline to view details</p>
            </div>

            <div className="divide-y divide-slate-200">
              {pipelines.length === 0 ? (
                <div className="p-12 text-center text-slate-500">
                  <Database className="w-16 h-16 mx-auto mb-4 opacity-30" />
                  <p className="text-lg font-medium">No pipelines found</p>
                  <p className="text-sm mt-2">Start generating documents to see history here</p>
                </div>
              ) : (
                pipelines.map((pipeline, index) => (
                  <motion.div
                    key={pipeline.pipeline_id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                    onClick={() => loadPipelineDetails(pipeline.pipeline_id)}
                    className="p-6 hover:bg-slate-50 cursor-pointer transition-colors"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-3 mb-2">
                          <Clock className="w-5 h-5 text-slate-400" />
                          <p className="font-mono text-sm text-slate-600">{pipeline.pipeline_id}</p>
                        </div>
                        <div className="flex items-center gap-4 text-sm text-slate-600">
                          <span className="flex items-center gap-1">
                            <FileText className="w-4 h-4" />
                            {pipeline.file_count} files
                          </span>
                          <span>Last upload: {formatDate(pipeline.last_upload)}</span>
                        </div>
                        <div className="flex gap-2 mt-2">
                          {pipeline.file_types.map((type) => (
                            <span
                              key={type}
                              className={`px-2 py-1 rounded-full text-xs font-medium ${getFileTypeColor(type)}`}
                            >
                              {type}
                            </span>
                          ))}
                        </div>
                      </div>
                      <Eye className="w-5 h-5 text-blue-600" />
                    </div>
                  </motion.div>
                ))
              )}
            </div>
          </motion.div>
        ) : (
          /* Pipeline Details View */
          <div className="space-y-6">
            <button
              onClick={() => setSelectedPipeline(null)}
              className="flex items-center gap-2 text-slate-600 hover:text-slate-900 transition-colors"
            >
              <ArrowLeft className="w-4 h-4" />
              Back to all pipelines
            </button>

            {/* Files Section */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-white rounded-2xl border-2 border-slate-200 shadow-xl overflow-hidden"
            >
              <div className="p-6 border-b border-slate-200 bg-gradient-to-r from-green-50 to-emerald-50">
                <h2 className="text-2xl font-bold text-slate-900">Uploaded Files</h2>
                <p className="text-slate-600 mt-1">Files uploaded in this pipeline</p>
              </div>

              <div className="divide-y divide-slate-200">
                {pipelineFiles.map((file, index) => (
                  <motion.div
                    key={file.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                    className="p-6"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex items-start gap-3 flex-1">
                        <div className={`p-2 rounded-lg ${getFileTypeColor(file.file_type)}`}>
                          {getFileTypeIcon(file.file_type)}
                        </div>
                        <div className="flex-1">
                          <p className="font-semibold text-slate-900">{file.file_name}</p>
                          <div className="flex items-center gap-4 mt-2 text-sm text-slate-600">
                            <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${getFileTypeColor(file.file_type)}`}>
                              {file.file_type}
                            </span>
                            <span>{formatFileSize(file.file_size)}</span>
                            <span>{formatDate(file.upload_date)}</span>
                          </div>
                          <p className="text-xs text-slate-400 mt-1 font-mono">
                            Hash: {file.file_hash.substring(0, 16)}...
                          </p>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            </motion.div>

            {/* Extractions Section */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="bg-white rounded-2xl border-2 border-slate-200 shadow-xl overflow-hidden"
            >
              <div className="p-6 border-b border-slate-200 bg-gradient-to-r from-purple-50 to-pink-50">
                <h2 className="text-2xl font-bold text-slate-900">Extraction Results</h2>
                <p className="text-slate-600 mt-1">Cached OCR and parsing results</p>
              </div>

              <div className="divide-y divide-slate-200">
                {extractions.length === 0 ? (
                  <div className="p-12 text-center text-slate-500">
                    <Database className="w-16 h-16 mx-auto mb-4 opacity-30" />
                    <p className="text-lg font-medium">No extraction results</p>
                    <p className="text-sm mt-2">Extraction results will appear here after processing</p>
                  </div>
                ) : (
                  extractions.map((extraction, index) => (
                    <motion.div
                      key={extraction.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: index * 0.05 }}
                      className="p-6"
                    >
                      <div className="flex items-start gap-3">
                        <div className="p-2 rounded-lg bg-blue-100 text-blue-700">
                          <CheckCircle className="w-5 h-5" />
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center justify-between mb-2">
                            <p className="font-semibold text-slate-900">{extraction.file_name}</p>
                            <span className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-xs font-bold">
                              {extraction.extraction_type}
                            </span>
                          </div>
                          <p className="text-sm text-slate-600 mb-2">
                            Document Type: <span className="font-medium">{extraction.document_type}</span>
                          </p>
                          <p className="text-xs text-slate-400">
                            Extracted: {formatDate(extraction.created_at)}
                          </p>
                          
                          {/* Show extracted data preview */}
                          <details className="mt-3">
                            <summary className="cursor-pointer text-sm text-blue-600 hover:text-blue-700 font-medium">
                              View extracted data
                            </summary>
                            <pre className="mt-2 p-3 bg-slate-50 rounded-lg text-xs overflow-auto max-h-64">
                              {JSON.stringify(extraction.extracted_data, null, 2)}
                            </pre>
                          </details>
                        </div>
                      </div>
                    </motion.div>
                  ))
                )}
              </div>
            </motion.div>

            {/* Generated Documents Section */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="bg-white rounded-2xl border-2 border-slate-200 shadow-xl overflow-hidden"
            >
              <div className="p-6 border-b border-slate-200 bg-gradient-to-r from-green-50 to-teal-50">
                <h2 className="text-2xl font-bold text-slate-900">Generated Documents</h2>
                <p className="text-slate-600 mt-1">Filled and completed documents ready to use</p>
              </div>

              <div className="divide-y divide-slate-200">
                {generatedDocs.length === 0 ? (
                  <div className="p-12 text-center text-slate-500">
                    <FileText className="w-16 h-16 mx-auto mb-4 opacity-30" />
                    <p className="text-lg font-medium">No generated documents</p>
                    <p className="text-sm mt-2">Generated documents will appear here after processing</p>
                  </div>
                ) : (
                  generatedDocs.map((doc, index) => (
                    <motion.div
                      key={doc.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: index * 0.05 }}
                      className="p-6 hover:bg-slate-50 transition-colors"
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex items-start gap-3 flex-1">
                          <div className="p-2 rounded-lg bg-green-100 text-green-700">
                            <Download className="w-5 h-5" />
                          </div>
                          <div className="flex-1">
                            <div className="flex items-center gap-3 mb-2">
                              <p className="font-semibold text-slate-900">{doc.file_name}</p>
                              <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-xs font-bold">
                                {doc.document_type}
                              </span>
                              {doc.quality_score && (
                                <span className="px-2 py-0.5 bg-blue-100 text-blue-700 rounded-full text-xs font-medium">
                                  {Math.round(doc.quality_score)}% Quality
                                </span>
                              )}
                            </div>
                            <div className="flex items-center gap-4 text-sm text-slate-600">
                              <span>{formatFileSize(doc.file_size)}</span>
                              <span>Generated: {formatDate(doc.generated_at)}</span>
                            </div>
                            <p className="text-xs text-slate-400 mt-1">
                              {doc.file_path}
                            </p>
                          </div>
                        </div>
                        <a
                          href={`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/download/${encodeURIComponent(doc.pipeline_id)}/${encodeURIComponent(doc.document_type)}`}
                          download={doc.file_name}
                          className="ml-4 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors flex items-center gap-2"
                        >
                          <Download className="w-4 h-4" />
                          Download
                        </a>
                      </div>
                    </motion.div>
                  ))
                )}
              </div>
            </motion.div>
          </div>
        )}
      </div>
    </div>
  )
}
