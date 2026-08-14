# KTBMS Unit Test Summary - Attendance, Media, Authentication/Authorization

Generated on: 2026-08-02

## Scope

| Module | Function Sheets | JUnit Test Classes | Tests |
|---|---:|---|---:|
| Attendance | 3 | `AttendanceDtoValidationTest`, `AttendanceSessionControllerTest`, `AttendanceAuthorizationAnnotationTest` | 21 |
| Media | 3 | `MediaDtoValidationTest`, `TourMediaControllerTest`, `MediaAccessPolicyServiceTest`, `TourMediaServiceTest`, `TourMediaMapperTest`, `MediaFaceProcessingConsumerTest` | 34 |
| Auth/Autho | 3 | `AuthDtoValidationTest`, `AuthControllerTest`, `AuthServiceTest`, `RbacBootstrapRunnerTest`, `JwtAuthenticationFilterTest`, `JwtTokenProviderTest` | 40 |

## Function List

| Function Code | Module | Function Name | Source Test Classes |
|---|---|---|---|
| ATT-F01 | Attendance | Attendance request validation | `AttendanceDtoValidationTest` |
| ATT-F02 | Attendance | Manual attendance override validation | `AttendanceDtoValidationTest` |
| ATT-F03 | Attendance | Attendance controller workflow and authorization | `AttendanceSessionControllerTest`, `AttendanceAuthorizationAnnotationTest` |
| MED-F01 | Media | Media policy and DTO validation | `MediaAccessPolicyServiceTest`, `MediaDtoValidationTest` |
| MED-F02 | Media | Tour media service workflow | `TourMediaServiceTest` |
| MED-F03 | Media | Media controller, mapper and face-processing consumer | `TourMediaControllerTest`, `TourMediaMapperTest`, `MediaFaceProcessingConsumerTest` |
| AUTH-F01 | Auth/Autho | Authentication request validation | `AuthDtoValidationTest` |
| AUTH-F02 | Auth/Autho | Auth service, controller and JWT token provider | `AuthServiceTest`, `AuthControllerTest`, `JwtTokenProviderTest` |
| AUTHZ-F01 | Auth/Autho | RBAC bootstrap and runtime JWT authorities | `RbacBootstrapRunnerTest`, `JwtAuthenticationFilterTest` |

## Execution Result

Command:

```powershell
.\mvnw.cmd "-Dtest=AttendanceDtoValidationTest,AttendanceSessionControllerTest,AttendanceAuthorizationAnnotationTest,MediaDtoValidationTest,TourMediaControllerTest,MediaAccessPolicyServiceTest,TourMediaServiceTest,TourMediaMapperTest,MediaFaceProcessingConsumerTest,AuthDtoValidationTest,AuthControllerTest,AuthServiceTest,RbacBootstrapRunnerTest,JwtAuthenticationFilterTest,JwtTokenProviderTest" test
```

Result:

- Tests run: 95
- Failures: 0
- Errors: 0
- Skipped: 0
- Database/Docker: not used
