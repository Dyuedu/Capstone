import { Route, Routes } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import BookingQueue from './pages/BookingQueue'
import BookingDetail from './pages/BookingDetail'
import UpdateBooking from './pages/UpdateBooking'
import CreateProposal from './pages/CreateProposal'
import ProposalDetail from './pages/ProposalDetail'
import UploadContract from './pages/UploadContract'
import SubmitApproval from './pages/SubmitApproval'
import SalesPerformance from './pages/SalesPerformance'
import Notifications from './pages/Notifications'
import Profile from './pages/Profile'

export default function SalesRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="bookings" element={<BookingQueue />} />
      <Route path="bookings/:id" element={<BookingDetail />} />
      <Route path="bookings/:id/update" element={<UpdateBooking />} />
      <Route path="bookings/:id/proposal/new" element={<CreateProposal />} />
      <Route path="bookings/:id/proposal" element={<ProposalDetail />} />
      <Route path="bookings/:id/contract/upload" element={<UploadContract />} />
      <Route path="bookings/:id/contract/submit" element={<SubmitApproval />} />
      <Route path="performance" element={<SalesPerformance />} />
      <Route path="notifications" element={<Notifications />} />
      <Route path="profile" element={<Profile />} />
    </Routes>
  )
}
