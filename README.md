# Smart File Manager (smartfm)

A powerful command-line utility for file organization, duplicate detection, and backup management.

## Problem Statement

Managing files on a personal computer is often tedious and time-consuming:

1. **Cluttered Downloads** - Files of various types accumulate, making it hard to find what you need
2. **Duplicate Files** - Over time, duplicate files waste valuable storage space
3. **No Backup System** - Important files need regular backups with version history

**Smart File Manager** solves all three problems with a single, easy-to-use CLI tool.

## Features

- **Organize** - Sort files into categorized folders (Images, Documents, Videos, Music, Code, Archives)
- **Duplicates** - Find and remove duplicate files using MD5 hashing
- **Backup** - Create versioned backups with optional ZIP compression
- **Restore** - Restore files from any previous backup version

## Installation

### Prerequisites
- Python 3.6 or higher
- No external dependencies (uses only standard library)

### Setup
```bash
git clone https://github.com/yourusername/smartfm.git
cd smartfm
python smartfm.py --help
```

### Add to PATH (Optional)
```powershell
# Windows PowerShell
$env:Path += ";$PWD"
```

## Usage

```bash
# Organize files by type
python smartfm.py organize ~/Downloads
python smartfm.py organize ~/Downloads --dry-run    # Preview only

# Find duplicate files
python smartfm.py duplicates ~/Documents
python smartfm.py duplicates ~/Documents --delete   # Remove duplicates

# Create backup
python smartfm.py backup ~/Documents ~/Backups
python smartfm.py backup ~/Documents ~/Backups --compress

# Restore from backup
python smartfm.py restore ~/Backups --list
python smartfm.py restore ~/Backups --restore-to ~/Restored
```

## Project Structure

```
smartfm/
├── smartfm.py       # Main CLI entry point
├── config.py        # File type mappings & settings
├── utils.py         # Shared utility functions
├── organizer.py     # File organization feature
├── duplicates.py    # Duplicate finder feature
├── backup.py        # Backup/restore feature
└── README.md        # Documentation
```

## Design Decisions

1. **Python** - Clean syntax, rich standard library, cross-platform
2. **Modular Architecture** - Each feature isolated in its own module
3. **MD5 Hashing** - Two-phase duplicate detection (size then hash) for efficiency
4. **Versioned Backups** - Timestamped with manifest tracking
5. **Safe Operations** - Dry-run mode, confirmation prompts, error handling

## Command Reference

| Command | Description |
|---------|-------------|
| `organize <dir>` | Sort files by type into subfolders |
| `duplicates <dir>` | Find duplicate files |
| `backup <src> <dst>` | Create versioned backup |
| `restore <backup_dir>` | Restore from backup |

### Options

- `--dry-run, -n` - Preview without making changes
- `--delete, -d` - Delete duplicates (keeps first copy)
- `--compress, -c` - Create ZIP backup
- `--recursive, -r` - Include subdirectories
- `--min-size, -s` - Minimum file size for duplicate scan

## License

MIT License - See LICENSE file for details.

## Author

Tanisha Mittal
