#!/usr/bin/env python3
"""
Script to copy database files from jsons directory to databases directory
"""

import shutil
import os
from pathlib import Path

def copy_database_files():
    """Copy all database files from jsons to databases directory."""
    
    # Define paths
    jsons_dir = Path("src/jsons")
    databases_dir = Path("src/databases")
    
    # Database files to copy
    database_files = [
        "complexes.json",
        "solids.json", 
        "species_db.json",
        "sit_parameters.json",
        "pitzer_parameters.json",
        "bromley_parameters.json",
        "b_dot_parameters.json"
    ]
    
    print("📁 Copying database files...")
    
    for filename in database_files:
        source = jsons_dir / filename
        destination = databases_dir / filename
        
        if source.exists():
            try:
                shutil.copy2(source, destination)
                print(f"   ✅ Copied: {filename}")
            except Exception as e:
                print(f"   ❌ Error copying {filename}: {e}")
        else:
            print(f"   ⚠️  Source file not found: {filename}")
    
    print("✅ Database files copied successfully!")

if __name__ == "__main__":
    copy_database_files() 
 