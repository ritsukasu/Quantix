from quantix.states.shop import ORDER_TABS


def test_every_orders_tab_has_a_filter():
    ui_values = {"all", "to_pay", "pending", "shipped", "completed", "cancelled"}
    assert ui_values <= set(ORDER_TABS)


def test_to_pay_tab_only_shows_unpaid_orders():
    assert ORDER_TABS["to_pay"] == ("to_pay",)
    assert "completed" not in ORDER_TABS["to_pay"]
