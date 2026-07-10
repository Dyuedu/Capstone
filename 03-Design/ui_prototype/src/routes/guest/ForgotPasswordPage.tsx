import { Link } from 'react-router-dom'
import AuthShell, { AuthInput } from '../../shared/components/AuthShell'
import Button from '../../shared/components/Button'

export default function ForgotPasswordPage() {
  return (
    <AuthShell
      title="Quên mật khẩu"
      subtitle="Nhập email hoặc số điện thoại đã đăng ký để nhận mã OTP đặt lại mật khẩu."
      footer={
        <>
          Nhớ lại mật khẩu?{' '}
          <Link to="/guest/login" className="font-medium text-white underline underline-offset-2">
            Quay lại đăng nhập
          </Link>
        </>
      }
    >
      <AuthInput label="Email hoặc số điện thoại" placeholder="ban@school.edu.vn" />
      <Button variant="light" className="w-full justify-center">Gửi mã OTP</Button>
      <div className="border-t border-white/15 pt-4">
        <AuthInput label="Mã OTP (6 số)" placeholder="000000" />
        <div className="mt-4">
          <AuthInput label="Mật khẩu mới" type="password" placeholder="Tối thiểu 8 ký tự" />
        </div>
        <Button variant="dark" className="mt-4 w-full justify-center bg-white/15 text-white hover:bg-white/25">
          Đặt lại mật khẩu
        </Button>
      </div>
    </AuthShell>
  )
}
