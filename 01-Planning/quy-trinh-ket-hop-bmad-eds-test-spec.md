# Quy Trình Kết Hợp BMAD + EDS + Test Spec

**Ngày tạo:** 24/06/2026
**Mục đích:** Chuẩn hóa quy trình làm việc khi kết hợp BMAD Method với Engineering Documentation Standard (EDS) và Test-Driven Development Specification (TDD/Test Spec).
**Phạm vi áp dụng:** Project phần mềm có nhiều module, nhiều role, có yêu cầu bảo mật/PII, đặc biệt phù hợp với VentourKids.

---

## 1. Tổng quan

Quy trình này kết hợp 3 lớp kiểm soát:

```text
BMAD Method
→ Điều phối quy trình làm việc bằng AI agent

EDS - Engineering Documentation Standard
→ Chuẩn hóa đặc tả kỹ thuật và implementation spec cho từng module

Test Spec / TDD Spec
→ Chuẩn hóa kiểm thử trước khi code, bắt buộc có Red Gate
```

Ba phần này không thay thế nhau mà bổ sung cho nhau:

| Thành phần | Vai trò chính                                            | Trả lời câu hỏi                                                |
| ------------ | ---------------------------------------------------------- | ------------------------------------------------------------------ |
| BMAD         | Quản lý workflow, agent, planning, story, implementation | Làm theo thứ tự nào? Ai làm bước nào?                      |
| EDS          | Chuẩn đặc tả kỹ thuật/implementation của module     | Module này sẽ được thiết kế và triển khai như thế nào? |
| Test Spec    | Chuẩn kiểm thử/TDD cho feature/story                    | Làm sao chứng minh code đúng trước và sau khi implement?    |

---

## 2. Nguyên tắc cốt lõi

Không để AI code trực tiếp từ yêu cầu mơ hồ.

Quy trình đúng:

```text
PRD rõ
→ Architecture rõ
→ EDS rõ
→ Story rõ
→ Test Spec rõ
→ Red Gate FAIL
→ Dev Story
→ Test GREEN
→ Code Review
→ Merge
```

Nguyên tắc bắt buộc:

```text
1. Không code nếu chưa rõ business rule.
2. Không code nếu chưa có architecture decision cho phần quan trọng.
3. Không code nếu module chưa có EDS hoặc EDS chưa đủ.
4. Không code nếu story chưa có acceptance criteria.
5. Không implement production code trước test nếu story yêu cầu TDD.
6. Không mark test pass nếu chưa chạy thật.
7. Không để AI tự bịa contract, interface, endpoint, role hoặc error code.
8. Không dùng dữ liệu PII thật trong test.
9. Scope thay đổi thì chạy correct-course, không code tiếp theo spec cũ.
10. Mọi feature nhạy cảm phải có traceability.
```

---

## 3. Vai trò của BMAD trong quy trình

BMAD là phần điều phối chính.

Các pha chính:

```text
Analysis
→ Planning
→ Solutioning
→ Implementation
```

Các agent thường dùng:

| Agent            | Dùng cho                                       |
| ---------------- | ----------------------------------------------- |
| Analyst          | Brainstorm, research, product brief             |
| PM               | PRD, epic, story, acceptance criteria           |
| UX Designer      | User flow, screen flow, UI/UX spec              |
| Architect        | Architecture, EDS, implementation readiness     |
| Developer        | Sprint planning, dev story, quick dev           |
| QA/Test          | Test generation, test review                    |
| Reviewer         | Code review, quality gate                       |
| Technical Writer | Tài liệu hóa, diagram, chuẩn hóa nội dung |

Các workflow/lệnh thường dùng:

```text
bmad-help
bmad-prd
bmad-ux
bmad-create-architecture
bmad-generate-project-context
bmad-create-epics-and-stories
bmad-check-implementation-readiness
bmad-sprint-planning
bmad-create-story
bmad-dev-story
bmad-code-review
bmad-correct-course
bmad-retrospective
```

---

## 4. Vai trò của EDS

EDS là chuẩn tài liệu kỹ thuật cho từng module.

Mục tiêu của EDS:

```text
- Ghi rõ module làm gì.
- Trace yêu cầu về code.
- Ghi ADR và quyết định kiến trúc.
- Ghi NFR/SLA.
- Ghi mô hình tĩnh và động.
- Ghi domain events.
- Ghi service/repository/API contract.
- Ghi error codes.
- Ghi implementation steps.
- Ghi rollback/incident runbook.
- Ghi authorization matrix.
- Ghi AI prompt constraints.
```

Nói cách khác:

```text
EDS là "bản thiết kế kỹ thuật bắt buộc" trước khi BMAD Dev Agent code.
```

Một EDS tốt phải trả lời được:

```text
1. Module này thuộc bounded context nào?
2. Module xử lý loại dữ liệu nào?
3. Có PII/Sensitive-PII không?
4. Yêu cầu nghiệp vụ nào map vào code nào?
5. ADR nào quyết định kiến trúc module?
6. API contract là gì?
7. Error code chuẩn là gì?
8. Role nào được gọi endpoint nào?
9. Test case nào cần có?
10. Nếu deploy lỗi thì rollback thế nào?
11. Constraint nào cần inject vào AI prompt?
```

