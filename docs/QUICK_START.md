# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### **1. Install Dependencies**
```bash
pip install -r requirements.txt
```

### **2. Run the Application**
```bash
python src/main_window.py
```

### **3. Basic Usage**

#### **Step 1: Configure Water Quality**
- Go to **"Water Quality"** tab
- Set **Temperature**: 25°C
- Set **pH**: 7.0
- Set **TDS**: 500 mg/L (optional)

#### **Step 2: Enter Cations**
- Go to **"Major Cations"** tab
- Enter concentrations in **mg/L** column:
  - **Na+**: 6.3 mg/L
  - **Ca++**: 15.0 mg/L
  - **Mg++**: 4.1 mg/L
  - **K+**: 2.3 mg/L

#### **Step 3: Enter Anions**
- Go to **"Anions"** tab
- Enter concentrations in **mg/L** column:
  - **Cl-**: 5.7 mg/L
  - **SO4--**: 11.0 mg/L
  - **HCO3-**: 58.0 mg/L

#### **Step 4: Run Calculation**
- Click **"Run Speciation"** button
- Wait for calculation to complete
- View results in **"Results"** tab

### **4. Interpret Results**

#### **Speciation Tab**
- Shows individual species concentrations
- **H+** and **OH-** from pH calculation
- **Free ions** and **complexed species**

#### **Complexes Tab**
- **Metal-ligand complexes** formed
- **Concentrations** and **formation reactions**
- **Activity coefficients** and **stability constants**

#### **Precipitation Tab**
- **Mineral saturation indices** (SI)
- **Ksp values** and **IAP calculations**
- **Precipitation status** (Under/Over-saturated)

#### **Redox Tab**
- **Overall system Eh/ORP**
- **Redox couples** and **potentials**
- **Oxidizing/Reducing conditions**

#### **Charge Balance Tab**
- **Total cations** vs **total anions**
- **Charge balance percentage**
- **Electrical neutrality verification**

## 🎯 Pro Tips

### **Input Best Practices**
1. **Start with pH**: Always set pH first
2. **Use mg/L**: Enter concentrations in mg/L (conversions are automatic)
3. **Check Charge Balance**: Aim for <5% difference
4. **Include Major Ions**: Na+, Ca++, Mg++, K+, Cl-, SO4--, HCO3-

### **Common Issues**
- **"No Results"**: Check that you've entered some concentrations
- **"Charge Imbalance"**: Add missing ions to balance charge
- **"Calculation Error"**: Check for invalid input values

### **Advanced Features**
- **Export Results**: Use "Save Input" to save configurations
- **Plot Data**: Use "Plot Results" for visualizations
- **Load Configurations**: Use "Load Input" to restore saved setups

## 📊 Example Configuration

### **Fresh Water Example**
```
Water Quality:
- Temperature: 25°C
- pH: 7.0
- TDS: 150 mg/L

Major Cations (mg/L):
- Na+: 6.3
- Ca++: 15.0
- Mg++: 4.1
- K+: 2.3

Anions (mg/L):
- Cl-: 5.7
- SO4--: 11.0
- HCO3-: 58.0
```

### **Expected Results**
```
Speciation:
- H+: 1.00e-07 mol/L
- OH-: 1.00e-07 mol/L
- Ca++: 3.75e-04 mol/L
- HCO3-: 9.51e-04 mol/L

Complexes:
- CaHCO3+: 2.34e-05 mol/L
- CaSO4: 1.23e-05 mol/L

Precipitation:
- Calcite: SI = 0.85 (Under-saturated)
- Gypsum: SI = -0.23 (Under-saturated)

Redox:
- Overall System: Eh = -0.414 V
- Status: Near Neutral
```

## 🔧 Troubleshooting

### **Installation Issues**
```bash
# If PySide6 fails to install
pip install --upgrade pip
pip install PySide6 --force-reinstall

# If matplotlib issues
pip install matplotlib --upgrade
```

### **Runtime Issues**
- **"Module not found"**: Check that all files are in `src/` directory
- **"Import error"**: Ensure all dependencies are installed
- **"GUI not starting"**: Check Python version (3.8+ required)

### **Calculation Issues**
- **"No speciation results"**: Check input concentrations
- **"Division by zero"**: Check for zero concentrations
- **"Memory error"**: Reduce number of species or restart

## 📞 Support

For issues or questions:
1. Check the main README.md for detailed documentation
2. Review the example configurations in `examples/`
3. Run the test suite: `python -m pytest tests/`

---

**Happy Calculating! 🧪⚗️**
 