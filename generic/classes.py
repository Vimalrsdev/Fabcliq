"""
------------------------
Generic classes module
The module consists utility classes that can be used by various modules in various scenarios.
------------------------
Coded by: Krishna Prasad K
© Jyothy Fabricare Services LTD.
------------------------
"""

from datetime import datetime, time, date
from decimal import Decimal
from jfsl import db

# import inflection
from .functions import calculate_distance
from .loggers import error_logger


class GetDict:
    def as_dict(self):
        """
        Generating a dict that contains of table field(s) and its value(s)
        @return: Final dictionary variable contains a table row data.
        """
        final_dict = {}
        for column in self.__table__.columns:

            if type(getattr(self, column.name)) == datetime:
                setattr(self, column.name, getattr(self, column.name).strftime("%Y-%m-%d %H:%M:%S"))

            # final_dict[inflection.underscore(column.name)] = getattr(self, column.name)
            final_dict[column.name] = getattr(self, column.name)
        return final_dict


class SerializeSQLAResult:
    """
    Generating a dict from list of SQL Alchemy result, i.e. eg: <class 'sqlalchemy.util._collections.result'> objects. Finally returns the dict vars in a list.
    """
    # Object variable initialisation
    sqla_util_results = []

    def __init__(self, sqla_util_results):
        """
        Class constructor. Here sqla_util_results is the list contains <class 'sqlalchemy.util._collections.result'> objects
        @param sqla_util_results: list of <class 'sqlalchemy.util._collections.result'> objects/SQL Alchemy result
        """
        self.sqla_util_results = sqla_util_results

    @staticmethod
    def format_columns(dict_row, key, sqla_result, full_date_fields):
        """
        @param dict_row: final dict varible
        @param key: key in the SQLA tuple.
        @param sqla_result: SQLA tuple result.
        @param full_date_fields: List of DateTime fields that needs to be converted to dd-mm-yyyy I:M:S
        (24 Hr with AM/PM) format.
        @return: Formatted dict variable.
        """
        if not key.startswith('_') and key not in ['keys', 'index', 'count', 'metadata', 'query',
                                                   'query_class']:
            # Here the key is a valid column name
            if type(getattr(sqla_result, key)) is datetime or type(getattr(sqla_result, key)) is date:
                # If the column is of datetime object, convert to standard format string value.
                # Eg: 2012-02-23 18:23:33
                # dict_row[key] = getattr(sqla_util_result, key).strftime("%Y-%m-%d %H:%M:%S")
                # Updated
                if full_date_fields:
                    if key in full_date_fields:
                        # For eg: format will be 13-10-2020 04:07:51 PM
                        dict_row[key] = getattr(sqla_result, key).strftime("%d-%m-%Y %I:%M:%S %p")
                else:
                    # Return dd-mm-yyyy format.
                    dict_row[key] = getattr(sqla_result, key).strftime("%d-%m-%Y")
            elif type(getattr(sqla_result, key)) is time:
                # If the column field is time object, convert to standard format string value.
                # Eg: 8:03 AM
                dict_row[key] = getattr(sqla_result, key).strftime("%#I:%M %p")
            elif type(getattr(sqla_result, key)) is Decimal:
                # If the column field is decimal, convert it into a float
                dict_row[key] = float(getattr(sqla_result, key))
            else:
                dict_row[key] = getattr(sqla_result, key)
        return dict_row

    def serialize_one(self, **kwargs):
        """
        Generating a dict variable from a SQLA result tuple.
        @return: dict variable consisting of SQLA result.
        @rtype:
        """
        dict_row = {}
        full_date_fields = []
        if kwargs.get('full_date_fields') is not None:
            # full_date_fields is a list of DateTime fields that needs to be converted to
            # dd-mm-yyyy h:m:s AM/PM format.
            full_date_fields = kwargs.get('full_date_fields')
        for key in dir(self.sqla_util_results):
            self.format_columns(dict_row, key, self.sqla_util_results, full_date_fields=full_date_fields)

        return dict_row

    def serialize(self, **kwargs):
        """
        Generating the dictionary variable by looping through the list of <class 'sqlalchemy.util._collections.result'> objects
        @return: List of serialized SQLA result.
        """

        full_date_fields = []
        if kwargs.get('full_date_fields') is not None:
            # full_date_fields is a list of DateTime fields that needs to be converted to
            # dd-mm-yyyy h:m:s AM/PM format.
            full_date_fields = kwargs.get('full_date_fields')
        final_list = []
        for sqla_util_result in self.sqla_util_results:
            dict_row = {}
            for key in dir(sqla_util_result):
                self.format_columns(dict_row, key, sqla_util_result, full_date_fields=full_date_fields)

            # Return variable will be a list type.
            final_list.append(dict_row)
        return final_list


