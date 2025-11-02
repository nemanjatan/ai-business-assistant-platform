'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'

interface Industry {
  industry: string
  system_prompt: string
}

export default function AdminPanel() {
  const [industries, setIndustries] = useState<string[]>([])
  const [selectedIndustry, setSelectedIndustry] = useState<string>('')
  const [systemPrompt, setSystemPrompt] = useState<string>('')
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null)

  useEffect(() => {
    fetchIndustries()
  }, [])

  useEffect(() => {
    if (selectedIndustry) {
      fetchIndustryPrompt(selectedIndustry)
    }
  }, [selectedIndustry])

  const fetchIndustries = async () => {
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await axios.get(`${apiUrl}/api/industries`)
      setIndustries(response.data.industries)
    } catch (error) {
      console.error('Error fetching industries:', error)
    }
  }

  const fetchIndustryPrompt = async (industry: string) => {
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await axios.get(`${apiUrl}/api/industries/${industry}`)
      setSystemPrompt(response.data.system_prompt || '')
    } catch (error) {
      console.error('Error fetching prompt:', error)
      setSystemPrompt('')
    }
  }

  const handleSave = async () => {
    if (!selectedIndustry || !systemPrompt.trim()) {
      setMessage({ type: 'error', text: 'Please select an industry and enter a system prompt' })
      return
    }

    setLoading(true)
    setMessage(null)

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      await axios.post(`${apiUrl}/api/industries`, {
        industry: selectedIndustry,
        system_prompt: systemPrompt,
      })

      setMessage({ type: 'success', text: 'Industry prompt saved successfully!' })
      
      // Refresh industries list
      fetchIndustries()
    } catch (error) {
      console.error('Error saving prompt:', error)
      setMessage({ type: 'error', text: 'Failed to save prompt. Please try again.' })
    } finally {
      setLoading(false)
    }
  }

  const defaultPrompts: Record<string, string> = {
    contractor: `You are an AI assistant specialized in helping contractors manage their business. You provide advice on:
- Project management and scheduling
- Client communication and proposals
- Pricing and estimates
- Building codes and regulations
- Safety protocols and best practices
- Team management and subcontractors

Always be professional, practical, and safety-conscious in your responses.`,
    lawyer: `You are an AI assistant specialized in supporting legal professionals. You help with:
- Legal research and case analysis
- Document preparation and review
- Client communication and consultation
- Time tracking and billing
- Legal writing and briefs
- Case management

Always emphasize the importance of professional legal counsel and never provide specific legal advice.`,
    therapist: `You are an AI assistant specialized in supporting mental health professionals. You help with:
- Session planning and notes
- Treatment planning
- Client communication
- Professional development
- Practice management
- Ethical considerations

Always maintain confidentiality and emphasize the importance of professional mental health services.`,
  }

  const loadDefaultPrompt = () => {
    if (selectedIndustry && defaultPrompts[selectedIndustry]) {
      setSystemPrompt(defaultPrompts[selectedIndustry])
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 border-2 border-yellow-300">
      <h2 className="text-2xl font-semibold mb-4 text-yellow-800">Admin Panel - Manage Industry Prompts</h2>
      
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Select Industry
          </label>
          <div className="flex space-x-2">
            <select
              value={selectedIndustry}
              onChange={(e) => setSelectedIndustry(e.target.value)}
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">-- Select Industry --</option>
              {industries.map((industry) => (
                <option key={industry} value={industry}>
                  {industry.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ')}
                </option>
              ))}
            </select>
            {selectedIndustry && defaultPrompts[selectedIndustry] && (
              <button
                onClick={loadDefaultPrompt}
                className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300"
              >
                Load Default
              </button>
            )}
          </div>
        </div>

        {selectedIndustry && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              System Prompt
            </label>
            <textarea
              value={systemPrompt}
              onChange={(e) => setSystemPrompt(e.target.value)}
              rows={10}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 font-mono text-sm"
              placeholder="Enter the system prompt for this industry..."
            />
          </div>
        )}

        {message && (
          <div
            className={`p-3 rounded-lg ${
              message.type === 'success'
                ? 'bg-green-50 text-green-700 border border-green-200'
                : 'bg-red-50 text-red-700 border border-red-200'
            }`}
          >
            {message.text}
          </div>
        )}

        <button
          onClick={handleSave}
          disabled={loading || !selectedIndustry || !systemPrompt.trim()}
          className="w-full px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? 'Saving...' : 'Save Industry Prompt'}
        </button>
      </div>
    </div>
  )
}

