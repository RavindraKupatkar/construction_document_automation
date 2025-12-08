'use client'

import React, { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, X, FileText, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { cn, formatFileSize } from '@/lib/utils'
import { UploadedFile } from '@/store/document-store'

interface FileUploadProps {
  files: UploadedFile[]
  onFilesAdded: (files: File[]) => void
  onFileRemoved: (id: string) => void
  accept?: Record<string, string[]>
  maxFiles?: number
  maxSize?: number
  title: string
  description?: string
  className?: string
  showOcrStatus?: boolean
}

export function FileUpload({
  files,
  onFilesAdded,
  onFileRemoved,
  accept,
  maxFiles = 10,
  maxSize = 10 * 1024 * 1024, // 10MB
  title,
  description,
  className,
  showOcrStatus = false,
}: FileUploadProps) {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      onFilesAdded(acceptedFiles)
    },
    [onFilesAdded]
  )

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept,
    maxFiles,
    maxSize,
    multiple: maxFiles > 1,
  })

  const getOcrStatusIcon = (status?: UploadedFile['ocrStatus'], confidence?: number) => {
    switch (status) {
      case 'complete':
        return (
          <div className="flex items-center gap-1.5 text-green-600 text-xs font-medium">
            <CheckCircle className="w-4 h-4" />
            <span>{confidence ? `${Math.round(confidence * 100)}%` : 'Complete'}</span>
          </div>
        )
      case 'processing':
        return (
          <div className="flex items-center gap-1.5 text-blue-600 text-xs font-medium">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Processing...</span>
          </div>
        )
      case 'error':
        return (
          <div className="flex items-center gap-1.5 text-red-600 text-xs font-medium">
            <AlertCircle className="w-4 h-4" />
            <span>Error</span>
          </div>
        )
      case 'pending':
        return (
          <div className="flex items-center gap-1.5 text-slate-400 text-xs font-medium">
            <FileText className="w-4 h-4" />
            <span>Pending</span>
          </div>
        )
      default:
        return null
    }
  }

  return (
    <div className={cn('space-y-4', className)}>
      <div>
        <h3 className="text-sm font-semibold text-slate-900 mb-1">{title}</h3>
        {description && <p className="text-xs text-slate-600">{description}</p>}
      </div>

      <div
        {...getRootProps()}
        className={cn(
          'relative border-2 border-dashed rounded-xl p-8 transition-all duration-200 cursor-pointer',
          'hover:border-primary-500 hover:bg-slate-50/50',
          isDragActive && 'border-primary-500 bg-primary-50/50 scale-[1.02]',
          isDragReject && 'border-red-500 bg-red-50/50',
          files.length === 0 && 'min-h-[200px] flex items-center justify-center'
        )}
      >
        <input {...getInputProps()} />

        {files.length === 0 ? (
          <div className="text-center">
            <motion.div
              initial={{ scale: 1 }}
              animate={{ scale: isDragActive ? 1.1 : 1 }}
              className="mx-auto w-16 h-16 mb-4 rounded-2xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center shadow-lg"
            >
              <Upload className="w-8 h-8 text-white" />
            </motion.div>
            <p className="text-sm font-medium text-slate-900 mb-1">
              {isDragActive ? 'Drop files here' : 'Drag & drop files here'}
            </p>
            <p className="text-xs text-slate-500">or click to browse</p>
            <p className="text-xs text-slate-400 mt-2">
              Max {maxFiles} file{maxFiles > 1 ? 's' : ''} • {formatFileSize(maxSize)} each
            </p>
          </div>
        ) : (
          <div className="space-y-2">
            <AnimatePresence mode="popLayout">
              {files.map((file) => (
                <motion.div
                  key={file.id}
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                  className="flex items-center gap-3 p-3 bg-white border border-slate-200 rounded-lg hover:border-slate-300 transition-colors group"
                >
                  {file.preview && (
                    <img
                      src={file.preview}
                      alt={file.name}
                      className="w-12 h-12 object-cover rounded-md border border-slate-200"
                    />
                  )}
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-slate-900 truncate">{file.name}</p>
                    <div className="flex items-center gap-3 mt-1">
                      <p className="text-xs text-slate-500">{formatFileSize(file.size)}</p>
                      {showOcrStatus && getOcrStatusIcon(file.ocrStatus, file.ocrConfidence)}
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation()
                      onFileRemoved(file.id)
                    }}
                    className="p-1.5 rounded-lg hover:bg-red-50 text-slate-400 hover:text-red-600 transition-colors opacity-0 group-hover:opacity-100"
                  >
                    <X className="w-4 h-4" />
                  </button>
                </motion.div>
              ))}
            </AnimatePresence>

            {files.length < maxFiles && (
              <div className="mt-3 pt-3 border-t border-dashed border-slate-200">
                <p className="text-xs text-center text-slate-500">
                  Drop more files or click to add ({files.length}/{maxFiles})
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
