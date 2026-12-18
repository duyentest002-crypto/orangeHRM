from playwright.sync_api import Page

RESET_PASSWORD_PATH = "/auth/requestPasswordResetCode"


class ResetPasswordPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator("h6.orangehrm-forgot-password-title")
        self.username = page.locator("input[name='username']")
        self.cancel_button = page.get_by_role("button", name="Cancel")
        self.reset_button = page.get_by_role("button", name="Reset Password")
        # Lỗi 'Required' ngay dưới ô Username
        self.username_error = (page.locator("div.oxd-input-group").filter(has=self.username)
                               .locator("span.oxd-input-field-error-message"))
