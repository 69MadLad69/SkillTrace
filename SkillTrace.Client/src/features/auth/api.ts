import axios from "axios";
import { api } from "@/lib/api/client";
import type { AuthResponse, User } from "./types";
import type { LoginInput, RegisterInput } from "./schemas";

export const authApi = {
  login: (input: LoginInput) =>
    api.post<AuthResponse>("/auth/login", input).then((r) => r.data),

  register: (input: Omit<RegisterInput, "confirmPassword">) =>
    api.post<AuthResponse>("/auth/register", input).then((r) => r.data),

  me: () => api.get<User>("/auth/me").then((r) => r.data),

  logout: () => api.post("/auth/logout").then((r) => r.data),

  refresh: () =>
    axios
      .post<{ accessToken: string }>("/api/auth/refresh", null, {
        withCredentials: true,
      })
      .then((r) => r.data),
};
