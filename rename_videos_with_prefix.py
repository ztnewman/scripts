#!/usr/bin/env python3
"""
Rename video files in a directory with a prefix of the parent directory name.

Usage:
    python rename_videos_with_prefix.py [directory] [--dry-run] [--recursive]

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

def rename_videos_in_directory(directory, prefix, dry_run=False):
    """Rename video files in a single directory with the given prefix."""
    video_files = get_video_files(directory)

    renamed_count = 0
    skipped_count = 0

    for filename in video_files:
        # Skip if already has the prefix
        if filename.startswith(f"{prefix}_"):
            print(f"SKIP: {os.path.join(directory, filename)} (already has prefix)")
            skipped_count += 1
            continue

        new_filename = f"{prefix}_{filename}"
        old_path = os.path.join(directory, filename)
        new_path = os.path.join(directory, new_filename)

        # Check if target filename already exists
        if os.path.exists(new_path):
            print(f"SKIP: {filename} -> {new_filename} (target already exists)")
            skipped_count += 1
            continue

        if dry_run:
            print(f"WOULD RENAME: {old_path} -> {new_filename}")
        else:
            try:
                os.rename(old_path, new_path)
                print(f"RENAMED: {old_path} -> {new_filename}")
                renamed_count += 1
            except Exception as e:
                print(f"ERROR: Failed to rename {filename}: {e}")

    return renamed_count, skipped_count

def rename_videos(directory, dry_run=False, recursive=False):
    """Rename video files with parent directory name as prefix."""
    directory = os.path.abspath(directory)
    root_parent_name = os.path.basename(directory)

    print(f"Root Directory: {directory}")
    print(f"Prefix: {root_parent_name}_")
    print(f"Recursive: {recursive}")
    print()

    total_renamed = 0
    total_skipped = 0

    if recursive:
        # Walk through all subdirectories
        found_videos = False
        for current_dir, subdirs, files in os.walk(directory):
            # Check if there are any video files in this directory
            video_files = get_video_files(current_dir)
            if video_files:
                found_videos = True
                if current_dir != directory:
                    print(f"\nProcessing subdirectory: {current_dir}")
                renamed, skipped = rename_videos_in_directory(current_dir, root_parent_name, dry_run)
                total_renamed += renamed
                total_skipped += skipped

        if not found_videos:
            print("No video files found in the directory or subdirectories.")
            return
    else:
        # Only process the specified directory
        video_files = get_video_files(directory)
        if not video_files:
            print("No video files found in the directory.")
            return

        total_renamed, total_skipped = rename_videos_in_directory(directory, root_parent_name, dry_run)

    print()
    if dry_run:
        print(f"Dry run complete. Would rename {total_renamed} file(s), skip {total_skipped} file(s).")
    else:
        print(f"Renamed {total_renamed} file(s), skipped {total_skipped} file(s).")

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
    parser.add_argument(
        '--recursive', '-r',
        action='store_true',
        help='Recursively process subdirectories (all files use root parent as prefix)'
    )

    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        print(f"Error: '{args.directory}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    rename_videos(args.directory, args.dry_run, args.recursive)

if __name__ == '__main__':
    main()
