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

export default function GenerateNCR() {
  const router = useRouter()
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const {
    wirImages,
    addWirImage,
    removeWirImage,
    setPipelineState,
    clearUploads,
  } = useDocumentStore()

  const handleSubmit = async () => {
    if (wirImages.length === 0) {
      setError('Please upload at least one WIR image')
      return
    }

    setIsSubmitting(true)
    setError(null)

    try {
      const formData = new FormData()
      
      // Add WIR images
      wirImages.forEach((wirFile) => {
        formData.append('wir_images', wirFile.file)
      })

      formData.append('document_type', 'NCR')

      // Call API
      const response = await apiClient.runPipeline(formData)

      // Update pipeline state
      setPipelineState({
        currentStep: 'ocr_extracting',
        progress: 0,
        documentType: 'NCR',
      })

      // Navigate to results page with pipeline ID
      router.push(`/results/${response.pipeline_id}`)
    } catch (err: any) {
      console.error('NCR generation error:', err)
      const errorMessage = err.message || err.toString() || 'Failed to start processing'
      setError(errorMessage)
    } finally {
      setIsSubmitting(false)
    }
  }

  const canSubmit = wirImages.length > 0 && !isSubmitting

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-slate-50">
      {/* Header */}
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

      {/* Main Content */}
      <main className="max-w-5xl mx-auto px-6 lg:px-8 py-12">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-red-50 border border-red-200 rounded-xl mb-4">
            <span className="text-sm font-bold text-red-700">NCR Generator</span>
          </div>
          <h1 className="text-4xl font-bold text-slate-900 mb-4">
            Generate Non-Conformance Report
          </h1>
          <p className="text-lg text-slate-600 max-w-2xl">
            Upload WIR images and project documents to automatically generate a comprehensive
            NCR with AI-powered analysis.
          </p>
        </motion.div>

        {/* Error Alert */}
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8 p-4 bg-red-50 border-l-4 border-red-500 rounded-xl flex items-start gap-3"
          >
            <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold text-red-900 text-sm">Error</p>
              <p className="text-red-700 text-sm">{error}</p>
            </div>
          </motion.div>
        )}

        {/* Upload Sections */}
        <div className="space-y-8">
          {/* WIR Images - Required */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-white rounded-2xl border-2 border-slate-200 p-8 shadow-lg"
          >
            <div className="mb-6">
              <div className="flex items-center gap-2 mb-2">
                <h2 className="text-xl font-bold text-slate-900">WIR Images</h2>
                <span className="px-2 py-0.5 bg-red-100 text-red-700 text-xs font-bold rounded">
                  REQUIRED
                </span>
              </div>
              <p className="text-sm text-slate-600">
                Upload Work Inspection Report images. Supports PNG, JPG, and PDF formats.
              </p>
            </div>

            <FileUpload
              files={wirImages}
              onFilesAdded={(files) => files.forEach((f) => addWirImage(f))}
              onFileRemoved={removeWirImage}
              accept={{ 'image/*': ['.png', '.jpg', '.jpeg'], 'application/pdf': ['.pdf'] }}
              maxFiles={10}
              maxSize={10 * 1024 * 1024}
              title="Drag & drop WIR images"
              description="Or click to browse • Up to 10 files • Max 10MB each"
              showOcrStatus
            />
          </motion.div>

          {/* Submit Button */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="flex items-center justify-between p-6 bg-gradient-to-r from-slate-50 to-white rounded-2xl border-2 border-slate-200"
          >
            <div>
              <p className="font-semibold text-slate-900 mb-1">Ready to generate?</p>
              <p className="text-sm text-slate-600">
                {wirImages.length} WIR image{wirImages.length !== 1 ? 's' : ''} ready for processing
              </p>
            </div>

            <button
              onClick={handleSubmit}
              disabled={!canSubmit}
              className={cn(
                'inline-flex items-center gap-3 px-8 py-4 rounded-xl font-semibold text-white transition-all duration-200',
                'shadow-lg hover:shadow-xl hover:-translate-y-0.5',
                canSubmit
                  ? 'bg-gradient-to-r from-red-500 to-rose-600 hover:from-red-600 hover:to-rose-700'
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
                  <span>Generate NCR</span>
                </>
              )}
            </button>
          </motion.div>
        </div>
      </main>
    </div>
  )
}
