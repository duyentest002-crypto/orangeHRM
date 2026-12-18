import re

import pytest
from playwright.sync_api import expect

from pages.dashboard_page import DashboardPage, DASHBOARD_PATH
from pages.login_page import LOGIN_PATH
from pages.reset_password_page import ResetPasswordPage, RESET_PASSWORD_PATH
from utils.visual import show_step

RED = "rgb(235, 9, 16)"  # màu chữ lỗi 'Required' của OrangeHRM


@pytest.mark.smoke
def test_tc005_login_with_valid_credentials(login_page):
    """TC-005: Đăng nhập với Username và Password hợp lệ.

    Steps: 1. Nhập Username  2. Nhập Password  3. Click 'Login'
    Data: Admin / admin123
    Expected: chuyển đến URL chứa '/dashboard/index'; hiển thị tiêu đề 'Dashboard' và menu bên trái.
    """
    login_page.login("Admin", "admin123")

    dashboard = DashboardPage(login_page.page)
    expect(login_page.page).to_have_url(re.compile(re.escape(DASHBOARD_PATH)), timeout=60_000)
    expect(dashboard.header_title).to_have_text("Dashboard")
    expect(dashboard.side_menu).to_be_visible()
    expect(dashboard.side_menu_items.first).to_be_visible()


def test_tc006_login_with_enter_key(login_page):
    """TC-006: Đăng nhập bằng phím Enter.

    Steps: 1. Nhập Username  2. Nhập Password  3. Nhấn phím Enter tại ô Password
    Data: Admin / admin123
    Expected: đăng nhập thành công, chuyển đến trang Dashboard.
    """
    login_page.username.fill("Admin")
    login_page.password.fill("admin123")
    login_page.password.press("Enter")

    dashboard = DashboardPage(login_page.page)
    expect(login_page.page).to_have_url(re.compile(re.escape(DASHBOARD_PATH)), timeout=60_000)
    expect(dashboard.header_title).to_have_text("Dashboard")


def test_tc007_user_name_displayed_after_login(login_page):
    """TC-007: Hiển thị tên người dùng sau khi đăng nhập.

    Pre-condition: đã đăng nhập thành công bằng Admin/admin123
    Steps: 1. Quan sát góc trên bên phải trang Dashboard
    Expected: hiển thị avatar và tên người dùng trong dropdown user.
    """
    # Pre-condition
    login_page.login("Admin", "admin123")
    dashboard = DashboardPage(login_page.page)
    expect(login_page.page).to_have_url(re.compile(re.escape(DASHBOARD_PATH)), timeout=60_000)

    # Step 1 + Expected
    expect(dashboard.user_dropdown).to_be_visible()
    expect(dashboard.user_avatar).to_be_visible()
    expect(dashboard.user_name).to_be_visible()
    # Site demo đổi tên user Admin thường xuyên, nên chỉ kiểm tra tên không rỗng
    expect(dashboard.user_name).to_have_text(re.compile(r"\S+"))


def test_tc008_login_with_wrong_password(login_page):
    """TC-008: Sai Password.

    Steps: 1. Nhập Username đúng  2. Nhập Password sai  3. Click 'Login'
    Data: Admin / wrong123
    Expected: vẫn ở trang Login; hiển thị thông báo lỗi 'Invalid credentials'.
    """
    login_page.login("Admin", "wrong123")

    expect(login_page.error_message).to_be_visible(timeout=60_000)
    expect(login_page.error_message).to_have_text("Invalid credentials")
    expect(login_page.page).to_have_url(re.compile(re.escape(LOGIN_PATH)))
    expect(login_page.login_button).to_be_visible()


def test_tc009_login_with_wrong_username(login_page):
    """TC-009: Sai Username.

    Steps: 1. Nhập Username sai  2. Nhập Password đúng  3. Click 'Login'
    Data: WrongUser / admin123
    Expected: hiển thị thông báo 'Invalid credentials'.
    """
    login_page.login("WrongUser", "admin123")

    expect(login_page.error_message).to_be_visible(timeout=60_000)
    expect(login_page.error_message).to_have_text("Invalid credentials")
    expect(login_page.page).to_have_url(re.compile(re.escape(LOGIN_PATH)))


