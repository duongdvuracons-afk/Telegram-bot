import os, json, time, threading, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from bot_data import *

# Token lấy từ biến môi trường BOT_TOKEN (đặt trên Render)
TOKEN = os.environ.get("BOT_TOKEN", "")
if not TOKEN:
    raise SystemExit("Thiếu biến môi trường BOT_TOKEN")

URL = f"https://api.telegram.org/bot{TOKEN}"
offset, mode = None, {}
RB = "\n\n---\nquay lại (lùi 1 cấp) | menu (về 1/2/3)"

HW = {
    "cpu": "CPU: Xử lý lệnh/tính toán. Intel i tới gen 14 + Core Ultra; Ryzen 1000-9000. i5>i3, i7>i5 (không cách quá xa đời). Văn phòng: i3/i5 gen 8+ hoặc R3/R5 3000+. Game: i5 gen 10-12+/R5 5000+. LoL nhẹ, Genshin cần cân bằng VGA/RAM.",
    "vga": "VGA: Hình ảnh/3D. NVIDIA tầm trung: RTX 3060/4060+ (3050/4050 thấp hơn); cũ: GTX 1650/1660/1060/1050 Ti. AMD: RX 6600/7600+ (cũ: RX 570/580/5500 XT). LoL iGPU ổn, Genshin nên có VGA rời.",
    "tan": "Tản nhiệt: Xả nhiệt. Zin < tản khí (bền, dễ lắp, hợp LoL/Genshin) < tản nước AIO (mát sâu, lắp chuẩn). Quạt chết/keo khô gây lag, sập nguồn.",
    "ram": "RAM: 8GB nhẹ, 16GB chuẩn tầm trung, 32GB nặng. DDR5>DDR4. LoL 8GB, Genshin nên 16GB.",
    "ssd": "SSD: NVMe>SATA, 512GB>256GB. Cài Win & game lên SSD để load nhanh.",
    "nguon": "Nguồn (PSU): Cấp điện ổn định cho PC; có VGA rời cần dư watt & chuẩn tốt.",
}

ERR = {
    "xanh": "BSOD: Rút USB, gỡ driver/update mới, chạy sfc /scannow, kiểm tra RAM/ổ cứng.",
    "hinh": "Không lên màn hình/RAM: Kiểm tra cáp/cổng VGA, xả tĩnh điện, vệ sinh/thử lại từng thanh RAM.",
    "nong": "Nóng máy: Tắt app nặng (Task Manager), kê thoáng, vệ sinh quạt & keo tản nhiệt.",
    "mang": "Lỗi mạng: Kiểm tra cáp/Wi-Fi, ipconfig, ping 8.8.8.8 / google.com, flushdns/DNS.",
    "in": "Máy in: Xóa lệnh kẹt, restart Print Spooler, chọn đúng máy in.",
    "driver": "Driver/USB: Đổi cổng, chọn loa, Device Manager bật/tắt lại hoặc tải đúng mã hãng.",
    "cham": "Máy chậm: Restart, tắt Startup apps, dọn %temp% và ổ C.",
    "win": "Không vào Win/ổ cứng: Kiểm tra cáp, Disk Management, Startup Repair/BIOS.",
    "phim": "Phím/chuột liệt: Pin/cổng USB, NumLock/Fn, Device Manager.",
    "word": "Word/Excel: Save As, Unblock file, tắt tiến trình treo, Repair Office.",
    "tat": "Tự tắt: Nóng -> tản nhiệt; mát sập nguồn -> pin/sạc/nguồn.",
    "hotro": "Ghi nhận: Thiết bị/Model | Lỗi | Đã thử gì.",
}

WIN_G = "Cài Win (https://www.microsoft.com/software-download): Xem 32/64-bit bằng Win+I>About hoặc msinfo32. Không vào Win: RAM>=4GB hoặc BIOS từ 2010+ hoặc Win 11 -> 64-bit. Sao lưu ổ C, tạo USB>=8GB, boot cài."
MS_G = "Microsoft (https://www.office.com hoặc account.microsoft.com): Dùng bản web miễn phí hoặc cài từ tài khoản chính chủ, tránh file crack."


