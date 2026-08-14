export type ScreenEntry = { id: string; label: string; path: string }

export const guestScreens: ScreenEntry[] = [
  { id: 'G-01', label: 'Homepage', path: '/guest' },
  { id: 'G-02', label: 'Tour Package List', path: '/guest/tours' },
  { id: 'G-03', label: 'Tour Package Detail', path: '/guest/tours/TP-02' },
  { id: 'G-04', label: 'Search Results', path: '/guest/search' },
  { id: 'G-05', label: 'News & Announcements', path: '/guest/news' },
  { id: 'G-06', label: 'Contact Page', path: '/guest/contact' },
  { id: 'G-07', label: 'AI Chatbot Widget', path: '/guest/chatbot' },
  { id: 'G-08', label: 'Login Page', path: '/guest/login' },
  { id: 'G-09', label: 'Register Page', path: '/guest/register' },
  { id: 'G-10', label: 'Forgot Password', path: '/guest/forgot-password' },
]
