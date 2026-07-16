from doctor.database import load

def search(query):
    data = load()
    query = query.lower()

    return [
        item for item in data
        if query in str(item).lower()
    ]
