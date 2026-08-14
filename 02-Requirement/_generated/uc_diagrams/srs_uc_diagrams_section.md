### **2.3 Use Cases Diagrams (유스케이스 다이어그램)** {#2.3-use-cases-diagrams-(유스케이스-다이어그램)}

Actor inheritance: **User** specializes **Guest**; specialized roles specialize **User**.
Role use-case diagrams follow the sample format (system boundary **VentourKids**,
`<<extends>>`, secondary actors) and are maintained as **PlantUML source** (no auto PNG).

#### Context diagrams

![VentourKids Web Context Diagram](_generated/uc_diagrams/png/context_web.png)

**Figure 1.1.1 VentourKids-Web Context Diagram**

![VentourKids Mobile Context Diagram](_generated/uc_diagrams/png/context_mobile.png)

**Figure 1.1.2 VentourKids-App Context Diagram**

#### Actor generalization

![Actor Generalization](_generated/uc_diagrams/png/actor_generalization.png)

**Figure 2.1.1 Generalization – Specialization**

#### Use case diagrams by role (PlantUML)

**Figure 2.1.2 — Guest Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_guest.puml`](_generated/uc_diagrams/puml/uc_guest.puml)

```plantuml
@startuml
title Figure 2.1.2 — Guest Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "Guest" as Guest
actor "Google OAuth" as Google_OAuth

rectangle "VentourKids" {
  usecase "Browse Public\nWebsite" as browse
  usecase "UC-106 View\nPublic Blog Post" as blog
  usecase "UC-10 Search\nPublic Schools" as schools
  usecase "UC-108 Get App\nDistribution Config" as appcfg
  usecase "Authenticate" as auth
  usecase "UC-02 Register" as register
  usecase "UC-01 Login" as login
}

Guest --> browse
Guest --> auth
blog ..> browse : <<extends>>
schools ..> browse : <<extends>>
appcfg ..> browse : <<extends>>
register ..> auth : <<extends>>
login ..> auth : <<extends>>
Google_OAuth --> login
@enduml
```

_Catalog UCs:_ UC-02, UC-10, UC-106, UC-108

**Figure 2.1.2b — User Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_user.puml`](_generated/uc_diagrams/puml/uc_user.puml)

```plantuml
@startuml
title Figure 2.1.2b — User Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "Guest" as Guest
actor "User" as User
User --|> Guest
actor "Google OAuth" as Google_OAuth
actor "FCM" as FCM

rectangle "VentourKids" {
  usecase "Session Management" as auth
  usecase "UC-01 Login" as login
  usecase "UC-03 Google Login" as google
  usecase "UC-04 Refresh Session" as refresh
  usecase "UC-05 Logout" as logout
  usecase "UC-06 Reset Password" as reset
  usecase "UC-07 Update Profile" as profile
  usecase "UC-08 Request\nAnonymization" as anon
  usecase "Notifications" as noti
  usecase "UC-67 List\nNotifications" as list_noti
  usecase "UC-68 Mark\nNotification Read" as read_noti
  usecase "UC-105 Register\nDevice Token" as fcm
  usecase "UC-71 AI Chat Query" as ai
}

User --> auth
User --> profile
User --> noti
User --> ai
login ..> auth : <<extends>>
google ..> login : <<extends>>
refresh ..> auth : <<extends>>
logout ..> auth : <<extends>>
reset ..> login : <<extends>>
anon ..> profile : <<extends>>
list_noti ..> noti : <<extends>>
read_noti ..> list_noti : <<extends>>
fcm ..> noti : <<extends>>
Google_OAuth --> google
FCM --> fcm
FCM --> noti
@enduml
```

_Catalog UCs:_ UC-01, UC-03, UC-04, UC-05, UC-06, UC-07, UC-08, UC-67, UC-68, UC-71, UC-105

