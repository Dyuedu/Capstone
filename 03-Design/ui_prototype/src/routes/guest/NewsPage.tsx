import PublicHeader from '../../shared/components/PublicHeader'
import PublicFooter from '../../shared/components/PublicFooter'
import ChatWidget from './components/ChatWidget'
import { news } from '../../shared/data/mockData'

export default function NewsPage() {
  return (
    <main className="min-h-screen overflow-x-clip bg-[#efefef] font-sans text-neutral-950">
      <div className="bg-white">
        <PublicHeader />
        <section className="mx-auto max-w-5xl px-5 pb-20 pt-14">
          <p className="text-xs font-semibold uppercase tracking-wide text-neutral-400">Cập nhật</p>
          <h1 className="mt-2 text-[36px] font-medium leading-tight sm:text-[44px]">Tin tức &amp; thông báo</h1>

          <div className="mt-12 grid gap-8">
            {news.map((n, i) => (
              <article
                key={n.id}
                className={`grid gap-5 overflow-hidden rounded-[18px] bg-white shadow-sm sm:grid-cols-[280px_1fr] ${i === 0 ? 'sm:grid-cols-[380px_1fr]' : ''}`}
              >
                <img src={n.image} alt="" className="h-[220px] w-full object-cover sm:h-full" />
                <div className="flex flex-col justify-center p-6">
                  <p className="text-xs text-neutral-400">{n.date}</p>
                  <h2 className="mt-2 text-xl font-semibold leading-snug text-neutral-950">{n.title}</h2>
                  <p className="mt-3 text-sm leading-6 text-neutral-500">{n.excerpt}</p>
                </div>
              </article>
            ))}
          </div>
        </section>
        <PublicFooter />
      </div>
      <ChatWidget />
    </main>
  )
}
