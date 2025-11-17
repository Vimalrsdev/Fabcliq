# instance of rest app blueprint
import base64
import binascii
import json
import os
import random


from PIL import Image
from PIL import ImageFont
from PIL import ImageDraw
from datetime import datetime
from datetime import datetime, timedelta, date
import openpyxl

from flask import Blueprint, current_app, send_file, request
from flask_restplus import Api, Resource, fields, marshal
import requests

from jfsl import db
from jfsl.generic.classes import SerializeSQLAResult,CallSP
from jfsl.generic.loggers import info_logger
from jfsl.settings.project_settings import JLL_API_SERVER
from jfsl.generic.functions import generate_final_data, populate_errors
from jfsl.middlewares.auth_guard import api_key_required, app_updated
from .forms import LoginForm, PhotoForm,GetAuditReport
from jfsl.modules.models import GarmentPhotoUploads,GetGarmentDetails

garment_rest_blueprint = Blueprint("garment_rest_blueprint", __name__, url_prefix='/api/garment_photo_uploader',
                                   template_folder='templates',
                                   static_folder='static')

authorizations = {
    'apikey': {
        'type': 'apiKey',
        'in': 'header',
        'name': 'api-key'
    }
}

api = Api(garment_rest_blueprint, version='1.0', title='JFSL GARMENT PHOTO UPLOAD REST APIs',
          description='Collection of REST APIs developed for JFSL.', authorizations=authorizations, security='apikey',
          doc='/docs')

# After initializing the Api object, load the API request models.
from .api_models import LoginModel, PhotoModel

garment_photo_uploader_ns = api.namespace('', description='APIs related to the garments photo uploader APP.')

UPLOADS_FOLDER = 'C:/Apache24/htdocs/uploads/images/garment_photo_uploader'


@garment_photo_uploader_ns.route('/tags/<string:egrn>',
                                 doc={"description": "API for getting the tags of a particular EGRN."})
class TagsRoute(Resource):

    @garment_photo_uploader_ns.doc(responses={
        200: 'Success',
        401: 'Unauthorized',
        404: 'Invalid request',
        500: 'Internal server error'
    }, security="apikey", params={'egrn': 'EGRN of the order - Eg: ESPEC0000001458'})
    @api_key_required('JFSL_GARMENT_PHOTO_UPLOADER_API_KEY')
    def get(self, egrn):

        # API URL.
        api_url = f"http://{JLL_API_SERVER}/JFSLAPI/JFSL_Garmentwithflag"

        # Request body.
        body = {"EGRNNo": egrn}

        # HTTP headers.
        headers = {'Content-Type': 'application/json'}

        # Calling the JLL API.
        response = requests.post(api_url, data=json.dumps(body), headers=headers)

        # Parsing the json into a dict variable.
        result = json.loads(response.text)
        
        if result:
            garment_list = result.get('GarmentList', [])
            for garment in garment_list:
                garment['IsAbleToDeleteImage'] = (
                    garment.get('GarmentStatus') == "Pending Transfer Out From CDC"
                )
            final_data = generate_final_data('DATA_FOUND')
            final_data['result'] = garment_list
            #final_data['result'] = result['GarmentList']
        else:
            final_data = generate_final_data('DATA_NOT_FOUND')

        return final_data


@garment_photo_uploader_ns.route('/egrns/<string:branch_code>',
                                 doc={"description": "API for getting the tags of a particular EGRN."})