---

## 5. Vai trò của Test Spec / TDD Spec

Test Spec là chuẩn để viết test trước hoặc song song với implementation.

Mục tiêu:

```text
- Biến business rule và acceptance criteria thành test case.
- Chống AI sinh test "xanh từ đầu".
- Bắt buộc có Red Gate.
- Ghi rõ oracle source cho expected result.
- Ghi rõ test data classification.
- Kiểm tra anti-pattern khi test được AI hỗ trợ.
```

Quy trình TDD:

```text
RED
→ Viết test trước
→ Chạy test với stub/empty implementation
→ Test phải FAIL

GREEN
→ Implement production code
→ Chạy test
→ Test phải PASS

REFACTOR
→ Refactor code
→ Test vẫn PASS
```

Red Gate là điểm cực kỳ quan trọng:

```text
Nếu test PASS ngay khi implementation chỉ là stub throw Not implemented,
thì test đó có vấn đề và phải viết lại.
```

---

## 6. Cấu trúc thư mục đề xuất

```text
project-root/
├── _bmad/
├── _bmad-output/
│   ├── project-context.md
│   ├── planning-artifacts/
│   │   ├── prd.md
│   │   ├── architecture.md
│   │   ├── DESIGN.md
│   │   ├── EXPERIENCE.md
│   │   └── epics/
│   └── implementation-artifacts/
│       ├── sprint-status.yaml
│       └── stories/
│
├── docs/
│   ├── standards/
│   │   ├── EDS.md
│   │   └── TDD_SPEC_TEMPLATE.md
│   │
│   ├── requirements/
│   │   ├── SRS.md
│   │   ├── business-rules.md
│   │   ├── use-cases.md
│   │   └── user-stories.md
│   │
│   ├── design/
│   │   ├── architecture.md
│   │   ├── erd.md
│   │   └── adr/
│   │       ├── ADR-001-authentication.md
│   │       ├── ADR-002-tracking.md
│   │       └── ADR-003-media-storage.md
│   │
│   ├── implementation/
│   │   ├── authentication/
│   │   │   └── AUTHENTICATION_EDS.md
│   │   ├── booking/
│   │   │   └── BOOKING_EDS.md
│   │   ├── roster/
│   │   │   └── ROSTER_EDS.md
│   │   ├── attendance/
│   │   │   └── ATTENDANCE_EDS.md
│   │   ├── tracking/
│   │   │   └── TRACKING_EDS.md
│   │   ├── media/
│   │   │   └── MEDIA_EDS.md
│   │   └── emergency/
│   │       └── EMERGENCY_EDS.md
│   │
│   └── testing/
│       ├── authentication/
│       │   └── AUTH_LOGIN_TDD_SPEC.md
│       ├── attendance/
│       │   └── ATTENDANCE_CHECKIN_TDD_SPEC.md
│       ├── tracking/
│       │   └── TRACKING_LOCATION_UPDATE_TDD_SPEC.md
│       └── media/
│           └── MEDIA_UPLOAD_TDD_SPEC.md
│
├── backend/
├── frontend/
├── mobile/
└── README.md
```

---

## 7. Quy trình tổng thể

```text
0. Setup project và BMAD
1. Chuẩn hóa tài liệu đầu vào
2. Tạo Project Context
3. Validate hoặc Update PRD
4. Thiết kế UX nếu có UI
5. Tạo Architecture
6. Tạo hoặc cập nhật EDS cho từng module
7. Tạo Epics và Stories
8. Tạo Test Spec cho story/feature
9. Check Implementation Readiness
10. Sprint Planning
11. Create Story
12. Red Gate
13. Dev Story
14. Test Green
15. Code Review
16. Merge
17. Retrospective
```

---

## 8. Phase 0 — Setup project và BMAD

### Mục tiêu

Cài BMAD trong root project và chuẩn bị cấu trúc tài liệu.

### Việc cần làm

```bash
npx bmad-method install
```

Sau đó chạy:

```text
bmad-help
```

Prompt gợi ý:

```text
bmad-help

Tôi đang có project gồm backend, web, mobile và tài liệu SRS/SDD/ERD.
Hãy kiểm tra trạng thái hiện tại và đề xuất cách đưa project vào quy trình BMAD + EDS + Test Spec.
```

### Checklist

```text
[ ] BMAD đã được cài trong root project
[ ] Có thư mục _bmad/
[ ] Có thư mục docs/
[ ] Tài liệu SRS/SDD/ERD đã được đưa vào docs/
[ ] Git working tree sạch hoặc đã commit trước khi chạy workflow lớn
```

---

## 9. Phase 1 — Chuẩn hóa tài liệu đầu vào

### Mục tiêu

Đưa các tài liệu hiện có vào dạng BMAD/AI agent dễ đọc.

Nên có:

```text
docs/requirements/SRS.md
docs/requirements/business-rules.md
docs/requirements/use-cases.md
docs/design/architecture.md
docs/design/erd.md
docs/standards/EDS.md
docs/standards/TDD_SPEC_TEMPLATE.md
```

