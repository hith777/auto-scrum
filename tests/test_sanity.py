def test_import_cli_entry():
    # Minimal import sanity test for the CLI entry
    import importlib

    m = importlib.import_module("src.start")
    assert hasattr(m, "main")