def test_tc010_login_with_wrong_username_and_password(login_page):
    """TC-010: Sai cả Username và Password.

    Steps: 1. Nhập Username sai  2. Nhập Password sai  3. Click 'Login'
    Data: abc / xyz
    Expected: hiển thị thông báo 'Invalid credentials'.
    """
    login_page.login("abc", "xyz")

    expect(login_page.error_message).to_be_visible(timeout=60_000)
    expect(login_page.error_message).to_have_text("Invalid credentials")
    expect(login_page.page).to_have_url(re.compile(re.escape(LOGIN_PATH)))


def test_tc011_password_is_case_sensitive(login_page):
    """TC-011: Password phân biệt hoa thường.

    Steps: 1. Nhập Username đúng  2. Nhập Password viết hoa  3. Click 'Login'
    Data: Admin / ADMIN123
    Expected: hiển thị thông báo 'Invalid credentials'.
    """
    login_page.login("Admin", "ADMIN123")

    expect(login_page.error_message).to_be_visible(timeout=60_000)
    expect(login_page.error_message).to_have_text("Invalid credentials")
    expect(login_page.page).to_have_url(re.compile(re.escape(LOGIN_PATH)))


def test_tc012_login_with_both_fields_empty(login_page):
    """TC-012: Bỏ trống cả Username và Password.

    Steps: 1. Để trống cả 2 ô  2. Click 'Login'
    Expected: dưới mỗi ô hiển thị 'Required' (chữ đỏ); không gửi request đăng nhập.
    """
    page = login_page.page

    # Ghi lại mọi request đăng nhập (POST /auth/validate) phát sinh khi click Login
    login_requests = []

    def track_login_request(req):
        if req.method == "POST" and "/auth/validate" in req.url:
            login_requests.append(req)

    page.on("request", track_login_request)

    # Step 1: đảm bảo 2 ô trống (test trước có thể đã nhập dữ liệu)
    login_page.username.fill("")
    login_page.password.fill("")

    # Step 2: click Login (không dùng login() vì form không gửi đi, trang không tải lại)
    login_page.login_button.click()

    # Expected: 'Required' dưới mỗi ô
    for error in (login_page.username_error, login_page.password_error):
        expect(error).to_be_visible()
        expect(error).to_have_text("Required")
        expect(error).to_have_css("color", RED)

    # Expected: không gửi request đăng nhập, vẫn ở trang Login
    page.wait_for_timeout(1_000)
    # Gỡ listener vì tab được dùng chung cho các test sau
    page.remove_listener("request", track_login_request)
    assert login_requests == [], f"Không được gửi request đăng nhập, nhưng có: {login_requests}"
    expect(page).to_have_url(re.compile(re.escape(LOGIN_PATH)))


def test_tc013_login_with_empty_username(login_page):
    """TC-013: Bỏ trống Username.

    Steps: 1. Để trống Username  2. Nhập Password  3. Click 'Login'
    Data: Password: admin123
    Expected: dưới ô Username hiển thị 'Required'; ô Password không báo lỗi.
    """
    login_page.username.fill("")
    login_page.password.fill("admin123")
    # Không dùng login(): form không gửi đi nên trang không tải lại
    login_page.login_button.click()

    expect(login_page.username_error).to_be_visible()
    expect(login_page.username_error).to_have_text("Required")
    expect(login_page.username_error).to_have_css("color", RED)

    expect(login_page.password_error).to_have_count(0)
    expect(login_page.page).to_have_url(re.compile(re.escape(LOGIN_PATH)))


def test_tc014_login_with_empty_password(login_page):
    """TC-014: Bỏ trống Password.

    Steps: 1. Nhập Username  2. Để trống Password  3. Click 'Login'
    Data: Username: Admin
    Expected: dưới ô Password hiển thị 'Required'; ô Username không báo lỗi.
    """
    login_page.username.fill("Admin")
    login_page.password.fill("")
    # Không dùng login(): form không gửi đi nên trang không tải lại
    login_page.login_button.click()

    expect(login_page.password_error).to_be_visible()
    expect(login_page.password_error).to_have_text("Required")
    expect(login_page.password_error).to_have_css("color", RED)

    expect(login_page.username_error).to_have_count(0)
    expect(login_page.page).to_have_url(re.compile(re.escape(LOGIN_PATH)))


