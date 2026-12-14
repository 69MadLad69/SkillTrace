import { z } from "zod";

export const profileSchema = z.object({
  fullName: z.string().min(2, "Введіть ваше імʼя"),
  email: z.string().email("Введіть коректну пошту"),
});

export const passwordSchema = z
  .object({
    currentPassword: z.string().min(1, "Введіть поточний пароль"),
    newPassword: z.string().min(8, "Щонайменше 8 символів"),
    confirmPassword: z.string(),
  })
  .refine((v) => v.newPassword === v.confirmPassword, {
    message: "Паролі не збігаються",
    path: ["confirmPassword"],
  });

export type ProfileInput = z.infer<typeof profileSchema>;
export type PasswordInput = z.infer<typeof passwordSchema>;
