#!/usr/bin/env python3
"""
Database Manager
================

Manages all databases for the geochemical engine including:
- Conductivity database (limiting molar conductivities, molecular weights, Onsager coefficients)
- Complex database
- Solid database
- Activity coefficient database
"""

import json
import os
from typing import Dict, Any, Optional, List
from pathlib import Path


class DatabaseManager:
    """Manages all databases for the geochemical engine."""
    
    def __init__(self, database_dir: str = "databases"):
        """Initialize the database manager.

        Anchor relative paths to this module directory so imports work no matter
        where the GUI is launched from.
        """
        self.database_dir = Path(database_dir)
        if not self.database_dir.is_absolute():
            self.database_dir = Path(__file__).resolve().parent / self.database_dir
        self.conductivity_db = None
        self.complex_db = None
        self.solid_db = None
        self.activity_db = None
        
        # Load all databases
        self._load_databases()
    
    def _load_databases(self):
        """Load all databases from the database directory.
        This loader is tolerant to corrupted files with duplicated trailing JSON blocks
        (observed after accidental merges). If a JSON decode error happens, we
        automatically sanitize by trimming to the first complete JSON object and
        re-saving the cleaned file.
        """
        try:
            # Load conductivity database
            conductivity_path = self.database_dir / "conductivity_database.json"
            if conductivity_path.exists():
                self.conductivity_db = self._load_json_tolerant(conductivity_path)
                print(
                    f"✅ Loaded conductivity database: "
                    f"{len(self.conductivity_db.get('limiting_molar_conductivities', {}))} species"
                )
            else:
                print(f"⚠️  Conductivity database not found: {conductivity_path}")
                self.conductivity_db = {}

            # Load complex database
            complex_path = self.database_dir / "complexes.json"
            if complex_path.exists():
                self.complex_db = self._load_json_tolerant(complex_path)
                print(f"✅ Loaded complex database: {len(self.complex_db)} complexes")
            else:
                print(f"⚠️  Complex database not found: {complex_path}")
                self.complex_db = []

            # Load solid database
            solid_path = self.database_dir / "solids.json"
            if solid_path.exists():
                self.solid_db = self._load_json_tolerant(solid_path)
                print(f"✅ Loaded solid database: {len(self.solid_db)} solids")
            else:
                print(f"⚠️  Solid database not found: {solid_path}")
                self.solid_db = []

            # Load pKa database for weak acids (optional)
            pkas_path = self.database_dir / "pKas.json"
            if pkas_path.exists():
                # We don't keep it as a member, but sanitize it so other modules can load safely
                _ = self._load_json_tolerant(pkas_path)
                print(f"✅ pKa database sanitized and available: {pkas_path}")
        except Exception as e:
            print(f"❌ Error loading databases: {e}")

    def _load_json_tolerant(self, path: Path):
        """Load JSON from a file, trimming duplicated trailing content if necessary.

        Strategy:
        - Try json.load directly
        - On JSONDecodeError, read text and keep from the first '{' until the
          matching '}' where brace depth returns to zero (first complete object)
        - Attempt json.loads on the trimmed string
        - If successful, overwrite the file with the sanitized JSON
        """
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    text = f.read()
                # Find first full JSON object by brace matching
                start = text.find('{')
                if start == -1:
                    raise ValueError("No JSON object start found")
                depth = 0
                end_index = None
                for i in range(start, len(text)):
                    ch = text[i]
                    if ch == '{':
                        depth += 1
                    elif ch == '}':
                        depth -= 1
                        if depth == 0:
                            end_index = i + 1
                            break
                if end_index is None:
                    raise ValueError("No complete JSON object found")
                cleaned = text[start:end_index]
                data = json.loads(cleaned)
                # Overwrite file with sanitized content
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(cleaned)
                print(f"🧹 Sanitized JSON file: {path}")
                return data
            except Exception as inner_e:
                print(f"❌ Failed to sanitize JSON {path}: {inner_e}")
                return {}
    
    def get_limiting_conductivity(self, species: str) -> float:
        """Get the limiting molar conductivity for a species."""
        if not self.conductivity_db:
            return 0.0
        
        conductivities = self.conductivity_db.get('limiting_molar_conductivities', {})
        return conductivities.get(species, 0.0)
    
    def get_molecular_weight(self, species: str) -> float:
        """Get the molecular weight for a species."""
        if not self.conductivity_db:
            return 50.0  # Default molecular weight
        
        molecular_weights = self.conductivity_db.get('molecular_weights', {})
        return molecular_weights.get(species, 50.0)
    
    def get_onsager_coefficient(self, species: str) -> float:
        """Get the Onsager coefficient for a species."""
        if not self.conductivity_db:
            return 0.5  # Default Onsager coefficient
        
        onsager_coeffs = self.conductivity_db.get('onsager_coefficients', {})
        return onsager_coeffs.get(species, onsager_coeffs.get('default', 0.5))
    
    def get_all_conductivity_species(self) -> List[str]:
        """Get all species available in the conductivity database."""
        if not self.conductivity_db:
            return []
        
        conductivities = self.conductivity_db.get('limiting_molar_conductivities', {})
        return list(conductivities.keys())
    
    def get_all_molecular_weights(self) -> Dict[str, float]:
        """Get all molecular weights from the database."""
        if not self.conductivity_db:
            return {}
        
        return self.conductivity_db.get('molecular_weights', {})
    
    def get_all_onsager_coefficients(self) -> Dict[str, float]:
        """Get all Onsager coefficients from the database."""
        if not self.conductivity_db:
            return {}
        
        return self.conductivity_db.get('onsager_coefficients', {})
    
    def calculate_tds_from_species(self, speciation: Dict[str, float]) -> float:
        """Calculate TDS from species concentrations using molecular weights."""
        if not speciation:
            return 0.0
        
        tds = 0.0
        for species, concentration in speciation.items():
            if concentration > 0:
                # Get molecular weight from database
                mw = self.get_molecular_weight(species)
                # Convert mol/L to mg/L: mol/L * g/mol * 1000 mg/g
                tds += concentration * mw * 1000
        
        return tds
    
    def get_complexes(self) -> List[Dict[str, Any]]:
        """Get all complexes from the database."""
        return self.complex_db if self.complex_db else []
    
    def get_solids(self) -> List[Dict[str, Any]]:
        """Get all solids from the database."""
        return self.solid_db if self.solid_db else []
    
    def add_conductivity_species(self, species: str, limiting_conductivity: float, 
                                molecular_weight: float, onsager_coefficient: float = 0.5):
        """Add a new species to the conductivity database."""
        if not self.conductivity_db:
            self.conductivity_db = {
                'limiting_molar_conductivities': {},
                'molecular_weights': {},
                'onsager_coefficients': {},
                'metadata': {}
            }
        
        # Add the species data
        self.conductivity_db['limiting_molar_conductivities'][species] = limiting_conductivity
        self.conductivity_db['molecular_weights'][species] = molecular_weight
        self.conductivity_db['onsager_coefficients'][species] = onsager_coefficient
        
        # Save to file
        self._save_conductivity_database()
    
    def _save_conductivity_database(self):
        """Save the conductivity database to file."""
        try:
            conductivity_path = self.database_dir / "conductivity_database.json"
            with open(conductivity_path, 'w') as f:
                json.dump(self.conductivity_db, f, indent=2)
            print(f"✅ Saved conductivity database: {conductivity_path}")
        except Exception as e:
            print(f"❌ Error saving conductivity database: {e}")
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get information about all databases."""
        info = {
            'conductivity_database': {
                'loaded': self.conductivity_db is not None,
                'species_count': len(self.get_all_conductivity_species()) if self.conductivity_db else 0,
                'path': str(self.database_dir / "conductivity_database.json")
            },
            'complex_database': {
                'loaded': self.complex_db is not None,
                'complex_count': len(self.complex_db) if self.complex_db else 0,
                'path': str(self.database_dir / "complexes.json")
            },
            'solid_database': {
                'loaded': self.solid_db is not None,
                'solid_count': len(self.solid_db) if self.solid_db else 0,
                'path': str(self.database_dir / "solids.json")
            }
        }
        return info


# Global database manager instance
db_manager = DatabaseManager() 
"""
Database Manager
================

