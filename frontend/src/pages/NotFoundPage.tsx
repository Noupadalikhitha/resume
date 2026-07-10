import { Link } from 'react-router-dom';
import { Home } from 'lucide-react';

export default function NotFoundPage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950">
      <div className="text-center">
        <h1 className="text-8xl font-extrabold text-brand-600">404</h1>
        <p className="text-xl text-slate-700 dark:text-slate-400 mt-4">Page not found</p>
        <Link to="/" className="btn-primary mt-6 inline-flex"><Home className="h-4 w-4" /> Go Home</Link>
      </div>
    </div>
  );
}
