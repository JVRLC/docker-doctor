from doctor.database import load_errors


def find_error(code):

    errors = load_errors()

    for error in errors:
        if error["code"] == code:
            return error

    return None