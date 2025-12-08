'use client'

import React from 'react'
import { motion } from 'framer-motion'
import { Loader2, CheckCircle2, AlertCircle } from 'lucide-react'
import { cn, getStepLabel } from '@/lib/utils'
import { ProcessingStep } from '@/store/document-store'

interface ProgressIndicatorProps {
  currentStep: ProcessingStep
  progress: number
  estimatedTimeRemaining?: number
  error?: string
  className?: string
}

const steps: ProcessingStep[] = [
  'ocr_extracting',
  'parsing_project_data',
  'generating_document',
  'finalizing_docx',
]

export function ProgressIndicator({
  currentStep,
  progress,
  estimatedTimeRemaining,
  error,
  className,
}: ProgressIndicatorProps) {
  const isComplete = currentStep === 'complete'
  const hasError = currentStep === 'error' || !!error

  const getStepStatus = (step: ProcessingStep) => {
    const currentIndex = steps.indexOf(currentStep)
    const stepIndex = steps.indexOf(step)

    if (hasError && stepIndex === currentIndex) return 'error'
    if (isComplete || stepIndex < currentIndex) return 'complete'
    if (stepIndex === currentIndex) return 'processing'
    return 'pending'
  }

  return (
    <div className={cn('space-y-6', className)}>
      {/* Progress Bar */}
      <div className="space-y-3">
        <div className="flex items-center justify-between text-sm">
          <span className="font-medium text-slate-900">
            {hasError ? 'Processing Failed' : isComplete ? 'Complete!' : 'Processing...'}
          </span>
          <span className="text-slate-600 font-mono">{Math.round(progress)}%</span>
        </div>

        <div className="relative h-3 bg-slate-100 rounded-full overflow-hidden">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.5, ease: 'easeOut' }}
            className={cn(
              'absolute inset-y-0 left-0 rounded-full',
              hasError
                ? 'bg-gradient-to-r from-red-500 to-red-600'
                : isComplete
                ? 'bg-gradient-to-r from-green-500 to-emerald-600'
                : 'bg-gradient-to-r from-primary-500 via-primary-600 to-primary-700'
            )}
          >
            {!hasError && !isComplete && (
              <motion.div
                className="absolute inset-0 bg-gradient-to-r from-transparent via-white/30 to-transparent"
                animate={{ x: ['-100%', '200%'] }}
                transition={{
                  duration: 1.5,
                  repeat: Infinity,
                  ease: 'linear',
                }}
              />
            )}
          </motion.div>
        </div>

        {estimatedTimeRemaining && estimatedTimeRemaining > 0 && !hasError && !isComplete && (
          <p className="text-xs text-slate-500 text-right">
            Estimated time: {Math.round(estimatedTimeRemaining)}s remaining
          </p>
        )}
      </div>

      {/* Steps */}
      <div className="space-y-3">
        {steps.map((step, index) => {
          const status = getStepStatus(step)

          return (
            <motion.div
              key={step}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.1 }}
              className={cn(
                'flex items-start gap-4 p-4 rounded-xl border-2 transition-all duration-300',
                status === 'processing' && 'border-primary-200 bg-primary-50/50 shadow-lg shadow-primary-100',
                status === 'complete' && 'border-green-200 bg-green-50/30',
                status === 'error' && 'border-red-200 bg-red-50/50',
                status === 'pending' && 'border-slate-200 bg-slate-50/30'
              )}
            >
              <div className="flex-shrink-0 mt-0.5">
                {status === 'processing' && (
                  <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center shadow-lg">
                    <Loader2 className="w-5 h-5 text-white animate-spin" />
                  </div>
                )}
                {status === 'complete' && (
                  <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center shadow-lg">
                    <CheckCircle2 className="w-5 h-5 text-white" />
                  </div>
                )}
                {status === 'error' && (
                  <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-red-500 to-red-600 flex items-center justify-center shadow-lg">
                    <AlertCircle className="w-5 h-5 text-white" />
                  </div>
                )}
                {status === 'pending' && (
                  <div className="w-10 h-10 rounded-xl border-2 border-dashed border-slate-300 flex items-center justify-center">
                    <span className="text-sm font-bold text-slate-400">{index + 1}</span>
                  </div>
                )}
              </div>

              <div className="flex-1 min-w-0">
                <h4
                  className={cn(
                    'text-sm font-semibold mb-1',
                    status === 'processing' && 'text-primary-900',
                    status === 'complete' && 'text-green-900',
                    status === 'error' && 'text-red-900',
                    status === 'pending' && 'text-slate-500'
                  )}
                >
                  {getStepLabel(step)}
                </h4>
                {status === 'processing' && (
                  <p className="text-xs text-primary-700">In progress...</p>
                )}
                {status === 'complete' && (
                  <p className="text-xs text-green-700">Completed successfully</p>
                )}
                {status === 'error' && error && (
                  <p className="text-xs text-red-700">{error}</p>
                )}
              </div>
            </motion.div>
          )
        })}
      </div>
    </div>
  )
}
