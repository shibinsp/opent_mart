import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { authService } from '@services/auth.service';
import { storage } from '@utils/storage';
import { STORAGE_KEYS, QUERY_KEYS } from '@utils/constants';
import type { LoginCredentials, RegisterData, User } from '@types/index';

export function useAuth() {
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  // Get current user query
  const { data: user, isLoading: isLoadingUser } = useQuery({
    queryKey: [QUERY_KEYS.AUTH.USER],
    queryFn: () => authService.getCurrentUser(),
    retry: false,
    staleTime: 1000 * 60 * 5, // 5 minutes
  });

  // Login mutation
  const loginMutation = useMutation({
    mutationFn: (credentials: LoginCredentials) => authService.login(credentials),
    onSuccess: (response) => {
      const { user, tokens } = response.data;
      storage.set(STORAGE_KEYS.ACCESS_TOKEN, tokens.access_token);
      storage.set(STORAGE_KEYS.REFRESH_TOKEN, tokens.refresh_token);
      storage.set(STORAGE_KEYS.USER, user);
      
      queryClient.setQueryData([QUERY_KEYS.AUTH.USER], user);
      toast.success('Welcome back!');
      navigate('/');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Login failed');
    },
  });

  // Register mutation
  const registerMutation = useMutation({
    mutationFn: (data: RegisterData) => authService.register(data),
    onSuccess: (response) => {
      const { user, tokens } = response.data;
      storage.set(STORAGE_KEYS.ACCESS_TOKEN, tokens.access_token);
      storage.set(STORAGE_KEYS.REFRESH_TOKEN, tokens.refresh_token);
      storage.set(STORAGE_KEYS.USER, user);
      
      queryClient.setQueryData([QUERY_KEYS.AUTH.USER], user);
      toast.success('Account created successfully!');
      navigate('/');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Registration failed');
    },
  });

  // Logout mutation
  const logoutMutation = useMutation({
    mutationFn: () => authService.logout(),
    onSuccess: () => {
      storage.remove(STORAGE_KEYS.ACCESS_TOKEN);
      storage.remove(STORAGE_KEYS.REFRESH_TOKEN);
      storage.remove(STORAGE_KEYS.USER);
      
      queryClient.clear();
      toast.success('Logged out successfully');
      navigate('/');
    },
    onError: () => {
      // Still clear local storage on error
      storage.remove(STORAGE_KEYS.ACCESS_TOKEN);
      storage.remove(STORAGE_KEYS.REFRESH_TOKEN);
      storage.remove(STORAGE_KEYS.USER);
      queryClient.clear();
      navigate('/');
    },
  });

  // Update profile mutation
  const updateProfileMutation = useMutation({
    mutationFn: (data: Partial<User>) => authService.updateProfile(data),
    onSuccess: (response) => {
      queryClient.setQueryData([QUERY_KEYS.AUTH.USER], response.data);
      storage.set(STORAGE_KEYS.USER, response.data);
      toast.success('Profile updated successfully');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to update profile');
    },
  });

  // Request OTP mutation
  const requestOTPMutation = useMutation({
    mutationFn: (phone: string) => authService.requestOTP(phone),
    onSuccess: () => {
      toast.success('OTP sent to your phone');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to send OTP');
    },
  });

  return {
    user,
    isLoading: isLoadingUser,
    isAuthenticated: !!user,
    login: loginMutation.mutate,
    isLoggingIn: loginMutation.isPending,
    register: registerMutation.mutate,
    isRegistering: registerMutation.isPending,
    logout: logoutMutation.mutate,
    isLoggingOut: logoutMutation.isPending,
    updateProfile: updateProfileMutation.mutate,
    isUpdatingProfile: updateProfileMutation.isPending,
    requestOTP: requestOTPMutation.mutate,
    isRequestingOTP: requestOTPMutation.isPending,
  };
}
