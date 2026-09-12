# Use Case Specifications — UC-058 … UC-076

Business specifications written from the implemented VentourKid behaviour. Field tables use natural language only.

**Scope:** attendance history and food-allergy alerts; live tracking and safety; incidents; tour media; in-app notifications.

**Actors:** Tour Guide · Teacher · Tour Operator Staff · Tour Manager · School Representative · Parent · System Admin · User.

**Secondary systems:** Map4D · Amazon S3.

---

### UC-058 View attendance history

| UC ID and Name | UC-058 View attendance history |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide / Teacher / Tour Operator Staff | Secondary Actors | School Representative |
| Trigger | Staff need to review which students were present or absent at the stops of a tour. |  |  |
| Description | The actor views the attendance history of a tour: each activity, each attendance session, and each student’s result. Tour Guides and Teachers open it from the itinerary on the phone. Tour Operator Staff (and Tour Manager or System Admin when allowed) view it on the computer, grouped into running, upcoming, and completed tours. A School Representative may view history but cannot change marks. Senior operations staff may view tours they do not personally lead, except cancelled tours. |  |  |
| Preconditions | PRE-1. The actor is signed in with a role that may view attendance.<br>PRE-2. On the phone, only Tour Guide and Teacher can open history; on the computer, attendance operation permission is required.<br>PRE-3. Tour Guide / Teacher must be assigned to a tour that is active, in preparation, or recently completed. Senior staff may view any non-cancelled tour. A School Representative sees only the school’s own tours.<br>PRE-4. The tour exists and has attendance data to display. |  |  |
| Postconditions | POST-1. The system does not write new data. The actor sees results grouped by activity, session, and student.<br>POST-2. Counts show present, absent (late is counted as absent), and not yet marked. If a student has several marks, the system prefers present, then absent, then the newest mark. |  |  |
| Normal Flow | Step 1. The actor opens attendance history from a stop on the itinerary (phone) or from the tour list (computer).<br>Step 2. The actor selects a tour. The system checks access and loads history for stops, sessions, and students.<br>Step 3. The system matches each session to the correct stop and vehicle.<br>Step 4. The actor filters by status, searches by name, or filters by vehicle, and sees how the mark was taken (face, manual, or while offline). |  |  |
| Alternative Flows | AF1. The tour has no sessions yet — the screen is empty and is not treated as an error.<br>AF2. Opened from one itinerary stop — only that stop is shown.<br>AF3. Senior operations staff view a tour they are not assigned to (not cancelled).<br>AF4. A School Representative can view; any attempt to change marks is refused. |  |  |
| Exceptions | E1. The actor is not signed in or has the wrong role — access is refused.<br>E2. The tour does not exist, the actor is not assigned, the tour is cancelled, or it is outside the viewing window — the system reports that no active tour was found.<br>E3. A system failure — an error is shown and retry is allowed; stored data is unchanged. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-01, BR-38, BR-41, BR-42, BR-57 |  |  |
| Other Information | Group: field attendance. Channels: phone (Tour Guide, Teacher) and computer (operations). Face-attendance consent is not required to view history. |  |  |
| Assumptions | Attendance sessions were opened and closed in earlier attendance use cases. |  |  |

---

### UC-059 View food-allergy alerts

| UC ID and Name | UC-059 View food-allergy alerts |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide / Teacher | Secondary Actors | Parent |
| Trigger | Before or during a meal, field staff need to know food allergies of students on their assigned vehicles. |  |  |
| Description | The actor views students who have a food-allergy note, limited to vehicles the actor is assigned to. The screen is opened from the Tour Guide dashboard on the phone. There is no dedicated computer screen for this. Tour Operator Staff or Tour Manager who open the same function see an empty list because they are not assigned as field vehicle staff. |  |  |
| Preconditions | PRE-1. The actor is signed in as Tour Guide or Teacher.<br>PRE-2. The actor is assigned to at least one vehicle on the tour (vehicle guide, or accompanying Teacher / homeroom teacher still active).<br>PRE-3. Students on those vehicles are still on the participating roster.<br>PRE-4. Health notes were entered before the tour. |  |  |
| Postconditions | POST-1. No data is written. The actor sees name, class, vehicle, severity, food allergies, diet limits, and any emergency note. Rows are ordered by vehicle, then severity, then name.<br>POST-2. No assigned vehicle or no allergy text — an empty screen, not an error. |  |  |
| Normal Flow | Step 1. Tour Guide / Teacher selects the assigned tour and opens food-allergy alerts.<br>Step 2. The system loads students on the actor’s vehicles and keeps only those with a food-allergy note.<br>Step 3. The screen groups by vehicle and highlights higher severity. |  |  |
| Alternative Flows | AF1. No allergic students — an empty-state message is shown.<br>AF2. The actor loses network and reloads — stored data is unchanged.<br>AF3. Locking the operation plan when meal-allergy confirmation is missing belongs to another process, not this use case. |  |  |
| Exceptions | E1. Wrong role — the screen cannot be opened.<br>E2. The actor is assigned to no vehicle — the list is empty.<br>E3. A system failure — an error is shown and retry is allowed. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent (on meal days) |  |  |
| Business Rules | BR-20, BR-22, BR-57, BR-84 |  |  |
| Other Information | Group: field attendance. Phone only. Health data is sensitive and scoped to assigned vehicles. Face-attendance consent is not required to view. |  |  |
| Assumptions | Medical notes already exist on the student roster. The actor is viewing their own vehicle. |  |  |

