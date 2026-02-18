function StatusBadge({ status }) {
  const classes =
    status === 'success'
      ? 'bg-emerald-500/20 text-emerald-300 border-emerald-400/30'
      : status === 'failed'
      ? 'bg-red-500/20 text-red-300 border-red-400/30'
      : 'bg-slate-500/20 text-slate-300 border-slate-400/30'

  return <span className={`rounded-full border px-3 py-1 text-xs font-semibold uppercase ${classes}`}>{status}</span>
}

export default function ProviderCard({ provider, result, isBest, hidden, onToggleBest, onToggleHidden }) {
  if (hidden) {
    return (
      <div className="rounded-xl border border-slate-700 bg-slate-900/60 p-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold capitalize text-slate-200">{provider}</h3>
          <button
            type="button"
            onClick={onToggleHidden}
            className="rounded-md bg-slate-700 px-3 py-1 text-sm text-white"
          >
            Show
          </button>
        </div>
        <p className="mt-3 text-sm text-slate-400">Provider hidden.</p>
      </div>
    )
  }

  return (
    <div className="rounded-xl border border-slate-700 bg-slate-900/70 p-4 shadow">
      <div className="flex items-start justify-between gap-2">
        <h3 className="text-lg font-semibold capitalize text-slate-100">{provider}</h3>
        <StatusBadge status={result?.status ?? 'idle'} />
      </div>

      <div className="mt-3 grid grid-cols-2 gap-2 text-xs text-slate-300">
        <p>Latency: {result ? `${result.latency}s` : '-'}</p>
        <p>Tokens: {result ? result.token_count : '-'}</p>
        <p>Length: {result ? result.length : '-'}</p>
      </div>

      <div className="mt-4 flex gap-2">
        <button
          type="button"
          onClick={onToggleBest}
          className={`rounded-md px-3 py-1 text-sm font-medium ${
            isBest ? 'bg-amber-400 text-slate-900' : 'bg-slate-700 text-slate-100'
          }`}
        >
          {isBest ? 'Marked Best' : 'Mark as Best'}
        </button>
        <button
          type="button"
          onClick={onToggleHidden}
          className="rounded-md bg-slate-700 px-3 py-1 text-sm text-slate-100"
        >
          Hide
        </button>
      </div>

      <div className="mt-4 min-h-36 rounded-lg bg-slate-950 p-3 text-sm leading-relaxed text-slate-200">
        {result?.status === 'failed' ? (
          <p className="text-red-300">Error: {result.error || 'Unknown error'}</p>
        ) : (
          result?.text || 'No response yet.'
        )}
      </div>
    </div>
  )
}
