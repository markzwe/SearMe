def subtotal(prices):
    return sum(prices)


class Cart:
    def __init__(self, prices):
        self.prices = prices

    def total(self, discount):
        amount = subtotal(self.prices)
        return max(0, amount - discount)
