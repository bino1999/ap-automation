'use client';

import { useRouter } from 'next/navigation';
import { useEffect } from 'react';
import { useAuthStore } from '@store';
import { ApiClient } from '@services/api';

export const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const router = useRouter();
  const { token, setUser } = useAuthStore();

  useEffect(() => {
    if (!token) {
      router.push('/');
      return;
    }

    // Fetch current user to verify token
    const verifyToken = async () => {
      try {
        const api = ApiClient.getInstance();
        const user = await api.getCurrentUser();
        setUser(user);
      } catch (error) {
        // Token is invalid
        localStorage.removeItem('access_token');
        router.push('/');
      }
    };

    verifyToken();
  }, [token, router, setUser]);

  if (!token) {
    return null;
  }

  return <>{children}</>;
};