Manages all databases for the geochemical engine including:
- Conductivity database (limiting molar conductivities, molecular weights, Onsager coefficients)
- Complex database
- Solid database
- Activity coefficient database
"""

import json
import os
from typing import Dict, Any, Optional, List
from pathlib import Path


class DatabaseManager:
    """Manages all databases for the geochemical engine."""
    
    def __init__(self, database_dir: str = "databases"):
        """Initialize the database manager."""
        self.database_dir = Path(database_dir)
        self.conductivity_db = None
        self.complex_db = None
        self.solid_db = None
        self.activity_db = None
        
        # Load all databases
        self._load_databases()
    
    def _load_databases(self):
        """Load all databases from the database directory."""
        try:
            # Load conductivity database
            conductivity_path = self.database_dir / "conductivity_database.json"
            if conductivity_path.exists():
                with open(conductivity_path, 'r') as f:
                    self.conductivity_db = json.load(f)
                print(f"✅ Loaded conductivity database: {len(self.conductivity_db.get('limiting_molar_conductivities', {}))} species")
            else:
                print(f"⚠️  Conductivity database not found: {conductivity_path}")
                self.conductivity_db = {}
            
            # Load complex database
            complex_path = self.database_dir / "complexes.json"
            if complex_path.exists():
                with open(complex_path, 'r') as f:
                    self.complex_db = json.load(f)
                print(f"✅ Loaded complex database: {len(self.complex_db)} complexes")
            else:
                print(f"⚠️  Complex database not found: {complex_path}")
                self.complex_db = []
            
            # Load solid database
            solid_path = self.database_dir / "solids.json"
            if solid_path.exists():
                with open(solid_path, 'r') as f:
                    self.solid_db = json.load(f)
                print(f"✅ Loaded solid database: {len(self.solid_db)} solids")
            else:
                print(f"⚠️  Solid database not found: {solid_path}")
                self.solid_db = []
                
        except Exception as e:
            print(f"❌ Error loading databases: {e}")
    
    def get_limiting_conductivity(self, species: str) -> float:
        """Get the limiting molar conductivity for a species."""
        if not self.conductivity_db:
            return 0.0
        
        conductivities = self.conductivity_db.get('limiting_molar_conductivities', {})
        return conductivities.get(species, 0.0)
    
    def get_molecular_weight(self, species: str) -> float:
        """Get the molecular weight for a species."""
        if not self.conductivity_db:
            return 50.0  # Default molecular weight
        
        molecular_weights = self.conductivity_db.get('molecular_weights', {})
        return molecular_weights.get(species, 50.0)
    
    def get_onsager_coefficient(self, species: str) -> float:
        """Get the Onsager coefficient for a species."""
        if not self.conductivity_db:
            return 0.5  # Default Onsager coefficient
        
        onsager_coeffs = self.conductivity_db.get('onsager_coefficients', {})
        return onsager_coeffs.get(species, onsager_coeffs.get('default', 0.5))
    
    def get_all_conductivity_species(self) -> List[str]:
        """Get all species available in the conductivity database."""
        if not self.conductivity_db:
            return []
        
        conductivities = self.conductivity_db.get('limiting_molar_conductivities', {})
        return list(conductivities.keys())
    
    def get_all_molecular_weights(self) -> Dict[str, float]:
        """Get all molecular weights from the database."""
        if not self.conductivity_db:
            return {}
        
        return self.conductivity_db.get('molecular_weights', {})
    
    def get_all_onsager_coefficients(self) -> Dict[str, float]:
        """Get all Onsager coefficients from the database."""
        if not self.conductivity_db:
            return {}
        
        return self.conductivity_db.get('onsager_coefficients', {})
    
    def calculate_tds_from_species(self, speciation: Dict[str, float]) -> float:
        """Calculate TDS from species concentrations using molecular weights."""
        if not speciation:
            return 0.0
        
        tds = 0.0
        for species, concentration in speciation.items():
            if concentration > 0:
                # Get molecular weight from database
                mw = self.get_molecular_weight(species)
                # Convert mol/L to mg/L: mol/L * g/mol * 1000 mg/g
                tds += concentration * mw * 1000
        
        return tds
    
    def get_complexes(self) -> List[Dict[str, Any]]:
        """Get all complexes from the database."""
        return self.complex_db if self.complex_db else []
    
    def get_solids(self) -> List[Dict[str, Any]]:
        """Get all solids from the database."""
        return self.solid_db if self.solid_db else []
    
    def add_conductivity_species(self, species: str, limiting_conductivity: float, 
                                molecular_weight: float, onsager_coefficient: float = 0.5):
        """Add a new species to the conductivity database."""
        if not self.conductivity_db:
            self.conductivity_db = {
                'limiting_molar_conductivities': {},
                'molecular_weights': {},
                'onsager_coefficients': {},
                'metadata': {}
            }
        
        # Add the species data
        self.conductivity_db['limiting_molar_conductivities'][species] = limiting_conductivity
        self.conductivity_db['molecular_weights'][species] = molecular_weight
        self.conductivity_db['onsager_coefficients'][species] = onsager_coefficient
        
        # Save to file
        self._save_conductivity_database()
    
    def _save_conductivity_database(self):
        """Save the conductivity database to file."""
        try:
            conductivity_path = self.database_dir / "conductivity_database.json"
            with open(conductivity_path, 'w') as f:
                json.dump(self.conductivity_db, f, indent=2)
            print(f"✅ Saved conductivity database: {conductivity_path}")
        except Exception as e:
            print(f"❌ Error saving conductivity database: {e}")
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get information about all databases."""
        info = {
            'conductivity_database': {
                'loaded': self.conductivity_db is not None,
                'species_count': len(self.get_all_conductivity_species()) if self.conductivity_db else 0,
                'path': str(self.database_dir / "conductivity_database.json")
            },
            'complex_database': {
                'loaded': self.complex_db is not None,
                'complex_count': len(self.complex_db) if self.complex_db else 0,
                'path': str(self.database_dir / "complexes.json")
            },
            'solid_database': {
                'loaded': self.solid_db is not None,
                'solid_count': len(self.solid_db) if self.solid_db else 0,
                'path': str(self.database_dir / "solids.json")
            }
        }
        return info


