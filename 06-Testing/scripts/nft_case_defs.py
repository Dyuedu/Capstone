"""Data-driven NFT cases for Report 6 (k6 local → VPS)."""

from __future__ import annotations

EP = r"06-Testing\non-functional\k6\endpoint.test.js"
UNAUTH = r"06-Testing\non-functional\k6\security\unauth.test.js"


def populate(add_feature, C, proc_k6):
    def ep(cid, desc, path, profile, p95, accept, auth=True, method="GET", pre="", note="", extra=""):
        flags = [
            f"NFT_PROFILE={profile}",
            f"PATH={path}",
            f"METHOD={method}",
            f"AUTH={'1' if auth else '0'}",
            f"ACCEPT={accept}",
            f"P95={p95}",
        ]
        if profile == "stress":
            sla = [
                f"status thuộc {{{accept}}}",
                "không 5xx kéo dài",
                "checks ≥ 95% trên ACCEPT",
                "ghi VU khi p95 > 2000 ms (breaking point)",
            ]
        elif profile == "report":
            sla = [
                f"status thuộc {{{accept}}}",
                "không 5xx",
                f"p95 ≤ {p95} ms khi 200/204",
                "checks ≥ 95%",
            ]
        else:
            sla = [
                f"status thuộc {{{accept}}}",
                "không 5xx",
                f"p95 ≤ {p95} ms",
                "checks ≥ 95%",
                "5 VU × 1 phút",
            ]
        steps = f"Endpoint: {method} /api/v1{path}"
        if extra:
            steps += f"\n{extra}"
        if "{bookingId}" in path or "{planId}" in path or "{tourId}" in path:
            steps += "\nScript tự lấy id từ list bookings/plans/active-tours trong setup(); nếu không có data thì UUID giả + 404 nằm trong ACCEPT."
        return C(
            cid,
            desc,
            proc_k6(EP, cid, sla, flags, extra_steps=steps),
            " ; ".join(sla),
            pre or "NFT-ENV-04 Passed. k6 đã cài.",
            note,
        )

    def unauth(cid, desc, path, method="GET", accept="401,403", body=None, note=""):
        flags = [f"PATH={path}", f"METHOD={method}", f"ACCEPT={accept}"]
        if body:
            flags.append(f"BODY={body}")
        sla = [
            f"{method} {path} không token → status {{{accept}}}",
            "không 5xx",
            "body không stack trace",
            "checks 100%",
        ]
        return C(
            cid,
            desc,
            proc_k6(UNAUTH, cid, sla, flags, extra_steps=f"Không login. {method} /api/v1{path}"),
            " ; ".join(sla),
            "NFT-ENV-02 pass.",
            note,
        )

    add_feature(
        "ENV",
        "NFT-ENV — Cổng môi trường VPS (k6 local → 103.118.29.216)",
        "Xác nhận VPS sống, API HTTPS đúng host, login admin, smoke k6 trước PERF/LOAD/STRESS/SEC.",
        [
            (
                "Kết nối, DNS, login, smoke",
                [
                    C(
                        "NFT-ENV-01",
                        "IP thuần 103.118.29.216 ra trang mặc định NPM (không phải web app)",
                        "1. Mở trình duyệt.\n2. Vào http://103.118.29.216\n3. Chụp màn hình.\n4. Đối chiếu: tiêu đề Congratulations / Default Site / Nginx Proxy Manager.\n5. Đây là ĐÚNG hành vi NPM khi thiếu Host name — không Fail sản phẩm.",
                        "HTTP 200. Trang 'Congratulations! You've successfully started the Nginx Proxy Manager.' Không hiện logo/trang chủ VentourKids.",
                        "Có Internet.",
                        "NPM chưa gán default site cho IP. Web app dùng https://ventourkids.io.vn",
                    ),
                    C(
                        "NFT-ENV-01B",
                        "Mở web VentourKids đúng host HTTPS",
                        "1. Mở trình duyệt.\n2. Vào https://ventourkids.io.vn\n3. Xác nhận title VentourKids, có #root (SPA).\n4. Chụp trang chủ.\n5. Không dùng http://103.118.29.216 làm URL web cho các case PERF/WEB.",
                        "HTTP 200. Title VentourKids. Trang chủ/login app hiện, không phải NPM Congratulations.",
                        "DNS ventourkids.io.vn trỏ 103.118.29.216.",
                        "Web BASE: https://ventourkids.io.vn | API BASE: https://api.ventourkids.io.vn",
                    ),
                    C(
                        "NFT-ENV-02",
                        "DNS api.ventourkids.io.vn trỏ 103.118.29.216",
                        "1. nslookup api.ventourkids.io.vn\n2. Ghi Address. Phải là 103.118.29.216.",
                        "Name resolve đúng IP VPS.",
                        "DNS máy tester.",
                    ),
                    C(
                        "NFT-ENV-03",
                        "API public catalog HTTPS (không dùng IP/api)",
                        "1. curl.exe -sS -o NUL -w \"%{http_code} %{content_type}\\n\" --max-time 20 \"https://api.ventourkids.io.vn/api/v1/public/tour-packages?page=0&size=1\"\n2. curl.exe -sS --max-time 20 \"https://api.ventourkids.io.vn/api/v1/public/tour-packages?page=0&size=1\" | Select-Object -First 1\n3. Đối chứng sai: curl.exe \"http://103.118.29.216/api/v1/public/tour-packages?page=0&size=1\" → 404 HTML.",
                        "HTTPS host: 200 application/json. IP thuần /api = 404 (đúng, không Fail).",
                        "NFT-ENV-02.",
                        "BASE_URL k6 = https://api.ventourkids.io.vn",
                    ),
                    C(
                        "NFT-ENV-04",
                        "TLS certificate host API hợp lệ",
                        "curl.exe -v --max-time 20 \"https://api.ventourkids.io.vn/api/v1/public/tour-packages?page=0&size=1\" 2>&1 | Select-String -Pattern \"SSL|subject|issuer|expire|HTTP/\"",
                        "Handshake TLS thành công, không cần -k. HTTP 200.",
                        "NFT-ENV-03.",
                    ),
                    C(
                        "NFT-ENV-05",
                        "Login admin@test.vn một lần",
                        "Set-Content -Path $env:TEMP\\vk-login.json -Encoding ascii -Value '{\"identifier\":\"admin@test.vn\",\"password\":\"123456\",\"deviceId\":\"nft-env\"}'\ncurl.exe -sS -w \"\\nHTTP %{http_code}\\n\" --max-time 20 -X POST \"https://api.ventourkids.io.vn/api/v1/auth/login\" -H \"Content-Type: application/json\" --data-binary \"@$env:TEMP\\vk-login.json\"\nKhông dán token vào Excel/git.",
                        "HTTP 200, có data.accessToken.",
                        "NFT-ENV-03. VPS user: admin@test.vn / 123456.",
                        "admin.demo@seed.vn trên VPS này là 401.",
                    ),
                    C(
                        "NFT-ENV-06",
                        "Login sai mật khẩu không 5xx",
                        "Set-Content -Path $env:TEMP\\vk-bad.json -Encoding ascii -Value '{\"identifier\":\"admin@test.vn\",\"password\":\"wrong-pass\",\"deviceId\":\"nft-env-bad\"}'\ncurl.exe -sS -w \"\\nHTTP %{http_code}\\n\" -X POST \"https://api.ventourkids.io.vn/api/v1/auth/login\" -H \"Content-Type: application/json\" --data-binary \"@$env:TEMP\\vk-bad.json\"",
                        "HTTP 401 AUTH_BAD_CREDENTIALS. Không stack trace. Không khóa account chỉ với 1 lần sai.",
                        "NFT-ENV-05.",
                    ),
                    C(
                        "NFT-ENV-07",
                        "k6 auth smoke 5 VU × 1 phút",
                        proc_k6(
                            r"06-Testing\non-functional\k6\auth\smoke.test.js",
                            "NFT-ENV-07-auth-smoke",
                            ["checks gần 100%", "failed < 1%", "GET /auth/session 200", "SKIP_ACTUATOR=1"],
                        ),
                        "k6 exit 0. Session 200. failed < 1%.",
                        "NFT-ENV-05. Đã cài k6.",
                        "Dừng NFT nếu fail.",
                    ),
                    C(
                        "NFT-ENV-08",
                        "k6 booking smoke GET /bookings",
                        proc_k6(
                            r"06-Testing\non-functional\k6\booking\smoke.test.js",
                            "NFT-ENV-08-booking-smoke",
                            ["HTTP 200 (list rỗng OK)", "failed < 1%"],
                        ),
                        "GET /bookings 200.",
                        "NFT-ENV-07.",
                    ),
                    C(
                        "NFT-ENV-09",
                        "k6 catalog public smoke (1 phút, 5 VU)",
                        proc_k6(
                            EP,
                            "NFT-ENV-09-catalog-smoke",
                            ["200/204", "p95 ≤ 500 ms", "checks ≥ 95%"],
                            ["NFT_PROFILE=performance", "PATH=/public/tour-packages?page=0&size=12", "METHOD=GET", "AUTH=0", "ACCEPT=200,204", "P95=500"],
                            extra_steps="Public, không token.",
                        ),
                        "Public catalog 200/204. p95 ≤ 500 ms.",
                        "NFT-ENV-03.",
                    ),
                    C(
                        "NFT-ENV-10",
                        "k6 session sau login (smoke endpoint)",
                        proc_k6(
                            EP,
                            "NFT-ENV-10-session",
                            ["200", "p95 ≤ 400 ms"],
                            ["NFT_PROFILE=performance", "PATH=/auth/session", "METHOD=GET", "AUTH=1", "ACCEPT=200", "P95=400"],
                        ),
                        "GET /auth/session 200, p95 ≤ 400 ms.",
                        "NFT-ENV-07.",
                    ),
                ],
            ),
        ],
    )

    perf_auth = [
        ep("NFT-PERF-01", "Auth session baseline", "/auth/session", "performance", 400, "200"),
        ep("NFT-PERF-02", "Profile /me/profile baseline", "/me/profile", "performance", 500, "200,403"),
        ep("NFT-PERF-03", "Managed schools list baseline", "/managed-schools?page=0&size=20", "performance", 500, "200,204,403"),
    ]
    perf_catalog = [
        ep("NFT-PERF-04", "Public tour-packages page=0 size=12", "/public/tour-packages?page=0&size=12", "performance", 500, "200,204", auth=False),
        ep("NFT-PERF-05", "Public tour-packages size=50", "/public/tour-packages?page=0&size=50", "performance", 700, "200,204", auth=False),
        ep("NFT-PERF-06", "Public blog-posts", "/public/blog-posts?page=0&size=6", "performance", 500, "200,204", auth=False),
        ep("NFT-PERF-07", "Public contact-site", "/public/contact-site", "performance", 500, "200,204,404", auth=False),
        ep("NFT-PERF-08", "Public app-distribution", "/public/app-distribution", "performance", 500, "200,204,404", auth=False),
        ep("NFT-PERF-09", "Staff tour-packages", "/tour-packages?page=0&size=20", "performance", 500, "200,204,403"),
        ep("NFT-PERF-10", "Destinations list", "/destinations?page=0&size=20", "performance", 500, "200,204,403"),
        ep("NFT-PERF-11", "Activities list", "/activities?page=0&size=20", "performance", 500, "200,204,403"),
        ep("NFT-PERF-12", "Contract templates", "/contract-templates", "performance", 500, "200,204,403"),
    ]
    perf_booking = [
        ep("NFT-PERF-13", "Booking list size=20", "/bookings?page=0&size=20", "performance", 700, "200,204,403"),
        ep("NFT-PERF-14", "Booking list size=50", "/bookings?page=0&size=50", "performance", 700, "200,204,403"),
        ep("NFT-PERF-15", "Assignable sales", "/bookings/assignable-sales", "performance", 500, "200,204,403"),
        ep("NFT-PERF-16", "Assignable operators", "/bookings/assignable-operators", "performance", 500, "200,204,403"),
        ep("NFT-PERF-17", "Booking transfer-history", "/bookings/transfer-history", "performance", 500, "200,204,403"),
        ep("NFT-PERF-18", "Booking detail by id (setup lấy id)", "/bookings/{id}", "performance", 700, "200,403,404"),
        ep("NFT-PERF-19", "Booking history by id", "/bookings/{id}/history", "performance", 700, "200,403,404"),
        ep("NFT-PERF-20", "Roster students (PII)", "/bookings/{bookingId}/rosters/students?page=0&size=20", "performance", 700, "200,403,404"),
        ep("NFT-PERF-21", "Roster medical (Sensitive-PII)", "/bookings/{bookingId}/rosters/students/medical?page=0&size=20", "performance", 700, "200,403,404"),
        ep("NFT-PERF-22", "Roster accompanying", "/bookings/{bookingId}/rosters/accompanying", "performance", 700, "200,403,404"),
        ep("NFT-PERF-23", "Roster template download meta", "/bookings/{bookingId}/rosters/template", "performance", 1500, "200,403,404"),
    ]
    perf_ops = [
        ep("NFT-PERF-24", "Operation plans list", "/operation-plans?page=0&size=20", "performance", 500, "200,204,403"),
        ep("NFT-PERF-25", "Vehicle inspection failures", "/operation-plans/vehicle-inspection-failures", "performance", 500, "200,204,403"),
        ep("NFT-PERF-26", "Plan ready-check", "/operation-plans/{planId}/ready-check", "performance", 700, "200,403,404"),
        ep("NFT-PERF-27", "Plan vehicles", "/operation-plans/{planId}/vehicles", "performance", 500, "200,403,404"),
        ep("NFT-PERF-28", "Plan items", "/operation-plans/{planId}/plan-items", "performance", 500, "200,403,404"),
        ep("NFT-PERF-29", "Prep tasks", "/operation-plans/{planId}/prep-tasks", "performance", 500, "200,403,404"),
        ep("NFT-PERF-30", "Consent statuses", "/operation-plans/{planId}/consent-statuses", "performance", 500, "200,403,404"),
        ep("NFT-PERF-31", "Tour guides list", "/tour-guides?page=0&size=20", "performance", 500, "200,204,403"),
        ep("NFT-PERF-32", "Closing ready-check", "/operation-plans/{planId}/closing/ready-check", "performance", 700, "200,403,404"),
        ep("NFT-PERF-33", "Settlement", "/operation-plans/{planId}/settlement", "performance", 700, "200,403,404"),
    ]
    perf_track = [
        ep("NFT-PERF-34", "Tracking operations list", "/tracking/operations?page=0&size=20", "performance", 300, "200,204,403"),
        ep("NFT-PERF-35", "Tracking locations", "/tracking/locations", "performance", 300, "200,204,401,403"),
        ep("NFT-PERF-36", "Raw telemetry", "/tracking/raw-telemetry?page=0&size=20", "performance", 500, "200,204,403"),
        ep("NFT-PERF-37", "Tracking snapshot", "/tracking/operations/{planId}/snapshot", "performance", 500, "200,403,404"),
        ep("NFT-PERF-38", "Tracking staff", "/tracking/operations/{planId}/staff", "performance", 500, "200,403,404"),
        ep("NFT-PERF-39", "Tracking alerts", "/tracking/operations/{planId}/alerts", "performance", 500, "200,403,404"),
    ]
    perf_field = [
        ep("NFT-PERF-40", "Attendance active-tours", "/attendance/active-tours", "performance", 500, "200,204,403"),
        ep("NFT-PERF-41", "Attendance upcoming-tours", "/attendance/upcoming-tours", "performance", 500, "200,204,403"),
        ep("NFT-PERF-42", "Attendance tour-history", "/attendance/tour-history", "performance", 500, "200,204,403"),
        ep("NFT-PERF-43", "Attendance students of tour", "/attendance/active-tours/{tourId}/students", "performance", 500, "200,403,404"),
        ep("NFT-PERF-44", "Food allergy alerts", "/attendance/active-tours/{tourId}/food-allergy-alerts", "performance", 500, "200,403,404"),
        ep("NFT-PERF-45", "Attendance checkpoints", "/attendance/active-tours/{tourId}/checkpoints", "performance", 500, "200,403,404"),
        ep("NFT-PERF-46", "Incidents list", "/incidents?page=0&size=20", "performance", 500, "200,204,403"),
        ep("NFT-PERF-47", "Incidents my", "/incidents/my", "performance", 500, "200,204,403"),
        ep("NFT-PERF-48", "Management incidents", "/management/incidents?page=0&size=20", "performance", 500, "200,204,403"),
        ep("NFT-PERF-49", "Incident statistics", "/management/incidents/statistics", "performance", 500, "200,204,403"),
        ep("NFT-PERF-50", "Face students of tour", "/face/tours/{tourId}/students", "performance", 700, "200,403,404"),
        ep("NFT-PERF-51", "Face needs-enroll", "/face/tours/{tourId}/students/needs-enroll", "performance", 700, "200,403,404"),
    ]
    perf_media_noti = [
        ep("NFT-PERF-52", "Media review-queue", "/media/review-queue?page=0&size=20", "performance", 700, "200,204,403"),
        ep("NFT-PERF-53", "Search media", "/search/media?page=0&size=20", "performance", 1500, "200,204,403"),
        ep("NFT-PERF-54", "Search student images", "/search/students/images?page=0&size=20", "performance", 1500, "200,204,403"),
        ep("NFT-PERF-55", "Notifications inbox", "/notifications?page=0&size=20", "performance", 500, "200,204"),
        ep("NFT-PERF-56", "Notifications unread-count", "/notifications/unread-count", "performance", 400, "200"),
        ep("NFT-PERF-57", "Parent children (admin có thể 403)", "/parents/children", "performance", 500, "200,204,403"),
        ep("NFT-PERF-58", "AI config", "/ai/config", "performance", 500, "200,204", auth=False),
        ep(
            "NFT-PERF-59",
            "AI query POST",
            "/ai/query",
            "performance",
            1500,
            "200,202,400,429,503",
            auth=False,
            method="POST",
            extra='BODY mặc định {}. Có thể thêm -e BODY="{\\"message\\":\\"Goi y tour hoc sinh\\"}" nếu 400 validation.',
        ),
        ep("NFT-PERF-60", "Map4D autocomplete", "/map4d/place/autocomplete?input=ha%20noi", "performance", 1500, "200,400,401,403,502"),
    ]
    perf_admin = [
        ep("NFT-PERF-61", "Admin dashboard", "/admin/dashboard", "performance", 700, "200,403"),
        ep("NFT-PERF-62", "Admin roles", "/admin/roles", "performance", 500, "200,403"),
        ep("NFT-PERF-63", "Admin permissions", "/admin/permissions", "performance", 500, "200,403"),
        ep("NFT-PERF-64", "Admin audit-logs", "/admin/audit-logs?page=0&size=20", "performance", 700, "200,403"),
        ep("NFT-PERF-65", "Admin schools", "/admin/schools?page=0&size=20", "performance", 500, "200,403"),
        ep("NFT-PERF-66", "Admin sessions", "/admin/sessions", "performance", 500, "200,403"),
        ep("NFT-PERF-67", "Admin accounts", "/admin/accounts?page=0&size=20", "performance", 700, "200,403"),
        ep("NFT-PERF-68", "System policies", "/admin/system-policies", "performance", 500, "200,403"),
        ep("NFT-PERF-69", "Retention policies", "/admin/retention-policies", "performance", 500, "200,403"),
        ep("NFT-PERF-70", "Analytics overview", "/analytics", "performance", 700, "200,403,404"),
        C(
            "NFT-PERF-71",
            "Auth domain script (nhiều VU đọc session)",
            proc_k6(
                r"06-Testing\non-functional\k6\auth\load.test.js",
                "NFT-PERF-71-auth-domain",
                ["p95 ≤ 400 ms", "failed < 1%"],
                ["NFT_PROFILE=performance"],
            ),
            "p95 ≤ 400 ms; failed < 1%.",
            "NFT-PERF-01.",
        ),
        C(
            "NFT-PERF-72",
            "Catalog domain script public+staff",
            proc_k6(
                r"06-Testing\non-functional\k6\catalog\load.test.js",
                "NFT-PERF-72-catalog-domain",
                ["p95 ≤ 500 ms", "failed < 1%"],
                ["NFT_PROFILE=performance"],
            ),
            "Public 200/204; p95 ≤ 500 ms.",
            "NFT-PERF-04.",
        ),
    ]

    add_feature(
        "Performance",
        "NFT-PERF — Performance Testing (baseline 5 VU × 1 phút / endpoint)",
        "Đo p95 từng API P0/P1. Login 1 lần setup(). ACCEPT gồm 403/404 khi thiếu data/role trên VPS — Fail khi 5xx.",
        [
            ("Auth & profile", perf_auth),
            ("Catalog & public", perf_catalog),
            ("Booking, contract, roster PII", perf_booking),
            ("Operation plan & closing", perf_ops),
            ("Tracking GPS", perf_track),
            ("Attendance, incident, face", perf_field),
            ("Media, search, notification, AI", perf_media_noti),
            ("Admin & analytics + domain scripts", perf_admin),
        ],
    )

    def load_ep(cid, desc, path, p95, accept, auth=True, method="GET"):
        return ep(cid, desc, path, "report", p95, accept, auth=auth, method=method, pre="NFT-PERF cùng endpoint Passed. Không chạy 2 load song song.")

    add_feature(
        "Load",
        "NFT-LOAD — Load Testing (10→20 VU, profile report)",
        "Tải kỳ vọng ngày tour / catalog / inbox trên VPS. Không dùng NFT_PROFILE=full trừ cửa bảo trì.",
        [
            (
                "Auth, catalog, booking",
                [
                    load_ep("NFT-LOAD-01", "Auth session load", "/auth/session", 400, "200"),
                    load_ep("NFT-LOAD-02", "Profile load", "/me/profile", 500, "200,403"),
                    load_ep("NFT-LOAD-03", "Public packages load", "/public/tour-packages?page=0&size=12", 500, "200,204", auth=False),
                    load_ep("NFT-LOAD-04", "Public packages size=50 load", "/public/tour-packages?page=0&size=50", 700, "200,204", auth=False),
                    load_ep("NFT-LOAD-05", "Public blog load", "/public/blog-posts?page=0&size=6", 500, "200,204", auth=False),
                    load_ep("NFT-LOAD-06", "Staff catalog load", "/tour-packages?page=0&size=20", 500, "200,403"),
                    load_ep("NFT-LOAD-07", "Destinations load", "/destinations?page=0&size=20", 500, "200,403"),
                    load_ep("NFT-LOAD-08", "Bookings list load", "/bookings?page=0&size=20", 700, "200,403"),
                    load_ep("NFT-LOAD-09", "Booking detail load", "/bookings/{id}", 700, "200,403,404"),
                    load_ep("NFT-LOAD-10", "Roster students load", "/bookings/{bookingId}/rosters/students?page=0&size=20", 700, "200,403,404"),
                ],
            ),
            (
                "Ops, tracking, field",
                [
                    load_ep("NFT-LOAD-11", "Operation plans load", "/operation-plans?page=0&size=20", 500, "200,403"),
                    load_ep("NFT-LOAD-12", "Ready-check load", "/operation-plans/{planId}/ready-check", 700, "200,403,404"),
                    load_ep("NFT-LOAD-13", "Tracking operations load", "/tracking/operations?page=0&size=20", 300, "200,403"),
                    load_ep("NFT-LOAD-14", "Tracking snapshot load", "/tracking/operations/{planId}/snapshot", 500, "200,403,404"),
                    load_ep("NFT-LOAD-15", "Tracking locations load", "/tracking/locations", 300, "200,401,403"),
                    load_ep("NFT-LOAD-16", "Attendance active-tours load", "/attendance/active-tours", 500, "200,403"),
                    load_ep("NFT-LOAD-17", "Attendance students load", "/attendance/active-tours/{tourId}/students", 500, "200,403,404"),
                    load_ep("NFT-LOAD-18", "Incidents list load", "/incidents?page=0&size=20", 500, "200,403"),
                    load_ep("NFT-LOAD-19", "Incident statistics load", "/management/incidents/statistics", 500, "200,403"),
                    load_ep("NFT-LOAD-20", "Face tour students load", "/face/tours/{tourId}/students", 700, "200,403,404"),
                ],
            ),
            (
                "Media, notification, admin, mixed, soak",
                [
                    load_ep("NFT-LOAD-21", "Media review-queue load", "/media/review-queue?page=0&size=20", 700, "200,403"),
                    load_ep("NFT-LOAD-22", "Search media load", "/search/media?page=0&size=20", 1500, "200,403"),
                    load_ep("NFT-LOAD-23", "Search student images load", "/search/students/images?page=0&size=20", 1500, "200,403"),
                    load_ep("NFT-LOAD-24", "Notifications list load", "/notifications?page=0&size=20", 500, "200"),
                    load_ep("NFT-LOAD-25", "Unread-count load", "/notifications/unread-count", 400, "200"),
                    load_ep("NFT-LOAD-26", "Admin dashboard load", "/admin/dashboard", 700, "200,403"),
                    load_ep("NFT-LOAD-27", "Audit logs load", "/admin/audit-logs?page=0&size=20", 700, "200,403"),
                    C(
                        "NFT-LOAD-28",
                        "Mixed public + authenticated (full-app)",
                        proc_k6(
                            r"06-Testing\non-functional\k6\full-app\load.test.js",
                            "NFT-LOAD-28-mixed",
                            ["authenticated failed < 1%", "public 200/204/429/503", "p95 đọc ≤ 500 ms"],
                            ["NFT_PROFILE=report"],
                        ),
                        "Mixed pass; authenticated < 1% fail.",
                        "NFT-LOAD-01..07.",
                    ),
                    C(
                        "NFT-LOAD-29",
                        "Soak 10 VU × 5 phút",
                        proc_k6(
                            r"06-Testing\non-functional\k6\soak.test.js",
                            "NFT-LOAD-29-soak",
                            ["failed < 1%", "p95 ≤ 750 ms", "không 5xx sustained"],
                            ["NFT_PROFILE=report"],
                        ),
                        "Ổn định 5 phút.",
                        "NFT-LOAD-28. SKIP_ACTUATOR=1.",
                    ),
                    C(
                        "NFT-LOAD-30",
                        "Notification domain script",
                        proc_k6(
                            r"06-Testing\non-functional\k6\notification\load.test.js",
                            "NFT-LOAD-30-noti-domain",
                            ["p95 ≤ 500 ms", "failed < 1%"],
                            ["NFT_PROFILE=report"],
                        ),
                        "Inbox + unread-count chịu tải report.",
                        "NFT-LOAD-24.",
                    ),
                    C(
                        "NFT-LOAD-31",
                        "Tracking domain script",
                        proc_k6(
                            r"06-Testing\non-functional\k6\tracking\load.test.js",
                            "NFT-LOAD-31-tracking-domain",
                            ["p95 ≤ 300 ms nếu 200", "failed < 1%"],
                            ["NFT_PROFILE=report"],
                        ),
                        "Tracking list chịu tải ngày tour.",
                        "NFT-LOAD-13.",
                    ),
                    C(
                        "NFT-LOAD-32",
                        "Attendance domain script",
                        proc_k6(
                            r"06-Testing\non-functional\k6\attendance\load.test.js",
                            "NFT-LOAD-32-att-domain",
                            ["không 5xx", "p95 ≤ 500 ms khi 200"],
                            ["NFT_PROFILE=report"],
                        ),
                        "Attendance list chịu tải giờ điểm danh.",
                        "NFT-LOAD-16.",
                    ),
                ],
            ),
        ],
    )

    def st(cid, desc, path, accept, p95=2000, auth=True, method="GET"):
        return ep(
            cid,
            desc,
            path,
            "stress",
            p95,
            accept,
            auth=auth,
            method=method,
            pre="LOAD cùng nhóm Passed. Báo team trước khi stress VPS. Ctrl+C nếu 5xx hàng loạt.",
            note="stressVps 20→50→80 VU. Cấm NFT_PROFILE=full.",
        )

    add_feature(
        "Stress",
        "NFT-STRESS — Stress / spike (sức chịu tải ~80 VU)",
        "Tìm breaking point trên VPS. Ghi VU khi p95>2000ms hoặc failed tăng. Không DDoS.",
        [
            (
                "Stress theo module P0",
                [
                    st("NFT-STRESS-01", "Auth session stress", "/auth/session", "200"),
                    st("NFT-STRESS-02", "Public catalog stress", "/public/tour-packages?page=0&size=12", "200,204,429", auth=False),
                    st("NFT-STRESS-03", "Public blog stress", "/public/blog-posts?page=0&size=6", "200,204,429", auth=False),
                    st("NFT-STRESS-04", "Bookings list stress", "/bookings?page=0&size=20", "200,403,429"),
                    st("NFT-STRESS-05", "Roster students stress", "/bookings/{bookingId}/rosters/students?page=0&size=20", "200,403,404,429"),
                    st("NFT-STRESS-06", "Operation plans stress", "/operation-plans?page=0&size=20", "200,403,429"),
                    st("NFT-STRESS-07", "Tracking operations stress", "/tracking/operations?page=0&size=20", "200,403,429"),
                    st("NFT-STRESS-08", "Tracking snapshot stress", "/tracking/operations/{planId}/snapshot", "200,403,404,429"),
                    st("NFT-STRESS-09", "Attendance active-tours stress", "/attendance/active-tours", "200,403,429"),
                    st("NFT-STRESS-10", "Notifications unread stress", "/notifications/unread-count", "200,429"),
                    st("NFT-STRESS-11", "Notifications inbox stress", "/notifications?page=0&size=20", "200,429"),
                    st("NFT-STRESS-12", "Media review-queue stress", "/media/review-queue?page=0&size=20", "200,403,429"),
                    st("NFT-STRESS-13", "Search student images stress", "/search/students/images?page=0&size=20", "200,403,429,503", p95=2500),
                    st("NFT-STRESS-14", "Admin dashboard stress", "/admin/dashboard", "200,403,429"),
                    st("NFT-STRESS-15", "Admin audit-logs stress", "/admin/audit-logs?page=0&size=20", "200,403,429"),
                    C(
                        "NFT-STRESS-16",
                        "Auth stress.test.js (session, threshold nới)",
                        proc_k6(
                            r"06-Testing\non-functional\k6\auth\stress.test.js",
                            "NFT-STRESS-16-auth-script",
                            ["failed < 5%", "p95 < 2000 ms phần lớn thời gian", "ghi breaking point"],
                            ["NFT_PROFILE=stress"],
                            extra_steps="Chỉ GET session, không login storm.",
                        ),
                        "Ghi VU khi vỡ SLA.",
                        "NFT-STRESS-01.",
                    ),
                    C(
                        "NFT-STRESS-17",
                        "DB pool booking stress",
                        proc_k6(
                            r"06-Testing\non-functional\scalability\db-pool-stress.test.js",
                            "NFT-STRESS-17-db-pool",
                            ["failed < 5%", "p95 < 2500 ms", "API không sập"],
                            ["NFT_PROFILE=stress"],
                        ),
                        "Sau hạ tải GET /bookings vẫn 200.",
                        "NFT-STRESS-04.",
                    ),
                    C(
                        "NFT-STRESS-18",
                        "Spike tracking 5→80→5 VU",
                        proc_k6(
                            r"06-Testing\non-functional\reliability\spike.test.js",
                            "NFT-STRESS-18-spike",
                            ["trong spike p95 < 3000 ms chấp nhận", "sau hạ tải failed giảm", "không restart tay"],
                            ["NFT_PROFILE=report"],
                        ),
                        "Hồi phục sau spike.",
                        "NFT-STRESS-07.",
                    ),
                    C(
                        "NFT-STRESS-19",
                        "Telemetry burst (tuỳ device secret)",
                        proc_k6(
                            r"06-Testing\non-functional\scalability\kafka-burst.test.js",
                            "NFT-STRESS-19-telemetry",
                            ["401/403 có kiểm soát → N/A nếu chưa có secret", "nếu có secret: 200/201/202, không 5xx hàng loạt"],
                            ["TRACKING_DEVICE_CODE=K6-BURST-001"],
                            extra_steps="Nếu có secret: thêm -e TRACKING_DEVICE_SECRET=<secret>",
                        ),
                        "Burst ingest không hạ API.",
                        "Không POST telemetry giả HMAC nếu không được phép.",
                    ),
                    C(
                        "NFT-STRESS-20",
                        "AI query stress (kiểm soát 429/503)",
                        proc_k6(
                            EP,
                            "NFT-STRESS-20-ai",
                            ["status 200/202/400/429/503", "không 5xx kéo dài"],
                            ["NFT_PROFILE=stress", "PATH=/ai/query", "METHOD=POST", "AUTH=0", "ACCEPT=200,202,400,429,503", "P95=2500", 'BODY={"message":"Goi y tour hoc sinh"}'],
                        ),
                        "AI không 5xx; 429/503 là kiểm soát tải.",
                        "NFT-PERF-59.",
                    ),
                ],
            ),
        ],
    )

    add_feature(
        "Security",
        "NFT-SEC — Security Testing bằng k6 (JWT, RBAC, IDOR, PII, unauth matrix)",
        "Mỗi API nhạy cảm phải chặn anonymous. 401/403 là Pass. 200 không token = Fail. 5xx = Fail.",
        [
            (
                "JWT, session, rate-limit, headers",
                [
                    C(
                        "NFT-SEC-01",
                        "JWT thiếu / sai / hợp lệ (session)",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\jwt.test.js",
                            "NFT-SEC-01-jwt",
                            ["missing 401/403", "malformed 401/403 không lộ secret", "valid 200 + data", "checks 100%"],
                        ),
                        "Thiếu/sai JWT bị từ chối; token hợp lệ đọc session.",
                        "NFT-ENV-05.",
                    ),
                    C(
                        "NFT-SEC-02",
                        "Refresh token hợp lệ + refresh giả + logout",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\refresh-logout.test.js",
                            "NFT-SEC-02-refresh-logout",
                            ["refresh 200 + accessToken mới", "refresh giả 400/401/403", "logout không 5xx", "nếu session vẫn 200 sau logout → note blacklist"],
                        ),
                        "Refresh/logout hành vi kiểm soát, không 5xx.",
                        "NFT-SEC-01.",
                    ),
                    C(
                        "NFT-SEC-03",
                        "Rate-limit login sai (identifier giả)",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\rate-limit.test.js",
                            "NFT-SEC-03-rate-limit",
                            ["≥ 1 HTTP 429 / 25 attempts", "không khóa admin@test.vn"],
                            ["RATE_LIMIT_IDENTIFIER=nft-ratelimit-notexist@test.vn", "ATTEMPTS=25"],
                            extra_steps="Đợi 2–5 phút trước PERF/LOAD.",
                        ),
                        "Có 429. Admin vẫn login sau khi đợi.",
                        "Chạy trước load, sau smoke.",
                    ),
                    unauth("NFT-SEC-04", "GET /auth/session không token", "/auth/session"),
                    unauth("NFT-SEC-05", "GET /me/profile không token", "/me/profile"),
                    unauth("NFT-SEC-06", "POST /auth/refresh body rỗng", "/auth/refresh", method="POST", accept="400,401,403", body="{}"),
                    unauth("NFT-SEC-07", "POST /auth/logout không token", "/auth/logout", method="POST", accept="200,204,400,401,403"),
                    C(
                        "NFT-SEC-08",
                        "Security headers web + public API",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\headers.test.js",
                            "NFT-SEC-08-headers",
                            ["web/API reachable", "nếu thiếu header: Failed+note, không chặn case khác"],
                        ),
                        "Có X-Content-Type-Options hoặc X-Frame-Options hoặc Referrer-Policy/CSP. Thiếu = Failed+note.",
                        "NFT-ENV-01.",
                    ),
                    C(
                        "NFT-SEC-09",
                        "Swagger / OpenAPI không lộ secret (tắt hoặc public sạch)",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\swagger.test.js",
                            "NFT-SEC-09-swagger",
                            ["không 5xx", "401/403/404 = Pass (đã tắt)", "nếu 200: không có jwt secret / DB password; ghi note prod nên tắt"],
                        ),
                        "Swagger tắt hoặc không chứa secret.",
                        "BASE_URL HTTPS API host.",
                    ),
                ],
            ),
            (
                "Public PII & catalog",
                [
                    C(
                        "NFT-SEC-10",
                        "Public tour-packages không lộ PII/token",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\public-pii.test.js",
                            "NFT-SEC-10-pii",
                            ["200/204 JSON", "không parent email/phone, accessToken, password"],
                        ),
                        "Catalog public sạch PII.",
                        "NFT-ENV-03.",
                    ),
                    unauth("NFT-SEC-11", "GET /tour-packages (staff) không token", "/tour-packages?page=0&size=5"),
                    unauth("NFT-SEC-12", "GET /destinations không token", "/destinations?page=0&size=5"),
                    unauth("NFT-SEC-13", "GET /activities không token", "/activities?page=0&size=5"),
                    unauth("NFT-SEC-14", "GET /blog-posts (staff) không token", "/blog-posts?page=0&size=5"),
                    unauth("NFT-SEC-15", "GET /contract-templates không token", "/contract-templates"),
                ],
            ),
            (
                "Booking, roster PII, contract",
                [
                    unauth("NFT-SEC-16", "GET /bookings không token", "/bookings"),
                    unauth("NFT-SEC-17", "GET /bookings/{fake} không token", "/bookings/00000000-0000-4000-8000-00000000eeee"),
                    unauth("NFT-SEC-18", "GET roster students không token", "/bookings/00000000-0000-4000-8000-00000000eeee/rosters/students"),
                    unauth("NFT-SEC-19", "GET roster medical không token", "/bookings/00000000-0000-4000-8000-00000000eeee/rosters/students/medical"),
                    unauth("NFT-SEC-20", "GET roster notes không token", "/bookings/00000000-0000-4000-8000-00000000eeee/rosters/students/notes"),
                    unauth("NFT-SEC-21", "GET accompanying không token", "/bookings/00000000-0000-4000-8000-00000000eeee/rosters/accompanying"),
                    unauth("NFT-SEC-22", "POST roster import không token", "/bookings/00000000-0000-4000-8000-00000000eeee/rosters/import", method="POST", accept="401,403,415"),
                    C(
                        "NFT-SEC-23",
                        "IDOR roster/medical/media/incidents (admin setup + parent nếu có)",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\idor.test.js",
                            "NFT-SEC-23-idor",
                            ["anonymous roster 401/403", "parent không dump medical", "parent không review-queue", "incidents không 5xx"],
                            ["PARENT_USER_IDENTIFIER=parent@test.vn", "PARENT_USER_PASSWORD=123456"],
                            extra_steps="Parent login fail trên VPS → N/A nhánh parent, không Fail giả.",
                        ),
                        "Không IDOR roster PII.",
                        "NFT-SEC-01. VPS có thể chưa có PARENT.",
                    ),
                ],
            ),
            (
                "Tracking, notification, attendance, incident",
                [
                    C(
                        "NFT-SEC-24",
                        "Tracking/telemetry/notification unauth gói",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\tracking-authz.test.js",
                            "NFT-SEC-24-tracking-authz",
                            ["list/snapshot/locations 401/403", "telemetry POST 401/403", "notifications 401/403"],
                        ),
                        "Anonymous không xem vị trí / inbox.",
                        "P0 vị trí trẻ.",
                    ),
                    unauth("NFT-SEC-25", "GET /tracking/operations không token", "/tracking/operations"),
                    unauth("NFT-SEC-26", "GET /tracking/locations không token", "/tracking/locations"),
                    unauth("NFT-SEC-27", "GET /tracking/raw-telemetry không token", "/tracking/raw-telemetry"),
                    unauth("NFT-SEC-28", "GET tracking snapshot không token", "/tracking/operations/00000000-0000-4000-8000-00000000ffff/snapshot"),
                    unauth("NFT-SEC-29", "GET tracking alerts không token", "/tracking/operations/00000000-0000-4000-8000-00000000ffff/alerts"),
                    unauth("NFT-SEC-30", "POST telemetry không token", "/tracking/telemetry", method="POST", body='{"deviceCode":"X","latitude":21,"longitude":105}'),
                    unauth("NFT-SEC-31", "POST telemetry batch không token", "/tracking/telemetry/batch", method="POST", body="[]"),
                    unauth("NFT-SEC-32", "GET /notifications không token", "/notifications"),
                    unauth("NFT-SEC-33", "GET unread-count không token", "/notifications/unread-count"),
                    unauth("NFT-SEC-34", "PATCH read-all không token", "/notifications/read-all", method="PATCH"),
                    unauth("NFT-SEC-35", "GET attendance active-tours không token", "/attendance/active-tours"),
                    unauth("NFT-SEC-36", "GET attendance students không token", "/attendance/active-tours/00000000-0000-4000-8000-00000000aaaa/students"),
                    unauth("NFT-SEC-37", "GET food-allergy-alerts không token", "/attendance/active-tours/00000000-0000-4000-8000-00000000aaaa/food-allergy-alerts"),
                    unauth("NFT-SEC-38", "GET /incidents không token", "/incidents"),
                    unauth("NFT-SEC-39", "GET /incidents/my không token", "/incidents/my"),
                    unauth("NFT-SEC-40", "GET management incidents không token", "/management/incidents"),
                    unauth("NFT-SEC-41", "POST create incident không token", "/incidents", method="POST", body="{}"),
                ],
            ),
            (
                "Face, offline, parent, media, search, admin RBAC",
                [
                    C(
                        "NFT-SEC-42",
                        "Face / offline / parent / consent token giả",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\sensitive-unauth.test.js",
                            "NFT-SEC-42-sensitive",
                            ["face/offline/parent 401/403/404", "public consent fake token 400/401/403/404", "không 5xx"],
                        ),
                        "Biometric/offline/parent bị chặn anonymous.",
                        "P0 biometric.",
                    ),
                    unauth("NFT-SEC-43", "GET /media/review-queue không token", "/media/review-queue"),
                    unauth("NFT-SEC-44", "GET /search/media không token", "/search/media"),
                    unauth("NFT-SEC-45", "GET /search/students/images không token", "/search/students/images"),
                    unauth("NFT-SEC-46", "GET /parents/children không token", "/parents/children"),
                    unauth("NFT-SEC-47", "GET /offline không GET — POST /offline/sync", "/offline/sync", method="POST", body='{"commands":[]}'),
                    unauth("NFT-SEC-48", "GET /admin/dashboard không token", "/admin/dashboard"),
                    unauth("NFT-SEC-49", "GET /admin/audit-logs không token", "/admin/audit-logs"),
                    unauth("NFT-SEC-50", "GET /admin/accounts không token", "/admin/accounts"),
                    unauth("NFT-SEC-51", "GET /admin/dev/mode không token", "/admin/dev/mode"),
                    C(
                        "NFT-SEC-52",
                        "Admin matrix: anon 401/403 + admin 200",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\admin-matrix.test.js",
                            "NFT-SEC-52-admin-matrix",
                            ["mỗi path admin: anon 401/403", "admin token 200/204/404", "không 5xx"],
                        ),
                        "RBAC admin trên dashboard/roles/audit/schools/sessions/accounts/policies.",
                        "NFT-SEC-01 + admin@test.vn.",
                    ),
                    C(
                        "NFT-SEC-53",
                        "Parent không gọi admin API (RBAC)",
                        proc_k6(
                            r"06-Testing\non-functional\k6\security\rbac.test.js",
                            "NFT-SEC-53-parent-rbac",
                            ["nếu parent login được: admin API 401/403", "nếu Parent login failed: N/A"],
                            ["PARENT_USER_IDENTIFIER=parent@test.vn", "PARENT_USER_PASSWORD=123456"],
                        ),
                        "Parent bị chặn admin. Thiếu user PARENT = N/A.",
                        "VPS hiện có thể chưa có parent@test.vn.",
                    ),
                    unauth("NFT-SEC-54", "GET /admin/ai-chatbot không token", "/admin/ai-chatbot"),
                    unauth("NFT-SEC-55", "GET operation-plans không token", "/operation-plans"),
                    unauth("NFT-SEC-56", "GET closing không token", "/operation-plans/00000000-0000-4000-8000-00000000ffff/closing"),
                    unauth("NFT-SEC-57", "GET /analytics không token", "/analytics"),
                    unauth("NFT-SEC-58", "GET /tour-guides không token", "/tour-guides"),
                    unauth("NFT-SEC-59", "GET field-invitations không token", "/operation-plans/00000000-0000-4000-8000-00000000ffff/field-invitations"),
                    unauth("NFT-SEC-60", "GET parent-invitations không token", "/operation-plans/00000000-0000-4000-8000-00000000ffff/parent-invitations"),
                ],
            ),
        ],
    )
