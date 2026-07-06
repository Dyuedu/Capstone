import { Route, Routes } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import BrowseTourPackages from './pages/BrowseTourPackages'
import TourPackageDetail from './pages/TourPackageDetail'
import CreateBookingRequest from './pages/CreateBookingRequest'
import BookingList from './pages/BookingList'
import BookingDetail from './pages/BookingDetail'
import UploadStudentRoster from './pages/UploadStudentRoster'
import RosterValidationResult from './pages/RosterValidationResult'
import ProposalReview from './pages/ProposalReview'
import ProposalDecision from './pages/ProposalDecision'
import RequestTeacherAccounts from './pages/RequestTeacherAccounts'
import ReviewOperationPlan from './pages/ReviewOperationPlan'
import ConfirmStudentCount from './pages/ConfirmStudentCount'
import SubmitTourFeedback from './pages/SubmitTourFeedback'
import Notifications from './pages/Notifications'
import Profile from './pages/Profile'

export default function SchoolRepRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="tours" element={<BrowseTourPackages />} />
      <Route path="tours/:id" element={<TourPackageDetail />} />
      <Route path="tours/:id/book" element={<CreateBookingRequest />} />
      <Route path="bookings" element={<BookingList />} />
      <Route path="bookings/:id" element={<BookingDetail />} />
      <Route path="bookings/:id/roster/upload" element={<UploadStudentRoster />} />
      <Route path="bookings/:id/roster/result" element={<RosterValidationResult />} />
      <Route path="bookings/:id/proposal" element={<ProposalReview />} />
      <Route path="bookings/:id/proposal/decide" element={<ProposalDecision />} />
      <Route path="teacher-accounts" element={<RequestTeacherAccounts />} />
      <Route path="bookings/:id/plan" element={<ReviewOperationPlan />} />
      <Route path="bookings/:id/plan/confirm" element={<ConfirmStudentCount />} />
      <Route path="bookings/:id/feedback" element={<SubmitTourFeedback />} />
      <Route path="notifications" element={<Notifications />} />
      <Route path="profile" element={<Profile />} />
    </Routes>
  )
}
