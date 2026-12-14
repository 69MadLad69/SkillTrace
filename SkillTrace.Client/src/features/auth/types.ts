export type Role = "student" | "teacher" | "admin";

export interface User {
  id: string;
  email: string;
  fullName: string;
  roles: Role[];
}

export interface AuthResponse {
  accessToken: string;
  user: User;
}