**Figure 2.1.7 — Admin Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_admin.puml`](_generated/uc_diagrams/puml/uc_admin.puml)

```plantuml
@startuml
title Figure 2.1.7 — Admin Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "User" as User
actor "Admin" as Admin
Admin --|> User
actor "Amazon S3" as Amazon_S3
actor "Elasticsearch" as Elasticsearch

rectangle "VentourKids" {
  usecase "Manage Accounts\n& RBAC" as accounts
  usecase "UC-81 Create\nStaff Account" as staff
  usecase "UC-82 Update\nRole Permissions" as roles
  usecase "UC-90 Manage\nManaged School" as schools
  usecase "Manage Public\nCatalog / CMS" as catalog
  usecase "UC-69 Publish\nBlog Post" as blog
  usecase "UC-74 Publish\nTour Package" as package
  usecase "UC-75 Manage\nDestination" as dest
  usecase "UC-76 Manage\nActivity Template" as activity
  usecase "UC-107 Configure\nContact Site" as contact
  usecase "System Policies\n& Retention" as policies
  usecase "UC-09 Approve\nAnonymization" as anon
  usecase "UC-111 Post-tour\nRetention Job" as retention
  usecase "UC-72 Manage AI\nKnowledge Base" as ai
  usecase "UC-86 Register\nGPS Device" as gps
  usecase "UC-87/88 Manage\nTransport / Vehicles" as transport
  usecase "UC-89 Register\nTour Guide" as guides
  usecase "UC-114 Assign\nOperation Plan" as assign
}

Admin --> accounts
Admin --> catalog
Admin --> policies
staff ..> accounts : <<extends>>
roles ..> accounts : <<extends>>
schools ..> accounts : <<extends>>
blog ..> catalog : <<extends>>
package ..> catalog : <<extends>>
dest ..> catalog : <<extends>>
activity ..> catalog : <<extends>>
contact ..> catalog : <<extends>>
anon ..> policies : <<extends>>
retention ..> policies : <<extends>>
ai ..> policies : <<extends>>
gps ..> accounts : <<extends>>
transport ..> accounts : <<extends>>
guides ..> accounts : <<extends>>
assign ..> accounts : <<extends>>
Amazon_S3 --> blog
Amazon_S3 --> package
Elasticsearch --> catalog
@enduml
```

_Catalog UCs:_ UC-09, UC-69, UC-72, UC-74, UC-75, UC-76, UC-81, UC-82, UC-86, UC-87, UC-88, UC-89, UC-90, UC-107, UC-114

**Figure 2.1.4 — Sales Staff Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_sales_staff.puml`](_generated/uc_diagrams/puml/uc_sales_staff.puml)

```plantuml
@startuml
title Figure 2.1.4 — Sales Staff Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "User" as User
actor "Sales Staff" as Sales_Staff
Sales_Staff --|> User
actor "VietOCR" as VietOCR
actor "Amazon S3" as Amazon_S3

rectangle "VentourKids" {
  usecase "Manage Booking\nQueue" as queue
  usecase "UC-13 Create\nOffline Booking" as offline
  usecase "UC-14 Claim\nBooking" as claim
  usecase "UC-15 Decline\nBooking" as decline
  usecase "UC-17 Create\nProposal Version" as proposal
  usecase "UC-20 Create\nContract" as contract
  usecase "UC-21 Upload\nSigned Contract" as upload
  usecase "UC-22 Extract\nContract Amounts" as ocr
  usecase "UC-91 Confirm\nContract Amounts" as confirm
  usecase "UC-92 Submit\nContract for Review" as submit
  usecase "Manage Catalog\n(Destinations/Packages)" as catalog
  usecase "UC-73 View\nSales Analytics" as analytics
}

Sales_Staff --> queue
Sales_Staff --> catalog
offline ..> queue : <<extends>>
claim ..> queue : <<extends>>
decline ..> claim : <<extends>>
proposal ..> claim : <<extends>>
contract ..> proposal : <<extends>>
upload ..> contract : <<extends>>
ocr ..> upload : <<extends>>
confirm ..> ocr : <<extends>>
submit ..> confirm : <<extends>>
analytics ..> queue : <<extends>>
VietOCR --> ocr
Amazon_S3 --> upload
@enduml
```

