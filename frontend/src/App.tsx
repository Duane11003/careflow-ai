import { Routes, Route } from 'react-router'
import PatientDashboard from './pages/PatientDashboard'
import { PatientDetail } from './pages/PatientDetail'
import { SignInButton } from './components/SignInButton'
import { useAuth, type AuthStatus } from './hooks/useAuth'
import { SignOutButton } from './components/SignOutButton'

function App() {
  const { authStatus } = useAuth()

  const handleAuthStatus = (status: AuthStatus) => {
    switch(status) {
      case 'loading':
        return <p>Logging in...</p>
      case 'unauthenticated':
        return <SignInButton />
      case 'error':
        return <p>Error logging in.</p>
      case 'authenticated':
        return (
        <>
        <SignOutButton />
        <Routes>
          <Route path="/" element={<PatientDashboard />} />
          <Route path="/patients/:id" element={<PatientDetail />} />
        </Routes>
        </>
        )
    }
  } 

  return handleAuthStatus(authStatus)
}

export default App