def test_tc015_login_with_whitespace_only(login_page):
    """TC-015: Chỉ nhập khoảng trắng.

    Steps: 1. Nhập khoảng trắng vào cả 2 ô  2. Click 'Login'
    Data: Username: '   ' / Password: '   '
    Expected: không đăng nhập được; hiển thị 'Required' hoặc 'Invalid credentials'.
    (Thực tế OrangeHRM hiện 'Required' dưới cả 2 ô, không gửi request đăng nhập.)
    """
    login_page.username.fill("   ")
    login_page.password.fill("   ")
    # Không dùng login(): tuỳ cách hệ thống xử lý, form có thể không gửi đi
    login_page.login_button.click()

    # Expected: 'Required' hoặc 'Invalid credentials'
    error_shown = login_page.required_messages.or_(login_page.error_message)
    expect(error_shown.first).to_be_visible(timeout=60_000)

    # Expected: không đăng nhập được
    expect(login_page.page).to_have_url(re.compile(re.escape(LOGIN_PATH)))
    expect(login_page.login_button).to_be_visible()


def test_tc016_required_message_disappears_after_typing(login_page):
    """TC-016: Thông báo 'Required' biến mất sau khi nhập.

    Pre-condition: đang hiển thị lỗi 'Required' ở ô Username (như TC-012)
    Steps: 1. Nhập 'Admin' vào ô Username
    Data: Username: Admin
    Expected: thông báo 'Required' dưới ô Username biến mất.
    """
    # Pre-condition: để trống 2 ô, click Login để hiện lỗi 'Required'
    # (tự tạo trong test, không phụ thuộc TC-012 có chạy trước hay không)
    login_page.login_button.click()
    expect(login_page.username_error).to_have_text("Required")

    # Step 1
    login_page.username.fill("Admin")

    # Expected
    expect(login_page.username_error).to_have_count(0)


# Dấu hiệu lộ lỗi hệ thống / lỗi CSDL trên trang
SYSTEM_ERROR_PATTERN = re.compile(
    r"SQL|syntax error|mysqli?|PDOException|Exception|Stack trace|Fatal error|"
    r"Warning:|Traceback|Internal Server Error",
    re.IGNORECASE,
)


def test_tc017_login_with_sql_injection(login_page):
    """TC-017: Chuỗi SQL Injection.

    Steps: 1. Nhập chuỗi SQL vào Username  2. Nhập Password bất kỳ  3. Click 'Login'
    Data: Username: ' OR '1'='1 / Password: ' OR '1'='1
    Expected: không đăng nhập được; hiển thị 'Invalid credentials'; không lộ lỗi hệ thống.
    """
    page = login_page.page
    sql = "' OR '1'='1"

    # Ghi lại response của request đăng nhập để kiểm tra server không bị lỗi 5xx
    with page.expect_response(lambda r: "/auth/validate" in r.url) as resp_info:
        login_page.login(sql, sql)
    response = resp_info.value

    # Không đăng nhập được, hiển thị 'Invalid credentials'
    expect(login_page.error_message).to_have_text("Invalid credentials", timeout=60_000)
    expect(page).to_have_url(re.compile(re.escape(LOGIN_PATH)))

    # Không lộ lỗi hệ thống
    assert response.status < 500, f"Server lỗi khi nhận chuỗi SQL: HTTP {response.status}"
    expect(page.locator("body")).not_to_have_text(SYSTEM_ERROR_PATTERN)


def test_tc018_login_with_xss_script(login_page):
    """TC-018: Chuỗi XSS.

    Steps: 1. Nhập script vào Username  2. Click 'Login'
    Data: Username: <script>alert(1)</script> / Password: abc
    Expected: không xuất hiện popup alert; hiển thị 'Invalid credentials'.
    """
    page = login_page.page

    # Ghi lại mọi popup (alert/confirm/prompt) xuất hiện; tự đóng để test không bị treo
    dialogs = []

    def on_dialog(dialog):
        dialogs.append(f"{dialog.type}: {dialog.message}")
        dialog.dismiss()

    page.on("dialog", on_dialog)
    try:
        login_page.login("<script>alert(1)</script>", "abc")

        expect(login_page.error_message).to_have_text("Invalid credentials", timeout=60_000)
        expect(page).to_have_url(re.compile(re.escape(LOGIN_PATH)))

        # Chờ thêm chút để script (nếu bị chèn vào trang) có thời gian chạy
        page.wait_for_timeout(1_000)
        assert dialogs == [], f"Xuất hiện popup do XSS: {dialogs}"
    finally:
        # Gỡ listener vì tab được dùng chung cho các test sau
        page.remove_listener("dialog", on_dialog)