_Catalog UCs:_ UC-14, UC-15, UC-17, UC-20, UC-21, UC-22, UC-91, UC-92

**Figure 2.1.3 — School Representative Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_school_representative.puml`](_generated/uc_diagrams/puml/uc_school_representative.puml)

```plantuml
@startuml
title Figure 2.1.3 — School Representative Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "User" as User
actor "School Representative" as School_Representative
School_Representative --|> User
actor "Amazon S3" as Amazon_S3
actor "FCM" as FCM

rectangle "VentourKids" {
  usecase "UC-11/12 School\nRegistration / Verify" as reg
  usecase "UC-13 Create\nBooking" as booking
  usecase "UC-16 Cancel\nBooking" as cancel
  usecase "UC-93 Record\nBooking Rejection" as reject_book
  usecase "UC-18 Accept\nBooking Version" as accept
  usecase "UC-19 Reject\nBooking Version" as reject_ver
  usecase "Manage Student\nRoster" as roster
  usecase "UC-24 Import\nRoster Spreadsheet" as import
  usecase "UC-25 Add\nRoster Student" as add_stu
  usecase "UC-26 Update\nMedical Info" as medical
  usecase "UC-27 Manage\nAccompanying Staff" as accompany
  usecase "UC-29 Dispatch\nConsent Package" as consent
  usecase "UC-42 Dispatch\nParent Invitations" as invite
  usecase "Review Operation\nPlan" as plan
  usecase "UC-99 Submit\nTour Feedback" as feedback
}

School_Representative --> booking
School_Representative --> roster
School_Representative --> plan
cancel ..> booking : <<extends>>
reject_book ..> booking : <<extends>>
accept ..> booking : <<extends>>
reject_ver ..> accept : <<extends>>
import ..> roster : <<extends>>
add_stu ..> roster : <<extends>>
medical ..> add_stu : <<extends>>
accompany ..> roster : <<extends>>
consent ..> roster : <<extends>>
invite ..> consent : <<extends>>
feedback ..> plan : <<extends>>
Amazon_S3 --> import
FCM --> invite
FCM --> consent
@enduml
```

_Catalog UCs:_ UC-11, UC-12, UC-13, UC-16, UC-18, UC-19, UC-24, UC-25, UC-26, UC-27, UC-29, UC-42, UC-46, UC-93, UC-99

**Figure 2.1.6 — Tour Manager Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_tour_manager.puml`](_generated/uc_diagrams/puml/uc_tour_manager.puml)

```plantuml
@startuml
title Figure 2.1.6 — Tour Manager Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "User" as User
actor "Tour Manager" as Tour_Manager
Tour_Manager --|> User
actor "Amazon S3" as Amazon_S3
actor "LiveKit" as LiveKit

rectangle "VentourKids" {
  usecase "Review Operation\nPlans" as review
  usecase "UC-34 Review\nOperation Plan" as review_plan
  usecase "UC-35 Lock Plan\nto READY" as lock
  usecase "UC-23 Finalize\nContract" as finalize
  usecase "UC-84 Verify\nInsurance" as insurance
  usecase "Manage Incidents" as incidents
  usecase "UC-66 Escalate /\nResolve Incident" as escalate
  usecase "UC-60 Moderate\nTour Media" as media
  usecase "Tour Closing\n& Reports" as closing
  usecase "UC-78 Confirm\nHandover" as handover
  usecase "UC-97 Return\nDevices" as devices
  usecase "UC-98 Generate\nClosing Report" as report
  usecase "UC-70 Tour Closing\nComplete" as complete
  usecase "UC-112 Update\nTracking Policy" as policy
  usecase "UC-73 View\nAnalytics" as analytics
}

Tour_Manager --> review
Tour_Manager --> incidents
Tour_Manager --> closing
Tour_Manager --> media
review_plan ..> review : <<extends>>
lock ..> review_plan : <<extends>>
insurance ..> review : <<extends>>
finalize ..> review : <<extends>>
escalate ..> incidents : <<extends>>
handover ..> closing : <<extends>>
devices ..> closing : <<extends>>
report ..> closing : <<extends>>
complete ..> closing : <<extends>>
policy ..> review : <<extends>>
analytics ..> review : <<extends>>
Amazon_S3 --> media
Amazon_S3 --> report
LiveKit --> media
@enduml
```

