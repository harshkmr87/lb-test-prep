import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Target, Play, Clock } from 'lucide-react'

interface Case {
  id: string
  title: string
  case_type: string
  estimated_duration: number
}

export function CaseSelectionPage() {
  const navigate = useNavigate()
  const [cases, setCases] = useState<Case[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchCases()
  }, [])

  const fetchCases = async () => {
    try {
      const response = await fetch('/api/cases')
      if (response.ok) {
        const data = await response.json()
        setCases(data)
      }
    } catch (error) {
      console.error('Failed to fetch cases:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleStartInterview = (caseId: string) => {
    navigate(`/interview?caseId=${caseId}`)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="mx-auto w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mb-4">
            <img src="/avologo.svg" alt="AvoCase Prep Logo" className="w-10 h-10" />
          </div>
          <h1 className="text-4xl font-bold text-slate-800 mb-2">
            Full Case Practice
          </h1>
          <p className="text-lg text-slate-600 mb-6">
            Select a case study to begin your practice interview
          </p>
        </div>

        {/* Cases Grid */}
        {loading ? (
          <div className="flex justify-center items-center py-12">
            <div className="text-lg text-slate-600">Loading cases...</div>
          </div>
        ) : cases.length === 0 ? (
          <div className="flex justify-center items-center py-12">
            <div className="text-lg text-slate-600">No cases available</div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 max-w-7xl mx-auto">
            {cases.map((case_) => (
              <Card key={case_.id} className="group hover:shadow-xl transition-all duration-300 border-0 bg-white/80 backdrop-blur-sm hover:bg-white">
                <CardHeader className="pb-4">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <CardTitle className="text-lg font-semibold text-slate-800 mb-2 group-hover:text-blue-600 transition-colors">
                        {case_.title}
                      </CardTitle>
                      <div className="flex items-center gap-2 text-sm text-slate-500 mb-2">
                        <span className="px-2 py-1 bg-slate-100 rounded-full">
                          {case_.case_type.replace('_', ' ')}
                        </span>
                        <span className="flex items-center gap-1">
                          <Clock className="w-3 h-3" />
                          {case_.estimated_duration} min
                        </span>
                      </div>
                    </div>
                  </div>
                </CardHeader>
                
                <CardContent className="pt-0">
                  <Button
                    onClick={() => handleStartInterview(case_.id)}
                    className="w-full bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 shadow-lg hover:shadow-xl transition-all duration-200 group-hover:scale-105"
                  >
                    <Play className="w-4 h-4 mr-2" />
                    Start Interview
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {/* Features Info */}
        <div className="mt-12 max-w-4xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="flex items-center space-x-3 p-4 bg-white/50 rounded-lg">
              <Target className="w-6 h-6 text-blue-500" />
              <span className="text-slate-700 font-medium">
                Voice interaction enabled by default
              </span>
            </div>
            <div className="flex items-center space-x-3 p-4 bg-white/50 rounded-lg">
              <Play className="w-6 h-6 text-blue-500" />
              <span className="text-slate-700 font-medium">
                Real-time feedback and scoring
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
