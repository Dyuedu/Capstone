# Danh sách file mã nguồn — Kế hoạch vận hành và GPS

## Kế hoạch vận hành

Thư mục gốc:

- `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan`
- `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/operationplan`
- `05-Development/ventourkid-web/src/features/operation-plan`

### API — controller (8)

- `controller/OperationPlanController.java`
- `controller/OperationPlanItemController.java`
- `controller/OperationPlanInsuranceController.java`
- `controller/OperationPrepTaskController.java`
- `controller/OperationVehicleController.java`
- `controller/TourGuideAvailabilityController.java`
- `controller/OperationPlanActor.java`
- `controller/OperationPlanActorResolver.java`

### API — service (28)

- `service/OperationPlanService.java`
- `service/OperationPlanServiceImpl.java`
- `service/OperationPlanStateMachine.java`
- `service/OperationPlanStateMachineImpl.java`
- `service/OperationPlanTransitionEvent.java`
- `service/OperationPlanExecutionService.java`
- `service/OperationPlanReadyValidator.java`
- `service/OperationReadyGateProperties.java`
- `service/OperationPlanPickupAutoStartService.java`
- `service/OperationPlanPickupAutoStartJob.java`
- `service/OperationPlanInsuranceService.java`
- `service/OperationPlanInsuranceServiceImpl.java`
- `service/OperationPlanInsuranceReadyGateImpl.java`
- `service/InsuranceReadyGate.java`
- `service/NoopInsuranceReadyGate.java`
- `service/MealAllergyReadyGate.java`
- `service/MealAllergyReadyGateImpl.java`
- `service/NoopMealAllergyReadyGate.java`
- `service/OperationPrepTaskService.java`
- `service/OperationPrepTaskServiceImpl.java`
- `service/OperationVehicleService.java`
- `service/OperationVehicleServiceImpl.java`
- `service/OperationResourceAvailabilityService.java`
- `service/GuideAssignmentBoardService.java`
- `service/GuideAssignmentCoverageService.java`
- `service/TourGuideAvailabilityService.java`
- `service/OperationPlanDocumentStorageService.java`
- `service/AwsS3OperationPlanDocumentStorageService.java`

### API — entity (12)

- `entity/OperationPlan.java`
- `entity/OperationPlanStatus.java`
- `entity/OperationPlanItem.java`
- `entity/OperationCheckpoint.java`
- `entity/OperationVehicle.java`
- `entity/OperationVehicleRoster.java`
- `entity/OperationPrepTaskItem.java`
- `entity/OperationPrepTaskStatus.java`
- `entity/OperationPrepTaskCategory.java`
- `entity/OperationPrepTaskSource.java`
- `entity/InsuranceDocument.java`
- `entity/InsuranceStatus.java`

### API — repository (7)

- `repository/OperationPlanRepository.java`
- `repository/OperationPlanJdbcRepository.java`
- `repository/OperationPlanItemRepository.java`
- `repository/OperationCheckpointRepository.java`
- `repository/OperationVehicleRepository.java`
- `repository/OperationVehicleRosterRepository.java`
- `repository/TourGuideAvailabilityJdbcRepository.java`

### API — dto (30)

- `dto/OperationPlanDetailResponse.java`
- `dto/OperationPlanSummaryResponse.java`
- `dto/OperationPlanItemResponse.java`
- `dto/CreatePlanItemRequest.java`
- `dto/UpdatePlanItemRequest.java`
- `dto/PlanItemExecutionSummary.java`
- `dto/CreateCheckpointRequest.java`
- `dto/UpdateCheckpointRequest.java`
- `dto/OperationCheckpointResponse.java`
- `dto/CreateOperationVehicleRequest.java`
- `dto/UpdateOperationVehicleRequest.java`
- `dto/OperationVehicleResponse.java`
- `dto/AssignStudentVehicleRequest.java`
- `dto/AssignAccompanyingVehicleRequest.java`
- `dto/AssignVehicleGuideRequest.java`
- `dto/PlaceVehicleGuideRequest.java`
- `dto/AssignLeadRequest.java`
- `dto/CreatePrepTaskRequest.java`
- `dto/UpdatePrepTaskStatusRequest.java`
- `dto/OperationPrepTaskResponse.java`
- `dto/LockRosterRequest.java`
- `dto/StartPlanRequest.java`
- `dto/ReviewDecisionRequest.java`
- `dto/ReadyCheckResponse.java`
- `dto/ReadyGateResult.java`
- `dto/ReadySoftSignal.java`
- `dto/InsuranceDocumentResponse.java`
- `dto/GuideAssignmentBoardResponse.java`
- `dto/GuideAssignmentCoverage.java`
- `dto/TourGuideAvailabilityResponse.java`