_Catalog UCs:_ UC-23, UC-34, UC-35, UC-60, UC-66, UC-70, UC-73, UC-78, UC-84, UC-97, UC-98, UC-112

**Figure 2.1.5 — Tour Operator Staff Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_tour_operator_staff.puml`](_generated/uc_diagrams/puml/uc_tour_operator_staff.puml)

```plantuml
@startuml
title Figure 2.1.5 — Tour Operator Staff Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "User" as User
actor "Tour Operator Staff" as Tour_Operator_Staff
Tour_Operator_Staff --|> User
actor "MQTT GPS Gateway" as MQTT_GPS_Gateway
actor "Map4D" as Map4D
actor "Amazon S3" as Amazon_S3

rectangle "VentourKids" {
  usecase "Manage Operation\nPlans" as plans
  usecase "UC-32 Claim\nOperation Plan" as claim
  usecase "UC-33 Submit Plan\nfor Review" as submit
  usecase "UC-36 Start\nOperation Plan" as start
  usecase "UC-37 Complete\nOperation Plan" as complete
  usecase "UC-28 Confirm\nPlan Roster" as roster
  usecase "UC-85 Lock\nPlan Roster" as lock_roster
  usecase "UC-38 Assign Student\nto Vehicle" as veh_stu
  usecase "UC-39 Assign Guide\nto Vehicle" as veh_guide
  usecase "UC-53 Assign Tracking\nDevice" as gps_assign
  usecase "UC-40 Upload\nInsurance" as insurance
  usecase "UC-41 Manage\nPrep Tasks" as prep
  usecase "Manage Resources\n(Vehicles/Guides)" as resources
  usecase "UC-55 Stream\nRealtime Tracking" as live
  usecase "UC-79 Acknowledge\nTracking Alert" as alert
}

Tour_Operator_Staff --> plans
Tour_Operator_Staff --> resources
Tour_Operator_Staff --> live
claim ..> plans : <<extends>>
submit ..> claim : <<extends>>
start ..> plans : <<extends>>
complete ..> start : <<extends>>
roster ..> plans : <<extends>>
lock_roster ..> roster : <<extends>>
veh_stu ..> plans : <<extends>>
veh_guide ..> plans : <<extends>>
gps_assign ..> plans : <<extends>>
insurance ..> plans : <<extends>>
prep ..> plans : <<extends>>
alert ..> live : <<extends>>
MQTT_GPS_Gateway --> live
MQTT_GPS_Gateway --> gps_assign
Map4D --> live
Amazon_S3 --> insurance
@enduml
```

_Catalog UCs:_ UC-28, UC-32, UC-33, UC-36, UC-37, UC-38, UC-39, UC-40, UC-41, UC-53, UC-55, UC-79, UC-85, UC-94, UC-104

**Figure 2.1.9 — Teacher Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_teacher.puml`](_generated/uc_diagrams/puml/uc_teacher.puml)

