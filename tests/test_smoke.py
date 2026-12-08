from floodroute import __version__


def test_package_imports() -> None:
    """The scaffold package imports and reports its version."""
    assert __version__ == "0.1.0"
