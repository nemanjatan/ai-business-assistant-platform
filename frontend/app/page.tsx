'use client'

import { useState, useEffect } from 'react'
import IndustrySelector from './components/IndustrySelector'
import FileUploader from './components/FileUploader'
import ChatInterface from './components/ChatInterface'
import AdminPanel from './components/AdminPanel'
import { v4 as uuidv4 } from 'uuid'

export default function Home() {
  const [selectedIndustry, setSelectedIndustry] = useState<string>('')
  const [sessionId, setSessionId] = useState<string>('')
  const [showAdmin, setShowAdmin] = useState(false)

  useEffect(() => {
    // Generate or retrieve session ID
    const storedSessionId = localStorage.getItem('sessionId')
    if (storedSessionId) {
      setSessionId(storedSessionId)
    } else {
      const newSessionId = uuidv4()
      setSessionId(newSessionId)
      localStorage.setItem('sessionId', newSessionId)
    }
  }, [])

  const handleIndustrySelect = (industry: string) => {
    setSelectedIndustry(industry)
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            DNA.cm
          </h1>
          <p className="text-gray-600">
            Personalized AI Business Assistant Platform
          </p>
          <button
            onClick={() => setShowAdmin(!showAdmin)}
            className="mt-4 text-sm text-gray-500 hover:text-gray-700 underline"
          >
            {showAdmin ? 'Hide Admin Panel' : 'Show Admin Panel'}
          </button>
        </header>

        {showAdmin && (
          <div className="mb-8">
            <AdminPanel />
          </div>
        )}

        <div className="max-w-6xl mx-auto">
          <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
            <IndustrySelector
              onSelect={handleIndustrySelect}
              selectedIndustry={selectedIndustry}
            />
          </div>

          {selectedIndustry && (
            <>
              <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
                <FileUploader
                  industry={selectedIndustry}
                  sessionId={sessionId}
                />
              </div>

              <div className="bg-white rounded-lg shadow-lg p-6">
                <ChatInterface
                  industry={selectedIndustry}
                  sessionId={sessionId}
                />
              </div>
            </>
          )}
        </div>
      </div>
    </main>
  )
}

