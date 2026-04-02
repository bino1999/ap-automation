'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@store';
import { ApiClient } from '@services/api';
import { Button } from '@components/Button';
import toast from 'react-hot-toast';

export default function LoginPage() {
  const router = useRouter();
  const { setUser, setToken } = useAuthStore();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const api = ApiClient.getInstance();
      const response = await api.login(email, password);

      setToken(response.access_token);
      setUser({
        id: response.id,
        name: response.name,
        email: response.email,
        role: response.role as 'admin' | 'reviewer' | 'viewer',
        active: true,
        created_at: new Date().toISOString(),
      });
      toast.success('Login successful!');
      router.push('/dashboard');
    } catch (error) {
      toast.error('Login failed. Please check your credentials.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async () => {
    setLoading(true);
    try {
      const api = ApiClient.getInstance();
      const name = email.split('@')[0];
      await api.register(name, email, password);

      // Auto-login after successful registration
      const response = await api.login(email, password);
      setToken(response.access_token);
      setUser({
        id: response.id,
        name: response.name,
        email: response.email,
        role: response.role as 'admin' | 'reviewer' | 'viewer',
        active: true,
        created_at: new Date().toISOString(),
      });
      toast.success('Account created successfully!');
      router.push('/dashboard');
    } catch (error) {
      toast.error('Registration failed. Email may already exist.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-sky-500 to-blue-700">
      <div className="bg-white rounded-lg shadow-xl p-8 w-full max-w-md">
        <h1 className="text-3xl font-bold text-center text-gray-900 mb-2">AP Automation</h1>
        <p className="text-center text-gray-600 mb-8">Accounts Payable Processing System</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="you@example.com"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="••••••••"
              required
            />
          </div>

          <Button
            type="submit"
            variant="primary"
            loading={loading}
            className="w-full mt-6"
          >
            Login
          </Button>
        </form>

        <div className="mt-6 pt-6 border-t">
          <p className="text-center text-sm text-gray-600 mb-4">Don't have an account?</p>
          <Button
            type="button"
            variant="secondary"
            loading={loading}
            onClick={handleRegister}
            className="w-full"
          >
            Create Account
          </Button>
        </div>

        <div className="mt-8 p-4 bg-blue-50 rounded-lg">
          <p className="text-xs text-gray-600 text-center">
            Demo credentials: test@example.com / password
          </p>
        </div>
      </div>
    </div>
  );
}
