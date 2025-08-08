#!/usr/bin/env python3
"""
Database Optimizer for Engine V3
Enhanced database system with better caching, validation, and performance optimizations.
"""

import sys
import os
import time
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from collections import OrderedDict

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from databases.database_manager import GeochemicalDatabaseManager

class DatabaseOptimizer:
    """Enhanced database optimizer with advanced caching and validation."""
    
    def __init__(self, database_manager: Optional[GeochemicalDatabaseManager] = None):
        """Initialize the database optimizer."""
        self.db_manager = database_manager or GeochemicalDatabaseManager()
        
        # Enhanced cache with metadata
        self.enhanced_cache = {}
        self.cache_metadata = {
            'total_queries': 0,
            'cache_hits': 0,
            'cache_misses': 0,
            'validation_errors': 0,
            'performance_metrics': {}
        }
        
        # Validation cache
        self.validation_cache = {}
        
        # Performance tracking
        self.query_times = {}
        self.database_stats = {}
        
        # Initialize optimization
        self.initialize_optimization()
    
    def initialize_optimization(self):
        """Initialize database optimization."""
        print("🔧 Initializing Database Optimizer...")
        
        # Pre-load critical databases
        self.preload_critical_databases()
        
        # Validate database integrity
        self.validate_database_integrity()
        
        # Build performance metrics
        self.build_performance_metrics()
        
        print("✅ Database Optimizer initialized successfully")
    
    def preload_critical_databases(self):
        """Pre-load critical databases for faster access."""
        critical_dbs = ['species', 'complexes', 'solids']
        
        for db_name in critical_dbs:
            try:
                start_time = time.time()
                data = self.db_manager.load_database(db_name, use_cache=True)
                load_time = time.time() - start_time
                
                # Store with metadata
                self.enhanced_cache[db_name] = {
                    'data': data,
                    'load_time': load_time,
                    'size': len(data),
                    'checksum': self.calculate_checksum(data)
                }
                
                print(f"   ✅ Pre-loaded {db_name}: {len(data)} records in {load_time:.3f}s")
                
            except Exception as e:
                print(f"   ⚠️  Failed to pre-load {db_name}: {e}")
    
    def validate_database_integrity(self):
        """Validate database integrity and consistency."""
        print("\n🔍 Validating Database Integrity...")
        
        validation_results = {
            'species_validation': self.validate_species_database(),
            'complexes_validation': self.validate_complexes_database(),
            'solids_validation': self.validate_solids_database(),
            'cross_references': self.validate_cross_references()
        }
        
        # Store validation results
        self.validation_cache = validation_results
        
        # Report results
        total_errors = sum(len(errors) for errors in validation_results.values())
        if total_errors == 0:
            print("   ✅ All databases validated successfully")
        else:
            print(f"   ⚠️  Found {total_errors} validation issues")
        
        return validation_results
    
    def validate_species_database(self) -> List[str]:
        """Validate species database integrity."""
        errors = []
        
        try:
            species_data = self.db_manager.get_species_data()
            
            for species_name, species_info in species_data.items():
                # Check required fields
                required_fields = ['charge', 'molar_mass']
                for field in required_fields:
                    if field not in species_info:
                        errors.append(f"Species {species_name} missing {field}")
                
                # Validate charge values
                if 'charge' in species_info:
                    charge = species_info['charge']
                    if not isinstance(charge, (int, float)):
                        errors.append(f"Species {species_name} has invalid charge: {charge}")
                
                # Validate molar mass
                if 'molar_mass' in species_info:
                    molar_mass = species_info['molar_mass']
                    if not isinstance(molar_mass, (int, float)) or molar_mass <= 0:
                        errors.append(f"Species {species_name} has invalid molar mass: {molar_mass}")
            
        except Exception as e:
            errors.append(f"Species database validation error: {e}")
        
        return errors
    
    def validate_complexes_database(self) -> List[str]:
        """Validate complexes database integrity."""
        errors = []
        
        try:
            complexes_data = self.db_manager.get_complex_data()
            
            for complex_name, complex_info in complexes_data.items():
                # Check required fields
                if 'reactants' not in complex_info:
                    errors.append(f"Complex {complex_name} missing reactants")
                
                if 'logK' not in complex_info:
                    errors.append(f"Complex {complex_name} missing logK")
                
                # Validate reactants
                if 'reactants' in complex_info:
                    reactants = complex_info['reactants']
                    if not isinstance(reactants, dict):
                        errors.append(f"Complex {complex_name} has invalid reactants format")
            
        except Exception as e:
            errors.append(f"Complexes database validation error: {e}")
        
        return errors
    
    def validate_solids_database(self) -> List[str]:
        """Validate solids database integrity."""
        errors = []
        
        try:
            solids_data = self.db_manager.get_solid_data()
            
            for solid_name, solid_info in solids_data.items():
                # Check required fields
                if 'solubility_product' not in solid_info:
                    errors.append(f"Solid {solid_name} missing solubility_product")
                
                # Validate solubility product
                if 'solubility_product' in solid_info:
                    logKsp = solid_info['solubility_product']
                    if not isinstance(logKsp, (int, float)):
                        errors.append(f"Solid {solid_name} has invalid solubility product: {logKsp}")
            
        except Exception as e:
            errors.append(f"Solids database validation error: {e}")
        
        return errors
    
    def validate_cross_references(self) -> List[str]:
        """Validate cross-references between databases."""
        errors = []
        
        try:
            # Get all databases
            species_data = self.db_manager.get_species_data()
            complexes_data = self.db_manager.get_complex_data()
            solids_data = self.db_manager.get_solid_data()
            
            # Check species references in complexes
            species_names = set(species_data.keys())
            for complex_name, complex_info in complexes_data.items():
                if 'reactants' in complex_info:
                    for reactant in complex_info['reactants'].keys():
                        if reactant not in species_names:
                            errors.append(f"Complex {complex_name} references unknown species: {reactant}")
            
            # Check species references in solids
            for solid_name, solid_info in solids_data.items():
                if 'constituents' in solid_info:
                    for constituent in solid_info['constituents'].keys():
                        if constituent not in species_names:
                            errors.append(f"Solid {solid_name} references unknown species: {constituent}")
            
        except Exception as e:
            errors.append(f"Cross-reference validation error: {e}")
        
        return errors
    
    def build_performance_metrics(self):
        """Build comprehensive performance metrics."""
        print("\n📊 Building Performance Metrics...")
        
        # Database sizes
        self.database_stats = {}
        for db_name in ['species', 'complexes', 'solids']:
            try:
                data = self.db_manager.load_database(db_name, use_cache=True)
                self.database_stats[db_name] = {
                    'size': len(data),
                    'memory_usage': self.estimate_memory_usage(data)
                }
                print(f"   📈 {db_name}: {len(data)} records")
            except Exception as e:
                print(f"   ⚠️  Failed to get stats for {db_name}: {e}")
        
        # Query performance tracking
        self.query_times = {
            'species_queries': [],
            'complex_queries': [],
            'solid_queries': []
        }
    
    def estimate_memory_usage(self, data: Any) -> int:
        """Estimate memory usage of data structure."""
        try:
            return len(json.dumps(data, default=str))
        except:
            return 0
    
    def calculate_checksum(self, data: Any) -> str:
        """Calculate checksum for data validation."""
        try:
            data_str = json.dumps(data, sort_keys=True, default=str)
            return hashlib.md5(data_str.encode()).hexdigest()
        except:
            return ""
    
    def get_optimized_species_data(self, species_name: str = None) -> Union[Dict[str, Any], Dict[str, Any]]:
        """Get species data with optimization."""
        start_time = time.time()
        
        # Check enhanced cache first
        if 'species' in self.enhanced_cache:
            data = self.enhanced_cache['species']['data']
            if species_name:
                result = data.get(species_name, {})
            else:
                result = data
            
            query_time = time.time() - start_time
            self.record_query_time('species_queries', query_time)
            
            self.cache_metadata['total_queries'] += 1
            self.cache_metadata['cache_hits'] += 1
            
            return result
        
        # Fallback to database manager
        result = self.db_manager.get_species_data(species_name)
        
        query_time = time.time() - start_time
        self.record_query_time('species_queries', query_time)
        
        self.cache_metadata['total_queries'] += 1
        self.cache_metadata['cache_misses'] += 1
        
        return result
    
    def get_optimized_complex_data(self, complex_name: str = None) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """Get complex data with optimization."""
        start_time = time.time()
        
        # Check enhanced cache first
        if 'complexes' in self.enhanced_cache:
            data = self.enhanced_cache['complexes']['data']
            if complex_name:
                # Search for complex in list
                result = {}
                for complex_info in data:
                    if complex_info.get('product') == complex_name:
                        result = complex_info
                        break
            else:
                result = data
            
            query_time = time.time() - start_time
            self.record_query_time('complex_queries', query_time)
            
            self.cache_metadata['total_queries'] += 1
            self.cache_metadata['cache_hits'] += 1
            
            return result
        
        # Fallback to database manager
        result = self.db_manager.get_complex_data(complex_name)
        
        query_time = time.time() - start_time
        self.record_query_time('complex_queries', query_time)
        
        self.cache_metadata['total_queries'] += 1
        self.cache_metadata['cache_misses'] += 1
        
        return result
    
    def record_query_time(self, query_type: str, query_time: float):
        """Record query time for performance tracking."""
        if query_type not in self.query_times:
            self.query_times[query_type] = []
        
        self.query_times[query_type].append(query_time)
        
        # Keep only last 100 queries for performance tracking
        if len(self.query_times[query_type]) > 100:
            self.query_times[query_type] = self.query_times[query_type][-100:]
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get comprehensive performance metrics."""
        metrics = {
            'cache_metrics': self.cache_metadata.copy(),
            'database_stats': self.database_stats.copy(),
            'validation_results': self.validation_cache.copy(),
            'query_performance': {}
        }
        
        # Calculate query performance
        for query_type, times in self.query_times.items():
            if times:
                metrics['query_performance'][query_type] = {
                    'avg_time': sum(times) / len(times),
                    'min_time': min(times),
                    'max_time': max(times),
                    'total_queries': len(times)
                }
        
        # Calculate cache hit rate
        total_queries = self.cache_metadata['total_queries']
        if total_queries > 0:
            metrics['cache_metrics']['hit_rate'] = self.cache_metadata['cache_hits'] / total_queries
        else:
            metrics['cache_metrics']['hit_rate'] = 0.0
        
        return metrics
    
    def clear_cache(self):
        """Clear all caches."""
        self.enhanced_cache.clear()
        self.validation_cache.clear()
        self.query_times.clear()
        
        # Reset metadata
        self.cache_metadata = {
            'total_queries': 0,
            'cache_hits': 0,
            'cache_misses': 0,
            'validation_errors': 0,
            'performance_metrics': {}
        }
        
        print("🗑️  All caches cleared")
    
    def refresh_databases(self):
        """Refresh all databases and re-validate."""
        print("🔄 Refreshing databases...")
        
        # Clear caches
        self.clear_cache()
        
        # Re-initialize
        self.initialize_optimization()
        
        print("✅ Databases refreshed successfully")

def main():
    """Main function to test database optimizer."""
    print("🚀 Database Optimizer Test")
    print("=" * 40)
    
    # Initialize optimizer
    optimizer = DatabaseOptimizer()
    
    # Test optimized queries
    print("\n🧪 Testing Optimized Queries...")
    
    # Test species queries
    start_time = time.time()
    species_data = optimizer.get_optimized_species_data("Ca++")
    species_time = time.time() - start_time
    print(f"   ✅ Species query: {species_time:.3f}s")
    
    # Test complex queries
    start_time = time.time()
    complex_data = optimizer.get_optimized_complex_data("CaHCO3+")
    complex_time = time.time() - start_time
    print(f"   ✅ Complex query: {complex_time:.3f}s")
    
    # Show performance metrics
    print("\n📊 Performance Metrics:")
    metrics = optimizer.get_performance_metrics()
    
    print(f"   Cache hit rate: {metrics['cache_metrics']['hit_rate']:.2%}")
    print(f"   Total queries: {metrics['cache_metrics']['total_queries']}")
    print(f"   Cache hits: {metrics['cache_metrics']['cache_hits']}")
    print(f"   Cache misses: {metrics['cache_metrics']['cache_misses']}")
    
    # Show database stats
    print("\n📈 Database Statistics:")
    for db_name, stats in metrics['database_stats'].items():
        print(f"   {db_name}: {stats['size']} records")
    
    # Show validation results
    print("\n🔍 Validation Results:")
    total_errors = 0
    for validation_type, errors in metrics['validation_results'].items():
        error_count = len(errors)
        total_errors += error_count
        status = "✅" if error_count == 0 else "⚠️"
        print(f"   {status} {validation_type}: {error_count} errors")
    
    if total_errors == 0:
        print("   🎉 All databases validated successfully!")
    else:
        print(f"   ⚠️  Total validation errors: {total_errors}")
    
    print("\n✅ Database Optimizer test completed!")

if __name__ == "__main__":
    main() 