from doctor.database import load

def test_load():
    assert len(load()) > 0