class EGRNsRoute(Resource):

    @garment_photo_uploader_ns.doc(responses={
        200: 'Success',
        401: 'Unauthorized',
        404: 'Invalid request',
        500: 'Internal server error'
    }, security="apikey", params={'branch_code': 'POS Branch code - Eg: SPEC000001'})
    @api_key_required('JFSL_GARMENT_PHOTO_UPLOADER_API_KEY')
    @app_updated()
    def get(self, branch_code):

        # API URL.
        api_url = f"http://{JLL_API_SERVER}/JFSLAPI/JFSL_EGRN"

        # Request body.
        body = {"branchcode": branch_code}

        # HTTP headers.
        headers = {'Content-Type': 'application/json'}

        # Calling the JLL API.
        response = requests.post(api_url, data=json.dumps(body), headers=headers)
        

        # Parsing the json into a dict variable.
        result = json.loads(response.text)
     

        if result:
            final_data = generate_final_data('DATA_FOUND')
            # final_data['Version'] = 12
            final_data['Version'] = 15
            final_data['result'] = result['EGRNNo']
        else:
            final_data = generate_final_data('DATA_NOT_FOUND')
        log_data = {
            "final_data": final_data,
           
                }
        info_logger(f'Route: {request.path}').info(json.dumps(log_data))
        return final_data


@garment_photo_uploader_ns.route('/login',
                                 doc={"description": "API for login."})
class LoginRoute(Resource):

    @garment_photo_uploader_ns.doc(responses={
        200: 'Success',
        401: 'Unauthorized',
        404: 'Invalid request',
        500: 'Internal server error'
    }, security="apikey")
    @api.expect(LoginModel.model)
    @app_updated()
    @api_key_required('JFSL_GARMENT_PHOTO_UPLOADER_API_KEY')
    def post(self):

        form = LoginForm()
        if form.validate_on_submit():
            username = form.username.data
            password = form.password.data
            # API URL.
            api_url = f"http://{JLL_API_SERVER}/JFSLAPI/JFSL_ValidateLogin"

            # Request body.
            body = {"username": username, "password": password}

            # HTTP headers.
            headers = {'Content-Type': 'application/json'}
            log_data = {
          
            "api_url":api_url,
            "body":body
                }
            info_logger(f'Route: {request.path}').info(json.dumps(log_data))

            # Calling the JLL API.
            response = requests.post(api_url, data=json.dumps(body), headers=headers)


            # Parsing the json into a dict variable.
            result = json.loads(response.text)
            log_data = {
            "result": result,
            "api_url":api_url
                }
            info_logger(f'Route: {request.path}').info(json.dumps(log_data))

            if result:
                final_data = generate_final_data('DATA_FOUND')
                result = {'UserId': result['UserId'], 'BranchCodes': result['BranchInfo']}
                final_data['result'] = result
            else:
                final_data = generate_final_data('DATA_NOT_FOUND')
        else:
            # Form validation error.
            final_data = generate_final_data('FORM_ERROR')
            final_data['errors'] = populate_errors(form.errors)
        log_data = {
          
            "final_data":final_data
                }
        info_logger(f'Route: {request.path}').info(json.dumps(log_data))
        return final_data


# @garment_photo_uploader_ns.route('/photo',
#                                  doc={"description": "API for uploading a garment photo."})
# class PhotoRoute(Resource):

#     @garment_photo_uploader_ns.doc(responses={
#         200: 'Success',
#         401: 'Unauthorized',
#         404: 'Invalid request',
#         500: 'Internal server error'
#     }, security="apikey")
#     @api.expect(PhotoModel.model)
#     @api_key_required('JFSL_GARMENT_PHOTO_UPLOADER_API_KEY')
#     def post(self):
#         form = PhotoForm()
#         if form.validate_on_submit():
#             # Setting up the uploaded flag. If the image is successfully uploaded this will be set to True.
#             uploaded = False
#             # Setting up the result flag. If the photo data saved into DB is successful, this will be set as True
#             saved = False
#             b64_image = form.b64_string.data
#             egrn = form.egrn.data
#             tag_id = form.tag_id.data

#             try:
#                 # Removing the MIME type description from the string.
#                 purified_string = base64.b64decode(b64_image.replace('data:image/png;base64,', ''))
#             except binascii.Error as e:
#                 final_data = generate_final_data('CUSTOM_FAILED', 'Invalid base 64 image string.')
#                 return final_data

