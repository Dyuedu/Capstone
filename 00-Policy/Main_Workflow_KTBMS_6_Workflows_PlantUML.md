# KTBMS (VentourKids) – 5 Main Workflows (End-to-End)

This document describes the main business workflows of the KTBMS system across 5 sequential workflows, from school booking to tour closing and evaluation.

## Overview

```plantuml
@startuml
title KTBMS - End-to-End Main Workflow Overview

left to right direction

rectangle "WF1\nBooking & Proposal" as WF1
rectangle "WF2\nPre-tour Preparation" as WF2
rectangle "WF3\nTour Operation & Attendance" as WF3
rectangle "WF4\nSafety Monitoring & Incident" as WF4
rectangle "WF5\nTour Closing & Evaluation" as WF5

WF1 --> WF2
WF2 --> WF3
WF3 --> WF4
WF4 --> WF5
@enduml
```

---

## Workflow 1 â€“ Booking & Proposal

### Objective

Receive tour requests, create bookings, build proposals, and complete the proposal approval process.

### Actors

- School
- Sale Staff

```plantuml
@startuml
title WF1 - Booking & Proposal

|School|
start
if (Who initiates booking?) then (School)
    :Enter tour request details;
    :Submit booking;
    |Sale|
    :Receive booking;
else (Sale)
    |Sale|
    :Create booking on behalf of school;
endif
:Analyze requirements;
:Build proposal;
:Send proposal to school;

|School|
repeat
    :Review proposal details;
    if (Accept proposal?) then (No)
        :Send revision request;
        |Sale|
        :Update proposal;
        :Resend proposal;
        |School|
    endif
repeat while (Proposal accepted?) is (No)
:Confirm proposal;

|Sale|
:Move booking to next stage;
stop
@enduml
```

---

## Workflow 2 â€“ Pre-tour Preparation

### Objective

Prepare student roster, parent data, face recognition data, vehicles, personnel and itinerary before departure day.

### Actors

- School
- Parent
- Teacher
- Operator
- System

```plantuml
@startuml
title WF2 - Pre-tour Preparation

|School|
start
:Upload student roster;
:Update teacher assignments;

|System|
:Validate roster data;
if (Data valid?) then (No)
    :Notify data error;
    |School|
    :Fix and re-upload;
    |System|
    :Confirm data valid;
else (Yes)
endif
:Send parent account linking invitation;

|Parent|
:Log in to system;
:Link account to student;
:View itinerary and checkpoints;
:Confirm media authorization;

fork
    |Teacher|
    :Collect student face data;
fork again
    |Parent|
    :Submit additional face data of child;
end fork

|System|
:Validate face data quality;

|Operator|
:Plan tour operations;
:Assign tour guide;
:Assign teachers and student groups;
:Assign vehicles and drivers;
:Assign GPS devices;
:Finalize checkpoints and itinerary;
:Confirm tour ready for departure;
stop
@enduml
```

---

## Workflow 3 â€“ Tour Operation & Attendance

### Objective

Start the tour, hand over students, perform face attendance combined with manual headcount, and handle missing student cases.

### Actors

- Teacher
- Tour Guide
- System
- Operator

```plantuml
@startuml
title WF3 - Tour Operation & Attendance

|Teacher|
start
:Gather students;
:Hand over student list to tour guide;

|TourGuide|
:Receive students and list;
:Check GPS devices;
:Start tour;
:Perform Face Attendance;
:Perform manual headcount;

|System|
:Cross-check attendance results;
if (Headcount matched?) then (Yes)
    :Record attendance success;
    |TourGuide|
    :Allow group to proceed;
else (No)
    :Trigger Missing Student Escalation;
    :Send Critical alert;

    |Operator|
    :Receive alert;
    :Coordinate to check list and location;

    |TourGuide|
    :Search and verify student;
    if (Student found?) then (Yes)
        :Update safe status;
        |System|
        :Close alert;
        |TourGuide|
        :Allow group to continue;
    else (No)
        :Activate emergency procedure;
        |Operator|
        :Contact all relevant parties;
        stop
    endif
endif

|TourGuide|
:Update departure checkpoint;
stop
@enduml
```

---

## Workflow 4 â€“ Safety Monitoring & Incident

### Objective

Monitor the group in real-time, update checkpoints, manage incidents, send notifications and share media with proper authorization.

### Actors

- Tour Guide
- System
- Operator
- Parent

```plantuml
@startuml
title WF4 - Safety Monitoring & Incident

|TourGuide|
start
:Perform activities and movement;
:Update checkpoint;

fork
    |System|
    :Receive GPS data from vehicles and devices;
    :Update real-time location;

    |Parent|
    :Track location and tour progress;
fork again
    |TourGuide|
    :Supervise students during activities;
    if (Incident occurred?) then (Yes)
        :Create Incident Report;
        :Attach photos and description;
        :Record initial medical status;

        |System|
        :Classify incident severity;
        :Send notification to operator;

        |Operator|
        :Receive and assess incident;
        if (Serious incident?) then (Yes)
            :Activate emergency procedure;
            :Contact school and parents;
        else (No)
            :Guide on-site handling;
        endif

        |Parent|
        :Receive incident notification;
        :Track resolution status;

        |TourGuide|
        :Update resolution result;
    else (No)
    endif
end fork

|TourGuide|
:Upload activity media;

|System|
:Check Media Authorization;
:Display only authorized media;

|Parent|
:View permitted media;
stop
@enduml
```

---

## Workflow 5 â€“ Tour Closing & Evaluation

### Objective

Close the tour, hand back students, retrieve devices, shut down tracking data, generate reports and collect feedback.

### Actors

- Tour Guide
- Teacher
- School
- Parent
- Operator
- System

```plantuml
@startuml
title WF5 - Tour Closing & Evaluation

|TourGuide|
start
:Perform final attendance;
:Confirm all students present;

|Teacher|
:Receive student handover;
:Confirm handover completed;

|TourGuide|
:Confirm End Tour;
:Return GPS devices;

|Operator|
:Verify and confirm device retrieval;

|System|
:Stop real-time GPS data stream;
:Close tour status;
:Aggregate operation data;

|Operator|
:Extract tour report;
:Summarize checkpoints, attendance and incidents;
:Archive media per retention policy;

fork
    |School|
    :View summary report;
    :Submit tour quality feedback;
fork again
    |Parent|
    :Review archived media;
    :Submit rating and feedback;
end fork

|System|
:Aggregate all feedback;
:Complete tour lifecycle;
stop
@enduml
```

---

## Workflow Dependency Chain

```plantuml
@startuml
title KTBMS - Workflow Dependency Chain

start
:WF1 - Booking & Proposal;
:WF2 - Pre-tour Preparation;
:WF3 - Tour Operation & Attendance;
:WF4 - Safety Monitoring & Incident;
:WF5 - Tour Closing & Evaluation;
stop
@enduml
```

## Notes for Report

- Each workflow should be placed in a dedicated section.
- **WF3** and **WF4** are the core workflows to highlight during presentation.
- WF3 emphasizes Face Attendance and Missing Student Escalation.
- WF4 emphasizes GPS Tracking, Incident Management, Notifications, and Media Authorization.
- Each PlantUML block can be exported as PNG or SVG for inclusion in documentation.
