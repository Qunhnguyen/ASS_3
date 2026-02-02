# Curl Examples

Assumes API base: http://localhost:8000/api

## Auth
```bash
curl -X POST http://localhost:8000/api/auth/register -H "Content-Type: application/json" -d '{"username":"u1","password":"p1","email":"u1@ex.com"}'
curl -X POST http://localhost:8000/api/auth/login -H "Content-Type: application/json" -d '{"username":"u1","password":"p1"}'
```

## Catalog
```bash
curl http://localhost:8000/api/books?keyword=python
curl http://localhost:8000/api/books/1
```

## Cart/Wishlist
```bash
curl -H "Authorization: Bearer TOKEN" http://localhost:8000/api/cart
curl -X POST http://localhost:8000/api/cart/items -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"bookEditionId":1,"quantity":2}'
```

## Order
```bash
curl -X POST http://localhost:8000/api/orders/from-cart -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"addressId":1}'
curl http://localhost:8000/api/orders -H "Authorization: Bearer TOKEN"
```

## Payment
```bash
curl -X POST http://localhost:8000/api/payments -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"orderId":1,"methodCode":"CARD"}'
curl -X POST http://localhost:8000/api/payments/1/confirm -H "Authorization: Bearer TOKEN"
```

## Shipping
```bash
curl -X POST http://localhost:8000/api/shipments -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"orderId":1,"addressId":1,"methodId":1,"carrierId":1}'
curl -X PATCH http://localhost:8000/api/shipments/1/status -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d '{"status":4}'
```
