from __future__ import annotations

import hashlib
import os
import uuid
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Cookie, Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-me")
JWT_ALG = "HS256"
ACCESS_TTL = timedelta(minutes=15)
REFRESH_TTL = timedelta(days=7)
REFRESH_COOKIE = "refresh_token"
IS_PROD = os.getenv("ENV") == "production"
APP_ORIGIN = os.getenv("APP_ORIGIN", "http://localhost:3000")

app = FastAPI(title="Adaptive LMS - Dev API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[APP_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

bearer = HTTPBearer(auto_error=False)

def _hash(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()


class UserRow(BaseModel):
    id: str
    email: str
    fullName: str
    roles: list[str]
    salt: str
    password_hash: str


USERS: dict[str, UserRow] = {}
_USERS_BY_ID: dict[str, UserRow] = {}


def _seed(email: str, full_name: str, roles: list[str], password: str) -> UserRow:
    salt = uuid.uuid4().hex
    row = UserRow(id=str(uuid.uuid4()), email=email, fullName=full_name,
                  roles=roles, salt=salt, password_hash=_hash(password, salt))
    USERS[email] = row
    _USERS_BY_ID[row.id] = row
    return row


_seed("student@demo.io", "Олена Петренко", ["user"], "password123")
_seed("teacher@demo.io", "Андрій Мельник", ["user"], "password123")
_seed("admin@demo.io", "Demo Admin", ["user", "admin"], "password123")


class PublicUser(BaseModel):
    id: str
    email: str
    fullName: str
    roles: list[str]


class LoginBody(BaseModel):
    email: str
    password: str


class RegisterBody(BaseModel):
    fullName: str
    email: str
    password: str


class TokenUser(BaseModel):
    accessToken: str
    user: PublicUser


class AccessToken(BaseModel):
    accessToken: str


def _make_token(sub: str, ttl: timedelta, kind: str) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": sub, "type": kind, "iat": now, "exp": now + ttl},
                      JWT_SECRET, algorithm=JWT_ALG)


def _public(u: UserRow) -> PublicUser:
    return PublicUser(id=u.id, email=u.email, fullName=u.fullName, roles=u.roles)


def _set_refresh_cookie(resp: Response, email: str) -> None:
    resp.set_cookie(REFRESH_COOKIE, _make_token(email, REFRESH_TTL, "refresh"),
                    httponly=True, secure=IS_PROD, samesite="lax", path="/",
                    max_age=int(REFRESH_TTL.total_seconds()))


def current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> UserRow:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    try:
        payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=[JWT_ALG])
        if payload.get("type") != "access":
            raise ValueError("wrong token type")
        user = USERS.get(payload["sub"])
    except Exception:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    return user


def optional_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> UserRow | None:
    if creds is None:
        return None
    try:
        payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=[JWT_ALG])
        if payload.get("type") != "access":
            return None
        return USERS.get(payload["sub"])
    except Exception:
        return None


@app.post("/auth/register", response_model=TokenUser)
def register(body: RegisterBody, response: Response) -> TokenUser:
    if body.email in USERS:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    row = _seed(body.email, body.fullName, ["user"], body.password)
    _set_refresh_cookie(response, row.email)
    return TokenUser(accessToken=_make_token(row.email, ACCESS_TTL, "access"), user=_public(row))


@app.post("/auth/login", response_model=TokenUser)
def login(body: LoginBody, response: Response) -> TokenUser:
    user = USERS.get(body.email)
    if user is None or _hash(body.password, user.salt) != user.password_hash:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")
    _set_refresh_cookie(response, user.email)
    return TokenUser(accessToken=_make_token(user.email, ACCESS_TTL, "access"), user=_public(user))


@app.post("/auth/refresh", response_model=AccessToken)
def refresh(refresh_token: str | None = Cookie(default=None)) -> AccessToken:
    if refresh_token is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "No refresh cookie")
    try:
        payload = jwt.decode(refresh_token, JWT_SECRET, algorithms=[JWT_ALG])
        if payload.get("type") != "refresh":
            raise ValueError("wrong token type")
        email = payload["sub"]
    except Exception:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid refresh token")
    if email not in USERS:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    return AccessToken(accessToken=_make_token(email, ACCESS_TTL, "access"))


@app.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response) -> None:
    response.delete_cookie(REFRESH_COOKIE, path="/")


@app.get("/auth/me", response_model=PublicUser)
def me(user: UserRow = Depends(current_user)) -> PublicUser:
    return _public(user)

class Course(BaseModel):
    id: str
    title: str
    description: str
    category: str
    visibility: str # "public" | "private"
    tags: list[str]
    rating: float
    ratingCount: int
    lessonCount: int
    enrolledCount: int
    ownerName: str


class EnrolledCourse(Course):
    progress: int
    nextTopic: str


class CourseItem(BaseModel):
    id: str
    kind: str # "lesson" | "quiz"
    title: str
    status: str # completed | in_progress | not_started


class CourseTopic(BaseModel):
    id: str
    title: str
    progress: int | None
    items: list[CourseItem]


class CourseDetail(Course):
    enrolled: bool
    progress: int | None
    nextItemId: str | None
    topics: list[CourseTopic]


_BASE = [
    ("eng-a1", "Англійська для початківців", "Базова граматика та лексика для рівня A1.", "Англійська", 24, 5120),
    ("eng-tenses", "Граматика: часи англійської", "Від Present Simple до Future Perfect на практиці.", "Англійська", 18, 4310),
    ("eng-present-perfect", "Present Perfect поглиблено", "Коли й чому вживати Present Perfect замість Past Simple.", "Англійська", 9, 2740),
    ("eng-business", "Ділова англійська", "Листування, перемовини та презентації англійською.", "Англійська", 15, 3180),
    ("eng-speaking-b1", "Розмовна практика B1", "Живі діалоги та вимова для впевненого спілкування.", "Англійська", 20, 3890),
    ("eng-phrasal", "Фразові дієслова", "Найуживаніші phrasal verbs у контексті.", "Англійська", 12, 2110),
    ("eng-ielts", "Підготовка до IELTS", "Стратегії для всіх чотирьох секцій іспиту.", "Іспити", 30, 6020),
    ("eng-pronunciation", "Англійська вимова", "Звуки, наголос та інтонація крок за кроком.", "Англійська", 10, 1450),
]

_CATALOG_META: dict[str, dict] = {}
for _id, _title, _desc, _cat, _lc, _ec in _BASE:
    _CATALOG_META[_id] = {"title": _title, "description": _desc, "category": _cat,
                          "lessonCount": _lc, "enrolledCount": _ec}

_OWNER: dict[str, str] = {
    "eng-tenses": "teacher@demo.io",
    "eng-business": "teacher@demo.io",
    "eng-ielts": "teacher@demo.io",
}
_VISIBILITY: dict[str, str] = {cid: "public" for cid in _CATALOG_META}
_VISIBILITY["eng-ielts"] = "private"

_PUBLISHED: dict[str, bool] = {cid: True for cid in _CATALOG_META}
_PUBLISHED["eng-ielts"] = False

_COURSE_TAGS: dict[str, list[str]] = {
    "eng-a1": ["beginner", "grammar"],
    "eng-tenses": ["grammar", "intermediate"],
    "eng-present-perfect": ["grammar", "tenses"],
    "eng-business": ["business", "writing"],
    "eng-speaking-b1": ["speaking", "intermediate"],
    "eng-phrasal": ["vocabulary"],
    "eng-ielts": ["exam", "ielts", "advanced"],
    "eng-pronunciation": ["speaking", "pronunciation"],
}
_ALL_TAGS: set[str] = {t for tags in _COURSE_TAGS.values() for t in tags}

