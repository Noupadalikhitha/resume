import { Link } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { Sparkles } from 'lucide-react';
import toast from 'react-hot-toast';
import { authApi } from '../services/api';

export default function ForgotPasswordPage() {
  const { register, handleSubmit, formState: { isSubmitting } } = useForm<{ email: string }>();

  const onSubmit = async (data: { email: string }) => {
    try {
      await authApi.forgotPassword(data.email);
      toast.success('If the email exists, a reset link has been sent.');
    } catch {
      toast.error('Something went wrong');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950 px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2 mb-6">
            <div className="rounded-xl bg-brand-600 p-2"><Sparkles className="h-5 w-5 text-white" /></div>
            <span className="font-bold text-xl">TalentFlow AI</span>
          </Link>
          <h1 className="text-2xl font-bold">Reset password</h1>
          <p className="text-slate-500 mt-1">Enter your email to receive a reset link</p>
        </div>
        <form onSubmit={handleSubmit(onSubmit)} className="card p-6 space-y-4">
          <input {...register('email', { required: true })} type="email" className="input" placeholder="Email address" />
          <button type="submit" disabled={isSubmitting} className="btn-primary w-full">Send Reset Link</button>
        </form>
        <p className="text-center text-sm text-slate-500 mt-4">
          <Link to="/login" className="text-brand-600 hover:underline">Back to sign in</Link>
        </p>
      </div>
    </div>
  );
}