### API — event (1)

- `event/OperationPlanEvents.java`

### API — test (10)

- `service/OperationPlanServiceImplTest.java`
- `service/OperationPlanStateMachineImplTest.java`
- `service/OperationPlanReadyValidatorTest.java`
- `service/OperationPlanPickupAutoStartServiceTest.java`
- `service/OperationPlanInsuranceServiceImplTest.java`
- `service/OperationPlanInsuranceReadyGateImplTest.java`
- `service/OperationPrepTaskServiceImplTest.java`
- `service/OperationVehicleServiceImplTest.java`
- `service/OperationResourceAvailabilityServiceTest.java`
- `service/TourGuideAvailabilityServiceTest.java`

### Web — pages (6)

- `pages/OperationPlanWorkspacePage.jsx`
- `pages/OperationPlanQueuePage.jsx`
- `pages/OperationPlanReviewPage.jsx`
- `pages/OperationPlanReviewQueuePage.jsx`
- `pages/CompletedTourReportsPage.jsx`
- `pages/CompletedTourReportDetailPage.jsx`

### Web — components (29)

- `components/OverviewTab.jsx`
- `components/OpPlanTabs.jsx`
- `components/OpPlanPhaseNav.jsx`
- `components/OpPlanStepRail.jsx`
- `components/OpPlanWorkflowStepper.jsx`
- `components/OpPlanMetricCard.jsx`
- `components/OpPlanAlertBanner.jsx`
- `components/OpPlanLoadingSkeleton.jsx`
- `components/opPlanUi.js`
- `components/StudentsTab.jsx`
- `components/VehiclesTab.jsx`
- `components/AccompanyingTab.jsx`
- `components/GuideAssignmentTab.jsx`
- `components/CheckpointsTab.jsx`
- `components/Map4dCoordinatePicker.jsx`
- `components/PrepTasksTab.jsx`
- `components/InsuranceTab.jsx`
- `components/SchoolInsuranceReadOnlyPanel.jsx`
- `components/ReadyCheckTab.jsx`
- `components/ConsentStatusPanel.jsx`
- `components/LockRosterButton.jsx`
- `components/ProgressHubTab.jsx`
- `components/ClosingTab.jsx`
- `components/NotesTab.jsx`
- `components/ContractDrawer.jsx`
- `components/HeadcountSettlementCard.jsx`
- `components/ActualHeadcountEvidence.jsx`
- `components/VehicleInspectionFailEvidence.jsx`
- `components/FaceEnrollmentBadge.jsx`

### Web — api / util (10)

- `api/operationPlanApi.js`
- `api/operationPlanHttp.js`
- `api/operationPlanInsuranceApi.js`
- `api/operationVehicleApi.js`
- `api/operationPrepTaskApi.js`
- `api/authorizationRecordApi.js`
- `api/tourClosingApi.js`
- `api/tourSettlementApi.js`
- `constants.js`
- `utils/rosterContractCount.js`

Tổng kế hoạch vận hành: **141 file** (API 86 + test 10 + web 45).

## GPS (theo dõi live)

Thư mục gốc:

- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking`
- `05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking`
- `05-Development/ventourkid-web/src/features/tracking`
- `05-Development/ventourkid-mobile/lib/features/tracking`

### API — controller (4)

- `controller/TrackingOperationController.java`
- `controller/TrackingRealtimeController.java`
- `controller/TrackingAlertController.java`
- `controller/TelemetryController.java`

### API — service (16)

- `service/TrackingOperationQueryService.java`
- `service/TrackingSseService.java`
- `service/TrackingRealtimeTicketService.java`
- `service/TrackingStaffService.java`
- `service/TrackingAlertService.java`
- `service/TrackingIncidentService.java`
- `service/TelemetryIngestService.java`
- `service/TelemetrySyncProcessor.java`
- `service/GpsSignalWatchService.java`
- `service/GpsGapReportService.java`
- `service/GuideLocationSnapshotService.java`
- `service/GeofenceCheckpointService.java`
- `service/CheckpointProgressService.java`
- `service/VehicleJourneyService.java`
- `service/SameDestinationArrivalInheritance.java`
- `service/GeoMath.java`

### API — entity (5)

- `entity/TelemetryEvent.java`
- `entity/VehicleJourney.java`
- `entity/TrackingAlert.java`
- `entity/IncidentReport.java`
- `entity/OperationCheckpointEvent.java`

### API — repository (7)

- `repository/TelemetryEventRepository.java`
- `repository/VehicleJourneyRepository.java`
- `repository/TrackingAlertRepository.java`
- `repository/TrackingIncidentReportRepository.java`
- `repository/TrackingQueryJdbcRepository.java`
- `repository/OperationCheckpointEventRepository.java`
- `repository/CheckpointVehicleArrivalProjection.java`

### API — dto / event / config (14)

- `dto/TelemetryIngestRequest.java`
- `dto/TelemetryIngestResponse.java`
- `dto/TelemetryBatchRequest.java`
- `dto/GpsGapReportRequest.java`
- `dto/ManualCheckpointArrivalRequest.java`
- `dto/CheckpointProgressResponse.java`
- `dto/CompleteCheckpointResponse.java`
- `dto/TrackingContractDto.java`
- `dto/OpsDto.java`
- `event/TrackingAlertRaisedEvent.java`
- `config/GeofenceCheckpointProperties.java`
- `config/TelemetrySchemaCompatibilityRunner.java`
- `config/TrackingAlertSchemaCompatibilityRunner.java`
- `config/CheckpointEventSchemaCompatibilityRunner.java`

### API — test (8)

- `service/TrackingOperationQueryServiceTest.java`
- `service/TrackingAlertServiceTest.java`
- `service/TelemetrySyncProcessorTest.java`
- `service/GpsSignalWatchServiceTest.java`
- `service/GuideLocationSnapshotServiceTest.java`
- `service/GeofenceCheckpointServiceTest.java`
- `service/CheckpointProgressServiceTest.java`
- `service/SameDestinationArrivalInheritanceTest.java`

### Web (7)

- `pages/TrackingPage.jsx`
- `hooks/useTracking.js`
- `api/trackingApi.js`
- `components/Map4dMapPanel.jsx`
- `utils/trackerState.js`
- `utils/checkpointProgress.js`
- `utils/checkpointProgress.test.js`

### Mobile (11)

- `presentation/views/tracking_screen.dart`
- `presentation/views/tracking_operations_screen.dart`
- `presentation/widgets/guide_gps_gate.dart`
- `presentation/widgets/map4d_map_panel.dart`
- `presentation/widgets/marker_generator.dart`
- `data/services/guide_location_tracking_service.dart`
- `data/datasources/tracking_remote_data_source.dart`
- `domain/guide_gps_gate.dart`
- `domain/models/tracker_location_view_model.dart`
- `providers.dart`
- `routes.dart`

Tổng GPS: **72 file** (API 46 + test 8 + web 7 + mobile 11).

Điểm GPS nằm trong kế hoạch vận hành (chọn tọa độ checkpoint):

- `05-Development/ventourkid-web/src/features/operation-plan/components/Map4dCoordinatePicker.jsx`
- `05-Development/ventourkid-web/src/features/operation-plan/components/CheckpointsTab.jsx`
