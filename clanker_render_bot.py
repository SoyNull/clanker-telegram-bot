#!/usr/bin/env python3
"""
Bot de Telegram para monitorear nuevos tokens lanzados en Clanker
Versión optimizada para Render.com
"""

import requests
import time
import asyncio
import os
from datetime import datetime
from telegram import Bot
from telegram.constants import ParseMode
from typing import Dict, List, Set
from dotenv import load_dotenv
import json
from aiohttp import web

# Cargar variables de entorno
load_dotenv()

class ClankerMonitor:
    def __init__(
        self,
        telegram_token: str,
        chat_id: str,
        config_file: str = "config.json",
        interval: int = 30,
        risk_threshold: int = 60
    ):
        self.bot = Bot(token=telegram_token)
        self.chat_id = chat_id
        self.seen_tokens: Set[str] = set()
        self.config_file = config_file
        self.interval = interval
        self.risk_threshold = risk_threshold
        self.is_running = False
        self.last_check_time = None
        self.tokens_found_count = 0
        self.load_seen_tokens()
        
        # Configuración de Clanker
        self.clanker_api = os.getenv('CLANKER_API_URL', 'https://api.clanker.world')
        self.clanker_api_key = os.getenv('CLANKER_API_KEY', '')
        
        # Filtros
        self.min_creator_balance = float(os.getenv('MIN_CREATOR_BALANCE', '0.1'))
        self.min_creator_txs = int(os.getenv('MIN_CREATOR_TXS', '5'))
        
        print(f"⚙️  Configuración cargada:")
        print(f"   • Intervalo: {self.interval}s")
        print(f"   • Risk Threshold: {self.risk_threshold}")
        print(f"   • Min Creator Balance: {self.min_creator_balance} ETH")
        print(f"   • Min Creator TXs: {self.min_creator_txs}")
    
    def load_seen_tokens(self):
        """Carga tokens ya vistos desde archivo"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                    self.seen_tokens = set(data.get('seen_tokens', []))
                print(f"📂 Cargados {len(self.seen_tokens)} tokens previos")
            except Exception as e:
                print(f"⚠️ Error cargando config: {e}")
    
    def save_seen_tokens(self):
        """Guarda tokens vistos en archivo"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump({
                    'seen_tokens': list(self.seen_tokens),
                    'last_update': datetime.now().isoformat(),
                    'total_tokens': len(self.seen_tokens)
                }, f, indent=2)
        except Exception as e:
            print(f"⚠️ Error guardando config: {e}")
    
    def calculate_risk_score(self, token_data: Dict) -> int:
        """Calcula un score básico de riesgo (0-100, menor es mejor)"""
        score = 0
        
        creator_txs = int(token_data.get('creator_txs', 0))
        if creator_txs < 5:
            score += 30
        elif creator_txs < 20:
            score += 15
        
        try:
            balance = float(token_data.get('creator_balance', '0'))
            if balance < 0.1:
                score += 25
            elif balance < 0.5:
                score += 10
        except:
            score += 20
        
        try:
            buy_at_launch = float(token_data.get('buy_at_launch', '0'))
            if buy_at_launch == 0:
                score += 20
        except:
            score += 15
        
        deployments = int(token_data.get('deployments', 0))
        if deployments > 5:
            score += 15
        
        return min(score, 100)
    
    def should_alert(self, token_data: Dict) -> bool:
        """Determina si se debe enviar alerta según filtros"""
        try:
            balance = float(token_data.get('creator_balance', '0'))
            if balance < self.min_creator_balance:
                print(f"⚠️ Token {token_data.get('symbol')} filtrado: balance bajo ({balance} ETH)")
                return False
        except:
            pass
        
        creator_txs = int(token_data.get('creator_txs', 0))
        if creator_txs < self.min_creator_txs:
            print(f"⚠️ Token {token_data.get('symbol')} filtrado: pocas TXs ({creator_txs})")
            return False
        
        risk_score = self.calculate_risk_score(token_data)
        if risk_score > self.risk_threshold:
            print(f"⚠️ Token {token_data.get('symbol')} filtrado: alto riesgo ({risk_score})")
            return False
        
        return True
    
    async def format_token_message(self, token_data: Dict) -> str:
        """Formatea el mensaje con los datos del token"""
        risk_score = self.calculate_risk_score(token_data)
        risk_emoji = "🟢" if risk_score < 30 else "🟡" if risk_score < 60 else "🔴"
        
        message = f"""
🤖 <b>NUEVO TOKEN EN CLANKER</b> {risk_emoji}

📍 <b>Contract:</b> <code>{token_data.get('address', 'N/A')}</code>
📛 <b>Nombre:</b> {token_data.get('name', 'N/A')}
🔤 <b>Símbolo:</b> ${token_data.get('symbol', 'N/A')}

👤 <b>CREADOR</b>
• Address: <code>{token_data.get('creator', 'N/A')[:10]}...{token_data.get('creator', 'N/A')[-8:]}</code>
• Balance: {token_data.get('creator_balance', 'N/A')} ETH
• Transacciones: {token_data.get('creator_txs', 'N/A')}
• Buy at Launch: {token_data.get('buy_at_launch', '0.00')}%

📊 <b>DETALLES</b>
• Deployments: {token_data.get('deployments', 'N/A')}
• Template: {token_data.get('template', 'N/A')}
• Platform: {token_data.get('platform', 'N/A')}
"""

        if token_data.get('twitter_link'):
            message += f"\n🔵 <b>Twitter:</b> {token_data.get('twitter_link')}"
        
        if token_data.get('description'):
            desc = token_data.get('description', '')[:150]
            message += f"\nℹ️ {desc}..."
        
        address = token_data.get('address', '')
        message += f"""

🔗 <b>LINKS</b>
• <a href="https://dexscreener.com/base/{address}">DexScreener</a> | <a href="https://basescan.org/address/{address}">BaseScan</a>
• <a href="https://www.dextools.io/app/base/pair-explorer/{address}">DexTools</a>

⚠️ <b>Risk Score:</b> {risk_score}/100 {risk_emoji}
⏰ {datetime.now().strftime('%H:%M:%S')}
"""
        return message
    
    async def send_alert(self, token_data: Dict) -> bool:
        """Envía la alerta al canal/grupo de Telegram"""
        try:
            message = await self.format_token_message(token_data)
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True
            )
            symbol = token_data.get('symbol', 'UNKNOWN')
            address = token_data.get('address', '')[:10]
            print(f"✅ Alerta enviada: ${symbol} ({address}...)")
            self.tokens_found_count += 1
            return True
        except Exception as e:
            print(f"❌ Error enviando mensaje: {e}")
            return False
    
    def fetch_new_tokens_from_api(self) -> List[Dict]:
        """Obtiene tokens usando la API de Clanker"""
        try:
            headers = {}
            if self.clanker_api_key:
                headers['Authorization'] = f'Bearer {self.clanker_api_key}'
            
            response = requests.get(
                f"{self.clanker_api}/tokens/recent",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"⚠️ API respondió con status {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error consultando API: {e}")
        
        return []
    
    def fetch_new_tokens(self) -> List[Dict]:
        """Método principal para obtener nuevos tokens"""
        # Por ahora solo intenta la API
        # Puedes agregar más fuentes aquí
        return self.fetch_new_tokens_from_api()
    
    async def test_connection(self) -> bool:
        """Prueba la conexión con Telegram"""
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text="🤖 <b>Clanker Monitor Iniciado</b>\n\n✅ Bot conectado y monitoreando nuevos tokens...\n🌐 Desplegado en Render.com",
                parse_mode=ParseMode.HTML
            )
            print("✅ Conexión con Telegram OK")
            return True
        except Exception as e:
            print(f"❌ Error de conexión con Telegram: {e}")
            return False
    
    def get_status(self) -> Dict:
        """Retorna el estado actual del bot para health checks"""
        return {
            'status': 'running' if self.is_running else 'stopped',
            'last_check': self.last_check_time.isoformat() if self.last_check_time else None,
            'tokens_seen': len(self.seen_tokens),
            'tokens_found_today': self.tokens_found_count,
            'uptime': time.time()
        }
    
    async def monitor_loop(self):
        """Loop principal de monitoreo"""
        print("\n🚀 Iniciando monitoreo de Clanker...")
        
        if not await self.test_connection():
            print("❌ No se pudo establecer conexión con Telegram")
            return
        
        self.is_running = True
        consecutive_errors = 0
        max_consecutive_errors = 10
        
        while self.is_running:
            try:
                self.last_check_time = datetime.now()
                print(f"\n🔍 Buscando tokens... ({self.last_check_time.strftime('%H:%M:%S')})")
                
                new_tokens = self.fetch_new_tokens()
                
                if new_tokens:
                    print(f"📦 Encontrados {len(new_tokens)} tokens")
                    
                    for token in new_tokens:
                        token_address = token.get('address', '').lower()
                        
                        if not token_address or token_address in self.seen_tokens:
                            continue
                        
                        if not self.should_alert(token):
                            self.seen_tokens.add(token_address)
                            continue
                        
                        success = await self.send_alert(token)
                        if success:
                            self.seen_tokens.add(token_address)
                            self.save_seen_tokens()
                            consecutive_errors = 0
                else:
                    print("📭 No hay tokens nuevos")
                
                print(f"💾 Total tokens vistos: {len(self.seen_tokens)}")
                await asyncio.sleep(self.interval)
                
            except Exception as e:
                consecutive_errors += 1
                print(f"❌ Error ({consecutive_errors}/{max_consecutive_errors}): {e}")
                
                if consecutive_errors >= max_consecutive_errors:
                    print("💥 Demasiados errores. Reiniciando en 60s...")
                    await asyncio.sleep(60)
                    consecutive_errors = 0
                else:
                    await asyncio.sleep(self.interval)

