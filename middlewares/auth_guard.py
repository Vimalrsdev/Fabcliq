"""
------------------------
Auth Guard module
Authentication module for the project.
------------------------
Coded by: Krishna Prasad K
© Jyothy Fabricare Services LTD.
------------------------
"""

from flask import request, current_app
from functools import wraps
from jfsl.generic.functions import generate_final_data
from jfsl.settings.project_settings import API_KEYS


def api_key_required(api):
    """
    A wrapper function that deals with the checking of Api-Key token in the request header.
    :param func:
    :return:
    """

    def api_key_decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            api_key = request.headers.get('api-key')
            if api_key:
                if api_key == API_KEYS.get(api):
                    valid = True
                else:
                    valid = False
                if valid:
                    return func(*args, **kwargs)
                else:
                    return generate_final_data('INVALID_API_KEY'), 401
            else:
                return generate_final_data('API_KEY_NOT_FOUND'), 401

        return wrapper

    return api_key_decorator


def app_updated():
    """
    A wrapper function that deals with app updated status
    :return:
    """

    def app_updated_status_decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            api_key = request.headers.get('app-updated')

            if api_key:
                return func(*args, **kwargs)
            else:
                return generate_final_data('APP_NOT_UPDATED'), 401

        return wrapper

    return app_updated_status_decorator
