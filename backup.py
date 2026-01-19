"""
Smart File Manager - Backup & Restore
Create versioned backups with optional compression.
"""

import os
import json
import shutil
import zipfile
from datetime import datetime
from typing import Dict, List, Optional
from config import Colors, format_size, BACKUP_MANIFEST_FILE, BACKUP_DATE_FORMAT
from utils import (
    scan_directory, ensure_directory,
    print_header, print_success, print_warning, print_info, print_error, confirm_action
)


def create_backup(
    source: str,
    destination: str,
    compress: bool = False,
    recursive: bool = True
) -> Optional[str]:
    """
    Create a versioned backup of a source directory.
    
    Args:
        source: Source directory to backup
        destination: Destination directory for backups
        compress: If True, create a ZIP archive
        recursive: If True, include subdirectories
        
    Returns:
        Path to created backup, or None if failed
    """
    if not os.path.isdir(source):
        print_error(f"Source directory not found: {source}")
        return None
    
    print_header("SMART FILE MANAGER - BACKUP")
    print_info(f"Source: {source}")
    print_info(f"Destination: {destination}")
    
    # Create timestamp for this backup
    timestamp = datetime.now().strftime(BACKUP_DATE_FORMAT)
    backup_name = f"backup_{timestamp}"
    
    if compress:
        backup_path = os.path.join(destination, f"{backup_name}.zip")
        print_info(f"Creating compressed backup: {backup_name}.zip")
    else:
        backup_path = os.path.join(destination, backup_name)
        print_info(f"Creating backup: {backup_name}")
    
    # Ensure destination exists
    if not ensure_directory(destination):
        return None
    
    try:
        if compress:
            # Create ZIP archive
            file_count = 0
            total_size = 0
            
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for filepath in scan_directory(source, recursive):
                    arcname = os.path.relpath(filepath, source)
                    zipf.write(filepath, arcname)
                    file_count += 1
                    total_size += os.path.getsize(filepath)
                    print(f"  {Colors.CYAN}+{Colors.ENDC} {arcname}")
            
            compressed_size = os.path.getsize(backup_path)
            print()
            print_success(f"Backed up {file_count} files")
            print_info(f"Original size: {format_size(total_size)}")
            print_info(f"Compressed size: {format_size(compressed_size)}")
            print_info(f"Compression ratio: {(1 - compressed_size/total_size)*100:.1f}%" if total_size > 0 else "N/A")
        else:
            # Copy directory
            shutil.copytree(source, backup_path)
            
            # Count files
            file_count = sum(1 for _ in scan_directory(backup_path, recursive))
            total_size = sum(os.path.getsize(f) for f in scan_directory(backup_path, recursive))
            
            print_success(f"Backed up {file_count} files ({format_size(total_size)})")
        
        # Update manifest
        _update_manifest(destination, backup_name, source, file_count, compress)
        
        print_success(f"Backup created: {backup_path}")
        return backup_path
        
    except (IOError, OSError, zipfile.BadZipFile) as e:
        print_error(f"Backup failed: {e}")
        return None


def _update_manifest(
    backup_dir: str,
    backup_name: str,
    source: str,
    file_count: int,
    compressed: bool
) -> None:
    """Update the backup manifest file."""
    manifest_path = os.path.join(backup_dir, BACKUP_MANIFEST_FILE)
    
    # Load existing manifest
    manifest = {}
    if os.path.exists(manifest_path):
        try:
            with open(manifest_path, 'r') as f:
                manifest = json.load(f)
        except (json.JSONDecodeError, IOError):
            manifest = {}
    
    if 'backups' not in manifest:
        manifest['backups'] = []
    
    # Add new backup entry
    manifest['backups'].append({
        'name': backup_name,
        'source': source,
        'timestamp': datetime.now().isoformat(),
        'file_count': file_count,
        'compressed': compressed
    })
    
    # Save manifest
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)


def list_backups(backup_dir: str) -> List[Dict]:
    """
    List all available backups in a directory.
    
    Returns:
        List of backup entries from manifest
    """
    print_header("SMART FILE MANAGER - AVAILABLE BACKUPS")
    
    manifest_path = os.path.join(backup_dir, BACKUP_MANIFEST_FILE)
    
    if not os.path.exists(manifest_path):
        print_warning("No backups found in this directory")
        return []
    
    try:
        with open(manifest_path, 'r') as f:
            manifest = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print_error(f"Failed to read manifest: {e}")
        return []
    
    backups = manifest.get('backups', [])
    
    if not backups:
        print_warning("No backups found")
        return []
    
    for i, backup in enumerate(backups, 1):
        compressed = "📦 ZIP" if backup.get('compressed') else "📁 Folder"
        print(f"{Colors.BOLD}{i}. {backup['name']}{Colors.ENDC}")
        print(f"   Source: {backup['source']}")
        print(f"   Date: {backup['timestamp']}")
        print(f"   Files: {backup['file_count']} | Type: {compressed}")
        print()
    
    return backups


def restore_backup(
    backup_dir: str,
    restore_to: str,
    version: Optional[str] = None
) -> bool:
    """
    Restore files from a backup.
    
    Args:
        backup_dir: Directory containing backups
        restore_to: Destination for restored files
        version: Specific backup version (name) to restore, or None for latest
        
    Returns:
        True if successful, False otherwise
    """
    print_header("SMART FILE MANAGER - RESTORE")
    
    # Get available backups
    manifest_path = os.path.join(backup_dir, BACKUP_MANIFEST_FILE)
    
    if not os.path.exists(manifest_path):
        print_error("No backups found in this directory")
        return False
    
    try:
        with open(manifest_path, 'r') as f:
            manifest = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print_error(f"Failed to read manifest: {e}")
        return False
    
    backups = manifest.get('backups', [])
    
    if not backups:
        print_error("No backups available")
        return False
    
    # Find the backup to restore
    if version:
        backup = next((b for b in backups if b['name'] == version), None)
        if not backup:
            print_error(f"Backup version '{version}' not found")
            print_info("Available versions:")
            for b in backups:
                print(f"  - {b['name']}")
            return False
    else:
        backup = backups[-1]  # Latest backup
        print_info(f"Using latest backup: {backup['name']}")
    
    # Determine backup path
    if backup.get('compressed'):
        backup_path = os.path.join(backup_dir, f"{backup['name']}.zip")
    else:
        backup_path = os.path.join(backup_dir, backup['name'])
    
    if not os.path.exists(backup_path):
        print_error(f"Backup file not found: {backup_path}")
        return False
    
    print_info(f"Restoring to: {restore_to}")
    
    # Confirm if destination exists
    if os.path.exists(restore_to) and os.listdir(restore_to):
        print_warning("Destination directory is not empty")
        if not confirm_action("Continue anyway?"):
            print_info("Restore cancelled")
            return False
    
    try:
        ensure_directory(restore_to)
        
        if backup.get('compressed'):
            # Extract ZIP
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                zipf.extractall(restore_to)
                file_count = len(zipf.namelist())
        else:
            # Copy directory contents
            for item in os.listdir(backup_path):
                src = os.path.join(backup_path, item)
                dst = os.path.join(restore_to, item)
                if os.path.isdir(src):
                    shutil.copytree(src, dst)
                else:
                    shutil.copy2(src, dst)
            file_count = sum(1 for _ in scan_directory(restore_to))
        
        print_success(f"Restored {file_count} files to {restore_to}")
        return True
        
    except (IOError, OSError, zipfile.BadZipFile) as e:
        print_error(f"Restore failed: {e}")
        return False
