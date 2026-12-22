# CLAUDE.md

Notes for Claude Code working in this repo.

## What this is

A small generator of dummy Tive tracker data for the IATA PoC. The team asked for sample device data as a file, which is uploaded to S3 by hand. This is a first version for them to review, so expect changes once they give feedback.

Tive is a shipment tracker vendor. In production its cloud pushes device readings to a webhook. Here we produce the same JSON messages and save them to a file.

Source of the payload format: https://developers.tive.com/docs/data-structures (Device data structure).

## Files

- `generate_device_data.py`: the script.
- `device_template.json`: the full Tive example device payload, kept as published. Constant values are changed here, not in the code.
- `output/`: generated files. Ignored by git.

## Decisions so far

- One device, fixed location, device data only (no alerts yet).
- Output is JSONL: one JSON entry per line, one file per run, named `<DeviceName>_<start>_<end>.jsonl`.
- All times are UTC. The end time is not included, so 09:00–09:10 every 1 second gives 600 entries.
- Only `EntryTimeEpoch`, `EntryTimeUtc` and `Temperature` change per entry. Every other field, `ProbeTemperature` included, stays as in the template.
- `EntryTimeUtc` follows Tive's format: 7 decimals and no `Z`.
- Temperature starts exactly at `--min-temp`, ends exactly at `--max-temp`, and rises in between with small random variation (`NOISE_RATIO`, 3% of the range), never leaving the min–max range.
- Fahrenheit is calculated from Celsius.
- `--seed` makes a run reproducible. Default `--frequency` is 300 seconds.
- S3 upload is manual for now. Automation may come later.

## Ideas for later (not agreed yet)

- Alert data, more devices, a moving location, other changing fields.
- Automated S3 upload.

## How to work here

- The owner is a DevOps engineer, not a Python specialist. Keep the code simple and readable: small named functions, short comments only where something isn't obvious.
- Standard library only, Python 3.9 or newer. Ask before adding a dependency.
- Keep the CLI and README in sync when parameters change.
- Don't change the template's field names, order or structure unless asked.
- Check changes by running the script, for example:

  ```
  python generate_device_data.py --start 2026-12-21T09:00:00 --end 2026-12-21T09:10:00 --frequency 1 --min-temp 2 --max-temp 8 --seed 42
  ```

- Don't commit or push unless asked.
