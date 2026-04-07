import argparse
import asyncio
import logging
from pathlib import Path
import shutil


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


async def copy_file(file_path: Path, output_folder: Path) -> None:
    try:
        if not file_path.is_file():
            return

        if file_path.suffix:
            extension = file_path.suffix.lower().lstrip(".")
        else:
            extension = "no_extension"

        destination_dir = output_folder / extension
        destination_dir.mkdir(parents=True, exist_ok=True)

        destination_file = destination_dir / file_path.name

        counter = 1
        while destination_file.exists():
            destination_file = destination_dir / f"{file_path.stem}_{counter}{file_path.suffix}"
            counter += 1

        await asyncio.to_thread(shutil.copy2, file_path, destination_file)

        logging.info(f"Copied: {file_path} -> {destination_file}")

    except Exception as error:
        logging.error(f"Error copying {file_path}: {error}")


async def read_folder(source_folder: Path, output_folder: Path) -> None:
    tasks = []

    try:
        for item in source_folder.iterdir():
            if item.is_dir():
                tasks.append(read_folder(item, output_folder))
            elif item.is_file():
                tasks.append(copy_file(item, output_folder))

        if tasks:
            await asyncio.gather(*tasks)

    except Exception as error:
        logging.error(f"Error reading folder {source_folder}: {error}")


def validate_arguments(source: Path, output: Path):
    if not source.exists():
        raise FileNotFoundError(f"Source folder does not exist: {source}")

    if not source.is_dir():
        raise NotADirectoryError(f"Source is not a directory: {source}")

    if output.exists() and not output.is_dir():
        raise NotADirectoryError(f"Output is not a directory: {output}")


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Async file sorter by extension"
    )
    parser.add_argument("source", type=Path, help="Path to source folder")
    parser.add_argument("output", type=Path, help="Path to output folder")
    return parser.parse_args()


async def main():
    args = parse_arguments()
    source_folder = args.source.resolve()
    output_folder = args.output.resolve()

    try:
        validate_arguments(source_folder, output_folder)

        output_folder.mkdir(parents=True, exist_ok=True)

        await read_folder(source_folder, output_folder)

        logging.info("Sorting completed successfully!")

    except Exception as error:
        logging.error(f"Application error: {error}")


if __name__ == "__main__":
    asyncio.run(main())
    