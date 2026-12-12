"""Writes the cyipopt version into the packaging files of an unpacked sdist.

The packaging files name a placeholder version. The build writes the version of the requested
sdist into `pyproject.toml` and `meson.build`, so the wheel metadata and the Meson project both
carry the version of the release. The script fails when a file does not contain exactly one
version field. The arguments are the version and the directory of the unpacked sdist.
"""

import pathlib
import re
import sys

VERSION_FIELDS = (
    (
        "pyproject.toml",
        re.compile(r'^version = "[^"]*"$', re.MULTILINE),
        'version = "{version}"',
    ),
    (
        "meson.build",
        re.compile(r"^  version: '[^']*',$", re.MULTILINE),
        "  version: '{version}',",
    ),
)
"""Holds the file name, version line pattern and replacement of each packaging file."""


def write_version(sdist_directory: pathlib.Path, version: str) -> None:
    """Replaces the version line of each packaging file in `sdist_directory` with `version`."""
    for file_name, version_pattern, replacement_template in VERSION_FIELDS:
        file_path = sdist_directory / file_name
        file_text = file_path.read_text(encoding="utf-8")
        new_text, replacement_count = version_pattern.subn(
            lambda _: replacement_template.format(version=version), file_text
        )
        # Another count means the build would not name the release version, so it stops.
        if replacement_count != 1:
            raise RuntimeError(
                f"{file_path} has {replacement_count} version lines, expected one."
            )
        file_path.write_text(new_text, encoding="utf-8")


def main() -> None:
    """Reads the version and the sdist directory from the command line."""
    version = sys.argv[1]
    sdist_directory = pathlib.Path(sys.argv[2])
    write_version(sdist_directory, version)


if __name__ == "__main__":
    main()
