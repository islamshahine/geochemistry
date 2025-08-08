#!/usr/bin/env python3
"""
Precipitation Engine for Mineral Calculations
==========================================

This engine handles all precipitation-related calculations including:
- Mineral saturation indices
- Precipitation/dissolution calculations
- Solid phase equilibria
"""

import math
import logging
from typing import Dict, List, Any, Optional
from functools import wraps
import time

logger = logging.getLogger(__name__)


def performance_timer(func_name: str):
    """Performance timer decorator."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.debug(f"{func_name} executed in {execution_time:.4f} seconds")
            return result
        return wrapper
    return decorator


class PrecipitationEngine:
    """Engine for handling all precipitation-related calculations."""
    
    def __init__(self):
        """Initialize the precipitation engine."""
        logger.info("PrecipitationEngine initialized")
    
    @performance_timer("precipitation_calculation")
    def calculate_precipitation(self, free_ions: Dict[str, float], 
                              activity_coeffs: Dict[str, float], 
                              solids: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate precipitation for all solids.
        
        Args:
            free_ions: Dictionary of free ion concentrations
            activity_coeffs: Dictionary of activity coefficients
            solids: List of solid phase data
            
        Returns:
            Dictionary of precipitation results
        """
        try:
            precipitation_results = {}
            
            for solid_info in solids:
                # Extract solid information
                solid_name = self._get_solid_name(solid_info)
                logKsp = self._get_solubility_product(solid_info)
                ions = self._get_solid_ions(solid_info)
                
                if not solid_name or logKsp is None or not ions:
                    continue
                
                # Calculate ion activity product (IAP)
                iap = self._calculate_iap(free_ions, activity_coeffs, ions)
                
                # Calculate saturation index (SI)
                si = math.log10(iap / (10 ** logKsp))
                
                # Determine precipitation status
                if si > 0:
                    status = "supersaturated"
                    precipitation_amount = self._calculate_precipitation_amount(iap, logKsp, ions)
                elif si < -1:
                    status = "undersaturated"
                    precipitation_amount = 0.0
                else:
                    status = "near_equilibrium"
                    precipitation_amount = 0.0
                
                precipitation_results[solid_name] = {
                    'saturation_index': si,
                    'status': status,
                    'precipitation_amount': precipitation_amount,
                    'logKsp': logKsp,
                    'iap': iap
                }
            
            logger.info(f"Calculated precipitation for {len(solids)} solids")
            return precipitation_results
            
        except Exception as e:
            logger.error(f"Error calculating precipitation: {e}")
            return {}
    
    def _get_solid_name(self, solid_info: Dict[str, Any]) -> str:
        """Extract solid name from solid info."""
        for key in ['name', 'solid', 'product']:
            if key in solid_info:
                return str(solid_info[key])
        return "Unknown"
    
    def _get_solubility_product(self, solid_info: Dict[str, Any]) -> Optional[float]:
        """Extract solubility product from solid info."""
        for key in ['logKsp', 'log_ksp', 'logK_25C']:
            if key in solid_info:
                try:
                    return float(solid_info[key])
                except (ValueError, TypeError):
                    continue
        return None
    
    def _get_solid_ions(self, solid_info: Dict[str, Any]) -> Dict[str, int]:
        """Extract ions and stoichiometry from solid info."""
        ions = {}
        
        # Try different possible keys
        for key in ['reactants', 'ions', 'components', 'stoichiometry']:
            if key in solid_info:
                stoichiometry = solid_info[key]
                if isinstance(stoichiometry, dict):
                    ions.update(stoichiometry)
                elif isinstance(stoichiometry, list):
                    # Handle list format if needed
                    for item in stoichiometry:
                        if isinstance(item, dict):
                            ions.update(item)
                break
        
        return ions
    
    def _calculate_iap(self, free_ions: Dict[str, float], 
                      activity_coeffs: Dict[str, float], 
                      ions: Dict[str, int]) -> float:
        """Calculate ion activity product (IAP)."""
        try:
            iap = 1.0
            
            for ion, stoichiometry in ions.items():
                if ion in free_ions and ion in activity_coeffs:
                    activity = free_ions[ion] * activity_coeffs[ion]
                    iap *= activity ** stoichiometry
                else:
                    # If ion not found, use default values
                    iap *= (1e-6) ** stoichiometry
            
            return iap
            
        except Exception as e:
            logger.error(f"Error calculating IAP: {e}")
            return 1e-30
    
    def _calculate_precipitation_amount(self, iap: float, logKsp: float, 
                                     ions: Dict[str, int]) -> float:
        """Calculate precipitation amount."""
        try:
            # Simplified precipitation calculation
            # In practice, this would be more complex
            if iap > (10 ** logKsp):
                # Calculate excess amount
                excess_factor = iap / (10 ** logKsp)
                precipitation_amount = 0.1 * (excess_factor - 1.0)  # Simplified
                return max(precipitation_amount, 0.0)
            else:
                return 0.0
                
        except Exception as e:
            logger.error(f"Error calculating precipitation amount: {e}")
            return 0.0
    
    def calculate_saturation_indices(self, free_ions: Dict[str, float], 
                                   activity_coeffs: Dict[str, float], 
                                   solids: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate saturation indices for all solids."""
        try:
            saturation_indices = {}
            
            for solid_info in solids:
                solid_name = self._get_solid_name(solid_info)
                logKsp = self._get_solubility_product(solid_info)
                ions = self._get_solid_ions(solid_info)
                
                if not solid_name or logKsp is None or not ions:
                    continue
                
                iap = self._calculate_iap(free_ions, activity_coeffs, ions)
                si = math.log10(iap / (10 ** logKsp))
                saturation_indices[solid_name] = si
            
            return saturation_indices
            
        except Exception as e:
            logger.error(f"Error calculating saturation indices: {e}")
            return {}
    
    def identify_precipitating_solids(self, saturation_indices: Dict[str, float], 
                                    threshold: float = 0.0) -> List[str]:
        """Identify solids that are likely to precipitate."""
        try:
            precipitating = []
            
            for solid_name, si in saturation_indices.items():
                if si > threshold:
                    precipitating.append(solid_name)
            
            return precipitating
            
        except Exception as e:
            logger.error(f"Error identifying precipitating solids: {e}")
            return []
    
    def calculate_mineral_equilibria(self, free_ions: Dict[str, float], 
                                   activity_coeffs: Dict[str, float], 
                                   solids: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate mineral equilibria."""
        try:
            equilibria = {}
            
            for solid_info in solids:
                solid_name = self._get_solid_name(solid_info)
                logKsp = self._get_solubility_product(solid_info)
                ions = self._get_solid_ions(solid_info)
                
                if not solid_name or logKsp is None or not ions:
                    continue
                
                iap = self._calculate_iap(free_ions, activity_coeffs, ions)
                si = math.log10(iap / (10 ** logKsp))
                
                equilibria[solid_name] = {
                    'logKsp': logKsp,
                    'iap': iap,
                    'saturation_index': si,
                    'equilibrium_constant': 10 ** logKsp,
                    'ion_product': iap
                }
            
            return equilibria
            
        except Exception as e:
            logger.error(f"Error calculating mineral equilibria: {e}")
            return {} 



 
