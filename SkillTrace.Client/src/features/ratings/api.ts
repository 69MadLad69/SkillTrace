import { api } from "@/lib/api/client";
import type { MyRating, RatingSummary } from "./types";

export const ratingsApi = {
  reviews: (courseId: string) =>
    api.get<RatingSummary>(`/courses/${courseId}/reviews`).then((r) => r.data),
  rate: (courseId: string, body: { stars: number; comment: string }) =>
    api.put<MyRating>(`/courses/${courseId}/rating`, body).then((r) => r.data),
};
