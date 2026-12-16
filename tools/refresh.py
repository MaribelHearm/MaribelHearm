import argparse
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

import banner
import pixels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--day", type=date.fromisoformat, default=datetime.now(ZoneInfo("Asia/Shanghai")).date()
    )
    parser.add_argument("--output", type=Path, default=banner.ROOT / "profile")
    args = parser.parse_args()
    days = pixels.contributions()
    args.output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output) as folder:
        stage = Path(folder)
        banner.generate(args.day, stage)
        pixels.generate(stage, days)
        for file in stage.iterdir():
            file.replace(args.output / file.name)


if __name__ == "__main__":
    main()
