import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchProfiles } from '../services/api'
import { getClaims } from '../services/auth'
import { listUsers, createUser, updateUser, resendInvite, deleteUser, linkProfileUser } from '../services/users'

/**
 * Manager's screen: add, edit, disable, re-invite and delete user accounts. Admin only.
 * An admin never types or sees a password. A new person gets a one-time link and chooses their own.
 */

const ROLES = [
  { value: 'admin', label: 'Parent (admin)' },
  { value: 'readonly', label: 'Family (view only)' },
  { value: 'child', label: 'Child' },
]
const ROLE_LABEL = Object.fromEntries(ROLES.map((r) => [r.value, r.label]))
const STATUS = {
  active: { label: 'Active', bg: '#e8f8f0', fg: '#15803d' },
  awaiting_setup: { label: 'Waiting for password', bg: '#fff3cd', fg: '#7a5d00' },
  setup_expired: { label: 'Link expired', bg: '#fdecea', fg: '#a02318' },
  disabled: { label: 'Disabled', bg: '#eee', fg: '#444' },
}

export default function Users() {
  const me = getClaims()
  const [users, setUsers] = useState([])
  const [profiles, setProfiles] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState(null) // { text, link? } after create / resend
  const [showAdd, setShowAdd] = useState(false)
  const [editing, setEditing] = useState(null) // user id
  const [deleting, setDeleting] = useState(null) // user id
  const [filter, setFilter] = useState('')

  const load = useCallback(async () => {
    const [u, p] = await Promise.all([listUsers(), fetchProfiles().catch(() => [])])
    if (!u.ok) setError(u.data.detail)
    else {
      setUsers(u.data)
      setError('')
    }
    setProfiles(Array.isArray(p) ? p : [])
    setLoading(false)
  }, [])

  useEffect(() => { load() }, [load])

  const act = async (fn, okText) => {
    setError('')
    const r = await fn()
    if (!r.ok) { setError(r.data.detail); return null }
    if (okText) setNotice({ text: okText })
    await load()
    return r
  }

  const showInvite = (r, who) => {
    const d = r.data
    setNotice(d.invite_sent
      ? { text: `A setup link was emailed to ${d.user.email}. It expires ${new Date(d.expires_at).toLocaleString()}.` }
      : { text: d.detail || `No email was sent. Give ${who} this link.`, link: d.setup_link })
  }

  const shown = users.filter((u) => {
    const q = filter.trim().toLowerCase()
    return !q || [u.username, u.display_name, u.email || ''].some((s) => s.toLowerCase().includes(q))
  })

  return (
    <main style={s.container}>
      <header style={s.header}>
        <div>
          <h1 style={s.title}>Manage users</h1>
          <p style={s.subtitle}>Who can sign in, and what they can do</p>
        </div>
        <Link to="/" style={s.back}>← Back to profiles</Link>
      </header>

      <div role="status" aria-live="polite">
        {notice && (
          <div style={s.notice}>
            <p style={{ margin: 0 }}>{notice.text}</p>
            {notice.link && (
              <>
                <p style={{ margin: '8px 0 4px', fontSize: 13 }}>Shown once. Anyone with it can set that account's password, so send it privately.</p>
                <input readOnly aria-label="One-time setup link" value={notice.link} onFocus={(e) => e.target.select()} style={{ ...s.input, width: '100%', fontFamily: 'monospace', fontSize: 12 }} />
              </>
            )}
            <button onClick={() => setNotice(null)} style={s.linkBtn}>Dismiss</button>
          </div>
        )}
      </div>
      {error && <p role="alert" style={s.error}>{error}</p>}

      <div style={s.toolbar}>
        <label style={{ flex: 1, minWidth: 200 }}>
          <span style={s.srOnly}>Search users</span>
          <input type="search" placeholder="Search name, username or email" value={filter} onChange={(e) => setFilter(e.target.value)} style={{ ...s.input, width: '100%' }} />
        </label>
        <button onClick={() => { setShowAdd(!showAdd); setNotice(null) }} style={s.primary}>{showAdd ? 'Cancel' : '+ Add user'}</button>
      </div>

      {showAdd && <AddForm onCreate={async (body) => {
        const r = await act(() => createUser(body))
        if (r) { showInvite(r, body.display_name); setShowAdd(false) }
      }} />}

      {loading ? <p style={s.muted}>Loading…</p> : shown.length === 0 ? (
        <p style={s.muted}>{users.length ? 'No one matches that search.' : 'No users yet.'}</p>
      ) : (
        <ul style={s.list}>
          {shown.map((u) => {
            const st = STATUS[u.status] || STATUS.active
            const isMe = u.id === me?.id
            return (
              <li key={u.id} style={s.row} data-testid={`user-${u.username}`}>
                <div style={s.rowTop}>
                  <div style={{ minWidth: 0 }}>
                    <strong>{u.display_name}</strong> <span style={s.muted}>@{u.username}{isMe ? ' (you)' : ''}</span>
                    <div style={s.meta}>{ROLE_LABEL[u.role] || u.role}{u.email ? ` · ${u.email}` : ' · no email'}{u.profile_name ? ` · child: ${u.profile_name}` : ''}</div>
                  </div>
                  <span style={{ ...s.badge, background: st.bg, color: st.fg }}>{st.label}</span>
                </div>
                <div style={s.actions}>
                  <button style={s.btn} onClick={() => setEditing(editing === u.id ? null : u.id)} aria-expanded={editing === u.id}>Edit</button>
                  {(u.status === 'awaiting_setup' || u.status === 'setup_expired') && (
                    <>
                      <button style={s.btn} onClick={async () => { const r = await act(() => resendInvite(u.id)); if (r) showInvite(r, u.display_name) }}>Resend invite</button>
                      <button style={s.btn} title="Make a new link and show it here instead of emailing it" onClick={async () => { const r = await act(() => resendInvite(u.id, false)); if (r) showInvite(r, u.display_name) }}>Get link</button>
                    </>
                  )}
                  {u.status === 'disabled' ? (
                    <button style={s.btn} onClick={() => act(() => updateUser(u.id, { disabled: false }), `${u.display_name} can sign in again.`)}>Enable</button>
                  ) : !isMe && (
                    <button style={s.btn} onClick={() => { if (window.confirm(`Disable ${u.display_name}? They are signed out now and can't sign in until you enable them. Their data is kept.`)) act(() => updateUser(u.id, { disabled: true }), `${u.display_name} is disabled.`) }}>Disable</button>
                  )}
                  {!isMe && <button style={{ ...s.btn, color: '#a02318' }} onClick={() => setDeleting(deleting === u.id ? null : u.id)} aria-expanded={deleting === u.id}>Delete…</button>}
                </div>
                {editing === u.id && (
                  <EditForm user={u} isMe={isMe} profiles={profiles} takenProfileIds={new Set(users.map((x) => x.profile_id).filter(Boolean))}
                    onSave={async (changes) => { if (await act(() => updateUser(u.id, changes), 'Saved.')) setEditing(null) }}
                    onLink={(profileId) => act(() => linkProfileUser(profileId, u.id), `${u.display_name} is linked to that profile.`)}
                    onUnlink={() => act(() => linkProfileUser(u.profile_id, null), `${u.display_name} is no longer linked.`)} />
                )}
                {deleting === u.id && (
                  <DeleteForm user={u} onDelete={async (typed) => { if (await act(() => deleteUser(u.id, typed), `${u.display_name} was deleted.`)) setDeleting(null) }} />
                )}
              </li>
            )
          })}
        </ul>
      )}
    </main>
  )
}

