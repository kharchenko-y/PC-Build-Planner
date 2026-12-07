"""Verify the classroom workflow in two browsers against a disposable running application."""
import argparse
import re
import uuid
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


PASSWORD = "disposable browser check passphrase"
PARTS = (
    ("cpu", "AMD Ryzen 5 7600"),
    ("motherboard", "MSI PRO B650M-A WIFI"),
    ("ram", "Kingston FURY Beast 16 GB"),
)


def choose(page, slot, name):
    page.locator(f"#slot-{slot} a").first.click()
    wait_for_load(page)
    result = page.locator("#catalogue-results .part-row").filter(has_text=name)
    result.get_by_role("button", name=re.compile("Add|Replace")).click()
    wait_for_load(page)


def wait_for_load(page):
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")


def screenshot(page, path, selector=None):
    wait_for_load(page)
    if selector:
        page.locator(selector).screenshot(path=path, animations="disabled")
    else:
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=path, animations="disabled")


def assert_reflow(page):
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), page.url


def save_html(page, out, name):
    response = page.request.get(page.url)
    assert response.ok
    (out / f"{name}.html").write_text(response.text(), encoding="utf-8")


def run_engine(engine, base, out, capture):
    browser = engine.launch()
    print(f"{engine.name} {browser.version}", flush=True)
    context = browser.new_context(base_url=base, viewport={"width": 1366, "height": 900}, accept_downloads=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
    page.on("response", lambda response: errors.append(f"{response.status} {response.url}")
            if response.status >= 400 else None)
    page.on("requestfailed", lambda request: errors.append(f"{request.failure} {request.url}"))

    def exhibit(name):
        if capture:
            screenshot(page, out / f"{name}.png")
            if name != "login-error":
                save_html(page, out, name)

    page.goto("/")
    page.keyboard.press("Tab")
    focused = page.get_by_role("link", name="Skip to content")
    expect(focused).to_be_focused()
    assert focused.evaluate("(element) => getComputedStyle(element).outlineStyle !== 'none'")
    page.keyboard.press("Enter")
    expect(page.locator("main")).to_be_focused()
    exhibit("home")
    page.get_by_role("link", name="Create a student account").click()
    for label in ("Username", "Password", "Confirm password"):
        expect(page.get_by_label(label, exact=True)).to_be_visible()
    exhibit("register")
    username = f"browser-{engine.name}-{uuid.uuid4().hex[:6]}"
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_label("Confirm password").fill(PASSWORD)
    page.get_by_role("button", name="Create account").click()
    wait_for_load(page)
    expect(page.get_by_role("status")).to_contain_text("Account created")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill("incorrect")
    page.get_by_role("button", name="Log in").click()
    wait_for_load(page)
    expect(page.get_by_role("alert")).to_contain_text("Incorrect username or password")
    expect(page.get_by_label("Username")).to_have_value(username)
    expect(page.get_by_label("Password")).to_have_attribute("aria-invalid", "true")
    exhibit("login-error")
    page.get_by_label("Password").fill(PASSWORD)
    page.get_by_role("button", name="Log in").click()
    wait_for_load(page)
    page.get_by_label("Build name").fill("Campus PC")
    page.get_by_label("Budget (EUR)").fill("800")
    page.get_by_role("button", name="Create build").click()
    wait_for_load(page)
    build = page.url.split("#")[0]
    for slot, model in PARTS:
        choose(page, slot, model)
    expect(page.locator("#summary .total")).to_have_text("€375.00")
    expect(page.locator("#summary")).to_contain_text("€425.00")
    expect(page.locator(".checks .is-ok")).to_have_count(2)
    exhibit("builder")
    page.locator("#slot-cpu").get_by_role("link", name=re.compile("Change")).click()
    wait_for_load(page)
    page.get_by_role("searchbox", name="Search parts").fill("LGA1700")
    with page.expect_response(lambda res: "q=LGA1700" in res.url and res.request.resource_type == "fetch"):
        page.get_by_role("button", name="Search").click()
    expect(page.locator("#catalogue-status")).to_have_text("Search results updated.")
    expect(page.locator(".cat-nav [aria-current=page]")).to_have_attribute("href", re.compile("q=LGA1700"))
    expect(page.locator("#catalogue-results")).not_to_contain_text("AMD Ryzen")
    exhibit("search")
    page.locator("#catalogue-results .part-row").filter(has_text="Intel Core i5-14400F").get_by_role(
        "button", name=re.compile("Replace")).click()
    wait_for_load(page)
    expect(page.locator(".checks .is-bad")).to_contain_text("CPU socket: mismatch")
    exhibit("mismatch")
    choose(page, *PARTS[0])

    for width in (1366, 768, 640, 390):
        page.set_viewport_size({"width": width, "height": 900})
        page.goto(build)
        assert_reflow(page)
        expect(page.get_by_role("heading", name="Campus PC")).to_be_visible()
        if capture and width == 390:
            exhibit("mobile")
        page.get_by_role("link", name="Print parts sheet").click()
        wait_for_load(page)
        assert_reflow(page)
        expect(page.get_by_role("heading", name="Build reports")).to_be_visible()
        page.get_by_role("link", name="Catalogue", exact=True).click()
        wait_for_load(page)
        assert_reflow(page)
        expect(page.get_by_role("searchbox")).to_be_visible()
    page.set_viewport_size({"width": 1366, "height": 900})
    page.goto(build)
    page.get_by_role("link", name="Print parts sheet").click()
    wait_for_load(page)
    with page.expect_download() as downloaded:
        page.get_by_role("link", name="Export CSV").click()
    data = downloaded.value.path().read_text(encoding="utf-8")
    assert "AMD Ryzen 5 7600" in data and "375.00" in data
    exhibit("report")
    page.emulate_media(media="print")
    expect(page.get_by_role("button", name="Print")).to_be_hidden()
    expect(page.locator(".report-table")).to_be_visible()
    if capture:
        page.pdf(path=out / "print-test.pdf", format="A4")
    page.emulate_media(media="screen")
    page.goto("/")
    page.get_by_role("button", name="List", exact=True).click()
    wait_for_load(page)
    assert next(cookie for cookie in context.cookies() if cookie["name"] == "pcbuild_view")["value"] == "list"
    page.goto(build)
    page.get_by_role("link", name="Delete build").click()
    wait_for_load(page)
    expect(page.get_by_role("heading")).to_contain_text("Delete")
    page.get_by_role("button", name=re.compile("Delete")).click()
    wait_for_load(page)
    expect(page.get_by_role("status")).to_contain_text("Build deleted")
    assert not errors, errors
    assert page.request.get(build).status == 404
    page.get_by_role("button", name="Log out").click()
    assert page.request.get("/report").status == 401
    context.close()

    with browser.new_context(base_url=base, java_script_enabled=False) as no_js:
        fallback = no_js.new_page()
        fallback.goto("/login")
        fallback.get_by_label("Username").fill(username)
        fallback.get_by_label("Password").fill(PASSWORD)
        fallback.get_by_role("button", name="Log in").click()
        fallback.goto("/components?category=CPU")
        fallback.get_by_role("searchbox").fill("AM5")
        fallback.get_by_role("button", name="Search").click()
        expect(fallback).to_have_url(re.compile("q=AM5"))
        expect(fallback.locator("#catalogue-results")).to_contain_text("AMD Ryzen 5 7600")
        fallback.goto("/report")
        expect(fallback.get_by_text("Use your browser’s Print command")).to_be_visible()
        expect(fallback.get_by_role("button", name="Print")).to_be_hidden()
    browser.close()
    print("PASS registration, login feedback, CRUD, search, report/CSV, responsive layout, focus, no-JS, logout", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:8765")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        run_engine(playwright.chromium, args.base, args.output, capture=True)
        run_engine(playwright.firefox, args.base, args.output, capture=False)


if __name__ == "__main__":
    main()
