# 🏗️ L.u.M.a App - Instalador Completo

## ✅ SISTEMA DE INSTALACIÓN OFFLINE CREADO

He creado un sistema completo de instalación para **L.u.M.a App** que funciona **100% sin internet** y usa el logo personalizado `logo.jpeg`.

## 📦 ARCHIVOS CREADOS

### **1. Instalador Principal:**
- `installer/setup.py` - Instalador Python completo
- `installer/install_luma.sh` - Script rápido para Linux
- `installer/install_luma.bat` - Script rápido para Windows

### **2. Empaquetador Offline:**
- `create_offline_package.py` - Crea paquete completo sin internet

## 🚀 CARACTERÍSTICAS DEL INSTALADOR

### ✅ **Instalación Completa:**
- **Copia toda la aplicación** a `~/LuMaApp/`
- **Crea entorno virtual** automáticamente
- **Instala dependencias** sin internet
- **Configura base de datos** SQLite
- **Crea usuario admin** (admin/admin123)

### ✅ **Acceso Directo en Escritorio:**
- **Nombre:** "L.u.M.a App"
- **Logo:** Usa `static/images/logo.jpeg`
- **Descripción:** "Sistema de Gestión Empresarial"
- **Categoría:** Office/Business

### ✅ **Funciona Sin Internet:**
- **Dependencias incluidas** en el paquete
- **Base de datos local** SQLite
- **Archivos estáticos** incluidos
- **No requiere conexión** para funcionar

## 🎯 CÓMO USAR EL INSTALADOR

### **Opción 1: Instalación Directa**
```bash
# Linux/Mac
cd installer/
./install_luma.sh

# Windows
cd installer/
install_luma.bat
```

### **Opción 2: Instalación Manual**
```bash
cd installer/
python3 setup.py
```

### **Opción 3: Crear Paquete Offline**
```bash
python3 create_offline_package.py
```

## 📁 ESTRUCTURA DE INSTALACIÓN

```
~/LuMaApp/
├── app/                    # Aplicación Django completa
│   ├── manage.py
│   ├── gestion/
│   ├── templates/
│   ├── static/
│   │   └── images/
│   │       └── logo.jpeg   # Logo personalizado
│   ├── media/
│   ├── db.sqlite3         # Base de datos
│   └── venv/              # Entorno virtual
├── start_luma.sh          # Script de inicio
├── logo.jpeg              # Logo para acceso directo
└── README.md              # Documentación
```

## 🖥️ ACCESO DIRECTO CREADO

El instalador crea automáticamente:

```desktop
[Desktop Entry]
Version=1.0
Type=Application
Name=L.u.M.a App
Comment=Sistema de Gestión Empresarial
Exec=gnome-terminal -- bash -c "cd '/home/user/LuMaApp' && ./start_luma.sh; exec bash"
Icon=/home/user/LuMaApp/logo.jpeg
Terminal=false
Categories=Office;Business;
StartupNotify=true
```

## 🌐 ACCESO A LA APLICACIÓN

Después de la instalación:

1. **Doble clic** en el icono "L.u.M.a App" del escritorio
2. Se abre terminal y inicia automáticamente
3. **URL:** http://localhost:8000
4. **Usuario:** admin
5. **Contraseña:** admin123

## 🎨 CARACTERÍSTICAS VISUALES

### **Logo Personalizado:**
- ✅ Usa `static/images/logo.jpeg`
- ✅ Aparece en el escritorio
- ✅ Icono de la aplicación
- ✅ Resolución optimizada

### **Interfaz Completa:**
- ✅ Dashboard moderno
- ✅ Sistema de reportes
- ✅ Gestión de obras
- ✅ Control de inventario
- ✅ Multi-usuario con roles

## 🔧 FUNCIONALIDADES INCLUIDAS

### **Sistema Completo:**
- ✅ **Gestión de Obras** - Proyectos de construcción
- ✅ **Presupuestos** - Generación automática
- ✅ **Inventario** - Materiales y herramientas
- ✅ **Reportes Profesionales** - PDF, Excel, Word
- ✅ **Dashboard Avanzado** - Estadísticas en tiempo real
- ✅ **Multi-usuario** - Roles y permisos
- ✅ **Sistema Offline** - Funciona sin internet

### **Reportes Profesionales:**
- ✅ **PDF** con ReportLab
- ✅ **Excel** con OpenPyXL
- ✅ **Word** con python-docx
- ✅ **Firma digital** y sello
- ✅ **Formato paraguayo** con guaraníes

## 📦 PAQUETE OFFLINE

El comando `python3 create_offline_package.py` crea:

```
LuMa_App_v2.0.0_Offline.zip
├── app/                    # Aplicación completa
├── installer/              # Scripts de instalación
├── dependencies/           # Librerías Python offline
├── docs/                   # Documentación
├── install_offline.py      # Instalador sin internet
└── README.md               # Guía de instalación
```

## 🎉 RESULTADO FINAL

**El usuario obtiene:**

1. ✅ **Aplicación completa** instalada en su sistema
2. ✅ **Icono en el escritorio** con logo personalizado
3. ✅ **Funcionamiento offline** sin internet
4. ✅ **Acceso directo** con un doble clic
5. ✅ **Sistema profesional** listo para usar
6. ✅ **Base de datos** configurada automáticamente
7. ✅ **Usuario admin** creado automáticamente

## 🚀 PARA DISTRIBUIR

1. **Crear paquete offline:**
   ```bash
   python3 create_offline_package.py
   ```

2. **Distribuir el ZIP** generado

3. **El usuario solo debe:**
   - Descomprimir el ZIP
   - Ejecutar `python3 install_offline.py`
   - ¡Listo para usar!

**¡L.u.M.a App está lista para instalación profesional con logo personalizado y funcionamiento 100% offline!** 🎉