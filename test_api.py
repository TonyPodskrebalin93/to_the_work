from fastapi.testclient import TestClient
from main import app

# app = FastAPI()

#
# @app.get("/hello")
# def hello():
#     return {"message": "Hello"}


client = TestClient(app)


def test_greeting():
    response = client.get("/")
    assert response.status_code == 200


def test_wrong_url():
    response = client.get("/wrong")
    assert response.status_code == 404


#
# def test_user_id():
#     response = client.get("/users/5")
#     assert response.status_code == 200
#     assert response.json() == {
#         "id": 5,
#         "name": "Anton",
#         "email": "AntonPodskrebal93@mail.ru",
#     }

# def test_user_data():
#     response = client.get("/users/5")
#     assert response.status_code == 200
#     data = response.json()
#     assert data["id"] == 5
#     assert data["name"] == "Anton"
#     assert data["email"] == "AntonPodskrebal93@mail.ru"


def test_user_not_found():
    response = client.get("/users/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_user_abc():
    response = client.get("/users/abc")
    assert response.status_code == 422


def test_user_orders():
    response = client.get("/users/5/orders")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # assert data == []
    # assert len(data) == 2

    for order in data:
        assert order["user_id"] == 5


def test_user_orders_not_found():
    response = client.get("/users/999/orders")
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_order():
    response = client.get("/orders/1")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert data["user_id"] == data["user"]["id"]


def test_order_not_found():
    response = client.get("/orders/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Order not found"}


def test_orders_abc():
    response = client.get("/orders/abc")
    assert response.status_code == 422


def test_orders():
    response = client.get("/orders/1")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert data["product_name"] == "Playstation 5"
    assert data["user_id"] == data["user"]["id"]
    assert data["user"]["name"] == "Antosha"
    assert data["user"]["email"] == "AntonPodskrebal93@mail.ru"


def test_orders_user_relation():
    response = client.get("/orders/15")
    assert response.status_code == 404


#     data = response.json()
#     assert data["user_id"] == data["user"]["id"]

#
# def test_order_user():
#     response = client.get("/orders/15/user")
#     assert response.status_code == 200
#     data = response.json()
#     assert isinstance(data, dict)
#     assert data["name"] == "Anton"
#     assert data["email"] == "anton@mail.ru"


def test_order_5():
    response = client.get("/orders/5")
    assert response.status_code == 200
    data = response.json()
    # assert data["id"] == 5
    # assert data["product_name"] == "AirPods"
    # assert data["user_id"] == data["user"]["id"]
    assert isinstance(data["id"], int)
    assert isinstance(data["product_name"], str)
    assert isinstance(data["user_id"], int)
    assert isinstance(data["user"], dict)


def test_orders_not_found():
    response = client.get("/orders/999999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Order not found"}


def test_order_invalid_id():
    response = client.get("/orders/abc")
    assert response.status_code == 422


# def test_user_orders_returns_two_orders():
#     response = client.get("/users/1/orders")
#     data = response.json()
#     assert response.status_code == 200
#     assert len(data) == 2
#     assert data[0]["product_name"] == "Keyboard"
#     assert data[1]["product_name"] == "Mouse"
#     assert any(order["product_name"] == "Monitor" for order in data)
#     assert "Monitor" in [
#         order["product_name"] for order in data
#     ]
#     assert all(order["product_name"] != "Phone" for order in data)
#     assert data["product_name"] == "Keyboard" or data["product_name"] == "Mouse"
#     assert any(order["product_name"] == "Mouse" for order in data)
#     assert any(order["product_name"] == "Keyboard" for order in data)

    # product_names = [order["product_name"] for order in data]
    #
    # assert "Keyboard" in product_names
    #
    # assert "Mouse" in product_names
    #
    # assert "Phone" not in product_names


def test_orders_returns_two_orders():
    response = client.get("/users/1/orders")
    data = response.json()
    assert response.status_code == 200
    assert len(data) == 2
    products_name = [order["product_name"] for order in data]
    assert "Playstation 5" in products_name
    assert "IPhone" in products_name
    assert "Phone" not in products_name
    # assert all(price["price"] > 0 for price in data)
    # assert any(price["price"] > 10000 for price in data)
    # assert all(order["price"] >= 1000 for order in data)
    assert all(order["product_name"] != "Tablet" for order in data)


def test_empty_order():
    response = client.get("/users/5/orders")
    assert response.status_code == 200
    data = response.json()
    assert data == []


def test_users_orders_not_found():
    response = client.get("/users/9999/orders")
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}
