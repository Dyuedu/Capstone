import { Route, Routes } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import AssignedTourList from './pages/AssignedTourList'
import TourDetail from './pages/TourDetail'
import OperationPlanHub from './pages/OperationPlanHub'
import PrepareItinerary from './pages/PrepareItinerary'
import AssignVehicle from './pages/AssignVehicle'
import AssignGuide from './pages/AssignGuide'
import AssignVehicleTracker from './pages/AssignVehicleTracker'
import IndividualTrackerPlan from './pages/IndividualTrackerPlan'
import PrepareAttendanceList from './pages/PrepareAttendanceList'
import SubmitPlan from './pages/SubmitPlan'
import UpdatePlan from './pages/UpdatePlan'
import LockPlan from './pages/LockPlan'
import TourLiveDashboard from './pages/TourLiveDashboard'
import MediaReviewQueue from './pages/MediaReviewQueue'
import OperationReportDraft from './pages/OperationReportDraft'
import GenerateReport from './pages/GenerateReport'
import TourPackageManagement from './pages/TourPackageManagement'
import TrackerDeviceRegistry from './pages/TrackerDeviceRegistry'
import RegisterTracker from './pages/RegisterTracker'

export default function TourOperatorRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="tours" element={<AssignedTourList />} />
      <Route path="tours/:id" element={<TourDetail />} />
      <Route path="tours/:id/plan" element={<OperationPlanHub />} />
      <Route path="tours/:id/plan/itinerary" element={<PrepareItinerary />} />
      <Route path="tours/:id/plan/vehicle" element={<AssignVehicle />} />
      <Route path="tours/:id/plan/guide" element={<AssignGuide />} />
      <Route path="tours/:id/plan/tracker" element={<AssignVehicleTracker />} />
      <Route path="tours/:id/plan/individual-tracker" element={<IndividualTrackerPlan />} />
      <Route path="tours/:id/plan/attendance" element={<PrepareAttendanceList />} />
      <Route path="tours/:id/plan/submit" element={<SubmitPlan />} />
      <Route path="tours/:id/plan/update" element={<UpdatePlan />} />
      <Route path="tours/:id/plan/lock" element={<LockPlan />} />
      <Route path="tours/:id/live" element={<TourLiveDashboard />} />
      <Route path="media-review" element={<MediaReviewQueue />} />
      <Route path="tours/:id/report/draft" element={<OperationReportDraft />} />
      <Route path="tours/:id/report/generate" element={<GenerateReport />} />
      <Route path="packages" element={<TourPackageManagement />} />
      <Route path="trackers" element={<TrackerDeviceRegistry />} />
      <Route path="trackers/register" element={<RegisterTracker />} />
    </Routes>
  )
}
