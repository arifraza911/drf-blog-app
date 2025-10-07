# project/utils/exception_handler.py
from rest_framework.views import exception_handler

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        # Convert list of errors to single string
        for key, value in response.data.items():
            if isinstance(value, list):
                response.data[key] = value[0]

    return response
