#!/usr/bin/env python3
"""
Duplicate Image Finder
Identifies duplicate images using multiple detection methods and generates a review file.
"""

import os
import sys
import hashlib
import argparse
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Tuple, Set
import json
import time
import pickle

try:
    from PIL import Image
    import imagehash
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Warning: PIL/Pillow not installed. Install with: pip install Pillow imagehash")
    print("Running in hash-only mode (exact duplicates only)\n")


class DuplicateImageFinder:
    def __init__(self,
                 root_path: str,
                 method: str = 'auto',
                 similarity_threshold: int = 90,
                 min_file_size: int = 1024,
                 extensions: List[str] = None,
                 cache_file: str = None,
                 resume: bool = False):
        """
        Initialize the duplicate finder.

        Args:
            root_path: Directory to scan for images
            method: Detection method ('hash', 'perceptual', 'auto')
            similarity_threshold: Similarity percentage for perceptual matching (0-100)
            min_file_size: Minimum file size in bytes to consider
            extensions: List of image extensions to scan
            cache_file: File to save/load progress (for resume)
            resume: Whether to resume from previous run
        """
        self.root_path = Path(root_path)
        self.method = method if PIL_AVAILABLE else 'hash'
        self.similarity_threshold = similarity_threshold
        self.min_file_size = min_file_size
        self.extensions = extensions or ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp']
        self.cache_file = cache_file or '.duplicate_finder_cache.pkl'
        self.resume = resume

        # Storage for findings
        self.file_hashes: Dict[str, List[Path]] = defaultdict(list)
        self.perceptual_hashes: Dict[str, List[Tuple[Path, imagehash.ImageHash]]] = defaultdict(list)
        self.duplicate_groups: List[List[Path]] = []
        self.processed_files: Set[str] = set()
        self.stats = {
            'total_scanned': 0,
            'total_size': 0,
            'duplicates_found': 0,
            'space_wasted': 0,
            'errors': 0
        }
        self.start_time = time.time()

        # Load cache if resuming
        if self.resume and os.path.exists(self.cache_file):
            self._load_cache()

    def scan_directory(self) -> None:
        """Scan directory for image files."""
        print(f"Scanning directory: {self.root_path}")
        print(f"Detection method: {self.method}")
        print(f"Minimum file size: {self.min_file_size} bytes")
        print(f"Extensions: {', '.join(self.extensions)}\n")

        if not self.root_path.exists():
            raise ValueError(f"Path does not exist: {self.root_path}")

        # Use a set to avoid duplicates on case-insensitive filesystems (Windows)
        image_files_set = set()
        for ext in self.extensions:
            image_files_set.update(self.root_path.rglob(f"*{ext}"))
            image_files_set.update(self.root_path.rglob(f"*{ext.upper()}"))

        image_files = list(image_files_set)
        total_files = len(image_files)

        if self.resume:
            remaining = total_files - len(self.processed_files)
            print(f"Resuming: {len(self.processed_files)} already processed, {remaining} remaining\n")
        else:
            print(f"Found {total_files} image files. Processing...\n")

        for idx, img_path in enumerate(image_files, 1):
            # Skip if already processed (resume mode)
            img_path_str = str(img_path)
            if img_path_str in self.processed_files:
                continue

            # Progress update with time estimate
            if idx % 100 == 0 or idx == total_files:
                elapsed = time.time() - self.start_time
                rate = self.stats['total_scanned'] / elapsed if elapsed > 0 else 0
                remaining_files = total_files - idx
                eta_seconds = remaining_files / rate if rate > 0 else 0
                eta_str = self._format_time(eta_seconds)

                print(f"Progress: {idx}/{total_files} files | "
                      f"Speed: {rate:.1f} files/sec | "
                      f"ETA: {eta_str} | "
                      f"Found: {self.stats['total_scanned']} valid images")

            try:
                file_size = img_path.stat().st_size

                # Skip files smaller than minimum size
                if file_size < self.min_file_size:
                    self.processed_files.add(img_path_str)
                    continue

                self.stats['total_scanned'] += 1
                self.stats['total_size'] += file_size

                # Always compute file hash for exact duplicates
                file_hash = self._compute_file_hash(img_path)
                self.file_hashes[file_hash].append(img_path)

                # Compute perceptual hash if available and requested
                if PIL_AVAILABLE and self.method in ['perceptual', 'auto']:
                    try:
                        phash = self._compute_perceptual_hash(img_path)
                        # Store with file size as key for grouping similar sizes
                        size_group = file_size // 10240  # Group by ~10KB
                        self.perceptual_hashes[str(size_group)].append((img_path, phash))
                    except Exception as e:
                        self.stats['errors'] += 1

                self.processed_files.add(img_path_str)

                # Auto-save progress every 500 files
                if len(self.processed_files) % 500 == 0:
                    self._save_cache()

            except Exception as e:
                print(f"Error processing {img_path}: {e}")
                self.stats['errors'] += 1
                self.processed_files.add(img_path_str)

        # Final save
        self._save_cache()
        elapsed_total = time.time() - self.start_time
        print(f"\nFinished scanning {self.stats['total_scanned']} files in {self._format_time(elapsed_total)}")

    def _compute_file_hash(self, file_path: Path) -> str:
        """Compute MD5 hash of file."""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def _compute_perceptual_hash(self, file_path: Path) -> imagehash.ImageHash:
        """Compute perceptual hash using average hash."""
        with Image.open(file_path) as img:
            # Convert to RGB if necessary
            if img.mode not in ('RGB', 'L'):
                img = img.convert('RGB')
            return imagehash.average_hash(img)

    def find_duplicates(self) -> None:
        """Identify duplicate images based on selected method."""
        print("\nAnalyzing for duplicates...\n")

        # Find exact duplicates (file hash)
        for file_hash, files in self.file_hashes.items():
            if len(files) > 1:
                self.duplicate_groups.append(files)
                self.stats['duplicates_found'] += len(files) - 1

                # Calculate wasted space
                file_size = files[0].stat().st_size
                self.stats['space_wasted'] += file_size * (len(files) - 1)

        # Find perceptual duplicates if enabled
        if PIL_AVAILABLE and self.method in ['perceptual', 'auto']:
            self._find_perceptual_duplicates()

        print(f"Found {len(self.duplicate_groups)} groups of duplicates")
        print(f"Total duplicate files: {self.stats['duplicates_found']}")
        print(f"Wasted space: {self._format_size(self.stats['space_wasted'])}\n")

    def _find_perceptual_duplicates(self) -> None:
        """Find perceptually similar images."""
        # Calculate Hamming distance threshold based on similarity percentage
        # Average hash is 8x8 = 64 bits, so max distance is 64
        max_distance = int((100 - self.similarity_threshold) * 64 / 100)

        processed_files: Set[Path] = set()
        # Get files already marked as exact duplicates
        for group in self.duplicate_groups:
            processed_files.update(group)

        # Check within size groups for perceptual similarity
        for size_group, items in self.perceptual_hashes.items():
            if len(items) < 2:
                continue

            for i, (path1, hash1) in enumerate(items):
                if path1 in processed_files:
                    continue

                similar_group = [path1]

                for path2, hash2 in items[i+1:]:
                    if path2 in processed_files:
                        continue

                    distance = hash1 - hash2
                    if distance <= max_distance:
                        similar_group.append(path2)
                        processed_files.add(path2)

                if len(similar_group) > 1:
                    self.duplicate_groups.append(similar_group)
                    processed_files.add(path1)
                    self.stats['duplicates_found'] += len(similar_group) - 1

    def generate_report(self, output_file: str = None) -> None:
        """Generate a report file with duplicate paths."""
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"duplicates_report_{timestamp}.txt"

        output_path = Path(output_file)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("DUPLICATE IMAGES REPORT\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Scan directory: {self.root_path.absolute()}\n")
            f.write(f"Detection method: {self.method}\n")
            f.write(f"Similarity threshold: {self.similarity_threshold}%\n")
            f.write(f"\nTotal files scanned: {self.stats['total_scanned']}\n")
            f.write(f"Total size scanned: {self._format_size(self.stats['total_size'])}\n")
            f.write(f"Duplicate groups found: {len(self.duplicate_groups)}\n")
            f.write(f"Duplicate files: {self.stats['duplicates_found']}\n")
            f.write(f"Wasted space: {self._format_size(self.stats['space_wasted'])}\n")
            f.write(f"Errors encountered: {self.stats['errors']}\n")
            f.write("=" * 80 + "\n\n")

            for idx, group in enumerate(self.duplicate_groups, 1):
                f.write(f"\n{'─' * 80}\n")
                f.write(f"DUPLICATE GROUP #{idx} ({len(group)} files)\n")
                f.write(f"{'─' * 80}\n")

                # Sort by modification time (oldest first) - keep oldest, suggest deleting newer
                sorted_group = sorted(group, key=lambda p: p.stat().st_mtime)

                for file_idx, file_path in enumerate(sorted_group):
                    stat = file_path.stat()
                    size = self._format_size(stat.st_size)
                    mtime = datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')

                    if file_idx == 0:
                        f.write(f"\n[KEEP] Original (oldest):\n")
                    else:
                        f.write(f"\n[DELETE] Duplicate #{file_idx}:\n")

                    f.write(f"  Path: {file_path.absolute()}\n")
                    f.write(f"  Size: {size}\n")
                    f.write(f"  Modified: {mtime}\n")

            f.write("\n\n" + "=" * 80 + "\n")
            f.write("DELETION SCRIPT SECTION\n")
            f.write("=" * 80 + "\n")
            f.write("# Copy the paths below to delete duplicates (review carefully first!)\n")
            f.write("# On Windows: del \"path\"\n")
            f.write("# On Linux/Mac: rm \"path\"\n\n")

            for group in self.duplicate_groups:
                sorted_group = sorted(group, key=lambda p: p.stat().st_mtime)
                # Skip the first (oldest) file, list others for deletion
                for file_path in sorted_group[1:]:
                    f.write(f"{file_path.absolute()}\n")

        print(f"Report generated: {output_path.absolute()}")
        return str(output_path.absolute())

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """Format bytes to human readable size."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"

    @staticmethod
    def _format_time(seconds: float) -> str:
        """Format seconds to human readable time."""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            mins = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{mins}m {secs}s"
        else:
            hours = int(seconds // 3600)
            mins = int((seconds % 3600) // 60)
            return f"{hours}h {mins}m"

    def _save_cache(self) -> None:
        """Save current progress to cache file."""
        try:
            cache_data = {
                'file_hashes': dict(self.file_hashes),
                'perceptual_hashes': dict(self.perceptual_hashes),
                'processed_files': self.processed_files,
                'stats': self.stats,
                'config': {
                    'method': self.method,
                    'similarity_threshold': self.similarity_threshold,
                    'min_file_size': self.min_file_size
                }
            }
            with open(self.cache_file, 'wb') as f:
                pickle.dump(cache_data, f)
        except Exception as e:
            print(f"Warning: Could not save cache: {e}")

    def _load_cache(self) -> None:
        """Load progress from cache file."""
        try:
            with open(self.cache_file, 'rb') as f:
                cache_data = pickle.load(f)

            self.file_hashes = defaultdict(list, cache_data['file_hashes'])
            self.perceptual_hashes = defaultdict(list, cache_data['perceptual_hashes'])
            self.processed_files = cache_data['processed_files']
            self.stats = cache_data['stats']

            print(f"Loaded cache: {len(self.processed_files)} files already processed")
        except Exception as e:
            print(f"Warning: Could not load cache: {e}")
            print("Starting fresh scan...\n")

    def cleanup_cache(self) -> None:
        """Remove cache file after successful completion."""
        try:
            if os.path.exists(self.cache_file):
                os.remove(self.cache_file)
        except Exception as e:
            print(f"Warning: Could not remove cache file: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='Find duplicate images in a directory',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Detection Methods:
  hash        - Exact file hash matching (fastest, finds identical files)
  perceptual  - Perceptual hash matching (finds visually similar images)
  auto        - Both methods (recommended)

Examples:
  python find_duplicates.py /path/to/images
  python find_duplicates.py /path/to/images --method perceptual --similarity 95
  python find_duplicates.py . --output my_report.txt --min-size 10240
        """
    )

    parser.add_argument('path',
                        help='Directory path to scan for duplicate images')
    parser.add_argument('--method',
                        choices=['hash', 'perceptual', 'auto'],
                        default='auto',
                        help='Duplicate detection method (default: auto)')
    parser.add_argument('--similarity',
                        type=int,
                        default=90,
                        help='Similarity threshold percentage for perceptual matching (0-100, default: 90)')
    parser.add_argument('--min-size',
                        type=int,
                        default=1024,
                        help='Minimum file size in bytes to consider (default: 1024)')
    parser.add_argument('--output',
                        help='Output report file path (default: duplicates_report_TIMESTAMP.txt)')
    parser.add_argument('--extensions',
                        help='Comma-separated list of extensions (default: jpg,jpeg,png,gif,bmp,tiff,webp)')
    parser.add_argument('--resume',
                        action='store_true',
                        help='Resume from previous interrupted scan')
    parser.add_argument('--cache-file',
                        help='Cache file path for resume functionality (default: .duplicate_finder_cache.pkl)')

    args = parser.parse_args()

    # Parse extensions if provided
    extensions = None
    if args.extensions:
        extensions = ['.' + ext.strip().lower().lstrip('.') for ext in args.extensions.split(',')]

    try:
        finder = DuplicateImageFinder(
            root_path=args.path,
            method=args.method,
            similarity_threshold=args.similarity,
            min_file_size=args.min_size,
            extensions=extensions,
            cache_file=args.cache_file,
            resume=args.resume
        )

        finder.scan_directory()
        finder.find_duplicates()
        finder.generate_report(args.output)
        finder.cleanup_cache()

        print("\nDone! Review the report before deleting any files.")

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        print("Progress has been saved. Run with --resume to continue.")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
