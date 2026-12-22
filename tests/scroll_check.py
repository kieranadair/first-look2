"""Functional browser check against a local Streamlit process."""

import os
import time

from playwright.sync_api import expect, sync_playwright


def check_navigation(page):
    page.set_default_timeout(60000)
    expect.set_options(timeout=30000)
    page.goto("http://127.0.0.1:8501")
    data = "Area,Team,Product,Channel,Cost\n" + "".join(
        f"A{i % 24},T{i % 12},P{i % 9},C{i % 5},{i}\n" for i in range(1000)
    )
    page.locator('input[type="file"]').set_input_files(
        {"name": "sample.csv", "mimeType": "text/csv", "buffer": data.encode()}
    )
    expect(page.get_by_text("Rows by Channel", exact=True)).to_be_visible()
    main = page.locator('[data-testid="stMain"]')
    charts = main.locator("canvas")
    expect(charts).to_have_count(4)
    expect(charts.first).to_be_visible()
    initial_height = charts.first.evaluate("el => el.clientHeight")
    toggle = page.get_by_text("Expand chart", exact=True).first
    start = time.monotonic()
    toggle.click()
    expect(main.locator('input[type="checkbox"]').first).to_be_checked(timeout=5000)
    expect(charts.first).not_to_have_js_property("clientHeight", initial_height)
    expect(charts.first).to_be_visible()
    expanded_height = charts.first.evaluate("el => el.clientHeight")
    assert expanded_height > initial_height
    print(f"Expand control: {time.monotonic() - start:.2f}s")
    main.evaluate("el => el.scrollTop = 640")
    page.wait_for_function('document.querySelector(\'[data-testid="stMain"]\').scrollTop === 640')
    sidebar = page.locator('[data-testid="stSidebar"]')
    sidebar.get_by_text("Variation through time", exact=False).click()
    expect(page.get_by_role("heading", name="Variation through time")).to_be_visible()
    expect(main).to_have_js_property("scrollTop", 0)
    start = time.monotonic()
    sidebar.get_by_text("Variation within categories", exact=False).click()
    expect(page.get_by_text("Rows by Channel", exact=True)).to_be_visible()
    expect(charts).to_have_count(4)
    expect(charts.first).to_have_js_property("clientHeight", expanded_height)
    expect(main).to_have_js_property("scrollTop", 640)
    expect(main.locator('input[type="checkbox"]').first).to_be_checked(timeout=5000)
    print(f"Return to four populated comparisons: {time.monotonic() - start:.2f}s")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        check_navigation(browser.new_page())
        browser.close()
