# KTBMS (VentourKids) – Five Linear Main Workflows

This document describes the five main end-to-end business workflows of the KTBMS system, from tour booking to post-tour evaluation.

The contract is not generated or signed within the system. After the school and the company complete the contract process externally, the Sales Staff only uploads the signed contract as a scanned PDF file for recordkeeping.

---

## Overall Linear Workflow

```plantuml
@startuml
title KTBMS - End-to-End Main Workflow

left to right direction

rectangle "WF1\nBooking, Proposal\n& Contract Upload" as WF1
rectangle "WF2\nPre-tour Preparation" as WF2
rectangle "WF3\nTour Operation\n& Attendance" as WF3
rectangle "WF4\nSafety Monitoring\n& Incident Management" as WF4
rectangle "WF5\nTour Closing\n& Evaluation" as WF5

WF1 --> WF2
WF2 --> WF3
WF3 --> WF4
WF4 --> WF5
@enduml
```

---

# Main Workflow 1 – Booking, Proposal & Contract Upload

## Objective

To receive the school's tour request, create and revise a proposal, confirm the booking, and store the externally signed contract as a scanned PDF file.

## Actors

- School
- Sales Staff
- Operations Staff
- KTBMS System

## Preconditions

- The school has a tour request.
- The Sales Staff has permission to manage bookings and proposals.

## Workflow Diagram

```plantuml
@startuml
title Main Workflow 1 - Booking, Proposal & Contract Upload

|#EAF2F8|School|
start

if (Who creates the booking?) then (School)
    :Enter tour requirements;
    :Submit booking request;

    |#FEF9E7|Sales Staff|
    :Receive booking request;
else (Sales Staff)
    |#FEF9E7|Sales Staff|
    :Create booking on behalf of the school;
endif

:Review tour requirements;
:Prepare proposal;
:Send proposal to the school;

|#EAF2F8|School|
repeat
    :Review proposal;

    if (Approve proposal?) then (No)
        :Send revision request;

        |#FEF9E7|Sales Staff|
        :Revise proposal;
        :Send updated proposal;

        |#EAF2F8|School|
    endif
repeat while (Proposal approved?) is (No)

:Confirm proposal approval;

|#FEF9E7|Sales Staff|
:Confirm booking;

note right
The contract is prepared and signed
outside the KTBMS system.
end note

:Receive externally signed contract;
:Upload signed contract as scanned PDF;

|#D5DBDB|KTBMS System|
:Validate PDF file format;

if (PDF file is valid?) then (No)
    :Reject uploaded file;
    :Display validation error;

    |#FEF9E7|Sales Staff|
    :Upload a valid scanned PDF;

    |#D5DBDB|KTBMS System|
    :Validate PDF file again;
else (Yes)
endif

:Store contract PDF;
:Record upload date and uploader;
:Update booking status to Confirmed;

|#F4ECF7|Operations Staff|
:Receive confirmed tour information;
:Start pre-tour preparation;
stop
@enduml
```

## Main Flow Description

1. The School or Sales Staff creates a booking.
2. The Sales Staff reviews the tour requirements.
3. The Sales Staff prepares and sends a proposal.
4. The School reviews the proposal.
5. The proposal may be revised multiple times.
6. The School approves the final proposal.
7. The Sales Staff confirms the booking.
8. The contract is prepared and signed outside the system.
9. The Sales Staff uploads the signed contract as a scanned PDF.
10. The system validates and stores the PDF.
11. The booking status is updated to `Confirmed`.
12. The Operations Staff receives the confirmed tour.

## Postconditions

- The proposal has been approved.
- The booking has been confirmed.
- The signed contract has been stored as a scanned PDF.
- The tour is ready for pre-tour preparation.

---

# Main Workflow 2 – Pre-tour Preparation

## Objective

To prepare student data, parent accounts, facial data, staff assignments, vehicles, GPS devices, checkpoints, and the tour schedule before departure.