def send(cid, txt):
    req = urllib.request.Request(
        f"{URL}/sendMessage",
        json.dumps({"chat_id": cid, "text": txt}).encode(),
        {"Content-Type": "application/json"},
    )
    urllib.request.urlopen(req, timeout=15)


def reply(cid, raw):
    t, m = raw.strip().lower(), mode.get(cid, "MAIN")
    if t in ("/start", "menu", "ve menu", "về menu"):
        mode[cid] = "MAIN"
        return MAIN_MENU
    if t in ("quay lai", "quay lại"):
        back = {
            "ERR_D": ("ERR", REPAIR_MENU),
            "HW_D": ("HW", HARDWARE_MENU),
            "WG": ("W", WINDOWS_MENU),
            "MG": ("M", MICROSOFT_MENU),
            "W": ("SW", SOFTWARE_MENU),
            "M": ("SW", SOFTWARE_MENU),
        }
        nm, out = back.get(m, ("MAIN", MAIN_MENU))
        mode[cid] = nm
        return out
    if m == "MAIN":
        if t.startswith("1"):
            mode[cid] = "ERR"
            return REPAIR_MENU
        if t.startswith("2"):
            mode[cid] = "HW"
            return HARDWARE_MENU
        if t.startswith("3"):
            mode[cid] = "SW"
            return SOFTWARE_MENU
        return MAIN_MENU
    if m in ("HW", "HW_D"):
        for k, v in HW.items():
            if k in t or (k == "vga" and ("gpu" in t or "card" in t)) or (k == "tan" and ("tản" in t or "quạt" in t or "nhiệt" in t)):
                mode[cid] = "HW_D"
                return v + RB
        mode[cid] = "HW"
        return HARDWARE_MENU
    if m == "SW":
        if "win" in t:
            mode[cid] = "W"
            return WINDOWS_MENU
        if "micro" in t or "office" in t:
            mode[cid] = "M"
            return MICROSOFT_MENU
        return SOFTWARE_MENU
    if m == "W" and ("cai" in t or "cài" in t):
        mode[cid] = "WG"
        return WIN_G + RB
    if m == "M" and ("cai" in t or "cài" in t):
        mode[cid] = "MG"
        return MS_G + RB
    if m in ("ERR", "ERR_D"):
        mode[cid] = "ERR_D"
        keys = {
            "xanh": ("xanh", "bsod"),
            "hinh": ("hình", "hinh", "ram"),
            "nong": ("nóng", "nong"),
            "mang": ("mạng", "mang", "wifi"),
            "in": ("in",),
            "driver": ("driver", "usb", "loa"),
            "cham": ("chậm", "cham", "lag"),
            "win": ("ổ cứng", "o cung", "khởi động"),
            "phim": ("phím", "phim", "chuột", "chuot"),
            "word": ("word", "excel"),
            "tat": ("tắt", "tat", "sập"),
            "hotro": ("hotro", "hỗ trợ"),
        }
        for code, ks in keys.items():
            if any(x in t for x in ks):
                return ERR[code] + RB
        return f"Đã ghi nhận: {raw.strip()}" + RB
    return MAIN_MENU


# Web server nhỏ để Render nhận biết service đang chạy
class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")

    def log_message(self, *args):
        pass


threading.Thread(
    target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), Health).serve_forever(),
    daemon=True,
).start()

while True:
    try:
        q = f"{URL}/getUpdates?timeout=25" + (f"&offset={urllib.parse.quote(str(offset))}" if offset else "")
        for it in json.loads(urllib.request.urlopen(q, timeout=30).read().decode()).get("result", []):
            offset = it["update_id"] + 1
            msg = it.get("message") or {}
            cid, txt = (msg.get("chat") or {}).get("id"), msg.get("text")
            if cid and txt:
                send(cid, reply(cid, txt))
    except Exception as e:
        print("Lỗi:", e, flush=True)
        time.sleep(5)