---

### UC-060 Monitor real-time location

| UC ID and Name | UC-060 Monitor real-time location |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff / Tour Manager | Secondary Actors | Map4D, Tour Guide |
| Trigger | Operations need to watch vehicles currently on tour on a map. |  |  |
| Description | The actor opens live tracking: the list of tours they may see, the current position of each Tour Guide’s phone on a vehicle, then continuous updates. Map4D draws markers and the path. A position is treated as live if it arrived within about one and a half minutes; older than that is lost signal; completed or cancelled tours show as ended. Parents or Teachers who see a map only see vehicles related to them and are not the primary actors of this use case. |  |  |
| Preconditions | PRE-1. The actor is signed in and allowed to view tracking.<br>PRE-2. At least one tour is in the actor’s scope.<br>PRE-3. A vehicle shows a map marker only after a Tour Guide is assigned.<br>PRE-4. The live update channel is available; otherwise the system refreshes on a timer. |  |  |
| Postconditions | POST-1. The actor sees positions, checkpoints, and open alerts. This screen does not create new coordinates.<br>POST-2. A manager may claim a tour from the tracking board if allowed.<br>POST-3. The map refreshes when a new position or alert arrives. |  |  |
| Normal Flow | Step 1. The actor opens tour tracking.<br>Step 2. The system loads the tour list and the current snapshot (Tour Guide phone coordinates, battery, freshness).<br>Step 3. The system opens the live update channel.<br>Step 4. The map draws vehicles and routes; alerts appear beside the map.<br>Step 5. When a new position or alert arrives, the screen updates. |  |  |
| Alternative Flows | AF1. The live channel fails — the computer polls positions on a timer.<br>AF2. A manager claims a tour from the tracking screen.<br>AF3. The tour is completed or cancelled — the marker shows ended.<br>AF4. No new coordinates for about one and a half minutes — the marker shows lost signal (related to UC-062). |  |  |
| Exceptions | E1. Not signed in or no view permission — access is refused.<br>E2. The tour is outside the actor’s scope — viewing is refused.<br>E3. The live session expires — the channel must be opened again.<br>E4. Claiming a tour that no longer exists — the system reports not found. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent (while tours are running) |  |  |
| Business Rules | BR-01, BR-47, BR-50, BR-126 |  |  |
| Other Information | Group: tracking. Map4D is used for display, not for collecting GPS. There is no per-student tracker; only the Tour Guide phone on the vehicle. |  |  |
| Assumptions | The Tour Guide is sending location (UC-061). |  |  |

---

### UC-061 Send location telemetry

| UC ID and Name | UC-061 Send location telemetry |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide | Secondary Actors | Tour Operator Staff / Tour Manager |
| Trigger | The Tour Guide app is open on an assigned vehicle and must send location so operations can monitor the tour. |  |  |
| Description | Sending location runs in the background; there is no separate “send GPS” button. The app reads the phone coordinates and sends them periodically (after enough movement, or as a keep-alive). Only a Tour Guide assigned to the vehicle may send. Low-accuracy coordinates are still accepted but marked as lower quality; missing coordinates are stored and not shown on the map. There is no separate device signature. If GPS is on but cannot lock, the Tour Guide may report a GPS gap so operations receive an alert. |  |  |
| Preconditions | PRE-1. The actor is signed in as Tour Guide.<br>PRE-2. The actor is assigned to a vehicle on a running tour.<br>PRE-3. The send is a position or a keep-alive; a position must include latitude and longitude.<br>PRE-4. The recorded time is not too far from the server clock and is not too old. |  |  |
| Postconditions | POST-1. The system stores a location record as accepted, degraded, or outlier.<br>POST-2. If accepted or degraded: the operations map updates; a lost-signal alert may be cleared; low battery may raise an alert; entering or leaving a stop area may raise a geofence alert. |  |  |
| Normal Flow | Step 1. The app keeps location running while the Tour Guide works the tour.<br>Step 2. The phone sends coordinates, accuracy, battery, and time.<br>Step 3. The system checks that the sender is the vehicle’s Tour Guide and stores the record.<br>Step 4. Operations watching the map (UC-060) see the marker move. |  |  |
| Alternative Flows | AF1. Several points are sent together after the phone comes back online.<br>AF2. A keep-alive has no coordinates — the guide still counts as live; the map does not jump.<br>AF3. Poor accuracy — still processed, marked as degraded.<br>AF4. A GPS-gap report creates an alert for UC-062. |  |  |
| Exceptions | E1. The actor is not a Tour Guide or is not assigned to the vehicle — sending is refused.<br>E2. Missing tour, missing coordinates, or invalid time — refused and not shown on the map.<br>E3. An outlier (no coordinates) is stored but not published to the map. |  |  |
| Priority | High |  |  |
| Frequency of Use | Continuous (while the tour is running) |  |  |
| Business Rules | BR-47, BR-52, BR-126 |  |  |
| Other Information | Group: tracking. One Tour Guide phone per vehicle is the only location source. |  |  |
| Assumptions | Location permission on the phone has been granted. |  |  |