# Global database manager instance
db_manager = DatabaseManager() 
"""
Database Manager
================

Manages all databases for the geochemical engine including:
- Conductivity database (limiting molar conductivities, molecular weights, Onsager coefficients)
- Complex database
- Solid database
- Activity coefficient database
"""

import json
import os
from typing import Dict, Any, Optional, List
from pathlib import Path


class DatabaseManager:
    """Manages all databases for the geochemical engine."""
    
    def __init__(self, database_dir: str = "databases"):
        """Initialize the database manager."""
        self.database_dir = Path(database_dir)
        self.conductivity_db = None
        self.complex_db = None
        self.solid_db = None
        self.activity_db = None
        
        # Load all databases
        self._load_databases()
    
    def _load_databases(self):
        """Load all databases from the database directory."""
        try:
            # Load conductivity database
            conductivity_path = self.database_dir / "conductivity_database.json"
            if conductivity_path.exists():
                with open(conductivity_path, 'r') as f:
                    self.conductivity_db = json.load(f)
                print(f"✅ Loaded conductivity database: {len(self.conductivity_db.get('limiting_molar_conductivities', {}))} species")
            else:
                print(f"⚠️  Conductivity database not found: {conductivity_path}")
                self.conductivity_db = {}
            
            # Load complex database
            complex_path = self.database_dir / "complexes.json"
            if complex_path.exists():
                with open(complex_path, 'r') as f:
                    self.complex_db = json.load(f)
                print(f"✅ Loaded complex database: {len(self.complex_db)} complexes")
            else:
                print(f"⚠️  Complex database not found: {complex_path}")
                self.complex_db = []
            
            # Load solid database
            solid_path = self.database_dir / "solids.json"
            if solid_path.exists():
                with open(solid_path, 'r') as f:
                    self.solid_db = json.load(f)
                print(f"✅ Loaded solid database: {len(self.solid_db)} solids")
            else:
                print(f"⚠️  Solid database not found: {solid_path}")
                self.solid_db = []
                
        except Exception as e:
            print(f"❌ Error loading databases: {e}")
    
    def get_limiting_conductivity(self, species: str) -> float:
        """Get the limiting molar conductivity for a species."""
        if not self.conductivity_db:
            return 0.0
        
        conductivities = self.conductivity_db.get('limiting_molar_conductivities', {})
        return conductivities.get(species, 0.0)
    
    def get_molecular_weight(self, species: str) -> float:
        """Get the molecular weight for a species."""
        if not self.conductivity_db:
            return 50.0  # Default molecular weight
        
        molecular_weights = self.conductivity_db.get('molecular_weights', {})
        return molecular_weights.get(species, 50.0)
    
    def get_onsager_coefficient(self, species: str) -> float:
        """Get the Onsager coefficient for a species."""
        if not self.conductivity_db:
            return 0.5  # Default Onsager coefficient
        
        onsager_coeffs = self.conductivity_db.get('onsager_coefficients', {})
        return onsager_coeffs.get(species, onsager_coeffs.get('default', 0.5))
    
    def get_all_conductivity_species(self) -> List[str]:
        """Get all species available in the conductivity database."""
        if not self.conductivity_db:
            return []
        
        conductivities = self.conductivity_db.get('limiting_molar_conductivities', {})
        return list(conductivities.keys())
    
    def get_all_molecular_weights(self) -> Dict[str, float]:
        """Get all molecular weights from the database."""
        if not self.conductivity_db:
            return {}
        
        return self.conductivity_db.get('molecular_weights', {})
    
    def get_all_onsager_coefficients(self) -> Dict[str, float]:
        """Get all Onsager coefficients from the database."""
        if not self.conductivity_db:
            return {}
        
        return self.conductivity_db.get('onsager_coefficients', {})
    
    def calculate_tds_from_species(self, speciation: Dict[str, float]) -> float:
        """Calculate TDS from species concentrations using molecular weights."""
        if not speciation:
            return 0.0
        
        tds = 0.0
        for species, concentration in speciation.items():
            if concentration > 0:
                # Get molecular weight from database
                mw = self.get_molecular_weight(species)
                # Convert mol/L to mg/L: mol/L * g/mol * 1000 mg/g
                tds += concentration * mw * 1000
        
        return tds
    
    def get_complexes(self) -> List[Dict[str, Any]]:
        """Get all complexes from the database."""
        return self.complex_db if self.complex_db else []
    
    def get_solids(self) -> List[Dict[str, Any]]:
        """Get all solids from the database."""
        return self.solid_db if self.solid_db else []
    
    def add_conductivity_species(self, species: str, limiting_conductivity: float, 
                                molecular_weight: float, onsager_coefficient: float = 0.5):
        """Add a new species to the conductivity database."""
        if not self.conductivity_db:
            self.conductivity_db = {
                'limiting_molar_conductivities': {},
                'molecular_weights': {},
                'onsager_coefficients': {},
                'metadata': {}
            }
        
        # Add the species data
        self.conductivity_db['limiting_molar_conductivities'][species] = limiting_conductivity
        self.conductivity_db['molecular_weights'][species] = molecular_weight
        self.conductivity_db['onsager_coefficients'][species] = onsager_coefficient
        
        # Save to file
        self._save_conductivity_database()
    
    def _save_conductivity_database(self):
        """Save the conductivity database to file."""
        try:
            conductivity_path = self.database_dir / "conductivity_database.json"
            with open(conductivity_path, 'w') as f:
                json.dump(self.conductivity_db, f, indent=2)
            print(f"✅ Saved conductivity database: {conductivity_path}")
        except Exception as e:
            print(f"❌ Error saving conductivity database: {e}")
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get information about all databases."""
        info = {
            'conductivity_database': {
                'loaded': self.conductivity_db is not None,
                'species_count': len(self.get_all_conductivity_species()) if self.conductivity_db else 0,
                'path': str(self.database_dir / "conductivity_database.json")
            },
            'complex_database': {
                'loaded': self.complex_db is not None,
                'complex_count': len(self.complex_db) if self.complex_db else 0,
                'path': str(self.database_dir / "complexes.json")
            },
            'solid_database': {
                'loaded': self.solid_db is not None,
                'solid_count': len(self.solid_db) if self.solid_db else 0,
                'path': str(self.database_dir / "solids.json")
            }
        }
        return info


# Global database manager instance
db_manager = DatabaseManager() 
 
