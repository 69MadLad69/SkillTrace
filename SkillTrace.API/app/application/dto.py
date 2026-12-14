from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field


class PublicUser(BaseModel):
    id: str
    email: str
    fullName: str
    roles: list[str]


class TokenUser(BaseModel):
    accessToken: str
    user: PublicUser


class AccessToken(BaseModel):
    accessToken: str


class RegisterBody(BaseModel):
    fullName: str = Field(min_length=2)
    email: EmailStr
    password: str = Field(min_length=8)


class LoginBody(BaseModel):
    email: EmailStr
    password: str


class CourseOut(BaseModel):
    id: str
    title: str
    description: str
    category: str
    visibility: str
    tags: list[str]
    rating: float
    ratingCount: int
    lessonCount: int
    enrolledCount: int
    ownerName: str
    createdAt: str = ""


class CreateCourseBody(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(max_length=200)
    category: str = "Англійська"
    visibility: str = "public"
    tags: list[str] = []


class ItemOut(BaseModel):
    id: str
    kind: str
    title: str
    status: str


class TopicOut(BaseModel):
    id: str
    title: str
    progress: int | None
    items: list[ItemOut]


class CourseDetailOut(CourseOut):
    enrolled: bool
    progress: int | None
    nextItemId: str | None
    aiExplanations: bool = False
    isOwner: bool = False
    topics: list[TopicOut]


class EnrolledCourseOut(CourseOut):
    progress: int
    nextTopic: str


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


class StudentItemOut(BaseModel):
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
    feedback: str | None = None


class SubmitResultOut(BaseModel):
    score: int
    results: list[QuestionResult]
    progress: int
    nextItemId: str | None
    aiExplanationsEnabled: bool = False


class TopicMasteryOut(BaseModel):
    topicId: str
    title: str
    mastery: int


class CourseMasteryOut(BaseModel):
    courseId: str
    algorithm: str
    overall: int
    weakestTopicId: str | None
    topics: list[TopicMasteryOut]


class NextItemOut(BaseModel):
    itemId: str | None
    topicId: str | None
    reason: str


class UserStatsOut(BaseModel):
    coursesEnrolled: int
    lessonsCompleted: int
    quizzesPassed: int
    averageMastery: int
    activeDays: int


class HistoryItemOut(BaseModel):
    id: str
    kind: str
    title: str
    courseTitle: str
    score: int | None
    completedAt: str


class UpdateProfileBody(BaseModel):
    fullName: str | None = None
    email: EmailStr | None = None


class ChangePasswordBody(BaseModel):
    currentPassword: str
    newPassword: str


class ManagedCourseOut(CourseOut):
    isPublished: bool
    aiExplanations: bool
    studentCount: int
    avgMastery: int
    memberCount: int


class InviteState(BaseModel):
    enabled: bool
    url: str | None


class ManagedCourseDetailOut(ManagedCourseOut):
    invite: InviteState


class UpdateCourseBody(BaseModel):
    title: str | None = None
    description: str | None = Field(default=None, max_length=200)
    category: str | None = None
    visibility: str | None = None
    tags: list[str] | None = None
    isPublished: bool | None = None
    aiExplanations: bool | None = None


class EditorOption(BaseModel):
    id: str
    text: str = ""
    isCorrect: bool = False


class EditorQuestion(BaseModel):
    id: str
    type: str = "single"
    stem: str = ""
    options: list[EditorOption] = []
    answer: str | None = None


class EditorItem(BaseModel):
    id: str
    type: str
    title: str = ""
    content: str | None = None
    url: str | None = None
    filename: str | None = None
    questions: list[EditorQuestion] = []


class EditorTopic(BaseModel):
    id: str
    title: str = ""
    items: list[EditorItem] = []


class CourseContent(BaseModel):
    topics: list[EditorTopic] = []


class SkillBreakdown(BaseModel):
    topic: str
    avgMastery: int
    studentsStruggling: int


class CourseAnalyticsOut(BaseModel):
    courseId: str
    title: str
    studentCount: int
    avgMastery: int
    completionRate: int
    masteryDistribution: list[int]
    topics: list[SkillBreakdown]


class CourseStudentOut(BaseModel):
    id: str
    fullName: str
    email: str
    mastery: int
    lastActive: str
    status: str


class StudentCourseStatsOut(BaseModel):
    studentId: str
    fullName: str
    courseId: str
    overallMastery: int
    lessonsCompleted: int
    quizzesPassed: int
    topics: list[SkillBreakdown]


class CreateTagBody(BaseModel):
    name: str


class GroupMemberOut(BaseModel):
    id: str
    fullName: str
    email: str
    mastery: int
    bkt: int
    irt: int


class GroupMemberViewOut(BaseModel):
    id: str
    fullName: str
    email: str


class GroupSummaryOut(BaseModel):
    id: str
    name: str
    description: str
    ownerName: str
    memberCount: int
    courseCount: int
    role: str


class GroupCourseOut(CourseOut):
    hidden: bool = False


class AssignedCourseOut(CourseOut):
    scope: str


class GroupViewOut(BaseModel):
    id: str
    name: str
    description: str
    ownerName: str
    role: str
    members: list[GroupMemberViewOut]


class GroupDetailOut(GroupSummaryOut):
    members: list[GroupMemberOut]
    groupCourses: list[GroupCourseOut]


class MemberStatsOut(BaseModel):
    id: str
    fullName: str
    email: str
    mastery: int
    bkt: int
    irt: int
    groupCourses: list[CourseOut]
    individualCourses: list[CourseOut]


class CourseProgressOut(BaseModel):
    courseId: str
    title: str
    scope: str
    progress: int


class MemberProgressOut(BaseModel):
    id: str
    fullName: str
    email: str
    courses: list[CourseProgressOut]
    average: int
    masteryBkt: int
    masteryIrt: int


class CreateGroupBody(BaseModel):
    name: str = Field(min_length=2)
    description: str = ""


class UpdateGroupBody(BaseModel):
    name: str | None = None
    description: str | None = None


class AddMemberBody(BaseModel):
    email: str


class AssignBody(BaseModel):
    courseId: str
    memberId: str | None = None


class VisibilityBody(BaseModel):
    courseId: str
    memberId: str | None = None
    hidden: bool


class SkillMasteryOut(BaseModel):
    skillId: str
    title: str
    mastery: int
    bkt: int
    irt: int


class CourseKnowledgeOut(BaseModel):
    courseId: str
    title: str
    algorithm: str
    overall: int
    overallBkt: int
    overallIrt: int
    createdAt: str = ""
    skills: list[SkillMasteryOut]


class KnowledgeAnalysisOut(BaseModel):
    overall: int
    strengths: list[SkillMasteryOut]
    weaknesses: list[SkillMasteryOut]
    courses: list[CourseKnowledgeOut]


class ComparisonRowOut(BaseModel):
    strategy: str
    nPredictions: int
    accuracy: float
    rocAuc: float
    precision: float
    recall: float
    f1: float


class ComparisonResultOut(BaseModel):
    source: str
    nStudents: int
    interactions: int
    rows: list[ComparisonRowOut]
    status: str = "ready"


class AIStatusOut(BaseModel):
    provider: str
    model: str
    maxInputTokens: int
    maxOutputTokens: int


class FlashcardOut(BaseModel):
    id: str
    front: str
    back: str


class DeckSummaryOut(BaseModel):
    id: str
    title: str
    sourceName: str | None
    provider: str | None
    cardCount: int
    createdAt: str


class DeckOut(DeckSummaryOut):
    cards: list[FlashcardOut]


class AIOptionOut(BaseModel):
    text: str
    isCorrect: bool


class AIQuestionOut(BaseModel):
    stem: str
    type: str
    options: list[AIOptionOut]
    explanation: str | None = None


class AILessonOut(BaseModel):
    title: str
    content: str


class AITopicOut(BaseModel):
    title: str
    lesson: AILessonOut
    quiz: list[AIQuestionOut]


class AICourseOut(BaseModel):
    title: str
    description: str
    category: str
    topics: list[AITopicOut]


class ExplainBody(BaseModel):
    chosen: list[str] = []


class ExplainOut(BaseModel):
    explanation: str
    provider: str


class RatingBody(BaseModel):
    stars: int = Field(ge=1, le=5)
    comment: str = ""


class MyRatingOut(BaseModel):
    stars: int
    comment: str
    progressAtReview: int
    updatedAt: str


class ReviewOut(BaseModel):
    id: str
    authorName: str
    stars: int
    comment: str
    progressAtReview: int
    createdAt: str


class RatingSummaryOut(BaseModel):
    average: float
    count: int
    myRating: MyRatingOut | None
    reviews: list[ReviewOut]