# Health check endpoint para Render
async def health_check(request):
    """Endpoint de health check para Render"""
    return web.json_response({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'clanker-telegram-bot'
    })

async def status_endpoint(request):
    """Endpoint de status detallado"""
    monitor = request.app['monitor']
    return web.json_response(monitor.get_status())

async def start_background_tasks(app):
    """Inicia las tareas en segundo plano"""
    monitor = app['monitor']
    app['monitor_task'] = asyncio.create_task(monitor.monitor_loop())

async def cleanup_background_tasks(app):
    """Limpia las tareas al cerrar"""
    app['monitor'].is_running = False
    app['monitor_task'].cancel()
    await app['monitor_task']

async def main():
    """Función principal"""
    print("""
    ╔════════════════════════════════════════════╗
    ║   CLANKER TOKEN MONITOR - TELEGRAM BOT    ║
    ║         Desplegado en Render.com          ║
    ╚════════════════════════════════════════════╝
    """)
    
    # Configuración desde variables de entorno
    telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    interval = int(os.getenv('MONITOR_INTERVAL', '30'))
    risk_threshold = int(os.getenv('RISK_THRESHOLD', '60'))
    port = int(os.getenv('PORT', '10000'))
    
    # Validar configuración
    if not telegram_token:
        print("❌ Error: TELEGRAM_BOT_TOKEN no configurado")
        return
    
    if not chat_id:
        print("❌ Error: TELEGRAM_CHAT_ID no configurado")
        return
    
    # Crear monitor
    monitor = ClankerMonitor(
        telegram_token=telegram_token,
        chat_id=chat_id,
        interval=interval,
        risk_threshold=risk_threshold
    )
    
    # Crear servidor web para health checks
    app = web.Application()
    app['monitor'] = monitor
    app.router.add_get('/health', health_check)
    app.router.add_get('/status', status_endpoint)
    app.router.add_get('/', health_check)
    
    app.on_startup.append(start_background_tasks)
    app.on_cleanup.append(cleanup_background_tasks)
    
    # Iniciar servidor
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', port)
    
    print(f"🌐 Servidor HTTP iniciado en puerto {port}")
    await site.start()
    
    # Mantener el servidor corriendo
    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        print("\n⛔ Deteniendo bot...")
        monitor.is_running = False

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Bot detenido por el usuario")
