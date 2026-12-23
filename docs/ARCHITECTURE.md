# TDPMS architecture (Pillar 1)
Django monolith, PostgreSQL, shared schema with row-level tenant scoping in the application layer.
Templates/Bootstrap and `/api/v1/` will share one service and permission layer.
Pillars 2 and 3 will be separate apps that reference stable UUIDs.

## Structure
`config/` settings and URLs; `apps/<domain>/`; `tests/`; `docs/`.
Campus and Department live in `institutions` because they share one tenant lifecycle.

## ERD (built)
```mermaid
erDiagram
  Institution ||--o{ Campus : has
  Institution ||--o{ Department : has
  Campus ||--o{ Department : has
  Institution |o--o{ User : employs
  Campus |o--o{ User : hosts
  Department |o--o{ User : groups
```
## Planned database design
```mermaid
erDiagram
  User ||--o| TeacherProfile : has
  TeacherProfile ||--o{ Qualification : holds
  TeacherProfile ||--o{ TeacherAssignment : has
  Subject ||--o{ TeacherAssignment : in
  GradeLevel ||--o{ TeacherAssignment : for
  CompetencyCategory ||--o{ Competency : groups
  Competency ||--o{ CompetencyIndicator : has
  Competency ||--o{ CompetencyRubric : has
  CompetencyLevel ||--o{ CompetencyRubric : defines
  TeacherProfile ||--o{ SelfAssessment : completes
  SelfAssessment ||--o{ SelfAssessmentResponse : contains
  TeacherProfile ||--o{ TrainingNeed : has
  Competency ||--o{ TrainingNeed : about
  TrainingCategory ||--o{ Course : groups
  Course ||--o{ CourseModule : has
  CourseModule ||--o{ Lesson : has
  Lesson ||--o{ LearningResource : has
  Course ||--o{ CourseEnrollment : has
  CourseEnrollment ||--o{ LessonProgress : tracks
  Course ||--o{ Quiz : has
  Quiz ||--o{ Question : uses
  Quiz ||--o{ QuizAttempt : has
  Course ||--o{ Assignment : has
  Assignment ||--o{ Submission : receives
  Submission ||--o| AssessmentResult : yields
  Workshop ||--o{ WorkshopRegistration : has
  WorkshopRegistration ||--o{ Attendance : records
  TeacherProfile ||--o{ Certificate : earns
  TeacherProfile ||--|| Portfolio : owns
  Portfolio ||--o{ PortfolioEvidence : contains
  User ||--o{ Notification : receives
  User ||--o{ AuditLog : causes
```
## Roles (enforced now; `apps/accounts/permissions.py`)
| Resource | Super Admin | Inst. Admin | Principal | HOD | Trainer | Teacher |
|---|---|---|---|---|---|---|
| Institutions | CRUD | view own | view own | view own | view own | view own |
| Campuses, departments | CRUD | CRUD | view | view | view | view |
| Users | CRUD | CRUD | view | own dept | self | self |

Planned: Principal assigns training, HOD recommends it, Trainer manages assigned courses, Teacher self-assesses and learns.
Roles are fixed choices with a code matrix, not yet a database Role table.

## Sequence and status
- [ ] Phase 1: foundation, tenancy, RBAC (done); web UI, audit log (pending)
- [ ] Phase 2: teachers, competencies, self-assessment
- [ ] Phase 3: training needs, courses, learning progress
- [ ] Phase 4: curriculum, workshops, assignments, assessments
- [ ] Phase 5: certificates, portfolio, analytics, reports
- [ ] Phase 6: AI hooks, QA, security review, deployment