---

### UC-062 Handle tracking alerts

| UC ID and Name | UC-062 Handle tracking alerts |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff / Tour Manager | Secondary Actors | Tour Guide |
| Trigger | The system has opened a tracking alert (lost GPS, low battery, geofence, or a manual GPS-gap report) and someone must handle it. |  |  |
| Description | Alerts are created by the system, not by a staff “create alert” form. The actor sees the list on the tracking screen, acknowledges the alert, then resolves it with a note. Tour Manager acknowledges; full resolve usually needs operations-approval rights. New alerts go to the in-app inbox of operations, managers, and the vehicle’s Tour Guide. Acknowledge does not push the map by itself; the screen reloads after acknowledge. |  |  |
| Preconditions | PRE-1. The actor is signed in and may view that tour.<br>PRE-2. An alert is open or acknowledged but not yet resolved.<br>PRE-3. A lost-GPS alert is raised when the tour is in progress, a Tour Guide is assigned, and no new position arrives for about one and a half minutes. |  |  |
| Postconditions | POST-1. After acknowledge: the alert is known, with a note.<br>POST-2. After resolve: the alert is closed and the map updates.<br>POST-3. Alerts of the same type on the same vehicle are merged (latest occurrence). A recently resolved lost-GPS alert may reopen quietly within about fifteen minutes without a new notification. |  |  |
| Normal Flow | Step 1. The system opens or refreshes an alert; related people are notified.<br>Step 2. The actor sees the alert on the tracking screen.<br>Step 3. The actor acknowledges it.<br>Step 4. The actor resolves it with a handling note.<br>Step 5. The list and map no longer show that alert. |  |  |
| Alternative Flows | AF1. Resolve directly from open, skipping acknowledge.<br>AF2. A valid new position automatically closes a lost-GPS alert.<br>AF3. A Tour Guide may acknowledge from the phone when allowed. |  |  |
| Exceptions | E1. The alert no longer exists — not found is reported.<br>E2. Insufficient rights to resolve — refused.<br>E3. The live channel is down — the actor can still handle alerts from the list. |  |  |
| Priority | High |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-47, BR-53, BR-126 |  |  |
| Other Information | Group: tracking. Distinct from student incidents (UC-063 onward). Alerts describe the phone or vehicle, not a student wearable. |  |  |
| Assumptions | The location source is the Tour Guide’s phone. |  |  |

---

### UC-063 Report incident

| UC ID and Name | UC-063 Report incident |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide / Teacher | Secondary Actors | Amazon S3, Tour Manager / Tour Operator Staff / School Representative / Parent |
| Trigger | An incident occurs on the tour (medical, behaviour, injury, delay, property damage, or other) and must be recorded, optionally with photos. |  |  |
| Description | The actor creates an incident report on the phone: type, severity (low / medium / high), title, time, description, location, and related students. This form is not used for a missing student — that is UC-065. Evidence photos, if any, are stored in the file store and attached. The report starts open. After save, the system notifies operations, Tour Manager, assigned Tour Guides / Teachers, the School Representative, and parents of related students. |  |  |
| Preconditions | PRE-1. The actor is signed in and is on the tour (or may manage incidents).<br>PRE-2. The tour is still active and not completed.<br>PRE-3. Type (not missing student), severity, title, and time of occurrence are provided. |  |  |
| Postconditions | POST-1. An incident report exists in open status.<br>POST-2. Evidence photos, if any, are stored and linked.<br>POST-3. Related people receive in-app and email notices. Reports are not deleted; they only change status later. |  |  |
| Normal Flow | Step 1. The actor opens create-incident on the assigned tour.<br>Step 2. The actor enters type, severity, title, time, location, and related students, and may pick photos.<br>Step 3. The system stores photos if any, creates an open report, and sends notices.<br>Step 4. The actor is taken to the new report detail. |  |  |
| Alternative Flows | AF1. Photos may be attached later, unless the report has already been archived after the tour.<br>AF2. Create while offline, then sync when online.<br>AF3. Choosing the missing-student path goes to UC-065; that type is not allowed on this form.<br>AF4. Field staff may later mark the report resolved with a note (not the main management path). |  |  |
| Exceptions | E1. The actor is not on the tour, or the tour is already completed — refused.<br>E2. The file is not an image, or upload fails — an error is shown; the report is not created if the send did not finish.<br>E3. Choosing missing-student on the normal form — the system requires the dedicated flow. |  |  |
| Priority | High |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-44, BR-45, BR-46, BR-61, BR-67 |  |  |
| Other Information | Group: safety. Evidence photos are optional. |  |  |
| Assumptions | The actor is assigned to the tour. |  |  |

