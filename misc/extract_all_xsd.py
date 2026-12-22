import os
from pathlib import Path
import shutil
import tempfile
import zipfile

import py7zr

ARCHIVE_PATH = Path("xsd_schema.zip")
OUTPUT_FOLDER = Path("xsd")


def extract_archive(archive_path: Path, destination: Path) -> None:
    if zipfile.is_zipfile(archive_path):
        with zipfile.ZipFile(archive_path) as archive:
            archive.extractall(destination)
    elif py7zr.is_7zfile(archive_path):
        with py7zr.SevenZipFile(archive_path, mode="r") as archive:
            archive.extractall(destination)
    else:
        raise ValueError(f"Unsupported archive format: {archive_path}")


def extract_all_xsd(
    archive_path: Path = ARCHIVE_PATH, output_folder: Path = OUTPUT_FOLDER
) -> list[str]:
    archive_path = Path(archive_path)
    output_folder = Path(output_folder)
    output_folder.parent.mkdir(parents=True, exist_ok=True)

    print(f"Opening {archive_path}...")

    with tempfile.TemporaryDirectory(
        dir=output_folder.parent, prefix=f".{output_folder.name}-"
    ) as tmp_dir:
        tmp_path = Path(tmp_dir)
        extracted_folder = tmp_path / "extracted"
        flattened_folder = tmp_path / "flattened"
        extracted_folder.mkdir()
        flattened_folder.mkdir()

        extract_archive(archive_path, extracted_folder)

        filenames: list[str] = []
        for root, _, files in os.walk(extracted_folder):
            for filename in files:
                target_path = flattened_folder / filename
                if target_path.exists():
                    raise ValueError(f"Archive contains duplicate filename: {filename}")
                shutil.copyfile(Path(root) / filename, target_path)
                filenames.append(filename)

        if not filenames:
            raise ValueError(f"Archive contains no files: {archive_path}")

        if output_folder.exists():
            shutil.rmtree(output_folder)
        flattened_folder.replace(output_folder)

    for filename in sorted(filenames):
        print(f"Extracted: {filename}")
    print("All files extracted successfully!")
    return filenames


if __name__ == "__main__":
    extract_all_xsd()
