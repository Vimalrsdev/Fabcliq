from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField
from wtforms.validators import InputRequired
from wtforms import StringField, IntegerField, Field, FloatField, BooleanField, FileField
from wtforms.validators import InputRequired, Length, Optional


class LoginForm(FlaskForm):
    """
    WTF form class for validating the tags API request.
    """

    class Meta:
        csrf = False

    username = StringField('username', validators=[InputRequired()])
    password = PasswordField('password', validators=[InputRequired()])


class PhotoForm(FlaskForm):
    """
    WTF form class for validating the tags API request.
    """

    class Meta:
        csrf = False

    egrn = StringField('egrn', validators=[InputRequired()])
    tag_id = StringField('tag_id', validators=[InputRequired()])
    b64_string = StringField('b64_string', validators=[InputRequired()])

class GetAuditReport(FlaskForm):
    """
    WTF form class for validating the get_completed_activities API request.
    """
    class Meta:
        csrf = False

    from_date = StringField('from_date', validators=[Optional()])
    to_date = StringField('to_date', validators=[Optional()])
    is_complaint=StringField('is_complaint', validators=[Optional()])
    in_location=StringField('in_location', validators=[Optional()])
    is_filters_applied=BooleanField('in_location', validators=[Optional()])
    tagno_type=StringField('tagno_type', validators=[Optional()])
    state=StringField('state', validators=[Optional()])
    city=StringField('city', validators=[Optional()])
    Branchname=StringField('branchname', validators=[Optional()])
    AuditedBy=StringField('audited_by', validators=[Optional()])
    egrn=StringField('egrn', validators=[Optional()])
    CustomerId=StringField('CustomerId', validators=[Optional()])
    EntryType=StringField('EntryType', validators=[Optional()])
    Tagno=StringField('tagno', validators=[Optional()])
