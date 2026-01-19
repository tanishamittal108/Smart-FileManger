"""
Smart File Manager - File Organizer
Organizes files into categorized folders based on file type.
"""

import os
import shutil
from typing import Dict, List, Tuple
from config import get_category, Colors
from utils import (
    scan_directory, ensure_directory, get_unique_filepath,
    print_header, print_success, print_warning, print_info, print_error
)


def organize_files(
    directory: str,
    dry_run: bool = False,
    recursive: bool = False
) -> Dict[str, List[str]]:
    """
    Organize files in a directory by moving them to categorized subfolders.
    
    Args:
        directory: Path to organize
        dry_run: If True, just preview without moving files
        recursive: If True, process subdirectories too
        
    Returns:
        Dictionary mapping categories to list of moved files
    """
    if not os.path.isdir(directory):
        print_error(f"Directory not found: {directory}")
        return {}
    
    print_header("SMART FILE MANAGER - ORGANIZE")
    print_info(f"Scanning directory: {directory}")
    if dry_run:
        print_warning("DRY RUN MODE - No files will be moved")
    
    # Track files by category
    organized: Dict[str, List[Tuple[str, str]]] = {}
    skipped = 0
    errors = 0
    
    # Get files to process
    if recursive:
        files = list(scan_directory(directory, recursive=True))
    else:
        files = [
            os.path.join(directory, f) 
            for f in os.listdir(directory) 
            if os.path.isfile(os.path.join(directory, f))
        ]
    
    for filepath in files:
        filename = os.path.basename(filepath)
        _, ext = os.path.splitext(filename)
        
        # Skip files without extension
        if not ext:
            skipped += 1
            continue
            
        # Get category for this file type
        category = get_category(ext)
        
        # Create category folder path
        category_dir = os.path.join(directory, category)
        
        # Skip if file is already in correct category folder
        if os.path.dirname(filepath) == category_dir:
            skipped += 1
            continue
        
        # Calculate destination path
        dest_path = os.path.join(category_dir, filename)
        dest_path = get_unique_filepath(dest_path)
        
        if category not in organized:
            organized[category] = []
        
        if dry_run:
            organized[category].append((filepath, dest_path))
            print(f"  {Colors.CYAN}[{category}]{Colors.ENDC} {filename}")
        else:
            try:
                # Create category directory if needed
                if not ensure_directory(category_dir):
                    errors += 1
                    continue
                    
                # Move the file
                shutil.move(filepath, dest_path)
                organized[category].append((filepath, dest_path))
                print(f"  {Colors.GREEN}✓{Colors.ENDC} [{category}] {filename}")
            except (IOError, OSError) as e:
                print_error(f"Failed to move {filename}: {e}")
                errors += 1
    
    # Print summary
    print_header("SUMMARY")
    total_moved = sum(len(files) for files in organized.values())
    
    for category, files in sorted(organized.items()):
        print(f"  {Colors.BOLD}{category}:{Colors.ENDC} {len(files)} files")
    
    print()
    if dry_run:
        print_info(f"Would organize: {total_moved} files")
    else:
        print_success(f"Organized: {total_moved} files")
    
    if skipped > 0:
        print_info(f"Skipped: {skipped} files (no extension or already organized)")
    if errors > 0:
        print_error(f"Errors: {errors} files")
    
    return {cat: [f[1] for f in files] for cat, files in organized.items()}