## Actors

- School
- Parent
- Teacher
- Operations Staff
- KTBMS System

## Preconditions

- The booking status is `Confirmed`.
- A scanned contract PDF has been uploaded.
- The tour schedule is available.

## Workflow Diagram

```plantuml
@startuml
title Main Workflow 2 - Pre-tour Preparation

|#EAF2F8|School|
start
:Upload student roster;
:Provide teacher information;

|#D5DBDB|KTBMS System|
:Validate roster data;

if (Roster data is valid?) then (No)
    :Display validation errors;

    |#EAF2F8|School|
    :Correct roster data;
    :Upload roster again;

    |#D5DBDB|KTBMS System|
    :Validate updated roster;
else (Yes)
endif

:Create student records;
:Send account-linking invitations to parents;

|#E9F7EF|Parent|
:Sign in to the system;
:Link account to student;
:Review itinerary and checkpoints;
:Submit media authorization decision;

fork
    |#FDEBD0|Teacher|
    :Capture student facial data;
fork again
    |#E9F7EF|Parent|
    :Provide or update student's facial data;
end fork

|#D5DBDB|KTBMS System|
:Validate facial data quality;

if (Facial data quality is acceptable?) then (No)
    :Request new facial data;

    fork
        |#FDEBD0|Teacher|
        :Recapture facial data;
    fork again
        |#E9F7EF|Parent|
        :Upload replacement facial data;
    end fork

    |#D5DBDB|KTBMS System|
    :Validate facial data again;
else (Yes)
endif

|#F4ECF7|Operations Staff|
:Prepare operational plan;
:Assign tour guide;
:Assign teachers and student groups;
:Assign vehicle and driver;
:Assign GPS devices;
:Finalize itinerary and checkpoints;
:Confirm tour readiness;
stop
@enduml
```

## Main Flow Description

1. The School uploads the student roster.
2. The system validates the roster.
3. Parents link their accounts to students.
4. Parents review the itinerary and media authorization policy.
5. Teachers or parents provide student facial data.
6. The system validates facial data quality.
7. The Operations Staff assigns personnel, vehicles, and GPS devices.
8. The Operations Staff finalizes the itinerary and checkpoints.
9. The tour is marked as ready.

## Postconditions

- Student records are complete.
- Parent accounts are linked.
- Facial data is available.
- Staff, vehicles, and GPS devices are assigned.
- The tour is ready to start.

---

# Main Workflow 3 – Tour Operation & Student Attendance

## Objective

To start the tour, hand over students, perform face attendance and manual headcount, and handle missing-student situations.

## Actors

- Teacher
- Tour Guide
- Operations Staff
- KTBMS System

## Preconditions

- The tour status is `Ready`.
- Student facial data is available.
- The Tour Guide has received the assigned student list.
- GPS devices are available.

## Workflow Diagram

```plantuml
@startuml
title Main Workflow 3 - Tour Operation & Student Attendance

|#FDEBD0|Teacher|
start
:Gather students;
:Perform initial manual check;
:Hand over students to Tour Guide;

|#FDEDEC|Tour Guide|
:Receive students and student list;
:Check assigned GPS devices;
:Start tour;
:Perform face attendance;
:Perform manual headcount;

|#D5DBDB|KTBMS System|
:Compare attendance results;

if (Attendance results match?) then (Yes)
    :Record successful attendance;

    |#FDEDEC|Tour Guide|
    :Allow group to depart;
else (No)
    :Trigger Missing Student Escalation;
    :Send critical alert;

    |#F4ECF7|Operations Staff|
    :Receive critical alert;
    :Check student list and latest location;
    :Coordinate search activities;

    |#FDEDEC|Tour Guide|
    :Search for missing student;
    :Verify student identity;

    if (Student found?) then (Yes)
        :Update student status to Safe;

        |#D5DBDB|KTBMS System|
        :Close missing-student alert;

        |#FDEDEC|Tour Guide|
        :Repeat attendance check;
        :Allow group to continue;
    else (No)
        :Activate emergency response procedure;

        |#F4ECF7|Operations Staff|
        :Notify school and responsible parties;
        :Coordinate emergency response;
        stop
    endif
endif

:Update departure checkpoint;
stop
@enduml
```

