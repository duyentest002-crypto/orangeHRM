"""Ghi kết quả chạy pytest vào file Excel test case (cột Actual Result / Status / Tester).

Cách dùng (chạy trong thư mục OrangeHRM):
    1. Chạy test, xuất kết quả JUnit XML:
       ..\\Project-2\\venv\\Scripts\\python.exe -m pytest -k "not tc026" -o addopts=-v --junitxml=reports/junit.xml
    2. Ghi kết quả vào Excel:
       ..\\Project-2\\venv\\Scripts\\python.exe -m utils.write_results_to_excel

Tuỳ chọn:
    --junit   file kết quả JUnit XML       (mặc định: reports/junit.xml)
    --xlsx    file Excel test case         (mặc định: OrangeHRM_Login_TestCases.xlsx)
    --tester  tên ghi vào cột Tester       (mặc định: Automation (pytest + Playwright))
    --date    ngày chạy ghi vào kết quả    (mặc định: hôm nay)

Quy tắc ghi Status:
    - Mọi lượt chạy của TC đều pass            -> Pass   (TC-027 có 4 lượt, cả 4 phải pass)
    - Có lượt fail / error / xfail (lỗi đã biết) -> Fail
    - Bị skip, hoặc không chạy (vd -k "not tc026") -> Not Run
Trước khi ghi, file Excel gốc được sao lưu vào reports/ (kèm thời gian).
"""
import argparse
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date, datetime
from pathlib import Path

import openpyxl

SHEET = "Test Cases"
HEADER_ROW = 5

# Kết quả thực tế đáng chú ý, ghi vào Actual Result khi TC Pass (thay cho "Đúng như Expected Result").
PASS_NOTES = {
    "TC-015": "Hiển thị 'Required' dưới cả 2 ô (khoảng trắng bị coi như ô trống); không gửi request đăng nhập.",
    "TC-017": "Hiển thị 'Invalid credentials'; server không lỗi 5xx; không lộ lỗi hệ thống.",
    "TC-018": "Không xuất hiện popup; hiển thị 'Invalid credentials'.",
    "TC-019": "Server trả HTTP 302 chuyển hướng về /auth/login.",
    "TC-020": "Sau Back, URL Dashboard mở lại trong chốc lát rồi tự chuyển về trang Login; không vào được Dashboard.",
    "TC-021": "URL không chứa username/password; đăng nhập gửi bằng POST /auth/validate.",
    "TC-027": "Cả 4 link mở tab mới đúng trang OrangeHRM. Twitter chuyển hướng sang x.com; "
              "LinkedIn chặn trình duyệt tự động nên tab hiện trang lỗi (link vẫn đúng địa chỉ).",
    "TC-028": "Mở tab mới tới orangehrm.com (http://www.orangehrm.com -> https://orangehrm.com).",
}

# Lỗi đã biết: ghi thêm vào Actual Result khi TC Fail hoặc không chạy.
KNOWN_ISSUES = {
    "TC-026": "Lỗi đã biết (2026-12-17): site demo trả 'Reset password link was not sent' "
              "thay vì 'Reset Password link sent successfully'.",
}


def read_junit(path: Path) -> dict:
    """Đọc JUnit XML -> {"TC-001": [(tên test, status, message), ...]}."""
    results = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        m = re.search(r"tc(\d{3})", case.get("name", ""))
        if not m:
            continue
        status, message = "Pass", ""
        for tag in ("failure", "error", "skipped"):
            el = case.find(tag)
            if el is None:
                continue
            message = (el.get("message") or "").strip()[:200]
            if tag == "skipped":
                # pytest ghi xfail thành <skipped type="pytest.xfail">: là lỗi đã biết -> Fail
                status = "Fail" if el.get("type") == "pytest.xfail" else "Not Run"
            else:
                status = "Fail"
        results.setdefault(f"TC-{m.group(1)}", []).append((case.get("name"), status, message))
    return results


def summarize(tc_id: str, runs: list, run_date: str) -> tuple[str, str]:
    """Gộp các lượt chạy của 1 TC -> (Status, Actual Result)."""
    known = KNOWN_ISSUES.get(tc_id, "")
    if not runs:
        return "Not Run", f"Không chạy trong lần chạy {run_date}. {known}".strip()

    fails = [r for r in runs if r[1] == "Fail"]
    not_run = [r for r in runs if r[1] == "Not Run"]
    if fails:
        detail = "; ".join(f"{name}: {msg}" for name, _, msg in fails)
        if known and known[:40] in detail:
            known = ""  # lý do xfail trong test đã ghi lỗi đã biết, không ghi lặp
        return "Fail", f"[{run_date}] {detail} {known}".strip()
    if not_run:
        detail = "; ".join(f"{name}: {msg}" for name, _, msg in not_run)
        return "Not Run", f"[{run_date}] Bị skip – {detail}"
    return "Pass", f"[{run_date}] {PASS_NOTES.get(tc_id, 'Đúng như Expected Result.')}"


def main():
    parser = argparse.ArgumentParser(description="Ghi kết quả pytest (JUnit XML) vào file Excel test case.")
    parser.add_argument("--junit", default="reports/junit.xml")
    parser.add_argument("--xlsx", default="OrangeHRM_Login_TestCases.xlsx")
    parser.add_argument("--tester", default="Automation (pytest + Playwright)")
    parser.add_argument("--date", default=date.today().isoformat())
    args = parser.parse_args()

    junit, xlsx = Path(args.junit), Path(args.xlsx)
    if not junit.exists():
        sys.exit(f"Không thấy {junit}. Hãy chạy pytest với --junitxml={junit} trước.")

    results = read_junit(junit)

    # Sao lưu file Excel trước khi ghi
    backup = Path("reports") / f"{xlsx.stem}.backup_{datetime.now():%Y%m%d_%H%M%S}{xlsx.suffix}"
    backup.parent.mkdir(exist_ok=True)
    shutil.copy2(xlsx, backup)

    wb = openpyxl.load_workbook(xlsx)
    ws = wb[SHEET]
    header = [c.value for c in ws[HEADER_ROW]]
    col = {name: header.index(name) + 1 for name in ("TC ID", "Actual Result", "Status", "Tester")}

    counts = Counter()
    for row in range(HEADER_ROW + 1, ws.max_row + 1):
        tc_id = ws.cell(row, col["TC ID"]).value
        if not tc_id:
            continue
        status, actual = summarize(tc_id, results.get(tc_id, []), args.date)
        ws.cell(row, col["Actual Result"]).value = actual
        ws.cell(row, col["Status"]).value = status
        ws.cell(row, col["Tester"]).value = args.tester
        counts[status] += 1
        if status != "Pass":
            print(f"  {tc_id}: {status}")

    # Sheet Summary dùng công thức -> yêu cầu Excel tính lại khi mở file
    wb.calculation.fullCalcOnLoad = True
    try:
        wb.save(xlsx)
    except PermissionError:
        sys.exit(f"Không ghi được {xlsx}: file đang mở trong Excel. Hãy đóng file rồi chạy lại.")

    print(f"Đã ghi {sum(counts.values())} TC vào {xlsx}: {dict(counts)}")
    print(f"Bản sao lưu trước khi ghi: {backup}")


if __name__ == "__main__":
    main()
