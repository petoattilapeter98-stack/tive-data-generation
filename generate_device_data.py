"""Generate dummy Tive device data as a JSONL file (one JSON entry per line)."""

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

TEMPLATE_FILE = Path(__file__).parent / "device_template.json"

# Size of the random variation, as a share of the min-max range (0.03 = +/- 3%).
NOISE_RATIO = 0.03


def parse_time(text):
    """Read an ISO date-time. Without a time zone it is treated as UTC."""
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=parse_time, required=True,
                        help="start time in UTC, e.g. 2026-12-21T09:00:00")
    parser.add_argument("--end", type=parse_time, required=True,
                        help="end time in UTC, not included in the output")
    parser.add_argument("--frequency", type=int, default=300,
                        help="seconds between entries (default: %(default)s)")
    parser.add_argument("--min-temp", type=float, required=True,
                        help="temperature of the first entry, in Celsius")
    parser.add_argument("--max-temp", type=float, required=True,
                        help="temperature of the last entry, in Celsius")
    parser.add_argument("--seed", type=int,
                        help="use the same number to get the same file again")
    parser.add_argument("--output-dir", type=Path, default=Path("output"),
                        help="folder for the generated file (default: %(default)s)")
    args = parser.parse_args()

    if args.frequency < 1:
        parser.error("--frequency must be at least 1 second")
    if not -273.15 <= args.min_temp <= args.max_temp < float("inf"):
        parser.error("--min-temp must not be higher than --max-temp, "
                     "and both must be real temperatures")
    # The first entry is min and the last is max, so at least two are needed.
    if args.end - args.start <= timedelta(seconds=args.frequency):
        parser.error("the time period must be longer than --frequency")
    return args


def generate_times(start, end, frequency):
    """List the entry times from start up to, but not including, end."""
    times = []
    current = start
    while current < end:
        times.append(current)
        current += timedelta(seconds=frequency)
    return times


def generate_temperatures(count, min_temp, max_temp, rng):
    """Rise from min to max with small random variations in between."""
    temp_range = max_temp - min_temp
    noise = temp_range * NOISE_RATIO

    temperatures = [min_temp]
    for i in range(1, count - 1):
        value = min_temp + temp_range * i / (count - 1) + rng.uniform(-noise, noise)
        value = max(min_temp, min(max_temp, value))  # stay between min and max
        temperatures.append(round(value, 2))
    temperatures.append(max_temp)
    return temperatures


def build_entry(template, time, celsius):
    """Copy the template and replace only the time and temperature fields."""
    return {
        **template,
        "EntryTimeEpoch": round(time.timestamp() * 1000),
        # Tive sends 7 decimals and no time zone suffix.
        "EntryTimeUtc": time.strftime("%Y-%m-%dT%H:%M:%S.%f") + "0",
        "Temperature": {
            "Celsius": celsius,
            "Fahrenheit": round(celsius * 9 / 5 + 32, 2),
        },
    }


def main():
    args = parse_args()
    template = json.loads(TEMPLATE_FILE.read_text(encoding="utf-8"))

    times = generate_times(args.start, args.end, args.frequency)
    temperatures = generate_temperatures(
        len(times), args.min_temp, args.max_temp, random.Random(args.seed))

    # Example: VD0001_20261221T090000Z_20261221T091000Z.jsonl
    file_name = (f"{template['DeviceName']}_{args.start:%Y%m%dT%H%M%SZ}"
                 f"_{args.end:%Y%m%dT%H%M%SZ}.jsonl")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output_file = args.output_dir / file_name

    with output_file.open("w", encoding="utf-8", newline="\n") as file:
        for time, celsius in zip(times, temperatures):
            file.write(json.dumps(build_entry(template, time, celsius)) + "\n")

    print(f"Wrote {len(times)} entries to {output_file}")


if __name__ == "__main__":
    main()
