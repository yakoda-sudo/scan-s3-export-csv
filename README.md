# Scan S3 Bucket and Export CSV

Export all object versions from an S3-compatible bucket into CSV files, split every 10,000,000 rows. Useful for large inventories where a single file would be too large.

## What it does
- Lists object versions using the `list_object_versions` API.
- Writes CSV files with: `objectId`, `versionId`, `isLatest`, `size`, `lastModified`.
- Splits output into multiple files after a configurable row limit.

## Setup
Edit `export_every10min_object.py` and set:
- `S3_ENDPOINT`
- `ACCESS_KEY`
- `SECRET_KEY`
- `BUCKET_NAME`
- `ROWS_PER_FILE` (optional)
- `BASE_FILENAME` (optional)

## Run
```bash
python export_every10min_object.py
```

## Output
Files are created in the current working directory:
```
objects_with_versions_part1.csv
objects_with_versions_part2.csv
...
```

## Performance impact
- **API cost and time:** `list_object_versions` can be expensive for large buckets; expect many requests and long runtimes.
- **Disk I/O:** Writing millions of rows is heavy; ensure enough disk space and fast storage.
- **Network load:** The scan generates sustained read traffic to your S3 endpoint.
- **Resource usage:** CPU is low, but throughput depends on network and disk performance.

If you need throttling, filtering, or parallelism, those can be added.
