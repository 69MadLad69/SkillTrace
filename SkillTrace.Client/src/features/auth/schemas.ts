import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().email("Введіть коректну адресу пошти"),
  password: z.string().min(1, "Введіть пароль"),
});

export const registerSchema = z
  .object({
    fullName: z.string().min(2, "Введіть ваше імʼя"),
    email: z.string().email("Введіть коректну адресу пошти"),
    password: z.string().min(8, "Щонайменше 8 символів"),
    confirmPassword: z.string(),
  })
  .refine((v) => v.password === v.confirmPassword, {
    message: "Паролі не збігаються",
    path: ["confirmPassword"],
  });

export type LoginInput = z.infer<typeof loginSchema>;
export type RegisterInput = z.infer<typeof registerSchema>;