function AddForm({ onCreate }) {
  const [f, setF] = useState({ username: '', display_name: '', email: '', role: 'readonly', send_email: true })
  const [busy, setBusy] = useState(false)
  const set = (k) => (e) => setF({ ...f, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })
  return (
    <form style={s.card} onSubmit={async (e) => { e.preventDefault(); setBusy(true); await onCreate(f); setBusy(false) }}>
      <h2 style={s.h2}>Add a user</h2>
      <div style={s.grid}>
        <label style={s.label}>Display name<input required value={f.display_name} onChange={set('display_name')} style={s.input} autoComplete="off" /></label>
        <label style={s.label}>Username<input required minLength={3} pattern="[A-Za-z0-9._\-]+" title="Letters, numbers, dot, dash, underscore" value={f.username} onChange={set('username')} style={s.input} autoComplete="off" /></label>
        <label style={s.label}>Email<input required type="email" value={f.email} onChange={set('email')} style={s.input} autoComplete="off" /></label>
        <label style={s.label}>Role
          <select value={f.role} onChange={set('role')} style={s.input}>{ROLES.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}</select>
        </label>
      </div>
      <label style={{ display: 'block', margin: '8px 0' }}><input type="checkbox" checked={f.send_email} onChange={set('send_email')} /> Email them a one-time link to choose their password</label>
      <p style={s.hint}>You never set or see a password. The link works once and expires in 72 hours. Unchecked, you get the link to pass on yourself.</p>
      <button type="submit" disabled={busy} style={s.primary}>{busy ? 'Adding…' : 'Add user'}</button>
    </form>
  )
}