_RATING: dict[str, tuple[float, int]] = {
    "eng-a1": (4.6, 312), "eng-tenses": (4.3, 540), "eng-present-perfect": (4.1, 98),
    "eng-business": (4.7, 210), "eng-speaking-b1": (4.4, 376), "eng-phrasal": (3.9, 64),
    "eng-ielts": (4.8, 143), "eng-pronunciation": (4.0, 51),
}

_MEMBERS: dict[str, set[str]] = {"eng-ielts": {"student@demo.io"}}
_INVITE: dict[str, str | None] = {}

_ENROLLED: dict[str, tuple[int, str]] = {
    "eng-tenses": (62, "Present Perfect"),
    "eng-speaking-b1": (35, "Замовлення в кафе"),
    "eng-business": (18, "Ділове листування"),
    "eng-a1": (100, "Завершено"),
}
_RECOMMENDED_IDS = ["eng-present-perfect", "eng-phrasal"]

_COMPLETED: dict[str, set[str]] = {}


def _ckey(email: str, cid: str) -> str:
    return f"{email}:{cid}"


def _done_set(email: str, cid: str) -> set[str]:
    return _COMPLETED.setdefault(_ckey(email, cid), set())


def _flat_items(cid: str) -> list[tuple[str, str, str]]:
    return [it for _, _, items in _detail_plan(cid) for it in items]


def _progress(email: str, cid: str) -> int:
    items = _flat_items(cid)
    if not items:
        return 0
    done = _done_set(email, cid)
    return round(sum(1 for iid, _, _ in items if iid in done) / len(items) * 100)


def _next_item_and_topic(email: str, cid: str) -> tuple[str | None, str]:
    done = _done_set(email, cid)
    for tid, tname, items in _detail_plan(cid):
        for iid, _, _ in items:
            if iid not in done:
                return iid, tname
    return None, "Завершено"

_TOPIC_NAMES: dict[str, list[str]] = {
    "eng-a1": ["Алфавіт і вимова", "Дієслово to be", "Прості речення"],
    "eng-tenses": ["Present Simple", "Present Continuous", "Present Perfect"],
    "eng-present-perfect": ["Утворення", "Just / already / yet", "Perfect чи Past"],
    "eng-business": ["Ділове листування", "Телефонні перемовини", "Презентації"],
    "eng-speaking-b1": ["Знайомство", "Замовлення в кафе", "Подорожі"],
    "eng-phrasal": ["Дієслова руху", "Дієслова спілкування", "Побутові дієслова"],
    "eng-ielts": ["Listening", "Reading", "Writing"],
    "eng-pronunciation": ["Голосні звуки", "Приголосні звуки", "Наголос та інтонація"],
}


def _owner_name(cid: str) -> str:
    email = _OWNER.get(cid)
    if email and email in USERS:
        return USERS[email].fullName
    return "Adaptive LMS"


def _to_course(cid: str) -> Course:
    m = _CATALOG_META[cid]
    rating, rcount = _RATING.get(cid, (0.0, 0))
    return Course(
        id=cid, title=m["title"], description=m["description"], category=m["category"],
        visibility=_VISIBILITY.get(cid, "public"), tags=_COURSE_TAGS.get(cid, []),
        rating=rating, ratingCount=rcount, lessonCount=m["lessonCount"],
        enrolledCount=m["enrolledCount"], ownerName=_owner_name(cid),
    )


def _can_view(cid: str, user: UserRow | None) -> bool:
    if _VISIBILITY.get(cid, "public") == "public":
        return True
    if user is None:
        return False
    if _OWNER.get(cid) == user.email:
        return True
    return user.email in _MEMBERS.get(cid, set())

@app.get("/courses/popular", response_model=list[Course])
def popular_courses() -> list[Course]:
    public = [cid for cid in _CATALOG_META if _VISIBILITY.get(cid) == "public"]
    public.sort(key=lambda c: _CATALOG_META[c]["enrolledCount"], reverse=True)
    return [_to_course(cid) for cid in public[:6]]


@app.get("/courses/enrolled", response_model=list[EnrolledCourse])
def enrolled_courses(user: UserRow = Depends(current_user)) -> list[EnrolledCourse]:
    out: list[EnrolledCourse] = []
    for cid in _ENROLLED:
        _, topic = _next_item_and_topic(user.email, cid)
        out.append(EnrolledCourse(**_to_course(cid).model_dump(),
                                  progress=_progress(user.email, cid), nextTopic=topic))
    return out


@app.get("/courses/recommended", response_model=list[Course])
def recommended_courses(user: UserRow = Depends(current_user)) -> list[Course]:
    return [_to_course(cid) for cid in _RECOMMENDED_IDS
            if _VISIBILITY.get(cid) == "public" and cid not in _ENROLLED]


def _detail_plan(cid: str) -> list[tuple[str, str, list[tuple[str, str, str]]]]:
    content = _CONTENT.get(cid)
    if content:
        return [
            (t["id"], t["title"],
             [(it["id"], "quiz" if it["type"] == "quiz" else "lesson", it["title"]) for it in t["items"]])
            for t in content
        ]
    names = _TOPIC_NAMES.get(cid, ["Модуль 1", "Модуль 2", "Модуль 3"])
    return [
        (f"{cid}-t{ti}", n,
         [(f"{cid}-t{ti}-i0", "lesson", f"{n}: теорія"), (f"{cid}-t{ti}-i1", "quiz", f"{n}: тест")])
        for ti, n in enumerate(names)
    ]


def _build_detail(cid: str, user: UserRow | None) -> CourseDetail:
    enrolled = user is not None and cid in _ENROLLED
    done = _done_set(user.email, cid) if enrolled else set()
    plan = _detail_plan(cid)
    next_item: str | None = None
    if enrolled:
        for _, _, items in plan:
            for iid, _, _ in items:
                if iid not in done:
                    next_item = next_item or iid
    topics: list[CourseTopic] = []
    for tid, tname, items in plan:
        built: list[CourseItem] = []
        ndone = 0
        for iid, kind, title in items:
            if not enrolled:
                st = "not_started"
            elif iid in done:
                st, ndone = "completed", ndone + 1
            elif iid == next_item:
                st = "in_progress"
            else:
                st = "not_started"
            built.append(CourseItem(id=iid, kind=kind, title=title, status=st))
        tprog = round(ndone / len(items) * 100) if enrolled and items else (0 if enrolled else None)
        topics.append(CourseTopic(id=tid, title=tname, progress=tprog, items=built))
    overall = _progress(user.email, cid) if enrolled else None
    return CourseDetail(**_to_course(cid).model_dump(), enrolled=enrolled,
                        progress=overall, nextItemId=next_item, topics=topics)


@app.get("/courses/{course_id}", response_model=CourseDetail)
def course_detail(course_id: str, user: UserRow | None = Depends(optional_user)) -> CourseDetail:
    if course_id not in _CATALOG_META:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    if not _can_view(course_id, user):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This course is private")
    return _build_detail(course_id, user)


@app.post("/courses/{course_id}/enroll", status_code=status.HTTP_204_NO_CONTENT)
def enroll(course_id: str, user: UserRow = Depends(current_user)) -> None:
    if course_id not in _CATALOG_META:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    if not _can_view(course_id, user):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This course is private")
    if course_id not in _ENROLLED:
        names = _TOPIC_NAMES.get(course_id, ["Модуль 1"])
        _ENROLLED[course_id] = (0, names[0])


