"""
------------------------
Wrapper module
The module consists decorator functions that can be used by various modules in various scenarios.
------------------------
Coded by: Krishna Prasad K
© Jyothy Fabricare Services LTD.
------------------------
"""

from functools import wraps
from flask import request, jsonify, current_app, make_response
from requests.compat import basestring

from .functions import json_input
from datetime import timedelta
from functools import update_wrapper


def json_wrapper(func):
    """
    Wrapping up the functions that deals with the JSON requests. If the JSON request is invalid, it
    instantly returned the fail response. If the json is valid, then proceed to the function and
    finally wraps the final_data dictionary in JSON format.
    :param func:
    :return: JSON object
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        json_request = json_input(request)
        if json_request.get('status') == 'failed':
            return jsonify(json_request)
        else:
            function = func(*args, **kwargs)
            return jsonify(function)

    return wrapper


def crossdomain(origin=None, methods=None, headers=None,
                max_age=21600, attach_to_all=True,
                automatic_options=True):
    """
    Wrapper for bypassing the CORS problems.
    @param origin:
    @param methods:
    @param headers:
    @param max_age:
    @param attach_to_all:
    @param automatic_options:
    @return:
    """
    if methods is not None:
        methods = ', '.join(sorted(x.upper() for x in methods))
    if headers is not None and not isinstance(headers, basestring):
        headers = ', '.join(x.upper() for x in headers)
    if not isinstance(origin, basestring):
        origin = ', '.join(origin)
    if isinstance(max_age, timedelta):
        max_age = max_age.total_seconds()

    def get_methods():
        if methods is not None:
            return methods

        options_resp = current_app.make_default_options_response()
        return options_resp.headers['allow']

    def decorator(f):
        def wrapped_function(*args, **kwargs):
            if automatic_options and request.method == 'OPTIONS':
                resp = current_app.make_default_options_response()
            else:
                resp = make_response(f(*args, **kwargs))
            if not attach_to_all and request.method != 'OPTIONS':
                return resp

            h = resp.headers

            h['Access-Control-Allow-Origin'] = origin
            h['Access-Control-Allow-Methods'] = get_methods()
            h['Access-Control-Max-Age'] = str(max_age)
            if headers is not None:
                h['Access-Control-Allow-Headers'] = headers
            return resp

        f.provide_automatic_options = False
        return update_wrapper(wrapped_function, f)

    return decorator


