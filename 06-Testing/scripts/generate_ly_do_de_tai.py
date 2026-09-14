# -*- coding: utf-8 -*-
"""Generate the topic-rationale Word file for VentourKids defense."""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = Path(__file__).resolve().parents[1] / "Ly_do_Nhu_cau_Gioi_thieu_De_tai_VentourKids.docx"

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
ACCENT = RGBColor(0xC0, 0x39, 0x2B)
MUTED = RGBColor(0x4A, 0x4A, 0x4A)
HEADER_BG = "1F3A5F"
ROW_ALT = "F4F7FB"


def set_run_font(run, name="Times New Roman", size=13, bold=False, italic=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def set_paragraph_format(p, after=6, before=0, first_line=None, align=None, line=1.15):
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = line
    if first_line is not None:
        pf.first_line_indent = Cm(first_line)
    if align is not None:
        p.alignment = align


def add_heading_styled(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        set_run_font(run, size=16 if level == 1 else 14 if level == 2 else 13, bold=True, color=NAVY)
    h.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    h.paragraph_format.space_after = Pt(8)
    return h


def add_body(doc, text, first_line=0.75):
    p = doc.add_paragraph()
    set_paragraph_format(p, after=8, first_line=first_line, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    run = p.add_run(text)
    set_run_font(run)
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    set_paragraph_format(p, after=4, first_line=0)
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        set_run_font(r1, bold=True)
        r2 = p.add_run(text)
        set_run_font(r2)
    else:
        r = p.add_run(text)
        set_run_font(r)
    return p


def shade_cell(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcPr.append(shd)
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")


def set_cell_text(cell, text, bold=False, size=11, color=None, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    set_paragraph_format(p, after=2, before=2, first_line=0, line=1.08)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, color=color)


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_text(cell, h, bold=True, size=11, color=RGBColor(255, 255, 255), align=WD_ALIGN_PARAGRAPH.CENTER)
        shade_cell(cell, HEADER_BG)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            set_cell_text(cell, val, size=11)
            if r_idx % 2 == 1:
                shade_cell(cell, ROW_ALT)
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return table


def add_caption(doc, text):
    p = doc.add_paragraph()
    set_paragraph_format(p, after=10, before=2, first_line=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    run = p.add_run(text)
    set_run_font(run, size=11, italic=True, color=MUTED)


def add_quote(doc, text, source):
    p = doc.add_paragraph()
    set_paragraph_format(p, after=2, first_line=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    p.paragraph_format.left_indent = Cm(1)
    p.paragraph_format.right_indent = Cm(0.5)
    run = p.add_run("“" + text + "”")
    set_run_font(run, size=12, italic=True, color=MUTED)
    p2 = doc.add_paragraph()
    set_paragraph_format(p2, after=10, first_line=0, align=WD_ALIGN_PARAGRAPH.RIGHT)
    p2.paragraph_format.right_indent = Cm(0.5)
    r2 = p2.add_run(source)
    set_run_font(r2, size=11, italic=True, color=MUTED)


def build():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2)
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)

    # Cover
    p = doc.add_paragraph()
    set_paragraph_format(p, after=4, first_line=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("SEP490 — Nhóm G70")
    set_run_font(r, size=12, bold=True, color=NAVY)

    p = doc.add_paragraph()
    set_paragraph_format(p, after=12, first_line=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("BẢN TRÌNH BÀY LÝ DO ĐỀ TÀI")
    set_run_font(r, size=14, bold=True, color=NAVY)

    p = doc.add_paragraph()
    set_paragraph_format(p, after=6, first_line=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("VentourKids — Kids’ Tour Booking and Monitoring System (KTBMS)")
    set_run_font(r, size=18, bold=True, color=NAVY)

    p = doc.add_paragraph()
    set_paragraph_format(p, after=4, first_line=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("Giới thiệu đề tài · Nhu cầu thực tế · Vì sao phải số hóa từ booking đến hết tour")
    set_run_font(r, size=12, italic=True, color=MUTED)

    p = doc.add_paragraph()
    set_paragraph_format(p, after=16, first_line=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("Tài liệu hỗ trợ bảo vệ / giải trình hội đồng  ·  Tháng 9/2026")
    set_run_font(r, size=11, color=MUTED)

    # Box thesis
    p = doc.add_paragraph()
    set_paragraph_format(p, after=12, first_line=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    r = p.add_run(
        "Luận điểm trung tâm: Tour học sinh không phải hai việc rời — “đặt chỗ” rồi mới “đi tour”. "
        "Đó là một chuỗi trách nhiệm. Hiện nay chuỗi này bắt đầu đã vỡ: khâu booking đang làm bằng "
        "điện thoại, Zalo, email, file Word, bản scan hợp đồng — nhiều bước thủ công, nhiều kênh, "
        "không có một phiên bản cam kết duy nhất. Khi sĩ số, ngày đi, số xe đổi trên Zalo, đề xuất "
        "và hợp đồng không đổi theo. Vận hành (roster, xe, điểm danh) vì thế không biết mình đang "
        "thực hiện đúng cái gì đã ký. VentourKids cần thiết vì số hóa đường ống dữ liệu trách nhiệm "
        "từ lúc trường gửi nhu cầu đến lúc tour kết thúc — không vì tiêu chuẩn quốc tế, không vì "
        "bán phần mềm ra nước ngoài."
    )
    set_run_font(r, size=13, italic=False, color=NAVY)

    # 1
    add_heading_styled(doc, "1. Giới thiệu đề tài", 1)
    add_body(
        doc,
        "VentourKids (KTBMS) là nền tảng số cho tour trải nghiệm do nhà trường tổ chức, thực thi "
        "qua công ty tour / đơn vị hoạt động trải nghiệm. Hệ thống không phải website bán tour đại trà, "
        "cũng không phải ứng dụng theo dõi GPS từng trẻ. Đây là nền tảng B2B/B2B2C: trường và công ty "
        "tour dùng web để đặt tour, ký hợp đồng, lập roster, phân xe–HDV; giáo viên, hướng dẫn viên và "
        "phụ huynh dùng mobile để điểm danh, theo dõi xe, nhận thông báo và xem tiến trình chuyến đi.",
    )
    add_body(
        doc,
        "Đối tượng phục vụ là Scenario A: hoạt động nằm trong kế hoạch giáo dục nhà trường, trường "
        "giữ trách nhiệm tổ chức, lữ hành thực hiện logistics theo hợp đồng kinh tế. Scenario B "
        "(ban phụ huynh tự tổ chức, trường không duyệt) nằm ngoài phạm vi sản phẩm.",
    )
    add_body(
        doc,
        "Vòng đời sản phẩm bám đúng nghiệp vụ thật, không cắt khúc:",
        first_line=0.75,
    )
    add_bullet(doc, "Trường gửi nhu cầu / sale tiếp nhận (kênh ONLINE trên hệ thống hoặc OFFLINE qua Zalo–điện thoại).")
    add_bullet(doc, "Tư vấn → đề xuất (proposal) có phiên bản → chấp nhận → soạn và duyệt hợp đồng → CONFIRMED.")
    add_bullet(doc, "Upload roster (biến số lượng trên hợp đồng thành danh tính học sinh) → ủy quyền giấy → lập kế hoạch xe/HDV/checkpoint.")
    add_bullet(doc, "Cổng READY: chưa đủ điều kiện thì không START.")
    add_bullet(doc, "Thực địa: điểm danh checkpoint (face hỗ trợ + đếm tay bắt buộc), tracking xe, sự cố, media theo quyền.")
    add_bullet(doc, "Đóng tour: dừng theo dõi, báo cáo, vòng đời dữ liệu trẻ em (retention / ẩn danh).")
    add_body(
        doc,
        "Nguyên tắc xương sống: giai đoạn thương mại cam kết SỐ LƯỢNG (80 học sinh, 2 xe, giá, chương trình). "
        "Giai đoạn vận hành gán DANH TÍNH (78 em cụ thể, xe biển số nào, HDV nào). Nếu khâu booking làm tay "
        "và phân tán kênh, con số đã cam kết không bao giờ thành nguồn sự thật cho hiện trường.",
    )

    # 2
    add_heading_styled(doc, "2. Lý do chọn đề tài", 1)
    add_heading_styled(doc, "2.1 Việc đang phải làm — không invent thị trường", 2)
    add_body(
        doc,
        "Hoạt động trải nghiệm, hướng nghiệp là thành phần của Chương trình giáo dục phổ thông 2018. "
        "Nhà trường phải tổ chức; đa số trường thành phố thuê đơn vị bên ngoài (lữ hành, nông trại giáo dục, "
        "trung tâm STEM). Nhu cầu không phải “có nên đi tour hay không”, mà là làm sao tổ chức được việc "
        "đã nằm trong chương trình mà không để mất kiểm soát khi đoàn ra khỏi cổng trường.",
    )
    add_quote(
        doc,
        "Không ai muốn tổ chức và chịu trách nhiệm khi học sinh đi trải nghiệm ngoài nhà trường vì các vấn đề "
        "liên quan đến sức khỏe học sinh vô cùng phức tạp… Thế nhưng, chương trình có chẳng nhẽ lại không thực hiện?",
        "— Hiệu trưởng trường công lập tại Hà Nội, VietNamNet, 04/04/2023",
    )

    add_heading_styled(doc, "2.2 An toàn tour học sinh = phối hợp trường–công ty tour, bắt đầu từ lúc đặt", 2)
    add_body(
        doc,
        "Trách nhiệm bị chia: Hiệu trưởng chịu trách nhiệm tổ chức và an toàn HĐTN (Thông tư 28/2020, 32/2020); "
        "giáo viên giám sát hiện trường; công ty lữ hành chịu xe, suất ăn, HDV, bảo hiểm (Luật Du lịch 2017). "
        "Khi sự cố, cơ quan điều tra hỏi hai hồ sơ gốc: hợp đồng đã ký và kế hoạch đã duyệt. Nếu hai hồ sơ đó "
        "được soạn bằng Word, gửi Zalo, sửa miệng, thì không còn “một cam kết” để đối chiếu với những gì đã xảy ra trên xe.",
    )
    add_body(
        doc,
        "Vì vậy đề tài không bắt đầu từ GPS. Đề tài bắt đầu từ chỗ hai bên thống nhất đi bao nhiêu em, ngày nào, "
        "chương trình gì, xe nào, điều kiện hủy–bảo hiểm thế nào — tức khâu booking–proposal–hợp đồng. "
        "Khâu này hiện đang là khâu thủ công và đa kênh nhất trong toàn bộ vòng đời.",
    )

    add_heading_styled(doc, "2.3 Công cụ hiện tại cắt chuỗi; booking là nhát cắt đầu tiên", 2)
    add_body(
        doc,
        "Quan sát thực tế và trao đổi với thầy Cao Xuân Hùng (Hiệu trưởng Trường Tiểu học Diên Thạnh) cùng "
        "ông Tâm (Giám đốc Công ty du lịch Bình An Việt) cho thấy trường và công ty tour đã “số hóa từng mảnh”: "
        "Google Form thu đăng ký, Excel sĩ số, Word đề xuất, Zalo trao đổi, ảnh chụp hợp đồng đóng dấu. "
        "Từng mảnh có vẻ hiện đại, nhưng không mảnh nào giữ được cam kết xuyên suốt. Đề tài được chọn vì "
        "chỗ trống không phải thiếu chat, mà thiếu một hệ thống giữ đúng phiên bản booking cho đến hết tour.",
    )

    # 3 — THE CORE: booking AS-IS
    add_heading_styled(doc, "3. Nhu cầu — khâu booking đang thủ công và đa kênh", 1)
    add_body(
        doc,
        "Đây là phần then chốt để chứng minh nhu cầu, và là chỗ Report 1 dễ bị hiểu nhầm thành “chỉ cần app "
        "an toàn lúc đi”. Thực tế, trước khi xe lăn bánh, đã có một vòng đời thương mại dài, gần như toàn bộ "
        "làm tay, chạy song song trên nhiều kênh liên lạc. Mỗi kênh giữ một mảnh sự thật khác nhau.",
    )

    add_heading_styled(doc, "3.1 Các kênh đang dùng đồng thời (AS-IS)", 2)
    add_table(
        doc,
        ["Kênh", "Dùng để làm gì", "Hệ quả khi đứng một mình"],
        [
            [
                "Điện thoại / gặp trực tiếp",
                "Trường gọi sale: “khoảng 80 em, tháng 4, muốn đi nông trại”",
                "Nhu cầu không được ghi thành bản ghi; sale nhớ hoặc ghi giấy/note cá nhân",
            ],
            [
                "Zalo / Messenger",
                "Đổi ngày, đổi sĩ số, gửi file, “ok em nhé”, hỏi giá, gửi ảnh hợp đồng đóng dấu",
                "Tin quan trọng chìm trong chat lớp/chat sale; không có phiên bản; không audit",
            ],
            [
                "Email",
                "Gửi đề xuất Word, hợp đồng PDF khi cần “cho có dấu vết”",
                "Lệch với những gì vừa chốt trên Zalo cùng buổi",
            ],
            [
                "File Word / Excel máy sale",
                "Soạn proposal, bảng giá, danh sách tạm, lịch xe",
                "Nhiều file v1–v4; không biết file nào đang hiệu lực",
            ],
            [
                "Giấy + dấu + bản scan",
                "In hợp đồng, trường ký đóng dấu, chụp ảnh gửi lại",
                "Nội dung giấy có thể đã cũ so với thỏa thuận miệng mới nhất",
            ],
            [
                "Google Form / Excel trường",
                "Thu sĩ số, dị ứng, số điện thoại phụ huynh sau khi “đã chốt”",
                "Roster ra đời trễ và tách khỏi hợp đồng; thêm–bớt em không cập nhật xe/ăn",
            ],
        ],
        col_widths=[4.2, 6.4, 6.0],
    )
    add_caption(doc, "Bảng 1. Khâu booking hiện không thiếu công cụ — thiếu một kênh duy nhất giữ cam kết.")

    add_heading_styled(doc, "3.2 Chuỗi bước thủ công từ lúc trường có nhu cầu đến lúc CONFIRMED", 2)
    add_body(
        doc,
        "Một booking học sinh điển hình hiện nay không phải “bấm đặt chỗ”. Đó là 10–12 bước, lặp lại khi "
        "trường đổi ý, và gần như bước nào cũng đổi kênh:",
    )
    add_table(
        doc,
        ["Bước", "Việc làm tay", "Kênh", "Rủi ro vận hành nảy sinh ngay tại bước này"],
        [
            [
                "1",
                "Trường phát sinh nhu cầu (khối, sĩ số ước tính, tháng đi, loại hình)",
                "Zalo / gọi sale",
                "Sĩ số là “khoảng”; không có mã booking; dễ quên",
            ],
            [
                "2",
                "Sale ghi nhận, hỏi thêm ngày, điểm đến, xe, ăn, ngủ",
                "Zalo + điện thoại",
                "Yêu cầu đặc biệt (dị ứng, HS cần giám sát) nằm rải tin nhắn",
            ],
            [
                "3",
                "Sale kiểm tra lịch, sức chứa, giá, đối tác điểm đến",
                "Excel nội bộ / đầu người",
                "Hai trường trùng ngày tranh cùng xe/HDV mà không ai thấy",
            ],
            [
                "4",
                "Soạn đề xuất: chương trình, giá, số xe, điều kiện",
                "Word, gửi Zalo/email",
                "Không có “một proposal đang hiệu lực”",
            ],
            [
                "5",
                "Trường góp ý: đổi ngày, bớt em, xin giảm giá, thêm điểm",
                "Zalo",
                "Sale sửa file; bản cũ vẫn nằm trong máy hiệu phó",
            ],
            [
                "6",
                "Lặp bước 4–5 (v2, v3, v4…)",
                "Zalo + Word",
                "Các bên đọc khác bản; “ok” không gắn với file cụ thể",
            ],
            [
                "7",
                "Chấp nhận miệng / “cô gửi em hợp đồng”",
                "Zalo / điện thoại",
                "Không timestamp, không người duyệt, không log",
            ],
            [
                "8",
                "Soạn hợp đồng từ đề xuất (thường copy tay)",
                "Word",
                "Lệch giá, lệch chương trình, thiếu điều khoản hủy/bảo hiểm",
            ],
            [
                "9",
                "In, chuyển trường ký–đóng dấu, chụp/scan gửi lại",
                "Giấy + Zalo ảnh",
                "Ảnh mờ, thiếu trang, ký trước khi quản lý nội bộ duyệt",
            ],
            [
                "10",
                "Lưu file scan vào máy / Drive cá nhân",
                "Máy sale / nhóm Zalo",
                "Khi sự cố không tìm ra bản đã ký theo đúng đoàn",
            ],
            [
                "11",
                "Báo “chốt”, bắt đầu xin list học sinh",
                "Zalo → Excel riêng",
                "Thương mại xong, vận hành mở file trắng — đứt chuỗi",
            ],
            [
                "12",
                "Đổi sĩ số sát ngày: “thêm 5 em lớp 4A”",
                "Zalo",
                "Hợp đồng 80, xe 2, ăn 80 — hiện trường 85; không cổng chặn",
            ],
        ],
        col_widths=[1.4, 5.2, 3.4, 6.6],
    )
    add_caption(doc, "Bảng 2. AS-IS booking: nhiều bước, nhiều kênh, không phiên bản, không cổng chuyển sang vận hành.")

    add_heading_styled(doc, "3.3 Hai thực tế làm booking còn thủ công hơn app nước ngoài", 2)
    add_body(
        doc,
        "Thứ nhất, phần lớn trường không tự thao tác trên phần mềm. Mọi việc đi qua sale: gọi – nhắn – gửi file. "
        "Đây là kênh OFFLINE mà chính nghiệp vụ VentourKids phải thiết kế (sale tạo booking hộ, hợp đồng ký giấy "
        "chính là sự chấp nhận). Nếu đề tài bỏ qua booking, nhóm đang giả định trường sẵn sàng “bấm Accept trên web” "
        "— trái với thực tế đã xác nhận với doanh nghiệp tour.",
    )
    add_body(
        doc,
        "Thứ hai, đề xuất và hợp đồng không phải một lần. Sĩ số, ngày, điểm đến, số xe thay đổi nhiều vòng. "
        "Trên Zalo, mỗi tin là một “cam kết mềm”. Trên giấy, hợp đồng đóng dấu là “cam kết cứng”. Hai thứ lệch nhau "
        "là chuyện thường. Vận hành (phân xe, suất ăn, HDV) bám theo tin nhắn mới nhất hoặc bám theo giấy — không ai "
        "biết cái nào đúng. Đó là nhu cầu số hóa booking: không phải cho “đẹp quy trình”, mà để có đúng một bản ghi "
        "đang hiệu lực trước khi ai đó lập kế hoạch hiện trường.",
    )

    add_heading_styled(doc, "3.4 Booking thủ công làm hỏng các khúc sau — đây là nhu cầu end-to-end", 2)
    add_table(
        doc,
        ["Nếu booking vẫn Zalo–Word", "Khúc sau bị gì", "Hệ quả quan sát được"],
        [
            [
                "Sĩ số chỉ là “khoảng 80” trên chat",
                "Phân xe, suất ăn, tỷ lệ GV/HDV",
                "Xe thiếu chỗ hoặc dư; ăn thiếu suất; không gắn được dị ứng vào em cụ thể",
            ],
            [
                "Proposal v3 lệch hợp đồng đã đóng dấu",
                "Giải trình khi sự cố",
                "Cơ quan hỏi HĐ + kế hoạch; hai bên đổ lỗi vì không cùng nguồn",
            ],
            [
                "Roster Excel gửi sau, kênh khác",
                "Điểm danh / giấy phép / face",
                "HDV cầm list cũ; em thêm phút chót không có ủy quyền",
            ],
            [
                "Đổi giờ xuất phát trên Zalo",
                "Checkpoint, phụ huynh, tracking xe",
                "PH vẫn theo giờ cũ; điểm danh lệch mốc; không log đổi giờ",
            ],
            [
                "Không có mốc CONFIRMED → START → END",
                "Dữ liệu trẻ (ảnh, vị trí)",
                "Không biết lúc nào được thu, lúc nào phải tắt — rủi ro Luật BVDLCN 2025",
            ],
        ],
        col_widths=[5.0, 4.6, 7.0],
    )
    add_caption(doc, "Bảng 3. Cắt khâu booking = tái tạo đúng lỗi hiện tại ở mọi khúc sau.")

    add_body(
        doc,
        "Do đó nhu cầu của đề tài không dừng ở “phụ huynh muốn biết con đã tới nơi”. Nhu cầu bắt đầu sớm hơn: "
        "trường và công ty tour cần một chỗ ghi nhu cầu, đề xuất, chấp nhận, hợp đồng — thay cho việc nhảy "
        "liên tục giữa điện thoại, Zalo, Word và giấy. Chỉ khi booking thành bản ghi, roster mới có chuẩn để khóa, "
        "READY mới có cái để kiểm, hiện trường mới có sĩ số để so, đóng tour mới biết dữ liệu nào phải dừng.",
    )

    # 4
    add_heading_styled(doc, "4. Nhu cầu các bên — neo từ booking, không neo từ ISO", 1)
    add_heading_styled(doc, "4.1 Công ty tour (người vận hành và người trả cho nền tảng B2B)", 2)
    add_bullet(doc, "Một sale đang ôm nhiều trường: lịch, giá, file đề xuất nằm máy cá nhân; nghỉ việc là mất lịch sử.")
    add_bullet(doc, "Không scale được khi số đoàn tăng: mỗi đoàn = một nhóm Zalo + một folder Drive.")
    add_bullet(doc, "CSKH thủ công: phụ huynh và trường hỏi lại thông tin đã “chốt” vì không ai tìm ra file đúng.")
    add_bullet(doc, "Khi sự cố: khó chứng minh đã tư vấn đúng, đã gửi đúng chương trình, đã có bảo hiểm trong HĐ.")

    add_heading_styled(doc, "4.2 Nhà trường và giáo viên", 2)
    add_bullet(doc, "Hiệu trưởng phải duyệt kế hoạch và chịu trách nhiệm, nhưng đang ký một bản giấy có thể đã lệch Zalo.")
    add_bullet(doc, "GVCN vừa thu giấy đồng ý, vừa nhắn sĩ số, vừa điểm danh miệng — trùng việc hành chính.")
    add_bullet(doc, "Không có cổng “chưa chốt HĐ / chưa đủ list thì chưa được xuất phát”.")

    add_heading_styled(doc, "4.3 Phụ huynh", 2)
    add_bullet(doc, "Không cần ISO. Cần biết con có trong danh sách đã chốt không, xe nào, đã lên xe chưa, có sự cố không.")
    add_bullet(doc, "Hiện nhận tin qua nhóm Zalo lớp: thiếu, trễ, hoặc quá tải ảnh — không gắn với booking/checkpoint.")
    add_quote(
        doc,
        "Chắc chắn những lần tiếp theo chị sẽ băn khoăn về quyết định có cho con tham gia hay không… "
        "Đi như thế nhiều cái không thể kiểm soát được.",
        "— Phụ huynh Trường tiểu học Kim Giang sau vụ ngộ độc dã ngoại, VOV Giao thông, 17/04/2023",
    )

    add_heading_styled(doc, "4.4 Việc đã xảy ra cho thấy chuỗi (kể cả khâu trước khi đi) là vấn đề thật", 2)
    add_body(
        doc,
        "Phần mềm không cứu đuối nước và không diệt tụ cầu vàng. Các vụ dưới đây dùng để chỉ ra quá trình "
        "đang không được kiểm soát — từ chọn đơn vị/suất ăn (gắn booking) đến sĩ số hiện trường (gắn roster đã chốt):",
    )
    add_table(
        doc,
        ["Vụ việc (nguồn công khai)", "Khúc chuỗi liên quan", "Ý nghĩa với đề tài"],
        [
            [
                "TH Kim Giang, 28/3/2023: 915 HS đi nông trại; 72 em nhập viện; suất ăn mang theo; NCC bị xử phạt",
                "Chọn NCC / suất ăn phải gắn với đoàn đã book — không phải “tới nơi mới lo ăn”",
                "Booking + READY thiếu cổng ATTP thì HĐ giấy không chặn được",
            ],
            [
                "THPT Lý Thánh Tông, 10/2/2023: 602 HS Mai Châu; nhóm tách đoàn tắm suối; 1 em tử vong",
                "Sĩ số theo mốc so với danh sách đã chốt",
                "Điểm danh không có roster khóa từ booking thì chỉ là gọi tên miệng",
            ],
            [
                "THCS Trần Quốc Toản, 31/3/2024: đã có kế hoạch, xin Phòng, ký HĐ lữ hành; 4 em đuối nước Vĩnh Hy, 1 em mất",
                "Hợp đồng đã ký ≠ kiểm soát hiện trường",
                "Cần nối HĐ → plan → checkpoint; không dừng ở “đã book”",
            ],
            [
                "THCS Hòa Nghĩa (HP), 7/3/2024: xe trải nghiệm va chạm, 2 HS văng xuống đường",
                "Vận tải + thông báo PH",
                "Sự cố xe phải đẩy theo đoàn đã confirmed, không qua group chat",
            ],
        ],
        col_widths=[6.2, 5.2, 5.2],
    )
    add_caption(doc, "Bảng 4. Sự cố công khai minh họa lỗ hổng quá trình — không dùng để nhận “app cứu người”.")
    add_quote(
        doc,
        "Nếu chúng ta không kiểm soát tốt các quá trình, đầu mối thì cũng có thể dẫn đến những tai nạn như đã biết.",
        "— PGS.TS Đinh Thị Kim Thoa, Tổng chủ biên Chương trình HĐTN GDPT 2018, VOV Giao thông, 17/04/2023",
    )

    # 5
    add_heading_styled(doc, "5. Vì sao phải số hóa từ booking đến hết tour — không cắt ngang", 1)
    add_body(
        doc,
        "Câu hỏi hội đồng thường gặp: “Sao không làm mỗi GPS / mỗi điểm danh? Làm gì phải đụng booking?” "
        "Trả lời: vì dữ liệu khúc sau phụ thuộc khúc trước. Số hóa một khúc rồi để các khúc khác trên Zalo "
        "chính là AS-IS hiện nay.",
    )
    add_table(
        doc,
        ["Chỉ số hóa khúc", "Trông có vẻ đủ", "Vì sao vẫn thất bại"],
        [
            [
                "Chỉ web đặt tour",
                "Giống OTA / Traveloka",
                "HĐ 80 em, ngày đi Excel 85 em; dị ứng không vào bếp; trùng website du lịch",
            ],
            [
                "Chỉ Excel roster đẹp hơn",
                "Có danh sách",
                "Danh sách không khóa với HĐ; HDV cầm bản in cũ",
            ],
            [
                "Chỉ GPS / điểm danh",
                "“App an toàn”",
                "Không biết em trên xe có trong HĐ không, đã đồng ý face/ảnh chưa, thuộc xe nào",
            ],
            [
                "Chỉ Zalo thông báo PH",
                "PH yên tâm hơn",
                "Tin không gắn checkpoint; sự cố chìm chat; không log cho Sở",
            ],
            [
                "Không đóng tour",
                "Quên khúc cuối",
                "GPS/ảnh/face không có điểm dừng — trái nguyên tắc hết mục đích thì dừng xử lý dữ liệu",
            ],
        ],
        col_widths=[4.0, 4.4, 8.2],
    )
    add_caption(doc, "Bảng 5. End-to-end không phải tham tính năng — là để không đứt đường ống trách nhiệm.")

    add_body(
        doc,
        "Ví dụ nối chuỗi (đúng nghiệp vụ hệ thống): ghi chú dị ứng chỉ có ích nếu học sinh đó đã thuộc booking "
        "CONFIRMED, đã có giấy phép, đã được gán xe/bữa ăn, và HDV thấy đúng giờ tour chạy. Nếu booking một hệ "
        "(Word), roster một file (Excel), hiện trường một nhóm Zalo — dị ứng chết ở đường chuyển tay. "
        "Đó là lý do không được cắt chuỗi.",
    )

    p = doc.add_paragraph()
    set_paragraph_format(p, after=8, first_line=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run(
        "AS-IS:  [Nhu cầu Zalo] ≠ [Proposal Word] ≠ [HĐ scan] ≠ [Excel roster] ≠ [Điểm danh miệng] ≠ [Group PH]"
    )
    set_run_font(r, size=11, bold=True, color=ACCENT)

    p = doc.add_paragraph()
    set_paragraph_format(p, after=12, first_line=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run(
        "TO-BE:  Nhu cầu → Proposal có phiên bản → HĐ duyệt → CONFIRMED → Roster khóa → READY → START → Checkpoint → END"
    )
    set_run_font(r, size=11, bold=True, color=NAVY)

    # 6
    add_heading_styled(doc, "6. Đề tài giải quyết nhu cầu đó như thế nào (phạm vi vừa đủ)", 1)
    add_body(
        doc,
        "VentourKids số hóa đúng các bước đang làm tay, không bịa thêm thị trường:",
    )
    add_bullet(
        doc,
        "hai kênh — trường tự tạo trên web, hoặc sale ghi nhận hộ toàn bộ (điện thoại/Zalo) nhưng vẫn thành một booking có trạng thái.",
        bold_prefix="Booking: ",
    )
    add_bullet(
        doc,
        " một đề xuất đang hiệu lực; sửa là phiên bản mới; chấp nhận/từ chối có log — hết “ok trên Zalo, file khác trên máy”.",
        bold_prefix="Proposal: ",
    )
    add_bullet(
        doc,
        " soạn từ đề xuất đã chốt, duyệt nội dung trước khi ký (kênh offline: bản ký giấy chính là chấp nhận), lưu scan theo đúng đoàn.",
        bold_prefix="Hợp đồng: ",
    )
    add_bullet(
        doc,
        " upload sau CONFIRMED; biến số trên HĐ thành tên; phụ huynh chỉ link đúng con.",
        bold_prefix="Roster: ",
    )
    add_bullet(
        doc,
        " phân xe/HDV/checkpoint từ cam kết thương mại; chưa READY không START.",
        bold_prefix="Kế hoạch: ",
    )
    add_bullet(
        doc,
        " điểm danh so với roster đã khóa; tracking mặc định theo xe; tracker cá nhân chỉ trẻ cần giám sát cao; sự cố có luồng, không chìm Zalo.",
        bold_prefix="Hiện trường: ",
    )
    add_bullet(
        doc,
        " dừng theo dõi, báo cáo, retention dữ liệu trẻ.",
        bold_prefix="Đóng tour: ",
    )
    add_body(
        doc,
        "Luật Việt Nam không bắt nhà trường phải dùng VentourKids. Luật bắt hợp đồng đủ nội dung, bảo hiểm, "
        "không bỏ sót trẻ trên xe, thông báo khi sự cố, xử lý dữ liệu trẻ đúng mục đích và đúng thời hạn. "
        "ISO 31031 là hướng dẫn tự nguyện, dùng để thiết kế quy trình — không dùng để chứng minh nhu cầu, "
        "không dùng để nhận phần mềm bán ra quốc tế. Nhu cầu đến từ việc trường và công ty tour Việt Nam "
        "đang chốt tour bằng nhiều kênh thủ công.",
    )

    # 7
    add_heading_styled(doc, "7. Câu trả lời miệng khi hội đồng hỏi", 1)
    add_heading_styled(doc, "“Tại sao chọn đề tài này?”", 2)
    add_body(
        doc,
        "Vì HĐTN đang phải tổ chức, trường đang thuê công ty tour, mà việc chốt đoàn đang làm bằng điện thoại, "
        "Zalo, Word, giấy — nhiều bước, nhiều kênh, không một bản cam kết. Khi đi, điểm danh miệng và group chat "
        "không so được với cái đã ký. Đề tài số hóa chuỗi trách nhiệm đó, bắt đầu từ booking chứ không bắt đầu từ GPS.",
        first_line=0.75,
    )
    add_heading_styled(doc, "“Sao phải làm booking? GPS lúc đi là đủ?”", 2)
    add_body(
        doc,
        "GPS biết xe đang ở đâu, không biết em trên xe có đúng roster của hợp đồng không, đã đồng ý face/ảnh chưa, "
        "dị ứng đã tới bếp chưa. Booking là nơi chốt số và chương trình. Bỏ booking thì vận hành không có chuẩn để so. "
        "Đó không phải tham chức năng — là để hết đứt chuỗi ngay từ bước đầu.",
        first_line=0.75,
    )
    add_heading_styled(doc, "“Tiêu chuẩn quốc tế / luật bắt dùng phần mềm à?”", 2)
    add_body(
        doc,
        "Không. ISO không bắt buộc. Luật không bắt mua app. Nhu cầu là trường và sale đang nhảy năm–bảy kênh để chốt "
        "một đoàn 80 em. Phần mềm giúp họ giữ một phiên bản và làm được nghĩa vụ đã có (HĐ, bảo hiểm, sĩ số, thông báo, "
        "dừng dữ liệu khi hết tour).",
        first_line=0.75,
    )

    # 8 sources
    add_heading_styled(doc, "8. Nguồn tham chiếu", 1)
    sources = [
        "Chương trình GDPT 2018 — Hoạt động trải nghiệm, hướng nghiệp (Thông tư 32/2018/TT-BGDĐT).",
        "Thông tư 28/2020/TT-BGDĐT, Thông tư 32/2020/TT-BGDĐT — Điều lệ trường; trách nhiệm Hiệu trưởng.",
        "Luật Du lịch 2017 (09/2017/QH14) — hợp đồng lữ hành, bảo hiểm, HDV.",
        "Luật Trật tự, an toàn giao thông đường bộ 2024 (36/2024/QH15), Điều 46 — xe chở học sinh.",
        "Luật Bảo vệ dữ liệu cá nhân 2025 (91/2025/QH15) và Nghị định 356/2025/NĐ-CP.",
        "VOV Giao thông (17/04/2023), “Phấp phỏng khi cho con tham quan, trải nghiệm”: https://vovgiaothong.vn/newsaudio/phap-phong-khi-cho-con-tham-quan-trai-nghiem-d33053.html",
        "VietNamNet (04/04/2023), “Liên tiếp các sự cố, nhiều trường không mặn mà với dã ngoại”: https://vietnamnet.vn/lien-tiep-cac-su-co-nhieu-truong-khong-man-ma-voi-da-ngoai-2127994.html",
        "Sở Y tế Hà Nội / CAND — vụ TH Kim Giang, 28/3/2023 (72 học sinh nhập viện sau dã ngoại).",
        "Báo Công an nhân dân — vụ THPT Lý Thánh Tông, Mai Châu, 10/2/2023.",
        "VnExpress — vụ THCS Trần Quốc Toản, Vĩnh Hy, 31/3/2024.",
        "VietNamNet — vụ xe THCS Hòa Nghĩa, Hải Phòng, 07/3/2024.",
        "Report 1 — trao đổi Hiệu trưởng Trường Tiểu học Diên Thạnh (thầy Cao Xuân Hùng) và Giám đốc Công ty du lịch Bình An Việt (ông Tâm).",
        "Nghiệp vụ hệ thống: kênh booking ONLINE/OFFLINE (ADR-ALT-01); “đề xuất cam kết số — kế hoạch gán danh tính”.",
    ]
    for i, s in enumerate(sources, 1):
        p = doc.add_paragraph()
        set_paragraph_format(p, after=3, first_line=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        run = p.add_run(f"{i}. {s}")
        set_run_font(run, size=11)

    p = doc.add_paragraph()
    set_paragraph_format(p, after=0, before=16, first_line=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("— Hết —")
    set_run_font(r, size=11, italic=True, color=MUTED)

    doc.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
