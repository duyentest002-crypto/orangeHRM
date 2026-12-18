from playwright.sync_api import Page, expect

LOGIN_PATH = "/web/index.php/auth/login"


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        # Locator lấy từ sheet "Locators" trong OrangeHRM_Login_TestCases.xlsx
        self.logo = page.locator("div.orangehrm-login-branding img")
        self.title = page.locator("h5.orangehrm-login-title")
        self.username = page.locator("input[name='username']")
        self.password = page.locator("input[name='password']")
        self.login_button = page.locator("button[type='submit']")
        self.forgot_password_link = page.locator("p.orangehrm-login-forgot-header")
        self.demo_credentials = page.locator("div.orangehrm-demo-credentials")
        # Footer: các icon mạng xã hội (theo thứ tự LinkedIn, Facebook, Twitter, YouTube)
        self.social_links = page.locator("div.orangehrm-login-footer-sm a")
        self.company_link = page.get_by_role("link", name="OrangeHRM, Inc")
        self.error_message = page.locator("p.oxd-alert-content-text")
        self.required_messages = page.locator("span.oxd-input-field-error-message")
        # Khối bao quanh từng ô (label + input + lỗi 'Required' bên dưới)
        self.username_group = page.locator("div.oxd-input-group").filter(has=self.username)
        self.password_group = page.locator("div.oxd-input-group").filter(has=self.password)
        # Lỗi 'Required' nằm ngay dưới từng ô
        self.username_error = self.username_group.locator("span.oxd-input-field-error-message")
        self.password_error = self.password_group.locator("span.oxd-input-field-error-message")

    def open(self):
        # Không chờ sự kiện "load" (site demo hay tải chậm ảnh/script phụ),
        # chỉ cần HTML sẵn sàng rồi chờ form Login hiển thị.
        self.page.goto(LOGIN_PATH, wait_until="domcontentloaded", timeout=60_000)
        expect(self.username).to_be_visible(timeout=60_000)

    def login(self, username: str, password: str):
        self.username.fill(username)
        self.password.fill(password)
        # Bấm Login sẽ gửi form và tải lại trang (Login lỗi hoặc Dashboard).
        # Chờ điều hướng xong để không đọc nhầm thông báo lỗi cũ của test trước.
        with self.page.expect_navigation(wait_until="domcontentloaded", timeout=60_000):
            self.login_button.click()
