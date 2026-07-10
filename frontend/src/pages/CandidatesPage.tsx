import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { ArrowUpDown, ExternalLink } from 'lucide-react';
import { candidatesApi } from '../services/api';
import { cn, getScoreColor, getStatusColor } from '../utils/helpers';
import type { Candidate } from '../types';

export default function CandidatesPage() {
  const [params, setParams] = useSearchParams();
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [sort, setSort] = useState('-match_score');
  const [page, setPage] = useState(1);

  useEffect(() => {
    setLoading(true);
    const query: Record<string, string> = { sort, page: String(page), page_size: '20' };
    const search = params.get('search');
    const jobId = params.get('job_id');
    const status = params.get('status');
    if (search) query.search = search;
    if (jobId) query.job_id = jobId;
    if (status) query.status = status;

    candidatesApi.list(query)
      .then(({ data }) => {
        setCandidates(data.results || []);
        setTotal(data.count || 0);
      })
      .finally(() => setLoading(false));
  }, [sort, page, params]);

  const sortOptions = [
    { value: '-match_score', label: 'Highest Match' },
    { value: '-experience_years', label: 'Experience' },
    { value: '-created_at', label: 'Recently Uploaded' },
    { value: 'name', label: 'Name' },
  ];

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Candidates</h1>
          <p className="text-slate-500 text-sm">{total} candidates found</p>
        </div>
        <div className="flex items-center gap-3">
          <select value={sort} onChange={(e) => setSort(e.target.value)} className="input py-2 w-auto">
            {sortOptions.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
          <Link to="/upload" className="btn-primary">Upload Resume</Link>
        </div>
      </div>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 dark:bg-slate-800/50 border-b border-slate-200 dark:border-slate-700">
              <tr>
                <th className="text-left px-4 py-3 font-medium">Candidate</th>
                <th className="text-left px-4 py-3 font-medium">Skills</th>
                <th className="text-left px-4 py-3 font-medium">Experience</th>
                <th className="text-left px-4 py-3 font-medium">Match</th>
                <th className="text-left px-4 py-3 font-medium">ATS</th>
                <th className="text-left px-4 py-3 font-medium">Status</th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <tr key={i}><td colSpan={7} className="px-4 py-4"><div className="h-8 bg-slate-100 dark:bg-slate-800 rounded animate-pulse" /></td></tr>
                ))
              ) : candidates.length === 0 ? (
                <tr><td colSpan={7} className="px-4 py-12 text-center text-slate-700">No candidates found. Upload resumes to get started.</td></tr>
              ) : candidates.map((c) => (
                <tr key={c.id} className="border-b border-slate-100 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/50">
                  <td className="px-4 py-3">
                    <Link to={`/candidates/${c.id}`} className="font-medium hover:text-brand-600">{c.name}</Link>
                    <p className="text-xs text-slate-700">{c.email}</p>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-1 max-w-xs">
                      {c.skills.slice(0, 4).map(s => (
                        <span key={s} className="rounded bg-slate-100 dark:bg-slate-800 px-1.5 py-0.5 text-xs">{s}</span>
                      ))}
                      {c.skills.length > 4 && <span className="text-xs text-slate-600">+{c.skills.length - 4}</span>}
                    </div>
                  </td>
                  <td className="px-4 py-3">{c.experience_years} yrs</td>
                  <td className="px-4 py-3">
                    <span className={cn('rounded-lg px-2 py-0.5 text-xs font-semibold', getScoreColor(c.match_score))}>
                      {Math.round(c.match_score)}%
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <span className={cn('rounded-lg px-2 py-0.5 text-xs font-semibold', getScoreColor(c.ats_score))}>
                      {Math.round(c.ats_score)}%
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <span className={cn('rounded-lg px-2 py-0.5 text-xs font-medium capitalize', getStatusColor(c.status))}>
                      {c.status}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <Link to={`/candidates/${c.id}`} className="text-brand-600 hover:underline flex items-center gap-1">
                      View <ExternalLink className="h-3 w-3" />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {total > 20 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-slate-200 dark:border-slate-700">
            <p className="text-sm text-slate-500">Page {page} of {Math.ceil(total / 20)}</p>
            <div className="flex gap-2">
              <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1} className="btn-secondary text-xs">Previous</button>
              <button onClick={() => setPage(p => p + 1)} disabled={page * 20 >= total} className="btn-secondary text-xs">Next</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
