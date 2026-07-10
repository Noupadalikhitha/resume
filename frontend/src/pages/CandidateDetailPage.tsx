import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Mail, Phone, ArrowLeft, Code, Link2 } from 'lucide-react';
import toast from 'react-hot-toast';
import { candidatesApi, aiApi } from '../services/api';
import { ScoreRing } from '../components/charts/DashboardCharts';
import { cn, getScoreColor, getStatusColor } from '../utils/helpers';
import type { Candidate, MatchResult, ATSScore, InterviewQuestion } from '../types';

export default function CandidateDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [candidate, setCandidate] = useState<Candidate | null>(null);
  const [match, setMatch] = useState<MatchResult | null>(null);
  const [ats, setAts] = useState<ATSScore | null>(null);
  const [questions, setQuestions] = useState<InterviewQuestion[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<'overview' | 'recommendations' | 'interview'>('overview');

  useEffect(() => {
    if (!id) return;
    candidatesApi.get(id).then(({ data }) => {
      setCandidate(data.candidate);
      setMatch(data.match_result);
    }).finally(() => setLoading(false));
  }, [id]);

  const loadATS = async () => {
    if (!id) return;
    const { data } = await aiApi.resumeImprove(id);
    setAts(data.ats_score);
  };

  const loadQuestions = async (difficulty = 'medium') => {
    if (!id) return;
    const { data } = await aiApi.interviewQuestions({
      candidate_id: id,
      job_id: candidate?.job_id,
      difficulty,
      count: 8,
    });
    setQuestions(data.questions);
    setTab('interview');
  };

  const updateStatus = async (status: string) => {
    if (!id) return;
    await candidatesApi.updateStatus(id, status);
    toast.success(`Status updated to ${status}`);
    setCandidate(prev => prev ? { ...prev, status } : null);
  };

  if (loading) return <div className="animate-pulse space-y-4"><div className="h-8 bg-slate-200 rounded w-1/3" /><div className="card h-64" /></div>;
  if (!candidate) return <div>Candidate not found</div>;

  return (
    <div>
      <Link to="/candidates" className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-brand-600 mb-4">
        <ArrowLeft className="h-4 w-4" /> Back to Candidates
      </Link>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="card p-6">
            <div className="flex items-start justify-between">
              <div>
                <h1 className="text-2xl font-bold">{candidate.name}</h1>
                <div className="flex flex-wrap gap-4 mt-2 text-sm text-slate-500">
                  {candidate.email && <span className="flex items-center gap-1"><Mail className="h-4 w-4" />{candidate.email}</span>}
                  {candidate.phone && <span className="flex items-center gap-1"><Phone className="h-4 w-4" />{candidate.phone}</span>}
                  {candidate.github && <a href={`https://${candidate.github}`} target="_blank" rel="noreferrer" className="flex items-center gap-1 hover:text-brand-600"><Code className="h-4 w-4" />GitHub</a>}
                  {candidate.linkedin && <a href={`https://${candidate.linkedin}`} target="_blank" rel="noreferrer" className="flex items-center gap-1 hover:text-brand-600"><Link2 className="h-4 w-4" />LinkedIn</a>}
                </div>
              </div>
              <span className={cn('rounded-lg px-3 py-1 text-sm font-medium capitalize', getStatusColor(candidate.status))}>
                {candidate.status}
              </span>
            </div>

            <div className="flex flex-wrap gap-1.5 mt-4">
              {candidate.skills.map(s => (
                <span key={s} className="rounded-lg bg-brand-50 dark:bg-brand-950 text-brand-700 dark:text-brand-300 px-2.5 py-1 text-xs font-medium">{s}</span>
              ))}
            </div>

            <div className="flex gap-2 mt-4">
              {['screening', 'interview', 'selected', 'rejected'].map(s => (
                <button key={s} onClick={() => updateStatus(s)} className="btn-secondary text-xs capitalize">{s}</button>
              ))}
            </div>
          </div>

          <div className="flex gap-2 border-b border-slate-200 dark:border-slate-700">
            {(['overview', 'recommendations', 'interview'] as const).map(t => (
              <button key={t} onClick={() => setTab(t)} className={cn('px-4 py-2 text-sm font-medium capitalize border-b-2 -mb-px', tab === t ? 'border-brand-600 text-brand-600' : 'border-transparent text-slate-500')}>
                {t}
              </button>
            ))}
          </div>

          {tab === 'overview' && (
            <div className="space-y-4">
              {candidate.experience.length > 0 && (
                <div className="card p-6"><h3 className="font-semibold mb-3">Experience</h3>
                  {candidate.experience.map((e, i) => <p key={i} className="text-sm text-slate-700 dark:text-slate-400 mb-2">{e.description}</p>)}
                </div>
              )}
              {candidate.education.length > 0 && (
                <div className="card p-6"><h3 className="font-semibold mb-3">Education</h3>
                  {candidate.education.map((e, i) => <p key={i} className="text-sm">{e.description}</p>)}
                </div>
              )}
              {candidate.projects.length > 0 && (
                <div className="card p-6"><h3 className="font-semibold mb-3">Projects</h3>
                  {candidate.projects.map((p, i) => <p key={i} className="text-sm text-slate-700 dark:text-slate-400 mb-2">{p.description}</p>)}
                </div>
              )}
            </div>
          )}

          {tab === 'recommendations' && match && (
            <div className="space-y-4">
              <div className="card p-6">
                <h3 className="font-semibold mb-2">AI Summary</h3>
                <p className="text-sm text-slate-700 dark:text-slate-400">{match.summary}</p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="card p-6">
                  <h3 className="font-semibold text-emerald-600 mb-3">Strengths</h3>
                  <ul className="space-y-2">{match.strengths.map((s, i) => <li key={i} className="text-sm flex items-start gap-2"><span className="text-emerald-500">+</span>{s}</li>)}</ul>
                </div>
                <div className="card p-6">
                  <h3 className="font-semibold text-amber-600 mb-3">Weaknesses</h3>
                  <ul className="space-y-2">{match.weaknesses.map((w, i) => <li key={i} className="text-sm flex items-start gap-2"><span className="text-amber-500">-</span>{w}</li>)}</ul>
                </div>
              </div>
              {match.missing_skills.length > 0 && (
                <div className="card p-6">
                  <h3 className="font-semibold mb-2">Missing Skills</h3>
                  <div className="flex flex-wrap gap-2">
                    {match.missing_skills.map(s => <span key={s} className="rounded-lg bg-red-50 dark:bg-red-950 text-red-600 px-2 py-1 text-xs">{s}</span>)}
                  </div>
                </div>
              )}
              <button onClick={loadATS} className="btn-secondary">Load ATS Score & Suggestions</button>
              {ats && (
                <div className="card p-6">
                  <h3 className="font-semibold mb-3">ATS Score: {ats.overall_ats_score}%</h3>
                  <ul className="space-y-1">{ats.suggestions.map((s, i) => <li key={i} className="text-sm text-slate-600">• {s}</li>)}</ul>
                </div>
              )}
            </div>
          )}

          {tab === 'interview' && (
            <div className="space-y-4">
              <div className="flex gap-2">
                {['easy', 'medium', 'hard'].map(d => (
                  <button key={d} onClick={() => loadQuestions(d)} className="btn-secondary text-xs capitalize">{d}</button>
                ))}
              </div>
              {questions.length === 0 ? (
                <div className="card p-6 text-center text-slate-500">Click a difficulty level to generate interview questions</div>
              ) : questions.map((q, i) => (
                <div key={i} className="card p-4">
                  <div className="flex items-start gap-3">
                    <span className="rounded-full bg-brand-100 dark:bg-brand-900 text-brand-700 dark:text-brand-300 w-7 h-7 flex items-center justify-center text-xs font-bold shrink-0">{i + 1}</span>
                    <div>
                      <p className="text-sm font-medium">{q.question}</p>
                      <div className="flex gap-2 mt-2">
                        <span className="text-xs rounded bg-slate-100 dark:bg-slate-800 px-2 py-0.5 capitalize">{q.difficulty}</span>
                        <span className="text-xs rounded bg-slate-100 dark:bg-slate-800 px-2 py-0.5">{q.category}</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-4">
          {match && (
            <div className="card p-6 text-center">
              <h3 className="font-semibold mb-4">Match Score</h3>
              <div className="flex justify-center mb-4"><ScoreRing score={match.overall_match} /></div>
              <p className={cn('rounded-lg px-3 py-1.5 text-sm font-semibold inline-block', getScoreColor(match.overall_match))}>
                {match.recommendation}
              </p>
              <div className="mt-4 space-y-2 text-left text-sm">
                {[
                  ['Skill Match', match.skill_match],
                  ['Experience', match.experience_match],
                  ['Education', match.education_match],
                  ['Projects', match.project_relevance],
                  ['Semantic', match.semantic_similarity],
                ].map(([label, score]) => (
                  <div key={label as string} className="flex justify-between">
                    <span className="text-slate-500">{label}</span>
                    <span className="font-medium">{Math.round(score as number)}%</span>
                  </div>
                ))}
              </div>
              <p className="mt-4 text-xs text-slate-500">{match.interview_readiness}</p>
            </div>
          )}
          <div className="card p-6 text-center">
            <h3 className="font-semibold mb-4">ATS Score</h3>
            <ScoreRing score={candidate.ats_score} size={100} />
          </div>
        </div>
      </div>
    </div>
  );
}
