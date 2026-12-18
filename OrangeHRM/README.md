# OrangeHRM Login – Automation Test

Bộ test tự động cho trang **Login** của [OrangeHRM demo](https://opensource-demo.orangehrmlive.com/web/index.php/auth/login),
viết bằng **Python + pytest + Playwright** theo mô hình **Page Object Model**.

Bộ test bao phủ **28 test case** trong file [`OrangeHRM_Login_TestCases.xlsx`](OrangeHRM_Login_TestCases.xlsx):
giao diện, đăng nhập thành công / thất bại, validation, bảo mật, logout, quên mật khẩu và link ở footer.

## Cấu trúc thư mục

```
OrangeHRM/
├── OrangeHRM_Login_TestCases.xlsx   # Test case (sheet Summary / Test Cases / Locators)
├── conftest.py                      # Fixture: trình duyệt dùng chung, login_page, visual_delay
├── pytest.ini                       # Cấu hình pytest (base_url, --headed, --slowmo, markers)
├── requirements.txt
├── pages/                           # Page Objects
│   ├── login_page.py
│   ├── dashboard_page.py
│   └── reset_password_page.py
├── tests/
│   ├── test_login_ui.py             # TC-001 → TC-004 (giao diện)
│   └── test_login_functional.py     # TC-005 → TC-028 (chức năng, validation, bảo mật, ...)
├── utils/
│   ├── visual.py                    # Hiện dải thông báo từng bước khi chạy chậm
│   └── write_results_to_excel.py    # Ghi kết quả chạy test vào file Excel
└── reports/                         # Report HTML, junit.xml, bản sao lưu Excel (không đưa lên Git)
```

## Cài đặt

Yêu cầu: Python 3.10 trở lên.

```powershell
cd OrangeHRM
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

> Các lệnh bên dưới giả định đã kích hoạt venv (`.\venv\Scripts\activate`).
> Nếu dùng venv ở chỗ khác, thay `python` bằng đường dẫn tới python của venv đó,
> ví dụ `..\Project-2\venv\Scripts\python.exe`.

## Chạy test

Mặc định (`pytest.ini`) test chạy **có mở trình duyệt** (`--headed`) và **chậm 1 giây mỗi thao tác**
(`--slowmo 1000`) để dễ quan sát.

| Mục đích | Lệnh |
|---|---|
| Chạy toàn bộ (mở trình duyệt, chạy chậm) | `python -m pytest` |
| Chạy nhanh, không mở trình duyệt | `python -m pytest -o addopts=-v` |
| Chạy 1 test case | `python -m pytest -k tc005` |
| Chạy nhiều test case | `python -m pytest -k "tc001 or tc003"` |
| Bỏ qua 1 test case | `python -m pytest -k "not tc026"` |
| Chạy nhóm smoke (TC-005, TC-022) | `python -m pytest -m smoke` |
| Chạy 1 icon của TC-027 | `python -m pytest -k "tc027 and LinkedIn"` |
| Xem log in ra (vd chuỗi chuyển hướng TC-019) | thêm `-s` |
| Xem lý do các test xfail | thêm `-rx` |

## Report và ghi kết quả vào Excel

**1. Chạy test, xuất report HTML và kết quả JUnit XML:**

```powershell
python -m pytest -k "not tc026" -o addopts=-v --junitxml=reports/junit.xml --html=reports/report.html --self-contained-html
```

`reports/report.html` là một file duy nhất, mở bằng trình duyệt là xem được.

**2. Ghi kết quả vào file Excel** (cột Actual Result / Status / Tester của sheet *Test Cases*):

```powershell
python -m utils.write_results_to_excel
```

- **Pass**: mọi lượt chạy của TC đều pass (TC-027 có 4 lượt, cả 4 phải pass).
- **Fail**: có lượt fail / error / xfail (lỗi đã biết).
- **Not Run**: bị skip hoặc không được chạy (vd `-k "not tc026"`).
- Trước khi ghi, file Excel được sao lưu vào `reports/` (kèm thời gian).
- Sheet *Summary* dùng công thức nên tự cập nhật khi mở file bằng Excel.
- Tuỳ chọn: `--tester "Tên"`, `--date 2026-12-18`, `--junit <file>`, `--xlsx <file>`.
- **Đóng file Excel** trước khi chạy, nếu không script không ghi được.

## Danh sách test case

| Nhóm | Test case | File |
|---|---|---|
| Giao diện | TC-001 → TC-004 | `test_login_ui.py` |
| Đăng nhập thành công | TC-005 → TC-007 | `test_login_functional.py` |
| Đăng nhập thất bại | TC-008 → TC-011 | `test_login_functional.py` |
| Validation | TC-012 → TC-016 | `test_login_functional.py` |
| Bảo mật | TC-017 → TC-021 | `test_login_functional.py` |
| Logout | TC-022 | `test_login_functional.py` |
| Quên mật khẩu | TC-023 → TC-026 | `test_login_functional.py` |
| Footer | TC-027, TC-028 | `test_login_functional.py` |

Tên hàm test bắt đầu bằng mã TC (vd `test_tc005_login_with_valid_credentials`),
nên dùng `-k tcXXX` để chọn test theo mã trong file Excel.

## Lỗi đã biết

| TC | Mô tả | Cách xử lý |
|---|---|---|
| TC-026 | Site demo trả *"Reset password link was not sent"* thay vì *"Reset Password link sent successfully"* | Đánh dấu `xfail` (báo XFAIL, không làm đỏ bộ test). Khi site sửa, pytest báo XPASS → bỏ `xfail`. |
| TC-027 (LinkedIn) | LinkedIn chặn trình duyệt tự động nên tab mới hiện trang lỗi | Test kiểm tra tab mới **đi tới đúng địa chỉ**, không yêu cầu trang ngoài tải xong. |

## Một số điểm thiết kế

- **Dùng chung 1 trình duyệt cho cả lần chạy** (`shared_page` trong `conftest.py`), không mở lại trình duyệt sau mỗi test.
- **Không refresh trang nếu không cần.** Fixture `login_page` chỉ mở lại trang Login khi test trước để lại "dấu vết":
  đã rời trang Login (thì xoá cookie để đăng xuất), ô nhập còn giá trị, hoặc còn lỗi *Required* / *Invalid credentials*.
  Nhờ vậy test sau không đọc nhầm thông báo cũ của test trước và mỗi test chạy riêng lẻ vẫn được.
- **`login()` chờ trang tải lại sau khi bấm Login** (OrangeHRM gửi form và tải lại trang),
  để kết quả kiểm tra luôn là của lần đăng nhập hiện tại.
  Với các trường hợp form không được gửi đi (bỏ trống ô), test bấm thẳng nút Login.
- **Chế độ quan sát khi chạy chậm** (`--slowmo` > 0): fixture `visual_delay` = 2 giây, dùng để
  hiện dải thông báo từng bước (`utils/visual.py`) và, ở TC-019, dừng lại ở URL Dashboard trước khi bị chuyển hướng.
  Khi chạy nhanh (`-o addopts=-v`), `visual_delay` = 0 nên không chậm thêm. Kết quả kiểm tra không phụ thuộc chế độ này.
- **Timeout 60 giây** cho các bước mở trang / chuyển trang, vì site demo công khai đôi khi phản hồi rất chậm.
  Nếu gặp lỗi `Timeout ... exceeded` khi mở trang Login, thường do site chậm – chạy lại là qua.

## Lưu ý

- Test chạy trên **site demo công khai**, dùng chung tài khoản `Admin / admin123`.
  Người khác có thể thay đổi dữ liệu bất cứ lúc nào (vd tên hiển thị của Admin),
  nên các test tránh so sánh với dữ liệu có thể bị đổi.
- Các test bảo mật (SQL Injection, XSS) chỉ gửi **một lần đăng nhập** với chuỗi kiểm thử, đúng như test case.
