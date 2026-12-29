import { useEffect, useState } from 'react'

/**
 * Opens a shared photo or video: /s#<token>.
 * The token is after "#", so the browser never sends it to a server. This page posts it in a request
 * body (which no log records) and follows the short-lived address the server returns.
 */
export default function ShareView() {
  const [state, setState] = useState('loading') // loading | missing | error

  useEffect(() => {
    const token = window.location.hash.replace(/^#/, '')
    window.history.replaceState(null, '', '/s') // keep the token out of history
    if (!token) {
      setState('missing')
      return
    }
    fetch('/api/share/resolve', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'omit',
      body: JSON.stringify({ token }),
    })
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((d) => window.location.replace(d.url))
      .catch(() => setState('error'))
  }, [])

  return (
    <main style={{ maxWidth: 480, margin: '80px auto', padding: 24, fontFamily: 'system-ui, sans-serif', textAlign: 'center' }}>
      <h1 style={{ fontSize: 22 }}>Shared photo or video</h1>
      {state === 'loading' && <p role="status">Opening…</p>}
      {state === 'missing' && <p role="alert">This link is incomplete. Open the full link from the message you received.</p>}
      {state === 'error' && <p role="alert">This link has expired or was withdrawn. Ask the person who sent it for a new one.</p>}
    </main>
  )
}
