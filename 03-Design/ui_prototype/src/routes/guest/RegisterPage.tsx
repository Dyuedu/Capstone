import { Link } from 'react-router-dom'
import AuthShell, { AuthInput } from '../../shared/components/AuthShell'
import Button from '../../shared/components/Button'

export default function RegisterPage() {
  return (
    <AuthShell
      title="Đăng ký tài khoản Phụ huynh"
      subtitle="Tạo tài khoản để theo dõi hành trình và trạng thái an toàn của con."
      footer={
        <>
          Đã có tài khoản?{' '}
          <Link to="/guest/login" className="font-medium text-white underline underline-offset-2">
            Đăng nhập
          </Link>
        </>
      }
    >
      <AuthInput label="Họ và tên" placeholder="Nguyễn Thị Lan" />
      <AuthInput label="Số điện thoại" placeholder="09xx xxx xxx" />
      <AuthInput label="Email" placeholder="lan.nguyen@gmail.com" />
      <AuthInput label="Mật khẩu" type="password" placeholder="Tối thiểu 8 ký tự" />
      <Button variant="light" className="w-full justify-center">Tạo tài khoản</Button>
      <p className="text-center text-[11px] text-white/50">
        Sau khi xác thực email/số điện thoại, bạn có thể liên kết thông tin học sinh của con.
      </p>
    </AuthShell>
  )
}
