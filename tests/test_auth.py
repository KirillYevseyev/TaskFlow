from fastapi import status


def test_auth_with_correct_user_data(client, users, user_passwords):
    user = users[0]

    payload = {
        "username": user.username,
        "password": user_passwords[user.username]
    }

    response = client.request(
        "POST", 
        "/api/v1/auth/login",
        json=payload
    )

    assert response.status_code == status.HTTP_200_OK

    response_data = response.json()

    assert "password" not in response_data
    assert "hashed_password" not in response_data


def test_auth_with_nonexistent_username(client, users, unexistent_username):
    payload = {
        "username": unexistent_username,
        "password": "password"
    }

    response = client.request(
        "POST", 
        "/api/v1/auth/login",
        json=payload
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_auth_with_wrong_password(client, users, unexistent_password):
    for user in users:
        payload = {
            "username": user.username,
            "password": unexistent_password
        }

        response = client.request(
            "POST", 
            "/api/v1/auth/login",
            json=payload
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_auth_with_null_username(client):
    payload = {
        "username": None,
        "password": "password"
    }

    response = client.request(
        "POST", 
        "/api/v1/auth/login",
        json=payload
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_auth_with_null_password(client):
    payload = {
        "username": "username",
        "password": None
    }

    response = client.request(
        "POST", 
        "/api/v1/auth/login",
        json=payload
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
