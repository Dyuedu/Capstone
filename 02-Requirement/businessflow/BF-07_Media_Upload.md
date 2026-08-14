# BF-07 — Media Upload & Sharing (execution sub-flow)

| Field              | Value                                                                         |
| ------------------ | ----------------------------------------------------------------------------- |
| Document ID        | `BF-07`                                                                     |
| Phase              | Execution (sub-flow of BF-03)                                                 |
| Partitions         | Uploader (Guide/Teacher/Accompanying Parent) · System · Moderator · Parent |
| Legal improvements | §6G (consent + moderation + face-group scope + retention)                    |

## 1. Intent

Field users upload trip photos; the system **checks media consent**, holds them for **moderation**, groups them **by the child's face**, and shows a parent **only their own child's** photos. A **non-consenting child is blurred** (per BF-04). Rejected photos are hidden, not shown.

## 2. Swimlane Activity Diagram (UML 2.5.1)

```plantuml
@startuml
title BF-07 - Media Upload & Sharing
skinparam shadowing false

|#LightSalmon|Uploader|
start
:Upload trip photo;

|#LightGreen|System|
:Check media consent (per child);
:Blur non-consenting children;
note right: (**L5** Art.36) child image consent
:Store as PENDING_REVIEW;

|#Plum|Moderator|
if (Approve?) then (yes)
  :Approve for authorised viewers;
else (no)
  :Reject / hide with reason;
  stop
endif

|#LightGreen|System|
:Face-group to students;
note right: (**L6** Art.11) media-purpose consent
:Publish to timeline;

|#LightBlue|Parent|
:View own child's photos only;
note right: (**L6** Art.26; **L4** Art.21)\nparent_child_link scope
stop
@enduml
```

## 3. Legal gates

| Point      | Gate                                | Statute              |
| ---------- | ----------------------------------- | -------------------- |
| Upload     | Media consent + blur non-consenting | L5 Art.36; L6 Art.20 |
| Visibility | Moderation before parents see       | BR-58                |
| Face-group | Media-purpose biometric consent     | L6 Art.11            |
| View       | Own child only                      | L6 Art.26; L4 Art.21 |
| Retention  | Time-limited + erasure (BF-04)      | L6 Art.3/16          |
