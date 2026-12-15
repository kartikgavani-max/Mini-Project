from __future__ import annotations

import argparse
import json
import shutil
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path


PERSISTENT_ID = "doi:10.7910/DVN/DBW86T"
API_BASE = "https://dataverse.harvard.edu/api"
USER_AGENT = "MultimodalSkinLesionStudentProject/1.0 (+educational research)"


def open_url(url: str, timeout: int):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json, */*"},
    )
    return urllib.request.urlopen(request, timeout=timeout)


def fetch_dataset_metadata() -> dict:
    encoded = urllib.parse.quote(PERSISTENT_ID, safe="")
    url = f"{API_BASE}/datasets/:persistentId/?persistentId={encoded}"
    with open_url(url, timeout=60) as response:
        payload = json.load(response)
    if payload.get("status") != "OK":
        raise RuntimeError(f"Dataverse API returned an error: {payload}")
    return payload["data"]


def download_file(file_id: int, destination: Path) -> None:
    url = f"{API_BASE}/access/datafile/{file_id}"
    temporary = destination.with_suffix(destination.suffix + ".part")
    print(f"Downloading {destination.name}")
    with open_url(url, timeout=120) as response, temporary.open("wb") as output:
        shutil.copyfileobj(response, output, length=1024 * 1024)
    temporary.replace(destination)


def safe_extract(zip_path: Path, output_dir: Path) -> None:
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.infolist():
            resolved = (output_dir / member.filename).resolve()
            if output_dir.resolve() not in resolved.parents and resolved != output_dir.resolve():
                raise ValueError(f"Unsafe ZIP member: {member.filename}")
        archive.extractall(output_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description="Download HAM10000 from Harvard Dataverse")
    parser.add_argument("--output", default="data/raw/ham10000")
    parser.add_argument("--list-only", action="store_true")
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Confirm the multi-gigabyte download",
    )
    parser.add_argument("--keep-zips", action="store_true")
    args = parser.parse_args()

    dataset = fetch_dataset_metadata()
    files = dataset["latestVersion"]["files"]
    selected = []
    for entry in files:
        data_file = entry["dataFile"]
        name = data_file["filename"]
        lower = name.lower()
        if "ham10000_images_part" in lower or "ham10000_metadata" in lower:
            selected.append(
                {
                    "id": int(data_file["id"]),
                    "name": name,
                    "bytes": int(data_file.get("filesize", 0)),
                }
            )
    if not selected:
        raise RuntimeError("Expected HAM10000 files were not found in the Dataverse record")
    total_gib = sum(item["bytes"] for item in selected) / (1024**3)
    print(f"Dataset: {dataset['latestVersion'].get('datasetPersistentId', PERSISTENT_ID)}")
    for item in selected:
        print(f"  {item['name']}: {item['bytes'] / (1024**2):.1f} MiB")
    print(f"Selected download size: approximately {total_gib:.2f} GiB")
    if args.list_only:
        return
    if not args.yes:
        raise SystemExit("Re-run with --yes after confirming available disk space and download size")

    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    for item in selected:
        destination = output / item["name"]
        if destination.exists() and destination.stat().st_size == item["bytes"]:
            print(f"Using existing file {destination.name}")
        else:
            download_file(item["id"], destination)
        if destination.suffix.lower() == ".zip":
            safe_extract(destination, output)
            if not args.keep_zips:
                destination.unlink()
    print(f"HAM10000 files are ready in {output}")


if __name__ == "__main__":
    main()