---

### UC-064 Manage & resolve incidents

| UC ID and Name | UC-064 Manage & resolve incidents |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager / Tour Operator Staff | Secondary Actors | Tour Guide / Teacher, School Representative |
| Trigger | An open (or escalated) incident needs acknowledgement, optional severity increase, then a resolution note. |  |  |
| Description | The actor works on the computer: the incident list (all tours or one tour), opens detail, acknowledges, may raise severity with a reason, then closes with a sufficiently long resolution note. An incident still in newly opened status cannot be closed — it must be acknowledged first. The system may raise severity automatically if the incident stays unacknowledged for about half an hour. Archiving after the tour is part of tour closing, not a staff button. In-app notices currently fire when an incident is created or a student is missing, not when it is acknowledged or closed. |  |  |
| Preconditions | PRE-1. The actor is signed in with rights to view and handle incidents.<br>PRE-2. The report exists.<br>PRE-3. To close: it is acknowledged or escalated, and a resolution note is provided. |  |  |
| Postconditions | POST-1. Status, severity, and handler are updated. The report is not deleted.<br>POST-2. No inbox notice is sent on acknowledge or close in the current product. |  |  |
| Normal Flow | Step 1. The actor opens the incident list.<br>Step 2. The actor selects a report and reviews detail and evidence photos.<br>Step 3. The actor acknowledges it.<br>Step 4. If needed, the actor raises severity and records a reason.<br>Step 5. The actor closes the incident with a resolution note. |  |  |
| Alternative Flows | AF1. Leaving an incident unacknowledged too long causes an automatic one-step escalation.<br>AF2. Filter by tour or status.<br>AF3. Field staff mark resolved from the phone (a separate path). |  |  |
| Exceptions | E1. Acknowledge in an invalid status — refused.<br>E2. Close while still newly open — acknowledge is required first.<br>E3. Escalate without a higher severity — refused.<br>E4. The incident is already closed or not found. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent (while tours are running) |  |  |
| Business Rules | BR-45, BR-46, BR-101, BR-102 |  |  |
| Other Information | Group: safety. Highest severity is reserved for a missing student and for automatic escalation. School Representatives only view (UC-067). |  |  |
| Assumptions | The incident was created in UC-063 or UC-065. |  |  |

---

### UC-065 Raise missing-student alert

| UC ID and Name | UC-065 Raise missing-student alert |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide / Teacher | Secondary Actors | Parent, Tour Manager / Tour Operator Staff |
| Trigger | A student cannot be accounted for and the missing-student procedure must run. |  |  |
| Description | The actor uses a dedicated emergency flow on the phone: select the student, review context (vehicle, last attendance, checkpoints, Tour Guide phone location — not student GPS), enter last-seen place and a witness, then submit. The system always creates an open missing-student incident at the highest severity. Notices go to that student’s parents and to field / operations staff. A normal incident notice is not sent as well. The actor may then open the search map (UC-066). |  |  |
| Preconditions | PRE-1. The actor is signed in and is on the tour.<br>PRE-2. Last-seen description and witness name are required.<br>PRE-3. The student is on the tour roster. |  |  |
| Postconditions | POST-1. An open missing-student incident exists at highest severity, with a context snapshot taken at report time.<br>POST-2. Parents and staff receive an urgent notice.<br>POST-3. The snapshot includes vehicle, last attendance, checkpoints, Tour Guide phone location, and reporter location if provided — not a student path. |  |  |
| Normal Flow | Step 1. The actor opens missing-student report on the tour.<br>Step 2. The system suggests students and shows context when one is selected.<br>Step 3. The actor completes the procedure (last seen, witness, whether school / parents were called) and submits.<br>Step 4. The system stores the incident and sends urgent notices.<br>Step 5. The actor opens detail and may continue to UC-066. |  |  |
| Alternative Flows | AF1. Creating this type on the normal incident form — the system requires this flow.<br>AF2. Create while offline, then sync later.<br>AF3. Reporter coordinates from the phone may be attached as a reference point only. |  |  |
| Exceptions | E1. Missing last-seen place or witness — submit is refused.<br>E2. The actor is not on the tour, or the tour is not found — refused.<br>E3. Not signed in — refused. |  |  |
| Priority | High |  |  |
| Frequency of Use | Rare (emergency) |  |  |
| Business Rules | BR-43, BR-44, BR-101, BR-126 |  |  |
| Other Information | Group: safety. No student wearable GPS. UC-066 is an optional next step. |  |  |
| Assumptions | There is no per-student GPS. |  |  |

