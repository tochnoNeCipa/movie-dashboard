# config.py
import os

# Название приложения
APP_NAME     = 'CineTracker'

# База данных
DB_NAME      = 'movies.db'
DB_PATH      = os.path.join(os.path.dirname(__file__), DB_NAME)

# Flask
SECRET_KEY   = 'xK9#mP2$qL7@nR4&wT6!vB3^jF8*cH5'   # сменить перед деплоем
DEBUG        = True
