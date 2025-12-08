'use client'

import React, { useState } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { ArrowLeft, Play, AlertCircle } from 'lucide-react'
import Link from 'next/link'
import { useDocumentStore } from '@/store/document-store'
import { FileUpload } from '@/components/file-upload'
import { apiClient } from '@/lib/api-client'
import { cn } from '@/lib/utils'

export default function GenerateMethodStatement() {
  const router = useRouter()
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const {
    wirImages,
    boqFile,
    projectDetailsFile,
    addWirImage,
    removeWirImage,
    setBoqFile,
    setProjectDetailsFile,
    setPipelineState,
  } = useDocumentStore()

  const handleSubmit = async () => {
    if (!boqFile && !projectDetailsFile) {
      setError('Please upload at least BOQ file or Project Details')
      return
    }

    setIsSubmitting(true)
    setError(null)

    try {
      const formData = new FormData()
      
      wirImages.forEach((wirFile) => {
        formData.append('wir_images', wirFile.file)
      })

      if (boqFile) {
        formData.append('boq_file', boqFile.file)
      }

      if (projectDetailsFile) {
        formData.append('project_details', projectDetailsFile.file)
      }

      formData.append('document_type', 'METHOD_STATEMENT')

      const response = await apiClient.runPipeline(formData)

      setPipelineState({
        currentStep: 'ocr_extracting',
        progress: 0,
        documentType: 'METHOD_STATEMENT',
      })

      router.push(`/results/${response.pipeline_id}`)
    } catch (err: any) {
      console.error('Method Statement generation error:', err)
      const errorMessage = err.message || err.toString() || 'Failed to start processing'
      setError(errorMessage)
    } finally {
      setIsSubmitting(false)
    }
  }

  const canSubmit = (boqFile || projectDetailsFile) && !isSubmitting

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-slate-50">
      <header className="border-b border-slate-200 bg-white/70 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 lg:px-8">
          <div className="flex items-center h-20">
            <Link
              href="/"
              className="flex items-center gap-2 text-slate-600 hover:text-slate-900 transition-colors"
            >
              <ArrowLeft className="w-5 h-5" />
              <span className="font-medium">Back to Dashboard</span>
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-6 lg:px-8 py-12">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-blue-50 border border-blue-200 rounded-xl mb-4">
            <span className="text-sm font-bold text-blue-700">Method Statement Generator</span>
          </div>
          <h1 className="text-4xl font-bold text-slate-900 mb-4">
            Generate Method Statement
          </h1>
          <p className="text-lg text-slate-600 max-w-2xl">
            Upload BOQ and project documents to automatically generate a comprehensive
            Method Statement with detailed work procedures and safety requirements.
          </p>
        </motion.div>

        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8 p-4 bg-red-50 border-l-4 border-red-500 rounded-xl flex items-start gap-3"
          >
            <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold text-red-900 text-sm">Error</p>
              <p className="text-sm text-red-700">{error}</p>
            </div>
          </motion.div>
        )}

        <div className="space-y-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="bg-white rounded-2xl border-2 border-slate-200 p-8 shadow-lg"
          >
            <div className="mb-6">
              <div className="flex items-center gap-2 mb-2">
                <h2 className="text-xl font-bold text-slate-900">BOQ File</h2>
                <span className="px-2 py-0.5 bg-slate-100 text-slate-600 text-xs font-bold rounded">
                  OPTIONAL
                </span>
              </div>
              <p className="text-sm text-slate-600">
                Upload Bill of Quantities to enhance method statement details.
              </p>
            </div>

            <FileUpload
              files={boqFile ? [boqFile] : []}
              onFilesAdded={(files) => setBoqFile(files[0] || null)}
              onFileRemoved={() => setBoqFile(null)}
              accept={{
                'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
                'application/vnd.ms-excel': ['.xls'],
                'application/pdf': ['.pdf'],
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document': [
                  '.docx',
                ],
              }}
              maxFiles={1}
              title="Drag & drop BOQ file"
              description="Or click to browse • Excel, PDF, or Word • Max 10MB"
            />
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="bg-white rounded-2xl border-2 border-slate-200 p-8 shadow-lg"
          >
            <div className="mb-6">
              <div className="flex items-center gap-2 mb-2">
                <h2 className="text-xl font-bold text-slate-900">Project Details</h2>
                <span className="px-2 py-0.5 bg-slate-100 text-slate-600 text-xs font-bold rounded">
                  OPTIONAL
                </span>
              </div>
              <p className="text-sm text-slate-600">
                Upload project information for comprehensive method statement.
              </p>
            </div>

            <FileUpload
              files={projectDetailsFile ? [projectDetailsFile] : []}
              onFilesAdded={(files) => setProjectDetailsFile(files[0] || null)}
              onFileRemoved={() => setProjectDetailsFile(null)}
              accept={{
                'application/json': ['.json'],
                'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
                'application/vnd.ms-excel': ['.xls'],
                'application/pdf': ['.pdf'],
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
                'application/msword': ['.doc'],
                'text/plain': ['.txt'],
              }}
              maxFiles={1}
              title="Drag & drop project details"
              description="Or click to browse • Excel, PDF, Word, JSON, or Text • Max 10MB"
            />
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="flex items-center justify-between p-6 bg-gradient-to-r from-slate-50 to-white rounded-2xl border-2 border-slate-200"
          >
            <div>
              <p className="font-semibold text-slate-900 mb-1">Ready to generate?</p>
              <p className="text-sm text-slate-600">
                {boqFile ? 'BOQ included' : 'No BOQ'} •{' '}
                {projectDetailsFile ? 'Project details included' : 'No project details'}
              </p>
            </div>

            <button
              onClick={handleSubmit}
              disabled={!canSubmit}
              className={cn(
                'inline-flex items-center gap-3 px-8 py-4 rounded-xl font-semibold text-white transition-all duration-200',
                'shadow-lg hover:shadow-xl hover:-translate-y-0.5',
                canSubmit
                  ? 'bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700'
                  : 'bg-slate-300 cursor-not-allowed'
              )}
            >
              {isSubmitting ? (
                <>
                  <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  <span>Processing...</span>
                </>
              ) : (
                <>
                  <Play className="w-5 h-5" />
                  <span>Generate Method Statement</span>
                </>
              )}
            </button>
          </motion.div>
        </div>
      </main>
    </div>
  )
}