def test_tc019_access_dashboard_without_login(login_page, visual_delay):
    """TC-019: Truy cập Dashboard khi chưa đăng nhập.

    Pre-condition: chưa đăng nhập (xoá cookie)
    Steps: 1. Truy cập thẳng URL Dashboard
    Data: URL: .../web/index.php/dashboard/index
    Expected: bị chuyển hướng về trang Login.
    """
    page = login_page.page

    # Pre-condition: xoá cookie để chắc chắn chưa đăng nhập
    page.context.clear_cookies()

    # Step 1: truy cập thẳng URL Dashboard.
    # Khi chạy chậm (--slowmo), trình duyệt dừng ở URL Dashboard vài giây (thanh địa chỉ
    # hiện URL Dashboard) rồi mới chuyển hướng, để kịp quan sát.
    server = DashboardPage(page).open(visual_delay=visual_delay)
    print(f"\n[TC-019] Server trả về: HTTP {server['status']} -> {server['location']}")

    # Server phải chuyển hướng (3xx) về trang Login, không trả nội dung Dashboard
    assert 300 <= server["status"] < 400, (
        f"Không có chuyển hướng: Dashboard trả HTTP {server['status']} khi chưa đăng nhập")
    assert LOGIN_PATH in (server["location"] or ""), (
        f"Chuyển hướng không về trang Login: {server['location']}")

    # Expected: bị chuyển về trang Login, không thấy nội dung Dashboard
    expect(page).to_have_url(re.compile(re.escape(LOGIN_PATH)), timeout=60_000)
    expect(login_page.username).to_be_visible()
    expect(login_page.login_button).to_be_visible()
    expect(DashboardPage(page).side_menu).to_have_count(0)

    show_step(page, f"TC-019 – Kết quả: bị chuyển hướng về trang Login\n{page.url}", visual_delay)


def test_tc020_back_button_after_logout(login_page, visual_delay):
    """TC-020: Nhấn Back sau khi Logout.

    Pre-condition: đã đăng nhập thành công
    Steps: 1. Click dropdown user > Logout  2. Nhấn nút Back của trình duyệt
    Expected: không vào lại được Dashboard; ở lại / quay về trang Login.
    """
    page = login_page.page
    dashboard = DashboardPage(page)

    # Pre-condition: đăng nhập Admin/admin123
    login_page.login("Admin", "admin123")
    expect(page).to_have_url(re.compile(re.escape(DASHBOARD_PATH)), timeout=60_000)
    expect(dashboard.side_menu).to_be_visible()

    # Step 1: dropdown user > Logout
    show_step(page, "TC-020 – Bước 1: Click dropdown user > Logout", visual_delay)
    dashboard.logout()
    expect(login_page.username).to_be_visible(timeout=60_000)

    # Step 2: nhấn Back
    show_step(page, "TC-020 – Bước 2: Nhấn nút Back của trình duyệt", visual_delay)
    page.go_back(wait_until="domcontentloaded", timeout=60_000)

    # Expected: không vào lại được Dashboard, quay về trang Login.
    # (Thực tế: trình duyệt mở lại URL Dashboard trong chốc lát, rồi OrangeHRM phát hiện
    #  phiên đã hết và tự chuyển về Login -> chờ tới khi về Login.)
    expect(page).to_have_url(re.compile(re.escape(LOGIN_PATH)), timeout=60_000)
    expect(login_page.username).to_be_visible(timeout=60_000)
    expect(dashboard.side_menu).to_have_count(0)
    expect(dashboard.user_dropdown).to_have_count(0)

    show_step(page, f"TC-020 – Kết quả: không vào lại được Dashboard, đang ở trang Login\n{page.url}",
              visual_delay)


