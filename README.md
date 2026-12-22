# tive-data-generation
This is a small POC for generationg Tive Device and Alert data

## Usage

Needs Python 3.9 or newer. There is nothing to install.

```
python generate_device_data.py --start 2026-12-21T09:00:00 --end 2026-12-21T09:10:00 --frequency 1 --min-temp 2 --max-temp 8
```

This writes 600 entries to `output/VD0001_20261221T090000Z_20261221T091000Z.jsonl`, one JSON entry per line. Running it again for the same period overwrites the file.

| Parameter | Required | Meaning |
|---|---|---|
| `--start` | yes | Start time, in UTC |
| `--end` | yes | End time, in UTC. Not included in the output |
| `--frequency` | no | Seconds between entries (default: 300) |
| `--min-temp` | yes | Temperature of the first entry, in Celsius |
| `--max-temp` | yes | Temperature of the last entry, in Celsius |
| `--seed` | no | Use the same number to get the same file again |
| `--output-dir` | no | Folder for the generated file (default: `output`) |

## How it works

- `device_template.json` holds the example device payload from the [Tive docs](https://developers.tive.com/docs/data-structures). Edit it to change any constant value.
- `generate_device_data.py` copies the template for each entry and replaces only `EntryTimeEpoch`, `EntryTimeUtc` and `Temperature`.
- The temperature rises from min to max with small random variations. `NOISE_RATIO` in the script sets how large they are.

## Upload to S3

Manual for now:

```
aws s3 cp output/<file name> s3://<bucket>/<prefix>/
```
