import React, { useState } from 'react';
import Navbar from './components/Navbar';
import UserPage from './pages/UserPage';
import AdminTable from './components/AdminTable';
import CreateEmployeePage from './pages/CreateEmployeePage';
import AllEmployeesPage from './pages/AllEmployeesPage';
import CreateTeamPage from './pages/CreateTeamPage';
import MeetingRoomPage from './pages/MeetingRoomPage';
import CalendarPage from './pages/CalendarPage';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import ProfilePage from './pages/ProfilePage';
import MediaVaultPage from './pages/MediaVaultPage';

// inside your view switch:

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(!!localStorage.getItem('token'));
  const [authView, setAuthView] = useState('login');
  const [view, setView] = useState('user');
  const [userProfile, setUserProfile] = useState(null);

  React.useEffect(() => {
    if (isAuthenticated) {
      import('./api/auth').then(({ getProfile }) => {
        getProfile().then(data => setUserProfile(data)).catch(() => {});
      });
    } else {
      setUserProfile(null);
    }
  }, [isAuthenticated]);

  const handleLoginSuccess = () => setIsAuthenticated(true);
  const handleLogout = () => {
    import('./api/auth').then(({ logout }) => logout());
    setIsAuthenticated(false);
    setUserProfile(null);
    setView('user');
  };

  const renderAuthView = () => {
    if (authView === 'login') return <LoginPage onLoginSuccess={handleLoginSuccess} onGoToSignup={() => setAuthView('signup')} />;
    return <SignupPage onSignupSuccess={handleLoginSuccess} onGoToLogin={() => setAuthView('login')} />;
  };

  const renderView = () => {
    switch (view) {
      case 'user':            return <UserPage />;
      case 'admin':           return <AdminTable />;
      case 'employees':       return <AllEmployeesPage onNavigate={setView} />;
      case 'create-employee': return <CreateEmployeePage onNavigate={setView} />;
      case 'create-team':     return <CreateTeamPage onNavigate={setView} />;
      case 'meeting':         return <MeetingRoomPage />;
      case 'calendar':        return <CalendarPage />;
      case 'media-vault':     return <MediaVaultPage />;
      case 'profile':         return <ProfilePage userProfile={userProfile} onProfileUpdated={setUserProfile} onLogout={handleLogout} />;
      default:                return <UserPage />;
    }
  };

  if (!isAuthenticated) {
    return renderAuthView();
  }

  return (
    <>
      <Navbar view={view} setView={setView} userProfile={userProfile} onLogout={handleLogout} />
      {renderView()}
    </>
  );
}
