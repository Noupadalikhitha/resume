import { Moon, Sun, Bell, Shield, Database } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';

export default function SettingsPage() {
  const { theme, toggleTheme } = useTheme();
  const { user } = useAuth();

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-slate-500 text-sm mt-1">Manage your application preferences</p>
      </div>

      <div className="card p-6">
        <h2 className="font-semibold flex items-center gap-2 mb-4">
          <Sun className="h-5 w-5" /> Appearance
        </h2>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium">Theme</p>
            <p className="text-xs text-slate-500">Switch between light and dark mode</p>
          </div>
          <button onClick={toggleTheme} className="btn-secondary">
            {theme === 'light' ? <><Moon className="h-4 w-4" /> Dark Mode</> : <><Sun className="h-4 w-4" /> Light Mode</>}
          </button>
        </div>
      </div>

      <div className="card p-6">
        <h2 className="font-semibold flex items-center gap-2 mb-4">
          <Bell className="h-5 w-5" /> Notifications
        </h2>
        <div className="space-y-3">
          {[
            ['New candidate applications', true],
            ['Interview reminders', true],
            ['Match score updates', false],
            ['Weekly hiring reports', true],
          ].map(([label, checked]) => (
            <label key={label as string} className="flex items-center justify-between cursor-pointer">
              <span className="text-sm">{label as string}</span>
              <input type="checkbox" defaultChecked={checked as boolean} className="rounded border-slate-300 text-brand-600 focus:ring-brand-500" />
            </label>
          ))}
        </div>
      </div>

      <div className="card p-6">
        <h2 className="font-semibold flex items-center gap-2 mb-4">
          <Shield className="h-5 w-5" /> Account
        </h2>
        <dl className="space-y-2 text-sm">
          <div className="flex justify-between"><dt className="text-slate-500">Email</dt><dd>{user?.email}</dd></div>
          <div className="flex justify-between"><dt className="text-slate-500">Role</dt><dd className="capitalize">{user?.role}</dd></div>
          <div className="flex justify-between"><dt className="text-slate-500">Company</dt><dd>{user?.company || '—'}</dd></div>
        </dl>
      </div>

      <div className="card p-6">
        <h2 className="font-semibold flex items-center gap-2 mb-4">
          <Database className="h-5 w-5" /> System Info
        </h2>
        <dl className="space-y-2 text-sm">
          <div className="flex justify-between"><dt className="text-slate-500">Version</dt><dd>1.0.0</dd></div>
          <div className="flex justify-between"><dt className="text-slate-500">AI Model</dt><dd>all-MiniLM-L6-v2</dd></div>
          <div className="flex justify-between"><dt className="text-slate-500">API Docs</dt><dd><a href="/api/docs/" target="_blank" rel="noreferrer" className="text-brand-600 hover:underline">Swagger UI</a></dd></div>
        </dl>
      </div>
    </div>
  );
}