---

### UC-066 Search missing student on map

| UC ID and Name | UC-066 Search missing student on map |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide / Teacher | Secondary Actors | Map4D, Tour Manager / Tour Operator Staff |
| Trigger | A missing-student incident has been raised and a reference map is needed to coordinate the search. |  |  |
| Description | This use case extends UC-065. The actor opens a map on the phone showing the Tour Guide phone at report time, checkpoints (drop-off preferred), and the reporter location. It is a reference map from the snapshot taken at report time, not a live path of the student. A School Representative viewing incident detail cannot open the search map. After the incident is resolved or archived, field staff can no longer open this map. There is no dedicated search-map screen on the computer. |  |  |
| Preconditions | PRE-1. A missing-student incident exists with a context snapshot.<br>PRE-2. The actor is assigned field staff, or operations / manager / admin, and the incident is not yet resolved.<br>PRE-3. The phone map is available. |  |  |
| Postconditions | POST-1. No new data is written. The actor sees reference markers.<br>POST-2. No student GPS path is shown. |  |  |
| Normal Flow | Step 1. From incident detail, the actor chooses to open the map (checkpoint / reporter).<br>Step 2. The system loads the snapshot stored at report time.<br>Step 3. The map shows the Tour Guide point, checkpoint, and reporter. |  |  |
| Alternative Flows | AF1. The map is never opened — UC-065 is still complete.<br>AF2. A School Representative sees a summary only, without the map.<br>AF3. The incident is already resolved — the field search map is refused. |  |  |
| Exceptions | E1. No remaining right to view context, or the incident is closed — refused.<br>E2. The incident is not found. |  |  |
| Priority | High |  |  |
| Frequency of Use | Rare (after UC-065) |  |  |
| Business Rules | BR-43, BR-50, BR-126 |  |  |
| Other Information | Group: safety. Relationship: extends UC-065. |  |  |
| Assumptions | The context snapshot was stored when the missing-student alert was raised. |  |  |

---

### UC-067 View school incidents

| UC ID and Name | UC-067 View school incidents |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | Tour Guide / Teacher |
| Trigger | The school needs to see incidents reported on its tours. |  |  |
| Description | The actor views the incident list on the computer, limited to the school’s own tours. View only: no acknowledge, escalate, or close. Detail does not show reporter coordinates or the missing-student search map. A notice for a new incident leads to this screen. |  |  |
| Preconditions | PRE-1. The actor is signed in as School Representative and may view incidents.<br>PRE-2. The school identity can be resolved.<br>PRE-3. The selected tour belongs to that school. |  |  |
| Postconditions | POST-1. No data is written. The actor sees the list and summary chips on the list (open, critical, escalated). This is not the Tour Manager statistics screen. |  |  |
| Normal Flow | Step 1. The actor opens incidents from the school dashboard or from a notice.<br>Step 2. The actor may pick one of the school’s tours.<br>Step 3. The system shows the school-scoped list.<br>Step 4. The actor opens read-only detail. |  |  |
| Alternative Flows | AF1. No incidents yet — empty screen.<br>AF2. Filter by status on the list.<br>AF3. Arrive from a new-incident notice. |  |  |
| Exceptions | E1. The school cannot be resolved, or the tour belongs to another school — refused.<br>E2. The sign-in session has expired. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-01, BR-03, BR-45 |  |  |
| Other Information | Group: safety. The school does not see reporter GPS and does not use the search map. |  |  |
| Assumptions | Incidents belong to tours the school booked. |  |  |

---

### UC-068 View incident statistics

