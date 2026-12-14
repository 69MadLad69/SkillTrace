"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { accountApi } from "./api";
import { useAuth } from "@/lib/auth/auth-context";

export function useStats(enabled = true) {
  return useQuery({ queryKey: ["me", "stats"], queryFn: accountApi.stats, enabled });
}

export function useHistory(enabled = true) {
  return useQuery({ queryKey: ["me", "history"], queryFn: accountApi.history, enabled });
}

export function useUpdateProfile() {
  const { updateUser } = useAuth();
  return useMutation({
    mutationFn: (body: { fullName: string; email: string }) => accountApi.updateProfile(body),
    onSuccess: (user) => updateUser(user),
  });
}

export function useChangePassword() {
  return useMutation({
    mutationFn: (vars: { currentPassword: string; newPassword: string }) =>
      accountApi.changePassword(vars.currentPassword, vars.newPassword),
  });
}
