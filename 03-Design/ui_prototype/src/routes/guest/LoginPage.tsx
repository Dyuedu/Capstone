import { Link } from 'react-router-dom'
import AuthShell, { AuthInput } from '../../shared/components/AuthShell'
import Button from '../../shared/components/Button'

export default function LoginPage() {
  return (
    <AuthShell
      title="Đăng nhập"
      subtitle="Đăng nhập theo vai trò của bạn trong hệ thống VentourKids."
      footer={
        <>
          Chưa có tài khoản?{' '}
          <Link to="/guest/register" className="font-medium text-white underline underline-offset-2">
            Đăng ký ngay
          </Link>
        </>
      }
    >
      <AuthInput label="Email hoặc số điện thoại" placeholder="ban@school.edu.vn" />
      <AuthInput label="Mật khẩu" type="password" placeholder="••••••••" />
      <div className="flex items-center justify-between text-xs text-white/70">
        <label className="flex items-center gap-2">
          <input type="checkbox" className="size-3.5 rounded border-white/40 bg-transparent" />
          Ghi nhớ đăng nhập
        </label>
        <Link to="/guest/forgot-password" className="underline underline-offset-2 hover:text-white">
          Quên mật khẩu?
        </Link>
      </div>
      <Button variant="light" className="w-full justify-center">Đăng nhập</Button>
      <p className="text-center text-[11px] text-white/50">
        Bằng việc đăng nhập, bạn đồng ý với Điều khoản dịch vụ và Chính sách bảo mật của VentourKids.
      </p>
    </AuthShell>
  )
}
