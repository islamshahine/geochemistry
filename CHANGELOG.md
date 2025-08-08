# Changelog

All notable changes to the Enhanced Geochemical Engine project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- CSV export functionality for conductivity data
- Comprehensive physical properties display (viscosity, density, dielectric constant)
- Enhanced ppm CaCO3 conversion with correct formula
- Professional tree-like visualization for weak acid speciation
- H+ and OH- concentration integration in input tab
- Temperature-dependent pKw calculations
- Improved charge balance calculations
- Enhanced precipitation status display

### Fixed
- Corrected OH- concentration calculation formula
- Fixed ppm CaCO3 conversion in both directions
- Resolved GUI recursion issues in input tab
- Fixed naming discrepancies in species (H1S → HS-, H1SO4- → HSO4-)
- Corrected charge balance calculations
- Fixed precipitation calculations across all engines
- Resolved window geometry warnings

### Changed
- Improved GUI layout and organization
- Enhanced conductivity tab with streamlined display
- Updated summary tab with comprehensive results
- Refactored input tab with better alignment and styling
- Improved complexes tab with proper speciation grouping

### Removed
- Redundant debug files and test scripts
- Unnecessary archive and backup directories
- Duplicate GUI files
- Obsolete engine implementations

## [1.0.0] - 2024-01-XX

### Added
- Initial release of Enhanced Geochemical Engine
- Three unified geochemical engines (Working, Enhanced, Optimized)
- Comprehensive GUI with multiple tabs
- Weak acid speciation calculations
- Complexation and precipitation modeling
- Conductivity calculations with multiple models
- Activity coefficient calculations
- Mass balance and charge balance
- CSV export functionality
- Professional documentation

### Features
- **Input Tab**: User-friendly input interface with unit conversions
- **Results Tab**: Comprehensive calculation results display
- **Weak Acid Speciation Tab**: Tree-like visualization of acid speciation
- **Complexes Tab**: Detailed complexation results
- **Precipitation Tab**: Mineral saturation and precipitation analysis
- **Conductivity Tab**: Multi-model conductivity calculations with export
- **Summary Tab**: Consolidated results overview

### Technical Implementation
- PySide6-based GUI framework
- Modular engine architecture
- JSON-based database system
- Comprehensive error handling
- Multi-threaded calculations
- Professional styling and layout

---

## Version History

### Version 1.0.0
- **Release Date**: 2024-01-XX
- **Status**: Initial Release
- **Major Features**: Complete geochemical modeling suite with GUI

### Pre-release Development
- **Phase 1**: Core engine development and testing
- **Phase 2**: GUI implementation and integration
- **Phase 3**: Feature enhancement and bug fixes
- **Phase 4**: Documentation and cleanup

---

## Contributing

Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details on how to contribute to this project.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
