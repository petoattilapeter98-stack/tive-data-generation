# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A small generator of dummy Tive tracker data for the IATA PoC. The team asked for sample device data as a file, which is uploaded to S3 by hand. This is a first version for them to review, so expect changes once they give feedback.

Tive is a shipment tracker vendor. In production its cloud pushes device readings to a webhook. Here we produce the same JSON messages and save them to a file.

Source of the payload format: https://developers.tive.com/docs/data-structures (Device data structure).

## Files

- `generate_device_data.py`: the script.
- `device_template.json`: the full Tive example device payload, kept as published. Constant values are changed here, not in the code.
- `output/`: generated files. Ignored by git.

## Things that aren't obvious from one file

- `build_entry` makes a shallow copy (`{**template, ...}`), so nested objects such as `Location` and `Shipment` are shared by every entry. That is fine while only top-level keys are replaced. To vary a nested field, replace the whole sub-object or use `copy.deepcopy`; changing it in place changes it in every entry.
- The output file name uses `DeviceName` from `device_template.json`, so editing that field renames the file. More devices will need a different naming scheme.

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
- Keep the CLI and README in sync when parameters change. Current checks in `parse_args`: `--frequency` is at least 1; `--min-temp` is not higher than `--max-temp`; the period is longer than `--frequency`, because the first entry is pinned to min and the last to max, so at least two entries are needed.
- Don't change the template's field names, order or structure unless asked.
- There are no tests or linter. Check changes by running the script, for example:

  ```
  python generate_device_data.py --start 2026-12-21T09:00:00 --end 2026-12-21T09:10:00 --frequency 1 --min-temp 2 --max-temp 8 --seed 42
  ```

  Then confirm the file has the expected number of lines (600 here), and that the first and last entries' `Temperature.Celsius` equal `--min-temp` and `--max-temp`.

- Don't commit or push unless asked.