| UC ID and Name | UC-068 View incident statistics |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Manager | Secondary Actors | Tour Operator Staff |
| Trigger | A summary of incidents by status, severity, type, and average handling time is needed. |  |  |
| Description | The actor opens the incident statistics page on the computer. The system counts all incidents (the page currently does not filter to one tour): totals by status, severity, and type, and average time from create to close. The screen shows total, highest-severity count, open count, and average hours to resolve. |  |  |
| Preconditions | PRE-1. The actor is signed in with rights to view and handle incidents.<br>PRE-2. The actor may open the statistics page. |  |  |
| Postconditions | POST-1. No data is written. Figures are computed from existing reports. |  |  |
| Normal Flow | Step 1. The actor opens statistics from incident management.<br>Step 2. The system computes the figures.<br>Step 3. The actor reviews the cards and charts. |  |  |
| Alternative Flows | AF1. A single-tour filter is possible if chosen (the page currently loads all tours).<br>AF2. No incidents yet — figures are zero. |  |  |
| Exceptions | E1. Insufficient rights — the page cannot be opened.<br>E2. A system failure — an error is shown and retry is allowed. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-01, BR-45 |  |  |
| Other Information | Group: safety. Average time only includes incidents that have a resolution time. |  |  |
| Assumptions | Closed incidents have a recorded resolution time. |  |  |

---

### UC-069 Upload tour media

| UC ID and Name | UC-069 Upload tour media |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Guide / Tour Operator Staff (catalogue) | Secondary Actors | Amazon S3, Parent / School Representative |
| Trigger | Staff want to publish tour photos or videos for the school and parents. |  |  |
| Description | The actor uploads photos or videos to the tour library. In the product, upload rights are given to Tour Guide, Teacher, Parent, and System Admin — Tour Operator Staff browse the library (UC-070) rather than upload from the staff gallery. Files are stored and **published immediately** (they do not wait in a review queue before appearing). A caption and an activity or stop may be attached. Upload is not allowed after the tour has completed. File size and type are limited. |  |  |
| Preconditions | PRE-1. The actor is signed in and allowed to upload media.<br>PRE-2. The tour exists and is not completed.<br>PRE-3. The file is not empty, is an allowed photo or video type, and is within the size limit. |  |  |
| Postconditions | POST-1. The file is in storage and appears at once on the tour’s published feed.<br>POST-2. An upload log is written; face detection may run on photos (not required for video). |  |  |
| Normal Flow | Step 1. The Tour Guide opens the tour feed on the phone and picks files, optionally adding a caption.<br>Step 2. The system checks rights, that the tour is still running, and file type and size.<br>Step 3. The file is stored and shown on the feed immediately.<br>Step 4. The actor sees the photo or video just published. |  |  |
| Alternative Flows | AF1. Several files are uploaded at once, within the count limit.<br>AF2. Tour Operator Staff without upload rights only browse (UC-070).<br>AF3. Other field-support screens may still allow upload for users who have the right. |  |  |
| Exceptions | E1. No upload right — refused.<br>E2. Empty file, wrong type, too large, or caption too long — not stored.<br>E3. The tour does not exist or is already completed — refused. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent (during the tour) |  |  |
| Business Rules | BR-61; BR-26, BR-58 (the catalogue still says parents wait for review — the system currently publishes on upload) |  |  |
| Other Information | Group: media. The review queue (UC-073) rarely receives new uploads. |  |  |
| Assumptions | The actor is on a tour that is not yet completed. |  |  |

---

### UC-070 Browse media library (staff)

| UC ID and Name | UC-070 Browse media library (staff) |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | Amazon S3, Tour Guide |
| Trigger | Operations need to view published photos and videos of a tour. |  |  |
| Description | The actor opens the staff media library on the computer, selects a tour, and views published photos and videos. The actor may filter photos or videos, open detail, and download. The screen is view-only, with no upload button. Only published items appear; drafts and hidden items do not. |  |  |
| Preconditions | PRE-1. The actor is signed in and allowed to view media.<br>PRE-2. The actor may view that tour. |  |  |
| Postconditions | POST-1. No data is written. The actor can browse the published library. |  |  |
| Normal Flow | Step 1. The actor opens tour photos from the dashboard.<br>Step 2. The actor selects a tour; the system shows published items.<br>Step 3. The actor opens an item or downloads the file. |  |  |
| Alternative Flows | AF1. No photos yet — empty library.<br>AF2. Tour Guide / Teacher view the same source on the phone. |  |  |
| Exceptions | E1. No right, or viewing an unpublished / hidden item — refused.<br>E2. The file cannot be downloaded. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-58, BR-61 |  |  |
| Other Information | Group: media. New files from UC-069 already appear because they are published on upload. |  |  |
| Assumptions | Someone has already uploaded media for the tour. |  |  |

---

### UC-071 View tour media (school)