## Main Flow Description

1. The Teacher gathers and hands over the students.
2. The Tour Guide verifies the student list and GPS devices.
3. The Tour Guide starts the tour.
4. Face attendance and manual headcount are performed.
5. The system compares both attendance results.
6. If the numbers match, the group may depart.
7. If the numbers do not match, the system triggers a critical alert.
8. The Tour Guide and Operations Staff coordinate the search.
9. The alert is closed only after the student is found and verified.

## Postconditions

- Student attendance has been recorded.
- Missing-student cases have been resolved or escalated.
- The departure checkpoint has been updated.

---

# Main Workflow 4 – Safety Monitoring & Incident Management

## Objective

To monitor the tour in real time, update checkpoints, manage incidents, notify stakeholders, and control access to tour media.

## Actors

- Tour Guide
- Parent
- Operations Staff
- KTBMS System

## Preconditions

- The tour status is `In Progress`.
- GPS tracking is active.
- Parent accounts are linked to students.

## Workflow Diagram

```plantuml
@startuml
title Main Workflow 4 - Safety Monitoring & Incident Management

|#FDEDEC|Tour Guide|
start
:Conduct tour activities;
:Update checkpoint progress;

fork
    |#D5DBDB|KTBMS System|
    :Receive GPS data from vehicles and devices;
    :Update real-time location;

    |#E9F7EF|Parent|
    :View student location and tour progress;

fork again
    |#FDEDEC|Tour Guide|
    :Supervise students during activities;

    if (Incident occurs?) then (Yes)
        :Create incident report;
        :Attach images and description;
        :Record initial health status;

        |#D5DBDB|KTBMS System|
        :Classify incident severity;
        :Notify Operations Staff;

        |#F4ECF7|Operations Staff|
        :Review incident details;

        if (Incident is serious?) then (Yes)
            :Activate emergency response;
            :Notify school and parent;
        else (No)
            :Provide on-site handling instructions;
        endif

        |#E9F7EF|Parent|
        :Receive incident notification;
        :View handling status;

        |#FDEDEC|Tour Guide|
        :Update incident resolution status;

        |#D5DBDB|KTBMS System|
        :Store incident history;
    else (No)
    endif
end fork

|#FDEDEC|Tour Guide|
:Upload tour media;

|#D5DBDB|KTBMS System|
:Check media authorization;

if (Student has media authorization?) then (Yes)
    :Publish authorized media;

    |#E9F7EF|Parent|
    :View authorized tour media;
else (No)
    :Restrict unauthorized media;
endif

stop
@enduml
```

## Main Flow Description

1. The Tour Guide updates checkpoints during the tour.
2. GPS devices continuously send location data.
3. Parents can monitor the tour's current location and progress.
4. The Tour Guide creates an incident report when an incident occurs.
5. The system classifies the incident and sends notifications.
6. The Operations Staff coordinates incident handling.
7. Parents receive relevant incident updates.
8. The Tour Guide uploads tour media.
9. The system publishes media only for students with media authorization.

## Postconditions

- GPS and checkpoint histories are stored.
- Incidents are recorded and handled.
- Parents receive appropriate notifications.
- Media access complies with authorization settings.

---

# Main Workflow 5 – Tour Closing & Post-tour Evaluation

## Objective

To complete the final attendance check, hand students back to the School, collect GPS devices, close real-time services, generate reports, and collect feedback.

## Actors

- Tour Guide
- Teacher
- School
- Parent
- Operations Staff
- KTBMS System

## Preconditions

- The tour is approaching its final checkpoint.
- All active incidents have been resolved or transferred to an appropriate process.

