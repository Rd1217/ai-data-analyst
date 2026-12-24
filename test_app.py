import pytest
from app import validate
def test_validation():
    assert "SELECT" in validate("SELECT SUM(amount) FROM sales")
    for sql in ["DELETE FROM sales","SELECT * FROM users","SELECT pg_sleep(10)","SELECT * FROM sales; DROP TABLE sales"]:
        with pytest.raises(ValueError):
            validate(sql)
