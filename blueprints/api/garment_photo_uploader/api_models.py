from flask_restplus import fields

from .controller import api


class TagsModel:
    model = api.model('tags', {
        'egrn': fields.String(required=True, description='EGRN of an order.', example="EF1320000012204")
    })

    response = api.model('response', {
        'status': fields.String(description='status', example="EF1320000012204"),
        'status_code': fields.String(description='status', example="EF1320000012204"),
        'message': fields.String(description='status', example="EF1320000012204")

    })


class LoginModel:
    model = api.model('login', {
        'username': fields.String(required=True, description='JLL Username', example="ITADMIN"),
        'password': fields.String(required=True, description='JLL Password', example="Fabspa123"),
    })


class PhotoModel:
    model = api.model('photo', {
        'egrn': fields.String(required=True, description='EGRN of the order', example="ESPEC0000001458"),
        'tag_id': fields.String(required=True, description='Tag Number of the garment', example="SPEC00000004169"),
        'b64_string': fields.String(required=True, description='Base 64 encoded string.'),
    })
