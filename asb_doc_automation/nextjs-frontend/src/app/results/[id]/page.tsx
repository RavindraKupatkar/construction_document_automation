'use client'

import React, { useEffect } from 'react'
import { useRouter, useParams } from 'next/navigation'
import { motion } from 'framer-motion'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, Download, CheckCircle, TrendingUp, Package } from 'lucide-react'
import Link from 'next/link'
import { ProgressIndicator } from '@/components/progress-indicator'
import { useDocumentStore } from '@/store/document-store'
import { apiClient } from '@/lib/api-client'
import { downloadBlob, getFileIcon } from '@/lib/utils'

export default function ResultsPage() {
  const router = useRouter()
  const params = useParams()
  const pipelineId = params.id as string

  const { pipelineState, setPipelineState, addGeneratedDocument, clearUploads } =
    useDocumentStore()

  // Poll for pipeline status
  const { data: statusData, isLoading } = useQuery({
    queryKey: ['pipeline-status', pipelineId],
    queryFn: () => apiClient.getStatus(pipelineId),
    refetchInterval: (data: any) => {
      if (!data) return 2000
      const status = data.status
      return status === 'processing' || status === 'pending' ? 2000 : false
    },
    enabled: !!pipelineId,
  })

  // Update local state when status changes
  useEffect(() => {
    if (statusData) {
      setPipelineState({
        currentStep: statusData.current_step || 'idle',
        progress: statusData.progress || 0,
        estimatedTimeRemaining: statusData.estimated_time,
        error: statusData.error,
        documentType: statusData.document_type,
      })
    }
  }, [statusData, setPipelineState])

  const handleDownload = async (docType: string) => {
    try {
      const blob = await apiClient.downloadDocument(pipelineId, docType)
      downloadBlob(blob, `${docType}.docx`)

      // Add to recent documents
      addGeneratedDocument({
        type: pipelineState.documentType || 'NCR',
        filename: `${docType}.docx`,
        url: URL.createObjectURL(blob),
        qualityScore: statusData?.confidence || 0.95,
      })
    } catch (error) {
      console.error('Download failed:', error)
    }
  }

  const handleDownloadAll = async () => {
    try {
      const blob = await apiClient.downloadDocument(pipelineId, 'all')
      downloadBlob(blob, 'documents.zip')
    } catch (error) {
      console.error('Download failed:', error)
    }
  }

  const handleReset = () => {
    clearUploads()
    router.push('/')
  }

  const isComplete = pipelineState.currentStep === 'complete' || statusData?.status === 'complete'
  const hasError = pipelineState.currentStep === 'error' || statusData?.status === 'error'

  const availableDocuments = statusData?.documents || [
    { type: 'NCR', filename: 'Filled_NCR.docx' },
    { type: 'Method_Statement', filename: 'Filled_Method_Statement.docx' },
    { type: 'RFI', filename: 'Filled_RFI.docx' },
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-slate-50">
      {/* Header */}
      <header className="border-b border-slate-200 bg-white/70 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 lg:px-8">
          <div className="flex items-center justify-between h-20">
            <button
              onClick={() => router.back()}
              className="flex items-center gap-2 text-slate-600 hover:text-slate-900 transition-colors"
            >
              <ArrowLeft className="w-5 h-5" />
              <span className="font-medium">Back</span>
            </button>

            {isComplete && (
              <button
                onClick={handleReset}
                className="px-4 py-2 bg-primary-50 text-primary-600 font-medium rounded-xl hover:bg-primary-100 transition-colors"
              >
                Generate Another Document
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-6 lg:px-8 py-12">
        {/* Status Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12 text-center"
        >
          {isComplete ? (
            <>
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ type: 'spring', stiffness: 200, damping: 15 }}
                className="inline-flex items-center justify-center w-20 h-20 mb-6 rounded-full bg-gradient-to-br from-green-500 to-emerald-600 shadow-2xl"
              >
                <CheckCircle className="w-10 h-10 text-white" />
              </motion.div>
              <h1 className="text-4xl font-bold text-slate-900 mb-4">
                🎉 Document Generated Successfully!
              </h1>
              <p className="text-lg text-slate-600">
                Your documents are ready to download below.
              </p>
            </>
          ) : hasError ? (
            <>
              <div className="inline-flex items-center justify-center w-20 h-20 mb-6 rounded-full bg-gradient-to-br from-red-500 to-red-600 shadow-2xl">
                <span className="text-4xl">❌</span>
              </div>
              <h1 className="text-4xl font-bold text-slate-900 mb-4">Processing Failed</h1>
              <p className="text-lg text-slate-600">
                {pipelineState.error || 'An error occurred during processing'}
              </p>
              <button
                onClick={handleReset}
                className="mt-6 px-6 py-3 bg-primary-500 text-white font-medium rounded-xl hover:bg-primary-600 transition-colors"
              >
                Try Again
              </button>
            </>
          ) : (
            <>
              <div className="inline-flex items-center justify-center w-20 h-20 mb-6 rounded-full bg-gradient-to-br from-primary-500 to-primary-600 shadow-2xl">
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
                  className="w-10 h-10 border-4 border-white border-t-transparent rounded-full"
                />
              </div>
              <h1 className="text-4xl font-bold text-slate-900 mb-4">Processing Documents</h1>
              <p className="text-lg text-slate-600">
                Please wait while we generate your documents...
              </p>
            </>
          )}
        </motion.div>

        {/* Progress Indicator */}
        {!isComplete && !hasError && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="mb-12"
          >
            <ProgressIndicator
              currentStep={pipelineState.currentStep}
              progress={pipelineState.progress}
              estimatedTimeRemaining={pipelineState.estimatedTimeRemaining}
              error={pipelineState.error}
            />
          </motion.div>
        )}

        {/* Quality Score */}
        {isComplete && statusData?.confidence && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="mb-8 p-6 bg-gradient-to-br from-blue-50 to-indigo-50 border-2 border-blue-200 rounded-2xl"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shadow-lg">
                  <TrendingUp className="w-6 h-6 text-white" />
                </div>
                <div>
                  <h3 className="font-bold text-slate-900 mb-1">Quality Score</h3>
                  <p className="text-sm text-slate-600">Document generation quality</p>
                </div>
              </div>
              <div className="text-4xl font-bold text-transparent bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text">
                {Math.round(statusData.confidence * 100)}%
              </div>
            </div>
            <div className="mt-4 h-2 bg-slate-200 rounded-full overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${statusData.confidence * 100}%` }}
                transition={{ duration: 1, delay: 0.5 }}
                className="h-full bg-gradient-to-r from-blue-500 to-indigo-600"
              />
            </div>
          </motion.div>
        )}

        {/* Download Section */}
        {isComplete && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="space-y-4"
          >
            <h2 className="text-2xl font-bold text-slate-900 mb-6">Generated Documents</h2>

            {availableDocuments.map((doc: any, index: number) => (
              <motion.div
                key={doc.type}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.5 + index * 0.1 }}
                className="flex items-center justify-between p-6 bg-white border-2 border-slate-200 rounded-2xl hover:border-primary-300 hover:shadow-lg transition-all group"
              >
                <div className="flex items-center gap-4">
                  <div className="text-4xl">{getFileIcon(doc.filename)}</div>
                  <div>
                    <p className="font-semibold text-slate-900 text-lg">{doc.filename}</p>
                    <p className="text-sm text-slate-600">{doc.type}</p>
                  </div>
                </div>
                <button
                  onClick={() => handleDownload(doc.type)}
                  className="flex items-center gap-2 px-6 py-3 bg-primary-500 text-white font-medium rounded-xl hover:bg-primary-600 transition-all hover:scale-105"
                >
                  <Download className="w-4 h-4" />
                  <span>Download</span>
                </button>
              </motion.div>
            ))}

            {/* Download All Button */}
            <motion.button
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.8 }}
              onClick={handleDownloadAll}
              className="w-full flex items-center justify-center gap-3 p-6 bg-gradient-to-r from-green-500 to-emerald-600 text-white font-bold text-lg rounded-2xl shadow-xl hover:shadow-2xl hover:scale-[1.02] transition-all"
            >
              <Package className="w-6 h-6" />
              <span>Download All Documents (ZIP)</span>
            </motion.button>
          </motion.div>
        )}
      </main>
    </div>
  )
}