```plantuml
@startuml
title Figure 2.1.9 — Teacher Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "User" as User
actor "Teacher" as Teacher
Teacher --|> User
actor "InsightFace" as InsightFace
actor "Amazon S3" as Amazon_S3
actor "GPS Device" as GPS_Device
actor "Map4D" as Map4D

rectangle "VentourKids" {
  usecase "View Assigned\nOperation Plans" as op_plans
  usecase "View Assigned\nStudent List" as student_list
  usecase "View Student\nMedical Information" as medical
  usecase "View Checkpoints" as checkpoints
  usecase "UC-51 Confirm\nVehicle Inspection" as inspect
  usecase "UC-47 Start\nAttendance Session" as att_start
  usecase "UC-48 Capture\nFace Attendance" as att_face
  usecase "UC-52 Enroll Student\nFace Vectors" as enroll
  usecase "UC-49 Override\nAttendance" as att_override
  usecase "UC-100 Complete\nCheckpoint" as checkpoint_done
  usecase "UC-64 Report\nIncident" as incident
  usecase "UC-65 Report\nMissing Student" as missing
  usecase "UC-59 Upload\nTour Media" as upload_media
  usecase "View Media" as view_media
  usecase "View Tracker Data" as tracker
  usecase "UC-77 Offline\nField Sync" as offline
  usecase "UC-99 Submit\nTour Feedback" as feedback
}

Teacher --> op_plans
Teacher --> checkpoints
Teacher --> view_media
Teacher --> tracker
student_list ..> op_plans : <<extends>>
medical ..> student_list : <<extends>>
att_start ..> checkpoints : <<extends>>
inspect ..> checkpoints : <<extends>>
checkpoint_done ..> checkpoints : <<extends>>
incident ..> checkpoints : <<extends>>
upload_media ..> checkpoints : <<extends>>
att_face ..> att_start : <<extends>>
att_override ..> att_face : <<extends>>
enroll ..> att_face : <<extends>>
offline ..> att_start : <<extends>>
missing ..> incident : <<extends>>
feedback ..> op_plans : <<extends>>
InsightFace --> att_face
InsightFace --> enroll
Amazon_S3 --> view_media
Amazon_S3 --> upload_media
GPS_Device --> tracker
Map4D --> tracker
@enduml
```

_Catalog UCs:_ UC-47, UC-48, UC-49, UC-50, UC-51, UC-52, UC-56, UC-57, UC-58, UC-59, UC-61, UC-63, UC-64, UC-65, UC-77, UC-80, UC-100, UC-101

**Figure 2.1.8 — Tour Guide Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_tour_guide.puml`](_generated/uc_diagrams/puml/uc_tour_guide.puml)

```plantuml
@startuml
title Figure 2.1.8 — Tour Guide Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "User" as User
actor "Tour Guide" as Tour_Guide
Tour_Guide --|> User
actor "LiveKit" as LiveKit
actor "GPS Device" as GPS_Device
actor "Map4D" as Map4D
actor "Amazon S3" as Amazon_S3
actor "InsightFace" as InsightFace

rectangle "VentourKids" {
  usecase "View Assigned\nOperation Plans" as op_plans
  usecase "View Assigned\nStudent List" as student_list
  usecase "View Student\nMedical Information" as medical
  usecase "View Checkpoints" as checkpoints
  usecase "UC-47 Start\nAttendance Session" as att_start
  usecase "UC-48 Capture\nFace Attendance" as att_face
  usecase "UC-100 Complete\nAttendance Checkpoint" as checkpoint_done
  usecase "UC-61 Start\nLivestream" as live_start
  usecase "UC-64 Report\nIncident" as incident
  usecase "Update Incident Info" as incident_upd
  usecase "UC-59 Upload\nTour Media" as upload_media
  usecase "View Media" as view_media
  usecase "View Tracker Data" as tracker
  usecase "UC-77 Offline\nField Sync" as offline
  usecase "UC-70/78 Tour\nClosing / Handover" as closing
}

