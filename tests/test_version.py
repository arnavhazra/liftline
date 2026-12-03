from liftline import __version__
from liftline.cli import main


def test_version_string():
    assert __version__ == "0.1.0"


def test_cli_version(capsys):
    assert main(["version"]) == 0
    assert "liftline 0.1.0" in capsys.readouterr().out
