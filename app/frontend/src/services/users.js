// Admin-only user management calls (backend: routes/manage_users.py, routes/users.py).
// Every call returns { ok, data } and puts the server's message in data.detail on failure,
// so the page can show it. Nothing here ever handles a password.

const JSON_HEADERS = { 'Content-Type': 'application/json' }

async function call(url, options = {}) {
  const res = await fetch(url, { headers: JSON_HEADERS, ...options })
  if (res.status === 204) return { ok: true, data: null }
  const data = await res.json().catch(() => ({}))
  const detail = typeof data.detail === 'string' ? data.detail : Array.isArray(data.detail) ? 'Check the fields and try again.' : undefined
  return { ok: res.ok, status: res.status, data: res.ok ? data : { detail: detail || `Request failed (${res.status})` } }
}

export const listUsers = () => call('/api/users')

export const createUser = (body) => call('/api/users', { method: 'POST', body: JSON.stringify(body) })

export const updateUser = (id, changes) =>
  call(`/api/users/${id}`, { method: 'PATCH', body: JSON.stringify(changes) })

export const resendInvite = (id, sendEmail = true) =>
  call(`/api/users/${id}/resend-invite`, { method: 'POST', body: JSON.stringify({ send_email: sendEmail }) })

// Needs the username typed back: the server refuses a mismatch, and refuses any account still in use.
export const deleteUser = (id, confirmUsername) =>
  call(`/api/auth/users/${id}?confirm_username=${encodeURIComponent(confirmUsername)}`, { method: 'DELETE' })

// Link (or unlink with null) the child login that owns a profile.
export const linkProfileUser = (profileId, userId) =>
  call(`/api/profiles/${profileId}/user`, { method: 'PATCH', body: JSON.stringify({ user_id: userId }) })
