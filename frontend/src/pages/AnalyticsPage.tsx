import { useEffect, useState } from 'react';
import { SkillBarChart, PipelineChart, TrendLineChart } from '../components/charts/DashboardCharts';
import { analyticsApi } from '../services/api';

export default function AnalyticsPage() {
  const [data, setData] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsApi.analytics().then(({ data: res }) => setData(res.analytics)).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="animate-pulse space-y-4">{Array.from({ length: 4 }).map((_, i) => <div key={i} className="card h-48" />)}</div>;

  const a = data as {
    top_skills: { skill: string; count: number }[];
    missing_skills: { skill: string; count: number }[];
    hiring_funnel: Record<string, number>;
    selection_rate: number;
    average_experience: number;
    average_resume_score: number;
    department_wise_hiring: { department: string; count: number }[];
    monthly_hiring_trends: { month: string; hired: number; applied: number }[];
  } | null;

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Analytics</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <div className="card p-6 text-center">
          <p className="text-3xl font-bold text-brand-600">{a?.selection_rate || 0}%</p>
          <p className="text-sm text-slate-500 mt-1">Selection Rate</p>
        </div>
        <div className="card p-6 text-center">
          <p className="text-3xl font-bold text-purple-600">{a?.average_experience || 0} yrs</p>
          <p className="text-sm text-slate-500 mt-1">Average Experience</p>
        </div>
        <div className="card p-6 text-center">
          <p className="text-3xl font-bold text-emerald-600">{a?.average_resume_score || 0}%</p>
          <p className="text-sm text-slate-500 mt-1">Average Resume Score</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-6">
          <h3 className="font-semibold mb-4">Top Skills in Pipeline</h3>
          <SkillBarChart data={(a?.top_skills || []).slice(0, 10).map(s => ({ name: s.skill, value: s.count }))} />
        </div>
        <div className="card p-6">
          <h3 className="font-semibold mb-4">Most Missing Skills</h3>
          <SkillBarChart data={(a?.missing_skills || []).slice(0, 10).map(s => ({ name: s.skill, value: s.count }))} />
        </div>
        <div className="card p-6">
          <h3 className="font-semibold mb-4">Hiring Funnel</h3>
          <PipelineChart data={Object.entries(a?.hiring_funnel || {}).map(([name, value]) => ({ name, value }))} />
        </div>
        <div className="card p-6">
          <h3 className="font-semibold mb-4">Monthly Hiring Trends</h3>
          <TrendLineChart data={(a?.monthly_hiring_trends || []).map(t => ({ name: t.month, value: t.applied, value2: t.hired }))} />
        </div>
        <div className="card p-6 lg:col-span-2">
          <h3 className="font-semibold mb-4">Department-wise Hiring</h3>
          <SkillBarChart data={(a?.department_wise_hiring || []).map(d => ({ name: d.department, value: d.count }))} height={200} />
        </div>
      </div>
    </div>
  );
}
