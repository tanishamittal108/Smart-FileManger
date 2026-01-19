#!/usr/bin/env python3
"""
Smart File Manager (smartfm)
============================
A command-line utility for file organization, duplicate detection, and backup management.

Author: Khush
Version: 1.0.0

Features:
    - organize: Sort files into categorized folders by type
    - duplicates: Find and optionally delete duplicate files
    - backup: Create versioned backups with optional compression
    - restore: Restore files from a previous backup
"""

import argparse
import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Colors
from organizer import organize_files
from duplicates import scan_and_report
from backup import create_backup, list_backups, restore_backup


def parse_size(size_str: str) -> int:
    """Parse size string like '1MB', '500KB' to bytes."""
    size_str = size_str.strip().upper()
    
    multipliers = {
        'B': 1,
        'KB': 1024,
        'MB': 1024 * 1024,
        'GB': 1024 * 1024 * 1024,
    }
    
    for suffix, multiplier in multipliers.items():
        if size_str.endswith(suffix):
            try:
                return int(float(size_str[:-len(suffix)]) * multiplier)
            except ValueError:
                pass
    
    try:
        return int(size_str)
    except ValueError:
        return 1


def cmd_organize(args: argparse.Namespace) -> int:
    """Handle the organize command."""
    organize_files(
        directory=args.directory,
        dry_run=args.dry_run,
        recursive=args.recursive
    )
    return 0


def cmd_duplicates(args: argparse.Namespace) -> int:
    """Handle the duplicates command."""
    min_size = parse_size(args.min_size) if args.min_size else 1
    scan_and_report(
        directory=args.directory,
        min_size=min_size,
        delete=args.delete,
        recursive=not args.no_recursive
    )
    return 0


def cmd_backup(args: argparse.Namespace) -> int:
    """Handle the backup command."""
    result = create_backup(
        source=args.source,
        destination=args.destination,
        compress=args.compress,
        recursive=not args.no_recursive
    )
    return 0 if result else 1


def cmd_restore(args: argparse.Namespace) -> int:
    """Handle the restore command."""
    if args.list:
        list_backups(args.backup_dir)
        return 0
    
    if not args.restore_to:
        print(f"{Colors.FAIL}Error: --restore-to is required for restore{Colors.ENDC}")
        return 1
    
    result = restore_backup(
        backup_dir=args.backup_dir,
        restore_to=args.restore_to,
        version=args.version
    )
    return 0 if result else 1


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        prog='smartfm',
        description='Smart File Manager - Organize, find duplicates, and backup your files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s organize ~/Downloads                    # Organize files by type
  %(prog)s organize ~/Downloads --dry-run          # Preview without moving
  %(prog)s duplicates ~/Documents                  # Find duplicate files
  %(prog)s duplicates ~/Documents --delete         # Find and delete duplicates
  %(prog)s backup ~/Documents ~/Backups --compress # Create compressed backup
  %(prog)s restore ~/Backups --list                # List available backups
  %(prog)s restore ~/Backups --restore-to ~/Restored   # Restore latest backup
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # ========== ORGANIZE COMMAND ==========
    organize_parser = subparsers.add_parser(
        'organize',
        help='Organize files into categorized folders by type'
    )
    organize_parser.add_argument(
        'directory',
        help='Directory to organize'
    )
    organize_parser.add_argument(
        '--dry-run', '-n',
        action='store_true',
        help='Preview changes without moving files'
    )
    organize_parser.add_argument(
        '--recursive', '-r',
        action='store_true',
        help='Also organize files in subdirectories'
    )
    organize_parser.set_defaults(func=cmd_organize)
    
    # ========== DUPLICATES COMMAND ==========
    dup_parser = subparsers.add_parser(
        'duplicates',
        help='Find duplicate files using MD5 hash'
    )
    dup_parser.add_argument(
        'directory',
        help='Directory to scan for duplicates'
    )
    dup_parser.add_argument(
        '--delete', '-d',
        action='store_true',
        help='Delete duplicate files (keeps first occurrence)'
    )
    dup_parser.add_argument(
        '--min-size', '-s',
        default='1B',
        help='Minimum file size to consider (e.g., 1KB, 1MB)'
    )
    dup_parser.add_argument(
        '--no-recursive',
        action='store_true',
        help='Do not scan subdirectories'
    )
    dup_parser.set_defaults(func=cmd_duplicates)
    
    # ========== BACKUP COMMAND ==========
    backup_parser = subparsers.add_parser(
        'backup',
        help='Create a versioned backup'
    )
    backup_parser.add_argument(
        'source',
        help='Source directory to backup'
    )
    backup_parser.add_argument(
        'destination',
        help='Destination directory for backups'
    )
    backup_parser.add_argument(
        '--compress', '-c',
        action='store_true',
        help='Create a compressed ZIP backup'
    )
    backup_parser.add_argument(
        '--no-recursive',
        action='store_true',
        help='Do not include subdirectories'
    )
    backup_parser.set_defaults(func=cmd_backup)
    
    # ========== RESTORE COMMAND ==========
    restore_parser = subparsers.add_parser(
        'restore',
        help='Restore files from a backup'
    )
    restore_parser.add_argument(
        'backup_dir',
        help='Directory containing backups'
    )
    restore_parser.add_argument(
        '--list', '-l',
        action='store_true',
        help='List available backup versions'
    )
    restore_parser.add_argument(
        '--restore-to', '-t',
        help='Destination directory for restored files'
    )
    restore_parser.add_argument(
        '--version', '-v',
        help='Specific backup version to restore (default: latest)'
    )
    restore_parser.set_defaults(func=cmd_restore)
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Execute the command
    return args.func(args)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(f"\n{Colors.WARNING}Operation cancelled by user{Colors.ENDC}")
        sys.exit(130)
    except Exception as e:
        print(f"{Colors.FAIL}Unexpected error: {e}{Colors.ENDC}")
        sys.exit(1)
