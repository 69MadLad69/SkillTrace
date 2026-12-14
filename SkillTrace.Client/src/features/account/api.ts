import { api } from "@/lib/api/client";
import type { User } from "@/features/auth/types";
import type { HistoryItem, UserStats } from "./types";

export const accountApi = {
  updateProfile: (body: { fullName: string; email: string }) =>
    api.patch<User>("/auth/me", body).then((r) => r.data),
  changePassword: (currentPassword: string, newPassword: string) =>
    api.post("/auth/change-password", { currentPassword, newPassword }).then((r) => r.data),
  stats: () => api.get<UserStats>("/me/stats").then((r) => r.data),
  history: () => api.get<HistoryItem[]>("/me/history").then((r) => r.data),
};
