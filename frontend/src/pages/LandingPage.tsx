import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Sparkles, ArrowRight, Brain, Target, BarChart3, Shield,
  Upload, Zap, CheckCircle,
} from 'lucide-react';

const features = [
  { icon: Brain, title: 'AI-Powered Matching', desc: 'Semantic similarity with Sentence Transformers and FAISS vector search.' },
  { icon: Target, title: 'Smart Ranking', desc: 'Multi-factor scoring: skills, experience, education, and projects.' },
  { icon: BarChart3, title: 'Analytics Dashboard', desc: 'Hiring funnel, skill distribution, and pipeline insights.' },
  { icon: Shield, title: 'ATS Compatibility', desc: 'Resume scoring with actionable improvement suggestions.' },
  { icon: Upload, title: 'Bulk Upload', desc: 'Drag & drop PDF/DOCX with automatic parsing and skill extraction.' },
  { icon: Zap, title: 'Interview Generator', desc: 'AI-generated questions tailored to resume and job description.' },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white dark:bg-slate-950">
      <nav className="flex items-center justify-between px-6 py-4 max-w-7xl mx-auto">
        <div className="flex items-center gap-2">
          <div className="rounded-xl bg-brand-600 p-2"><Sparkles className="h-5 w-5 text-white" /></div>
          <span className="font-bold text-xl">TalentFlow AI</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login" className="btn-secondary">Sign In</Link>
          <Link to="/register" className="btn-primary">Get Started</Link>
        </div>
      </nav>

      <section className="max-w-7xl mx-auto px-6 py-20 text-center">
        <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }}>
          <span className="inline-block rounded-full bg-brand-50 dark:bg-brand-950 text-brand-700 dark:text-brand-300 px-4 py-1.5 text-sm font-medium mb-6">
            AI Resume Screening & Candidate Ranking
          </span>
          <h1 className="text-5xl md:text-6xl font-extrabold tracking-tight mb-6">
            Hire Smarter with<br />
            <span className="text-brand-600">AI-Powered Screening</span>
          </h1>
          <p className="text-xl text-slate-700 dark:text-slate-400 max-w-2xl mx-auto mb-8">
            Enterprise-grade ATS with semantic matching, skill extraction, candidate ranking,
            and interview question generation — built for modern HR teams.
          </p>
          <div className="flex items-center justify-center gap-4">
            <Link to="/register" className="btn-primary text-base px-6 py-3">
              Start Free Trial <ArrowRight className="h-5 w-5" />
            </Link>
            <Link to="/login" className="btn-secondary text-base px-6 py-3">View Demo</Link>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mt-16 card p-2 max-w-4xl mx-auto"
        >
          <div className="rounded-xl bg-gradient-to-br from-brand-50 to-purple-50 dark:from-brand-950 dark:to-purple-950 p-8 md:p-12">
            <div className="grid grid-cols-3 gap-6 text-left">
              {[
                { label: 'Match Accuracy', value: '94%' },
                { label: 'Time Saved', value: '75%' },
                { label: 'Skills Detected', value: '200+' },
              ].map((s) => (
                <div key={s.label}>
                  <p className="text-3xl font-bold text-brand-600">{s.value}</p>
                  <p className="text-sm text-slate-700 dark:text-slate-400 mt-1">{s.label}</p>
                </div>
              ))}
            </div>
          </div>
        </motion.div>
      </section>

      <section className="max-w-7xl mx-auto px-6 py-20">
        <h2 className="text-3xl font-bold text-center mb-12">Everything you need to hire top talent</h2>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map(({ icon: Icon, title, desc }, i) => (
            <motion.div
              key={title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="card p-6 hover:shadow-md transition-shadow"
            >
              <div className="rounded-xl bg-brand-50 dark:bg-brand-950 p-3 w-fit mb-4">
                <Icon className="h-6 w-6 text-brand-600" />
              </div>
              <h3 className="font-semibold text-lg mb-2">{title}</h3>
              <p className="text-slate-700 dark:text-slate-400 text-sm">{desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      <section className="bg-brand-600 text-white py-16">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <h2 className="text-3xl font-bold mb-4">Ready to transform your hiring?</h2>
          <p className="text-brand-100 mb-8 max-w-xl mx-auto">
            Join HR teams using AI to screen resumes 10x faster with higher accuracy.
          </p>
          <div className="flex flex-wrap items-center justify-center gap-4 mb-8">
            {['JWT Auth & RBAC', 'MongoDB + FAISS', 'Docker Ready', 'OpenAPI Docs'].map((t) => (
              <span key={t} className="flex items-center gap-1.5 text-sm text-brand-100">
                <CheckCircle className="h-4 w-4" /> {t}
              </span>
            ))}
          </div>
          <Link to="/register" className="inline-flex items-center gap-2 rounded-xl bg-white text-brand-700 px-6 py-3 font-semibold hover:bg-brand-50 transition-colors">
            Get Started Now <ArrowRight className="h-5 w-5" />
          </Link>
        </div>
      </section>

      <footer className="border-t border-slate-200 dark:border-slate-800 py-8 text-center text-sm text-slate-700">
        &copy; 2026 TalentFlow AI. Built for Software Engineering portfolios.
      </footer>
    </div>
  );
}
