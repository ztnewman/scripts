#!/usr/bin/env python3
"""
Rename video files in a directory with a prefix of the parent directory name.

Usage:
    python rename_videos_with_prefix.py [directory] [--dry-run]

If no directory is specified, uses the current directory.
"""

import os
import sys
import argparse
from pathlib import Path

# Common video file extensions
VIDEO_EXTENSIONS = {
    '.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm',
    '.m4v', '.mpg', '.mpeg', '.3gp', '.ogv', '.ts', '.m2ts'
}

def get_video_files(directory):
    """Get all video files in the specified directory (non-recursive)."""
    video_files = []
    for file in os.listdir(directory):
        file_path = os.path.join(directory, file)
        if os.path.isfile(file_path):
            _, ext = os.path.splitext(file)
            if ext.lower() in VIDEO_EXTENSIONS:
                video_files.append(file)
    return sorted(video_files)

def rename_videos(directory, dry_run=False):
    """Rename video files with parent directory name as prefix."""
    directory = os.path.abspath(directory)
    parent_name = os.path.basename(directory)

    print(f"Directory: {directory}")
    print(f"Prefix: {parent_name}_")
    print()

    video_files = get_video_files(directory)

    if not video_files:
        print("No video files found in the directory.")
        return

    renamed_count = 0
    skipped_count = 0

    for filename in video_files:
        # Skip if already has the prefix
        if filename.startswith(f"{parent_name}_"):
            print(f"SKIP: {filename} (already has prefix)")
            skipped_count += 1
            continue

        new_filename = f"{parent_name}_{filename}"
        old_path = os.path.join(directory, filename)
        new_path = os.path.join(directory, new_filename)

        # Check if target filename already exists
        if os.path.exists(new_path):
            print(f"SKIP: {filename} -> {new_filename} (target already exists)")
            skipped_count += 1
            continue

        if dry_run:
            print(f"WOULD RENAME: {filename} -> {new_filename}")
        else:
            try:
                os.rename(old_path, new_path)
                print(f"RENAMED: {filename} -> {new_filename}")
                renamed_count += 1
            except Exception as e:
                print(f"ERROR: Failed to rename {filename}: {e}")

    print()
    if dry_run:
        print(f"Dry run complete. Would rename {len(video_files) - skipped_count} file(s).")
    else:
        print(f"Renamed {renamed_count} file(s), skipped {skipped_count} file(s).")

def main():
    parser = argparse.ArgumentParser(
        description='Rename video files with parent directory name as prefix.'
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default='.',
        help='Directory containing video files (default: current directory)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview changes without actually renaming files'
    )

    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        print(f"Error: '{args.directory}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    rename_videos(args.directory, args.dry_run)

if __name__ == '__main__':
    main()