### Checklist

```text
[ ] Business rule có ID rõ ràng
[ ] Use case có ID rõ ràng
[ ] User story có ID rõ ràng
[ ] Scope MVP rõ
[ ] Actor rõ
[ ] Dữ liệu nhạy cảm được đánh dấu
[ ] Quyền truy cập role-based được ghi rõ
```

---

## 10. Phase 2 — Tạo Project Context

### Mục tiêu

Tạo file context để BMAD Dev Agent không tự suy đoán code style.

Workflow:

```text
bmad-generate-project-context
```

Prompt gợi ý:

```text
bmad-generate-project-context

Hãy scan project hiện tại và tạo project-context.md.
Tập trung vào:
- backend Spring Boot
- frontend React/Vite
- mobile Flutter
- folder structure theo feature
- convention DTO/API response
- security rule
- error handling
- testing convention
- quy tắc không log PII
```

### Output

```text
_bmad-output/project-context.md
```

### Checklist

```text
[ ] Tech stack rõ
[ ] Folder structure rõ
[ ] Naming convention rõ
[ ] API response convention rõ
[ ] Error handling convention rõ
[ ] Security convention rõ
[ ] Testing convention rõ
[ ] Không dùng secret hardcode
[ ] Không expose entity trực tiếp qua API
```

---

## 11. Phase 3 — PRD Validation / Update

### Mục tiêu

Dùng BMAD PM Agent để kiểm tra yêu cầu sản phẩm.

Workflow:

```text
bmad-prd
```

Mode nên dùng:

```text
Validate
```

Nếu scope thay đổi thì dùng:

```text
Update
```

Prompt gợi ý:

```text
bmad-prd

Mode: Validate

Hãy validate tài liệu yêu cầu trong docs/requirements.
Tập trung kiểm tra:
- MVP scope
- actor
- use case
- business rule
- role permission
- dữ liệu nhạy cảm
- điều kiện offline/emergency
- tracking GPS/LBS
- media upload
```

### Output

```text
_bmad-output/planning-artifacts/prd.md
_bmad-output/planning-artifacts/validation-report.md
```

### Gate

Không đi tiếp nếu:

```text
- Actor còn mâu thuẫn
- Business rule chưa rõ
- MVP scope chưa chốt
- Dữ liệu PII chưa có rule xử lý
- Use case thiếu acceptance criteria
```

---

## 12. Phase 4 — UX Design

### Khi nào cần

Dùng nếu project có web/mobile/admin dashboard.

Workflow:

```text
bmad-ux
```

Prompt gợi ý:

```text
bmad-ux

Dựa trên PRD, hãy tạo UX flow cho các màn hình:
- Admin/Sales quản lý booking
- School Representative xác nhận booking
- Tour Guide điểm danh
- Parent xem tracking/media
- Tour Manager theo dõi vận hành
```

### Output

```text
_bmad-output/planning-artifacts/DESIGN.md
_bmad-output/planning-artifacts/EXPERIENCE.md
```

### Checklist

```text
[ ] Có screen list
[ ] Có user flow
[ ] Có permission-based UI
[ ] Có empty state
[ ] Có error state
[ ] Có loading state
[ ] Có mobile/web distinction
```

---

## 13. Phase 5 — Architecture

### Mục tiêu

Tạo architecture tổng thể trước khi tạo EDS chi tiết từng module.

Workflow:

```text
bmad-create-architecture
```

Prompt gợi ý:

```text
bmad-create-architecture

Dựa trên PRD, UX và tài liệu hiện có, hãy tạo architecture cho project.

Tech stack:
- Backend: Spring Boot
- Web: React/Vite
- Mobile: Flutter
- Database: MySQL/PostgreSQL
- Auth: JWT + RBAC
- Realtime: WebSocket/STOMP
- Tracking: GPS/LBS
- Media: object storage hoặc local storage cho MVP
- Queue/Event: Kafka hoặc domain event nội bộ nếu cần
```

### Output

```text
_bmad-output/planning-artifacts/architecture.md
docs/design/architecture.md
docs/design/adr/
```

### Gate

Không đi tiếp nếu:

```text
- Chưa rõ module boundary
- Chưa rõ auth/RBAC
- Chưa rõ data storage
- Chưa rõ realtime/tracking strategy
- Chưa rõ media storage
- Chưa rõ PII protection strategy
```

---

## 14. Phase 6 — Tạo EDS cho từng module

### Mục tiêu

Mỗi module lớn phải có EDS riêng trước khi dev.

Ví dụ:

```text
AUTHENTICATION_EDS.md
BOOKING_EDS.md
ROSTER_EDS.md
ATTENDANCE_EDS.md
TRACKING_EDS.md
MEDIA_EDS.md
EMERGENCY_EDS.md
```

### BMAD Agent phù hợp

```text
bmad-agent-architect
bmad-agent-tech-writer
```

### Prompt mẫu

