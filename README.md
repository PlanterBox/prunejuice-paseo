# prunejuice-paseo

A [PruneJuice](https://github.com/PlanterBox/prunejuice) plugin that warns (`prj validate`) when the `prunejuice`
plugin is missing from Paseo. It adds one `validate_machine` hook and no commands.

## Install

PruneJuice is private and not on PyPI, so install it from a checkout or the git URL.

```sh
# from local checkouts of both repos (--no-sources: use the local prunejuice, not the git source in pyproject)
uv tool install --no-sources --editable /path/to/prunejuice --with-editable /path/to/prunejuice-paseo

# or from git
uv tool install "prunejuice @ git+https://github.com/PlanterBox/prunejuice" \
  --with "prunejuice-paseo @ git+https://github.com/PlanterBox/prunejuice-paseo"
```

Check with `prj plugins`.

## Develop

```sh
uv sync && uv run pytest && uv run ruff check .
```

`pyproject.toml` takes `prunejuice` from a git branch (`[tool.uv.sources]`). Tests use `prunejuice.testing` and a
fake `paseo` executable.

License: MIT.
