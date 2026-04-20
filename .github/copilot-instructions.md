# Workflow

The environment variable `DEPS_IMAGE` contains the Docker image with all dependencies pre-installed.
**All project code and tests MUST run inside this container:**

```bash
docker run --rm -v "$(pwd):/repo" -w /repo "$DEPS_IMAGE" python3 -m pytest tests/test_rst.py::test_rst_output_with_fields tests/test_rst.py::test_rst_output_with_multiline_title tests/test_rst.py::test_rst_style_does_not_leak tests/test_style.py::TestStyle::test_style[RST] tests/test_style.py::TestStyle::test_style_reset[RST] -xvs
```

Do NOT `pip install` on the host — the container already has everything.
Make sure all tests passed after making changes.
