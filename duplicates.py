"""
Smart File Manager - Duplicate Finder
Finds duplicate files using MD5 hash comparison.
"""

import os
from typing import Dict, List, Tuple
from collections import defaultdict
from config import Colors, format_size
from utils import (
    scan_directory, get_file_hash, confirm_action,
    print_header, print_success, print_warning, print_info, print_error
)


def find_duplicates(
    directory: str,
    min_size: int = 1,
    recursive: bool = True
) -> Dict[str, List[str]]:
    """
    Find duplicate files in a directory based on MD5 hash.
    
    Args:
        directory: Path to scan
        min_size: Minimum file size in bytes to consider
        recursive: If True, scan subdirectories
        
    Returns:
        Dictionary mapping hash to list of duplicate file paths
    """
    if not os.path.isdir(directory):
        print_error(f"Directory not found: {directory}")
        return {}
    
    print_header("SMART FILE MANAGER - DUPLICATE FINDER")
    print_info(f"Scanning directory: {directory}")
    print_info(f"Minimum file size: {format_size(min_size)}")
    print()
    
    # First pass: Group files by size (quick filter)
    size_map: Dict[int, List[str]] = defaultdict(list)
    file_count = 0
    
    print_info("Phase 1: Grouping files by size...")
    for filepath in scan_directory(directory, recursive):
        try:
            file_size = os.path.getsize(filepath)
            if file_size >= min_size:
                size_map[file_size].append(filepath)
                file_count += 1
        except OSError:
            continue
    
    print_success(f"Found {file_count} files")
    
    # Second pass: Calculate hashes only for files with same size
    print_info("Phase 2: Computing hashes for potential duplicates...")
    hash_map: Dict[str, List[str]] = defaultdict(list)
    potential_duplicates = 0
    
    for size, files in size_map.items():
        if len(files) > 1:
            potential_duplicates += len(files)
            for filepath in files:
                file_hash = get_file_hash(filepath)
                if file_hash:
                    hash_map[file_hash].append(filepath)
    
    print_success(f"Computed hashes for {potential_duplicates} files")
    
    # Filter to only actual duplicates
    duplicates = {h: paths for h, paths in hash_map.items() if len(paths) > 1}
    
    return duplicates


def display_duplicates(duplicates: Dict[str, List[str]]) -> Tuple[int, int]:
    """
    Display found duplicates in a formatted way.
    
    Returns:
        Tuple of (duplicate_groups, total_wasted_space)
    """
    if not duplicates:
        print_success("No duplicates found!")
        return 0, 0
    
    print_header("DUPLICATE FILES FOUND")
    
    total_groups = len(duplicates)
    total_wasted = 0
    
    for i, (file_hash, paths) in enumerate(duplicates.items(), 1):
        try:
            file_size = os.path.getsize(paths[0])
            wasted = file_size * (len(paths) - 1)
            total_wasted += wasted
        except OSError:
            file_size = 0
            wasted = 0
        
        print(f"{Colors.BOLD}Group {i} of {total_groups}{Colors.ENDC} "
              f"({format_size(file_size)} each, {len(paths)} copies)")
        print(f"  Hash: {file_hash[:16]}...")
        
        for j, path in enumerate(paths):
            marker = f"{Colors.GREEN}[KEEP]{Colors.ENDC}" if j == 0 else f"{Colors.WARNING}[DUP]{Colors.ENDC}"
            print(f"  {marker} {path}")
        print()
    
    return total_groups, total_wasted


def delete_duplicates(
    duplicates: Dict[str, List[str]],
    keep_first: bool = True,
    confirm: bool = True
) -> int:
    """
    Delete duplicate files, keeping one copy.
    
    Args:
        duplicates: Dictionary from find_duplicates()
        keep_first: If True, keep the first file in each group
        confirm: If True, ask for confirmation before deleting
        
    Returns:
        Number of files deleted
    """
    if not duplicates:
        return 0
    
    # Count files to delete
    to_delete = []
    for paths in duplicates.values():
        # Keep first, delete rest
        to_delete.extend(paths[1:] if keep_first else paths[:-1])
    
    total_size = sum(os.path.getsize(f) for f in to_delete if os.path.exists(f))
    
    print_warning(f"Will delete {len(to_delete)} files ({format_size(total_size)})")
    
    if confirm and not confirm_action("Proceed with deletion?"):
        print_info("Deletion cancelled")
        return 0
    
    deleted = 0
    for filepath in to_delete:
        try:
            os.remove(filepath)
            print(f"  {Colors.GREEN}✓{Colors.ENDC} Deleted: {os.path.basename(filepath)}")
            deleted += 1
        except OSError as e:
            print_error(f"Failed to delete {filepath}: {e}")
    
    print_success(f"Deleted {deleted} duplicate files")
    return deleted


def scan_and_report(
    directory: str,
    min_size: int = 1,
    delete: bool = False,
    recursive: bool = True
) -> None:
    """
    Main function to scan for duplicates and optionally delete them.
    """
    duplicates = find_duplicates(directory, min_size, recursive)
    groups, wasted = display_duplicates(duplicates)
    
    if groups > 0:
        print_header("SUMMARY")
        print_info(f"Found {groups} groups of duplicates")
        print_info(f"Wasted space: {format_size(wasted)}")
        
        if delete:
            print()
            delete_duplicates(duplicates)
