def place_order_stub(order):
    return {"status":"mock_filled","filled_qty":order.get("qty"),"avg_price":order.get("price")}
