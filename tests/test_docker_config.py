import tomllib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_streamlit_config_keeps_cors_enabled_and_upload_limit():
    config = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    server = config["server"]

    assert server.get("enableCORS", True) is not False
    assert server["enableXsrfProtection"] is True
    assert server["maxUploadSize"] == 10


def test_dockerfile_copies_streamlit_config_before_permissions_and_user():
    lines = (ROOT / "Dockerfile").read_text(encoding="utf-8").splitlines()
    copy_line = next(
        index
        for index, line in enumerate(lines)
        if line.strip().split() == ["COPY", ".streamlit/config.toml", ".streamlit/config.toml"]
    )
    permissions_line = next(
        index for index, line in enumerate(lines) if line.strip().startswith("RUN chown ")
    )
    user_line = next(index for index, line in enumerate(lines) if line.strip() == "USER appuser")

    assert copy_line < permissions_line < user_line
