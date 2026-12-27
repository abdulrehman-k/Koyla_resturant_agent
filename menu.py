"""Restaurant data. Edit this file to make the restaurant yours."""
NAME = "Koyla House"
HOURS = "12 PM to 12 AM, every day"
DELIVERY_FEE = 200

# name: (price, category, tags)
MENU = {
    "Chicken Tikka Boti": (550, "BBQ", {"spicy"}),
    "Malai Boti": (620, "BBQ", set()),
    "Beef Bihari Kebab": (700, "BBQ", {"spicy"}),
    "Smoked Chicken Karahi": (1400, "Karahi", {"spicy"}),
    "Mutton Karahi": (2400, "Karahi", {"spicy"}),
    "Paneer Tikka": (500, "BBQ", {"veg"}),
    "Daal Makhni": (380, "Mains", {"veg"}),
    "Chicken Biryani": (420, "Mains", {"spicy"}),
    "Garlic Naan": (130, "Bread", {"veg"}),
    "Tandoori Roti": (40, "Bread", {"veg"}),
    "Kulfi": (220, "Dessert", {"veg"}),
    "Gulab Jamun": (200, "Dessert", {"veg"}),
    "Mint Lemonade": (250, "Drinks", {"veg"}),
    "Doodh Patti Chai": (150, "Drinks", {"veg"}),
}

# table number: seats
TABLES = {1: 2, 2: 2, 3: 4, 4: 4, 5: 6, 6: 8, 7: 12}
