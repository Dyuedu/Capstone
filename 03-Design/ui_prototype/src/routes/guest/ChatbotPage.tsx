import { Send, Sparkles } from 'lucide-react'
import PublicHeader from '../../shared/components/PublicHeader'
import PublicFooter from '../../shared/components/PublicFooter'

const CONVERSATION = [
  { from: 'bot', text: 'Chào bạn! Mình là trợ lý AI của VentourKids. Bạn cần hỏi gì về tour, chính sách hay giá cả?' },
  { from: 'user', text: 'Chính sách hoàn tiền khi huỷ tour như thế nào?' },
  {
    from: 'bot',
    text: 'Nhà trường được hoàn 100% nếu huỷ trước 14 ngày, 50% nếu huỷ trong 7-14 ngày. Trong 7 ngày trước tour, vui lòng liên hệ trực tiếp nhân viên kinh doanh để được hỗ trợ cụ thể.',
  },
  { from: 'user', text: 'Tour có bảo hiểm cho học sinh không?' },
  { from: 'bot', text: 'Có. Mọi tour đều bao gồm bảo hiểm tai nạn cho học sinh trong toàn bộ hành trình, chi tiết nằm trong hợp đồng gửi kèm đề xuất.' },
]

const SUGGESTIONS = [
  'Tour nào phù hợp cho khối 3?',
  'Thời gian phản hồi yêu cầu đặt tour?',
  'Làm sao để liên hệ nhân viên kinh doanh?',
]

export default function ChatbotPage() {
  return (
    <main className="min-h-screen overflow-x-clip bg-[#efefef] font-sans text-neutral-950">
      <div className="bg-white">
        <PublicHeader />
        <section className="mx-auto max-w-2xl px-5 pb-20 pt-14">
          <div className="text-center">
            <span className="mx-auto flex size-12 items-center justify-center rounded-full bg-neutral-950 text-white">
              <Sparkles size={20} />
            </span>
            <h1 className="mt-4 text-2xl font-semibold">Trợ lý AI VentourKids</h1>
            <p className="mt-1.5 text-sm text-neutral-500">
              Hỏi đáp tự động về tour và chính sách — không cần đăng nhập.
            </p>
          </div>

          <div className="mt-8 rounded-[20px] border border-neutral-200 bg-white p-5">
            <div className="space-y-3">
              {CONVERSATION.map((m, i) => (
                <div
                  key={i}
                  className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-6 ${
                    m.from === 'bot' ? 'bg-neutral-100 text-neutral-700' : 'ml-auto bg-neutral-950 text-white'
                  }`}
                >
                  {m.text}
                </div>
              ))}
            </div>

            <div className="mt-5 flex flex-wrap gap-2">
              {SUGGESTIONS.map((s) => (
                <button key={s} className="rounded-full border border-neutral-200 px-3.5 py-2 text-xs text-neutral-600 hover:bg-neutral-50">
                  {s}
                </button>
              ))}
            </div>

            <div className="mt-5 flex items-center gap-2 rounded-full border border-neutral-200 p-1.5">
              <input placeholder="Nhập câu hỏi của bạn..." className="w-full bg-transparent px-3 py-2 text-sm outline-none placeholder:text-neutral-400" />
              <button className="flex size-10 shrink-0 items-center justify-center rounded-full bg-neutral-950 text-white">
                <Send size={15} />
              </button>
            </div>
          </div>

          <p className="mt-4 text-center text-xs text-neutral-400">
            AI chỉ trả lời dựa trên nội dung công khai và FAQ. Với yêu cầu phức tạp, hệ thống sẽ gợi ý liên hệ nhân viên kinh doanh.
          </p>
        </section>
        <PublicFooter />
      </div>
    </main>
  )
}
