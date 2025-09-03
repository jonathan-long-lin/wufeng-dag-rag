'use client'

import { useState, useEffect, useRef } from 'react'
import { Search, Globe, BookOpen, Zap, MessageCircle, Send, User, Bot } from 'lucide-react'

interface SearchResult {
  collection: string
  language: string
  document: string
  metadata: {
    source: string
    start_position: number
    end_position: number
    embedding_model: string
  }
  distance: number
}

interface SearchResponse {
  query: string
  results: SearchResult[]
  total_results: number
}

interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  sources?: SearchResult[]
  timestamp: Date
}

interface ChatResponse {
  message: string
  response: string
  sources: SearchResult[]
  conversation_id: string
  language: string
}

const SAMPLE_QUERIES = [
  '林獻堂',
  'education',
  '文化',
  'Taiwan Cultural Association',
  '樟脑',
  'family history'
]

const LANGUAGE_OPTIONS = [
  { value: 'all', label: 'All Languages', flag: '🌐' },
  { value: 'zh', label: 'Chinese (中文)', flag: '🇹🇼' },
  { value: 'en', label: 'English', flag: '🇺🇸' },
  { value: 'ja', label: 'Japanese (日本語)', flag: '🇯🇵' }
]

export default function HomePage() {
  // Tab state
  const [activeTab, setActiveTab] = useState<'search' | 'chat'>('search')
  
  // Search state
  const [query, setQuery] = useState('')
  const [language, setLanguage] = useState('all')
  const [results, setResults] = useState<SearchResult[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [totalResults, setTotalResults] = useState(0)

  // Chat state
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([])
  const [chatInput, setChatInput] = useState('')
  const [chatLoading, setChatLoading] = useState(false)
  const [conversationId, setConversationId] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [chatMessages])

  const performSearch = async () => {
    if (!query.trim()) {
      alert('Please enter a search query')
      return
    }

    setLoading(true)
    setError('')

    try {
      const response = await fetch('/api/search', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: query.trim(),
          language,
          limit: 10
        })
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data: SearchResponse = await response.json()
      setResults(data.results)
      setTotalResults(data.total_results)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search failed')
    } finally {
      setLoading(false)
    }
  }

  const sendChatMessage = async () => {
    if (!chatInput.trim()) return

    const userMessage: ChatMessage = {
      role: 'user',
      content: chatInput.trim(),
      timestamp: new Date()
    }

    setChatMessages(prev => [...prev, userMessage])
    setChatInput('')
    setChatLoading(true)

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage.content,
          language: language === 'all' ? 'auto' : language,
          conversation_id: conversationId
        })
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data: ChatResponse = await response.json()
      
      if (!conversationId) {
        setConversationId(data.conversation_id)
      }

      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: data.response,
        sources: data.sources,
        timestamp: new Date()
      }

      setChatMessages(prev => [...prev, assistantMessage])
    } catch (err) {
      const errorMessage: ChatMessage = {
        role: 'assistant',
        content: `Sorry, I encountered an error: ${err instanceof Error ? err.message : 'Chat failed'}`,
        timestamp: new Date()
      }
      setChatMessages(prev => [...prev, errorMessage])
    } finally {
      setChatLoading(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      if (activeTab === 'search') {
        performSearch()
      } else {
        sendChatMessage()
      }
    }
  }

  const handleChatKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendChatMessage()
    }
  }

  const getLanguageBadge = (lang: string) => {
    const colors = {
      zh: 'bg-red-500',
      en: 'bg-blue-500',
      ja: 'bg-green-500'
    }
    const names = {
      zh: 'Chinese',
      en: 'English', 
      ja: 'Japanese'
    }
    return { color: colors[lang as keyof typeof colors] || 'bg-gray-500', name: names[lang as keyof typeof names] || lang }
  }

  const getSimilarityScore = (distance: number) => {
    return (1 - distance / 100).toFixed(3)
  }

  return (
    <div className="min-h-screen gradient-bg">
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Header */}
        <div className="bg-white rounded-2xl shadow-2xl p-8 mb-8">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold text-gray-800 mb-4">
              霧峰林家 <span className="text-purple-600">Wufeng Lin Family</span>
            </h1>
            <p className="text-lg text-gray-600 mb-6">
              Multilingual Historical Search & AI Chat • Chinese • English • Japanese
            </p>
            
            {/* Tab Navigation */}
            <div className="flex justify-center mb-6">
              <div className="bg-gray-100 p-1 rounded-lg">
                <button
                  onClick={() => setActiveTab('search')}
                  className={`px-6 py-2 rounded-md transition-all ${
                    activeTab === 'search'
                      ? 'bg-white shadow-md text-purple-600 font-semibold'
                      : 'text-gray-600 hover:text-purple-600'
                  }`}
                >
                  <Search className="w-4 h-4 inline mr-2" />
                  Search
                </button>
                <button
                  onClick={() => setActiveTab('chat')}
                  className={`px-6 py-2 rounded-md transition-all ${
                    activeTab === 'chat'
                      ? 'bg-white shadow-md text-purple-600 font-semibold'
                      : 'text-gray-600 hover:text-purple-600'
                  }`}
                >
                  <MessageCircle className="w-4 h-4 inline mr-2" />
                  AI Chat
                </button>
              </div>
            </div>

            {/* Language Selection */}
            <div className="mb-6">
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="px-4 py-2 border-2 border-gray-200 rounded-lg focus:border-purple-500 focus:outline-none bg-white"
              >
                {LANGUAGE_OPTIONS.map(option => (
                  <option key={option.value} value={option.value}>
                    {option.flag} {option.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Search Interface */}
            {activeTab === 'search' && (
              <div className="space-y-6">
                <div className="flex flex-col md:flex-row gap-4 max-w-4xl mx-auto">
                  <div className="flex-1 relative">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
                    <input
                      type="text"
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                      onKeyPress={handleKeyPress}
                      placeholder="Search historical content... (e.g., 林獻堂, education, 文化)"
                      className="w-full pl-10 pr-4 py-3 border-2 border-gray-200 rounded-lg text-lg focus:border-purple-500 focus:outline-none transition-colors"
                    />
                  </div>
                  
                  <button
                    onClick={performSearch}
                    disabled={loading}
                    className="px-8 py-3 bg-gradient-to-r from-purple-600 to-blue-600 text-white rounded-lg font-semibold hover:from-purple-700 hover:to-blue-700 transform hover:scale-105 transition-all duration-200 flex items-center gap-2 min-w-[120px] justify-center"
                  >
                    {loading ? (
                      <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                    ) : (
                      <>
                        <Zap className="w-5 h-5" />
                        Search
                      </>
                    )}
                  </button>
                </div>

                {/* Sample Queries */}
                <div className="bg-gray-50 rounded-xl p-6">
                  <div className="flex items-center gap-2 mb-4">
                    <BookOpen className="w-5 h-5 text-gray-600" />
                    <span className="font-semibold text-gray-700">Sample Queries:</span>
                  </div>
                  <div className="flex flex-wrap gap-3">
                    {SAMPLE_QUERIES.map((sampleQuery) => (
                      <button
                        key={sampleQuery}
                        onClick={() => {
                          setQuery(sampleQuery)
                          performSearch()
                        }}
                        className="px-4 py-2 bg-white border border-gray-300 rounded-full text-sm hover:bg-purple-50 hover:border-purple-300 transition-colors"
                      >
                        {sampleQuery}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Chat Interface */}
            {activeTab === 'chat' && (
              <div className="max-w-4xl mx-auto">
                <div className="bg-gray-50 rounded-xl p-6 mb-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Bot className="w-5 h-5 text-purple-600" />
                    <span className="font-semibold text-gray-700">AI Assistant</span>
                  </div>
                  <p className="text-sm text-gray-600">
                    Ask me anything about the Wufeng Lin Family history! I can search through historical documents and provide detailed answers.
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Chat Messages */}
        {activeTab === 'chat' && (
          <div className="bg-white rounded-2xl shadow-2xl p-8 mb-8">
            <div className="h-96 overflow-y-auto mb-4 border border-gray-200 rounded-lg p-4">
              {chatMessages.length === 0 ? (
                <div className="flex items-center justify-center h-full text-gray-500">
                  <div className="text-center">
                    <MessageCircle className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                    <p>Start a conversation about the Wufeng Lin Family history!</p>
                  </div>
                </div>
              ) : (
                <div className="space-y-4">
                  {chatMessages.map((message, index) => (
                    <div key={index} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                      <div className={`max-w-[80%] rounded-lg p-4 ${
                        message.role === 'user' 
                          ? 'bg-purple-600 text-white' 
                          : 'bg-gray-100 text-gray-800'
                      }`}>
                        <div className="flex items-start gap-2 mb-2">
                          {message.role === 'user' ? (
                            <User className="w-4 h-4 mt-0.5" />
                          ) : (
                            <Bot className="w-4 h-4 mt-0.5" />
                          )}
                          <span className="text-sm font-semibold">
                            {message.role === 'user' ? 'You' : 'AI Assistant'}
                          </span>
                        </div>
                        <div className="whitespace-pre-wrap">{message.content}</div>
                        {message.sources && message.sources.length > 0 && (
                          <div className="mt-3 pt-3 border-t border-gray-300">
                            <p className="text-xs font-semibold mb-2">Sources:</p>
                            <div className="space-y-2">
                              {message.sources.slice(0, 3).map((source, idx) => (
                                <div key={idx} className="text-xs bg-white bg-opacity-20 rounded p-2">
                                  <div className="font-medium">{source.metadata.source}</div>
                                  <div className="truncate">{source.document.substring(0, 100)}...</div>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                        <div className="text-xs opacity-70 mt-2">
                          {message.timestamp.toLocaleTimeString()}
                        </div>
                      </div>
                    </div>
                  ))}
                  {chatLoading && (
                    <div className="flex justify-start">
                      <div className="bg-gray-100 rounded-lg p-4 max-w-[80%]">
                        <div className="flex items-center gap-2">
                          <Bot className="w-4 h-4" />
                          <span className="text-sm font-semibold">AI Assistant</span>
                        </div>
                        <div className="flex items-center gap-1 mt-2">
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                        </div>
                      </div>
                    </div>
                  )}
                  <div ref={messagesEndRef} />
                </div>
              )}
            </div>

            {/* Chat Input */}
            <div className="flex gap-2">
              <textarea
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                onKeyPress={handleChatKeyPress}
                placeholder="Ask me about the Wufeng Lin Family history..."
                className="flex-1 p-3 border-2 border-gray-200 rounded-lg resize-none focus:border-purple-500 focus:outline-none"
                rows={3}
              />
              <button
                onClick={sendChatMessage}
                disabled={chatLoading || !chatInput.trim()}
                className="px-6 py-3 bg-gradient-to-r from-purple-600 to-blue-600 text-white rounded-lg font-semibold hover:from-purple-700 hover:to-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 flex items-center gap-2"
              >
                <Send className="w-4 h-4" />
                Send
              </button>
            </div>
          </div>
        )}

        {/* Search Results */}
        {activeTab === 'search' && error && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-6 mb-8">
            <div className="text-red-800">❌ {error}</div>
          </div>
        )}

        {activeTab === 'search' && results.length > 0 && (
          <div className="bg-white rounded-2xl shadow-2xl p-8">
            <div className="flex items-center gap-2 mb-6">
              <Globe className="w-6 h-6 text-purple-600" />
              <h2 className="text-2xl font-bold text-gray-800">
                Found {totalResults} results for "{query}"
              </h2>
            </div>

            <div className="space-y-6">
              {results.map((result, index) => {
                const badge = getLanguageBadge(result.language)
                return (
                  <div key={index} className="search-result bg-gray-50 border border-gray-200 rounded-xl p-6">
                    <div className="flex items-center justify-between mb-4">
                      <span className={`inline-block px-3 py-1 rounded-full text-white text-sm font-semibold ${badge.color}`}>
                        {badge.name}
                      </span>
                      <span className="text-sm text-gray-500 bg-gray-200 px-3 py-1 rounded-full">
                        Similarity: {getSimilarityScore(result.distance)}
                      </span>
                    </div>
                    
                    <div className="text-gray-800 leading-relaxed mb-4 whitespace-pre-wrap">
                      {result.document.length > 300 
                        ? result.document.substring(0, 300) + '...' 
                        : result.document}
                    </div>
                    
                    <div className="text-sm text-gray-500 border-t pt-4 space-y-1">
                      <div><strong>Source:</strong> {result.metadata.source}</div>
                      <div><strong>Position:</strong> {result.metadata.start_position}-{result.metadata.end_position}</div>
                      <div><strong>Model:</strong> {result.metadata.embedding_model}</div>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        )}

        {activeTab === 'search' && loading && (
          <div className="bg-white rounded-2xl shadow-2xl p-12 text-center">
            <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-purple-600 mx-auto mb-4"></div>
            <p className="text-lg text-gray-600">🔍 Searching across multilingual collections...</p>
          </div>
        )}
      </div>
    </div>
  )
}