def test_tc021_password_not_in_url(login_page, visual_delay):
    """TC-021: Password không hiển thị trên URL.

    Steps: 1. Đăng nhập với tài khoản hợp lệ  2. Quan sát URL
    Data: Admin / admin123
    Expected: URL không chứa username/password.
    """
    page = login_page.page
    username, password = "Admin", "admin123"

    # Ghi lại URL của mọi trang (document) đi qua trong lúc đăng nhập, kể cả các bước
    # chuyển hướng ở giữa – không chỉ URL cuối cùng trên thanh địa chỉ.
    visited = []

    def track(req):
        if req.resource_type == "document":
            visited.append((req.method, req.url))

    page.on("request", track)
    try:
        # Step 1
        login_page.login(username, password)
        expect(page).to_have_url(re.compile(re.escape(DASHBOARD_PATH)), timeout=60_000)
    finally:
        page.remove_listener("request", track)

    # Step 2: quan sát URL
    print("\n[TC-021] Các URL đã đi qua khi đăng nhập:")
    for method, url in visited:
        print(f"  {method:4} {url}")
    show_step(page, f"TC-021 – Bước 2: Quan sát URL\n{page.url}", visual_delay)

    # Expected: không URL nào chứa username/password
    for method, url in visited + [("", page.url)]:
        assert password not in url, f"URL chứa password: {url}"
        assert username not in url, f"URL chứa username: {url}"
        assert not re.search(r"[?&](username|password)=", url, re.IGNORECASE), \
            f"URL có tham số đăng nhập: {url}"

    # Thông tin đăng nhập được gửi bằng POST (trong body), không phải GET (trên URL)
    assert any(m == "POST" and "/auth/validate" in u for m, u in visited), \
        f"Request đăng nhập không dùng POST: {visited}"


@pytest.mark.smoke
def test_tc022_logout_successfully(login_page, visual_delay):
    """TC-022: Đăng xuất thành công.

    Pre-condition: đã đăng nhập thành công
    Steps: 1. Click dropdown user góc phải  2. Click 'Logout'
    Expected: chuyển về trang Login (URL chứa '/auth/login').
    """
    page = login_page.page
    dashboard = DashboardPage(page)

    # Pre-condition: đăng nhập Admin/admin123
    login_page.login("Admin", "admin123")
    expect(page).to_have_url(re.compile(re.escape(DASHBOARD_PATH)), timeout=60_000)

    # Step 1: click dropdown user góc phải -> menu hiện ra, có mục Logout
    show_step(page, "TC-022 – Bước 1: Click dropdown user góc phải", visual_delay)
    dashboard.user_dropdown.click()
    expect(dashboard.logout_menu_item).to_be_visible()

    # Step 2: click Logout
    show_step(page, "TC-022 – Bước 2: Click 'Logout'", visual_delay)
    dashboard.logout_menu_item.click()

    # Expected: về trang Login (URL chứa '/auth/login')
    expect(page).to_have_url(re.compile(re.escape("/auth/login")), timeout=60_000)
    expect(login_page.username).to_be_visible(timeout=60_000)
    expect(login_page.login_button).to_be_visible()

    show_step(page, f"TC-022 – Kết quả: đã đăng xuất, về trang Login\n{page.url}", visual_delay)


def test_tc023_navigate_to_reset_password(login_page, visual_delay):
    """TC-023: Điều hướng đến trang Reset Password.

    Steps: 1. Click link 'Forgot your password?'
    Expected: chuyển đến URL chứa '/auth/requestPasswordResetCode'; hiển thị tiêu đề 'Reset Password'.
    """
    page = login_page.page
    reset_page = ResetPasswordPage(page)

    # Step 1
    show_step(page, "TC-023 – Bước 1: Click link 'Forgot your password?'", visual_delay)
    login_page.forgot_password_link.click()

    # Expected
    expect(page).to_have_url(re.compile(re.escape(RESET_PASSWORD_PATH)), timeout=60_000)
    expect(reset_page.title).to_have_text("Reset Password", timeout=60_000)

    show_step(page, f"TC-023 – Kết quả: đang ở trang Reset Password\n{page.url}", visual_delay)


