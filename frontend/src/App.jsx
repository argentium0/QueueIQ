import React, { useState } from 'react';
import Navbar from './components/Navbar';
import StudentPortal from './components/StudentPortal';
import OperatorConsole from './components/OperatorConsole';
import PublicDisplay from './components/PublicDisplay';
import AdminDashboard from './components/AdminDashboard';

export default function App() {
  const [activeTab, setActiveTab] = useState('student');

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans">
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} />
      
      <main className="flex-1 p-4 sm:p-6 lg:p-8">
        {activeTab === 'student' && <StudentPortal />}
        {activeTab === 'operator' && <OperatorConsole />}
        {activeTab === 'display' && <PublicDisplay />}
        {activeTab === 'admin' && <AdminDashboard />}
      </main>

      <footer className="border-t border-slate-200 bg-white py-4 text-center text-xs text-slate-400">
        QueueIQ • Cloud-Native Virtual Queue Management & Service Analytics • CSC418 DevOps
      </footer>
    </div>
  );
}
