import io
import os
import tempfile
from pathlib import Path

from app import app


def test_index_post_with_sample_image():
    app.config.update(TESTING=True)
    client = app.test_client()

    sample_path = Path(__file__).resolve().parent.parent / "sample data" / "tampered.jpg"
    with sample_path.open("rb") as fh:
        data = fh.read()

    response = client.post(
        "/",
        data={"file_upload": (io.BytesIO(data), "tampered.jpg")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 200
