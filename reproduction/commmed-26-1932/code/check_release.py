import csv
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".py", ".md", ".txt", ".csv", ".json", ".yml", ".yaml", ".toml"}
CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
LOCAL_PATHS = {
    "Windows drive path": re.compile(
        r"(?<![A-Za-z0-9_])[A-Za-z]:" + r"[\\/]" + r"[^\s,;]+\S"
    ),
    "Windows UNC path": re.compile("\\\\" + r"\\[^\s]+"),
    "Unix user path": re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/[^\s]+"),
}
PRIVATE_DIRECTORIES = {
    "ipd", "inputs", "reconstructions", "patient_records", "raw_ipd",
}
PATIENT_FIELDS = {
    "patient_id", "patientid", "case_id", "caseid", "submitter_id",
    "bcr_patient_barcode", "subject_id", "subjectid", "person_id",
    "medical_record_number", "mrn", "sample_barcode",
}
PATIENT_TIME_FIELDS = {
    "time", "survival_time", "os_time", "pfs_time", "dfs_time",
    "rfs_time", "time_to_event", "follow_up_time",
}
PATIENT_STATUS_FIELDS = {
    "status", "event", "event_status", "os_status", "pfs_status",
    "dfs_status", "rfs_status", "death", "censoring_status",
}
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
MAX_FILE_BYTES = 10 * 1024 * 1024


def normalise_field(value):
    return re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")


def main():
    errors = []
    scanned_text = 0
    scanned_csv = 0
    scanned_files = 0
    total_bytes = 0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "outputs" in path.parts:
            continue
        relative = path.relative_to(ROOT)
        scanned_files += 1
        size = path.stat().st_size
        total_bytes += size
        if CJK.search(str(relative)):
            errors.append(f"{relative}: non-ASCII CJK character in public file name")
        if any(part.lower() in PRIVATE_DIRECTORIES for part in relative.parts[:-1]):
            errors.append(f"{relative}: excluded private-data directory")
        if size > MAX_FILE_BYTES:
            errors.append(f"{relative}: file exceeds 10 MB ({size} bytes)")
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {"LICENSE", ".gitignore"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"{relative}: expected UTF-8 text")
            continue
        scanned_text += 1
        # The detector contains escaped path-pattern examples, not local paths.
        # Other checks, including CJK and email checks, still scan this file.
        if path.resolve() != Path(__file__).resolve():
            for label, pattern in LOCAL_PATHS.items():
                for match in pattern.finditer(text):
                    line = text.count("\n", 0, match.start()) + 1
                    errors.append(f"{relative}:{line}: {label}: {match.group(0)[:120]}")
        for match in CJK.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            errors.append(f"{relative}:{line}: CJK character in public text")
        for match in EMAIL.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            errors.append(f"{relative}:{line}: email address requires manual review")
        if path.suffix.lower() != ".csv":
            continue
        scanned_csv += 1
        with path.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.reader(stream)
            header = next(reader, [])
        fields = {normalise_field(column) for column in header}
        private_fields = sorted(fields & PATIENT_FIELDS)
        if private_fields:
            errors.append(f"{relative}: patient-identifying field(s): {', '.join(private_fields)}")
        if fields & PATIENT_TIME_FIELDS and fields & PATIENT_STATUS_FIELDS:
            errors.append(
                f"{relative}: possible patient-level time/event-status structure requires manual review"
            )
    if errors:
        print("FAIL: public release checks found the following issues:")
        print("\n".join(f"- {error}" for error in errors))
        raise SystemExit(1)
    print(
        f"PASS: checked {scanned_files} files ({total_bytes:,} bytes), "
        f"{scanned_text} text files and {scanned_csv} CSV schemas. "
        "No CJK, local paths, excluded directories, patient identifiers, "
        "patient-level time/status pairs, email addresses, or oversized files detected."
    )


if __name__ == "__main__":
    main()