def test_tc024_cancel_reset_password(login_page, visual_delay):
    """TC-024: Huỷ reset password.

    Pre-condition: đang ở trang Reset Password
    Steps: 1. Click nút 'Cancel'
    Expected: quay lại trang Login.
    """
    page = login_page.page
    reset_page = ResetPasswordPage(page)

    # Pre-condition: đang ở trang Reset Password
    _go_to_reset_password(login_page)

    # Step 1
    show_step(page, "TC-024 – Bước 1: Click nút 'Cancel'", visual_delay)
    reset_page.cancel_button.click()

    # Expected: quay lại trang Login
    expect(page).to_have_url(re.compile(re.escape(LOGIN_PATH)), timeout=60_000)
    expect(login_page.title).to_have_text("Login", timeout=60_000)
    expect(login_page.username).to_be_visible()
    expect(login_page.login_button).to_be_visible()

    show_step(page, f"TC-024 – Kết quả: đã quay lại trang Login\n{page.url}", visual_delay)


def _go_to_reset_password(login_page) -> ResetPasswordPage:
    """Pre-condition chung 'Đang ở trang Reset Password':
    từ trang Login click 'Forgot your password?' và chờ trang Reset Password hiển thị."""
    page = login_page.page
    reset_page = ResetPasswordPage(page)
    login_page.forgot_password_link.click()
    expect(page).to_have_url(re.compile(re.escape(RESET_PASSWORD_PATH)), timeout=60_000)
    expect(reset_page.title).to_have_text("Reset Password", timeout=60_000)
    return reset_page


def test_tc025_reset_password_with_empty_username(login_page, visual_delay):
    """TC-025: Reset password bỏ trống Username.

    Pre-condition: đang ở trang Reset Password
    Steps: 1. Để trống Username  2. Click 'Reset Password'
    Expected: hiển thị 'Required' dưới ô Username.
    """
    page = login_page.page

    # Pre-condition
    reset_page = _go_to_reset_password(login_page)

    # Step 1: để trống Username
    show_step(page, "TC-025 – Bước 1: Để trống Username", visual_delay)
    reset_page.username.fill("")

    # Step 2: click Reset Password (form không gửi đi nên trang không chuyển)
    show_step(page, "TC-025 – Bước 2: Click 'Reset Password'", visual_delay)
    reset_page.reset_button.click()

    # Expected: 'Required' dưới ô Username, vẫn ở trang Reset Password
    expect(reset_page.username_error).to_be_visible()
    expect(reset_page.username_error).to_have_text("Required")
    expect(reset_page.username_error).to_have_css("color", RED)
    expect(page).to_have_url(re.compile(re.escape(RESET_PASSWORD_PATH)))

    show_step(page, "TC-025 – Kết quả: hiển thị 'Required' dưới ô Username", visual_delay)


@pytest.mark.xfail(
    reason="Lỗi đã biết (2026-12-17): site demo trả 'Reset password link was not sent' "
           "thay vì 'Reset Password link sent successfully'",
    strict=False,
)
def test_tc026_send_reset_password_request(login_page, visual_delay):
    """TC-026: Gửi yêu cầu reset password.

    Pre-condition: đang ở trang Reset Password
    Steps: 1. Nhập Username  2. Click 'Reset Password'
    Data: Username: Admin
    Expected: hiển thị trang thông báo 'Reset Password link sent successfully'.
    """
    page = login_page.page

    # Pre-condition
    reset_page = _go_to_reset_password(login_page)

    # Step 1
    show_step(page, "TC-026 – Bước 1: Nhập Username 'Admin'", visual_delay)
    reset_page.username.fill("Admin")

    # Step 2
    show_step(page, "TC-026 – Bước 2: Click 'Reset Password'", visual_delay)
    reset_page.reset_button.click()

    # Expected: trang thông báo gửi link thành công
    expect(reset_page.title).to_have_text("Reset Password link sent successfully", timeout=60_000)
    expect(page).not_to_have_url(re.compile(re.escape(RESET_PASSWORD_PATH)))

    show_step(page, f"TC-026 – Kết quả: đã gửi link reset password\n{page.url}", visual_delay)


