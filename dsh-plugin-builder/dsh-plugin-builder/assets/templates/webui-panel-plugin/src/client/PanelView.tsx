// A minimal settings-card component. Style with the host's design-token CSS
// variables (see references/webui-client-patterns.md §5) instead of hardcoded colors.
import { useEffect, useState } from 'react'
import type { ConnectionHandle } from '@deepseek-ai/dsh-client-connection/client'

export function PanelView({ connection }: { connection: ConnectionHandle }) {
  const [greeting, setGreeting] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    connection.rpc.call('/dsh-my-panel', 'get-greeting', null).then(result => {
      if (cancelled) return
      if (!result.ok) return setError(result.error.message)
      setGreeting((result.value as { greeting: string }).greeting)
    })
    return () => { cancelled = true }
  }, [connection])

  return (
    <div
      style={{
        padding: '12px',
        borderRadius: '8px',
        border: '1px solid var(--dsw-alias-border-l2)',
        background: 'var(--dsw-alias-bg-layer-1)',
        color: 'var(--dsw-alias-label-primary)',
      }}
    >
      <strong>My Panel</strong>
      {error !== null && (
        <p style={{ color: 'var(--dsw-alias-state-error-primary)' }}>{error}</p>
      )}
      {error === null && <p>{greeting ?? 'Loading…'}</p>}
    </div>
  )
}
