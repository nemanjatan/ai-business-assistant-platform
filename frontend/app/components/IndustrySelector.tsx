'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'

interface IndustrySelectorProps {
  onSelect: (industry: string) => void
  selectedIndustry: string
}

export default function IndustrySelector({ onSelect, selectedIndustry }: IndustrySelectorProps) {
  const [industries, setIndustries] = useState<string[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchIndustries()
  }, [])

  const fetchIndustries = async () => {
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await axios.get(`${apiUrl}/api/industries`)
      setIndustries(response.data.industries)
    } catch (error) {
      console.error('Error fetching industries:', error)
      // Fallback to default industries
      setIndustries(['contractor', 'lawyer', 'therapist', 'consultant', 'coach', 'real_estate'])
    } finally {
      setLoading(false)
    }
  }

  const formatIndustryName = (industry: string) => {
    return industry.split('_').map(word => 
      word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ')
  }

  if (loading) {
    return <div className="text-center py-4">Loading industries...</div>
  }

  return (
    <div>
      <h2 className="text-2xl font-semibold mb-4">Select Your Industry</h2>
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        {industries.map((industry) => (
          <button
            key={industry}
            onClick={() => onSelect(industry)}
            className={`p-4 rounded-lg border-2 transition-all ${
              selectedIndustry === industry
                ? 'border-blue-500 bg-blue-50 text-blue-700'
                : 'border-gray-200 hover:border-blue-300 hover:bg-gray-50'
            }`}
          >
            <div className="font-medium">{formatIndustryName(industry)}</div>
          </button>
        ))}
      </div>
      {selectedIndustry && (
        <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-lg">
          <span className="text-green-700 font-medium">
            Selected: {formatIndustryName(selectedIndustry)}
          </span>
        </div>
      )}
    </div>
  )
}