class CallSP:
    """
    This generic class helps to execute stored procedures and populates the result.
    """
    # Class variable for storing the given stored procedure query string.
    query = ''
    # Class variable for storing the result of the stored procedure execution.
    result = None

    def __init__(self, query):
        """
        Setting up the class variable query.
        @param query: query string need to be executed.
        """
        self.query = query

    def execute(self):
        """
        Executing the stored procedure from the given string.
        @return: current CallSP instance.
        """
        try:
            # Executing the stored procedure.
            self.result = db.session.execute(self.query)
        except Exception as e:
            error_logger().error(e)
        return self

    def fetchone(self):
        """
        This function acts as a dummy for the SQLA fetchone() function.
        @return: result of the stored procedure execution.
        """
        if self.result is not None:
            # Calling the SQLA fetchone() function only if the execution of the SP had performed successfully.
            item = self.result.fetchone()
            return_dict = {}
            if item is not None:
                keys = item.keys()
                values = item
                for key, value in zip(keys, values):
                    if type(value) is date:
                        value = value.strftime("%Y-%m-%d")
                    return_dict[key] = value
            # Successfully populated the result. Returning the result as a dict variable.
            return return_dict

        return None

    def fetchall(self):
        """
        This function acts as a dummy for the SQLA fetchall() function.
        @return: result of the stored procedure execution.
        """
        if self.result is not None:
            # Calling the SQLA fetchall() function only if the execution of the SP had performed successfully.
            all_items = self.result.fetchall()
            return_list = []
            if all_items is not None:
                for item in all_items:
                    keys = item.keys()
                    values = item.values()
                    dict_row = {}
                    for key, value in zip(keys, values):
                        # Type conversion for serialization.
                        if type(value) is Decimal:
                            dict_row[key] = float(value)
                        elif type(value) is datetime:
                            dict_row[key] = value.strftime("%Y-%m-%d %H:%M:%S")
                        elif type(value) is time:
                            dict_row[key] = value.strftime("%#I:%M %p")
                        elif type(value) is date:
                            dict_row[key] = value.strftime("%Y-%m-%d")
                        else:
                            dict_row[key] = value
                    return_list.append(dict_row)
            # Successfully populated the result. Returning the result as a list variable.
            return return_list
        return None


class TravelDistanceCalculator:
    """
    A class for calculating the total travelled distance between two GPS co-ordinates.
    Here, the travelled_distance is calculated by adding two adjacent GPS co-ordinates until all
    the positions covered.
    """

    def __init__(self):
        """
        Constructor of the class.
        """
        # Variable initialization.
        self.travelled_distance = 0.0
        self.lat_1 = False
        self.long_1 = False
        self.lat_2 = False
        self.long_2 = False

    def clear(self):
        """
        Function for clearing up the GPS co-ordinate variables.
        @return:
        """
        self.lat_1 = False
        self.long_1 = False
        self.lat_2 = False
        self.long_2 = False

    def loop(self, travel_logs):
        """
        Main function of the class to receive the travel_log variable from the controller.
        @param travel_logs: List of TravelLog model objects.
        @return: current object.
        """
        for log in travel_logs:
            self.calc(log)
        return self

    def calc(self, log):
        """
        Calculating the total travelled distance.
        @param log: The current log that being calculated.
        @return:
        """
        if not self.lat_1 and not self.long_1:
            # In the initial loop, this block will be executed.
            self.lat_1 = log.Lat
            self.long_1 = log.Long

        elif not self.lat_2 and not self.long_2:
            # In the second loop, this block will be executed.
            self.lat_2 = log.Lat
            self.long_2 = log.Long

            # Both lat_1,long_1 and lat_2,long_2 are found.
            # Now the distance between the two can be calculated.
            distance = calculate_distance(self.lat_1, self.long_1, self.lat_2, self.long_2)

            # Adding the current distance between two GPS co-ordinates to the
            # final travelled_distance variable.
            self.travelled_distance += distance

        else:
            # Here, two co-ordinates are already present. So clear up the values.
            self.clear()
            # Repeat the process again. So calling the calc function (recursion).
            self.calc(log)

    def distance(self):
        """
        Function to return the travelled_distance variable.
        @return: travelled_distance
        """
        return round(self.travelled_distance, 2)
