import pytest
from pages.login_page import LoginPage, LOGIN_PATH


@pytest.fixture(scope="session")
def shared_page(browser, base_url):
    """Mở trình duyệt + 1 tab duy nhất, dùng chung cho toàn bộ test trong lần chạy."""
    context = browser.new_context(base_url=base_url)
    page = context.new_page()
    yield page
    context.close()


@pytest.fixture
def login_page(shared_page):
    """Dùng lại trang Login đang mở, KHÔNG refresh nếu trang vẫn sạch.
    Chỉ mở lại trang Login khi test trước để lại "dấu vết":
    - đã rời khỏi trang Login (vd đăng nhập thành công) -> xoá cookie để đăng xuất
    - ô Username / Password còn giá trị cũ
    - còn lỗi 'Required' hoặc thông báo 'Invalid credentials'
    (các lỗi này chỉ mất khi tải lại trang; để lại sẽ làm test sau PASS nhầm)."""
    lp = LoginPage(shared_page)
    if LOGIN_PATH not in shared_page.url:
        shared_page.context.clear_cookies()
        lp.open()
    elif _form_is_dirty(lp):
        lp.open()
    return lp


@pytest.fixture(scope="session")
def visual_delay(pytestconfig):
    """Thời gian dừng thêm (giây) để kịp nhìn các bước diễn ra quá nhanh (vd chuyển hướng).
    Chỉ bật khi chạy chậm để quan sát (--slowmo > 0); chạy bình thường thì = 0."""
    slowmo = pytestconfig.getoption("slowmo", default=0) or 0
    return 2 if slowmo > 0 else 0


def _form_is_dirty(lp: LoginPage) -> bool:
    return (
        lp.username.input_value() != ""
        or lp.password.input_value() != ""
        or lp.required_messages.count() > 0
        or lp.error_message.count() > 0
    )
