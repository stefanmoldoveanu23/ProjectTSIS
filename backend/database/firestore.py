import os
from dotenvy import load_env, read_file
import firebase_admin
from firebase_admin import firestore

load_env(read_file('.env'))

firebase_config_path = os.environ.get('FIREBASE_CONFIG_PATH')
if not firebase_config_path:
    raise ValueError('FIREBASE_CONFIG_PATH environment variable is not set')

credentials = firebase_admin.credentials.Certificate(firebase_config_path)

firebase_admin.initialize_app(credentials, {})

database = firestore.client()