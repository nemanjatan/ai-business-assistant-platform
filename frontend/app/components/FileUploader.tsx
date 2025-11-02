'use client'

import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import axios from 'axios'
import { Upload, File, X, CheckCircle } from 'lucide-react'

interface FileUploaderProps {
  industry: string
  sessionId: string
}

interface UploadedFile {
  filename: string
  file_url: string
  status: 'uploading' | 'success' | 'error'
}

export default function FileUploader({ industry, sessionId }: FileUploaderProps) {
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([])
  const [uploading, setUploading] = useState(false)

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

    for (const file of acceptedFiles) {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('industry', industry)
      formData.append('session_id', sessionId)

      const tempFile: UploadedFile = {
        filename: file.name,
        file_url: '',
        status: 'uploading'
      }
      setUploadedFiles(prev => [...prev, tempFile])
      setUploading(true)

      try {
        const response = await axios.post(`${apiUrl}/api/upload`, formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        })

        setUploadedFiles(prev =>
          prev.map(f =>
            f.filename === file.name
              ? { ...f, status: 'success' as const, file_url: response.data.file_url }
              : f
          )
        )
      } catch (error) {
        console.error('Upload error:', error)
        setUploadedFiles(prev =>
          prev.map(f =>
            f.filename === file.name
              ? { ...f, status: 'error' as const }
              : f
          )
        )
      } finally {
        setUploading(false)
      }
    }
  }, [industry, sessionId])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'application/msword': ['.doc'],
      'text/plain': ['.txt'],
    },
    maxSize: 10 * 1024 * 1024, // 10MB
  })

  const removeFile = (filename: string) => {
    setUploadedFiles(prev => prev.filter(f => f.filename !== filename))
  }

  return (
    <div>
      <h2 className="text-2xl font-semibold mb-4">Upload Business Documents</h2>
      
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all ${
          isDragActive
            ? 'border-blue-500 bg-blue-50'
            : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
        } ${uploading ? 'opacity-50 cursor-not-allowed' : ''}`}
      >
        <input {...getInputProps()} disabled={uploading} />
        <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
        {isDragActive ? (
          <p className="text-blue-600">Drop the files here...</p>
        ) : (
          <div>
            <p className="text-gray-600 mb-2">
              Drag & drop files here, or click to select
            </p>
            <p className="text-sm text-gray-500">
              Supports PDF, DOCX, DOC, TXT (Max 10MB)
            </p>
          </div>
        )}
      </div>

      {uploadedFiles.length > 0 && (
        <div className="mt-6">
          <h3 className="text-lg font-medium mb-3">Uploaded Files</h3>
          <div className="space-y-2">
            {uploadedFiles.map((file, index) => (
              <div
                key={index}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
              >
                <div className="flex items-center space-x-3">
                  <File className="h-5 w-5 text-gray-400" />
                  <span className="text-sm font-medium">{file.filename}</span>
                  {file.status === 'uploading' && (
                    <span className="text-xs text-blue-600 animate-pulse">Uploading...</span>
                  )}
                  {file.status === 'success' && (
                    <CheckCircle className="h-4 w-4 text-green-500" />
                  )}
                  {file.status === 'error' && (
                    <span className="text-xs text-red-600">Upload failed</span>
                  )}
                </div>
                <button
                  onClick={() => removeFile(file.filename)}
                  className="text-gray-400 hover:text-red-500"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

