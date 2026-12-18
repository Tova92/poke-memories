import csv
import json
import re
import urllib.error
import urllib.request

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
REPORT_DIR = PROJECT_DIR / "reports"
OUTPUT_FILE = REPORT_DIR / "url_report.csv"

TIMEOUT = 10
MAX_WORKERS = 16

URL_PATTERN = re.compile(r"https?://[^\s\"'<>]+", re.IGNORECASE)


def find_urls(value, json_path="$"):
    results = []

    if isinstance(value, dict):
        for key, item in value.items():
            results.extend(
                find_urls(item, f"{json_path}.{key}")
            )

    elif isinstance(value, list):
        for index, item in enumerate(value):
            results.extend(
                find_urls(item, f"{json_path}[{index}]")
            )

    elif isinstance(value, str):
        urls = URL_PATTERN.findall(value)

        for url in urls:
            url = url.rstrip(".,;:!?)]}")

            if url:
                results.append((url, json_path))

    return results


def load_json_files():
    files = sorted(DATA_DIR.rglob("*.json"))
    occurrences = []

    for file_path in files:
        relative_path = file_path.relative_to(PROJECT_DIR)

        try:
            with file_path.open("r", encoding="utf-8-sig") as file:
                data = json.load(file)

            for url, json_path in find_urls(data):
                occurrences.append({
                    "file": str(relative_path),
                    "path": json_path,
                    "url": url
                })

        except Exception as error:
            print(f"[JSON ERROR] {relative_path}: {error}")

    return occurrences, len(files)


def check_url(url):
    headers = {
        "User-Agent": "PokeMemories-URL-Checker/1.0"
    }

    methods = ["HEAD", "GET"]

    for method in methods:
        request_headers = headers.copy()

        if method == "GET":
            request_headers["Range"] = "bytes=0-0"

        request = urllib.request.Request(
            url,
            headers=request_headers,
            method=method
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=TIMEOUT
            ) as response:

                status = response.status
                final_url = response.geturl()

                if method == "GET":
                    response.read(1)

                result = (
                    "REDIRECT"
                    if final_url != url
                    else "OK"
                )

                return {
                    "status": status,
                    "result": result,
                    "final_url": final_url,
                    "detail": ""
                }

        except urllib.error.HTTPError as error:
            if method == "HEAD" and error.code in (403, 405, 501):
                continue

            return {
                "status": error.code,
                "result": (
                    "NOT FOUND"
                    if error.code in (404, 410)
                    else "FORBIDDEN"
                    if error.code in (401, 403)
                    else "HTTP ERROR"
                ),
                "final_url": error.geturl(),
                "detail": str(error.reason)
            }

        except TimeoutError:
            return {
                "status": "",
                "result": "TIMEOUT",
                "final_url": "",
                "detail": "Tempo di attesa superato"
            }

        except Exception as error:
            if method == "HEAD":
                continue

            return {
                "status": "",
                "result": "ERROR",
                "final_url": "",
                "detail": str(error)
            }

    return {
        "status": "",
        "result": "ERROR",
        "final_url": "",
        "detail": "Impossibile verificare l'indirizzo"
    }


def main():
    if not DATA_DIR.is_dir():
        print(f"Cartella data non trovata: {DATA_DIR}")
        return

    print("Ricerca dei file JSON...")

    occurrences, json_file_count = load_json_files()

    unique_urls = sorted({
        item["url"]
        for item in occurrences
    })

    print(f"File JSON analizzati: {json_file_count}")
    print(f"Occorrenze URL: {len(occurrences)}")
    print(f"URL distinti: {len(unique_urls)}")
    print()

    if not unique_urls:
        print("Nessun URL trovato.")
        return

    results = {}

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for index, result in enumerate(
            executor.map(check_url, unique_urls),
            start=1
        ):
            url = unique_urls[index - 1]
            results[url] = result

            print(
                f"[{index}/{len(unique_urls)}] "
                f"{result['result']}: {url}"
            )

    columns = [
        "result",
        "status",
        "url",
        "final_url",
        "json_file",
        "json_path",
        "detail"
    ]

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()

        for occurrence in occurrences:
            result = results[occurrence["url"]]

            if result["result"] == "OK":
                continue

            writer.writerow({
                "result": result["result"],
                "status": result["status"],
                "url": occurrence["url"],
                "final_url": result["final_url"],
                "json_file": occurrence["file"],
                "json_path": occurrence["path"],
                "detail": result["detail"]
            })

    summary = Counter(
        result["result"]
        for result in results.values()
    )

    print()
    print("========== RIEPILOGO ==========")

    for name in (
        "OK",
        "REDIRECT",
        "NOT FOUND",
        "FORBIDDEN",
        "TIMEOUT",
        "HTTP ERROR",
        "ERROR"
    ):
        print(f"{name}: {summary[name]}")

    problem_urls = sum(
        1 for result in results.values()
        if result["result"] != "OK"
    )

    print()
    print(f"URL da controllare: {problem_urls}")
    print(f"Rapporto salvato in: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
