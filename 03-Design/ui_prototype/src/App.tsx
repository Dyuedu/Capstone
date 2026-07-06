import { Route, Routes } from 'react-router-dom'
import HomeGallery from './HomeGallery'
import HomePage from './routes/guest/HomePage'
import TourListPage from './routes/guest/TourListPage'
import TourDetailPage from './routes/guest/TourDetailPage'
import SearchResultsPage from './routes/guest/SearchResultsPage'
import NewsPage from './routes/guest/NewsPage'
import ContactPage from './routes/guest/ContactPage'
import ChatbotPage from './routes/guest/ChatbotPage'
import LoginPage from './routes/guest/LoginPage'
import RegisterPage from './routes/guest/RegisterPage'
import ForgotPasswordPage from './routes/guest/ForgotPasswordPage'
import SalesRoutes from './routes/sales/SalesRoutes'
import SchoolRepRoutes from './routes/school-rep/SchoolRepRoutes'
import TourManagerRoutes from './routes/tour-manager/TourManagerRoutes'
import TourOperatorRoutes from './routes/tour-operator/TourOperatorRoutes'
import AdminRoutes from './routes/admin/AdminRoutes'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<HomeGallery />} />

      {/* Guest */}
      <Route path="/guest" element={<HomePage />} />
      <Route path="/guest/tours" element={<TourListPage />} />
      <Route path="/guest/tours/:id" element={<TourDetailPage />} />
      <Route path="/guest/search" element={<SearchResultsPage />} />
      <Route path="/guest/news" element={<NewsPage />} />
      <Route path="/guest/contact" element={<ContactPage />} />
      <Route path="/guest/chatbot" element={<ChatbotPage />} />
      <Route path="/guest/login" element={<LoginPage />} />
      <Route path="/guest/register" element={<RegisterPage />} />
      <Route path="/guest/forgot-password" element={<ForgotPasswordPage />} />

      {/* Sales Staff */}
      <Route path="/sales/*" element={<SalesRoutes />} />

      {/* School Representative */}
      <Route path="/school-rep/*" element={<SchoolRepRoutes />} />

      {/* Tour Manager */}
      <Route path="/tour-manager/*" element={<TourManagerRoutes />} />

      {/* Tour Operator Staff */}
      <Route path="/tour-operator/*" element={<TourOperatorRoutes />} />

      {/* Admin */}
      <Route path="/admin/*" element={<AdminRoutes />} />
    </Routes>
  )
}
