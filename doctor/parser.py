signals = {
    130: "SIGINT",
    134: "SIGABRT",
    137: "SIGKILL",
    139: "SIGSEGV",
    143: "SIGTERM",
}

def parse_exit(code):

    if code < 128:
        return {
            "exit_code": code,
            "signal": None
        }

    sig = code - 128

    return {
        "exit_code": code,
        "signal_number": sig,
        "signal": signals.get(code, "Unknown")
    }