```text
Dựa trên docs/standards/EDS.md, PRD, architecture và project-context.md,
hãy tạo EDS cho module Attendance.

Yêu cầu:
- Giữ đúng structure EDS
- Có Traceability Matrix
- Có ADR nếu có quyết định kỹ thuật
- Có NFR/SLA
- Có Class Diagram PlantUML
- Có Sequence Diagram PlantUML
- Có API Specification
- Có Error Codes
- Có Authorization Matrix
- Có Test Scenarios
- Có AI Prompt Constraints
- Điều chỉnh template cho Spring Boot/JPA thay vì Prisma/TypeScript
```

### Nội dung EDS bắt buộc

```text
1. Tổng quan Module
2. Traceability Matrix
3. ADR
4. NFR & SLA
5. Static Modeling
6. Dynamic Modeling
7. Domain Event Catalog
8. Interface Specification
9. API Specification
10. Error Codes
11. Implementation Steps
12. Rollback & Incident Runbook
13. Test Scenarios
14. Verification Method
15. API Verification Samples
16. Authorization Matrix
17. AI Prompt Constraints
```

### Gate

EDS chỉ pass khi:

```text
[ ] Có Document ID
[ ] Có owner/reviewer
[ ] Có changelog
[ ] Có traceability từ BR/US/ADR sang code component
[ ] Có API contract rõ
[ ] Có error code rõ
[ ] Có authorization matrix rõ
[ ] Có rollback plan
[ ] Có test scenarios
[ ] Có AI prompt constraints
[ ] Với module PII: có DPO sign-off hoặc ghi Pending
```

---

## 15. Điều chỉnh EDS cho Spring Boot

EDS gốc có thể dùng TypeScript/Prisma. Với project Spring Boot nên map lại:

| EDS gốc                | Áp dụng cho Spring Boot               |
| ----------------------- | --------------------------------------- |
| Prisma Schema           | JPA Entity + Flyway/Liquibase Migration |
| TypeScript Interface    | Java Interface / Service Contract       |
| Repository Interface TS | Spring Data JPA Repository              |
| Promise Output          | Java return type / Optional / DTO       |
| npx prisma migrate      | Flyway/Liquibase migration              |
| npm test                | mvn test / gradle test                  |
| API sample              | Spring Controller + DTO + OpenAPI       |
| Error object            | ApiResponse + GlobalExceptionHandler    |

Ví dụ EDS section `Data Structure` nên viết:

```text
5.2 Data Structure

- JPA Entity
- Request DTO
- Response DTO
- Database table
- Indexes
- Constraints
- Flyway migration
- Sensitive field masking/encryption
```

Ví dụ `Interface Specification`:

```java
public interface AttendanceService {
    AttendanceResponse checkIn(AttendanceCheckInRequest request, UserPrincipal currentUser);
}
```

Ví dụ `Repository`:

```java
public interface AttendanceRepository extends JpaRepository<Attendance, UUID> {
    Optional<Attendance> findByTourIdAndStudentIdAndCheckpointId(UUID tourId, UUID studentId, UUID checkpointId);
}
```

---

## 16. Phase 7 — Tạo Epics và Stories

### Mục tiêu

Chia project thành epic/story sau khi PRD + Architecture + EDS đã đủ rõ.

Workflow:

```text
bmad-create-epics-and-stories
```

Prompt gợi ý:

```text
bmad-create-epics-and-stories

Dựa trên PRD, architecture và EDS các module,
hãy chia project thành epics và stories.

Yêu cầu:
- Story đủ nhỏ để implement
- Có acceptance criteria
- Có dependency
- Có liên kết EDS module
- Có liên kết Business Rule ID
- Có liên kết Use Case ID
- Có yêu cầu Test Spec trước khi implement
```

### Story format nên có

```text
Story ID:
Epic:
Title:
User role:
Goal:
Business value:
Related BR:
Related UC:
Related EDS:
Acceptance Criteria:
API impact:
DB impact:
UI impact:
Security impact:
Test Spec required:
Dependencies:
Definition of Done:
```

### Gate

Không đưa story vào sprint nếu:

```text
- Không có acceptance criteria
- Không trace về BR/UC
- Không biết EDS nào liên quan
- Không rõ API/DB/UI impact
- Không rõ role/permission
- Không có test expectation
```

---

## 17. Phase 8 — Tạo Test Spec cho story/feature

### Mục tiêu

Trước khi Dev Agent code, cần có Test Spec.

Với story nhỏ, một Test Spec có thể map với một story.
Với feature lớn, một Test Spec có thể bao phủ nhiều story liên quan.

### BMAD Agent phù hợp

```text
bmad-agent-dev
bmad-agent-qa
bmad-agent-tech-writer
```

### Prompt mẫu

```text
Dựa trên docs/standards/TDD_SPEC_TEMPLATE.md,
story hiện tại, EDS module Attendance và project-context.md,
hãy tạo TDD Spec cho Attendance Check-in.

Yêu cầu:
- Có Test Basis từ BR/UC/ADR/EDS
- Có Test Conditions
- Có Unit Tests
- Có Integration Tests
- Có Security Tests
- Có Red-Green-Refactor Tracker
- Có Red Gate Protocol
- Có Oracle Source cho expected result
- Không dùng PII thật
- Điều chỉnh cho Spring Boot/JUnit/MockMvc/Testcontainers
```