| UC ID and Name | UC-071 View tour media (school) |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | School Representative | Secondary Actors | Amazon S3, Tour Guide |
| Trigger | The school wants to view photos and videos from its tour. |  |  |
| Description | The actor opens the school media library on the computer. Only tours of that school and only published items are shown. The actor may search by student on those tours. |  |  |
| Preconditions | PRE-1. The actor is signed in as School Representative.<br>PRE-2. The tour belongs to that school. |  |  |
| Postconditions | POST-1. No data is written. The actor can view published photos and videos. |  |  |
| Normal Flow | Step 1. The actor opens tour photos from the school dashboard.<br>Step 2. The system checks that the tour belongs to the school, then shows the published library.<br>Step 3. The actor views or downloads. |  |  |
| Alternative Flows | AF1. No media yet — empty.<br>AF2. Selecting another school’s tour — viewing is refused. |  |  |
| Exceptions | E1. The tour does not belong to the school — refused.<br>E2. Unpublished or hidden items are not shown. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-03, BR-58, BR-61 |  |  |
| Other Information | Group: media. |  |  |
| Assumptions | The school is the booking party for the tour. |  |  |

---

### UC-072 View media / newsfeed (parent)

| UC ID and Name | UC-072 View media / newsfeed (parent) |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | Parent | Secondary Actors | Amazon S3, Tour Guide |
| Trigger | A parent wants to see photos of the child’s tour and related news. |  |  |
| Description | The actor opens the newsfeed on the phone: published tour photos and videos plus public news. The parent may open a gallery linked to a linked child. The parent cannot search all other students; face-tagged photos appear only for their own child. The parent may like or comment on published photos. |  |  |
| Preconditions | PRE-1. The actor is signed in as Parent and may view media.<br>PRE-2. A parent–child link on the tour is required to open the child gallery.<br>PRE-3. Only published items are shown. |  |  |
| Postconditions | POST-1. Viewing is read-only. Like or comment writes additional data. |  |  |
| Normal Flow | Step 1. The parent opens the newsfeed or the tour library.<br>Step 2. The system loads published photos and public news; if viewing by child, it checks the parent–child link.<br>Step 3. The parent scrolls the feed. |  |  |
| Alternative Flows | AF1. No linked child or no photos — the media part of the feed is empty.<br>AF2. Like or comment on a published photo.<br>AF3. Filter to the child’s photos only. |  |  |
| Exceptions | E1. Opening another student’s gallery without a link — refused.<br>E2. Unpublished items are not shown. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-16, BR-26, BR-58, BR-61 |  |  |
| Other Information | Group: media. Because photos are published on upload, parents see new photos without waiting for a review step. |  |  |
| Assumptions | The parent has already linked the child. |  |  |

---

### UC-073 Moderate media

| UC ID and Name | UC-073 Moderate media |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | System Admin | Secondary Actors | Amazon S3, Tour Guide |
| Trigger | Pending items need a decision, or published photos that are no longer appropriate must be hidden or removed. |  |  |
| Description | The actor (and others granted moderate rights: Tour Manager, Tour Operator Staff, Tour Guide) opens the review queue. New uploads no longer enter the queue because they are published on upload. For leftover pending items, the moderator approves or rejects; the uploader is notified. For items already public, the actor may hide them or delete them under the retention policy (file removed from storage). |  |  |
| Preconditions | PRE-1. The actor is signed in with moderate rights (hide) or data-retention rights (delete).<br>PRE-2. For classic review: the item is still pending. |  |  |
| Postconditions | POST-1. Approve shows the item on the feed; reject keeps it off the feed.<br>POST-2. Hide removes it from the feed; policy delete removes the file.<br>POST-3. The uploader is notified of approve or reject. |  |  |
| Normal Flow | Step 1. The actor opens the review queue.<br>Step 2. The system lists leftover pending items (usually few after publish-on-upload).<br>Step 3. The actor approves or rejects.<br>Step 4. For already published photos, the actor may hide or delete by policy. |  |  |
| Alternative Flows | AF1. The queue is empty — hide or delete is used for published photos.<br>AF2. Retry face processing on a failed photo.<br>AF3. Not only System Admin: Tour Manager, Tour Operator Staff, and Tour Guide may moderate if granted. |  |  |
| Exceptions | E1. Reviewing an item that is no longer pending — refused.<br>E2. Delete without retention rights, or media linked to an incident that cannot be deleted. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-26, BR-58, BR-60, BR-61 |  |  |
| Other Information | Group: media. Distinct from raw file-store administration (UC-074). |  |  |
| Assumptions | Hide and delete are the main controls now that photos are published on upload. |  |  |

---

### UC-074 Administer media library

