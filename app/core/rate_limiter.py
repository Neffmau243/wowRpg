"""
Configuración del rate limiter global para la API.
Se mantiene en un módulo separado para evitar imports circulares
entre main.py (que monta los routers) y auth.py (que usa el limiter).
"""
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])
