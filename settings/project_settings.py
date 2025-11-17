"""
------------------------
Project settings module
Configurations and settings for the project.
------------------------
Coded by: Krishna Prasad K
© Jyothy Fabricare Services LTD.
------------------------
"""

import os

# Redis server credentials
REDIS_SERVER_HOST = "127.0.0.1"
REDIS_SERVER_PORT = 6379

# List of permissible file types that can be accessed by a client via asset API router.
ACCESSIBLE_FILE_TYPES = ["img", "icon"]

# SERVER_DB, LOCAL_DB settings based on the current environment.
CURRENT_ENV = os.getenv("FLASK_ENV")

if CURRENT_ENV == 'production':
    SERVER_DB = 'JFSL'
    LOCAL_DB = 'Mobile_JFSL'
    JLL_API_SERVER = os.getenv("LIVE_JLL_API_SERVER")
else:
    SERVER_DB = 'JFSL_UAT'
    LOCAL_DB = 'Mobile_JFSL_UAT'
    JLL_API_SERVER = os.getenv("UAT_JLL_API_SERVER")

API_KEYS = {
    'JFSL_GARMENT_PHOTO_UPLOADER_API_KEY': os.getenv("JFSL_GARMENT_PHOTO_UPLOADER_API_KEY")
}