@app.post("/courses/join/{token}", response_model=Course)
def join_by_invite(token: str, user: UserRow = Depends(current_user)) -> Course:
    for cid, tok in _INVITE.items():
        if tok == token:
            _MEMBERS.setdefault(cid, set()).add(user.email)
            if cid not in _ENROLLED:
                names = _TOPIC_NAMES.get(cid, ["Модуль 1"])
                _ENROLLED[cid] = (0, names[0])
            return _to_course(cid)
    raise HTTPException(status.HTTP_404_NOT_FOUND, "Invite link is invalid or disabled")


# USER PROFILE, STATS, HISTORY
class UpdateProfileBody(BaseModel):
    fullName: str


class ChangePasswordBody(BaseModel):
    currentPassword: str
    newPassword: str


class UserStats(BaseModel):
    coursesEnrolled: int
    lessonsCompleted: int
    quizzesPassed: int
    averageMastery: int
    activeDays: int


class HistoryItem(BaseModel):
    id: str
    kind: str
    title: str
    courseTitle: str
    score: int | None
    completedAt: str


_HISTORY: list[HistoryItem] = [
    HistoryItem(id="h1", kind="quiz", title="Present Simple", courseTitle="Граматика: часи англійської", score=90, completedAt="2026-09-28"),
    HistoryItem(id="h2", kind="lesson", title="Побудова питань", courseTitle="Граматика: часи англійської", score=None, completedAt="2026-09-27"),
    HistoryItem(id="h3", kind="quiz", title="Замовлення в кафе", courseTitle="Розмовна практика B1", score=75, completedAt="2026-09-24"),
    HistoryItem(id="h4", kind="quiz", title="Дієслово to be", courseTitle="Граматика: часи англійської", score=100, completedAt="2026-09-21"),
    HistoryItem(id="h5", kind="lesson", title="Формальне вітання", courseTitle="Ділова англійська", score=None, completedAt="2026-09-19"),
]


@app.patch("/auth/me", response_model=PublicUser)
def update_profile(body: UpdateProfileBody, user: UserRow = Depends(current_user)) -> PublicUser:
    user.fullName = body.fullName.strip() or user.fullName
    return _public(user)