| UC ID and Name | UC-074 Administer media library |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | System Admin | Secondary Actors | Amazon S3, Tour Guide |
| Trigger | Files in storage (tour-photo folders, article-photo folders, and similar) need to be managed outside the tour feed. |  |  |
| Description | The actor opens media administration: list files by folder, upload, rename, get a time-limited download link, or delete from storage. The actor may also edit a feed item’s caption or stop if allowed. This is not the review queue. |  |  |
| Preconditions | PRE-1. The actor is signed in as System Admin with media-library rights.<br>PRE-2. For rename or delete: the source file exists; the new name does not clash unless overwrite is allowed. |  |  |
| Postconditions | POST-1. The file in storage is created, renamed, or deleted; an audit entry is written.<br>POST-2. Editing a feed caption does not necessarily move the file. |  |  |
| Normal Flow | Step 1. The administrator opens the library and chooses a folder (tour photos, article photos, and similar).<br>Step 2. The system lists files.<br>Step 3. The actor uploads, renames, or deletes.<br>Step 4. The actor may take a temporary download link. |  |  |
| Alternative Flows | AF1. Several files are uploaded at once, within the limit.<br>AF2. Only the caption or stop of a feed item is edited. |  |  |
| Exceptions | E1. Not an administrator — refused.<br>E2. Source file not found, new name already exists, or the storage operation fails. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-61, BR-60, BR-01 |  |  |
| Other Information | Group: media. Deleting a storage file may leave a feed item without a file if the record is not deleted as well. |  |  |
| Assumptions | File storage is already configured. |  |  |

---

### UC-075 View notifications

| UC ID and Name | UC-075 View notifications |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | The user opens the inbox or bell to read in-app notices. |  |  |
| Description | Every signed-in account views its own inbox: all, unread, activity, or safety. An unread count appears on the bell. Opening a notice goes to the related work (incident, tracking, media, and similar) and marks it read. All notices may be marked read at once. |  |  |
| Preconditions | PRE-1. The actor is signed in.<br>PRE-2. The inbox may be empty. |  |  |
| Postconditions | POST-1. Viewing the list does not change data.<br>POST-2. Marking read reduces the unread count (and updates the bell if the live channel in UC-076 is open). |  |  |
| Normal Flow | Step 1. The user opens the bell or the notifications page.<br>Step 2. The system shows the list and the unread count.<br>Step 3. The user opens an item and is taken to the related work.<br>Step 4. That item is marked read. |  |  |
| Alternative Flows | AF1. Filter unread, activity, or safety.<br>AF2. Mark all as read.<br>AF3. Empty inbox. |  |  |
| Exceptions | E1. The session has expired — the user must sign in again.<br>E2. Marking a notice that is not the user’s — refused. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-01, BR-53 |  |  |
| Other Information | Group: notifications. Registering a device for push belongs to another use case. |  |  |
| Assumptions | Other areas (incidents, tracking, media, booking, and similar) have already created notices. |  |  |

---

### UC-076 Receive real-time notifications (SSE)

| UC ID and Name | UC-076 Receive real-time notifications (SSE) |  |  |
|---|---|---|---|
| Created By | DuyHV | Date Created | 05/06/2026 |
| Primary Actor | User | Secondary Actors | None |
| Trigger | The app is open and new notices must appear without the user refreshing the inbox. |  |  |
| Description | After sign-in, the app keeps a live channel. When a notice arrives for the account, the bell and unread count update at once. When the user marks items read (UC-075), the unread count on this channel also drops. If the channel drops, the inbox (UC-075) remains the source of truth after reopen. Operating-system push is a different use case. |  |  |
| Preconditions | PRE-1. The user is signed in and the live channel is enabled.<br>PRE-2. The app is in the foreground.<br>PRE-3. The network does not block continuous updates. |  |  |
| Postconditions | POST-1. The user stays on the channel until the app is closed or the hold time ends.<br>POST-2. A new notice updates the bell; marking read reduces the count.<br>POST-3. No extra record is created beyond the notice already written by another area. |  |  |
| Normal Flow | Step 1. After sign-in, the app opens the live channel.<br>Step 2. The system sends the current unread count.<br>Step 3. When a new notice arrives, the bell updates.<br>Step 4. The user may open the inbox (UC-075) to read the full item. |  |  |
| Alternative Flows | AF1. The live channel is off — only the inbox is used and must be refreshed manually.<br>AF2. Connection is lost — the app reconnects; events during the gap may be missed and the inbox fills them in.<br>AF3. The server sends keep-alive so the connection is not closed while idle. |  |  |
| Exceptions | E1. Sign-in has expired — the user must sign in and open the channel again.<br>E2. Server or network overload — the channel does not open; the inbox can still be read. |  |  |
| Priority | High |  |  |
| Frequency of Use | Continuous (while the app is open) |  |  |
| Business Rules | BR-53 |  |  |
| Other Information | Group: notifications. There is no guaranteed SMS fallback. |  |  |
| Assumptions | The user still has a valid session. UC-075 is used to catch up after the channel drops. |  |  |

---

## Diagrams

Class / state / sequence PlantUML and images are under `use-case-diagrams/uc-058-076/`. Image names include the use-case ID and name. Those diagrams keep system component names; **the specification tables above use business language only**.
