#!/usr/bin/env python3
"""
Filter dataset labels to keep only bowls (class 0) and plates (class 4).
Convert class 4 to class 1 for our two-class system.
"""

import os
import shutil
from pathlib import Path

def filter_labels(directory):
    """Filter labels in a directory, keeping only bowls and plates."""
    labels_dir = Path(directory) / "labels"
    images_dir = Path(directory) / "images"

    # Create backup of original labels
    backup_dir = Path(directory) / "labels_backup"
    if labels_dir.exists() and not backup_dir.exists():
        shutil.copytree(labels_dir, backup_dir)
        print(f"Created backup of original labels in {backup_dir}")

    filtered_count = 0
    total_files = 0

    # Process each label file
    for label_file in labels_dir.glob("*.txt"):
        total_files += 1
        output_lines = []

        with open(label_file, 'r') as f:
            lines = f.readlines()

        for line in lines:
            line = line.strip()
            if not line:
                continue

            parts = line.split()
            class_id = int(parts[0])

            # Keep only bowls (class 0) and plates (class 4)
            if class_id == 0:
                # Keep bowls as class 0
                output_lines.append(line)
            elif class_id == 4:
                # Convert plates from class 4 to class 1
                parts[0] = '1'
                output_lines.append(' '.join(parts))

        # Write filtered labels
        if output_lines:
            with open(label_file, 'w') as f:
                f.write('\n'.join(output_lines) + '\n')
            filtered_count += 1
        else:
            # Remove label file if no valid objects
            label_file.unlink()
            # Also remove corresponding image file
            image_file = images_dir / (label_file.stem + '.jpg')
            if image_file.exists():
                image_file.unlink()
            image_file = images_dir / (label_file.stem + '.jpeg')
            if image_file.exists():
                image_file.unlink()
            image_file = images_dir / (label_file.stem + '.png')
            if image_file.exists():
                image_file.unlink()

    print(f"Processed {directory}: {filtered_count}/{total_files} files kept after filtering")
    return filtered_count

def main():
    """Main function to filter all dataset splits."""
    base_dir = Path(".")

    print("Filtering dataset to keep only bowls and plates...")
    print("Original classes: 0=Bowl, 1=Burger, 2=Fries, 3=Glass, 4=Plate")
    print("Filtered classes: 0=bowl, 1=plate")
    print()

    # Process train, validation, and test sets
    for split in ["train", "valid", "test"]:
        split_dir = base_dir / split
        if split_dir.exists():
            filter_labels(split_dir)

    print()
    print("Filtering complete!")
    print("Note: Original labels are backed up in labels_backup directories")

if __name__ == "__main__":
    main()