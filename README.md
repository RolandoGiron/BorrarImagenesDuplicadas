# Duplicate Image Finder

A Python tool to find and manage duplicate images in your directories using multiple detection methods.

## Features

- **Multiple Detection Methods**:
  - **Exact Hash Matching**: Identifies identical files using MD5 hash
  - **Perceptual Hash Matching**: Finds visually similar images (even with slight modifications, compression, resizing)
  - **Auto Mode**: Uses both methods for comprehensive detection

- **Configurable Parameters**:
  - Similarity threshold (0-100%)
  - Minimum file size filter
  - Custom file extensions
  - Multiple detection strategies

- **Detailed Reports**:
  - Groups duplicates together
  - Shows file sizes and modification dates
  - Suggests which files to keep (oldest) vs delete
  - Generates deletion-ready file list
  - Calculates wasted space

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python find_duplicates.py /path/to/your/images
```

### Advanced Usage

```bash
# Use perceptual matching with 95% similarity threshold
python find_duplicates.py /path/to/images --method perceptual --similarity 95

# Only scan files larger than 10KB
python find_duplicates.py /path/to/images --min-size 10240

# Specify custom output file
python find_duplicates.py /path/to/images --output my_duplicates.txt

# Only scan specific image types
python find_duplicates.py /path/to/images --extensions jpg,png,gif

# Scan current directory
python find_duplicates.py .

# Resume interrupted scan
python find_duplicates.py /path/to/images --resume

# Fast mode for large collections (hash only)
python find_duplicates.py /path/to/images --method hash
```

## Parameters Explained

### Detection Methods (`--method`)

- **`hash`** (Fast): Finds exact duplicates only
  - Uses MD5 file hash
  - 100% accurate for identical files
  - Fastest option
  - Won't detect resized or compressed versions

- **`perceptual`** (Smart): Finds visually similar images
  - Uses perceptual hashing (average hash)
  - Detects images that look the same but have different file sizes
  - Finds resized, compressed, or slightly modified versions
  - Slightly slower than hash method

- **`auto`** (Recommended): Combines both methods
  - Best of both worlds
  - Finds both exact and similar duplicates

### Similarity Threshold (`--similarity`)

- Range: 0-100 (default: 90)
- Higher values = more strict (only very similar images)
- Lower values = more lenient (may include false positives)
- Recommended: 85-95 for most use cases

### Minimum File Size (`--min-size`)

- Size in bytes (default: 1024 = 1KB)
- Filters out very small images (thumbnails, icons)
- Example: `--min-size 10240` for files > 10KB

### File Extensions (`--extensions`)

- Default: jpg, jpeg, png, gif, bmp, tiff, webp
- Custom: `--extensions jpg,png` to only scan JPG and PNG files

## Output Report

The tool generates a detailed text report containing:

1. **Summary Statistics**:
   - Total files scanned
   - Number of duplicate groups found
   - Wasted storage space
   - Processing errors

2. **Duplicate Groups**:
   - Each group shows all duplicate files
   - Marks which file to KEEP (oldest by modification date)
   - Marks which files to DELETE (newer duplicates)
   - Shows file size and modification date

3. **Deletion List**:
   - Ready-to-use list of file paths to delete
   - Review carefully before deleting!

## Example Workflow

1. **Scan for duplicates**:
```bash
python find_duplicates.py /path/to/photos --similarity 92
```

2. **Review the generated report**:
```
duplicates_report_20250123_143022.txt
```

3. **Open the report and review the duplicate groups**

4. **Manually verify the files marked for deletion**

5. **Delete duplicates** (carefully!):
   - Copy paths from the deletion section
   - Delete manually or create a script

## Large Collection Support (NEW!)

The tool now supports processing large collections (20K+ images) with:

- **Auto-save progress**: Saves every 500 files automatically
- **Resume capability**: Continue interrupted scans with `--resume`
- **Time estimation**: Shows ETA and processing speed in real-time
- **Memory efficient**: Handles 25K+ images with ~500MB RAM

For collections with 20,000+ images, see `GUIA_24K_IMAGENES.md` for detailed instructions.

## Safety Notes

- The tool **NEVER deletes files automatically**
- It only generates a report for your review
- Always review the report before deleting anything
- Consider backing up your files first
- The tool suggests keeping the oldest file (by modification date)
- You can manually choose which duplicates to delete
- Progress is automatically saved - you can resume if interrupted

## Troubleshooting

### "PIL/Pillow not installed" warning

Install the required packages:
```bash
pip install Pillow imagehash
```

### False positives in perceptual mode

- Increase the similarity threshold: `--similarity 95`
- Use `--method hash` for exact matches only

### Too slow on large directories

- Use `--method hash` instead of `auto`
- Increase `--min-size` to skip small files
- Process subdirectories separately

## License

Free to use and modify.
