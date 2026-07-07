class Room:
    def __init__(self, room_no, price):
        self.room_no = room_no
        self.price = price

    def get_price(self):
        return self.price

class Deluxe(Room):
    def get_price(self):
        return self.price + 500

class Suite(Room):
    def get_price(self):
        return self.price + 1000

r1 = Deluxe(101, 2000)
r2 = Suite(102, 3000)

print("Deluxe Room Price:", r1.get_price())
print("Suite Room Price:", r2.get_price())
