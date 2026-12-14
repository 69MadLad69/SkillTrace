import { NextResponse, type NextRequest } from "next/server";

const REFRESH_COOKIE = "refresh_token";
const PROTECTED_PREFIXES = ["/learning", "/my-courses", "/groups", "/knowledge", "/admin", "/account"];
const AUTH_PAGES = ["/login", "/register"];

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const hasSession = request.cookies.has(REFRESH_COOKIE);

  const isProtected = PROTECTED_PREFIXES.some(
    (p) => pathname === p || pathname.startsWith(`${p}/`),
  );

  if (isProtected && !hasSession) {
    const url = new URL("/login", request.url);
    url.searchParams.set("next", pathname);
    return NextResponse.redirect(url);
  }

  if (AUTH_PAGES.includes(pathname) && hasSession) {
    return NextResponse.redirect(new URL("/", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    "/learning/:path*",
    "/knowledge/:path*",
    "/my-courses/:path*",
    "/groups/:path*",
    "/admin/:path*",
    "/account/:path*",
    "/login",
    "/register",
  ],
};
