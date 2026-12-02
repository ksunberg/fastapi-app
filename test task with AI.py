class Mouse:
    counter = 0
    def increment(self):
        self.counter += 1

    def a(cls2):
        cls2.counter += 1

    def __init__(self, counter):
        self.counter = counter

m = Mouse(5)
m.increment()
m.increment()
print(m.counter)
b = Mouse(5)
b.increment()
b.increment()
b.increment()
print(b.counter)
Mouse.a(Mouse)
Mouse.a(Mouse)
print(Mouse.counter)
