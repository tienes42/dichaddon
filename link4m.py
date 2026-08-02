"""
Tích hợp Link4m.com (rút gọn link kiếm tiền) — dùng để bắt người tải file
phải "vượt link" trước khi lấy được file đã dịch.

QUAN TRỌNG - HÃY ĐỐI CHIẾU LẠI:
Đoạn code dưới đây dùng đúng kiểu API phổ biến nhất của nhóm web rút gọn
link Việt Nam (Link4m, Yeumoney, Lienket...):

    GET https://link4m.com/api?api=<API_TOKEN>&url=<URL_CẦN_RÚT_GỌN>

Trả về JSON dạng:
    {"status": "success", "shortenedUrl": "https://link4m.com/AbCdEf"}
    hoặc lỗi:
    {"status": "error", "message": "..."}

Nếu tài khoản Link4m của m có mẫu API khác (vào my.link4m.com -> mục
"Developers API" để xem đúng mẫu), chỉ cần sửa lại đúng phần
`_call_link4m_api()` bên dưới cho khớp - phần còn lại của app không cần đổi.
"""

import os
import requests

LINK4M_API_TOKEN = os.environ.get("LINK4M_API_TOKEN", "")
LINK4M_API_BASE = "https://link4m.com/api"


class ShortenError(Exception):
    pass


def _call_link4m_api(long_url: str) -> str:
    """Gọi API Link4m, trả về link đã rút gọn. Ném ShortenError nếu lỗi."""
    if not LINK4M_API_TOKEN:
        raise ShortenError("Chưa cấu hình LINK4M_API_TOKEN (biến môi trường).")

    resp = requests.get(
        LINK4M_API_BASE,
        params={"api": LINK4M_API_TOKEN, "url": long_url},
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()

    if data.get("status") != "success":
        raise ShortenError(f"Link4m trả về lỗi: {data.get('message', data)}")

    shortened = data.get("shortenedUrl")
    if not shortened:
        raise ShortenError(f"Link4m không trả về shortenedUrl: {data}")

    return shortened


def make_double_shortlink(final_url: str) -> str:
    """Bọc final_url qua Link4m 2 LẦN liên tiếp, để người tải phải vượt link
    2 lượt mới tới được file thật:
        final_url  --(vượt link lần 2)-->  link_vong_1  --(vượt link lần 1)-->  link_ngoai_cung
    Trả về link ngoài cùng để đưa cho người dùng bấm vào."""
    link_vong_1 = _call_link4m_api(final_url)
    link_ngoai_cung = _call_link4m_api(link_vong_1)
    return link_ngoai_cung
