import { useForm } from 'react-hook-form';
import toast from 'react-hot-toast';
import { useAuth } from '../context/AuthContext';
import { authApi } from '../services/api';

export default function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const { register, handleSubmit, formState: { isSubmitting } } = useForm({
    defaultValues: {
      first_name: user?.first_name || '',
      last_name: user?.last_name || '',
      company: user?.company || '',
      department: user?.department || '',
      phone: user?.phone || '',
    },
  });

  const onSubmit = async (data: Record<string, string>) => {
    try {
      await authApi.updateProfile(data);
      await refreshUser();
      toast.success('Profile updated');
    } catch {
      toast.error('Failed to update profile');
    }
  };

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold mb-6">Profile Settings</h1>

      <div className="card p-6 mb-6">
        <div className="flex items-center gap-4 mb-6">
          <div className="h-16 w-16 rounded-full bg-brand-100 dark:bg-brand-900 flex items-center justify-center text-xl font-bold text-brand-700">
            {user?.first_name?.[0]}{user?.last_name?.[0]}
          </div>
          <div>
            <h2 className="font-semibold text-lg">{user?.first_name} {user?.last_name}</h2>
            <p className="text-sm text-slate-500">{user?.email}</p>
            <span className="inline-block mt-1 rounded-full bg-brand-50 dark:bg-brand-950 text-brand-700 dark:text-brand-300 px-2 py-0.5 text-xs font-medium capitalize">{user?.role}</span>
          </div>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="text-sm font-medium">First Name</label><input {...register('first_name')} className="input mt-1" /></div>
            <div><label className="text-sm font-medium">Last Name</label><input {...register('last_name')} className="input mt-1" /></div>
          </div>
          <div><label className="text-sm font-medium">Company</label><input {...register('company')} className="input mt-1" /></div>
          <div><label className="text-sm font-medium">Department</label><input {...register('department')} className="input mt-1" /></div>
          <div><label className="text-sm font-medium">Phone</label><input {...register('phone')} className="input mt-1" /></div>
          <div className="flex gap-3">
            <button type="submit" disabled={isSubmitting} className="btn-primary">Save Changes</button>
            <a href="/settings" className="btn-secondary">App Settings</a>
          </div>
        </form>
      </div>
    </div>
  );
}
