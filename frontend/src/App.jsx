import { useMemo, useState } from 'react'
import ProviderCard from './components/ProviderCard'

const PROVIDERS = ['openai', 'gemini', 'mistral', 'deepseek']
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export default function App() {
  const [prompt, setPrompt] = useState('')
  const [results, setResults] = useState({})
  const [bestProvider, setBestProvider] = useState(null)
  const [hiddenProviders, setHiddenProviders] = useState({})
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const orderedResults = useMemo(
    () => PROVIDERS.map((provider) => ({ provider, result: results[provider] })),
    [results]
  )

  async function handleCompare() {
    if (!prompt.trim()) {
      setError('Please enter a prompt before comparing responses.')
      return
    }

    setError('')
    setLoading(true)

    try {
      const response = await fetch(`${API_BASE_URL}/compare`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt })
      })

      if (!response.ok) {
        throw new Error(`Request failed with status ${response.status}`)
      }

      const data = await response.json()
      const nextResults = {}
      data.results.forEach((item) => {
        nextResults[item.provider] = item
      })
      setResults(nextResults)
    } catch (requestError) {
      setError(requestError.message || 'Failed to compare providers.')
    } finally {
      setLoading(false)
    }
  }

  function toggleBest(provider) {
    setBestProvider((current) => (current === provider ? null : provider))
  }

  function toggleHidden(provider) {
    setHiddenProviders((current) => ({ ...current, [provider]: !current[provider] }))
  }

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto max-w-7xl px-4 py-10">
        <h1 className="text-3xl font-bold">ResponseRally</h1>
        <p className="mt-2 text-slate-300">AI Research & Benchmarking Suite</p>

        <section className="mt-8 rounded-xl border border-slate-700 bg-slate-900/70 p-5">
          <label htmlFor="prompt" className="mb-2 block text-sm font-medium">
            Prompt
          </label>
          <textarea
            id="prompt"
            rows={5}
            value={prompt}
            onChange={(event) => setPrompt(event.target.value)}
            placeholder="Ask a question to compare model outputs..."
            className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 text-sm text-slate-100 outline-none focus:border-blue-400"
          />
          <div className="mt-4 flex items-center gap-3">
            <button
              type="button"
              disabled={loading}
              onClick={handleCompare}
              className="rounded-lg bg-blue-500 px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? 'Comparing...' : 'Compare'}
            </button>
            {loading && <div className="h-5 w-5 animate-spin rounded-full border-2 border-blue-300 border-t-transparent" />}
          </div>
          {error && <p className="mt-3 text-sm text-red-300">{error}</p>}
        </section>

        <section className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {orderedResults.map(({ provider, result }) => (
            <ProviderCard
              key={provider}
              provider={provider}
              result={result}
              isBest={bestProvider === provider}
              hidden={Boolean(hiddenProviders[provider])}
              onToggleBest={() => toggleBest(provider)}
              onToggleHidden={() => toggleHidden(provider)}
            />
          ))}
        </section>
      </div>
    </main>
  )
}