#             # A random value from 0 to 9999.
#             random_val = random.randint(0, 9999)

#             # Setting up the photo file name
#             filename = f'{tag_id}_{random_val}'

#             # Root directory of the project.
#             root_dir = os.path.dirname(current_app.instance_path)

#             uploads_folder = f'{UPLOADS_FOLDER}/{egrn}'

#             # If the folder doesn't exist, create the folder.
#             if not os.path.exists(uploads_folder):
#                 os.makedirs(uploads_folder)

#             # Target file link
#             target_file = f'{uploads_folder}/{filename}.jpg'

#             with open(target_file, 'wb') as f:
#                 f.write(purified_string)
#                 uploaded = True

#             now = datetime.now()
#             dt_string = now.strftime("%d/%m/%Y %I:%M:%S %p")

#             im = Image.new('RGBA', (2000, 120), (255, 255, 255, 255))
#             draw = ImageDraw.Draw(im)
#             font = ImageFont.truetype("arial.ttf", 55)
#             draw.text((0, 0), dt_string,(0, 0, 0), font=font)
#             image = Image.open(target_file)

#             width, height = image.size
#             watermark_image = image.copy()
#             watermark_image.paste(im, (0, height-80))
#             watermark_image.save(target_file)

#             if uploaded:
#                 new_photo_uploaded = GarmentPhotoUploads(
#                     EGRN=egrn,
#                     TagId=tag_id,
#                     Photo=filename
#                 )

#                 db.session.add(new_photo_uploaded)
#                 db.session.commit()
#                 saved = True

#             if saved:
#                 final_data = generate_final_data('DATA_SAVED')
#                 final_data['result'] = {'Photo': filename}
#             else:
#                 final_data = generate_final_data('DATA_SAVE_FAILED')
#         else:
#             # Form validation error.
#             final_data = generate_final_data('FORM_ERROR')
#             final_data['errors'] = populate_errors(form.errors)

#         return final_data

@garment_photo_uploader_ns.route('/photo',
                                 doc={"description": "API for uploading a garment photo."})
