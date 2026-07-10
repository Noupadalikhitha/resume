import { Link, useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { Sparkles } from 'lucide-react';
import toast from 'react-hot-toast';
import { useAuth } from '../context/AuthContext';

interface RegisterForm {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
  role: string;
  company: string;
}

export default function RegisterPage() {
  const { register: registerUser } = useAuth();
  const navigate = useNavigate();
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<RegisterForm>({
    defaultValues: {
      role: 'recruiter',
      company: '',
    },
  });

  const getErrorMessage = (error: unknown) => {
    if (error && typeof error === 'object' && 'response' in error) {
      const response = (error as { response?: { data?: Record<string, unknown> } }).response;
      const data = response?.data;
      if (data) {
        if (typeof data.error === 'string') return data.error;
        for (const value of Object.values(data)) {
          if (Array.isArray(value) && value[0]) return String(value[0]);
          if (typeof value === 'string') return value;
        }
      }
    }
    return 'Registration failed. Please check your details and try again.';
  };

  const onSubmit = async (data: RegisterForm) => {
    try {
      await registerUser(data);
      toast.success('Account created successfully!');
      navigate('/dashboard');
    } catch (error) {
      toast.error(getErrorMessage(error));
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 px-4 py-8 dark:bg-slate-950">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2 mb-6">
            <div className="rounded-xl bg-brand-600 p-2"><Sparkles className="h-5 w-5 text-white" /></div>
            <span className="font-bold text-xl text-slate-900 dark:text-white">TalentFlow AI</span>
          </Link>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Create your account</h1>
          <p className="mt-2 text-sm text-slate-700 dark:text-slate-400">
            Register to manage candidates, jobs, and AI-powered screening.
          </p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="card p-6 space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium mb-1.5 text-slate-800 dark:text-slate-300">First Name</label>
              <input {...register('first_name', { required: true })} className="input" placeholder="Jane" />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1.5 text-slate-800 dark:text-slate-300">Last Name</label>
              <input {...register('last_name', { required: true })} className="input" placeholder="Doe" />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium mb-1.5 text-slate-800 dark:text-slate-300">Email</label>
            <input {...register('email', { required: true })} type="email" className="input" placeholder="you@company.com" />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1.5 text-slate-800 dark:text-slate-300">Password</label>
            <input {...register('password', { required: true, minLength: 8 })} type="password" className="input" placeholder="At least 8 characters" />
            {errors.password && <p className="text-red-500 text-xs mt-1">Minimum 8 characters</p>}
          </div>
          <div>
            <label className="block text-sm font-medium mb-1.5 text-slate-800 dark:text-slate-300">Role</label>
            <select {...register('role')} className="input">
              <option value="recruiter">Recruiter</option>
              <option value="hr">HR</option>
              <option value="admin">Admin</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium mb-1.5 text-slate-800 dark:text-slate-300">Company</label>
            <input {...register('company')} className="input" placeholder="Your company" />
          </div>
          <button type="submit" disabled={isSubmitting} className="btn-primary w-full">
            {isSubmitting ? 'Creating...' : 'Create Account'}
          </button>
        </form>

        <p className="text-center text-sm text-slate-700 dark:text-slate-400 mt-4">
          Already have an account? <Link to="/login" className="text-brand-600 font-medium hover:underline">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