### Nội dung Test Spec bắt buộc

```text
1. Thông tin Module
2. AI Generation Context nếu có
3. Logic Issues Resolved
4. Test Design Specification
5. Test Case Specification
6. Red-Green-Refactor Tracker
7. Red Gate Protocol
8. Entry / Exit Criteria
9. Rollback Plan
10. Anti-Pattern Detection
```

### Gate

Test Spec chỉ pass khi:

```text
[ ] Có Test Basis
[ ] Có Test Conditions
[ ] Có TC ID rõ ràng
[ ] Có Oracle Source cho expected result
[ ] Có Red Gate Protocol
[ ] Có test data classification
[ ] Không dùng production PII
[ ] Có security test nếu liên quan auth/PII/role
[ ] Có integration test nếu ảnh hưởng DB/API
[ ] Có exit criteria
```

---

## 18. Điều chỉnh Test Spec cho Spring Boot

| Test Spec gốc            | Áp dụng cho Spring Boot             |
| ------------------------- | ------------------------------------- |
| `.spec.ts`              | `*Test.java`, `*IT.java`          |
| npm test                  | `mvn test` / `./gradlew test`     |
| Testcontainers PostgreSQL | MySQLContainer/PostgreSQLContainer    |
| Mock Prisma               | Mock Repository / Mockito             |
| API E2E TS                | MockMvc / WebTestClient / RestAssured |
| TypeScript factory        | Java Test Fixture / Builder           |
| HMAC/JWT helper TS        | Java JWT Test Utility                 |
| Props Isolation           | Fresh fixture per test                |

### Unit Test gợi ý

```java
@ExtendWith(MockitoExtension.class)
class AttendanceServiceTest {

    @Mock
    private AttendanceRepository attendanceRepository;

    @InjectMocks
    private AttendanceServiceImpl attendanceService;

    @Test
    void checkIn_shouldCreateAttendance_whenValidRequest() {
        // Arrange
        // Act
        // Assert
    }
}
```

### Integration Test gợi ý

```java
@SpringBootTest
@AutoConfigureMockMvc
@Testcontainers
class AttendanceControllerIT {

    @Container
    static MySQLContainer<?> mysql = new MySQLContainer<>("mysql:8.0");

    @Autowired
    private MockMvc mockMvc;

    @Test
    void checkIn_shouldReturn201_whenGuideHasPermission() throws Exception {
        // Arrange
        // Act + Assert
    }
}
```

### Security Test gợi ý

```java
@Test
void checkIn_shouldReturn403_whenUserIsParent() throws Exception {
    mockMvc.perform(post("/api/v1/attendance/check-in")
            .with(jwt().authorities(new SimpleGrantedAuthority("ROLE_PARENT"))))
        .andExpect(status().isForbidden());
}
```

---

## 19. Phase 9 — Check Implementation Readiness

### Mục tiêu

Kiểm tra tổng thể trước khi bắt đầu sprint/dev.

Workflow:

```text
bmad-check-implementation-readiness
```

Prompt gợi ý:

```text
bmad-check-implementation-readiness

Hãy kiểm tra project đã sẵn sàng implementation chưa.

Input:
- PRD
- Architecture
- Project Context
- EDS module liên quan
- Epics/Stories
- Test Spec nếu đã có

Kiểm tra:
- requirement clarity
- traceability
- architecture consistency
- EDS completeness
- Test Spec completeness
- security/privacy
- dependency
- implementation risk
```

### Kết quả mong muốn

```text
PASS
CONCERNS
FAIL
```

### Gate

Chỉ dev khi:

```text
[ ] PASS hoặc CONCERNS đã được chấp nhận rõ
[ ] Không có Critical issue
[ ] Không có mâu thuẫn giữa PRD và EDS
[ ] Không có mâu thuẫn giữa EDS và Test Spec
[ ] Không có blocker về security/privacy
```

---

## 20. Phase 10 — Sprint Planning

### Mục tiêu

Khởi tạo sprint và chọn story phù hợp.

Workflow:

```text
bmad-sprint-planning
```

Prompt gợi ý:

```text
bmad-sprint-planning

Hãy khởi tạo sprint cho project.
Ưu tiên story theo thứ tự:
1. Authentication
2. Account/Role
3. Booking/Roster
4. Attendance
5. Tracking
6. Media
7. Emergency/Offline
8. Post-tour lifecycle

Chỉ chọn story đã có:
- acceptance criteria
- EDS liên quan
- Test Spec hoặc yêu cầu tạo Test Spec trước implement
```

### Output

```text
_bmad-output/implementation-artifacts/sprint-status.yaml
```

---

## 21. Phase 11 — Create Story

### Mục tiêu

Tạo story chi tiết cho dev.

Workflow:

```text
bmad-create-story
```

Prompt gợi ý:

```text
bmad-create-story

Hãy tạo story tiếp theo cho Epic Attendance.

Bắt buộc include:
- Related BR
- Related UC
- Related EDS
- Required Test Spec
- Acceptance Criteria
- API impact
- DB impact
- UI impact
- Security impact
- Definition of Done
```

### Gate

Story pass khi:

```text
[ ] Scope nhỏ
[ ] AC rõ
[ ] Có BR/UC mapping
[ ] Có EDS mapping
[ ] Có Test Spec mapping
[ ] Có security notes
[ ] Có test expectation
```

---

## 22. Phase 12 — Red Gate

### Mục tiêu

Chứng minh test thực sự bắt được lỗi trước khi implement.

Quy trình:

```text
1. Viết test theo Test Spec.
2. Tạo stub implementation.
3. Chạy test.
4. Test phải FAIL.
5. Ghi evidence.
6. Nếu test PASS bất thường, rewrite test.
```

### Stub ví dụ

```java
public class AttendanceServiceImpl implements AttendanceService {
    @Override
    public AttendanceResponse checkIn(AttendanceCheckInRequest request, UserPrincipal currentUser) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
}
```

### Lệnh chạy test

Maven:

```bash
mvn test
```

Gradle:

```bash
./gradlew test
```

### Gate

Không implement nếu:

```text
- Test chưa viết
- Test chưa chạy
- Test không fail với stub
- Không có Red Gate evidence
- Expected result không có oracle source
```

---

## 23. Phase 13 — Dev Story

### Mục tiêu

BMAD Dev Agent implement đúng phạm vi story.

Workflow:

```text
bmad-dev-story
```

Prompt gợi ý:

```text
bmad-dev-story

Implement story hiện tại.

Bắt buộc đọc:
- _bmad-output/project-context.md
- Story file hiện tại
- docs/implementation/[module]/[MODULE]_EDS.md
- docs/testing/[module]/[STORY]_TDD_SPEC.md

Quy tắc:
- Chỉ làm đúng scope story
- Không tự tạo endpoint ngoài EDS
- Không tự đổi service contract
- Không tự đổi authorization rule
- Không hardcode secret
- Không log PII
- Phải làm test chuyển từ RED sang GREEN
```

### Checklist Dev

```text
[ ] Đúng story
[ ] Đúng EDS
[ ] Đúng Test Spec
[ ] Đúng architecture
[ ] Đúng project-context
[ ] Có validation
[ ] Có authorization
[ ] Có error handling
[ ] Có audit log nếu cần
[ ] Không leak PII
```

---

## 24. Phase 14 — Test GREEN

### Mục tiêu

Chạy test sau implement để xác nhận code đúng.

Lệnh:

```bash
mvn test
```

Hoặc:

```bash
./gradlew test
```

Nếu có integration test:

```bash
mvn verify
```

Hoặc:

```bash
./gradlew integrationTest
```

### Gate

Story chưa done nếu:

```text
- Unit test fail
- Integration test fail
- Security test fail
- Có test bị skip không có lý do
- Test không cover acceptance criteria
- Test data dùng PII thật
```

---

## 25. Phase 15 — Code Review

### Mục tiêu

Review code bằng BMAD + EDS + Test Spec.

Workflow:

```text
bmad-code-review
```

Prompt gợi ý:

```text
bmad-code-review

Review implementation của story hiện tại.

Input:
- Story file
- EDS module
- TDD Spec
- Project Context
- Git diff hiện tại

Kiểm tra:
- Có đúng acceptance criteria không
- Có đúng EDS không
- Có đúng Test Spec không
- Có vi phạm architecture không
- Có bypass service layer không
- Có expose entity trực tiếp không
- Có authorization đầy đủ không
- Có leak PII không
- Có test đủ không
- Có error code đúng không
```

### Review result

```text
APPROVED
APPROVED WITH COMMENTS
CHANGES REQUESTED
REJECTED
```

### Gate

Chỉ merge nếu:

```text
[ ] Review không có Critical/Major issue
[ ] Test pass
[ ] Code đúng EDS
[ ] Code đúng Test Spec
[ ] No PII leak
[ ] No unauthorized access
[ ] No hallucinated contract
```

---

## 26. Phase 16 — Merge

### Quy trình Git gợi ý

Tạo branch:

```bash
git checkout -b feature/attendance-check-in
```

Kiểm tra thay đổi:

```bash
git status
git diff
```

Commit:

```bash
git add .
git commit -m "feat(attendance): implement checkpoint check-in"
```

Push:

```bash
git push origin feature/attendance-check-in
```

Merge Request nên có:

```text
- Story ID
- EDS link/path
- Test Spec link/path
- Test evidence
- Red Gate evidence
- Screenshots nếu có UI
- Migration note nếu có DB change
```

---

## 27. Phase 17 — Retrospective

### Mục tiêu

Tổng kết sau mỗi epic hoặc sprint.

Workflow:

```text
bmad-retrospective
```

Prompt gợi ý:

```text
bmad-retrospective

Hãy retrospective cho Epic Attendance.

Tổng kết:
- Story đã done
- Bug còn lại
- Technical debt
- Test còn thiếu
- EDS cần cập nhật
- Project-context cần cập nhật
- Convention mới phát sinh
- Rủi ro sprint sau
```