class PhotoRoute(Resource):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_retries = 3
        self.retry_delay = 1

    def execute_with_retry(self, operation, *args, **kwargs):
        """
        Execute database operation with retry logic for connection issues
        """
        last_exception = None
        for attempt in range(self.max_retries):
            try:
                return operation(*args, **kwargs)
            except (exc.OperationalError, exc.DatabaseError) as e:
                last_exception = e
                if attempt < self.max_retries - 1:
                    current_app.logger.warning(
                        f"Database operation failed, retrying in {self.retry_delay} seconds... "
                        f"(Attempt {attempt + 1}/{self.max_retries})"
                    )
                    time.sleep(self.retry_delay)
                    self.retry_delay *= 2  # Exponential backoff
                    # Refresh session for next attempt
                    db.session.remove()
                else:
                    current_app.logger.error(
                        f"Database operation failed after {self.max_retries} attempts: {str(e)}"
                    )
                    raise
        
        raise last_exception

    def save_to_database(self, egrn, tag_id, filename):
        """
        Save photo metadata to database with retry logic
        """
        def database_operation():
            new_photo_uploaded = GarmentPhotoUploads(
                EGRN=egrn,
                TagId=tag_id,
                Photo=filename
            )
            db.session.add(new_photo_uploaded)
            db.session.commit()
            return new_photo_uploaded
        
        return self.execute_with_retry(database_operation)

    def cleanup_on_failure(self, target_file, uploaded):
        """
        Clean up uploaded file if database operation fails
        """
        if uploaded and os.path.exists(target_file):
            try:
                os.remove(target_file)
                current_app.logger.info(f"Cleaned up file after database failure: {target_file}")
            except OSError as e:
                current_app.logger.error(f"Failed to clean up file {target_file}: {str(e)}")

    @garment_photo_uploader_ns.doc(responses={
        200: 'Success',
        401: 'Unauthorized',
        404: 'Invalid request',
        500: 'Internal server error'
    }, security="apikey")
    @api.expect(PhotoModel.model)
    @api_key_required('JFSL_GARMENT_PHOTO_UPLOADER_API_KEY')
    def post(self):
        form = PhotoForm()
        if not form.validate_on_submit():
            final_data = generate_final_data('FORM_ERROR')
            final_data['errors'] = populate_errors(form.errors)
            return final_data

        # Initialize flags and variables
        uploaded = False
        saved = False
        target_file = None
        
        try:
            b64_image = form.b64_string.data
            egrn = form.egrn.data
            tag_id = form.tag_id.data

            # Validate base64 string
            try:
                purified_string = base64.b64decode(b64_image.replace('data:image/png;base64,', ''))
            except (binascii.Error, ValueError, TypeError) as e:
                current_app.logger.error(f"Invalid base64 image string: {str(e)}")
                final_data = generate_final_data('CUSTOM_FAILED', 'Invalid base64 image string.')
                return final_data

            # Generate filename and setup paths
            random_val = random.randint(0, 9999)
            filename = f'{tag_id}_{random_val}'
            root_dir = os.path.dirname(current_app.instance_path)
            uploads_folder = f'{UPLOADS_FOLDER}/{egrn}'

            # Create upload directory if it doesn't exist
            try:
                os.makedirs(uploads_folder, exist_ok=True)
            except OSError as e:
                current_app.logger.error(f"Failed to create directory {uploads_folder}: {str(e)}")
                final_data = generate_final_data('CUSTOM_FAILED', 'Failed to create upload directory.')
                return final_data

            # Save the uploaded file
            target_file = f'{uploads_folder}/{filename}.jpg'
            try:
                with open(target_file, 'wb') as f:
                    f.write(purified_string)
                uploaded = True
            except IOError as e:
                current_app.logger.error(f"Failed to save image file {target_file}: {str(e)}")
                final_data = generate_final_data('CUSTOM_FAILED', 'Failed to save image file.')
                return final_data

            # Add watermark to the image
            try:
                now = datetime.now()
                dt_string = now.strftime("%d/%m/%Y %I:%M:%S %p")

                im = Image.new('RGBA', (2000, 120), (255, 255, 255, 255))
                draw = ImageDraw.Draw(im)
                font = ImageFont.truetype("arial.ttf", 55)
                draw.text((0, 0), dt_string, (0, 0, 0), font=font)
                
                image = Image.open(target_file)
                width, height = image.size
                watermark_image = image.copy()
                watermark_image.paste(im, (0, height-80))
                watermark_image.save(target_file)
                
            except Exception as e:
                current_app.logger.error(f"Failed to add watermark to image: {str(e)}")
                # Continue even if watermark fails - the base image is saved

            # Save to database with retry logic
            if uploaded:
                try:
                    new_photo_uploaded = self.save_to_database(egrn, tag_id, filename)
                    saved = True
                    current_app.logger.info(f"Successfully saved photo metadata for {filename}")
                    
                except (exc.OperationalError, exc.DatabaseError) as e:
                    current_app.logger.error(f"Database save failed for {filename}: {str(e)}")
                    self.cleanup_on_failure(target_file, uploaded)
                    final_data = generate_final_data('DATA_SAVE_FAILED', 'Database connection error.')
                    return final_data

            # Prepare response
            if saved:
                final_data = generate_final_data('DATA_SAVED')
                final_data['result'] = {'Photo': filename}
            else:
                final_data = generate_final_data('DATA_SAVE_FAILED')
                
            return final_data

        except Exception as e:
            # Global exception handler
            current_app.logger.error(f"Unexpected error in photo upload: {str(e)}")
            self.cleanup_on_failure(target_file, uploaded)
            final_data = generate_final_data('CUSTOM_FAILED', 'Internal server error.')
            return final_data


