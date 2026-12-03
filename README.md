# artifact-cleaner

Find old build artifacts safely. The default mode only reports what would be removed.

```text
python artifact_cleaner.py ./build --older-than 30
python artifact_cleaner.py ./build --older-than 30 --pattern "*.zip"
python artifact_cleaner.py ./build --older-than 30 --json
python artifact_cleaner.py ./build --older-than 30 --delete --confirm
python -m unittest -v
```

Use `--pattern` to limit the scan to a file type. Deletion requires both
`--delete` and `--confirm`.
