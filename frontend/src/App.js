import React, { useState } from 'react';
import Navbar from './components/Navbar';
import UserPage from './pages/UserPage';
import AdminTable from './components/AdminTable';
import CreateEmployeePage from './pages/CreateEmployeePage';
import AllEmployeesPage from './pages/AllEmployeesPage';
import CreateTeamPage from './pages/CreateTeamPage';
import MeetingRoomPage from './pages/MeetingRoomPage';
import CalendarPage from './pages/CalendarPage';

// inside your view switch:

export default function App() {
  const [view, setView] = useState('user');

  const renderView = () => {
    switch (view) {
      case 'user':            return <UserPage />;
      case 'admin':           return <AdminTable />;
      case 'employees':       return <AllEmployeesPage onNavigate={setView} />;
      case 'create-employee': return <CreateEmployeePage onNavigate={setView} />;
      case 'create-team':     return <CreateTeamPage onNavigate={setView} />;
      case 'meeting':         return <MeetingRoomPage />;
      case 'calendar':        return <CalendarPage />;
      default:                return <UserPage />;
    }
  };

  return (
    <>
      <Navbar view={view} setView={setView} />
      {renderView()}
    </>
  );
}
