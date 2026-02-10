# 🚀 Guía de Deployment en Render.com

Esta guía te mostrará cómo deployar el bot de Clanker en Render.com de forma gratuita y mantenerlo funcionando 24/7.

## 📋 Pre-requisitos

1. ✅ Cuenta en [Render.com](https://render.com) (gratis)
2. ✅ Cuenta en GitHub (para subir el código)
3. ✅ Bot de Telegram creado (token ya lo tienes)
4. ✅ Chat ID de tu grupo/canal de Telegram

---

## 🎯 Paso 1: Obtener el Chat ID de Telegram

### Opción A: Usando @userinfobot
1. Agrega `@userinfobot` a tu grupo/canal
2. El bot te dará el ID automáticamente
3. Para grupos privados será un número negativo: `-1001234567890`
4. Para canales públicos: `@nombre_canal`

### Opción B: Usando la API
1. Envía un mensaje en tu grupo/canal
2. Visita: `https://api.telegram.org/bot8423015261:AAFgk1A2ZnbqioBl4W-sJNsB1kyIRyk4C70/getUpdates`
3. Busca `"chat":{"id":-1001234567890}` en el JSON

⚠️ **IMPORTANTE:** Asegúrate de que tu bot sea **administrador** del grupo/canal.

---

## 🎯 Paso 2: Subir el código a GitHub

### Opción A: Crear nuevo repositorio

```bash
# 1. Inicializar git
git init

# 2. Agregar archivos
git add clanker_render_bot.py requirements.txt runtime.txt Procfile render.yaml

# 3. Hacer commit
git commit -m "Initial commit - Clanker Telegram Bot"

# 4. Crear repo en GitHub y subir
git remote add origin https://github.com/TU_USUARIO/clanker-bot.git
git branch -M main
git push -u origin main
```

### Opción B: Hacer fork de un repo existente
1. Sube todos los archivos a un nuevo repositorio en GitHub
2. Asegúrate de incluir estos archivos:
   - `clanker_render_bot.py`
   - `requirements.txt`
   - `runtime.txt`
   - `Procfile`
   - `render.yaml` (opcional)

---

## 🎯 Paso 3: Crear Web Service en Render

### 1. Conectar GitHub
1. Ve a [render.com/dashboard](https://dashboard.render.com)
2. Click en **"New +"** → **"Web Service"**
3. Conecta tu cuenta de GitHub
4. Selecciona tu repositorio `clanker-bot`

### 2. Configurar el servicio

**Configuración básica:**
- **Name:** `clanker-telegram-bot` (o el que prefieras)
- **Region:** `Oregon (US West)` o el más cercano
- **Branch:** `main`
- **Runtime:** `Python 3`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `python clanker_render_bot.py`

### 3. Configurar plan
- **Instance Type:** Selecciona **"Free"** 
  - ⚠️ Nota: El plan Free tiene 750 horas/mes y se duerme después de 15 min de inactividad
  - Para 24/7 real, necesitarás el plan Starter ($7/mes)

### 4. Variables de entorno
En la sección **"Environment Variables"**, agrega:

| Key | Value | Notas |
|-----|-------|-------|
| `TELEGRAM_BOT_TOKEN` | `8423015261:AAFgk1A2ZnbqioBl4W-sJNsB1kyIRyk4C70` | Token de tu bot |
| `TELEGRAM_CHAT_ID` | `-1001234567890` | Tu Chat ID (¡cámbialo!) |
| `MONITOR_INTERVAL` | `30` | Segundos entre cada revisión |
| `RISK_THRESHOLD` | `60` | Risk score máximo (0-100) |
| `MIN_CREATOR_BALANCE` | `0.1` | Balance mínimo del creador (ETH) |
| `MIN_CREATOR_TXS` | `5` | Transacciones mínimas del creador |
| `CLANKER_API_URL` | `https://api.clanker.world` | URL de la API de Clanker |
| `PORT` | `10000` | Puerto (Render lo asigna automático) |

### 5. Advanced Settings (Opcional)

**Health Check Path:** `/health`
- Render usará este endpoint para verificar que tu bot esté funcionando

**Auto-Deploy:** ✅ Activado
- El bot se re-desplegará automáticamente cuando hagas push a GitHub

---

## 🎯 Paso 4: Deploy!

1. Click en **"Create Web Service"**
2. Render comenzará a construir y deployar tu bot
3. Verás los logs en tiempo real
4. Busca el mensaje: `✅ Conexión con Telegram OK`

### Verificar que funciona:
1. Deberías recibir un mensaje de inicio en tu grupo/canal de Telegram
2. Visita `https://tu-servicio.onrender.com/health` - debería mostrar JSON con status "healthy"
3. Visita `https://tu-servicio.onrender.com/status` - verás estadísticas del bot

---

## 📊 Monitoreo y Logs

### Ver logs en tiempo real:
1. En tu dashboard de Render, selecciona tu servicio
2. Click en **"Logs"** en el menú lateral
3. Verás todos los eventos del bot en tiempo real

### Endpoints disponibles:

**Health Check:**
```bash
curl https://tu-servicio.onrender.com/health
```
Respuesta:
```json
{
  "status": "healthy",
  "timestamp": "2024-02-10T12:00:00",
  "service": "clanker-telegram-bot"
}
```

**Status detallado:**
```bash
curl https://tu-servicio.onrender.com/status
```
Respuesta:
```json
{
  "status": "running",
  "last_check": "2024-02-10T12:00:00",
  "tokens_seen": 42,
  "tokens_found_today": 5,
  "uptime": 1234567
}
```

---

## ⚙️ Configuración Avanzada

### Mantener el bot activo 24/7 (Plan Free)

El plan Free de Render "duerme" el servicio después de 15 minutos de inactividad. Para mantenerlo activo:

**Opción 1: UptimeRobot (Recomendado)**
1. Crea cuenta gratis en [uptimerobot.com](https://uptimerobot.com)
2. Agrega un monitor HTTP(S)
3. URL: `https://tu-servicio.onrender.com/health`
4. Intervalo: 5 minutos
5. Esto mantendrá tu bot "despierto"

**Opción 2: Cron-job.org**
1. Crea cuenta en [cron-job.org](https://cron-job.org)
2. Crea un nuevo cronjob
3. URL: `https://tu-servicio.onrender.com/health`
4. Intervalo: Cada 5 minutos

**Opción 3: Upgrade a Starter ($7/mes)**
- Plan Starter no se duerme
- Mejor para uso 24/7 real

---

## 🔧 Troubleshooting

### Error: "Chat not found"
**Solución:**
1. Verifica que el Chat ID sea correcto
2. Asegúrate de que el bot esté agregado al grupo/canal
3. Para canales, el bot debe ser administrador

### Error: "Unauthorized" o "401"
**Solución:**
1. Verifica que el token del bot sea correcto en las variables de entorno
2. No incluyas espacios extra en el token

### El bot no detecta tokens
**Solución:**
1. Verifica que `CLANKER_API_URL` esté correctamente configurado
2. Revisa los logs para ver si hay errores de conexión
3. Asegúrate de haber implementado `fetch_new_tokens()` correctamente

### El bot se detiene después de un tiempo
**Solución:**
1. Configura UptimeRobot para hacer ping cada 5 minutos
2. O upgrade a plan Starter

### Error: "Application failed to respond"
**Solución:**
1. Verifica que el puerto sea correcto (Render usa la variable `PORT`)
2. Asegúrate de que el servidor HTTP esté iniciado en `0.0.0.0`

---

## 🔄 Actualizar el bot

### Desde GitHub:
```bash
# 1. Hacer cambios en tu código local
# 2. Commit y push
git add .
git commit -m "Actualización del bot"
git push

# Render detectará el cambio y re-desplegará automáticamente
```

### Variables de entorno:
1. Ve a tu servicio en Render
2. Click en **"Environment"** en el menú lateral
3. Modifica las variables
4. Click en **"Save Changes"**
5. El bot se reiniciará automáticamente

---

## 📈 Mejores Prácticas

### 1. **Seguridad**
- ✅ Nunca hagas commit del `.env` con tokens reales
- ✅ Usa variables de entorno de Render
- ✅ Activa "Secret Files" en Render si necesitas archivos sensibles

### 2. **Monitoreo**
- ✅ Configura UptimeRobot con alertas por email
- ✅ Revisa los logs regularmente
- ✅ Monitorea el endpoint `/status`

### 3. **Rendimiento**
- ✅ Ajusta `MONITOR_INTERVAL` según tus necesidades
- ✅ No pongas intervalos muy cortos (< 10s) para evitar rate limits
- ✅ Implementa filtros para reducir ruido

### 4. **Costos**
- ✅ Plan Free: 750 horas/mes (suficiente para la mayoría)
- ✅ Si necesitas 24/7 sin dormir: Plan Starter ($7/mes)
- ✅ Usa UptimeRobot para maximizar uptime en plan Free

---

## 🆘 Soporte

### Recursos útiles:
- 📚 [Documentación de Render](https://render.com/docs)
- 💬 [Comunidad de Render](https://community.render.com)
- 📖 [python-telegram-bot docs](https://docs.python-telegram-bot.org)
- 🤖 [Documentación de Clanker](https://clanker.gitbook.io)

### Si tienes problemas:
1. Revisa los logs en Render
2. Verifica las variables de entorno
3. Comprueba que el bot sea admin del grupo
4. Prueba los endpoints `/health` y `/status`

---

## ✨ Próximos Pasos

Una vez que tu bot esté funcionando:

1. **Implementa la conexión real con Clanker**
   - Revisa la documentación de Clanker
   - Implementa `fetch_new_tokens_from_api()` con la API real

2. **Optimiza los filtros**
   - Ajusta `MIN_CREATOR_BALANCE` y `MIN_CREATOR_TXS`
   - Modifica el cálculo de risk score según tus criterios

3. **Añade más features**
   - Comandos de Telegram para ver estadísticas
   - Sistema de alertas por nivel de riesgo
   - Integración con wallets para trading automático

---

**🎉 ¡Listo! Tu bot debería estar funcionando 24/7 en Render**

Si tienes problemas, revisa la sección de Troubleshooting o consulta los logs en Render.

**⚡ Happy Trading!**
