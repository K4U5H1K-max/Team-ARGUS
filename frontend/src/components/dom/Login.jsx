import { useState } from 'react'
import { useStore } from '../../store/useStore'

export default function Login() {
  const loginUser = useStore((state) => state.loginUser)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [rememberMe, setRememberMe] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const demoUsers = [
    { username: 'Administrator', role: 'Administrator' },
    { username: 'Safety Officer', role: 'Safety Officer' },
    { username: 'Maintenance Engineer', role: 'Maintenance Engineer' },
    { username: 'Control Room Operator', role: 'Control Room Operator' },
    { username: 'Executive', role: 'Executive' }
  ]

  const handleLogin = (e) => {
    e.preventDefault()
    if (!username.trim()) {
      setError('Username is required.')
      return
    }
    if (!password) {
      setError('Password is required.')
      return
    }

    setLoading(true)
    setError(null)

    // Simulate API delay
    setTimeout(() => {
      // For demo, if username matches one of the roles or if it's custom
      const matched = demoUsers.find(
        (u) => u.username.toLowerCase() === username.trim().toLowerCase()
      )
      
      const userRole = matched ? matched.role : 'Control Room Operator'
      loginUser(username.trim(), userRole)
      setLoading(false)
    }, 1200)
  }

  const handleQuickLogin = (demo) => {
    setUsername(demo.username)
    setPassword('••••••••')
    setError(null)
    setLoading(true)
    
    setTimeout(() => {
      loginUser(demo.username, demo.role)
      setLoading(false)
    }, 800)
  }

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      width: '100vw',
      height: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 9999,
      backgroundColor: '#07080a',
      fontFamily: 'var(--font-mono)'
    }}>
      {/* Background overlay resembling plant schematic layout */}
      <div style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width: '100%',
        height: '100%',
        backgroundImage: 'radial-gradient(var(--border-color) 1px, transparent 0)',
        backgroundSize: '24px 24px',
        opacity: 0.15,
        pointerEvents: 'none'
      }} />

      <div style={{
        width: '380px',
        background: 'rgba(12, 14, 18, 0.95)',
        border: '1px solid var(--border-color)',
        borderRadius: '2px',
        padding: '2rem',
        boxShadow: '0 20px 40px rgba(0,0,0,0.8)',
        position: 'relative',
        zIndex: 1
      }}>
        {/* Logo header */}
        <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
          <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'var(--text-primary)', letterSpacing: '0.15em' }}>
            ARGUS
          </div>
          <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', letterSpacing: '0.2em', marginTop: '0.25rem' }}>
            HONEYWELL FORGE INTEGRATED TERMINAL
          </div>
        </div>

        {error && (
          <div style={{
            background: 'rgba(239, 68, 68, 0.05)',
            border: '1px solid var(--accent-danger)',
            color: 'var(--accent-danger)',
            fontSize: '0.65rem',
            padding: '0.5rem',
            borderRadius: '2px',
            marginBottom: '1rem',
            fontFamily: 'var(--font-mono)'
          }}>
            {error}
          </div>
        )}

        <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div>
            <label style={{ display: 'block', fontSize: '0.55rem', color: 'var(--text-secondary)', marginBottom: '0.35rem' }}>
              OPERATOR USERNAME
            </label>
            <input
              type="text"
              value={username}
              disabled={loading}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="e.g. Administrator"
              style={{
                width: '100%',
                background: '#07080a',
                border: '1px solid var(--border-color)',
                color: 'var(--text-primary)',
                padding: '0.5rem',
                fontSize: '0.75rem',
                fontFamily: 'var(--font-mono)',
                outline: 'none',
                borderRadius: '2px'
              }}
            />
          </div>

          <div>
            <label style={{ display: 'block', fontSize: '0.55rem', color: 'var(--text-secondary)', marginBottom: '0.35rem' }}>
              SECURITY CREDENTIAL PASSWORD
            </label>
            <input
              type="password"
              value={password}
              disabled={loading}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              style={{
                width: '100%',
                background: '#07080a',
                border: '1px solid var(--border-color)',
                color: 'var(--text-primary)',
                padding: '0.5rem',
                fontSize: '0.75rem',
                fontFamily: 'var(--font-mono)',
                outline: 'none',
                borderRadius: '2px'
              }}
            />
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.65rem' }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: 'var(--text-secondary)', cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={rememberMe}
                disabled={loading}
                onChange={(e) => setRememberMe(e.target.checked)}
                style={{ cursor: 'pointer' }}
              />
              Remember Session
            </label>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="btn-industrial"
            style={{
              padding: '0.6rem',
              fontSize: '0.75rem',
              borderColor: 'var(--border-active)',
              color: 'var(--text-primary)',
              cursor: 'pointer',
              marginTop: '0.5rem',
              display: 'flex',
              justifyContent: 'center',
              alignItems: 'center',
              gap: '0.5rem',
              background: loading ? 'rgba(0,124,255,0.02)' : 'rgba(255,255,255,0.01)'
            }}
          >
            {loading ? (
              <>
                <svg className="animate-spin" width="12" height="12" viewBox="0 0 24 24" fill="none" style={{ animation: 'spin 1s linear infinite' }}>
                  <circle cx="12" cy="12" r="10" stroke="var(--accent-ai)" strokeWidth="4" strokeDasharray="30 10" />
                </svg>
                AUTHENTICATING CONFIGURATION...
              </>
            ) : 'INITIALIZE SYSTEM CONSOLE'}
          </button>
        </form>

        {/* Demo Users quick entry */}
        <div style={{ marginTop: '1.5rem', borderTop: '1px dashed var(--border-color)', paddingTop: '1rem' }}>
          <div style={{ fontSize: '0.55rem', color: 'var(--text-disabled)', marginBottom: '0.5rem', textAlign: 'center' }}>
            DEMO ACCESS PROFILES (QUICK LINK)
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', justifyContent: 'center' }}>
            {demoUsers.map((user) => (
              <button
                key={user.role}
                disabled={loading}
                className="btn-industrial"
                style={{
                  padding: '0.2rem 0.4rem',
                  fontSize: '0.55rem',
                  borderColor: 'rgba(255,255,255,0.05)',
                  backgroundColor: 'rgba(255,255,255,0.01)'
                }}
                onClick={() => handleQuickLogin(user)}
              >
                {user.role}
              </button>
            ))}
          </div>
        </div>

      </div>
    </div>
  )
}