function EditForm({ user, isMe, profiles, takenProfileIds, onSave, onLink, onUnlink }) {
  const [f, setF] = useState({ display_name: user.display_name, email: user.email || '', role: user.role })
  const [pick, setPick] = useState('')
  const linkable = profiles.filter((p) => !takenProfileIds.has(p.id))
  const changed = {}
  if (f.display_name.trim() !== user.display_name) changed.display_name = f.display_name.trim()
  if (f.email.trim() !== (user.email || '')) changed.email = f.email.trim()
  if (f.role !== user.role) changed.role = f.role
  return (
    <div style={s.card}>
      <form onSubmit={(e) => { e.preventDefault(); onSave(changed) }}>
        <div style={s.grid}>
          <label style={s.label}>Display name<input required value={f.display_name} onChange={(e) => setF({ ...f, display_name: e.target.value })} style={s.input} /></label>
          <label style={s.label}>Email<input type="email" value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} style={s.input} /></label>
          <label style={s.label}>Role
            <select value={f.role} disabled={isMe || !!user.profile_id} onChange={(e) => setF({ ...f, role: e.target.value })} style={s.input}>{ROLES.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}</select>
          </label>
        </div>
        {isMe && <p style={s.hint}>You can't change your own role.</p>}
        {user.profile_id && <p style={s.hint}>This login owns {user.profile_name}'s profile. Unlink it below to change the role.</p>}
        {f.role !== user.role && <p style={s.hint}>Changing the role signs {user.display_name} out. They sign in again under the new role.</p>}
        <button type="submit" disabled={Object.keys(changed).length === 0} style={s.primary}>Save changes</button>
      </form>
      {user.role === 'child' && (
        <div style={{ marginTop: 16 }}>
          <h3 style={s.h3}>Child's profile</h3>
          {user.profile_id ? (
            <p style={{ margin: 0 }}>Linked to <strong>{user.profile_name}</strong>. <button style={s.linkBtn} onClick={onUnlink}>Unlink</button></p>
          ) : (
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              <label style={s.srOnly} htmlFor={`link-${user.id}`}>Profile to link</label>
              <select id={`link-${user.id}`} value={pick} onChange={(e) => setPick(e.target.value)} style={s.input}>
                <option value="">Choose a profile…</option>
                {linkable.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
              </select>
              <button style={s.btn} disabled={!pick} onClick={() => onLink(Number(pick))}>Link</button>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function DeleteForm({ user, onDelete }) {
  const [typed, setTyped] = useState('')
  return (
    <form style={{ ...s.card, borderColor: '#e6b3ad' }} onSubmit={(e) => { e.preventDefault(); onDelete(typed) }}>
      <p style={{ margin: '0 0 8px' }}>Deleting removes the login for good. It is refused if anything still points at it (a child's profile, media, contacts, drafts). To stop someone signing in but keep everything, use Disable.</p>
      <label style={s.label}>Type <strong>{user.username}</strong> to confirm
        <input value={typed} onChange={(e) => setTyped(e.target.value)} style={s.input} autoComplete="off" />
      </label>
      <button type="submit" disabled={typed !== user.username} style={{ ...s.primary, background: '#a02318' }}>Delete {user.username}</button>
    </form>
  )
}

const s = {
  container: { maxWidth: 900, margin: '0 auto', padding: '32px 24px', fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif', color: '#1a1a1a' },
  header: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap', marginBottom: 24 },
  title: { margin: 0, fontSize: 28, fontWeight: 700 },
  subtitle: { margin: '4px 0 0', color: '#595959', fontSize: 14 },
  back: { color: '#2563b0', textDecoration: 'none', fontSize: 14, padding: '10px 4px', minHeight: 44, display: 'inline-flex', alignItems: 'center' },
  toolbar: { display: 'flex', gap: 12, marginBottom: 16, flexWrap: 'wrap', alignItems: 'center' },
  list: { listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 12 },
  row: { padding: 16, background: '#fff', border: '1px solid #e8e8e8', borderRadius: 12 },
  rowTop: { display: 'flex', justifyContent: 'space-between', gap: 12, alignItems: 'flex-start', flexWrap: 'wrap' },
  meta: { color: '#595959', fontSize: 13, marginTop: 4, wordBreak: 'break-word' },
  badge: { fontSize: 12, fontWeight: 600, padding: '4px 10px', borderRadius: 12, whiteSpace: 'nowrap' },
  actions: { display: 'flex', gap: 8, flexWrap: 'wrap', marginTop: 12 },
  btn: { padding: '10px 14px', minHeight: 44, background: '#fff', border: '1px solid #ccc', borderRadius: 8, cursor: 'pointer', fontSize: 14 },
  linkBtn: { background: 'none', border: 'none', color: '#2563b0', cursor: 'pointer', fontSize: 13, padding: '10px 4px', minHeight: 44 },
  primary: { padding: '10px 20px', minHeight: 44, background: '#2563b0', color: '#fff', border: 'none', borderRadius: 8, cursor: 'pointer', fontSize: 14, fontWeight: 600 },
  card: { marginTop: 12, padding: 16, background: '#f8f9ff', border: '1px solid #dde3f5', borderRadius: 12 },
  grid: { display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 12 },
  label: { display: 'flex', flexDirection: 'column', gap: 4, fontSize: 13, fontWeight: 600 },
  input: { padding: '10px 12px', minHeight: 44, border: '1px solid #bbb', borderRadius: 8, fontSize: 14, boxSizing: 'border-box' },
  h2: { margin: '0 0 12px', fontSize: 18 },
  h3: { margin: '0 0 8px', fontSize: 15 },
  hint: { color: '#595959', fontSize: 13, margin: '8px 0' },
  muted: { color: '#595959', fontSize: 13 },
  error: { color: '#a02318', background: '#fdf0ef', padding: 12, borderRadius: 8, marginBottom: 12 },
  notice: { background: '#eef7ee', border: '1px solid #bfe0bf', padding: 12, borderRadius: 8, marginBottom: 12 },
  srOnly: { position: 'absolute', width: 1, height: 1, overflow: 'hidden', clip: 'rect(0 0 0 0)', whiteSpace: 'nowrap' },
}