def _open_link_in_new_tab(page, link, visual_delay):
    """Click link, chờ tab mới mở ra. Trả về (tab_mới, các URL tab mới đã truy cập).

    Ghi lại cả request đầu tiên của tab mới, vì trang bên ngoài (vd LinkedIn) có thể chặn
    trình duyệt tự động -> tab hiện trang lỗi, nhưng vẫn biết link đã đi tới đâu.
    """
    visited = []

    def track(req):
        if req.resource_type != "document":
            return
        try:
            from_page = req.frame.page
        except Exception:
            from_page = None  # request đầu tiên của tab mới: frame chưa sẵn sàng
        if from_page != page:
            visited.append(req.url)

    page.context.on("request", track)
    try:
        with page.context.expect_page(timeout=30_000) as new_tab_info:
            link.click()
        new_tab = new_tab_info.value
        try:
            new_tab.wait_for_load_state("domcontentloaded", timeout=30_000)
        except Exception:
            pass  # trang ngoài tải chậm/bị chặn: vẫn kiểm tra theo URL đã truy cập
        if visual_delay:
            new_tab.wait_for_timeout(visual_delay * 1000)
    finally:
        page.context.remove_listener("request", track)
    return new_tab, visited + [new_tab.url]


# (tên icon, vị trí trong footer, tên miền mong đợi của trang OrangeHRM tương ứng)
SOCIAL_LINKS = [
    ("LinkedIn", 0, r"linkedin\.com/company/orangehrm"),
    ("Facebook", 1, r"facebook\.com/OrangeHRM"),
    ("Twitter", 2, r"(twitter|x)\.com/orangehrm"),  # Twitter đã đổi tên miền sang x.com
    ("YouTube", 3, r"youtube\.com/c/OrangeHRMInc"),
]


@pytest.mark.parametrize("name, index, expected_url", SOCIAL_LINKS, ids=[s[0] for s in SOCIAL_LINKS])
def test_tc027_footer_social_links(login_page, visual_delay, name, index, expected_url):
    """TC-027: Link mạng xã hội ở footer.

    Steps: 1. Click lần lượt các icon LinkedIn, Facebook, Twitter, YouTube
    Expected: mỗi link mở tab mới đến trang mạng xã hội tương ứng của OrangeHRM.
    (Mỗi icon là 1 lượt chạy riêng: test_tc027_footer_social_links[LinkedIn], ...)
    """
    page = login_page.page
    link = login_page.social_links.nth(index)
    expect(link).to_be_visible()

    # Link được cấu hình mở tab mới
    expect(link).to_have_attribute("target", "_blank")

    show_step(page, f"TC-027 – Click icon {name}", visual_delay)
    new_tab, visited = _open_link_in_new_tab(page, link, visual_delay)
    try:
        print(f"\n[TC-027] {name}: {visited}")
        # Tab mới là tab khác, trang Login vẫn giữ nguyên ở tab cũ
        assert new_tab != page
        expect(page).to_have_url(re.compile(re.escape(LOGIN_PATH)))
        # Tab mới đi tới đúng trang mạng xã hội của OrangeHRM
        assert any(re.search(expected_url, url, re.IGNORECASE) for url in visited), \
            f"Tab mới không tới trang {name} của OrangeHRM: {visited}"
    finally:
        new_tab.close()


def test_tc028_footer_company_link(login_page, visual_delay):
    """TC-028: Link 'OrangeHRM, Inc' ở footer.

    Steps: 1. Click link 'OrangeHRM, Inc'
    Expected: mở tab mới đến trang orangehrm.com.
    """
    page = login_page.page
    link = login_page.company_link
    expect(link).to_be_visible()

    # Link được cấu hình mở tab mới
    expect(link).to_have_attribute("target", "_blank")

    # Step 1
    show_step(page, "TC-028 – Bước 1: Click link 'OrangeHRM, Inc'", visual_delay)
    new_tab, visited = _open_link_in_new_tab(page, link, visual_delay)
    try:
        print(f"\n[TC-028] OrangeHRM, Inc: {visited}")
        # Tab mới là tab khác, trang Login vẫn giữ nguyên ở tab cũ
        assert new_tab != page
        expect(page).to_have_url(re.compile(re.escape(LOGIN_PATH)))
        # Tab mới tới trang orangehrm.com (http/https, có hoặc không có www)
        assert any(re.match(r"https?://(www\.)?orangehrm\.com(/|$)", url, re.IGNORECASE)
                   for url in visited), f"Tab mới không tới orangehrm.com: {visited}"
    finally:
        new_tab.close()
