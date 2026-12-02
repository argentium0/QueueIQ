import { useEffect, useState } from 'react';
import { getPublicDisplay } from './api';
import Navbar from './components/Navbar';
import StudentPortal from './components/StudentPortal';
import OperatorConsole from './components/OperatorConsole';
import PublicDisplay from './components/PublicDisplay';
import AdminDashboard from './components/AdminDashboard';

function getView() {
  const view = window.location.hash.slice(1).toLowerCase();
  return view === 'operator' || view === 'admin' ? view : 'public';
}

function PublicQueue() {
  const [display, setDisplay] = useState(null);
  const [connection, setConnection] = useState('loading');

  useEffect(() => {
    let active = true;
    let nextPoll;
    async function refresh() {
      try {
        const data = await getPublicDisplay();
        if (active) {
          setDisplay(data);
          setConnection('live');
        }
      } catch {
        if (active) setConnection('unavailable');
      } finally {
        if (active) nextPoll = window.setTimeout(refresh, 2500);
      }
    }

    refresh();
    return () => {
      active = false;
      window.clearTimeout(nextPoll);
    };
  }, []);

  return (
    <div className="grid items-start gap-8 lg:grid-cols-12 lg:gap-10">
      <StudentPortal waitingSummary={display?.waiting_summary} />
      <PublicDisplay display={display} connection={connection} />
    </div>
  );
}

export default function App() {
  const [activeView, setActiveView] = useState(getView);

  useEffect(() => {
    const onHashChange = () => setActiveView(getView());
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  return (
    <div className="flex min-h-screen flex-col">
      <Navbar key={activeView} activeView={activeView} />
      <main key={activeView} className="page-frame flex-1 animate-reveal py-9 sm:py-14 lg:py-20">
        {activeView === 'public' && <PublicQueue />}
        {activeView === 'operator' && <OperatorConsole />}
        {activeView === 'admin' && <AdminDashboard />}
      </main>
      <footer className="border-t border-line">
        <div className="page-frame flex flex-wrap items-center justify-between gap-x-8 gap-y-3 py-6 text-sm text-muted">
          <p><span className="font-bold text-secondary">QueueIQ</span> — Smart Visitor &amp; Queue Experience</p>
          <div className="flex flex-wrap items-center gap-x-5 gap-y-2">
            <span className="inline-flex items-center gap-2">
              <span className="animate-live-ring h-1.5 w-1.5 rounded-full bg-secondary" aria-hidden="true" />
              System Live
            </span>
            <span>© 2026 QueueIQ</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