@app.post("/auth/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(body: ChangePasswordBody, user: UserRow = Depends(current_user)) -> None:
    if _hash(body.currentPassword, user.salt) != user.password_hash:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
    if len(body.newPassword) < 8:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Password too short")
    user.salt = uuid.uuid4().hex
    user.password_hash = _hash(body.newPassword, user.salt)


@app.get("/me/stats", response_model=UserStats)
def my_stats(user: UserRow = Depends(current_user)) -> UserStats:
    progresses = [_progress(user.email, cid) for cid in _ENROLLED]
    avg = round(sum(progresses) / len(progresses)) if progresses else 0
    return UserStats(coursesEnrolled=len(_ENROLLED),
                     lessonsCompleted=sum(1 for h in _HISTORY if h.kind == "lesson") + 22,
                     quizzesPassed=sum(1 for h in _HISTORY if h.kind == "quiz"),
                     averageMastery=avg, activeDays=12)


@app.get("/me/history", response_model=list[HistoryItem])
def my_history(user: UserRow = Depends(current_user)) -> list[HistoryItem]:
    return _HISTORY


# TAGS
@app.get("/tags", response_model=list[str])
def list_tags(q: str = "") -> list[str]:
    ql = q.strip().lower()
    tags = sorted(_ALL_TAGS)
    return [t for t in tags if ql in t.lower()] if ql else tags


class CreateTagBody(BaseModel):
    name: str


@app.post("/tags", response_model=str, status_code=status.HTTP_201_CREATED)
def create_tag(body: CreateTagBody, user: UserRow = Depends(current_user)) -> str:
    name = body.name.strip().lower()
    if not name:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Tag name is empty")
    _ALL_TAGS.add(name)
    return name

# COURSE MANAGEMENT
class ManagedCourse(Course):
    isPublished: bool
    studentCount: int
    avgMastery: int
    memberCount: int


class InviteState(BaseModel):
    enabled: bool
    url: str | None


class ManagedCourseDetail(ManagedCourse):
    invite: InviteState


class CourseStudent(BaseModel):
    id: str
    fullName: str
    email: str
    mastery: int # overall mastery in THIS course, 0..100
    lastActive: str
    status: str # "active" | "at_risk" | "completed"


class StudentCourseStats(BaseModel):
    studentId: str
    fullName: str
    courseId: str
    overallMastery: int
    lessonsCompleted: int
    quizzesPassed: int
    topics: list["SkillBreakdown"]


class SkillBreakdown(BaseModel):
    topic: str
    avgMastery: int
    studentsStruggling: int


class CourseAnalytics(BaseModel):
    courseId: str
    title: str
    studentCount: int
    avgMastery: int
    completionRate: int
    masteryDistribution: list[int]
    topics: list[SkillBreakdown]


def _owned_or_403(course_id: str, user: UserRow) -> None:
    if course_id not in _CATALOG_META:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    if _OWNER.get(course_id) != user.email:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your course")


def _stats_for(course_id: str) -> tuple[int, int]:
    seed = sum(ord(ch) for ch in course_id)
    return 40 + seed % 120, 45 + seed % 40


def _member_count(course_id: str) -> int:
    if _VISIBILITY.get(course_id) == "private":
        return len(_MEMBERS.get(course_id, set()))
    return _CATALOG_META[course_id]["enrolledCount"]


def _to_managed(course_id: str) -> ManagedCourse:
    sc, am = _stats_for(course_id)
    return ManagedCourse(**_to_course(course_id).model_dump(),
                         isPublished=_PUBLISHED.get(course_id, False),
                         studentCount=sc, avgMastery=am,
                         memberCount=_member_count(course_id))


def _invite_state(course_id: str) -> InviteState:
    tok = _INVITE.get(course_id)
    url = f"{APP_ORIGIN}/join/{tok}" if tok else None
    return InviteState(enabled=tok is not None, url=url)

_STUDENT_NAMES = ["Олег Коваль", "Марія Шевченко", "Іван Бондар", "Софія Ткаченко",
                  "Назар Кравець", "Юлія Савченко", "Дмитро Лисенко", "Ірина Гнатюк"]


def _course_students(course_id: str) -> list[CourseStudent]:
    seed = sum(ord(ch) for ch in course_id)
    n = 6 + seed % 3
    out: list[CourseStudent] = []
    for i in range(n):
        m = 20 + (seed + i * 17) % 80
        st = "completed" if m >= 90 else "at_risk" if m < 40 else "active"
        out.append(CourseStudent(
            id=f"stu-{course_id}-{i}",
            fullName=_STUDENT_NAMES[i % len(_STUDENT_NAMES)],
            email=f"student{i+1}@demo.io",
            mastery=m, lastActive=f"2026-09-{15 + i:02d}", status=st,
        ))
    return out


@app.get("/my/courses", response_model=list[ManagedCourse])
def my_courses(user: UserRow = Depends(current_user)) -> list[ManagedCourse]:
    owned = [cid for cid, email in _OWNER.items() if email == user.email]
    return [_to_managed(cid) for cid in owned]


class CreateCourseBody(BaseModel):
    title: str
    description: str = Field(max_length=200)
    category: str = "Англійська"
    visibility: str = "public"
    tags: list[str] = []


@app.post("/my/courses", response_model=ManagedCourse, status_code=status.HTTP_201_CREATED)
def create_course(body: CreateCourseBody, user: UserRow = Depends(current_user)) -> ManagedCourse:
    cid = "c-" + uuid.uuid4().hex[:8]
    _CATALOG_META[cid] = {"title": body.title, "description": body.description,
                          "category": body.category, "lessonCount": 0, "enrolledCount": 0}
    _OWNER[cid] = user.email
    _VISIBILITY[cid] = "private" if body.visibility == "private" else "public"
    _PUBLISHED[cid] = False
    _COURSE_TAGS[cid] = [t.strip().lower() for t in body.tags if t.strip()]
    _ALL_TAGS.update(_COURSE_TAGS[cid])
    _RATING[cid] = (0.0, 0)
    return _to_managed(cid)


@app.get("/my/courses/{course_id}", response_model=ManagedCourseDetail)
def managed_detail(course_id: str, user: UserRow = Depends(current_user)) -> ManagedCourseDetail:
    _owned_or_403(course_id, user)
    return ManagedCourseDetail(**_to_managed(course_id).model_dump(),
                               invite=_invite_state(course_id))


class UpdateCourseBody(BaseModel):
    title: str | None = None
    description: str | None = Field(default=None, max_length=200)
    category: str | None = None
    visibility: str | None = None
    tags: list[str] | None = None
    isPublished: bool | None = None


@app.patch("/my/courses/{course_id}", response_model=ManagedCourseDetail)
def update_course(course_id: str, body: UpdateCourseBody,
                  user: UserRow = Depends(current_user)) -> ManagedCourseDetail:
    _owned_or_403(course_id, user)
    m = _CATALOG_META[course_id]
    if body.title is not None:
        m["title"] = body.title
    if body.description is not None:
        m["description"] = body.description
    if body.category is not None:
        m["category"] = body.category
    if body.visibility in ("public", "private"):
        _VISIBILITY[course_id] = body.visibility
        if body.visibility == "public":
            _INVITE[course_id] = None
    if body.tags is not None:
        _COURSE_TAGS[course_id] = [t.strip().lower() for t in body.tags if t.strip()]
        _ALL_TAGS.update(_COURSE_TAGS[course_id])
    if body.isPublished is not None:
        _PUBLISHED[course_id] = body.isPublished
    return ManagedCourseDetail(**_to_managed(course_id).model_dump(),
                               invite=_invite_state(course_id))


@app.delete("/my/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(course_id: str, user: UserRow = Depends(current_user)) -> None:
    _owned_or_403(course_id, user)
    _OWNER.pop(course_id, None)
    _PUBLISHED.pop(course_id, None)
    _VISIBILITY.pop(course_id, None)
    _COURSE_TAGS.pop(course_id, None)
    _INVITE.pop(course_id, None)
    _MEMBERS.pop(course_id, None)
    _CATALOG_META.pop(course_id, None)

@app.post("/my/courses/{course_id}/invite", response_model=InviteState)
def enable_invite(course_id: str, user: UserRow = Depends(current_user)) -> InviteState:
    _owned_or_403(course_id, user)
    _INVITE[course_id] = uuid.uuid4().hex
    return _invite_state(course_id)


@app.delete("/my/courses/{course_id}/invite", response_model=InviteState)
def disable_invite(course_id: str, user: UserRow = Depends(current_user)) -> InviteState:
    _owned_or_403(course_id, user)
    _INVITE[course_id] = None
    return _invite_state(course_id)


@app.get("/my/courses/{course_id}/students", response_model=list[CourseStudent])
def course_students(course_id: str, search: str = "", filter: str = "all",
                    user: UserRow = Depends(current_user)) -> list[CourseStudent]:
    _owned_or_403(course_id, user)
    students = _course_students(course_id)
    if search.strip():
        s = search.strip().lower()
        students = [st for st in students if s in st.fullName.lower() or s in st.email.lower()]
    if filter in ("active", "at_risk", "completed"):
        students = [st for st in students if st.status == filter]
    return students


@app.get("/my/courses/{course_id}/students/{student_id}", response_model=StudentCourseStats)
def student_course_stats(course_id: str, student_id: str,
                         user: UserRow = Depends(current_user)) -> StudentCourseStats:
    _owned_or_403(course_id, user)
    student = next((s for s in _course_students(course_id) if s.id == student_id), None)
    if student is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Student not in this course")
    names = _TOPIC_NAMES.get(course_id, ["Модуль 1", "Модуль 2", "Модуль 3"])
    seed = sum(ord(ch) for ch in student_id)
    topics = [SkillBreakdown(topic=n,
                             avgMastery=max(10, min(98, student.mastery + ((seed + i * 11) % 30 - 15))),
                             studentsStruggling=0)
              for i, n in enumerate(names)]
    return StudentCourseStats(studentId=student.id, fullName=student.fullName, courseId=course_id,
                              overallMastery=student.mastery,
                              lessonsCompleted=round(student.mastery / 100 * len(names) * 2),
                              quizzesPassed=round(student.mastery / 100 * len(names)),
                              topics=topics)


@app.delete("/my/courses/{course_id}/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_student(course_id: str, student_id: str, user: UserRow = Depends(current_user)) -> None:
    _owned_or_403(course_id, user)
    return None


@app.get("/my/courses/{course_id}/analytics", response_model=CourseAnalytics)
def course_analytics(course_id: str, user: UserRow = Depends(current_user)) -> CourseAnalytics:
    _owned_or_403(course_id, user)
    sc, am = _stats_for(course_id)
    names = _TOPIC_NAMES.get(course_id, ["Модуль 1", "Модуль 2", "Модуль 3"])
    seed = sum(ord(ch) for ch in course_id)
    weights = [(seed + i * 7) % 10 + 1 for i in range(5)]
    tot = sum(weights)
    dist = [round(sc * w / tot) for w in weights]
    dist[-1] += sc - sum(dist)
    topics = [SkillBreakdown(topic=n,
                             avgMastery=max(20, min(95, am + ((seed + i * 13) % 30 - 15))),
                             studentsStruggling=(seed + i * 5) % max(1, sc // 4))
              for i, n in enumerate(names)]
    return CourseAnalytics(courseId=course_id, title=_CATALOG_META[course_id]["title"],
                           studentCount=sc, avgMastery=am, completionRate=40 + seed % 45,
                           masteryDistribution=dist, topics=topics)

# COURSE CONTENT
class QuizOption(BaseModel):
    id: str
    text: str = ""
    isCorrect: bool = False


class Question(BaseModel):
    id: str
    type: str = "single" # "single" | "multiple" | "open"
    stem: str = ""
    options: list[QuizOption] = []
    answer: str | None = None # expected answer for "open" (optional)


class ContentItem(BaseModel):
    id: str
    type: str # "lesson" | "quiz" | "file" | "video"
    title: str = ""
    content: str | None = None # lesson text
    url: str | None = None # video/link
    filename: str | None = None # uploaded file name (dev: metadata only)
    questions: list[Question] = [] # quiz questions


class ContentTopic(BaseModel):
    id: str
    title: str = ""
    items: list[ContentItem] = []


class CourseContent(BaseModel):
    topics: list[ContentTopic] = []

_CONTENT: dict[str, list[dict]] = {}


def _seed_content() -> None:
    for cid, names in _TOPIC_NAMES.items():
        topics = []
        for ti, n in enumerate(names):
            topics.append({
                "id": f"{cid}-t{ti}",
                "title": n,
                "items": [
                    {"id": f"{cid}-t{ti}-i0", "type": "lesson", "title": f"{n}: теорія",
                     "content": f"Короткий конспект теми «{n}».", "url": None, "filename": None, "questions": []},
                    {"id": f"{cid}-t{ti}-i1", "type": "quiz", "title": f"{n}: тест",
                     "content": None, "url": None, "filename": None,
                     "questions": [{
                         "id": f"{cid}-t{ti}-q0", "type": "single",
                         "stem": f"Приклад питання з теми «{n}»?",
                         "options": [
                             {"id": "o0", "text": "Правильний варіант", "isCorrect": True},
                             {"id": "o1", "text": "Неправильний варіант", "isCorrect": False},
                         ], "answer": None},
                     ]},
                ],
            })
        _CONTENT[cid] = topics


_seed_content()


@app.get("/my/courses/{course_id}/content", response_model=CourseContent)
def get_content(course_id: str, user: UserRow = Depends(current_user)) -> CourseContent:
    _owned_or_403(course_id, user)
    return CourseContent(topics=_CONTENT.get(course_id, []))


@app.put("/my/courses/{course_id}/content", response_model=CourseContent)
def put_content(course_id: str, body: CourseContent,
                user: UserRow = Depends(current_user)) -> CourseContent:
    _owned_or_403(course_id, user)
    topics = [t.model_dump() for t in body.topics]
    _CONTENT[course_id] = topics
    _CATALOG_META[course_id]["lessonCount"] = sum(
        1 for t in topics for it in t["items"] if it["type"] == "lesson"
    )
    return CourseContent(topics=topics)


# STUDENT LEARNING RUNNER (take lessons / quizzes)
class StudentOption(BaseModel):
    id: str
    text: str


class StudentQuestion(BaseModel):
    id: str
    type: str
    stem: str
    options: list[StudentOption]


class ItemNav(BaseModel):
    topicTitle: str
    index: int
    total: int
    prevItemId: str | None
    nextItemId: str | None


class StudentItem(BaseModel):
    id: str
    type: str
    title: str
    content: str | None
    url: str | None
    filename: str | None
    questions: list[StudentQuestion]
    completed: bool
    nav: ItemNav


class SubmitBody(BaseModel):
    answers: dict[str, list[str]]


class QuestionResult(BaseModel):
    questionId: str
    correct: bool
    correctOptionIds: list[str]


class SubmitResult(BaseModel):
    score: int
    results: list[QuestionResult]
    progress: int
    nextItemId: str | None


def _find_item(cid: str, item_id: str) -> tuple[dict, dict] | None:
    for t in _CONTENT.get(cid, []):
        for it in t["items"]:
            if it["id"] == item_id:
                return t, it
    return None


def _ensure_learner(cid: str, user: UserRow) -> None:
    if cid not in _CATALOG_META:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    if not _can_view(cid, user):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This course is private")


@app.get("/courses/{course_id}/items/{item_id}", response_model=StudentItem)
def get_learn_item(course_id: str, item_id: str, user: UserRow = Depends(current_user)) -> StudentItem:
    _ensure_learner(course_id, user)
    found = _find_item(course_id, item_id)
    if found is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item not found")
    topic, item = found

    flat = _flat_items(course_id)
    ids = [iid for iid, _, _ in flat]
    pos = ids.index(item_id)
    nav = ItemNav(
        topicTitle=topic["title"],
        index=pos + 1,
        total=len(ids),
        prevItemId=ids[pos - 1] if pos > 0 else None,
        nextItemId=ids[pos + 1] if pos < len(ids) - 1 else None,
    )

    questions = [
        StudentQuestion(
            id=q["id"], type=q["type"], stem=q["stem"],
            options=[StudentOption(id=o["id"], text=o["text"]) for o in q.get("options", [])],
        )
        for q in item.get("questions", [])
    ]
    return StudentItem(
        id=item["id"], type=item["type"], title=item["title"],
        content=item.get("content"), url=item.get("url"), filename=item.get("filename"),
        questions=questions, completed=item_id in _done_set(user.email, course_id), nav=nav,
    )


@app.post("/courses/{course_id}/items/{item_id}/complete", response_model=SubmitResult)
def complete_item(course_id: str, item_id: str, user: UserRow = Depends(current_user)) -> SubmitResult:
    _ensure_learner(course_id, user)
    if _find_item(course_id, item_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item not found")
    _done_set(user.email, course_id).add(item_id)
    nxt, _ = _next_item_and_topic(user.email, course_id)
    return SubmitResult(score=100, results=[], progress=_progress(user.email, course_id), nextItemId=nxt)


@app.post("/courses/{course_id}/items/{item_id}/submit", response_model=SubmitResult)
def submit_quiz(course_id: str, item_id: str, body: SubmitBody,
                user: UserRow = Depends(current_user)) -> SubmitResult:
    _ensure_learner(course_id, user)
    found = _find_item(course_id, item_id)
    if found is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item not found")
    _, item = found
    if item["type"] != "quiz":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Not a quiz")

    topic, item = found[0], found[1]
    skill_id = topic["id"]

    results: list[QuestionResult] = []
    correct_count = 0
    questions = item.get("questions", [])
    for q in questions:
        given = set(body.answers.get(q["id"], []))
        correct_ids = [o["id"] for o in q.get("options", []) if o.get("isCorrect")]
        if q["type"] == "open":
            ok = len(given) > 0 and any(a.strip() for a in given)
            correct_ids = []
        else:
            ok = given == set(correct_ids)
        if ok:
            correct_count += 1
        knowledge.record(user.email, course_id, skill_id, item["id"], 1 if ok else 0)
        results.append(QuestionResult(questionId=q["id"], correct=ok, correctOptionIds=correct_ids))

    score = round(correct_count / len(questions) * 100) if questions else 100
    _done_set(user.email, course_id).add(item_id)   # taking the quiz completes the item
    nxt, _ = _next_item_and_topic(user.email, course_id)
    return SubmitResult(score=score, results=results,
                        progress=_progress(user.email, course_id), nextItemId=nxt)


def _seed_progress() -> None:
    plans = {cid: _flat_items(cid) for cid in ("eng-tenses", "eng-speaking-b1", "eng-business", "eng-a1")}
    take = {"eng-tenses": 4, "eng-speaking-b1": 2, "eng-business": 1, "eng-a1": None}
    for cid, n in take.items():
        ids = [iid for iid, _, _ in plans[cid]]
        chosen = ids if n is None else ids[:n]
        _COMPLETED[_ckey("student@demo.io", cid)] = set(chosen)


_seed_progress()


# COURSE SEARCH (name / tags / category / type)
@app.get("/catalog/search", response_model=list[Course])
def search_courses(
    q: str = "", tags: str = "", category: str = "", visibility: str = "",
    mine: bool = False, user: UserRow | None = Depends(optional_user),
) -> list[Course]:
    ql = q.strip().lower()
    want_tags = {t.strip().lower() for t in tags.split(",") if t.strip()}
    results: list[Course] = []
    for cid in _CATALOG_META:
        vis = _VISIBILITY.get(cid, "public")
        owned = user is not None and _OWNER.get(cid) == user.email
        if vis != "public" and not owned:
            continue
        if mine and not owned:
            continue
        c = _to_course(cid)
        if ql and ql not in c.title.lower() and ql not in c.description.lower():
            continue
        if category and c.category != category:
            continue
        if visibility in ("public", "private") and vis != visibility:
            continue
        if want_tags and not (want_tags & {t.lower() for t in c.tags}):
            continue
        results.append(c)
    results.sort(key=lambda c: c.enrolledCount, reverse=True)
    return results


# GROUPS
class GroupMember(BaseModel):
    id: str
    fullName: str
    email: str
    mastery: int


class GroupSummary(BaseModel):
    id: str
    name: str
    description: str
    ownerName: str
    memberCount: int
    courseCount: int
    role: str # "owner" | "member" (relative to the caller)


class GroupCourse(Course):
    hidden: bool = False


class AssignedCourse(Course):
    scope: str # "group" | "individual"


class GroupMemberView(BaseModel):
    id: str
    fullName: str
    email: str


class GroupView(BaseModel):
    id: str
    name: str
    description: str
    ownerName: str
    role: str
    members: list[GroupMemberView]


class GroupDetail(GroupSummary):
    members: list[GroupMember]
    groupCourses: list[GroupCourse]


_GROUPS: dict[str, dict] = {}
_GA: dict[str, dict] = {}


def _mk_member(uid_: str, name: str, email: str) -> dict:
    return {"id": uid_, "fullName": name, "email": email}


def _seed_groups() -> None:
    gid = "grp-demo"
    _GROUPS[gid] = {
        "id": gid, "name": "Група А-11",
        "description": "Демонстраційна навчальна група.",
        "owner": "teacher@demo.io",
        "members": [
            _mk_member(USERS["student@demo.io"].id, USERS["student@demo.io"].fullName, "student@demo.io"),
            _mk_member("m-2", "Олег Коваль", "oleg@demo.io"),
            _mk_member("m-3", "Марія Шевченко", "maria@demo.io"),
            _mk_member("m-4", "Іван Бондар", "ivan@demo.io"),
        ],
    }
    _GA[gid] = {"all": {"eng-tenses": {"hidden": False}},
                "byUser": {"m-2": {"eng-business": {"hidden": False}}}}


_seed_groups()


def _group_or_403(gid: str, user: UserRow) -> dict:
    g = _GROUPS.get(gid)
    if g is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Group not found")
    if g["owner"] != user.email:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your group")
    return g


def _member_mastery(member_id: str) -> int:
    seed = sum(ord(c) for c in member_id)
    return 40 + seed % 55


def _assign_progress(member_id: str, cid: str) -> int:
    seed = sum(ord(c) for c in (member_id + cid))
    return seed % 101


def _role(g: dict, user: UserRow) -> str:
    return "owner" if g["owner"] == user.email else "member"


def _group_summary(g: dict, user: UserRow) -> GroupSummary:
    owner = USERS.get(g["owner"])
    return GroupSummary(
        id=g["id"], name=g["name"], description=g["description"],
        ownerName=owner.fullName if owner else "—",
        memberCount=len(g["members"]),
        courseCount=len(_GA.get(g["id"], {}).get("all", {})),
        role=_role(g, user),
    )


def _assignable_ok(cid: str, user: UserRow) -> bool:
    return cid in _CATALOG_META and (_VISIBILITY.get(cid) == "public" or _OWNER.get(cid) == user.email)

@app.get("/my/groups", response_model=list[GroupSummary])
def my_groups(user: UserRow = Depends(current_user)) -> list[GroupSummary]:
    return [_group_summary(g, user) for g in _GROUPS.values() if g["owner"] == user.email]


class CreateGroupBody(BaseModel):
    name: str
    description: str = ""


@app.post("/my/groups", response_model=GroupSummary, status_code=status.HTTP_201_CREATED)
def create_group(body: CreateGroupBody, user: UserRow = Depends(current_user)) -> GroupSummary:
    gid = "grp-" + uuid.uuid4().hex[:8]
    _GROUPS[gid] = {"id": gid, "name": body.name, "description": body.description,
                    "owner": user.email, "members": []}
    _GA[gid] = {"all": {}, "byUser": {}}
    return _group_summary(_GROUPS[gid], user)


def _group_detail(g: dict, user: UserRow) -> GroupDetail:
    ga = _GA.get(g["id"], {"all": {}, "byUser": {}})
    members = [
        GroupMember(id=m["id"], fullName=m["fullName"], email=m["email"], mastery=_member_mastery(m["id"]))
        for m in g["members"]
    ]
    group_courses = [
        GroupCourse(**_to_course(cid).model_dump(), hidden=meta.get("hidden", False))
        for cid, meta in ga["all"].items() if cid in _CATALOG_META
    ]
    return GroupDetail(**_group_summary(g, user).model_dump(), members=members, groupCourses=group_courses)


@app.get("/my/groups/{gid}", response_model=GroupDetail)
def group_detail(gid: str, user: UserRow = Depends(current_user)) -> GroupDetail:
    g = _group_or_403(gid, user)
    return _group_detail(g, user)


class UpdateGroupBody(BaseModel):
    name: str | None = None
    description: str | None = None


@app.patch("/my/groups/{gid}", response_model=GroupDetail)
def update_group(gid: str, body: UpdateGroupBody, user: UserRow = Depends(current_user)) -> GroupDetail:
    g = _group_or_403(gid, user)
    if body.name is not None:
        g["name"] = body.name
    if body.description is not None:
        g["description"] = body.description
    return _group_detail(g, user)


@app.delete("/my/groups/{gid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(gid: str, user: UserRow = Depends(current_user)) -> None:
    _group_or_403(gid, user)
    _GROUPS.pop(gid, None)
    _GA.pop(gid, None)


class AddMemberBody(BaseModel):
    email: str


@app.post("/my/groups/{gid}/members", response_model=GroupDetail)
def add_member(gid: str, body: AddMemberBody, user: UserRow = Depends(current_user)) -> GroupDetail:
    g = _group_or_403(gid, user)
    u = USERS.get(body.email.strip().lower())
    if u is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Користувача з такою поштою не знайдено")
    if any(m["email"] == u.email for m in g["members"]):
        raise HTTPException(status.HTTP_409_CONFLICT, "Користувач вже в групі")
    g["members"].append(_mk_member(u.id, u.fullName, u.email))
    return _group_detail(g, user)


@app.delete("/my/groups/{gid}/members/{member_id}", response_model=GroupDetail)
def remove_member(gid: str, member_id: str, user: UserRow = Depends(current_user)) -> GroupDetail:
    g = _group_or_403(gid, user)
    g["members"] = [m for m in g["members"] if m["id"] != member_id]
    _GA[gid]["byUser"].pop(member_id, None)
    return _group_detail(g, user)


class AssignBody(BaseModel):
    courseId: str
    memberId: str | None = None # None = whole group


@app.post("/my/groups/{gid}/assign", response_model=GroupDetail)
def assign_course(gid: str, body: AssignBody, user: UserRow = Depends(current_user)) -> GroupDetail:
    g = _group_or_403(gid, user)
    if not _assignable_ok(body.courseId, user):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Можна призначати власні або публічні курси")
    ga = _GA[gid]
    if body.memberId is None:
        ga["all"].setdefault(body.courseId, {"hidden": False})
    else:
        ga["byUser"].setdefault(body.memberId, {}).setdefault(body.courseId, {"hidden": False})
    return _group_detail(g, user)


@app.delete("/my/groups/{gid}/assign", response_model=GroupDetail)
def unassign_course(gid: str, body: AssignBody, user: UserRow = Depends(current_user)) -> GroupDetail:
    g = _group_or_403(gid, user)
    ga = _GA[gid]
    if body.memberId is None:
        ga["all"].pop(body.courseId, None)
    else:
        ga["byUser"].get(body.memberId, {}).pop(body.courseId, None)
    return _group_detail(g, user)


class VisibilityBody(BaseModel):
    courseId: str
    memberId: str | None = None
    hidden: bool


@app.post("/my/groups/{gid}/assign/visibility", response_model=GroupDetail)
def set_assign_visibility(gid: str, body: VisibilityBody, user: UserRow = Depends(current_user)) -> GroupDetail:
    g = _group_or_403(gid, user)
    ga = _GA[gid]
    bucket = ga["all"] if body.memberId is None else ga["byUser"].get(body.memberId, {})
    if body.courseId in bucket:
        bucket[body.courseId]["hidden"] = body.hidden
    return _group_detail(g, user)


class MemberStats(BaseModel):
    id: str
    fullName: str
    email: str
    mastery: int
    groupCourses: list[Course]
    individualCourses: list[Course]


@app.get("/my/groups/{gid}/members/{member_id}", response_model=MemberStats)
def member_stats(gid: str, member_id: str, user: UserRow = Depends(current_user)) -> MemberStats:
    g = _group_or_403(gid, user)
    m = next((x for x in g["members"] if x["id"] == member_id), None)
    if m is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Учасника не знайдено")
    ga = _GA[gid]
    return MemberStats(
        id=m["id"], fullName=m["fullName"], email=m["email"], mastery=_member_mastery(m["id"]),
        groupCourses=[_to_course(c) for c in ga["all"] if c in _CATALOG_META],
        individualCourses=[_to_course(c) for c in ga["byUser"].get(member_id, {}) if c in _CATALOG_META],
    )


class CourseProgress(BaseModel):
    courseId: str
    title: str
    scope: str # "group" | "individual"
    progress: int


class MemberProgress(BaseModel):
    id: str
    fullName: str
    email: str
    courses: list[CourseProgress]
    average: int


@app.get("/my/groups/{gid}/progress", response_model=list[MemberProgress])
def group_progress(gid: str, user: UserRow = Depends(current_user)) -> list[MemberProgress]:
    g = _group_or_403(gid, user)
    ga = _GA[gid]
    out: list[MemberProgress] = []
    for m in g["members"]:
        rows: list[CourseProgress] = []
        for cid in ga["all"]:
            if cid in _CATALOG_META:
                rows.append(CourseProgress(courseId=cid, title=_CATALOG_META[cid]["title"],
                                           scope="group", progress=_assign_progress(m["id"], cid)))
        for cid in ga["byUser"].get(m["id"], {}):
            if cid in _CATALOG_META:
                rows.append(CourseProgress(courseId=cid, title=_CATALOG_META[cid]["title"],
                                           scope="individual", progress=_assign_progress(m["id"], cid)))
        avg = round(sum(r.progress for r in rows) / len(rows)) if rows else 0
        out.append(MemberProgress(id=m["id"], fullName=m["fullName"], email=m["email"],
                                  courses=rows, average=avg))
    return out


@app.get("/groups/{gid}", response_model=GroupView)
def group_view(gid: str, user: UserRow = Depends(current_user)) -> GroupView:
    g = _GROUPS.get(gid)
    if g is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Group not found")
    is_member = any(m["email"] == user.email for m in g["members"])
    if g["owner"] != user.email and not is_member:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Немає доступу до цієї групи")
    owner = USERS.get(g["owner"])
    return GroupView(
        id=g["id"], name=g["name"], description=g["description"],
        ownerName=owner.fullName if owner else "—", role=_role(g, user),
        members=[GroupMemberView(id=m["id"], fullName=m["fullName"], email=m["email"]) for m in g["members"]],
    )


@app.get("/me/groups", response_model=list[GroupSummary])
def groups_im_in(user: UserRow = Depends(current_user)) -> list[GroupSummary]:
    return [_group_summary(g, user) for g in _GROUPS.values()
            if any(m["email"] == user.email for m in g["members"])]


@app.get("/groups/{gid}/courses", response_model=list[AssignedCourse])
def my_group_courses(gid: str, user: UserRow = Depends(current_user)) -> list[AssignedCourse]:
    g = _GROUPS.get(gid)
    if g is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Group not found")
    me = next((m for m in g["members"] if m["email"] == user.email), None)
    if me is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Ви не в цій групі")
    ga = _GA.get(gid, {"all": {}, "byUser": {}})
    out: list[AssignedCourse] = []
    for cid, meta in ga["all"].items():
        if cid in _CATALOG_META and not meta.get("hidden"):   # hidden courses stay invisible to students
            out.append(AssignedCourse(**_to_course(cid).model_dump(), scope="group"))
    for cid, meta in ga["byUser"].get(me["id"], {}).items():
        if cid in _CATALOG_META and not meta.get("hidden"):
            out.append(AssignedCourse(**_to_course(cid).model_dump(), scope="individual"))
    return out


# KNOWLEDGE-TRACING INTEGRATION
from ktlab.kt import make_strategy, Interaction as KTInteraction
from ktlab.data.datasets import make_synthetic, student_level_split
from ktlab.experiment.evaluate import evaluate


def _all_topic_skills() -> list[str]:
    return [t["id"] for topics in _CONTENT.values() for t in topics]


class KnowledgeService:

    def __init__(self):
        self.strategies = {"bkt": make_strategy("bkt"), "irt": make_strategy("irt")}
        self.state: dict[tuple[str, str], dict] = {}
        self.course_algo: dict[str, str] = {}
        self._fit_seed()

    def _fit_seed(self) -> None:
        import numpy as np
        rng = np.random.default_rng(13)
        skills = _all_topic_skills() or ["s0"]
        data: list[KTInteraction] = []
        for sk in skills:
            L0, T, S, G = 0.25, 0.15, 0.1, 0.2
            for st in range(50):
                known = rng.random() < L0
                for _ in range(int(rng.integers(4, 12))):
                    p = (1 - S) if known else G
                    y = int(rng.random() < p)
                    data.append(KTInteraction(f"seed{st}", sk, sk, y))
                    if not known and rng.random() < T:
                        known = True
        for strat in self.strategies.values():
            strat.fit(data)

    def algo_for(self, course_id: str) -> str:
        return self.course_algo.get(course_id, "bkt")

    def set_algo(self, course_id: str, algo: str) -> None:
        if algo in self.strategies:
            self.course_algo[course_id] = algo

    def _st(self, student_key: str, algo: str) -> dict:
        key = (student_key, algo)
        if key not in self.state:
            self.state[key] = self.strategies[algo].new_state()
        return self.state[key]

    def record(self, student_key: str, course_id: str, skill_id: str, item_id: str, correct: int) -> None:
        for algo, strat in self.strategies.items():
            strat.update(self._st(student_key, algo), skill_id, item_id, correct)

    def mastery_by(self, student_key: str, algo: str, skill_id: str) -> float:
        strat = self.strategies[algo]
        return float(strat.predict(self._st(student_key, algo), skill_id, skill_id))

    def mastery(self, student_key: str, course_id: str, skill_id: str) -> float:
        return self.mastery_by(student_key, self.algo_for(course_id), skill_id)

    def course_mastery(self, student_key: str, course_id: str) -> list[tuple[str, str, float]]:
        out = []
        for tid, tname, _items in _detail_plan(course_id):
            out.append((tid, tname, self.mastery(student_key, course_id, tid)))
        return out

    def has_state(self, student_key: str) -> bool:
        return any(k[0] == student_key for k in self.state)

    def seed_member(self, student_key: str, course_id: str, accuracy: float, seed: int) -> None:
        import numpy as np
        rng = np.random.default_rng(seed)
        for tid, _tname, items in _detail_plan(course_id):
            for iid, kind, _t in items:
                if kind != "quiz":
                    continue
                for _ in range(2):
                    self.record(student_key, course_id, tid, iid, int(rng.random() < accuracy))


knowledge = KnowledgeService()


def _seed_member_knowledge() -> None:
    demo = _GROUPS.get("grp-demo")
    if not demo:
        return
    accuracies = {"m-2": 0.45, "m-3": 0.8, "m-4": 0.6}
    for i, m in enumerate(demo["members"]):
        if m["email"] in USERS:
            continue
        acc = accuracies.get(m["id"], 0.6)
        for cid in ("eng-tenses", "eng-business"):
            knowledge.seed_member(m["id"], cid, acc, seed=100 + i)


_seed_member_knowledge()


class AlgoBody(BaseModel):
    algorithm: str


@app.get("/courses/{course_id}/algorithm", response_model=str)
def get_course_algorithm(course_id: str) -> str:
    return knowledge.algo_for(course_id)


@app.put("/my/courses/{course_id}/algorithm", response_model=str)
def set_course_algorithm(course_id: str, body: AlgoBody, user: UserRow = Depends(current_user)) -> str:
    _owned_or_403(course_id, user)
    if body.algorithm not in ("bkt", "irt"):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Unknown algorithm")
    knowledge.set_algo(course_id, body.algorithm)
    return knowledge.algo_for(course_id)


class TopicMastery(BaseModel):
    topicId: str
    title: str
    mastery: int


class CourseMastery(BaseModel):
    courseId: str
    algorithm: str
    overall: int
    weakestTopicId: str | None
    topics: list[TopicMastery]


@app.get("/courses/{course_id}/mastery", response_model=CourseMastery)
def course_mastery(course_id: str, user: UserRow = Depends(current_user)) -> CourseMastery:
    _ensure_learner(course_id, user)
    rows = knowledge.course_mastery(user.email, course_id)
    topics = [TopicMastery(topicId=t, title=n, mastery=round(m * 100)) for t, n, m in rows]
    overall = round(sum(t.mastery for t in topics) / len(topics)) if topics else 0
    weakest = min(topics, key=lambda t: t.mastery).topicId if topics else None
    return CourseMastery(courseId=course_id, algorithm=knowledge.algo_for(course_id),
                         overall=overall, weakestTopicId=weakest, topics=topics)


class NextItem(BaseModel):
    itemId: str | None
    topicId: str | None
    reason: str


@app.get("/courses/{course_id}/next", response_model=NextItem)
def adaptive_next(course_id: str, user: UserRow = Depends(current_user)) -> NextItem:
    _ensure_learner(course_id, user)
    done = _done_set(user.email, course_id)
    plan = _detail_plan(course_id)
    mastery = {t: m for t, _n, m in knowledge.course_mastery(user.email, course_id)}
    candidates = []
    for tid, _tname, items in plan:
        unfinished = [iid for iid, _k, _t in items if iid not in done]
        if unfinished:
            candidates.append((mastery.get(tid, 0.0), tid, unfinished[0]))
    if not candidates:
        return NextItem(itemId=None, topicId=None, reason="Курс завершено")
    candidates.sort(key=lambda c: c[0])
    _m, tid, iid = candidates[0]
    return NextItem(itemId=iid, topicId=tid,
                    reason="Обрано тему з найнижчим засвоєнням")


# RESEARCH: BKT vs IRT comparison
class ComparisonRow(BaseModel):
    strategy: str
    nPredictions: int
    accuracy: float
    rocAuc: float
    precision: float
    recall: float
    f1: float


class ComparisonResult(BaseModel):
    source: str
    nStudents: int
    interactions: int
    rows: list[ComparisonRow]


_COMPARISON_CACHE: ComparisonResult | None = None


@app.get("/research/comparison", response_model=ComparisonResult)
def research_comparison() -> ComparisonResult:
    global _COMPARISON_CACHE
    if _COMPARISON_CACHE is not None:
        return _COMPARISON_CACHE
    data = make_synthetic(n_students=300, seed=7)
    train, test = student_level_split(data, test_frac=0.3, seed=7)
    rows: list[ComparisonRow] = []
    for name in ("bkt", "irt"):
        m, _yt, _yp = evaluate(make_strategy(name), train, test)
        rows.append(ComparisonRow(strategy=m.strategy, nPredictions=m.n_predictions,
                                  accuracy=m.accuracy, rocAuc=m.roc_auc,
                                  precision=m.precision, recall=m.recall, f1=m.f1))
    _COMPARISON_CACHE = ComparisonResult(
        source="synthetic (BKT-generated) — replace with ASSISTments for the thesis",
        nStudents=len({i.student_id for i in data}), interactions=len(data), rows=rows)
    return _COMPARISON_CACHE


# KNOWLEDGE ANALYSIS (student self-view + group-owner view)
class SkillMastery(BaseModel):
    skillId: str
    title: str
    mastery: int
    bkt: int # same skill scored by BKT
    irt: int # same skill scored by IRT


class CourseKnowledge(BaseModel):
    courseId: str
    title: str
    algorithm: str
    overall: int
    skills: list[SkillMastery]


class KnowledgeAnalysis(BaseModel):
    overall: int
    strengths: list[SkillMastery] # top skills
    weaknesses: list[SkillMastery] # bottom skills
    courses: list[CourseKnowledge]


def _skill_rows(student_key: str, course_id: str) -> list[SkillMastery]:
    algo = knowledge.algo_for(course_id)
    rows: list[SkillMastery] = []
    for tid, tname, _items in _detail_plan(course_id):
        rows.append(SkillMastery(
            skillId=tid, title=tname,
            mastery=round(knowledge.mastery_by(student_key, algo, tid) * 100),
            bkt=round(knowledge.mastery_by(student_key, "bkt", tid) * 100),
            irt=round(knowledge.mastery_by(student_key, "irt", tid) * 100),
        ))
    return rows


def _analysis_for(student_key: str, course_ids: list[str]) -> KnowledgeAnalysis:
    courses: list[CourseKnowledge] = []
    all_skills: list[SkillMastery] = []
    for cid in course_ids:
        if cid not in _CATALOG_META:
            continue
        rows = _skill_rows(student_key, cid)
        overall = round(sum(r.mastery for r in rows) / len(rows)) if rows else 0
        courses.append(CourseKnowledge(courseId=cid, title=_CATALOG_META[cid]["title"],
                                       algorithm=knowledge.algo_for(cid), overall=overall, skills=rows))
        all_skills.extend(rows)
    overall = round(sum(s.mastery for s in all_skills) / len(all_skills)) if all_skills else 0
    ranked = sorted(all_skills, key=lambda s: s.mastery, reverse=True)
    return KnowledgeAnalysis(
        overall=overall,
        strengths=ranked[:3],
        weaknesses=sorted(all_skills, key=lambda s: s.mastery)[:3],
        courses=courses,
    )


@app.get("/me/knowledge", response_model=KnowledgeAnalysis)
def my_knowledge(user: UserRow = Depends(current_user)) -> KnowledgeAnalysis:
    return _analysis_for(user.email, list(_ENROLLED.keys()))


@app.get("/my/groups/{gid}/members/{member_id}/knowledge", response_model=KnowledgeAnalysis)
def member_knowledge(gid: str, member_id: str, user: UserRow = Depends(current_user)) -> KnowledgeAnalysis:
    g = _group_or_403(gid, user)
    m = next((x for x in g["members"] if x["id"] == member_id), None)
    if m is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Учасника не знайдено")
    ga = _GA.get(gid, {"all": {}, "byUser": {}})
    course_ids = list(ga["all"].keys()) + list(ga["byUser"].get(member_id, {}).keys())
    student_key = m["email"] if m["email"] in USERS else m["id"]
    return _analysis_for(student_key, course_ids or ["eng-tenses"])
