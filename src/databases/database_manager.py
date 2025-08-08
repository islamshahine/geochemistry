# =============================================================================
# DATABASE MANAGER
# =============================================================================
# Unified database access and management for geochemical data

import json
import os
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class GeochemicalDatabaseManager:
    """
    Unified database manager for geochemical data.
    
    This class provides centralized access to all geochemical databases including:
    - Species data
    - Complex formation constants
    - Mineral solubility products
    - Activity model parameters
    
    Features:
    - Cached database loading for performance
    - Data validation and integrity checks
    - Unified search and retrieval methods
    - Error handling and logging
    """
    
    def __init__(self, database_path: Optional[str] = None):
        """
        Initialize the database manager.
        
        Args:
            database_path: Path to the databases directory. If None, uses default location.
        """
        if database_path is None:
            # Get the directory where this file is located
            current_dir = Path(__file__).parent
            self.database_path = current_dir
        else:
            self.database_path = Path(database_path)
            
        # Initialize cache for loaded databases
        self._cache = {}
        self._validation_schema = None
        
        # Database file mappings
        self.database_files = {
            'complexes': 'complexes.json',
            'solids': 'solids.json', 
            'species': 'species_db.json',
            'pkas': 'pKas.json',
            'sit_parameters': 'sit_parameters.json',
            'pitzer_parameters': 'pitzer_parameters.json',
            'bromley_parameters': 'bromley_parameters.json',
            'b_dot_parameters': 'b_dot_parameters.json'
        }
        
        logger.info(f"Database manager initialized with path: {self.database_path}")
    
    def load_database(self, database_name: str, use_cache: bool = True) -> Dict[str, Any]:
        """
        Load a specific database from JSON file.
        
        Args:
            database_name: Name of the database to load
            use_cache: Whether to use cached version if available
            
        Returns:
            Dictionary containing the database data
            
        Raises:
            FileNotFoundError: If database file doesn't exist
            json.JSONDecodeError: If database file is invalid JSON
        """
        if use_cache and database_name in self._cache:
            logger.debug(f"Returning cached database: {database_name}")
            return self._cache[database_name]
        
        if database_name not in self.database_files:
            raise ValueError(f"Unknown database: {database_name}. Available: {list(self.database_files.keys())}")
        
        file_path = self.database_path / self.database_files[database_name]
        
        if not file_path.exists():
            raise FileNotFoundError(f"Database file not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Cache the loaded data
            if use_cache:
                self._cache[database_name] = data
            
            logger.info(f"Successfully loaded database: {database_name} ({len(data)} records)")
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in database file: {file_path}")
            raise json.JSONDecodeError(f"Invalid JSON in {database_name}: {e}", e.doc, e.pos)
        except Exception as e:
            logger.error(f"Error loading database {database_name}: {e}")
            raise
    
    def get_species_data(self, species_name: str = None) -> Union[Dict[str, Any], Dict[str, Any]]:
        """
        Get species data from the species database.

        Args:
            species_name: Specific species name to retrieve. If None, returns all species.

        Returns:
            Species data dictionary or all species dictionary
        """
        species_db = self.load_database('species')

        if species_name is None:
            return species_db

        # Search for species by name (species_db is a dict with species names as keys)
        if species_name in species_db:
            return species_db[species_name]

        logger.warning(f"Species not found: {species_name}")
        return {}
    
    def get_complex_data(self, complex_name: str = None) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Get complex formation data from the complexes database.
        
        Args:
            complex_name: Specific complex name to retrieve. If None, returns all complexes.
            
        Returns:
            Complex data dictionary or list of all complexes
        """
        complexes_db = self.load_database('complexes')
        
        if complex_name is None:
            return complexes_db
        
        # Search for complex by product name
        for complex_data in complexes_db:
            if complex_data.get('product') == complex_name:
                return complex_data
        
        logger.warning(f"Complex not found: {complex_name}")
        return {}
    
    def get_solid_data(self, solid_name: str = None) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Get mineral/solid data from the solids database.
        
        Args:
            solid_name: Specific solid name to retrieve. If None, returns all solids.
            
        Returns:
            Solid data dictionary or list of all solids
        """
        solids_db = self.load_database('solids')
        
        if solid_name is None:
            return solids_db
        
        # Search for solid by product name
        for solid_data in solids_db:
            if solid_data.get('product') == solid_name:
                return solid_data
        
        logger.warning(f"Solid not found: {solid_name}")
        return {}
    
    def get_pka_data(self, acid_name: str = None) -> Union[Dict[str, Any], Dict[str, Any]]:
        """
        Get pKa data from the pKa database.
        
        Args:
            acid_name: Specific acid name to retrieve. If None, returns all acids.
            
        Returns:
            pKa data dictionary or all acids dictionary
        """
        pkas_db = self.load_database('pkas')
        
        if acid_name is None:
            return pkas_db
        
        # Search for acid by name (pkas_db is a dict with acid names as keys)
        if acid_name in pkas_db:
            return pkas_db[acid_name]
        
        logger.warning(f"Acid not found: {acid_name}")
        return {}
    
    def get_activity_model_parameters(self, model_name: str) -> Dict[str, Any]:
        """
        Get activity model parameters.
        
        Args:
            model_name: Name of the activity model (sit, pitzer, bromley, b_dot)
            
        Returns:
            Activity model parameters dictionary
        """
        model_file_map = {
            'sit': 'sit_parameters',
            'pitzer': 'pitzer_parameters', 
            'bromley': 'bromley_parameters',
            'b_dot': 'b_dot_parameters'
        }
        
        if model_name not in model_file_map:
            raise ValueError(f"Unknown activity model: {model_name}. Available: {list(model_file_map.keys())}")
        
        return self.load_database(model_file_map[model_name])
    
    def search_species(self, search_term: str, search_type: str = 'name') -> List[Dict[str, Any]]:
        """
        Search for species by various criteria.
        
        Args:
            search_term: Term to search for
            search_type: Type of search ('name', 'formula', 'contains')
            
        Returns:
            List of matching species
        """
        species_db = self.load_database('species')
        results = []
        
        for species_name, species_data in species_db.items():
            if search_type == 'name':
                if species_name.lower() == search_term.lower():
                    results.append({species_name: species_data})
            elif search_type == 'formula':
                if species_data.get('formula', '').lower() == search_term.lower():
                    results.append({species_name: species_data})
            elif search_type == 'contains':
                if (search_term.lower() in species_name.lower() or 
                    search_term.lower() in species_data.get('formula', '').lower()):
                    results.append({species_name: species_data})
        
        logger.info(f"Found {len(results)} species matching '{search_term}' ({search_type})")
        return results
    
    def search_acids(self, search_term: str, search_type: str = 'name') -> List[Dict[str, Any]]:
        """
        Search for acids by various criteria.
        
        Args:
            search_term: Term to search for
            search_type: Type of search ('name', 'formula', 'contains')
            
        Returns:
            List of matching acids
        """
        pkas_db = self.load_database('pkas')
        results = []
        
        for acid_name, acid_data in pkas_db.items():
            if search_type == 'name':
                if acid_name.lower() == search_term.lower():
                    results.append({acid_name: acid_data})
            elif search_type == 'formula':
                if acid_data.get('formula', '').lower() == search_term.lower():
                    results.append({acid_name: acid_data})
            elif search_type == 'contains':
                if (search_term.lower() in acid_name.lower() or 
                    search_term.lower() in acid_data.get('formula', '').lower()):
                    results.append({acid_name: acid_data})
        
        logger.info(f"Found {len(results)} acids matching '{search_term}' ({search_type})")
        return results
    
    def get_complexes_by_metal(self, metal: str) -> List[Dict[str, Any]]:
        """
        Get all complexes containing a specific metal.
        
        Args:
            metal: Metal symbol (e.g., 'Fe', 'Ca', 'Al')
            
        Returns:
            List of complexes containing the metal
        """
        complexes_db = self.load_database('complexes')
        results = []
        
        for complex_data in complexes_db:
            reactants = complex_data.get('reactants', {})
            if any(reactant.startswith(metal) for reactant in reactants.keys()):
                results.append(complex_data)
        
        logger.info(f"Found {len(results)} complexes containing metal: {metal}")
        return results
    
    def get_solids_by_cation(self, cation: str) -> List[Dict[str, Any]]:
        """
        Get all solids containing a specific cation.
        
        Args:
            cation: Cation symbol (e.g., 'Ca++', 'Fe++', 'Al+++')
            
        Returns:
            List of solids containing the cation
        """
        solids_db = self.load_database('solids')
        results = []
        
        for solid_data in solids_db:
            reactants = solid_data.get('reactants', {})
            if cation in reactants:
                results.append(solid_data)
        
        logger.info(f"Found {len(results)} solids containing cation: {cation}")
        return results
    
    def validate_database_integrity(self) -> Dict[str, Any]:
        """
        Validate the integrity of all databases.
        
        Returns:
            Dictionary with validation results
        """
        validation_results = {
            'status': 'success',
            'errors': [],
            'warnings': [],
            'database_stats': {}
        }
        
        try:
            for db_name in self.database_files.keys():
                try:
                    data = self.load_database(db_name, use_cache=False)
                    validation_results['database_stats'][db_name] = {
                        'records': len(data),
                        'status': 'valid'
                    }
                except Exception as e:
                    validation_results['errors'].append(f"Database {db_name}: {str(e)}")
                    validation_results['status'] = 'error'
            
            # Check for common data issues
            self._check_data_consistency(validation_results)
            
        except Exception as e:
            validation_results['errors'].append(f"Validation failed: {str(e)}")
            validation_results['status'] = 'error'
        
        logger.info(f"Database validation completed: {validation_results['status']}")
        return validation_results
    
    def _check_data_consistency(self, validation_results: Dict[str, Any]) -> None:
        """
        Check for data consistency issues across databases.
        
        Args:
            validation_results: Validation results dictionary to update
        """
        # Check for species that appear in complexes but not in species database
        species_db = self.load_database('species')
        complexes_db = self.load_database('complexes')
        
        species_names = {s.get('name', '') for s in species_db}
        species_formulas = {s.get('formula', '') for s in species_db}
        
        for complex_data in complexes_db:
            reactants = complex_data.get('reactants', {})
            for reactant in reactants.keys():
                if reactant not in species_names and reactant not in species_formulas:
                    validation_results['warnings'].append(
                        f"Reactant '{reactant}' in complex '{complex_data.get('product')}' not found in species database"
                    )
    
    def clear_cache(self) -> None:
        """Clear the database cache."""
        self._cache.clear()
        logger.info("Database cache cleared")
    
    def get_database_info(self) -> Dict[str, Any]:
        """
        Get information about all databases.
        
        Returns:
            Dictionary with database information
        """
        info = {
            'database_path': str(self.database_path),
            'available_databases': list(self.database_files.keys()),
            'cache_status': {
                'cached_databases': list(self._cache.keys()),
                'cache_size': len(self._cache)
            },
            'file_sizes': {}
        }
        
        for db_name, filename in self.database_files.items():
            file_path = self.database_path / filename
            if file_path.exists():
                info['file_sizes'][db_name] = file_path.stat().st_size
        
        return info

# Global database manager instance
_db_manager = None

def get_database_manager() -> GeochemicalDatabaseManager:
    """
    Get the global database manager instance.
    
    Returns:
        GeochemicalDatabaseManager instance
    """
    global _db_manager
    if _db_manager is None:
        _db_manager = GeochemicalDatabaseManager()
    return _db_manager

def load_database(db_name: str) -> Dict[str, Any]:
    """
    Convenience function to load a database.
    
    Args:
        db_name: Name of the database to load
        
    Returns:
        Database data
    """
    return get_database_manager().load_database(db_name)

def get_species_data(species_name: str = None) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Convenience function to get species data.
    
    Args:
        species_name: Specific species name or None for all
        
    Returns:
        Species data
    """
    return get_database_manager().get_species_data(species_name)

def get_complex_data(complex_name: str = None) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Convenience function to get complex data.
    
    Args:
        complex_name: Specific complex name or None for all
        
    Returns:
        Complex data
    """
    return get_database_manager().get_complex_data(complex_name)

def get_solid_data(solid_name: str = None) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Convenience function to get solid data.
    
    Args:
        solid_name: Specific solid name or None for all
        
    Returns:
        Solid data
    """
    return get_database_manager().get_solid_data(solid_name)

def get_pka_data(acid_name: str = None) -> Union[Dict[str, Any], Dict[str, Any]]:
    """
    Convenience function to get pKa data.
    
    Args:
        acid_name: Specific acid name or None for all
        
    Returns:
        pKa data
    """
    return get_database_manager().get_pka_data(acid_name) 
 