"""Functional browser check against a local Streamlit process."""

import os
import re
import time
from datetime import date, timedelta

from playwright.sync_api import expect, sync_playwright


def load(page, name, data):
    page.set_default_timeout(60000)
    expect.set_options(timeout=30000)
    page.goto(os.getenv("FIRST_LOOK_TEST_URL", "http://127.0.0.1:8501"))
    page.locator('input[type="file"]').set_input_files(
        {"name": name, "mimeType": "text/csv", "buffer": data.encode()}
    )


def visit(page, section):
    page.locator('[data-testid="stSidebar"]').get_by_text(section, exact=False).click()
    expect(page.get_by_role("heading", name=section)).to_be_visible()


def check_navigation(page):
    data = "Area,Team,Product,Channel,Cost\n" + "".join(
        f"A{i % 24},T{i % 12},P{i % 9},C{i % 5},{i}\n" for i in range(1000)
    )
    load(page, "navigation.csv", data)
    expect(page.get_by_text("Rows by Channel", exact=True)).to_be_visible()
    main = page.locator('[data-testid="stMain"]')
    charts = main.locator("canvas")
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
    visit(page, "Variation through time")
    expect(main).to_have_js_property("scrollTop", 0)
    start = time.monotonic()
    visit(page, "Variation within categories")
    expect(page.get_by_text("Rows by Channel", exact=True)).to_be_visible()
    expect(charts.first).to_have_js_property("clientHeight", expanded_height)
    expect(main).to_have_js_property("scrollTop", 640)
    expect(main.locator('input[type="checkbox"]').first).to_be_checked(timeout=5000)
    print(f"Return to a populated comparisons section: {time.monotonic() - start:.2f}s")


def choose(page, label, option):
    page.get_by_role("combobox", name=label, exact=True).click()
    page.get_by_role("option", name=option, exact=True).click()


def check_populated_sections(page):
    data = "Category,Segment,Region,Date,Sales,Profit,Latitude,Longitude\n" + "".join(
        f"Category {i % 3},Segment {i // 3 % 2},Region {i // 6 % 4},"
        f"{date(2024, 1, 1) + timedelta(days=i // 12)},{10 + i % 71},{i % 19 - 7},"
        f"{38.9 + i % 71 / 1000},{-77.0 - i % 53 / 1000}\n"
        for i in range(960)
    )
    started = time.monotonic()
    load(page, "populated.csv", data)
    main = page.locator('[data-testid="stMain"]')
    canvas = main.locator(".echarts-container canvas").first
    expect(canvas).to_be_visible()
    print(f"Upload to first populated section (960 rows): {time.monotonic() - started:.2f}s")
    visit(page, "Variation across space")
    page.get_by_text("Review metadata", exact=True).click()
    choose(page, "Review", "Space")
    choose(page, "Correct an interpretation", "Latitude × Longitude · CRS")
    page.get_by_role("textbox", name="CRS", exact=True).fill("EPSG:4326")
    page.get_by_role("button", name="Apply correction").click()
    expect(main.get_by_role("heading", name="Point map · Latitude × Longitude")).to_be_visible()
    page.get_by_text("Review metadata", exact=True).click()
    expect(page.get_by_role("combobox", name="Review", exact=True)).to_have_count(0)
    for section, marker in [
        ("Variation within measures", "Sales"),
        ("Variation across space", "Point map · Latitude × Longitude"),
        ("Variation through time", "Date field"),
        ("Quantitative relationships", "Horizontal measure"),
        ("Categorical relationships", "Panel dimension"),
        ("Multiple perspectives and variables", "Profile axes"),
        ("Variation within categories", "Rows by Category"),
    ]:
        started = time.monotonic()
        visit(page, section)
        expect(main.get_by_text(marker, exact=True).first).to_be_visible()
        expect(canvas).to_be_visible()
        expect(main.get_by_test_id("stException")).to_have_count(0)
        print(f"{section}: {time.monotonic() - started:.2f}s")

    visit(page, "Multiple perspectives and variables")
    expect(main.get_by_text("Profile axes", exact=True)).to_be_visible()
    profile = main.locator(".echarts-container canvas")
    expect(profile).to_have_count(1)
    expect(profile).to_be_visible()
    profile.scroll_into_view_if_needed()
    bounds = profile.bounding_box()
    assert bounds is not None
    # ECharts puts the first parallel axis 72px from the plot's left edge.
    axis_x = bounds["x"] + 72
    page.mouse.move(axis_x, bounds["y"] + bounds["height"] * 0.2)
    page.mouse.down()
    page.mouse.move(axis_x, bounds["y"] + bounds["height"] * 0.55, steps=12)
    page.mouse.up()
    highlighted = main.get_by_text(re.compile(r"[1-9]\d{0,2} of 960 visible profiles highlighted\."))
    expect(highlighted).to_be_visible()
    count = highlighted.inner_text()
    assert 0 < int(count.split()[0]) < 960
    visit(page, "Variation within measures")
    visit(page, "Multiple perspectives and variables")
    expect(highlighted).to_have_text(count)
    main.get_by_role("button", name="Clear brush").click()
    expect(highlighted).to_have_count(0)
    print("Native profile brush, section return, and clear: passed")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        navigation = browser.new_page()
        check_navigation(navigation)
        navigation.close()
        check_populated_sections(browser.new_page())
        browser.close()
