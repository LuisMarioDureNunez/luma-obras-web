#!/bin/bash
# Instalador de L.u.M.a App para escritorio

INSTALL_DIR="$HOME/LuMaApp"
DESKTOP_FILE="$HOME/.local/share/applications/luma-app.desktop"
ICON_PATH="$INSTALL_DIR/logo.jpeg"

echo "🏗️ Instalando L.u.M.a App..."

# Crear directorio
mkdir -p "$INSTALL_DIR"

# Copiar archivos
cp -r . "$INSTALL_DIR/"

# Copiar logo
cp static/images/logo.jpeg "$ICON_PATH" 2>/dev/null || cp static/images/logo1.png "$ICON_PATH"

# Crear script de inicio
cat > "$INSTALL_DIR/iniciar.sh" << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
source lumaproject_venv/bin/activate 2>/dev/null || python3 -m venv lumaproject_venv && source lumaproject_venv/bin/activate
pip install -q -r requirements.txt
python manage.py migrate --noinput
python manage.py runserver 0.0.0.0:8000 &
sleep 3
xdg-open http://localhost:8000
EOF

chmod +x "$INSTALL_DIR/iniciar.sh"

# Crear acceso directo
mkdir -p "$(dirname "$DESKTOP_FILE")"
cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=L.u.M.a App
Comment=Sistema de Gestión de Obras Civiles
Exec=bash $INSTALL_DIR/iniciar.sh
Icon=$ICON_PATH
Terminal=false
Categories=Office;Development;
StartupNotify=true
EOF

chmod +x "$DESKTOP_FILE"

# Crear en escritorio también
cp "$DESKTOP_FILE" "$HOME/Desktop/luma-app.desktop" 2>/dev/null
chmod +x "$HOME/Desktop/luma-app.desktop" 2>/dev/null

echo "✅ L.u.M.a App instalada!"
echo "📱 Busca 'L.u.M.a App' en tu menú de aplicaciones"
echo "🖥️ O haz doble clic en el icono del escritorio"
