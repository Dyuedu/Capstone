# WebRTC LiveKit Load Testing & SFU Benchmark

Tài liệu này hướng dẫn cách đo đạc và kiểm thử khả năng chịu tải của cụm máy chủ **LiveKit SFU (WebRTC Streaming / S3 Recording)** trong dự án VentourKids.

---

## 1. Mục Tiêu Kiểm Thử

- **Room & RTC Signal Connection Latency:** Đo thời gian tạo Room Token và độ trễ phản hồi khi n VUs (Publishers & Subscribers) thiết lập kết nối WebRTC signal.
- **Tỉ lệ kết nối thành công (Join Success Rate):** Đảm bảo tỷ lệ kết nối thành công >= 95% dưới áp lực tải hàng chục đến hàng trăm luồng đồng thời.
- **Băng thông SFU ước tính (Total Bandwidth Mbps):** Tính toán tổng băng thông SFU truyền tải dựa trên số lượng Publishers (HDV phát livestream) và Subscribers (Phụ huynh xem livestream).
- **Phản hồi CPU/RAM máy chủ Media:** Theo dõi chỉ số CPU/RAM và Packet Loss %.

---

## 2. Cách Chạy WebRTC Load Test

### Cách 1: Chạy bằng PowerShell Script (Khuyên dùng)

```powershell
# Chạy suite WebRTC
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite webrtc
```

Cấu hình tùy chọn biến môi trường:

```powershell
$env:WEBRTC_PUBLISHERS="10"
$env:WEBRTC_SUBSCRIBERS="100"
$env:LIVEKIT_URL="http://localhost:7880"
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite webrtc
```

### Cách 2: Chạy trực tiếp bằng Node.js

```bash
node 06-Testing/non-functional/webrtc/livekit-load-test.mjs \
  --url http://localhost:7880 \
  --api-url http://localhost:18080 \
  --publishers 5 \
  --subscribers 50 \
  --duration 30 \
  --out 07-Reports/non-functional/webrtc-summary.json
```

### Cách 3: Chạy qua Docker `livekit-cli` (LiveKit Official Benchmark Tool)

Nếu máy đã cài Docker và muốn test luồng video thực tế qua `livekit-cli`:

```bash
docker run --rm --net=host livekit/livekit-cli load-test \
  --url ws://localhost:7880 \
  --api-key devkey \
  --api-secret dev-local-livekit-secret-1234567890 \
  --room load-test-room \
  --video-publishers 5 \
  --subscribers 50 \
  --duration 1m
```

---

## 3. SLA & Tiêu Chí Đánh Giá Pass/Fail

- **Failed Join Rate:** `< 5.0%`
- **p95 Join Latency:** `< 2000 ms`
- **Mức tiêu thụ Băng thông:**
  - 1 Publisher (720p 30fps): ~1.5 Mbps video + 64 kbps audio.
  - 50 Subscribers cùng xem 1 stream: 50 * 1.56 Mbps = **~78 Mbps**.
