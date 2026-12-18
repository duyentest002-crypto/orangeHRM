import html
import json

from playwright.sync_api import Page

DASHBOARD_PATH = "/dashboard/index"
DASHBOARD_URL = "/web/index.php/dashboard/index"


class DashboardPage:
    def __init__(self, page: Page):
        self.page = page
        self.header_title = page.locator("h6.oxd-topbar-header-breadcrumb-module")
        self.side_menu = page.locator("aside.oxd-sidepanel")
        self.side_menu_items = page.locator("aside.oxd-sidepanel a.oxd-main-menu-item")
        self.user_dropdown = page.locator("span.oxd-userdropdown-tab")
        self.user_avatar = page.locator("img.oxd-userdropdown-img")
        self.user_name = page.locator("p.oxd-userdropdown-name")
        self.logout_menu_item = page.get_by_role("menuitem", name="Logout")

    def logout(self):
        """Click dropdown user > Logout, chờ quay về trang Login."""
        self.user_dropdown.click()
        self.logout_menu_item.click()
        self.page.wait_for_url("**/auth/login", wait_until="domcontentloaded", timeout=60_000)

    def open(self, visual_delay: float = 0) -> dict:
        """Truy cập thẳng URL Dashboard.

        Trả về response THẬT đầu tiên của server cho URL Dashboard:
        {"status": 302, "location": ".../auth/login"} (location = None nếu không chuyển hướng).

        visual_delay (giây) > 0: nếu server chuyển hướng, trình duyệt dừng lại ở URL Dashboard
        `visual_delay` giây (thanh địa chỉ hiện URL Dashboard, kèm thông báo trên trang)
        rồi mới đi tới đúng địa chỉ server trả về. Chỉ để quan sát khi chạy --headed;
        kết quả kiểm tra dựa trên response thật của server nên không bị ảnh hưởng.
        """
        server = {}

        def handle(route):
            response = route.fetch(max_redirects=0)  # response thật của server, chưa theo chuyển hướng
            location = response.headers.get("location")
            server["status"] = response.status
            server["location"] = location

            if visual_delay > 0 and 300 <= response.status < 400 and location:
                route.fulfill(status=200, content_type="text/html; charset=utf-8",
                              body=_redirect_preview_html(route.request.url, location, response.status,
                                                          visual_delay))
            else:
                route.fulfill(response=response)

        pattern = f"**{DASHBOARD_URL}"
        self.page.route(pattern, handle)
        try:
            self.page.goto(DASHBOARD_URL, wait_until="domcontentloaded", timeout=60_000)
        finally:
            self.page.unroute(pattern, handle)

        if server.get("location") and visual_delay > 0:
            # Chờ trang xem trước tự chuyển tới địa chỉ server trả về
            self.page.wait_for_url(server["location"], wait_until="domcontentloaded", timeout=60_000)
        return server


def _redirect_preview_html(url: str, location: str, status: int, seconds: float) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>OrangeHRM</title></head>
<body style="margin:0;background:#f5f5f5;font:16px/1.6 Arial,sans-serif">
  <div style="padding:14px 20px;background:#1f2937;color:#fff;font-weight:600">
    TC-019 – Bước 1: Truy cập thẳng URL Dashboard (chưa đăng nhập)<br>{html.escape(url)}
  </div>
  <div style="padding:24px 20px;color:#111">
    Server trả về <b>HTTP {status}</b> – chuyển hướng tới:<br>
    <code>{html.escape(location)}</code><br><br>
    Đang chuyển hướng sau <b id="s">{int(seconds)}</b> giây...
  </div>
  <script>
    let s = {int(seconds)};
    const t = setInterval(() => {{ s--; document.getElementById('s').textContent = s; }}, 1000);
    setTimeout(() => {{ clearInterval(t); location.replace({json.dumps(location)}); }}, {int(seconds * 1000)});
  </script>
</body></html>"""
