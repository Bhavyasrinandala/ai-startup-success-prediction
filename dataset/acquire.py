"""Download the historical Crunchbase Startup Investments CSV into dataset/raw/."""

from pathlib import Path
import requests

from utils.config import PROJECT_ROOT
from utils.logger import get_logger

logger = get_logger(__name__)

RAW_DATA_DIR = PROJECT_ROOT / "dataset" / "raw"
DEFAULT_DATASET_URL = (
    "https://raw.githubusercontent.com/mwirtz946/startup_success_classifier/"
    "development/data/investments_VC.csv"
)
DEFAULT_RAW_FILE = RAW_DATA_DIR / "investments_VC.csv"


def download_startup_dataset(
    url: str = DEFAULT_DATASET_URL,
    output_path: Path | None = None,
    force: bool = False,
) -> Path:
    """Download public Crunchbase Startup Investments snapshot CSV."""
    target = output_path or DEFAULT_RAW_FILE
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and not force:
        logger.info("Raw dataset already present at %s", target)
        return target

    logger.info("Downloading dataset from %s ...", url)
    resp = requests.get(url, stream=True, timeout=60)
    resp.raise_for_status()
    with target.open("wb") as fh:
        for chunk in resp.iter_content(chunk_size=65536):
            if chunk:
                fh.write(chunk)
    logger.info("Downloaded %s (%d bytes)", target, target.stat().st_size)
    return target


if __name__ == "__main__":
    print(download_startup_dataset())
