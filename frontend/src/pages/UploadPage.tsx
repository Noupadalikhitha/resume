import { useEffect, useState, useRef } from 'react';
import { Upload, FileText, X, CheckCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import { candidatesApi, jobsApi } from '../services/api';
import type { Job } from '../types';

const ALLOWED = ['pdf', 'docx', 'doc'];

function validateFile(f: File): boolean {
  const ext = f.name.split('.').pop()?.toLowerCase() || '';
  if (!ALLOWED.includes(ext)) {
    toast.error(`${f.name}: Only PDF and DOCX files are supported`);
    return false;
  }
  if (f.size > 10 * 1024 * 1024) {
    toast.error(`${f.name}: File exceeds 10MB limit`);
    return false;
  }
  return true;
}

export default function UploadPage() {
  const [files, setFiles] = useState<File[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [jobId, setJobId] = useState('');
  const [uploading, setUploading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [results, setResults] = useState<{ candidate: { name: string; match_score: number }; ats_score: { overall_ats_score: number } }[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    jobsApi.list().then(({ data }) => setJobs(data.results || []));
  }, []);

  const addFiles = (incoming: FileList | File[]) => {
    const valid = Array.from(incoming).filter(validateFile);
    setFiles(prev => [...prev, ...valid]);
  };

  const handleUpload = async () => {
    if (!files.length) return toast.error('Please select files to upload');
    setUploading(true);
    try {
      const { data } = await candidatesApi.upload(files, jobId || undefined);
      setResults(data.uploaded || []);
      toast.success(`${data.count} resume(s) uploaded and parsed successfully`);
      setFiles([]);
    } catch {
      toast.error('Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold mb-2">Upload Resume</h1>
      <p className="text-slate-500 text-sm mb-6">Upload PDF or DOCX resumes for AI parsing and candidate matching</p>

      <div className="mb-4">
        <label className="text-sm font-medium">Match against Job (optional)</label>
        <select value={jobId} onChange={(e) => setJobId(e.target.value)} className="input mt-1">
          <option value="">No job — parse only</option>
          {jobs.map(j => <option key={j.id} value={j.id}>{j.title} — {j.company}</option>)}
        </select>
      </div>

      <div
        onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
        onDragLeave={() => setDragActive(false)}
        onDrop={(e) => { e.preventDefault(); setDragActive(false); addFiles(e.dataTransfer.files); }}
        onClick={() => inputRef.current?.click()}
        className={`card border-2 border-dashed p-12 text-center cursor-pointer transition-colors ${
          dragActive ? 'border-brand-500 bg-brand-50 dark:bg-brand-950' : 'border-slate-300 dark:border-slate-700 hover:border-brand-400'
        }`}
      >
        <input ref={inputRef} type="file" multiple accept=".pdf,.docx,.doc" className="hidden" onChange={(e) => e.target.files && addFiles(e.target.files)} />
        <Upload className="h-12 w-12 mx-auto text-slate-600 mb-4" />
        <p className="font-medium">{dragActive ? 'Drop files here' : 'Drag & drop resumes here'}</p>
        <p className="text-sm text-slate-700 mt-1">or click to browse · PDF, DOCX · Max 10MB each</p>
      </div>

      {files.length > 0 && (
        <div className="card p-4 mt-4 space-y-2">
          <h3 className="font-medium text-sm mb-2">{files.length} file(s) selected</h3>
          {files.map((f, i) => (
            <div key={i} className="flex items-center justify-between py-2 border-b border-slate-100 dark:border-slate-800 last:border-0">
              <div className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-brand-600" />
                <span className="text-sm">{f.name}</span>
                <span className="text-xs text-slate-600">({(f.size / 1024).toFixed(0)} KB)</span>
              </div>
              <button onClick={(e) => { e.stopPropagation(); setFiles(prev => prev.filter((_, j) => j !== i)); }} className="p-1 hover:bg-slate-100 dark:hover:bg-slate-800 rounded"><X className="h-4 w-4" /></button>
            </div>
          ))}
          <button onClick={handleUpload} disabled={uploading} className="btn-primary w-full mt-3">
            {uploading ? 'Processing with AI...' : `Upload & Parse ${files.length} Resume(s)`}
          </button>
        </div>
      )}

      {results.length > 0 && (
        <div className="card p-4 mt-6">
          <h3 className="font-semibold mb-3 flex items-center gap-2"><CheckCircle className="h-5 w-5 text-emerald-500" /> Upload Results</h3>
          {results.map((r, i) => (
            <div key={i} className="flex items-center justify-between py-2 border-b border-slate-100 dark:border-slate-800 last:border-0">
              <span className="font-medium">{r.candidate.name}</span>
              <div className="flex gap-3 text-sm">
                <span>Match: {Math.round(r.candidate.match_score)}%</span>
                <span>ATS: {Math.round(r.ats_score.overall_ats_score)}%</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
