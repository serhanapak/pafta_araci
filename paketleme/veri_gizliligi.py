"""Remove installer-local bookkeeping, retaining runtime metadata and licences."""
from pathlib import PurePosixPath


def dagitim_verisi_mi(destination: str) -> bool:
    path = PurePosixPath(destination.replace("\\", "/"))
    installer_records = {"direct_url.json", "RECORD", "INSTALLER", "REQUESTED"}
    return not (any(part.endswith(".dist-info") for part in path.parts)
                and path.name in installer_records)
