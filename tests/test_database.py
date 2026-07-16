from doctor.database import get_database

def test_load():
    assert len(get_database()) > 0
