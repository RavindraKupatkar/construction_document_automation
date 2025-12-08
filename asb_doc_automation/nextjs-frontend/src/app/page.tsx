'use client'

import React from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import {
  FileText,
  FileCheck,
  ClipboardList,
  ArrowRight,
  Clock,
  TrendingUp,
  Database,
} from 'lucide-react'
import { useDocumentStore } from '@/store/document-store'
import { DocumentType } from '@/store/document-store'
import { cn, formatFileSize, getFileIcon } from '@/lib/utils'

const documentTypes = [
  {
    id: 'NCR' as DocumentType,
    title: 'Generate NCR',
    description: 'Non-Conformance Report from WIR inspection data',
    icon: FileCheck,
    gradient: 'from-red-500 to-rose-600',
    lightGradient: 'from-red-50 to-rose-50',
    href: '/generate/ncr',
  },
  {
    id: 'METHOD_STATEMENT' as DocumentType,
    title: 'Generate Method Statement',
    description: 'Comprehensive work procedure documentation',
    icon: ClipboardList,
    gradient: 'from-blue-500 to-indigo-600',
    lightGradient: 'from-blue-50 to-indigo-50',
    href: '/generate/method-statement',
  },
  {
    id: 'RFI' as DocumentType,
    title: 'Generate RFI',
    description: 'Request for Information from project queries',
    icon: FileText,
    gradient: 'from-green-500 to-emerald-600',
    lightGradient: 'from-green-50 to-emerald-50',
    href: '/generate/rfi',
  },
]

export default function DashboardPage() {
  const recentDocuments = useDocumentStore((state) => state.recentDocuments)

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-slate-50">
      {/* Header */}
      <header className="border-b border-slate-200 bg-white/70 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 lg:px-8">
          <div className="flex items-center justify-between h-20">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center shadow-lg">
                <FileText className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-slate-900">
                  Document Automation Hub
                </h1>
                <p className="text-sm text-slate-600">AI-Powered Document Platform</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <Link 
                href="/history"
                className="flex items-center gap-2 px-4 py-2 bg-blue-50 hover:bg-blue-100 border border-blue-200 rounded-xl transition-colors"
              >
                <Database className="w-4 h-4 text-blue-600" />
                <span className="text-sm font-semibold text-blue-700">History</span>
              </Link>
              <div className="flex items-center gap-2 px-4 py-2 bg-green-50 border border-green-200 rounded-xl">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                <span className="text-sm font-semibold text-green-700">Online</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 lg:px-8 py-12">
        {/* Welcome Section */}
        <div className="mb-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <h2 className="text-4xl font-bold text-slate-900 mb-4">
              Welcome back 👋
            </h2>
            <p className="text-lg text-slate-600 max-w-2xl">
              Generate professional construction documents in seconds using AI-powered
              automation. Upload your WIR images and project data to get started.
            </p>
          </motion.div>
        </div>

        {/* Document Type Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          {documentTypes.map((type, index) => (
            <motion.div
              key={type.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 + 0.2 }}
            >
              <Link href={type.href}>
                <div
                  className={cn(
                    'group relative p-8 rounded-2xl border-2 border-slate-200',
                    'hover:border-transparent hover:shadow-2xl transition-all duration-300',
                    'cursor-pointer overflow-hidden card-hover'
                  )}
                >
                  {/* Background Gradient on Hover */}
                  <div
                    className={cn(
                      'absolute inset-0 bg-gradient-to-br opacity-0 group-hover:opacity-100 transition-opacity duration-300',
                      type.lightGradient
                    )}
                  />

                  {/* Content */}
                  <div className="relative z-10">
                    <div
                      className={cn(
                        'w-16 h-16 rounded-2xl bg-gradient-to-br flex items-center justify-center mb-6 shadow-lg',
                        'group-hover:scale-110 transition-transform duration-300',
                        type.gradient
                      )}
                    >
                      <type.icon className="w-8 h-8 text-white" strokeWidth={2} />
                    </div>

                    <h3 className="text-xl font-bold text-slate-900 mb-2">
                      {type.title}
                    </h3>
                    <p className="text-sm text-slate-600 mb-6">{type.description}</p>

                    <div className="flex items-center gap-2 text-primary-600 font-medium text-sm group-hover:gap-4 transition-all">
                      <span>Get Started</span>
                      <ArrowRight className="w-4 h-4" />
                    </div>
                  </div>
                </div>
              </Link>
            </motion.div>
          ))}
        </div>

        {/* Recent Documents */}
        {recentDocuments.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
            className="bg-white rounded-2xl border-2 border-slate-200 p-8 shadow-lg"
          >
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-slate-100 flex items-center justify-center">
                  <Clock className="w-5 h-5 text-slate-600" />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-slate-900">Recent Documents</h3>
                  <p className="text-sm text-slate-600">
                    Your last {recentDocuments.length} generated documents
                  </p>
                </div>
              </div>
            </div>

            <div className="space-y-3">
              {recentDocuments.map((doc, index) => (
                <motion.div
                  key={doc.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className="flex items-center justify-between p-4 rounded-xl border border-slate-200 hover:border-slate-300 hover:bg-slate-50 transition-all group"
                >
                  <div className="flex items-center gap-4">
                    <div className="text-3xl">{getFileIcon(doc.filename)}</div>
                    <div>
                      <p className="font-medium text-slate-900">{doc.filename}</p>
                      <p className="text-xs text-slate-500">
                        {doc.type} • Generated{' '}
                        {new Date(doc.generatedAt).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    {doc.qualityScore && (
                      <div className="flex items-center gap-2 px-3 py-1.5 bg-green-50 border border-green-200 rounded-lg">
                        <TrendingUp className="w-4 h-4 text-green-600" />
                        <span className="text-sm font-semibold text-green-700">
                          {Math.round(doc.qualityScore * 100)}%
                        </span>
                      </div>
                    )}
                    <a
                      href={doc.url}
                      download
                      className="px-4 py-2 bg-primary-50 text-primary-600 font-medium text-sm rounded-lg hover:bg-primary-100 transition-colors"
                    >
                      Download
                    </a>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}

        {/* Empty State */}
        {recentDocuments.length === 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
            className="text-center py-16 bg-slate-50 rounded-2xl border-2 border-dashed border-slate-300"
          >
            <div className="w-20 h-20 mx-auto mb-4 rounded-2xl bg-slate-200 flex items-center justify-center">
              <FileText className="w-10 h-10 text-slate-400" />
            </div>
            <h3 className="text-lg font-semibold text-slate-900 mb-2">
              No documents yet
            </h3>
            <p className="text-sm text-slate-600 mb-6 max-w-md mx-auto">
              Get started by generating your first document using one of the options above.
            </p>
          </motion.div>
        )}
      </main>
    </div>
  )
}
