"use client";

import { useMutation } from "@tanstack/react-query";
import { useAuth } from "@/lib/auth/auth-context";

export function useLoginMutation() {
  const { login } = useAuth();
  return useMutation({ mutationFn: login });
}

export function useRegisterMutation() {
  const { register } = useAuth();
  return useMutation({ mutationFn: register });
}