## Workflow Diagram

```plantuml
@startuml
title Main Workflow 5 - Tour Closing & Post-tour Evaluation

|#FDEDEC|Tour Guide|
start
:Perform final face attendance;
:Perform final manual headcount;

|#D5DBDB|KTBMS System|
:Compare final attendance results;

if (Final attendance is complete?) then (No)
    :Trigger final attendance alert;

    |#FDEDEC|Tour Guide|
    :Resolve attendance discrepancy;
    :Repeat final attendance;

    |#D5DBDB|KTBMS System|
    :Confirm complete attendance;
else (Yes)
endif

|#FDEBD0|Teacher|
:Receive students from Tour Guide;
:Confirm student handover;

|#FDEDEC|Tour Guide|
:Confirm End Tour;
:Return GPS devices;

|#F4ECF7|Operations Staff|
:Inspect returned devices;
:Confirm GPS device collection;

|#D5DBDB|KTBMS System|
:Stop real-time GPS transmission;
:Close active tour status;
:Aggregate tour data;

|#F4ECF7|Operations Staff|
:Generate tour report;
:Review attendance, checkpoints, and incidents;
:Apply media retention policy;

fork
    |#EAF2F8|School|
    :Review tour summary;
    :Submit service feedback;
fork again
    |#E9F7EF|Parent|
    :Review retained authorized media;
    :Submit rating and feedback;
end fork

|#D5DBDB|KTBMS System|
:Aggregate evaluation results;
:Complete tour lifecycle;
stop
@enduml
```

## Main Flow Description

1. The Tour Guide performs the final attendance check.
2. The Teacher receives the students and confirms the handover.
3. The Tour Guide confirms the end of the tour.
4. GPS devices are returned and inspected.
5. The system stops real-time tracking.
6. The Operations Staff generates the final tour report.
7. The School and Parents submit feedback.
8. The system completes the tour lifecycle.

## Postconditions

- All students have been handed over.
- GPS tracking has stopped.
- GPS devices have been collected.
- The final tour report is available.
- Feedback has been recorded.
- The tour status is `Completed`.

---

# Workflow Dependency Diagram

```plantuml
@startuml
title KTBMS - Workflow Dependency

start
:WF1 - Booking, Proposal & Contract Upload;
:WF2 - Pre-tour Preparation;
:WF3 - Tour Operation & Student Attendance;
:WF4 - Safety Monitoring & Incident Management;
:WF5 - Tour Closing & Post-tour Evaluation;
stop
@enduml
```

---

# Workflow Summary

| Workflow | Name                                    | Primary Result                                           |
| -------- | --------------------------------------- | -------------------------------------------------------- |
| WF1      | Booking, Proposal & Contract Upload     | Confirmed booking and stored scanned contract PDF        |
| WF2      | Pre-tour Preparation                    | Tour resources and student data are ready                |
| WF3      | Tour Operation & Student Attendance     | Safe departure and verified attendance                   |
| WF4      | Safety Monitoring & Incident Management | Real-time monitoring and controlled incident handling    |
| WF5      | Tour Closing & Post-tour Evaluation     | Completed tour, reports, device collection, and feedback |

---

# Key System Highlights

## Face Attendance

The system supports facial recognition attendance combined with manual headcount. This dual-verification method helps reduce attendance errors.

## Missing Student Escalation

When attendance results do not match, the system sends a critical alert and activates the missing-student handling process.

## Real-time GPS Tracking

The system receives location information from vehicles and assigned GPS devices throughout the tour.

## Incident Management

The Tour Guide can create incident reports containing descriptions, images, severity information, and health status updates.

## Media Authorization

Tour media is displayed only when the associated student has valid media authorization.

## Scanned Contract Storage

KTBMS does not generate or electronically sign contracts. The signed contract is completed externally and uploaded to the system as a scanned PDF file for storage and reference.
