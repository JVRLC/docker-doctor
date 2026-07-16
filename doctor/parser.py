def decode_exit_code(code):

    if code < 128:
        return {
            "code": code,
            "signal": None
        }

    signal_number = code - 128

    return {
        "code": code,
        "signal": signal_number
    }



