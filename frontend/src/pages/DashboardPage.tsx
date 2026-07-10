import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Users, Briefcase, FileText, Target, Calendar, UserCheck } from 'lucide-react';
import { StatCard } from '../components/ui/StatCard';
import { CardSkeleton } from '../components/ui/LoadingSkeleton';
import { SkillBarChart, MatchHistogram, PipelineChart, TrendLineChart } from '../components/charts/DashboardCharts';
import { analyticsApi } from '../services/api';
import type { DashboardData, ChartData } from '../types';

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [charts, setCharts] = useState<ChartData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsApi.dashboard()
      .then(({ data }) => {
        setDashboard(data.dashboard);
        setCharts(data.charts);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div>
        <h1 className="text-2xl font-bold mb-6">Dashboard</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => <CardSkeleton key={i} />)}
        </div>
      </div>
    );
  }

  const d = dashboard || {
    total_candidates: 0, active_job_openings: 0, total_resumes: 0,
    average_match_score: 0, interviews_scheduled: 0, selected_candidates: 0,
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-slate-500 text-sm">Overview of your hiring pipeline</p>
        </div>
        <Link to="/upload" className="btn-primary">Upload Resume</Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        <StatCard title="Total Candidates" value={d.total_candidates} icon={Users} color="brand" />
        <StatCard title="Active Job Openings" value={d.active_job_openings} icon={Briefcase} color="purple" />
        <StatCard title="Total Resumes" value={d.total_resumes} icon={FileText} color="emerald" />
        <StatCard title="Average Match Score" value={`${d.average_match_score}%`} icon={Target} color="amber" />
        <StatCard title="Interviews Scheduled" value={d.interviews_scheduled} icon={Calendar} color="rose" />
        <StatCard title="Selected Candidates" value={d.selected_candidates} icon={UserCheck} color="emerald" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-6">
          <h3 className="font-semibold mb-4">Top Skills</h3>
          <SkillBarChart data={(charts?.top_skills || []).slice(0, 8).map(s => ({ name: s.skill, value: s.count }))} />
        </div>
        <div className="card p-6">
          <h3 className="font-semibold mb-4">Match Score Distribution</h3>
          <MatchHistogram data={(charts?.match_score_histogram || []).map(h => ({ name: h.range, value: h.count }))} />
        </div>
        <div className="card p-6">
          <h3 className="font-semibold mb-4">Hiring Pipeline</h3>
          <PipelineChart data={Object.entries(charts?.hiring_pipeline || {}).map(([name, value]) => ({ name, value }))} />
        </div>
        <div className="card p-6">
          <h3 className="font-semibold mb-4">Resume Upload Trends</h3>
          <TrendLineChart data={(charts?.resume_upload_trends || []).map(t => ({ name: t.date.slice(5), value: t.count }))} />
        </div>
      </div>
    </div>
  );
}
