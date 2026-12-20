import os
import json
import time
import threading
import urllib.request
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

# Token lấy từ biến môi trường (đặt trên Render), KHÔNG ghi thẳng vào code
TOKEN = os.environ.get("BOT_TOKEN", "")
if not TOKEN:
    raise SystemExit("Thiếu biến môi trường BOT_TOKEN")

URL = f"https://api.telegram.org/bot{TOKEN}"
offset = None

BACK_LINE = "\n\n---\nMuốn quay lại danh sách lỗi nhập: quay lại"

MENU_TEXT = (
    "Sổ tay IT Helpdesk nhanh:\n"
    "- Lỗi màn hình xanh (BSOD)\n"
    "- Không lên màn hình / Lỗi RAM\n"
    "- Nóng máy\n"
    "- Lỗi mạng (Wi-Fi / Modem)\n"
    "- Lỗi máy in\n"
    "- Lỗi driver / thiết bị\n"
    "- Windows / máy chậm\n"
    "- Không vào được Windows / ổ cứng\n"
    "- Bàn phím hoặc chuột bị liệt\n"
    "- Không mở/lưu được file Word / Excel\n"
    "- Máy tự tắt nguồn\n"
    "- hotro : khung ghi nhận sự cố\n\n"
    "Nhập tên lỗi để xem cách xử lý (có dấu hoặc không dấu đều được)."
)


def with_back(body):
    return body + BACK_LINE


def send_msg(chat_id, text):
    payload = {"chat_id": chat_id, "text": text}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{URL}/sendMessage",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(req, timeout=15)


