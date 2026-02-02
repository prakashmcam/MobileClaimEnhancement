#!/usr/bin/env python3
"""
Dataset Balancing Script for Ticket Classification
This script helps balance the severely imbalanced dataset by moving excess not-ticket images.

Current imbalance:
- Train: 42 ticket vs 806 not-ticket (1:19 ratio)
- Validation: 44 ticket vs 806 not-ticket (1:18 ratio)
- Test: 59 ticket vs 4 not-ticket (15:1 ratio - reversed!)

Target: Achieve roughly 1:2 or 1:3 ratio (ticket:not-ticket)
"""

import os
import shutil
import random
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data" / "ticket_ds"
BACKUP_DIR = BASE_DIR / "data" / "ticket_ds_backup"

def count_images(folder):
    """Count images in a folder"""
    if not folder.exists():
        return 0
    return len([f for f in folder.iterdir() if f.is_file() and not f.name.startswith('.')])

def analyze_dataset():
    """Analyze current dataset distribution"""
    print("=" * 60)
    print("Current Dataset Distribution")
    print("=" * 60)
    
    for split in ['train', 'validation', 'test']:
        print(f"\n{split.upper()}:")
        ticket_dir = DATA_DIR / split / "ticket"
        not_ticket_dir = DATA_DIR / split / "not-ticket"
        
        ticket_count = count_images(ticket_dir)
        not_ticket_count = count_images(not_ticket_dir)
        
        ratio = not_ticket_count / ticket_count if ticket_count > 0 else 0
        
        print(f"  Ticket: {ticket_count}")
        print(f"  Not-ticket: {not_ticket_count}")
        print(f"  Ratio (not-ticket:ticket): {ratio:.2f}:1")
        
        if ratio > 3:
            print(f"  ⚠ SEVERELY IMBALANCED! Recommended: {ticket_count * 2}-{ticket_count * 3} not-ticket images")
        elif ratio > 2:
            print(f"  ⚠ Imbalanced. Recommended: {ticket_count * 2} not-ticket images")

def balance_dataset(target_ratio=2.0, dry_run=True):
    """
    Balance the dataset by moving excess not-ticket images to backup
    
    Args:
        target_ratio: Desired ratio of not-ticket:ticket (default 2.0 = 2:1)
        dry_run: If True, only show what would be done without actually moving files
    """
    print("\n" + "=" * 60)
    if dry_run:
        print("DRY RUN - Showing what would be done")
    else:
        print("Balancing Dataset")
    print("=" * 60)
    
    # Create backup directory
    if not dry_run:
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    
    for split in ['train', 'validation']:
        print(f"\n{split.upper()}:")
        
        ticket_dir = DATA_DIR / split / "ticket"
        not_ticket_dir = DATA_DIR / split / "not-ticket"
        backup_split_dir = BACKUP_DIR / split / "not-ticket"
        
        ticket_count = count_images(ticket_dir)
        not_ticket_count = count_images(not_ticket_dir)
        
        # Calculate how many not-ticket images to keep
        target_not_ticket = int(ticket_count * target_ratio)
        to_move = not_ticket_count - target_not_ticket
        
        if to_move <= 0:
            print(f"  ✓ Already balanced (keeping {not_ticket_count} not-ticket images)")
            continue
        
        print(f"  Current: {ticket_count} ticket, {not_ticket_count} not-ticket")
        print(f"  Target: {ticket_count} ticket, {target_not_ticket} not-ticket (ratio {target_ratio}:1)")
        print(f"  Moving {to_move} not-ticket images to backup")
        
        if not dry_run:
            # Create backup directory
            backup_split_dir.mkdir(parents=True, exist_ok=True)
            
            # Get all not-ticket images
            not_ticket_images = [f for f in not_ticket_dir.iterdir() 
                                if f.is_file() and not f.name.startswith('.')]
            
            # Randomly select images to move
            random.seed(42)  # For reproducibility
            images_to_move = random.sample(not_ticket_images, to_move)
            
            # Move images
            moved = 0
            for img in images_to_move:
                try:
                    dest = backup_split_dir / img.name
                    shutil.move(str(img), str(dest))
                    moved += 1
                except Exception as e:
                    print(f"    Error moving {img.name}: {e}")
            
            print(f"  ✓ Moved {moved} images to {backup_split_dir}")
        else:
            print(f"  Would move {to_move} images to {backup_split_dir}")

def restore_dataset():
    """Restore dataset from backup"""
    if not BACKUP_DIR.exists():
        print("No backup found!")
        return
    
    print("\n" + "=" * 60)
    print("Restoring Dataset from Backup")
    print("=" * 60)
    
    for split in ['train', 'validation']:
        backup_split_dir = BACKUP_DIR / split / "not-ticket"
        not_ticket_dir = DATA_DIR / split / "not-ticket"
        
        if not backup_split_dir.exists():
            continue
        
        backup_count = count_images(backup_split_dir)
        if backup_count == 0:
            continue
        
        print(f"\n{split.upper()}: Restoring {backup_count} images...")
        
        # Move images back
        moved = 0
        for img in backup_split_dir.iterdir():
            if img.is_file() and not img.name.startswith('.'):
                try:
                    dest = not_ticket_dir / img.name
                    shutil.move(str(img), str(dest))
                    moved += 1
                except Exception as e:
                    print(f"  Error restoring {img.name}: {e}")
        
        print(f"  ✓ Restored {moved} images")
    
    print("\n✓ Dataset restored!")

if __name__ == "__main__":
    import sys
    
    print("""
╔══════════════════════════════════════════════════════════════╗
║          Dataset Balancing Tool for Ticket Classifier        ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    # Always show current distribution
    analyze_dataset()
    
    if len(sys.argv) < 2:
        print("\n" + "=" * 60)
        print("Usage:")
        print("=" * 60)
        print("  python balance_dataset.py analyze          # Show current distribution")
        print("  python balance_dataset.py balance          # Balance dataset (moves excess to backup)")
        print("  python balance_dataset.py balance --ratio 2.5  # Custom ratio")
        print("  python balance_dataset.py restore          # Restore from backup")
        print("  python balance_dataset.py dry-run          # Show what would be done")
        print("\nRecommended: Use 2:1 or 3:1 ratio (not-ticket:ticket)")
        sys.exit(0)
    
    command = sys.argv[1]
    
    if command == "analyze":
        # Already done above
        pass
    
    elif command == "dry-run":
        ratio = 2.0
        if "--ratio" in sys.argv:
            ratio = float(sys.argv[sys.argv.index("--ratio") + 1])
        balance_dataset(target_ratio=ratio, dry_run=True)
    
    elif command == "balance":
        ratio = 2.0
        if "--ratio" in sys.argv:
            ratio = float(sys.argv[sys.argv.index("--ratio") + 1])
        
        print(f"\n⚠ WARNING: This will move excess images to {BACKUP_DIR}")
        print(f"Target ratio: {ratio}:1 (not-ticket:ticket)")
        response = input("\nContinue? (yes/no): ")
        
        if response.lower() == 'yes':
            balance_dataset(target_ratio=ratio, dry_run=False)
            print("\n" + "=" * 60)
            print("Updated Dataset Distribution")
            print("=" * 60)
            analyze_dataset()
        else:
            print("Cancelled.")
    
    elif command == "restore":
        print("\n⚠ WARNING: This will restore all backed up images")
        response = input("\nContinue? (yes/no): ")
        
        if response.lower() == 'yes':
            restore_dataset()
            print("\n" + "=" * 60)
            print("Updated Dataset Distribution")
            print("=" * 60)
            analyze_dataset()
        else:
            print("Cancelled.")
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
