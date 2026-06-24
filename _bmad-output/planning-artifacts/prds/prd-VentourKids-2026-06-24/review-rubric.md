# Review Rubric - VentourKids PRD

**PRD:** `/home/duy/develop/su26-sep490_g70/_bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md`  
**Mode:** Validate  
**Verdict:** `pass-with-residual-risks`

## Gate Summary

PRD hiện đã đạt ngưỡng MVP-ready cho bước tiếp theo như UX, architecture, và epic/story decomposition. Các blocker ở vòng trước về MVP scope, role permission, sensitive data governance, offline/emergency contract, GPS/LBS, và media/livestream đã được đóng ở mức PRD. Không còn critical hoặc high finding nào ngăn việc dùng tài liệu này như artifact dẫn đường cho implementation planning.

## Findings

### No blocking findings

Không phát hiện critical hoặc high finding mới. Những vấn đề từng khiến bản trước bị `needs-revision` đều đã được giải quyết trong phiên bản hiện tại:

- MVP release boundary đã được chia rõ `Must-Have`, `Should-Have / Demo-Limited`, `Post-MVP`, và `Explicit Out-of-Scope`.
- Ma trận quyền vai trò đã bao phủ các actor và hành vi nhạy cảm cần thiết cho MVP.
- Governance cho face, GPS/LBS, media, livestream, CCCD/fallback identifiers, incident evidence, và audit logs đã được đưa vào bảng dữ liệu nhạy cảm.
- Offline field operations và degraded-mode đã có contract nghiệp vụ đủ rõ để UX và backend không phải tự suy diễn.
- GPS/LBS states, tracker replacement, visibility rules, media review, livestream controls, và journey coverage đã được tăng cường đáng kể.

### Residual risks (non-blocking)

#### 1. Một số open question còn là policy/compliance decision hơn là PRD gap

**Severity:** Low  
**Locations:** `## 11. Key Risks`, `## 12. Open Questions`

Các câu hỏi còn lại về license model, độ bền của SMS gateway, recording policy cho livestream, và fallback identifier cuối cùng vẫn đáng xử lý trước khi production hóa, nhưng không còn là blocker cho MVP definition hay planning.

#### 2. PRD vẫn đang ở trạng thái `draft`

**Severity:** Low  
**Locations:** frontmatter

Đây không phải lỗi nội dung của bản validate. Chỉ cần cập nhật trạng thái khi người dùng quyết định chốt artifact qua quy trình finalize.

## Positives

- Tài liệu đã chuyển từ “mô tả ý tưởng sản phẩm” sang “PRD dẫn đường implementation” với boundary rõ.
- Các business rule cốt lõi của school-led booking, face attendance + manual headcount, vehicle-default tracking, selected-tracker constraint, và non-replacement of human emergency decisions được giữ nhất quán xuyên suốt.
- NFR, metrics, governance, và permissions hiện đã liên kết tốt hơn với FRs và journeys.

## Recommendation

PRD này có thể được coi là **ready for re-validation pass completion** và đủ tốt để chuyển sang:

1. `bmad-ux`
2. `bmad-architecture`
3. `bmad-create-epics-and-stories`

Nếu muốn siết thêm trước khi đóng final, hãy xử lý các decision còn mở trong `## 11` và `## 12`, nhưng đó là refinement hơn là repair.
