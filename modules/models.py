"""
------------------------
Model module
The JFSL REST's SQL Alchemy model classes. These model classes represent tables in DB that are used by the project.
------------------------
Coded by: Krishna Prasad K
© Jyothy Fabricare Services LTD.
------------------------
"""
from sqlalchemy import Integer, text
from jfsl import db


class GarmentPhotoUploads(db.Model):
    __tablename__ = 'GarmentPhotoUploads'

    Id = db.Column(Integer, primary_key=True)
    EGRN = db.Column(db.String(30, 'SQL_Latin1_General_CP1_CI_AS'), nullable=False)
    TagId = db.Column(db.String(30, 'SQL_Latin1_General_CP1_CI_AS'), nullable=False)
    Photo = db.Column(db.String(50, 'SQL_Latin1_General_CP1_CI_AS'), nullable=False)
    RecordCreatedDate = db.Column(db.DateTime, nullable=False, server_default=text("(getdate())"))

class GetGarmentDetails(db.Model):

    """  This Table is Used to Fetch  the Audit Report"""
    __tablename__ = 'GetGarmentDetails'

    Id = db.Column(Integer, primary_key=True)
    TagNo = db.Column(db.String(500))
    BranchCode = db.Column(db.String(500))
    ScannedBy = db.Column(db.String(500))
    RecordCreatedDate = db.Column(db.DateTime)
    RecordLastUpdatedDate = db.Column(db.DateTime)
    BranchName = db.Column(db.String(500))
    BranchCity = db.Column(db.String(500))
    BranchState = db.Column(db.String(500))
    EGRN = db.Column(db.String(500))
    GarmentStatus = db.Column(db.String(500))
    GarmentBranchCode = db.Column(db.String(500))
    ComplaintStatus = db.Column(db.String(500))
    ComplaintDate = db.Column(db.DateTime)
    ComplaintDepartment = db.Column(db.String(500))
    OrderStatus = db.Column(db.String(500))
    CustomerID = db.Column(db.String(500))
    EntryType = db.Column(db.String(500))
    ComplaintId = db.Column(db.String(500))
    IsNoStock = db.Column(Integer)
    GarmentBranchName = db.Column(db.String(500))
    Execptionflag = db.Column(db.String(500))
    AuditedBy = db.Column(db.String(500))
    audit_store_access_limit = db.Column(db.String(500))
    ComplaintType = db.Column(db.String(500))
    Value = db.Column(db.String(500))
    Monthid = db.Column(db.String(500))
    # Category = db.Column(db.String(500))
    # OtherStoreName = db.Column(db.String(500))
