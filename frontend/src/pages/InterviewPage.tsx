import { useState, useEffect, useRef } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Mic, MicOff, Phone, Clock, User } from 'lucide-react'

interface Message {
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
}

interface Case {
  id: string
  title: string
  case_type: string
  difficulty: string
  estimated_duration: number
}

export function InterviewPage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const caseId = searchParams.get('caseId')
  
  // State management
  const [isReady, setIsReady] = useState(false)
  const [isInterviewActive, setIsInterviewActive] = useState(false)
  const [isMuted, setIsMuted] = useState(false)
  const [isRecording, setIsRecording] = useState(false)
  const [caseData, setCaseData] = useState<Case | null>(null)
  const [sessionId, setSessionId] = useState<string>('')
  const [messages, setMessages] = useState<Message[]>([])
  const [elapsedTime, setElapsedTime] = useState(0)
  const [isConnecting, setIsConnecting] = useState(false)
  
  // Refs
  const wsRef = useRef<WebSocket | null>(null)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const audioContextRef = useRef<AudioContext | null>(null)
  const timerIntervalRef = useRef<number | null>(null)
  const transcriptEndRef = useRef<HTMLDivElement>(null)

  // Fetch case data
  useEffect(() => {
    if (!caseId) {
      navigate('/')
      return
    }
    
    const fetchCase = async () => {
      try {
        const response = await fetch(`/api/cases/${caseId}`)
        if (response.ok) {
          const data = await response.json()
          setCaseData(data)
        } else {
          navigate('/')
        }
      } catch (error) {
        console.error('Failed to fetch case:', error)
        navigate('/')
      }
    }
    
    fetchCase()
  }, [caseId, navigate])

  // Auto-scroll transcript
  useEffect(() => {
    transcriptEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Timer
  useEffect(() => {
    if (isInterviewActive) {
      timerIntervalRef.current = window.setInterval(() => {
        setElapsedTime(prev => prev + 1)
      }, 1000)
    } else if (timerIntervalRef.current) {
      clearInterval(timerIntervalRef.current)
    }
    
    return () => {
      if (timerIntervalRef.current) {
        clearInterval(timerIntervalRef.current)
      }
    }
  }, [isInterviewActive])

  // Format time as MM:SS
  const formatTime = (seconds: number): string => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }

  // Request microphone permission and start interview
  const handleStartInterview = async () => {
    setIsConnecting(true)
    
    try {
      // Request microphone permission
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      
      // Create interview session
      const sessionResponse = await fetch('/api/interviews', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ case_id: caseId })
      })
      
      if (!sessionResponse.ok) {
        throw new Error('Failed to create session')
      }
      
      const session = await sessionResponse.json()
      setSessionId(session.id)
      
      // Start realtime session
      await fetch(`/api/interviews/realtime/session/${session.id}/start`, {
        method: 'POST'
      })
      
      // Connect WebSocket
      const ws = new WebSocket(`ws://localhost:8000/api/interviews/realtime/${session.id}`)
      wsRef.current = ws
      
      ws.onopen = () => {
        console.log('✅ WebSocket connected to backend')
        // Don't set ready yet - wait for backend confirmation
      }
      
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data)
        console.log('📨 Received message:', data.type, data)
        
        // Handle connection confirmation
        if (data.type === 'connected') {
          console.log('✅ Backend ready, starting interview')
          setIsReady(true)
          setIsInterviewActive(true)
          setIsConnecting(false)
          
          // Setup audio recording after backend confirms ready
          setupAudioRecording(stream)
        } else {
          handleWebSocketMessage(data)
        }
      }
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        setIsConnecting(false)
      }
      
      ws.onclose = () => {
        console.log('WebSocket closed')
        setIsInterviewActive(false)
      }
      
    } catch (error) {
      console.error('Failed to start interview:', error)
      alert('Failed to access microphone. Please grant permission and try again.')
      setIsConnecting(false)
    }
  }

  // Setup audio recording
  const setupAudioRecording = (stream: MediaStream) => {
    try {
      console.log('🎤 Setting up audio recording...')
      
      const audioContext = new AudioContext({ sampleRate: 24000 })
      audioContextRef.current = audioContext
      console.log('✅ AudioContext created')
      
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm'
      })
      mediaRecorderRef.current = mediaRecorder
      console.log('✅ MediaRecorder created')
      
      mediaRecorder.ondataavailable = async (event) => {
        if (event.data.size > 0 && wsRef.current?.readyState === WebSocket.OPEN && !isMuted) {
          console.log('🎵 Audio chunk available, size:', event.data.size)
          
          // Convert blob to base64
          const reader = new FileReader()
          reader.onloadend = () => {
            const base64data = (reader.result as string).split(',')[1]
            
            console.log('📤 Sending audio chunk to backend')
            wsRef.current?.send(JSON.stringify({
              type: 'audio',
              audio: base64data,
              completed: false
            }))
          }
          reader.readAsDataURL(event.data)
        }
      }
      
      mediaRecorder.onerror = (error) => {
        console.error('❌ MediaRecorder error:', error)
      }
      
      // Start recording in chunks
      mediaRecorder.start(100) // 100ms chunks
      setIsRecording(true)
      console.log('✅ Recording started!')
      
    } catch (error) {
      console.error('❌ Failed to setup audio recording:', error)
    }
  }

  // Handle WebSocket messages
  const handleWebSocketMessage = (data: any) => {
    switch (data.type) {
      case 'connected':
        console.log('✅ Ready for audio streaming')
        break
        
      case 'transcript':
        console.log('📝 User transcript:', data.text)
        // User's transcript
        addMessage(data.role, data.text)
        break
        
      case 'response_text_delta':
        console.log('💬 AI response delta:', data.text)
        // AI response text (streaming)
        // We'll accumulate this and add when complete
        break
        
      case 'audio_response':
        console.log('🔊 Received audio response chunk')
        // Play audio response
        playAudioChunk(data.audio)
        break
        
      case 'response_completed':
        console.log('✅ Response completed')
        break
        
      case 'error':
        console.error('❌ Server error:', data.message)
        alert(`Error: ${data.message}`)
        break
        
      default:
        console.log('📨 Unhandled message type:', data.type)
    }
  }

  // Add message to transcript
  const addMessage = (role: 'user' | 'assistant', content: string) => {
    setMessages(prev => [...prev, {
      role,
      content,
      timestamp: new Date()
    }])
  }

  // Play audio chunk
  const playAudioChunk = async (base64Audio: string) => {
    try {
      const audioData = atob(base64Audio)
      const arrayBuffer = new ArrayBuffer(audioData.length)
      const view = new Uint8Array(arrayBuffer)
      
      for (let i = 0; i < audioData.length; i++) {
        view[i] = audioData.charCodeAt(i)
      }
      
      if (audioContextRef.current) {
        const audioBuffer = await audioContextRef.current.decodeAudioData(arrayBuffer)
        const source = audioContextRef.current.createBufferSource()
        source.buffer = audioBuffer
        source.connect(audioContextRef.current.destination)
        source.start()
      }
    } catch (error) {
      console.error('Failed to play audio:', error)
    }
  }

  // Toggle mute
  const handleToggleMute = () => {
    setIsMuted(!isMuted)
    
    if (mediaRecorderRef.current) {
      if (!isMuted) {
        mediaRecorderRef.current.pause()
      } else {
        mediaRecorderRef.current.resume()
      }
    }
  }

  // End interview
  const handleEndInterview = async () => {
    // Stop recording
    if (mediaRecorderRef.current?.state === 'recording') {
      mediaRecorderRef.current.stop()
    }
    
    // Close WebSocket
    if (wsRef.current) {
      wsRef.current.send(JSON.stringify({ type: 'stop' }))
      wsRef.current.close()
    }
    
    // Stop audio context
    if (audioContextRef.current) {
      await audioContextRef.current.close()
    }
    
    // End session
    if (sessionId) {
      await fetch(`/api/interviews/${sessionId}/end`, {
        method: 'POST'
      })
    }
    
    setIsInterviewActive(false)
    
    // Navigate to report page
    if (sessionId) {
      navigate(`/report?sessionId=${sessionId}`)
    } else {
      navigate('/')
    }
  }

  // Preparation screen
  if (!isReady && !isInterviewActive) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
        <Card className="max-w-2xl w-full shadow-xl">
          <CardHeader className="text-center">
            <div className="mx-auto w-20 h-20 bg-blue-100 rounded-full flex items-center justify-center mb-4">
              <img src="/avologo.svg" alt="AvoCase Prep" className="w-12 h-12" />
            </div>
            <CardTitle className="text-3xl font-bold text-slate-800">
              Get Ready for Your Interview
            </CardTitle>
          </CardHeader>
          
          <CardContent className="space-y-6">
            {caseData && (
              <div className="p-4 bg-slate-50 rounded-lg border">
                <h3 className="font-semibold text-lg mb-2">{caseData.title}</h3>
                <div className="flex gap-2 text-sm text-slate-600">
                  <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded-full">
                    {caseData.case_type.replace('_', ' ')}
                  </span>
                  <span className="px-2 py-1 bg-slate-100 rounded-full">
                    {caseData.difficulty}
                  </span>
                  <span className="px-2 py-1 bg-slate-100 rounded-full flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    {caseData.estimated_duration} min
                  </span>
                </div>
              </div>
            )}
            
            <div className="space-y-4">
              <h4 className="font-semibold text-slate-800">Before you begin:</h4>
              
              <div className="space-y-3">
                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                    1
                  </div>
                  <div>
                    <p className="font-medium">Set aside {caseData?.estimated_duration || 30} minutes</p>
                    <p className="text-sm text-slate-600">Find a quiet space where you won't be interrupted</p>
                  </div>
                </div>
                
                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                    2
                  </div>
                  <div>
                    <p className="font-medium">Enable your microphone</p>
                    <p className="text-sm text-slate-600">We'll ask for permission to use your microphone</p>
                  </div>
                </div>
                
                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                    3
                  </div>
                  <div>
                    <p className="font-medium">Speak clearly and naturally</p>
                    <p className="text-sm text-slate-600">The AI interviewer will listen and respond in real-time</p>
                  </div>
                </div>
                
                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                    4
                  </div>
                  <div>
                    <p className="font-medium">Take your time</p>
                    <p className="text-sm text-slate-600">Think through your approach before answering</p>
                  </div>
                </div>
              </div>
            </div>
            
            <Button
              onClick={handleStartInterview}
              disabled={isConnecting}
              className="w-full h-14 text-lg font-semibold bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800"
            >
              {isConnecting ? 'Connecting...' : 'Start Interview'}
            </Button>
            
            <Button
              onClick={() => navigate('/')}
              variant="outline"
              className="w-full"
            >
              Go Back
            </Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  // Interview screen
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      {/* Header */}
      <div className="bg-white border-b shadow-sm">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <img src="/avologo.svg" alt="AvoCase Prep" className="w-8 h-8" />
              <div>
                <h1 className="text-xl font-bold text-slate-800">
                  {caseData?.title || 'Case Interview'}
                </h1>
                <p className="text-sm text-slate-600">
                  {caseData?.case_type.replace('_', ' ')} • {caseData?.difficulty}
                </p>
              </div>
            </div>
            
            {/* Timer */}
            <div className="flex items-center gap-2 px-4 py-2 bg-slate-100 rounded-lg">
              <Clock className="w-5 h-5 text-slate-600" />
              <span className="text-2xl font-mono font-semibold text-slate-800">
                {formatTime(elapsedTime)}
              </span>
            </div>
          </div>
        </div>
      </div>
      
      {/* Main Content */}
      <div className="container mx-auto px-4 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-[calc(100vh-200px)]">
          
          {/* Left Column - Video Call Area */}
          <div className="lg:col-span-2 space-y-4">
            {/* Interviewer "Video" */}
            <Card className="h-full flex flex-col">
              <CardContent className="flex-1 flex flex-col items-center justify-center p-8">
                <div className="relative">
                  {/* Animated ring when speaking */}
                  <div className={`absolute inset-0 rounded-full ${isRecording && !isMuted ? 'animate-ping bg-blue-400 opacity-20' : ''}`} />
                  
                  {/* Avatar circle */}
                  <div className="relative w-48 h-48 bg-gradient-to-br from-blue-500 to-blue-600 rounded-full flex items-center justify-center shadow-2xl">
                    <img src="/avologo.svg" alt="AI Interviewer" className="w-24 h-24" />
                  </div>
                  
                  {/* Status indicator */}
                  <div className="absolute bottom-2 right-2 w-6 h-6 bg-green-500 rounded-full border-4 border-white" />
                </div>
                
                <div className="mt-8 text-center">
                  <h3 className="text-2xl font-semibold text-slate-800 mb-2">
                    Anna
                  </h3>
                  <p className="text-slate-600">
                    AI Case Interviewer
                  </p>
                  
                  {isMuted && (
                    <div className="mt-4 px-4 py-2 bg-amber-100 text-amber-800 rounded-full inline-flex items-center gap-2">
                      <MicOff className="w-4 h-4" />
                      You are muted
                    </div>
                  )}
                </div>
              </CardContent>
              
              {/* Controls */}
              <div className="p-6 bg-slate-50 border-t flex items-center justify-center gap-4">
                <Button
                  onClick={handleToggleMute}
                  variant={isMuted ? 'destructive' : 'outline'}
                  size="lg"
                  className="rounded-full w-14 h-14"
                >
                  {isMuted ? <MicOff className="w-6 h-6" /> : <Mic className="w-6 h-6" />}
                </Button>
                
                <Button
                  onClick={handleEndInterview}
                  variant="destructive"
                  size="lg"
                  className="rounded-full w-14 h-14 bg-red-500 hover:bg-red-600"
                >
                  <Phone className="w-6 h-6 rotate-135" />
                </Button>
              </div>
            </Card>
          </div>
          
          {/* Right Column - Transcript */}
          <div className="lg:col-span-1">
            <Card className="h-full flex flex-col">
              <CardHeader className="border-b">
                <CardTitle className="text-lg">Conversation Transcript</CardTitle>
              </CardHeader>
              
              <CardContent className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.length === 0 ? (
                  <div className="text-center text-slate-500 mt-8">
                    <User className="w-12 h-12 mx-auto mb-3 opacity-30" />
                    <p className="text-sm">
                      Start speaking to see the transcript here
                    </p>
                  </div>
                ) : (
                  messages.map((message, index) => (
                    <div
                      key={index}
                      className={`flex gap-3 ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
                    >
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                        message.role === 'user' 
                          ? 'bg-slate-200' 
                          : 'bg-blue-500'
                      }`}>
                        {message.role === 'user' ? (
                          <User className="w-4 h-4 text-slate-600" />
                        ) : (
                          <img src="/avologo.svg" alt="AI" className="w-5 h-5" />
                        )}
                      </div>
                      
                      <div className={`flex-1 ${message.role === 'user' ? 'text-right' : 'text-left'}`}>
                        <div className={`inline-block px-4 py-2 rounded-2xl ${
                          message.role === 'user'
                            ? 'bg-blue-600 text-white'
                            : 'bg-slate-100 text-slate-800'
                        }`}>
                          <p className="text-sm">{message.content}</p>
                        </div>
                        <p className="text-xs text-slate-500 mt-1 px-2">
                          {message.timestamp.toLocaleTimeString()}
                        </p>
                      </div>
                    </div>
                  ))
                )}
                <div ref={transcriptEndRef} />
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}