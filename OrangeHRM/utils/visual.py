from playwright.sync_api import Page

_BANNER_ID = "__test_step_banner__"


def show_step(page: Page, text: str, seconds: float):
    """Hiện dải thông báo ở đầu trang để người xem biết test đang làm gì.

    Chỉ dùng khi chạy chậm để quan sát (seconds > 0); seconds = 0 thì không làm gì.
    Dải thông báo chỉ là phần hiển thị thêm, không ảnh hưởng nội dung trang được kiểm tra.
    """
    if seconds <= 0:
        return
    page.evaluate(
        """([id, text]) => {
            let el = document.getElementById(id);
            if (!el) {
                el = document.createElement('div');
                el.id = id;
                el.style.cssText = 'position:fixed;top:0;left:0;right:0;z-index:2147483647;' +
                    'padding:14px 20px;background:#1f2937;color:#fff;font:600 16px/1.5 Arial,sans-serif;' +
                    'white-space:pre-line;box-shadow:0 2px 8px rgba(0,0,0,.4);pointer-events:none';
                document.body.appendChild(el);
            }
            el.textContent = text;
        }""",
        [_BANNER_ID, text],
    )
    page.wait_for_timeout(seconds * 1000)
    page.evaluate("id => document.getElementById(id)?.remove()", _BANNER_ID)
