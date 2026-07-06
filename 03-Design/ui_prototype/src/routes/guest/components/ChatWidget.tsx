import { useState } from 'react'
import { MessageCircle, Send, Sparkles, X } from 'lucide-react'

const SAMPLE_MESSAGES = [
  { from: 'bot', text: 'Chào bạn! Mình là trợ lý VentourKids. Bạn muốn hỏi về tour, giá, hay chính sách an toàn?' },
  { from: 'user', text: 'Tour Cúc Phương phù hợp cho khối lớp nào?' },
  { from: 'bot', text: 'Tour "Khám phá Vườn quốc gia Cúc Phương" phù hợp cho học sinh khối 6-9, thời lượng 2 ngày 1 đêm, giá 1.250.000đ/học sinh.' },
]

export default function ChatWidget() {
  const [open, setOpen] = useState(false)

  return (
    <div className="fixed bottom-6 right-6 z-40">
      {open && (
        <div className="mb-3 w-[320px] overflow-hidden rounded-[20px] border border-neutral-200 bg-white shadow-[0_22px_50px_rgba(0,0,0,0.18)]">
          <div className="flex items-center justify-between bg-neutral-950 px-4 py-3.5 text-white">
            <span className="flex items-center gap-2 text-sm font-semibold">
              <Sparkles size={15} /> Trợ lý VentourKids
            </span>
            <button onClick={() => setOpen(false)} aria-label="Đóng">
              <X size={16} />
            </button>
          </div>
          <div className="max-h-80 space-y-3 overflow-y-auto p-4">
            {SAMPLE_MESSAGES.map((m, i) => (
              <div
                key={i}
                className={`max-w-[85%] rounded-2xl px-3.5 py-2.5 text-sm leading-5 ${
                  m.from === 'bot'
                    ? 'bg-neutral-100 text-neutral-700'
                    : 'ml-auto bg-neutral-950 text-white'
                }`}
              >
                {m.text}
              </div>
            ))}
            <p className="pt-1 text-center text-[11px] text-neutral-400">
              AI chỉ trả lời từ nội dung công khai. Cần hỗ trợ thêm? Liên hệ nhân viên kinh doanh.
            </p>
          </div>
          <div className="flex items-center gap-2 border-t border-neutral-100 p-3">
            <input
              placeholder="Nhập câu hỏi..."
              className="w-full rounded-full border border-neutral-200 px-4 py-2 text-sm outline-none placeholder:text-neutral-400"
            />
            <button className="flex size-9 shrink-0 items-center justify-center rounded-full bg-neutral-950 text-white">
              <Send size={14} />
            </button>
          </div>
        </div>
      )}
      <button
        onClick={() => setOpen((v) => !v)}
        aria-label="Mở trợ lý AI"
        className="flex size-14 items-center justify-center rounded-full bg-neutral-950 text-white shadow-[0_14px_30px_rgba(0,0,0,0.28)] transition-transform hover:scale-105"
      >
        {open ? <X size={20} /> : <MessageCircle size={20} />}
      </button>
    </div>
  )
}
