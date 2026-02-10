# 🤖 Clanker Token Monitor - Bot de Telegram

Bot automatizado para monitorear nuevos tokens lanzados en Clanker y enviar alertas a Telegram.

## 📋 Características

- ✅ Monitoreo en tiempo real de nuevos tokens en Clanker
- ✅ Alertas formateadas con toda la información relevante
- ✅ Sistema de risk scoring automático (0-100)
- ✅ Filtros configurables (balance, transacciones, risk)
- ✅ Enlaces directos a DexScreener, BaseScan y DexTools
- ✅ Persistencia de tokens ya vistos
- ✅ Manejo robusto de errores con auto-recovery
- ✅ Health checks y status endpoints
- ✅ Listo para Render.com (deployment gratuito 24/7)

## 🌐 Deployment en Render (Recomendado)

**¿Quieres el bot funcionando 24/7 en la nube gratis?**

👉 **[Lee la Guía Completa de Deployment](RENDER_DEPLOYMENT.md)**

### Deployment Rápido:

1. Sube el código a GitHub:
   ```bash
   chmod +x deploy.sh
   ./deploy.sh
   ```

2. Crea Web Service en [Render](https://dashboard.render.com):
   - New + → Web Service
   - Conecta tu repo de GitHub
   - Runtime: Python 3
   - Start command: `python clanker_render_bot.py`

3. Configura variables de entorno:
   - `TELEGRAM_BOT_TOKEN`: `8423015261:AAFgk1A2ZnbqioBl4W-sJNsB1kyIRyk4C70`
   - `TELEGRAM_CHAT_ID`: Tu Chat ID (obtén con @userinfobot)

4. ¡Deploy!

**📖 Ver [RENDER_DEPLOYMENT.md](RENDER_DEPLOYMENT.md) para instrucciones detalladas**

---

## 🚀 Instalación Local

### 1. Instalar Python 3.8+
```bash
python --version  # Verificar versión
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Configurar el bot

#### A. Obtener el Chat ID de tu grupo/canal

**Opción 1: Usando @userinfobot**
1. Agrega `@userinfobot` a tu grupo/canal
2. El bot te dará el Chat ID automáticamente
3. Copia el ID (para grupos privados será un número negativo como `-1001234567890`)

**Opción 2: Usando @raw_data_bot**
1. Agrega `@raw_data_bot` a tu grupo
2. Envía cualquier mensaje
3. Busca el campo `"chat":{"id":-1001234567890}`

**Opción 3: Manualmente**
1. Envía un mensaje a tu bot o grupo
2. Visita: `https://api.telegram.org/bot<TU_BOT_TOKEN>/getUpdates`
3. Busca el `chat_id` en el JSON

#### B. Editar el archivo Python

Abre `clanker_telegram_bot.py` y modifica estas líneas:

```python
# Línea ~280
CHAT_ID = "-1001234567890"  # ⚠️ REEMPLAZAR con tu Chat ID real
```

## 📊 Configuración del Bot

### Token de Telegram
Ya está configurado en el código:
```
Token: 8423015261:AAFgk1A2ZnbqioBl4W-sJNsB1kyIRyk4C70
```

### Intervalo de monitoreo
Por defecto revisa cada 30 segundos. Para cambiarlo:

```python
INTERVAL = 30  # Cambiar a los segundos que desees
```

## 🎯 Uso

### Ejecutar el bot
```bash
python clanker_telegram_bot.py
```

### Mensaje de prueba
El bot enviará automáticamente un mensaje de prueba al iniciar para verificar la conexión.

### Detener el bot
Presiona `Ctrl+C` para detener el bot de forma segura.

## 🔧 Integración con Clanker API

**⚠️ IMPORTANTE:** Debes implementar la conexión real con Clanker en la función `fetch_new_tokens()`.

### Opción 1: API REST (si existe)
```python
def fetch_new_tokens(self) -> List[Dict]:
    response = requests.get("https://api.clanker.world/tokens/recent")
    if response.status_code == 200:
        return response.json()
    return []
```

### Opción 2: GraphQL
```python
def fetch_new_tokens(self) -> List[Dict]:
    query = """
    query {
      recentTokens(limit: 10) {
        address
        name
        symbol
        creator
        creatorBalance
      }
    }
    """
    response = requests.post(
        "https://api.clanker.world/graphql",
        json={'query': query}
    )
    return response.json()['data']['recentTokens']
```

### Opción 3: Eventos On-Chain (Web3)
```python
from web3 import Web3

def fetch_new_tokens(self) -> List[Dict]:
    w3 = Web3(Web3.HTTPProvider('https://mainnet.base.org'))
    
    # Escuchar eventos de creación de tokens
    event_filter = contract.events.TokenCreated.create_filter(
        fromBlock='latest'
    )
    
    events = event_filter.get_new_entries()
    return [parse_event(e) for e in events]
```

### Opción 4: Scraping de Clanker Website
```python
import requests
from bs4 import BeautifulSoup

def fetch_new_tokens(self) -> List[Dict]:
    response = requests.get("https://clanker.world/recent")
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Parsear HTML según la estructura del sitio
    tokens = []
    # ... lógica de scraping
    return tokens
```

## 📁 Estructura de Archivos

### Para Render (Deployment en la nube):
- **`clanker_render_bot.py`** - Versión optimizada para Render con health checks ⭐
- **`render.yaml`** - Configuración de Render
- **`runtime.txt`** - Versión de Python
- **`Procfile`** - Comando de inicio
- **`RENDER_DEPLOYMENT.md`** - Guía completa de deployment

### Para uso local:
- **`clanker_bot_env.py`** - Versión con variables de entorno
- **`clanker_telegram_bot.py`** - Versión básica
- **`install.sh`** - Script de instalación automática

### Archivos comunes:
- **`requirements.txt`** - Dependencias Python
- **`.env.example`** - Plantilla de configuración
- **`.gitignore`** - Archivos ignorados por git
- **`README.md`** - Este archivo

---

## 📁 Estructura de Archivos

```
.
├── clanker_telegram_bot.py    # Script principal
├── requirements.txt            # Dependencias Python
├── config.json                 # Tokens vistos (se genera automáticamente)
└── README.md                   # Este archivo
```

## 🔔 Formato de las Alertas

Cada alerta incluye:
- 📍 Contract address
- 📛 Nombre y símbolo del token
- 👤 Información del creador (address, balance, transacciones)
- 📊 Detalles técnicos (deployments, template, platform)
- 🔵 Link a Twitter (si existe)
- 🔗 Enlaces a DexScreener y BaseScan
- ⚠️ Risk Score calculado automáticamente
- ⏰ Timestamp de detección

## 🛡️ Sistema de Risk Scoring

El bot calcula automáticamente un risk score (0-100) basado en:
- ✅ Número de transacciones del creador
- ✅ Balance del creador
- ✅ Si el creador compró tokens en el launch
- ✅ Número de deployments del creador

**Escala:**
- 🟢 0-30: Riesgo bajo
- 🟡 30-60: Riesgo medio
- 🔴 60-100: Riesgo alto

## 🔍 Búsqueda de Información Adicional

### Para investigar la API de Clanker:

1. **Documentación oficial:**
   - https://clanker.gitbook.io/clanker-documentation

2. **Explorar el sitio web:**
   - Usa las DevTools del navegador (F12)
   - Ve a la pestaña Network
   - Observa las llamadas API cuando se cargan nuevos tokens

3. **Buscar en GitHub:**
   ```bash
   # Buscar repos relacionados
   https://github.com/search?q=clanker+api
   ```

4. **Preguntar en comunidad:**
   - Discord/Telegram oficial de Clanker
   - Twitter de los desarrolladores

## ⚙️ Personalización

### Cambiar el formato de mensajes
Edita la función `format_token_message()` en el archivo principal.

### Ajustar el risk scoring
Modifica la función `calculate_risk_score()` con tus propios criterios.

### Añadir filtros
Agrega condiciones en `monitor_loop()` para filtrar tokens según tus criterios.

## 🐛 Solución de Problemas

### Error: "Chat not found"
- Verifica que el Chat ID sea correcto
- Asegúrate de que el bot esté agregado al grupo/canal
- Para canales, el bot debe ser administrador

### Error: "Unauthorized"
- Verifica que el token del bot sea correcto
- Regenera el token si es necesario desde @BotFather

### No se detectan tokens nuevos
- Verifica que `fetch_new_tokens()` esté correctamente implementado
- Revisa los logs para ver si hay errores de conexión
- Comprueba que la API de Clanker esté respondiendo

### El bot se detiene inesperadamente
- Revisa los logs de errores
- Asegúrate de tener una conexión estable a internet
- Considera usar un servicio como PM2 o systemd para auto-restart

## 🚀 Deployment en Producción

### Opción 1: VPS (Recomendado)
```bash
# Usar screen o tmux
screen -S clanker_bot
python clanker_telegram_bot.py

# Detach: Ctrl+A, D
# Re-attach: screen -r clanker_bot
```

### Opción 2: PM2
```bash
npm install -g pm2
pm2 start clanker_telegram_bot.py --interpreter python3
pm2 save
pm2 startup
```

### Opción 3: Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY clanker_telegram_bot.py .
CMD ["python", "clanker_telegram_bot.py"]
```

### Opción 4: systemd service
```ini
[Unit]
Description=Clanker Token Monitor Bot
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/bot
ExecStart=/usr/bin/python3 clanker_telegram_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## 📝 Notas Importantes

1. ⚠️ **El token del bot está expuesto** en el código. Considera usar variables de entorno en producción.
2. 🔒 Nunca compartas tu bot token públicamente
3. 📊 El bot guarda tokens vistos en `config.json` - no borres este archivo
4. 🔄 La función `fetch_new_tokens()` es un placeholder y debe ser implementada
5. ⏰ Ajusta el intervalo de monitoreo según tus necesidades y los rate limits de la API

## 📞 Soporte

Si tienes problemas o preguntas:
1. Revisa la documentación de Clanker
2. Verifica los logs del bot
3. Consulta la documentación de python-telegram-bot
4. Abre un issue en el repositorio (si aplica)

## 📄 Licencia

Este código es de uso libre. Úsalo bajo tu propia responsabilidad.

---

**⚡ ¡Feliz trading!**
