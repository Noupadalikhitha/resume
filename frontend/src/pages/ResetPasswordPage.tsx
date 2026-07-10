import { Link, useSearchParams, useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import toast from 'react-hot-toast';
import { authApi } from '../services/api';

export default function ResetPasswordPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const token = params.get('token') || '';
  const { register, handleSubmit, formState: { isSubmitting } } = useForm<{ password: string; confirm: string }>();

  const onSubmit = async (data: { password: string; confirm: string }) => {
    if (data.password !== data.confirm) {
      toast.error('Passwords do not match');
      return;
    }
    try {
      await authApi.resetPassword(token, data.password);
      toast.success('Password reset successful!');
      navigate('/login');
    } catch {
      toast.error('Invalid or expired reset token');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950 px-4">
      <div className="w-full max-w-md card p-6">
        <h1 className="text-2xl font-bold mb-4">Set new password</h1>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <input {...register('password', { required: true, minLength: 8 })} type="password" className="input" placeholder="New password" />
          <input {...register('confirm', { required: true })} type="password" className="input" placeholder="Confirm password" />
          <button type="submit" disabled={isSubmitting} className="btn-primary w-full">Reset Password</button>
        </form>
        <p className="text-center text-sm mt-4"><Link to="/login" className="text-brand-600 hover:underline">Back to sign in</Link></p>
      </div>
    </div>
  );
}