### Output nên có

```text
- Lessons learned
- Technical debt
- Action items
- Update required for PRD/EDS/Test Spec
- Sprint improvement
```

---

## 28. Correct Course khi scope thay đổi

### Khi nào dùng

Dùng khi:

```text
- Supervisor đổi scope
- Actor thay đổi quyền
- Business rule thay đổi
- API contract cần đổi
- Architecture không còn phù hợp
- Test Spec đang sai với nghiệp vụ mới
```

Workflow:

```text
bmad-correct-course
```

Prompt mẫu:

```text
bmad-correct-course

Scope mới:
Parent không được booking trực tiếp.
Chỉ School Representative xác nhận booking.

Hãy phân tích impact lên:
- PRD
- Business Rules
- Use Cases
- EDS
- Test Spec
- Epics/Stories
- Architecture
- Authorization Matrix
```

### Quy tắc

```text
Không sửa code theo scope mới nếu tài liệu chưa được correct-course.
```

---

## 29. Quick Dev có được dùng không?

Có, nhưng chỉ dùng cho việc nhỏ.

Được dùng cho:

```text
- Sửa typo
- Sửa UI nhỏ
- Sửa validation nhỏ
- Sửa bug đơn giản
- Refactor nhỏ không đổi behavior
```

Không dùng cho:

```text
- Feature mới
- Module mới
- DB schema mới
- Auth/RBAC
- PII
- GPS tracking
- Media ảnh trẻ
- Attendance
- Booking
- Emergency/offline
```

Prompt:

```text
bmad-quick-dev

Sửa bug nhỏ sau:
[bug]

Ràng buộc:
- Không đổi scope
- Không đổi EDS
- Không đổi API contract
- Không đổi DB schema
- Có test nếu liên quan logic
```

---

## 30. Quy trình áp dụng cho VentourKids

### Các module nên có EDS riêng

```text
1. Authentication & Account Management
2. Sales & Booking
3. Roster & Documentation
4. Consent & Biometrics
5. Operation Planning
6. Field Execution & Monitoring
7. Attendance
8. Tracking GPS/LBS
9. Media & Broadcasting
10. Emergency & Offline
11. Post-Tour & Data Lifecycle
12. Notification
13. Audit & Compliance
```

### Các module bắt buộc có Test Spec kỹ

```text
- Authentication
- Authorization/RBAC
- Booking confirmation
- Roster import
- Child-parent linking
- Consent
- Attendance
- GPS/LBS tracking
- Media upload
- Emergency alert
- Offline sync
- Data retention/deletion
```

### Luồng demo MVP nên ưu tiên

```text
1. Login/RBAC
2. School Representative xác nhận booking
3. Import roster
4. Tour Operator tạo kế hoạch tour
5. Tour Guide xem tour hôm nay
6. Tour Guide chọn checkpoint
7. Tour Guide điểm danh
8. Hệ thống nhận location GPS/LBS
9. Parent xem trạng thái con
10. Tour Guide/Parent cập nhật media
11. Emergency alert
12. End tour + handover confirmation
```

---

## 31. Ví dụ flow chi tiết cho module Attendance

### Step 1 — EDS

File:

```text
docs/implementation/attendance/ATTENDANCE_EDS.md
```

Nội dung cần có:

```text
- BR attendance mapping
- UC Guide Check Attendance
- ADR về attendance log append-only
- API POST /api/v1/tours/{tourId}/checkpoints/{checkpointId}/attendance
- Error codes
- Authorization Matrix
- Sequence Diagram
- Test Scenarios
- AI Prompt Constraints
```

### Step 2 — Story

```text
Story: Tour Guide checks attendance at checkpoint

Related BR:
- BR-ATT-001
- BR-ATT-002

Related UC:
- UC-FIELD-ATTENDANCE

Related EDS:
- ATTENDANCE_EDS.md

Acceptance Criteria:
1. Tour Guide có thể điểm danh học sinh tại checkpoint hiện tại.
2. Hệ thống chỉ cho phép điểm danh nếu guide được assign vào tour.
3. Hệ thống không cho điểm danh học sinh không thuộc roster.
4. Duplicate attendance phải trả 409 hoặc update theo rule đã định nghĩa.
5. Attendance log phải ghi audit event.
```

### Step 3 — Test Spec

File:

```text
docs/testing/attendance/ATTENDANCE_CHECKIN_TDD_SPEC.md
```

Test cases:

```text
ATT-TC-001 Happy path
ATT-TC-002 Guide không thuộc tour → 403
ATT-TC-003 Student không thuộc roster → 400/404
ATT-TC-004 Duplicate attendance → 409
ATT-TC-005 Missing checkpoint → 404
ATT-TC-006 Parent gọi API điểm danh → 403
ATT-TC-007 Audit log được sinh ra
```

### Step 4 — Red Gate

```text
- Viết test trước.
- Stub service throw Not implemented.
- Chạy test.
- Tất cả test liên quan phải FAIL.
```

### Step 5 — Dev

