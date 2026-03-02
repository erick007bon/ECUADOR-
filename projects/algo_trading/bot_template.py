"""
NexaCore AI & Data Solutions
Algorithmic Trading Bot - PoC Template

Este script sirve como una prueba de concepto (Proof of Concept) y
plantilla inicial para la construcción de sistemas de trading algorítmico.
Muestra una estructura modular para la recolección de datos, cálculo de
indicadores, evaluación de señales y ejecución de órdenes.
"""

import time
import logging
from typing import List, Dict, Any

# Configuración básica de Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("AlgoTradingBot")


class DataFeeder:
    """Simula o conecta con un proveedor de datos del mercado (Exchange, API)."""

    def __init__(self, symbol: str):
        self.symbol = symbol
        logger.info(f"Conectando a Data Feeder para el símbolo: {self.symbol}")

    def get_latest_price(self) -> float:
        """Obtiene el último precio (Simulado)."""
        # En producción: Conexión WebSocket o API REST a Binance, Coinbase, etc.
        import random
        return 100.0 + random.uniform(-1.0, 1.0)

    def get_historical_data(self, timeframe: str, limit: int) -> List[float]:
        """Obtiene datos históricos (Simulado)."""
        # En producción: Retornaría un DataFrame de Pandas (OHLCV).
        import random
        return [100.0 + random.uniform(-2.0, 2.0) for _ in range(limit)]


class StrategyEngine:
    """Contiene la lógica matemática/estadística y modelos de IA."""

    def __init__(self):
        logger.info("Inicializando Motor de Estrategias y Modelos.")

    def calculate_sma(self, prices: List[float], period: int) -> float:
        """Calcula la Media Móvil Simple (SMA)."""
        if len(prices) < period:
            return sum(prices) / len(prices) if prices else 0.0
        return sum(prices[-period:]) / period

    def evaluate_signal(self, current_price: float, historical_prices: List[float]) -> str:
        """Evalúa si comprar, vender o mantener basado en la estrategia."""
        # Estrategia de ejemplo muy simple (Cruce de medias)
        sma_short = self.calculate_sma(historical_prices, 5)
        sma_long = self.calculate_sma(historical_prices, 20)

        logger.debug(f"SMA Corta: {sma_short:.2f}, SMA Larga: {sma_long:.2f}, Precio: {current_price:.2f}")

        if sma_short > sma_long and current_price > sma_short:
            return "BUY"
        elif sma_short < sma_long and current_price < sma_short:
            return "SELL"
        else:
            return "HOLD"


class ExecutionManager:
    """Encargado de interactuar con el Broker para ejecutar y manejar el riesgo."""

    def __init__(self):
        logger.info("Inicializando Gestor de Ejecución de Órdenes.")
        self.positions: Dict[str, Any] = {}

    def execute_order(self, symbol: str, side: str, price: float, quantity: float):
        """Ejecuta una orden de compra o venta en el mercado."""
        # En producción: Aquí va la conexión a la API del Broker (ej. CCXT, Interactive Brokers)
        # y manejo de excepciones, slippage, tipos de orden (Limit, Market, Stop).
        if side == "BUY":
            logger.info(f"🟢 EJECUTANDO COMPRA: {quantity} {symbol} @ {price:.2f}")
            self.positions[symbol] = {"price": price, "qty": quantity}
        elif side == "SELL":
            logger.info(f"🔴 EJECUTANDO VENTA: {quantity} {symbol} @ {price:.2f}")
            if symbol in self.positions:
                del self.positions[symbol]
        else:
            logger.warning(f"Tipo de orden desconocida: {side}")


class TradingBot:
    """Orquestador principal que une Data, Estrategia y Ejecución."""

    def __init__(self, symbol: str):
        self.symbol = symbol
        self.feeder = DataFeeder(symbol)
        self.strategy = StrategyEngine()
        self.executor = ExecutionManager()
        self.is_running = False

    def run(self, poll_interval: int = 5):
        """Inicia el bucle principal del bot."""
        self.is_running = True
        logger.info(f"🚀 Iniciando Bot para {self.symbol}...")

        # Obtener un set de datos inicial
        historical_data = self.feeder.get_historical_data("1m", 50)

        try:
            while self.is_running:
                # 1. Recolectar datos de mercado (Tiempo Real)
                current_price = self.feeder.get_latest_price()
                historical_data.append(current_price)
                if len(historical_data) > 100:
                    historical_data.pop(0) # Mantener ventana deslizante

                # 2. Evaluar condiciones del modelo de IA/Estrategia
                signal = self.strategy.evaluate_signal(current_price, historical_data)

                # 3. Gestión de Riesgos y Ejecución
                if signal == "BUY" and self.symbol not in self.executor.positions:
                    self.executor.execute_order(self.symbol, "BUY", current_price, 1.0)

                elif signal == "SELL" and self.symbol in self.executor.positions:
                     self.executor.execute_order(self.symbol, "SELL", current_price, 1.0)

                # Pausar antes del siguiente tick
                time.sleep(poll_interval)

        except KeyboardInterrupt:
            logger.info("Bot detenido por el usuario.")
            self.is_running = False
        except Exception as e:
            logger.error(f"Error crítico en el bucle principal: {e}")
            self.is_running = False

if __name__ == "__main__":
    # Prueba de concepto ejecutando el bot (Modo Simulación)
    bot = TradingBot("BTC/USDT")
    logger.info("Modo de simulación (PoC). Presiona Ctrl+C para detener.")
    # Ejecutamos por un tiempo muy corto solo para demostrar que funciona, en producción usar bot.run()
    # Usaremos un loop de prueba pequeño.
    try:
        # Ejecutamos solo una vez para evitar un loop infinito en la prueba de concepto
        logger.info(f"🚀 Iniciando Bot para {bot.symbol}...")
        historical_data = bot.feeder.get_historical_data("1m", 50)
        current_price = bot.feeder.get_latest_price()
        historical_data.append(current_price)
        signal = bot.strategy.evaluate_signal(current_price, historical_data)

        if signal == "BUY":
            bot.executor.execute_order(bot.symbol, "BUY", current_price, 1.0)
        elif signal == "SELL":
             bot.executor.execute_order(bot.symbol, "SELL", current_price, 1.0)

    except Exception as e:
        logger.error(f"Error en simulación: {e}")
    logger.info("Fin de la simulación de prueba.")
