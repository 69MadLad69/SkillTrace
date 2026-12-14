"use client";

import { type ReactNode, useMemo, useState } from "react";
import { useAuth } from "@/lib/auth/auth-context";
import { SiteHeader } from "@/components/layout/site-header";
import { ShowMore, SortSelect, sortItems, type SortKey } from "@/components/ui/filter-bar";
import { StatsGrid } from "@/features/account/components/stats-grid";
import { HistoryList } from "@/features/account/components/history-list";
import { ProgressList } from "@/features/account/components/progress-list";
import { ProfileForm } from "@/features/account/components/profile-form";
import { PasswordForm } from "@/features/account/components/password-form";
import { useHistory, useStats } from "@/features/account/hooks";
import { useMyCourses } from "@/features/courses/hooks";

function Card({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="rounded-2xl border border-border p-6">
      <h2 className="text-lg font-semibold tracking-tight">{title}</h2>
      <div className="mt-4">{children}</div>
    </section>
  );
}

export default function AccountPage() {
  const { user, status } = useAuth();
  const authed = status === "authenticated";

  const stats = useStats(authed);
  const history = useHistory(authed);
  const mine = useMyCourses(authed);
  const [progShown, setProgShown] = useState(5);
  const [progSort, setProgSort] = useState<SortKey>("newest");
  const [histShown, setHistShown] = useState(8);

  const progress = useMemo(() => sortItems(mine.data ?? [], progSort), [mine.data, progSort]);
  const historyItems = history.data ?? [];

  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="mx-auto max-w-5xl space-y-8 px-4 py-10">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">Профіль</h1>
          <p className="mt-1 text-muted-foreground">{user?.email}</p>
        </div>

        {authed && <StatsGrid stats={stats.data} isLoading={stats.isLoading} />}

        <div className="grid gap-6 lg:grid-cols-2">
          <Card title="Дані акаунта">
            <ProfileForm />
          </Card>
          <Card title="Зміна пароля">
            <PasswordForm />
          </Card>
        </div>

        {authed && (
          <>
            <Card title="Мій прогрес">
              {mine.isLoading ? (
                <p className="text-sm text-muted-foreground">Завантаження…</p>
              ) : progress.length === 0 ? (
                <ProgressList courses={[]} />
              ) : (
                <>
                  {progress.length > 1 && (
                    <div className="mb-4 flex justify-end">
                      <SortSelect value={progSort} onChange={setProgSort} />
                    </div>
                  )}
                  <ProgressList courses={progress.slice(0, progShown)} />
                  <ShowMore onClick={() => setProgShown((n) => n + 5)} remaining={progress.length - progShown} step={5} />
                </>
              )}
            </Card>
            <Card title="Історія навчання">
              {history.isLoading ? (
                <p className="text-sm text-muted-foreground">Завантаження…</p>
              ) : (
                <>
                  <HistoryList items={historyItems.slice(0, histShown)} />
                  <ShowMore onClick={() => setHistShown((n) => n + 8)} remaining={historyItems.length - histShown} step={8} />
                </>
              )}
            </Card>
          </>
        )}
      </main>
    </div>
  );
}
