# image_validator.py

**Path:** `apps\backend\scripts\image_validator.py`

## Imports
- `asyncio`
- `httpx`
- `json`
- `sqlite3`
- `pathlib`
- `urllib.parse`

## Classes

## Functions

## Source Code
```python
import asyncio
import httpx
import json
import sqlite3
from pathlib import Path
from urllib.parse import urlparse


async def check_image(client: httpx.AsyncClient, url: str) -> dict:
    if not url:
        return {"status": "missing", "url": url}

    try:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return {"status": "invalid_url", "url": url}

        response = await client.head(url, timeout=10.0, follow_redirects=True)
        if response.status_code == 200:
            content_type = response.headers.get("content-type", "")
            if not content_type.startswith("image/"):
                return {"status": "not_an_image", "url": url, "content_type": content_type}
            return {"status": "ok", "url": url}
        elif response.status_code == 404:
            return {"status": "broken", "url": url}
        else:
            return {"status": f"error_{response.status_code}", "url": url}
    except Exception as e:
        return {"status": "error", "url": url, "message": str(e)}


async def main():
    print("Starting Image Validation...")
    db_path = Path(__file__).parent.parent / "draf_local.db"

    if not db_path.exists():
        print(f"Database not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Check images
    cursor.execute(
        "SELECT id, product_id, image_url FROM product_images WHERE image_url IS NOT NULL"
    )
    images = cursor.fetchall()

    print(f"Found {len(images)} images to validate.")

    urls_to_check = set()
    product_images_counts = {}

    for _, _, image_url in images:
        if image_url:
            urls_to_check.add(image_url)
            product_images_counts[image_url] = product_images_counts.get(image_url, 0) + 1

    # Check duplicates
    duplicates = [url for url, count in product_images_counts.items() if count > 1]

    results = {
        "total_urls_checked": len(urls_to_check),
        "duplicates_found": len(duplicates),
        "broken": [],
        "invalid": [],
        "errors": [],
    }

    async with httpx.AsyncClient(verify=False) as client:
        tasks = [check_image(client, url) for url in urls_to_check]
        checked = await asyncio.gather(*tasks, return_exceptions=True)

        for res in checked:
            if isinstance(res, Exception):
                continue
            if res["status"] == "broken":
                results["broken"].append(res["url"])
            elif res["status"] not in ["ok", "missing"]:
                results["errors"].append(res)

    report_path = Path("image_validation_report.json")
    report_path.write_text(json.dumps(results, indent=2))

    print("\nValidation Complete!")
    print(f"Total checked: {results['total_urls_checked']}")
    print(f"Duplicates: {results['duplicates_found']}")
    print(f"Broken URLs: {len(results['broken'])}")
    print(f"Errors/Invalid: {len(results['errors'])}")
    print(f"Full report saved to {report_path.absolute()}")


if __name__ == "__main__":
    asyncio.run(main())

```
