"""Reference data shared by the generator and the transformation step."""

CITY_PROVINCE = {
    "Toronto": "Ontario", "Ottawa": "Ontario", "Windsor": "Ontario", "London": "Ontario",
    "Montreal": "Quebec", "Vancouver": "British Columbia", "Calgary": "Alberta",
    "Edmonton": "Alberta", "Winnipeg": "Manitoba", "Halifax": "Nova Scotia",
}
CITY_WEIGHTS = [0.24, 0.10, 0.06, 0.06, 0.16, 0.14, 0.09, 0.06, 0.04, 0.05]

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
VALID_STATUSES = {"Completed", "Cancelled", "Returned"}
PAYMENT_METHODS = ["Credit Card", "Debit Card", "PayPal", "Gift Card"]
CHANNELS = ["Online", "Mobile App", "In-Store"]

# category -> [(product name, unit cost, list price)]
CATALOG = {
    "Electronics": [("Laptop 14in", 620, 999), ("Smartphone X", 450, 799), ("Tablet 10in", 210, 399),
                    ("Wireless Headphones", 45, 129), ("Smartwatch", 95, 249), ("27in Monitor", 130, 289),
                    ("Mechanical Keyboard", 35, 99), ("Wireless Mouse", 12, 39)],
    "Home & Kitchen": [("Air Fryer", 48, 119), ("Coffee Maker", 35, 89), ("Blender", 28, 69),
                       ("Vacuum Cleaner", 85, 199), ("Electric Kettle", 14, 39), ("Toaster Oven", 40, 99),
                       ("Cookware Set", 55, 149), ("Rice Cooker", 24, 59)],
    "Office Supplies": [("Ergonomic Chair", 110, 279), ("Standing Desk", 190, 449), ("Notebook Pack", 3, 12),
                        ("Gel Pen Box", 2, 9), ("Desk Lamp", 11, 35), ("Printer Paper Ream", 4, 11),
                        ("Stapler", 3, 10), ("Whiteboard", 18, 49)],
    "Sports & Outdoors": [("Yoga Mat", 8, 29), ("Dumbbell Set", 38, 99), ("Camping Tent", 65, 169),
                          ("Water Bottle", 4, 19), ("Running Shoes", 42, 119), ("Backpack 30L", 20, 69),
                          ("Fitness Tracker", 30, 89), ("Bike Helmet", 17, 55)],
    "Beauty & Health": [("Vitamin D Pack", 5, 19), ("Face Moisturizer", 7, 24), ("Electric Toothbrush", 22, 69),
                        ("Hair Dryer", 18, 59), ("Sunscreen SPF50", 5, 16), ("First Aid Kit", 9, 29),
                        ("Massage Gun", 42, 119), ("Protein Powder", 16, 49)],
}

FIRST_NAMES = ["Alex", "Sam", "Priya", "Liam", "Noah", "Emma", "Olivia", "Ethan", "Aisha", "Wei", "Maria",
               "Lucas", "Sophia", "Daniel", "Mia", "Arjun", "Chloe", "Omar", "Hannah", "Kevin"]
LAST_NAMES = ["Smith", "Tremblay", "Singh", "Chen", "Garcia", "Brown", "Martin", "Roy", "Patel", "Gagnon",
              "Wilson", "Lee", "Khan", "Anderson", "Nguyen", "Fraser", "Sharma", "Clark", "Murphy", "Lopez"]
