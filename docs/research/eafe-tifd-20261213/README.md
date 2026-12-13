# EAFE / TIFD reproducibility record

See [the public research note](../eafe-tifd-20261213.md).

Run with Python 3.10+ and NumPy:

```sh
python eafe.py
```

The script regenerates the three CSV files in this directory. Run in a copy if preserving the originals. The committed CSVs are aggregate summaries, not per-replicate trajectories. There are 120 main checkpoint rows, 24 paired-comparison rows, and 30 migration-sensitivity rows, excluding headers. The source and all three CSV files were read back from the public branch and their Git blob hashes matched the original local files exactly. The following original SHA-256 checksums can also be used for byte-level verification; preserve CRLF line endings in the CSV files.

```text
e069127bd5a5a51143c21ee72a35129895a7154fd58deed060a7dd92a3cd6071  eafe.py
caeeb1edb8c4a7efae9adb96127ce98cb20b903e4cdbc0d6e8843f71a9231023  migration_sensitivity.csv
f95177fefb63b2bed474cf4dd0f3fabafb322be428c00b0db3ec0854cf4f06ed  paired_differences.csv
a3dcee6354cd4b0a71831ce0730aaed404b1feacbb666641e85234defee78439  results.csv
```

The novelty baseline hits 57/2000 = 2.85%; the research note rounds this to 2.9%. The reported seven assertion groups and repeat-run checks refer to the original local experiment, not repository-wide CI. No external PyIgnite service, formal IRB approval, or empirical biological validation is claimed. TIFD remains a candidate theory.