```text
- Implement DTO
- Implement Controller
- Implement Service
- Implement Repository query
- Implement error handling
- Implement audit event
- Implement authorization
```

### Step 6 — Review

```text
- So với EDS
- So với Test Spec
- So với story AC
- So với project-context
```

---

## 32. Checklist tổng hợp trước khi Dev Agent code

```text
[ ] PRD đã validate
[ ] Architecture đã có
[ ] Project Context đã có
[ ] EDS module đã có
[ ] Story đã có AC
[ ] Story trace BR/UC
[ ] Test Spec đã có
[ ] Red Gate đã chạy
[ ] Test fail đúng với stub
[ ] Branch Git đúng
[ ] Working tree sạch trước khi implement
```

---

## 33. Checklist Review cuối story

```text
[ ] Code đúng story
[ ] Code đúng EDS
[ ] Code đúng Test Spec
[ ] Code đúng architecture
[ ] Code đúng project-context
[ ] Unit test pass
[ ] Integration test pass nếu có
[ ] Security test pass nếu có
[ ] Không log PII
[ ] Không expose entity trực tiếp
[ ] Không bypass service layer
[ ] Không hardcode secret
[ ] Error code đúng
[ ] Authorization đúng
[ ] Audit log đúng nếu cần
[ ] Migration an toàn nếu có
[ ] Rollback note nếu có
```

---

## 34. Prompt tổng hợp dùng hằng ngày

### Hỏi BMAD bước tiếp theo

```text
bmad-help

Tôi đang dùng quy trình BMAD + EDS + Test Spec.
Hãy kiểm tra trạng thái project và cho biết bước tiếp theo nên làm.
```

### Tạo EDS

```text
Dựa trên docs/standards/EDS.md, hãy tạo EDS cho module [ModuleName].
Điều chỉnh template cho Spring Boot/JPA, React/Vite, Flutter nếu có UI/mobile.
Không được bỏ qua Traceability Matrix, ADR, API Spec, Error Codes, Authorization Matrix, Test Scenarios, AI Prompt Constraints.
```

### Tạo Test Spec

```text
Dựa trên docs/standards/TDD_SPEC_TEMPLATE.md, story hiện tại và EDS module,
hãy tạo TDD Spec.
Điều chỉnh cho JUnit 5, Mockito, MockMvc, Testcontainers.
Bắt buộc có Red Gate Protocol và Oracle Source.
```

### Dev Story

```text
bmad-dev-story

Implement story hiện tại.
Bắt buộc đọc:
- project-context.md
- story file
- EDS module
- TDD Spec

Không implement nếu Red Gate chưa có evidence.
Chỉ làm đúng acceptance criteria.
```

### Code Review

```text
bmad-code-review

Review git diff hiện tại dựa trên:
- Story
- EDS
- Test Spec
- Project Context
- Architecture

Kết luận APPROVED hoặc CHANGES REQUESTED.
```

---

## 35. Definition of Done chuẩn

Một story chỉ DONE khi:

```text
[ ] Acceptance criteria đạt
[ ] Trace được về BR/UC
[ ] Code đúng EDS
[ ] Test đúng Test Spec
[ ] Red Gate đã pass
[ ] Unit tests pass
[ ] Integration tests pass nếu có
[ ] Security tests pass nếu có
[ ] Không có PII leak
[ ] Không có role bypass
[ ] Không có hallucinated contract
[ ] Code review approved
[ ] MR/commit rõ ràng
[ ] Sprint status cập nhật
```

---

## 36. Tóm tắt nhanh

Quy trình ngắn nhất nên nhớ:

```text
bmad-help
→ bmad-prd
→ bmad-create-architecture
→ bmad-generate-project-context
→ tạo EDS module
→ bmad-create-epics-and-stories
→ tạo Test Spec
→ bmad-check-implementation-readiness
→ bmad-sprint-planning
→ bmad-create-story
→ Red Gate
→ bmad-dev-story
→ Test Green
→ bmad-code-review
→ Merge
→ bmad-retrospective
```

Công thức:

```text
BMAD điều phối
EDS khóa thiết kế
Test Spec khóa kiểm thử
Red Gate khóa chất lượng test
Code Review khóa chất lượng code
```

---

## 37. Kết luận

Kết hợp BMAD với EDS và Test Spec là hướng rất phù hợp cho project lớn, nhiều nghiệp vụ và có dữ liệu nhạy cảm.

BMAD giúp làm việc có quy trình.
EDS giúp tránh AI tự bịa kiến trúc và contract.
Test Spec giúp tránh code sai mà không biết, đặc biệt nhờ Red Gate.

Với VentourKids, nên coi đây là quy trình chuẩn trước khi cho AI Agent implement bất kỳ module quan trọng nào như attendance, tracking, media, booking, roster, consent hoặc emergency.

---

## 38. Tài liệu nguồn

- `PHASE-3_EDS.md` — Engineering Documentation Standard v2.0
- `PHASE-4_Test-Spec.md` — Test-Driven Development Specification Template
- BMAD Method Documentation: https://docs.bmad-method.org/
