import React, { useState } from 'react';
import Navbar from './components/Navbar';
import UserPage from './pages/UserPage';
import AdminTable from './components/AdminTable';

export default function App() {
  const [view, setView] = useState('user');

  return (
    <>
      <Navbar view={view} setView={setView} />
      {view === 'user' ? <UserPage /> : <AdminTable />}
    </>
  );
}
