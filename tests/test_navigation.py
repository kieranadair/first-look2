from streamlit.testing.v1 import AppTest

DATA = b"""Region,Channel,Cost
East,Web,8
East,Phone,2
West,Web,10
West,Phone,8"""


def opened_app():
    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.sidebar.file_uploader[0].set_value(("sales.csv", DATA, "text/csv")).run()
    assert not app.exception
    return app


def test_all_sections_keep_the_table_and_metadata_review_available():
    app = opened_app()
    sections = [option.split("  ")[-1] for option in app.sidebar.radio[0].options]
    assert sections == [
        "Variation within categories", "Variation within measures", "Variation across space",
        "Variation through time", "Quantitative relationships", "Categorical relationships",
        "Multiple perspectives and variables",
    ]
    for section in sections[1:]:
        app.sidebar.radio[0].set_value(section).run()
        assert app.main.title[0].value == section
        if section == "Variation within measures":
            assert [h.value for h in app.main.subheader] == ["Cost"]
        else:
            assert not app.main.subheader
    app.sidebar.toggle[0].set_value(True).run()
    assert "Observations and entities" in app.selectbox[0].options
    app.sidebar.radio[0].set_value(sections[0]).run()
    assert [heading.value for heading in app.main.subheader] == ["Rows by Region", "Rows by Channel"]


def test_navigation_and_corrections_preserve_other_charts():
    app = opened_app()
    app.main.multiselect[1].set_value(["Valid Cost", "Rows"]).run()
    app.main.toggle[1].set_value(True).run()
    assert app.main.toggle[0].value is False
    app.sidebar.radio[0].set_value("Variation through time").run()
    app.sidebar.radio[0].set_value("Variation within categories").run()
    assert app.main.toggle[1].value is True
    assert app.main.multiselect[1].value == ["Valid Cost", "Rows"]
    app.sidebar.toggle[0].set_value(True).run()
    app.selectbox(key="property").select("Region · Role").run()
    app.selectbox[-1].select("identifier")
    app.button[0].click().run()
    assert [h.value for h in app.main.subheader] == ["Comparisons by Channel"]
    assert app.main.toggle[0].value is True
    assert app.main.multiselect[0].value == ["Valid Cost", "Rows"]
    app.selectbox[-1].select("category")
    app.button[0].click().run()
    assert [h.value for h in app.main.subheader] == ["Rows by Region", "Comparisons by Channel"]
    assert app.main.toggle[1].value is True


def test_crowded_chart_filter_stays_local_and_resets_on_replacement():
    app = opened_app()
    rows = "Area,Team,Cost\n" + "".join(f"A{i % 25},T{i % 20},{i}\n" for i in range(100))
    upload = ("crowded.csv", rows.encode(), "text/csv")
    app.sidebar.file_uploader[0].set_value(upload).run()
    def filters():
        return [w for w in app.main.multiselect if w.label.startswith("Show only")]

    assert len(filters()) == 2
    filters()[0].set_value(["A4", "A6"]).run()
    assert not app.exception
    app.main.checkbox[0].set_value(True).run()
    app.main.checkbox[1].set_value(True).run()
    tables = [frame.value for frame in app.dataframe if "Group" in frame.value]
    assert set(tables[0]["Group"]) == {"A4", "A6"}
    assert len(tables[1]) == 20
    app.sidebar.radio[0].set_value("Variation across space").run()
    app.sidebar.radio[0].set_value("Variation within categories").run()
    assert filters()[0].value == ["A4", "A6"]
    app.sidebar.file_uploader[0].set_value(("second.csv", *upload[1:])).run()
    assert all(not w.value for w in filters())


def test_cleared_comparison_stays_on_rows():
    app = opened_app()
    app.main.multiselect[0].set_value([]).run()
    app.sidebar.radio[0].set_value("Variation through time").run()
    app.sidebar.radio[0].set_value("Variation within categories").run()
    assert app.main.multiselect[0].value == []
    assert app.main.subheader[0].value == "Rows by Region"


def test_all_eligible_calculations_remain_selectable_beyond_the_aligned_defaults():
    app = opened_app()
    compare = next(w for w in app.main.multiselect if w.label == "Compare by Region")
    nondefault = next(name for name in compare.options if name not in compare.value)
    compare.set_value([nondefault]).run()
    next(w for w in app.main.checkbox if w.label == "Values, denominators and eligibility").set_value(True).run()
    available, values = [table.value for table in app.main.dataframe[:2]]
    options = next(w.options for w in app.main.multiselect if w.label == "Compare by Region")
    assert set(available["Calculation"]) == set(options)
    assert nondefault in values.columns
    assert set(values["Group"]) == {"East", "West"}
    assert not app.exception