@garment_photo_uploader_ns.route('/photo/<string:photo>',
                                 doc={"description": "API for getting/deleting a garment photo."})
class PhotoRoute(Resource):

    @garment_photo_uploader_ns.doc(responses={
        200: 'Success',
        401: 'Unauthorized',
        404: 'Invalid request',
        500: 'Internal server error'
    }, security="apikey", params={'photo': 'Photo file name (Excluding file extension) - Eg: SPEC00000004169_505'})
    def get(self, photo):

        if photo:
            # Getting the photo details from the DB.
            photo_details = db.session.query(GarmentPhotoUploads).filter(
                GarmentPhotoUploads.Photo == photo).one_or_none()
            if photo_details is not None:
                photo_data_dict = SerializeSQLAResult(photo_details).serialize_one()
                egrn = photo_data_dict['EGRN']
                photo_file = photo_data_dict['Photo']
                target_file = f'{UPLOADS_FOLDER}/{egrn}/{photo_file}.jpg'
                return send_file(target_file, mimetype='image/jpg')
            else:
                # No file found for that particular image.
                final_data = generate_final_data('FILE_NOT_FOUND')

        else:
            # No file found for that particular image.
            final_data = generate_final_data('DATA_NOT_FOUND')

        return final_data

    @garment_photo_uploader_ns.doc(responses={
        200: 'Success',
        401: 'Unauthorized',
        404: 'Invalid request',
        500: 'Internal server error'
    }, security="apikey", params={'photo': 'Photo file name (Excluding file extension) - Eg: SPEC00000004169_505'})
    @api_key_required('JFSL_GARMENT_PHOTO_UPLOADER_API_KEY')
    def delete(self, photo):
        deleted = False
        if photo:
            # Getting the photo details from the DB.
            photo_details = db.session.query(GarmentPhotoUploads).filter(
                GarmentPhotoUploads.Photo == photo).one_or_none()
            if photo_details is not None:
                egrn = photo_details.EGRN
                photo_file = photo_details.Photo
                target_file = f'{UPLOADS_FOLDER}/{egrn}/{photo_file}.jpg'
                file_exists = os.path.exists(target_file)
                if file_exists:
                    # Delete this entry from the DB.
                    db.session.delete(photo_details)
                    db.session.commit()
                    # Deleting the file from the directory itself.
                    os.remove(target_file)
                    deleted = True
        if deleted:
            final_data = generate_final_data('SUCCESS')
        else:
            final_data = generate_final_data('FAILED')

        return final_data


@garment_photo_uploader_ns.route('/photos/<string:tag_id>',
                                 doc={"description": "API for getting a garment photos based on Tag Id."})
class PhotosRoute(Resource):

    @garment_photo_uploader_ns.doc(responses={
        200: 'Success',
        401: 'Unauthorized',
        404: 'Invalid request',
        500: 'Internal server error'
    }, security="apikey", params={'tag_id': 'Tag Id of the garment - Eg: SPEC00000004169'})
    @api_key_required('JFSL_GARMENT_PHOTO_UPLOADER_API_KEY')
    def get(self, tag_id):
        photos = []
        if tag_id:
            # Getting the photo details from the DB.
            photo_details = db.session.query(GarmentPhotoUploads.Photo, GarmentPhotoUploads.RecordCreatedDate.label('RecordCreatedDate')).filter(
                GarmentPhotoUploads.TagId == tag_id).all()
            # , GarmentPhotoUploads.RecordCreatedDate.label('RecordCreatedDate')
            if photo_details is not None:

                photos = SerializeSQLAResult(photo_details).serialize(full_date_fields=['RecordCreatedDate'])

                # for photo in photo_details:
                #     photos.append(photo.Photo)


                final_data = generate_final_data('DATA_FOUND')
                final_data['result'] = photos
            else:
                # No file found for that particular image.
                final_data = generate_final_data('FILE_NOT_FOUND')

        else:
            # No file found for that particular image.
            final_data = generate_final_data('DATA_NOT_FOUND')

        return final_data