def reply_for(raw_text):
    t = raw_text.strip().lower()
    if t in ("/start", "menu", "quay lai", "quay lại", "ve menu", "về menu", "hi", "hello", "chao", "chào", "help"):
        return MENU_TEXT

    if any(k in t for k in ("man hinh xanh", "màn hình xanh", "bsod", "blue screen", "stop code", "dump")):
        return with_back(
            "1. LỖI MÀN HÌNH XANH (BSOD)\n"
            "- Bản chất: Windows gặp xung đột nghiêm trọng (driver, cập nhật, phần mềm hoặc RAM/ổ cứng) nên tự ngắt để bảo vệ máy.\n"
            "- Cách xử lý:\n"
            "  1. Xem mã lỗi chữ in hoa ở góc dưới màn hình xanh (ví dụ CRITICAL_PROCESS_DIED).\n"
            "  2. Rút hết USB, ổ cứng ngoài, đầu thu lạ rồi khởi động lại.\n"
            "  3. Vào được Windows (hoặc Safe Mode) thì gỡ/Roll Back driver mới cài, hoặc gỡ bản cập nhật mới trong Windows Update.\n"
            "  4. Mở Command Prompt (Admin) gõ sfc /scannow để sửa file lỗi; nếu vẫn lặp lại thì kiểm tra RAM và ổ cứng.\n"
            "- Dấu hiệu xong: Vào được Windows bình thường, dùng 10-15 phút không bị sập màn hình xanh lại."
        )

    if any(k in t for k in ("tu tat", "tự tắt", "sap nguon", "sập nguồn", "tat nguon", "tắt nguồn")):
        return with_back(
            "11. MÁY TỰ TẮT NGUỒN\n"
            "- Bản chất lỗi: Máy đang chạy thì đột ngột tắt điện — có thể do quá nhiệt (bụi bám, khô keo tản nhiệt, chạy tác vụ nặng), hoặc do nguồn/pin/mạch cấp điện chập chờn hay lỗi phần cứng/xung đột hệ thống.\n"
            "- Cách xử lý:\n"
            "  1. Phân biệt nóng hay mát khi tắt: nếu nóng ran rồi mới tắt thì nghiêng về quá nhiệt; nếu máy mát mà tắt cái rụp (hoặc vừa rút sạc là tắt) thì nghiêng về pin, dây/cục sạc hoặc nguồn điện.\n"
            "  2. Giảm tải phần mềm & kiểm tra luồng gió: mở Task Manager (Ctrl + Shift + Esc) tắt bớt ứng dụng nặng; đặt máy lên mặt cứng thoáng mát và xem quạt có quay không.\n"
            "  3. Kiểm tra sạc/pin & vệ sinh tản nhiệt: thử cắm sạc trực tiếp, kiểm tra jack cắm/pin; nếu nghi quá nhiệt thì vệ sinh bụi quạt và tra lại keo tản nhiệt (hoặc chuyển kỹ thuật kiểm tra phần cứng/nguồn).\n"
            "- Dấu hiệu xong: Máy chạy ổn định qua các tác vụ thông thường và không tự tắt nguồn khi đang sử dụng."
        )

    if any(k in t for k in ("khong vao win", "không vào win", "khong vao duoc windows", "không vào được windows", "o cung", "ổ cứng", "ssd", "hdd")):
        return with_back(
            "8. KHÔNG VÀO ĐƯỢC WINDOWS / KHÔNG NHẬN Ổ CỨNG\n"
            "- Bản chất: Kẹt/lỗi lúc khởi động Windows hoặc ổ cứng ngoài/USB không hiện ra để truy cập.\n"
            "- Cách xử lý:\n"
            "  1. Kiểm tra cáp/cổng kết nối của ổ cứng ngoài/USB hoặc cáp nguồn/dữ liệu ổ cứng trên máy.\n"
            "  2. Nếu không thấy ổ ngoài, mở Disk Management (chuột phải Start -> Disk Management) xem ổ có bị thiếu ký tự hoặc Offline không.\n"
            "  3. Nếu không vào được Windows, thử khởi động lại chọn Startup Repair hoặc kiểm tra ổ khởi động trong BIOS.\n"
            "- Dấu hiệu xong: Vào được màn hình chính Windows hoặc thấy ổ đĩa và mở file được bình thường."
        )

    if any(k in t for k in ("liet phim", "liệt phím", "ban phim", "bàn phím", "chuot", "chuột", "go chu", "gõ chữ")):
        return with_back(
            "9. BÀN PHÍM HOẶC CHUỘT BỊ LIỆT\n"
            "- Bản chất: Hết pin, lỏng đầu thu/cổng kết nối, kẹt phím/khóa phím hoặc lỗi driver.\n"
            "- Cách xử lý:\n"
            "  1. Kiểm tra pin/công tắc thiết bị không dây, đổi cổng USB khác hoặc cắm chuột/phím rời để test.\n"
            "  2. Kiểm tra NumLock, Fn Lock, chế độ gõ hoặc bấm Alt + Tab xem có bị kẹt phím/cửa sổ không.\n"
            "  3. Vào Device Manager kiểm tra mục Keyboards và Mice..., thử Disable rồi Enable lại.\n"
            "- Dấu hiệu xong: Gõ chữ/số đúng và con trỏ chuột di chuyển mượt."
        )

    if any(k in t for k in ("loi word", "lỗi word", "excel", "file word", "luu file", "lưu file", "mo file", "mở file")):
        return with_back(
            "10. KHÔNG MỞ HOẶC KHÔNG LƯU ĐƯỢC FILE WORD / EXCEL\n"
            "- Bản chất: File tải về bị khóa/chế độ chỉ đọc, lỗi thư mục lưu hoặc tiến trình Office bị treo.\n"
            "- Cách xử lý:\n"
            "  1. Thử Save As sang Desktop hoặc ổ khác để kiểm tra đường dẫn/dung lượng lưu.\n"
            "  2. Chuột phải vào file tải về -> Properties -> bấm Unblock (nếu có) -> OK, hoặc chọn Enable Editing.\n"
            "  3. Tắt các tiến trình Word/Excel bị treo trong Task Manager, mở app trước rồi mở file; nếu vẫn lỗi thì Repair Office trong Control Panel.\n"
            "- Dấu hiệu xong: Mở file, sửa và lưu lại thành công không báo lỗi."
        )

    if any(k in t for k in ("may in", "máy in", "printer", "ket giay", "kẹt giấy", "muc", "mực")) or t == "in":
        return with_back(
            "5. LỖI MÁY IN\n"
            "- Bản chất: Kẹt lệnh in, dịch vụ in bị đơ, chọn nhầm máy in hoặc mất kết nối tới máy in.\n"
            "- Cách xử lý:\n"
            "  1. Kiểm tra nguồn máy in, giấy, mực và xem có báo đèn lỗi/mở nắp không.\n"
            "  2. Bấm Win + R gõ control printers để hủy lệnh kẹt; nếu không hủy được thì gõ services.msc và Restart Print Spooler.\n"
            "  3. Khi in (Ctrl + P) chọn đúng máy in; nếu là máy in mạng thì kiểm tra kết nối/IP máy in.\n"
            "- Dấu hiệu xong: In bản thử (Print Test Page) ra giấy rõ nét."
        )

    if any(k in t for k in ("mang", "mạng", "wifi", "wi-fi", "lan", "modem", "router", "dns", "mat mang", "mất mạng")):
        return with_back(
            "4. LỖI MẠNG\n"
            "- Bản chất: Lỏng dây/tắt Wi-Fi, chưa nhận IP (DHCP) hoặc lỗi phân giải tên miền (DNS).\n"
            "- Cách xử lý:\n"
            "  1. Kiểm tra dây mạng, đèn cổng LAN, Wi-Fi và tắt Airplane mode nếu đang bật nhầm.\n"
            "  2. Mở Command Prompt gõ ipconfig xem IP (169.254.x.x là chưa có IP), rồi thử ping 8.8.8.8 và ping google.com.\n"
            "  3. Ping 8.8.8.8 được nhưng ping google.com lỗi -> gõ ipconfig /flushdns hoặc đổi DNS thành 8.8.8.8 / 1.1.1.1; mất IP -> gõ ipconfig /release rồi ipconfig /renew hoặc khởi động lại modem.\n"
            "- Dấu hiệu xong: ping google.com thông (Lost = 0%) và mở web bình thường."
        )

    if any(k in t for k in ("driver", "usb", "am thanh", "âm thanh", "loa", "mic", "thiet bi", "thiết bị")):
        return with_back(
            "6. LỖI DRIVER / THIẾT BỊ\n"
            "- Bản chất: Thiếu/lỗi driver, chọn sai thiết bị âm thanh hoặc cổng USB tiếp xúc kém.\n"
            "- Cách xử lý:\n"
            "  1. Đổi cổng USB khác; nếu mất tiếng thì bấm biểu tượng loa ở góc dưới phải để chọn đúng thiết bị phát.\n"
            "  2. Vào Device Manager (Win + X -> Device Manager), tìm mục có chấm than vàng/mũi tên xuống và thử Enable hoặc Disable rồi Enable lại.\n"
            "  3. Cập nhật driver tự động; nếu chưa được thì xem mã máy bằng msinfo32 rồi tải đúng driver trên trang chủ hãng.\n"
            "- Dấu hiệu xong: Hết chấm than vàng trong Device Manager, loa và USB hoạt động bình thường."
        )

    if any(k in t for k in ("nong may", "nóng máy", "nong", "nóng", "cpu", "nhiet", "nhiệt", "quat", "quạt")):
        return with_back(
            "3. NÓNG MÁY\n"
            "- Bản chất: Quạt bám bụi, keo tản nhiệt khô hoặc phần mềm chạy ngầm làm máy nóng nhanh, quạt hú lớn, lag hoặc tự tắt.\n"
            "- Cách xử lý:\n"
            "  1. Mở Task Manager (Ctrl + Shift + Esc), sắp xếp cột CPU/Memory từ cao xuống thấp và End task ứng dụng chạy nặng/treo.\n"
            "  2. Kiểm tra luồng gió; với laptop thì đặt lên mặt phẳng cứng, không đặt lên nệm/chăn/vải.\n"
            "  3. Tắt máy rút điện, dùng cọ/khí nén vệ sinh bụi quạt và tra lại keo tản nhiệt nếu vẫn nóng/tự tắt.\n"
            "- Dấu hiệu xong: Quạt êm hơn, máy bớt nóng rõ rệt và không còn tự tắt."
        )

    if any(k in t for k in ("khong len man hinh", "không lên màn hình", "man hinh", "màn hình", "khong len", "không lên", "den", "đen", "ram")):
        return with_back(
            "2. KHÔNG LÊN MÀN HÌNH / LỖI RAM\n"
            "- Bản chất: Máy vẫn có điện (quạt quay, đèn sáng) nhưng chưa xuất hình, hoặc chân tiếp xúc/thanh RAM bị bụi, lỏng hay lỗi.\n"
            "- Cách xử lý:\n"
            "  1. Kiểm tra nguồn màn hình & dây hình: chọn đúng cổng vào (HDMI/DP/VGA), cắm chặt lại dây; PC có card rời thì cắm vào cổng của card rời.\n"
            "  2. Xả tĩnh điện: tắt máy, rút điện/sạc, nhấn giữ nút nguồn 10-15 giây rồi bật lại.\n"
            "  3. Vệ sinh và thử lại RAM: rút điện, tháo thanh RAM, quét sạch bụi ở chân đồng và khe cắm; nếu có nhiều thanh, thử từng thanh ở từng khe.\n"
            "- Dấu hiệu xong: Màn hình lên logo/vào được Windows và nhận đủ RAM."
        )

    if any(k in t for k in ("win", "windows", "pc", "laptop", "may tinh", "máy tính", "cham", "chậm", "lag", "treo")):
        return with_back(
            "7. WINDOWS / MÁY CHẬM\n"
            "- Bản chất: Ổ C đầy, nhiều app tự khởi động cùng máy, mở nhiều tác vụ ngốn RAM hoặc chạy lâu chưa khởi động lại.\n"
            "- Cách xử lý:\n"
            "  1. Chọn Restart (không chọn Shut down) để làm sạch bộ nhớ và tiến trình treo.\n"
            "  2. Mở Task Manager (Ctrl + Shift + Esc) -> tab Startup apps -> Disable các ứng dụng không cần bật cùng máy.\n"
            "  3. Kiểm tra dung lượng trống ổ C, bấm Win + R gõ %temp% xóa file rác tạm và dọn thùng rác.\n"
            "- Dấu hiệu xong: Mở ứng dụng nhanh, ổ C còn đủ chỗ trống và RAM/Disk không kẹt 100%."
        )

    if any(k in t for k in ("hotro", "hỗ trợ", "ho tro", "lien he", "liên hệ", "ghi nhan", "ghi nhận")):
        return with_back(
            "Ghi nhận nhanh sự cố:\n"
            "- Thiết bị / Model: ...\n"
            "- Hiện tượng / Mã lỗi: ...\n"
            "- Đã thử bước nào: ..."
        )

    return with_back(
        f"Đã ghi nhận lỗi mới: {raw_text.strip()}\n"
        "Mục này hiện chưa có trong danh sách sẵn có, mình sẽ lưu lại để cập nhật hướng dẫn xử lý sau."
    )


# --- Web server nhỏ để Render nhận diện service đang sống (Web Service cần mở port) ---
class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")

    def log_message(self, *args):
        pass


def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Health).serve_forever()


threading.Thread(target=run_health_server, daemon=True).start()

# --- Vòng lặp nhận tin nhắn từ Telegram ---
while True:
    try:
        query = f"{URL}/getUpdates?timeout=25"
        if offset is not None:
            query += f"&offset={urllib.parse.quote(str(offset))}"
        raw = urllib.request.urlopen(query, timeout=30).read().decode("utf-8")
        res = json.loads(raw)
        for item in res.get("result", []):
            offset = item["update_id"] + 1
            msg = item.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            text = msg.get("text")
            if chat_id and text:
                send_msg(chat_id, reply_for(text))
    except Exception as e:
        print("Lỗi:", e, flush=True)
        time.sleep(5)
