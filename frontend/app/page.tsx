'use client'

import { useState, useEffect } from 'react'
import { Search, Globe, BookOpen, Zap } from 'lucide-react'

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
  const [query, setQuery] = useState('')
  const [language, setLanguage] = useState('all')
  const [results, setResults] = useState<SearchResult[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [totalResults, setTotalResults] = useState(0)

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

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      performSearch()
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
              Multilingual Historical Search • Chinese • English • Japanese
            </p>
            
            {/* Search Box */}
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
              
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="px-4 py-3 border-2 border-gray-200 rounded-lg text-lg focus:border-purple-500 focus:outline-none bg-white min-w-[200px]"
              >
                {LANGUAGE_OPTIONS.map(option => (
                  <option key={option.value} value={option.value}>
                    {option.flag} {option.label}
                  </option>
                ))}
              </select>
              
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

        {/* Results */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-6 mb-8">
            <div className="text-red-800">❌ {error}</div>
          </div>
        )}

        {results.length > 0 && (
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

        {loading && (
          <div className="bg-white rounded-2xl shadow-2xl p-12 text-center">
            <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-purple-600 mx-auto mb-4"></div>
            <p className="text-lg text-gray-600">🔍 Searching across multilingual collections...</p>
          </div>
        )}
      </div>
    </div>
  )
}