Tour_Guide --> op_plans
Tour_Guide --> checkpoints
Tour_Guide --> view_media
Tour_Guide --> tracker
student_list ..> op_plans : <<extends>>
medical ..> student_list : <<extends>>
att_start ..> checkpoints : <<extends>>
checkpoint_done ..> checkpoints : <<extends>>
live_start ..> checkpoints : <<extends>>
incident ..> checkpoints : <<extends>>
upload_media ..> checkpoints : <<extends>>
att_face ..> att_start : <<extends>>
offline ..> att_start : <<extends>>
incident_upd ..> incident : <<extends>>
closing ..> op_plans : <<extends>>
LiveKit --> live_start
GPS_Device --> tracker
Map4D --> tracker
Amazon_S3 --> view_media
Amazon_S3 --> upload_media
InsightFace --> att_face
@enduml
```

_Catalog UCs:_ UC-47, UC-48, UC-49, UC-50, UC-51, UC-56, UC-57, UC-58, UC-59, UC-61, UC-63, UC-64, UC-65, UC-77, UC-80, UC-100, UC-101

**Figure 2.1.10 — Parent Use Case Diagram**

Source: [`_generated/uc_diagrams/puml/uc_parent.puml`](_generated/uc_diagrams/puml/uc_parent.puml)

```plantuml
@startuml
title Figure 2.1.10 — Parent Use Case Diagram
skinparam shadowing false
skinparam nodesep 30
skinparam ranksep 35
skinparam defaultFontName Arial
skinparam defaultFontSize 11
skinparam ArrowColor #000000
skinparam ArrowThickness 1.0
skinparam usecase {
  BackgroundColor #BDD7EE
  BorderColor #000000
  FontSize 11
}
skinparam actor {
  BorderColor #000000
}
skinparam rectangle {
  BorderColor #000000
  BackgroundColor #FFFFFF
}
left to right direction

actor "User" as User
actor "Parent" as Parent
Parent --|> User
actor "LiveKit" as LiveKit
actor "Amazon S3" as Amazon_S3
actor "FCM" as FCM
actor "InsightFace" as InsightFace
actor "Map4D" as Map4D

rectangle "VentourKids" {
  usecase "UC-43 Accept\nParent Invitation" as invite
  usecase "UC-44 Link Parent\nto Child" as link
  usecase "UC-45 Verify\nParent Trip Link" as otp
  usecase "UC-96 Parent Enroll\nLinked Student Face" as face_enroll
  usecase "UC-30/95 Submit\nTrip Consents" as consent
  usecase "UC-83 Parent Current\nTour Dashboard" as dashboard
  usecase "View Approved\nTour Media" as media
  usecase "UC-102 Like\nTour Media" as like
  usecase "UC-62 Watch\nLivestream" as live
  usecase "UC-103 Get\nLivestream Replay" as replay
  usecase "UC-113 View Tracking\nTrail Snapshot" as tracking
  usecase "UC-99 Submit\nTour Feedback" as feedback
  usecase "UC-67/68\nNotifications" as noti
}

Parent --> dashboard
Parent --> consent
Parent --> media
Parent --> tracking
link ..> invite : <<extends>>
otp ..> link : <<extends>>
face_enroll ..> link : <<extends>>
consent ..> invite : <<extends>>
like ..> media : <<extends>>
live ..> dashboard : <<extends>>
replay ..> live : <<extends>>
tracking ..> dashboard : <<extends>>
feedback ..> dashboard : <<extends>>
noti ..> dashboard : <<extends>>
media ..> dashboard : <<extends>>
LiveKit --> live
LiveKit --> replay
Amazon_S3 --> media
Amazon_S3 --> face_enroll
FCM --> noti
InsightFace --> face_enroll
Map4D --> tracking
@enduml
```

_Catalog UCs:_ UC-30, UC-43, UC-44, UC-45, UC-62, UC-83, UC-95, UC-96, UC-102, UC-103, UC-113

Observer and Payment use-case packages from prior SRS revisions remain **removed**.

> Role UC PlantUML: `02-Requirement/_generated/uc_diagrams/puml/uc_*.puml`
