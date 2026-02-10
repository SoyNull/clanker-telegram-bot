#!/bin/bash

echo "╔════════════════════════════════════════════╗"
echo "║    CLANKER BOT - DEPLOY TO RENDER         ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar git
if ! command -v git &> /dev/null; then
    echo -e "${RED}❌ Git no está instalado${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Git detectado${NC}"
echo ""

# Verificar si ya es un repo
if [ -d .git ]; then
    echo -e "${YELLOW}⚠️  Este directorio ya es un repositorio git${NC}"
    read -p "¿Quieres hacer commit y push de los cambios? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git add .
        git status
        echo ""
        read -p "Mensaje del commit: " commit_msg
        git commit -m "$commit_msg"
        git push
        echo -e "${GREEN}✅ Cambios pusheados a GitHub${NC}"
    fi
else
    # Inicializar nuevo repo
    echo "📦 Inicializando nuevo repositorio..."
    git init
    
    # Agregar archivos
    echo "📁 Agregando archivos..."
    git add clanker_render_bot.py
    git add requirements.txt
    git add runtime.txt
    git add Procfile
    git add render.yaml
    git add .gitignore
    git add RENDER_DEPLOYMENT.md
    git add README.md
    
    # Commit inicial
    echo "💾 Creando commit inicial..."
    git commit -m "Initial commit - Clanker Telegram Bot"
    
    # Configurar remote
    echo ""
    echo -e "${YELLOW}📝 Configura el repositorio remoto${NC}"
    echo "1. Ve a https://github.com/new"
    echo "2. Crea un nuevo repositorio (ej: clanker-bot)"
    echo "3. NO inicialices con README, .gitignore o license"
    echo ""
    read -p "URL del repositorio (https://github.com/usuario/repo.git): " repo_url
    
    git remote add origin "$repo_url"
    git branch -M main
    
    echo ""
    echo "🚀 Pusheando a GitHub..."
    git push -u origin main
    
    echo ""
    echo -e "${GREEN}✅ Código subido a GitHub exitosamente${NC}"
fi

echo ""
echo "╔════════════════════════════════════════════╗"
echo "║         PRÓXIMOS PASOS EN RENDER          ║"
echo "╚════════════════════════════════════════════╝"
echo ""
echo "1. Ve a https://dashboard.render.com"
echo "2. Click en 'New +' → 'Web Service'"
echo "3. Conecta tu repositorio de GitHub"
echo "4. Configura las variables de entorno:"
echo "   • TELEGRAM_BOT_TOKEN"
echo "   • TELEGRAM_CHAT_ID (⚠️ muy importante!)"
echo "   • MONITOR_INTERVAL (opcional, default: 30)"
echo "   • RISK_THRESHOLD (opcional, default: 60)"
echo ""
echo "5. Click en 'Create Web Service'"
echo ""
echo "📖 Lee RENDER_DEPLOYMENT.md para instrucciones detalladas"
echo ""
echo -e "${GREEN}🎉 ¡Listo para deployar!${NC}"
