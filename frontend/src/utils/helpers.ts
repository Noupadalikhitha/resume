import clsx, { ClassValue } from 'clsx';

export function cn(...inputs: ClassValue[]) {
  return clsx(inputs);
}

export function getScoreColor(score: number): string {
  if (score >= 85) return 'text-emerald-600 bg-emerald-50 dark:bg-emerald-950 dark:text-emerald-400';
  if (score >= 70) return 'text-blue-600 bg-blue-50 dark:bg-blue-950 dark:text-blue-400';
  if (score >= 50) return 'text-amber-600 bg-amber-50 dark:bg-amber-950 dark:text-amber-400';
  return 'text-red-600 bg-red-50 dark:bg-red-950 dark:text-red-400';
}

export function getStatusColor(status: string): string {
  const map: Record<string, string> = {
    new: 'bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300',
    screening: 'bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-300',
    interview: 'bg-purple-100 text-purple-700 dark:bg-purple-950 dark:text-purple-300',
    selected: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300',
    rejected: 'bg-red-100 text-red-700 dark:bg-red-950 dark:text-red-300',
  };
  return map[status] || map.new;
}

export function formatSalary(min: number, max: number): string {
  if (!min && !max) return 'Not specified';
  const fmt = (n: number) => `$${(n / 1000).toFixed(0)}K`;
  return `${fmt(min)} - ${fmt(max)}`;
}