@garment_rest_blueprint.route('/get_audit_report', methods=["POST"])
def get_audit_report():
    try:
        get_audit_report = GetAuditReport()
        from_date = get_audit_report.from_date.data
        to_date = get_audit_report.to_date.data
        is_complaint = get_audit_report.is_complaint.data
        in_location = get_audit_report.in_location.data
        is_filters_applied = get_audit_report.is_filters_applied.data
        tagno_type = get_audit_report.tagno_type.data
        formatted_from_date = datetime.strptime(from_date, "%d-%m-%Y").strftime("%Y-%m-%d %H:%M:%S")
        formatted_to_date = datetime.strptime(to_date, "%d-%m-%Y").strftime("%Y-%m-%d %H:%M:%S")
        state = get_audit_report.state.data
        city = get_audit_report.city.data
        BranchName = get_audit_report.Branchname.data
        AuditedBy = get_audit_report.AuditedBy.data
        egrn = get_audit_report.egrn.data
        CustomerID = get_audit_report.CustomerId.data
        Tagno = get_audit_report.Tagno.data

        log_data = {
            "from_date": from_date
        }
        info_logger(f'Route: {request.path}').info(json.dumps(log_data))
        query = db.session.query(GetGarmentDetails)
        if is_filters_applied is not None:

            if in_location:
                query = query.filter(GetGarmentDetails.audit_store_access_limit == 1)

            if is_complaint and is_complaint == 1:
                query = query.filter(GetGarmentDetails.ComplaintId.isnot(None))

            if tagno_type and tagno_type not in ["All", "null", None]:
                query = query.filter(GetGarmentDetails.EntryType == tagno_type)
            if state:
                query = query.filter(GetGarmentDetails.BranchState == state)
            if city:
                query = query.filter(GetGarmentDetails.BranchCity == city)
            if BranchName:
                query = query.filter(GetGarmentDetails.BranchName == BranchName)
            if AuditedBy:
                query = query.filter(GetGarmentDetails.AuditedBy == AuditedBy)
            if egrn:
                query = query.filter(GetGarmentDetails.EGRN == egrn)
            if CustomerID:
                query = query.filter(GetGarmentDetails.CustomerID == CustomerID)
            if Tagno:
                query = query.filter(GetGarmentDetails.TagNo == Tagno)

            query = query.filter(
                GetGarmentDetails.RecordCreatedDate.between(formatted_from_date, formatted_to_date)
            ).all()

        else:
            query = query.filter(
                GetGarmentDetails.RecordCreatedDate.between(formatted_from_date, formatted_to_date)
            ).all()
        current_date = datetime.now().date()
        current_date_str = current_date.strftime("%Y-%m-%d")
        to_date = datetime.strptime(to_date, "%d-%m-%Y")
        start_date = to_date.strftime("%Y-%m-%d")

        end_date = (to_date + timedelta(days=1)).strftime("%Y-%m-%d")

        workbook = openpyxl.Workbook()
        worksheet = workbook.active

        field_name_mapping = {
            "RecordCreatedDate": "Audited On",
            "AuditedBy": "Audited By",
            "RecordLastUpdatedDate": "Scanned On",
            "BranchState": "State",
            "BranchCity": "City",
            "BranchName": "Audited Stores",
            "EGRN": "EGRN #",
            "TagNo": "Tag #",
            "Category": "Category",
            "OtherStoreName": "Other Store Name",
            "OrderStatus": "Order Status",
            "GarmentStatus": "GarmentStatus",
            "ComplaintDepartment": "Complaint assigned department",
            "ComplaintStatus": "Complaint #",
            "ComplaintDate": "Complaint Date",
            "audit_store_access_limit": "In Location",
            "EntryType": "Manual/Scanned",
        }

        # Get the headers
        headers = list(query[0].__table__.columns.keys())
        if "Id" in headers:
            headers.remove("Id")

        # Replace the field names if they exist in the mapping, excluding "Id"
        modified_headers = [field_name_mapping.get(header, header) for header in headers]

        # Write modified headers to the worksheet
        for col, header in enumerate(modified_headers, start=1):
            worksheet.cell(row=1, column=col, value=header)

        for row, item in enumerate(query, start=2):
            for col, key in enumerate(headers, start=1):
                # Skip writing "ComplaintDate"
                if key == "Id":
                    continue

                modified_key = field_name_mapping.get(key, key)
                worksheet.cell(row=row, column=col, value=getattr(item, key))

            # Additional conditions to modify fields
            if item.Execptionflag == 1 and item.GarmentStatus.lower() == "in transit to cdc":
                item.Execptionflag = "Transferred-in within 24hrs"
            elif item.Execptionflag == 1 and item.GarmentStatus.lower() == "pending transfer out from cdc":
                item.Execptionflag = "Tag generated Today"

            # Replacing values based on condition
            item.ComplaintDepartment = 'NA' if item.ComplaintDepartment is None else item.ComplaintDepartment
            item.ComplaintType = 'NA' if item.ComplaintType is None else item.ComplaintType
            item.ComplaintStatus = 'NA' if item.ComplaintStatus is None else item.ComplaintStatus
            item.ComplaintDate = None if item.ComplaintDate is None else item.ComplaintDate
            item.audit_store_access_limit = 'YES' if item.audit_store_access_limit == 1 else 'NO'

            # Write modified data to the worksheet
            for col, key in enumerate(headers, start=1):
                if key == "Id":
                    continue
                modified_key = field_name_mapping.get(key, key)
                worksheet.cell(row=row, column=col, value=getattr(item, key))

        # After saving the main worksheet
        if current_date_str == start_date:
            today_data = f"EXEC Mobile_JFSL.[dbo].[GetAuditTags] @start_date ='{start_date}',@end_date='{end_date}'"

            log = {
                "today_date": today_data
            }
            info_logger(f'Route: {request.path}').info(json.dumps(log))
            today_data1 = CallSP(today_data).execute().fetchall()
            row_index = len(query) + 1

            # Write data for today_data
            for row, item in enumerate(today_data1, start=row_index + 1):
                for col, (key, value) in enumerate(item.items(), start=1):
                    modified_key = field_name_mapping.get(key, key)

                    # Additional modifications based on conditions
                    if key == "Execptionflag":
                        if item.get('Execptionflag') == 1 and item.get('GarmentStatus',
                                                                       '').lower() == "in transit to cdc":
                            value = "Transferred-in within 24hrs"
                        elif item.get('Execptionflag') == 1 and item.get('GarmentStatus',
                                                                         '').lower() == "pending transfer out from cdc":
                            value = "Tag generated Today"
                    elif key == "ComplaintDepartment":
                        value = 'NA' if value is None else value
                    elif key == "ComplaintType":
                        value = 'NA' if value is None else value
                    elif key == "ComplaintStatus":
                        value = 'NA' if value is None else value
                    elif key == "ComplaintDate":
                        value = None if value is None else value
                    elif key == "audit_store_access_limit":
                        value = 'YES' if value == 1 else 'NO'

                    worksheet.cell(row=row, column=col, value=value)

                # Write modified data to the worksheet
                for col, value in enumerate(item.values(), start=1):
                    worksheet.cell(row=row, column=col, value=value)
        # Save the workbook
        file_name="garment_details.xlsx"
        file_path = os.path.join( r"C:\Apache24\htdocs\jfsl\uploads", file_name)
        workbook.save(file_path)

        # Create a response with the file as an attachment
        # response = make_response(send_file(
        #     file_path,
        #     as_attachment=True,
        #     attachment_filename="garment_details.xlsx"
        # ))

        # Return the response
        return file_name


    except Exception as e:
        print(e)
        return {"error": str(e)}