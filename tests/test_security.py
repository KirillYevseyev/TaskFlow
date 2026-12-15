import pytest

from app.core.security import get_password_hash, verify_password


@pytest.mark.parametrize("password", ["admin1337", "tester", "qwerty"])
def test_correct_password(password):
    hashed_password = get_password_hash(password)
    assert verify_password(password, hashed_password)


@pytest.mark.parametrize(
        "true_password, password",
        [
            ("admin1337", "admin1338"),
            ("tester", "toster"),
            ("qwerty", "qwarty")
        ]
)
def test_wrong_password(true_password, password):
    true_hashed_password = get_password_hash(true_password)
    assert not verify_password(password, true_hashed_password)


@pytest.mark.parametrize("password", ["admin1337", "tester", "qwerty"])
def test_password_hashes_vary(password):
    password_hashes = [get_password_hash(password) for _ in range(2)]
    assert not all(ph == password_hashes[0] for ph in password_hashes)


@pytest.mark.parametrize("password", ["admin1337", "tester", "qwerty"])
def test_password_hashes_apply(password):
    password_hashes = [get_password_hash(password) for _ in range(2)]
    for ph in password_hashes:
        assert verify_password(password, ph)
