import { Route, Routes } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import PendingContracts from './pages/PendingContracts'
import ContractReview from './pages/ContractReview'
import ConfirmTourInstance from './pages/ConfirmTourInstance'
import TransportProviderList from './pages/TransportProviderList'
import TransportProviderDetail from './pages/TransportProviderDetail'
import DestinationPartnerList from './pages/DestinationPartnerList'
import DestinationPartnerDetail from './pages/DestinationPartnerDetail'
import AssignOperator from './pages/AssignOperator'
import OperationPlanReview from './pages/OperationPlanReview'
import ApprovePlan from './pages/ApprovePlan'
import LiveOperationsDashboard from './pages/LiveOperationsDashboard'
import IncidentManagement from './pages/IncidentManagement'
import IncidentDetail from './pages/IncidentDetail'
import OperationReport from './pages/OperationReport'
import NotificationCenter from './pages/NotificationCenter'

export default function TourManagerRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="contracts" element={<PendingContracts />} />
      <Route path="contracts/:id" element={<ContractReview />} />
      <Route path="contracts/:id/confirm" element={<ConfirmTourInstance />} />
      <Route path="contracts/:id/assign-operator" element={<AssignOperator />} />
      <Route path="transport-providers" element={<TransportProviderList />} />
      <Route path="transport-providers/:id" element={<TransportProviderDetail />} />
      <Route path="destination-partners" element={<DestinationPartnerList />} />
      <Route path="destination-partners/:id" element={<DestinationPartnerDetail />} />
      <Route path="plans" element={<OperationPlanReview />} />
      <Route path="plans/:id" element={<ApprovePlan />} />
      <Route path="live" element={<LiveOperationsDashboard />} />
      <Route path="incidents" element={<IncidentManagement />} />
      <Route path="incidents/:id" element={<IncidentDetail />} />
      <Route path="reports/:id" element={<OperationReport />} />
      <Route path="notifications" element={<NotificationCenter />} />
    </Routes>
  )
}
