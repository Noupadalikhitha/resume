import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, MapPin, Archive, Edit, Trash2 } from 'lucide-react';
import toast from 'react-hot-toast';
import { jobsApi } from '../services/api';
import { formatSalary } from '../utils/helpers';
import type { Job } from '../types';
import { Modal } from '../components/ui/Modal';
import { useForm } from 'react-hook-form';

export default function JobsPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [editJob, setEditJob] = useState<Job | null>(null);
  const { register, handleSubmit, reset, formState: { isSubmitting } } = useForm();

  const fetchJobs = () => {
    jobsApi.list().then(({ data }) => setJobs(data.results || [])).finally(() => setLoading(false));
  };

  useEffect(() => { fetchJobs(); }, []);

  const onSubmit = async (data: Record<string, string>) => {
    const payload = {
      ...data,
      required_skills: data.required_skills?.split(',').map(s => s.trim()).filter(Boolean) || [],
      preferred_skills: data.preferred_skills?.split(',').map(s => s.trim()).filter(Boolean) || [],
      experience_min: Number(data.experience_min) || 0,
      experience_max: Number(data.experience_max) || 20,
      salary_min: Number(data.salary_min) || 0,
      salary_max: Number(data.salary_max) || 0,
    };
    try {
      if (editJob) {
        await jobsApi.update(editJob.id, payload);
        toast.success('Job updated');
      } else {
        await jobsApi.create(payload);
        toast.success('Job created');
      }
      setShowCreate(false);
      setEditJob(null);
      reset();
      fetchJobs();
    } catch {
      toast.error('Failed to save job');
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this job?')) return;
    await jobsApi.delete(id);
    toast.success('Job deleted');
    fetchJobs();
  };

  const handleArchive = async (id: string) => {
    await jobsApi.archive(id);
    toast.success('Job archived');
    fetchJobs();
  };

  const openEdit = (job: Job) => {
    setEditJob(job);
    reset({
      ...job,
      required_skills: job.required_skills.join(', '),
      preferred_skills: job.preferred_skills.join(', '),
    });
    setShowCreate(true);
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Job Listings</h1>
          <p className="text-slate-500 text-sm">{jobs.length} active positions</p>
        </div>
        <button onClick={() => { setEditJob(null); reset({}); setShowCreate(true); }} className="btn-primary">
          <Plus className="h-4 w-4" /> Create Job
        </button>
      </div>

      {loading ? (
        <div className="space-y-4">{Array.from({ length: 3 }).map((_, i) => <div key={i} className="card p-6 animate-pulse h-32" />)}</div>
      ) : jobs.length === 0 ? (
        <div className="card p-12 text-center">
          <p className="text-slate-700 mb-4">No jobs yet. Create your first job posting.</p>
          <button onClick={() => setShowCreate(true)} className="btn-primary">Create Job</button>
        </div>
      ) : (
        <div className="space-y-4">
          {jobs.map((job) => (
            <div key={job.id} className="card p-6 hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="text-lg font-semibold">{job.title}</h3>
                  <p className="text-slate-700 text-sm">{job.company} · {job.department}</p>
                  <div className="flex items-center gap-4 mt-2 text-sm text-slate-700 dark:text-slate-400">
                    <span className="flex items-center gap-1"><MapPin className="h-4 w-4" />{job.location || 'Remote'}</span>
                    <span>{formatSalary(job.salary_min, job.salary_max)}</span>
                    <span className="capitalize">{job.employment_type}</span>
                  </div>
                  <div className="flex flex-wrap gap-1.5 mt-3">
                    {job.required_skills.slice(0, 6).map(s => (
                      <span key={s} className="rounded-lg bg-brand-50 dark:bg-brand-950 text-brand-700 dark:text-brand-300 px-2 py-0.5 text-xs font-medium">{s}</span>
                    ))}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Link to={`/candidates?job_id=${job.id}`} className="btn-secondary text-xs">View Candidates</Link>
                  <button onClick={() => openEdit(job)} className="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800"><Edit className="h-4 w-4" /></button>
                  <button onClick={() => handleArchive(job.id)} className="p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800"><Archive className="h-4 w-4" /></button>
                  <button onClick={() => handleDelete(job.id)} className="p-2 rounded-lg hover:bg-red-50 text-red-600"><Trash2 className="h-4 w-4" /></button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal open={showCreate} onClose={() => { setShowCreate(false); setEditJob(null); }} title={editJob ? 'Edit Job' : 'Create Job'} size="lg">
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="text-sm font-medium">Job Title</label><input {...register('title', { required: true })} className="input mt-1" /></div>
            <div><label className="text-sm font-medium">Company</label><input {...register('company', { required: true })} className="input mt-1" /></div>
            <div><label className="text-sm font-medium">Department</label><input {...register('department')} className="input mt-1" /></div>
            <div><label className="text-sm font-medium">Location</label><input {...register('location')} className="input mt-1" /></div>
            <div><label className="text-sm font-medium">Min Experience (years)</label><input {...register('experience_min')} type="number" className="input mt-1" /></div>
            <div><label className="text-sm font-medium">Max Experience (years)</label><input {...register('experience_max')} type="number" className="input mt-1" /></div>
            <div><label className="text-sm font-medium">Salary Min</label><input {...register('salary_min')} type="number" className="input mt-1" /></div>
            <div><label className="text-sm font-medium">Salary Max</label><input {...register('salary_max')} type="number" className="input mt-1" /></div>
          </div>
          <div><label className="text-sm font-medium">Description</label><textarea {...register('description', { required: true })} rows={4} className="input mt-1" /></div>
          <div><label className="text-sm font-medium">Required Skills (comma-separated)</label><input {...register('required_skills')} className="input mt-1" placeholder="Python, Django, React" /></div>
          <div><label className="text-sm font-medium">Preferred Skills</label><input {...register('preferred_skills')} className="input mt-1" placeholder="AWS, Docker" /></div>
          <div><label className="text-sm font-medium">Education</label><input {...register('education')} className="input mt-1" /></div>
          <div>
            <label className="text-sm font-medium">Employment Type</label>
            <select {...register('employment_type')} className="input mt-1">
              <option value="full-time">Full Time</option>
              <option value="part-time">Part Time</option>
              <option value="contract">Contract</option>
              <option value="internship">Internship</option>
              <option value="remote">Remote</option>
            </select>
          </div>
          <button type="submit" disabled={isSubmitting} className="btn-primary w-full">{editJob ? 'Update Job' : 'Create Job'}</button>
        </form>
      </Modal>
    </div>
  );
}
