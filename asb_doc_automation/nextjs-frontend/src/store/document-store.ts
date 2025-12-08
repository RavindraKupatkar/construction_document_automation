import { create } from 'zustand'
import { devtools, persist } from 'zustand/middleware'

export type DocumentType = 'NCR' | 'METHOD_STATEMENT' | 'RFI'

export type ProcessingStep =
  | 'idle'
  | 'ocr_extracting'
  | 'parsing_project_data'
  | 'generating_document'
  | 'finalizing_docx'
  | 'complete'
  | 'error'

export interface UploadedFile {
  id: string
  file: File
  name: string
  size: number
  type: string
  preview?: string
  ocrStatus?: 'pending' | 'processing' | 'complete' | 'error'
  ocrConfidence?: number
}

export interface GeneratedDocument {
  id: string
  type: DocumentType
  filename: string
  url: string
  generatedAt: Date
  qualityScore?: number
}

export interface PipelineState {
  currentStep: ProcessingStep
  progress: number
  estimatedTimeRemaining?: number
  error?: string
  documentType?: DocumentType
}

interface DocumentStore {
  // Upload state
  wirImages: UploadedFile[]
  boqFile: UploadedFile | null
  projectDetailsFile: UploadedFile | null
  
  // Processing state
  pipelineState: PipelineState
  
  // Generated documents
  generatedDocuments: GeneratedDocument[]
  recentDocuments: GeneratedDocument[]
  
  // Actions
  addWirImage: (file: File) => void
  removeWirImage: (id: string) => void
  setBoqFile: (file: File | null) => void
  setProjectDetailsFile: (file: File | null) => void
  updateOcrStatus: (fileId: string, status: UploadedFile['ocrStatus'], confidence?: number) => void
  
  setPipelineState: (state: Partial<PipelineState>) => void
  resetPipeline: () => void
  
  addGeneratedDocument: (doc: Omit<GeneratedDocument, 'id' | 'generatedAt'>) => void
  clearUploads: () => void
}

const initialPipelineState: PipelineState = {
  currentStep: 'idle',
  progress: 0,
}

export const useDocumentStore = create<DocumentStore>()(
  devtools(
    persist(
      (set, get) => ({
        wirImages: [],
        boqFile: null,
        projectDetailsFile: null,
        pipelineState: initialPipelineState,
        generatedDocuments: [],
        recentDocuments: [],

        addWirImage: (file: File) => {
          const id = Math.random().toString(36).substring(7)
          const newFile: UploadedFile = {
            id,
            file,
            name: file.name,
            size: file.size,
            type: file.type,
            preview: URL.createObjectURL(file),
            ocrStatus: 'pending',
          }
          set((state) => ({
            wirImages: [...state.wirImages, newFile],
          }))
        },

        removeWirImage: (id: string) =>
          set((state) => ({
            wirImages: state.wirImages.filter((f) => f.id !== id),
          })),

        setBoqFile: (file: File | null) =>
          set({
            boqFile: file
              ? {
                  id: Math.random().toString(36).substring(7),
                  file,
                  name: file.name,
                  size: file.size,
                  type: file.type,
                }
              : null,
          }),

        setProjectDetailsFile: (file: File | null) =>
          set({
            projectDetailsFile: file
              ? {
                  id: Math.random().toString(36).substring(7),
                  file,
                  name: file.name,
                  size: file.size,
                  type: file.type,
                }
              : null,
          }),

        updateOcrStatus: (fileId: string, status: UploadedFile['ocrStatus'], confidence?: number) =>
          set((state) => ({
            wirImages: state.wirImages.map((f) =>
              f.id === fileId ? { ...f, ocrStatus: status, ocrConfidence: confidence } : f
            ),
          })),

        setPipelineState: (state: Partial<PipelineState>) =>
          set((prev) => ({
            pipelineState: { ...prev.pipelineState, ...state },
          })),

        resetPipeline: () =>
          set({
            pipelineState: initialPipelineState,
          }),

        addGeneratedDocument: (doc) => {
          const newDoc: GeneratedDocument = {
            ...doc,
            id: Math.random().toString(36).substring(7),
            generatedAt: new Date(),
          }
          set((state) => ({
            generatedDocuments: [...state.generatedDocuments, newDoc],
            recentDocuments: [newDoc, ...state.recentDocuments].slice(0, 10),
          }))
        },

        clearUploads: () =>
          set({
            wirImages: [],
            boqFile: null,
            projectDetailsFile: null,
            pipelineState: initialPipelineState,
          }),
      }),
      {
        name: 'document-storage',
        partialize: (state) => ({
          recentDocuments: state.recentDocuments,
        }),
      }
    )
  )
)
