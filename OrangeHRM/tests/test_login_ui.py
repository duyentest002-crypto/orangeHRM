import pytest
from playwright.sync_api import expect


@pytest.mark.ui
def test_tc001_login_page_displays_all_elements(login_page):
    """TC-001: Hiển thị đầy đủ các thành phần trang Login.

    Expected: logo OrangeHRM, tiêu đề 'Login', ô Username, ô Password,
    nút 'Login', link 'Forgot your password?', khung gợi ý tài khoản demo.
    """
    expect(login_page.page).to_have_url(
        "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"
    )

    expect(login_page.logo).to_be_visible()

    expect(login_page.title).to_be_visible()
    expect(login_page.title).to_have_text("Login")

    expect(login_page.username).to_be_visible()
    expect(login_page.username).to_be_editable()

    expect(login_page.password).to_be_visible()
    expect(login_page.password).to_be_editable()

    expect(login_page.login_button).to_be_visible()
    expect(login_page.login_button).to_be_enabled()
    expect(login_page.login_button).to_have_text("Login")

    expect(login_page.forgot_password_link).to_be_visible()
    expect(login_page.forgot_password_link).to_have_text("Forgot your password?")

    expect(login_page.demo_credentials).to_be_visible()
    expect(login_page.demo_credentials).to_contain_text("Username : Admin")
    expect(login_page.demo_credentials).to_contain_text("Password : admin123")


@pytest.mark.ui
def test_tc002_username_password_placeholders(login_page):
    """TC-002: Placeholder của ô Username và Password.

    Expected: ô Username có placeholder 'Username'; ô Password có placeholder 'Password'.
    """
    expect(login_page.username).to_have_attribute("placeholder", "Username")
    expect(login_page.password).to_have_attribute("placeholder", "Password")


@pytest.mark.ui
def test_tc003_password_is_masked(login_page):
    """TC-003: Ô Password che ký tự nhập vào.

    Steps: 1. Nhập 'admin123' vào ô Password  2. Kiểm tra thuộc tính type của ô
    Expected: ký tự hiển thị dạng dấu chấm; input có type='password'.
    """
    login_page.password.fill("admin123")

    # Ô đã nhận đúng giá trị (dữ liệu vẫn được nhập, chỉ bị che khi hiển thị)
    expect(login_page.password).to_have_value("admin123")
    # type='password' => trình duyệt hiển thị dạng dấu chấm, không lộ ký tự thật
    expect(login_page.password).to_have_attribute("type", "password")
    # Mật khẩu không bị lộ dưới dạng text trên trang
    expect(login_page.page.get_by_text("admin123", exact=True)).to_have_count(0)


@pytest.mark.ui
def test_tc004_browser_tab_title(login_page):
    """TC-004: Tiêu đề tab trình duyệt.

    Expected: title trang là 'OrangeHRM'.
    """
    expect(login_page.page).to_have_title("OrangeHRM")
