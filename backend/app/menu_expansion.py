"""400 additional dishes (48 base + 400 = 448 menu items).

Generated deterministically from flavour families x dish formats so the
catalogue is large, unique and reviewable in one file instead of 400
hand-typed rows. Tuple shape matches seed_data.PRODUCTS:
(name, category, price, mrp, spice 0-3, veg, bestseller, image, description)
"""

SAVOURY = [
    "Peri Peri", "Nashville Hot", "Korean Gochujang", "Tandoori", "Chettinad",
    "Andhra Chilli", "Smoky BBQ", "Honey Garlic", "Lemon Pepper", "Cajun",
    "Schezwan", "Teriyaki", "Buffalo", "Garlic Butter", "Mint Chutney",
    "Mango Habanero", "Chipotle", "Harissa", "Zaatar", "Thai Basil",
    "Malaysian Curry", "Sriracha", "Cheese Blast", "Truffle", "Jalapeno",
    "Smoky Paprika", "Herb Crust", "Coconut Curry", "Malabar", "Hyderabadi",
    "Punjabi Masala", "Rajasthani", "Bengali Mustard", "Goan Vindaloo",
    "Kerala Pepper", "Coorgi", "Mangalorean", "Lucknowi", "Mughlai", "Afghani",
]
KIDS = ["Cheesy", "Mild Herb", "Tomato", "Honey", "Butter", "Sweet Corn",
        "Veggie", "Mini", "Star", "Rainbow", "Teddy", "Rocket", "Dino", "Pirate"]
DRINKS = ["Mango", "Mixed Berry", "Mint", "Lemon", "Orange", "Pineapple",
          "Watermelon", "Peach", "Kiwi", "Blue Lagoon", "Virgin Mojito",
          "Green Apple", "Lychee", "Guava", "Pomegranate", "Cold Coffee",
          "Chocolate", "Strawberry", "Vanilla", "Salted Caramel", "Kit Kat Style",
          "Oreo Style"]
SWEET = ["Chocolate", "Strawberry", "Mango", "Coffee", "Caramel",
         "Cookies and Cream", "Red Velvet", "Blueberry", "Butterscotch",
         "Pistachio", "Kulfi", "Brownie", "Choco Fudge", "Vanilla Bean",
         "Black Forest", "Tiramisu", "Cheesecake", "Gulab Jamun",
         "Rasmalai", "Biscoff Style"]
DIPS = ["Roasted Garlic Mayo", "Cheese", "Chipotle Mayo", "Mint Mayo", "BBQ",
        "Honey Mustard", "Peri Peri Mayo", "Sriracha Mayo", "Tandoori Mayo",
        "Jalapeno Cheese", "Truffle Mayo", "Sweet Chilli", "Herb Yogurt",
        "Smoky Ranch", "Mango Habanero", "Schezwan", "Lemon Aioli", "Wasabi Mayo"]

DESCRIPTIONS = [
    "Made fresh to order in our Bengaluru kitchens, served hot.",
    "Small-batch prep, house spice blend, crunch in every bite.",
    "Brined, seasoned and finished to order. No frozen shortcuts.",
    "A Cluck & Crust R&D kitchen favourite, tested across outlets.",
    "Balanced heat, bold flavour, generous portion.",
]

# category: (count, flavour list, templates, base price, image, veg, spice pattern)
PLAN = {
    "fried":      (28, SAVOURY, ["{f} Fried Chicken (2 Pc)", "{f} Crispy Drumsticks (3 Pc)",
                                 "{f} Fried Chicken Strips Plate", "{f} Crunchy Thighs (2 Pc)"],
                   249, "fried-chicken.jpg", 0),
    "grilled":    (28, SAVOURY, ["{f} Grilled Chicken Plate", "{f} Chicken Skewers (6 Pc)",
                                 "{f} Grilled Chicken Steak", "{f} Charred Tikka (8 Pc)"],
                   299, "grilled.jpg", 0),
    "burgers":    (32, SAVOURY, ["{f} Chicken Burger", "{f} Crunch Burger",
                                 "{f} Double Stack Burger", "{f} Brioche Chicken Burger"],
                   199, "burger.jpg", 0),
    "wings":      (28, SAVOURY, ["{f} Wings (6 Pc)", "{f} Wings (10 Pc)",
                                 "{f} Boneless Wings (8 Pc)"],
                   229, "wings.jpg", 0),
    "popcorn":    (18, SAVOURY, ["{f} Chicken Popcorn", "{f} Popcorn Bucket",
                                 "{f} Popcorn Bites (12 Pc)"],
                   159, "popcorn.jpg", 0),
    "buckets":    (22, SAVOURY, ["{f} Bucket (6 Pc)", "{f} Bucket (10 Pc)",
                                 "{f} Party Bucket (16 Pc)"],
                   549, "bucket.jpg", 0),
    "wraps":      (26, SAVOURY, ["{f} Chicken Wrap", "{f} Crunch Wrap", "{f} Grilled Wrap"],
                   199, "wrap.jpg", 0),
    "sandwiches": (22, SAVOURY, ["{f} Chicken Sandwich", "{f} Club Sandwich",
                                 "{f} Toasted Sandwich"],
                   209, "sandwich.jpg", 0),
    "tenders":    (18, SAVOURY, ["{f} Chicken Tenders (4 Pc)", "{f} Tenders Basket (6 Pc)"],
                   229, "tenders.jpg", 0),
    "combos":     (30, SAVOURY, ["{f} Solo Combo", "{f} Burger Combo",
                                 "{f} Wings Combo", "{f} Duo Combo"],
                   329, "combo.jpg", 0),
    "family":     (18, SAVOURY, ["{f} Family Meal for 4", "{f} Family Feast for 6",
                                 "{f} Weekend Family Pack"],
                   949, "family.jpg", 0),
    "kids":       (14, KIDS, ["{f} Kids Nuggets Meal", "{f} Kids Popcorn Meal",
                              "{f} Kids Burger Meal"],
                   169, "kids.jpg", 0),
    "veg":        (26, SAVOURY, ["{f} Paneer Crunch Burger", "{f} Crispy Corn",
                                 "{f} Veg Wrap", "{f} Masala Fries"],
                   149, "salad.jpg", 1),
    "specials":   (30, SAVOURY, ["{f} Chicken Biryani Bowl", "{f} Chicken Curry Bowl",
                                 "{f} Chicken Rice Plate", "{f} Chicken Noodle Box"],
                   279, "biryani.jpg", 0),
    "beverages":  (22, DRINKS, ["{f} Cooler", "{f} Fizz", "{f} Milkshake", "{f} Iced Tea"],
                   99, "milkshake.jpg", 1),
    "desserts":   (20, SWEET, ["{f} Sundae", "{f} Cake Slice", "{f} Lava Cup", "{f} Mousse Cup"],
                   129, "brownie.jpg", 1),
    "extras":     (18, DIPS, ["{f} Dip", "{f} Sauce Cup"],
                   39, "fries.jpg", 1),
}

MILD_CATEGORIES = {"kids", "beverages", "desserts", "extras"}


def build_expansion():
    items, seen = [], set()
    offset = 0
    for category, (count, flavours, templates, base, image, veg) in PLAN.items():
        for i in range(count):
            flavour = flavours[(i + offset) % len(flavours)]
            name = templates[i % len(templates)].format(f=flavour)
            if name in seen:  # safety net, should not trigger with the plan above
                name = name + " Special"
            seen.add(name)
            price = base + (i % 7) * 10 + (20 if i % len(templates) == len(templates) - 1 else 0)
            price = price - (price % 10) + 9  # 249 / 299 style pricing
            mrp = price + 40 + (i % 4) * 10
            spice = 0 if category in MILD_CATEGORIES else (i + offset) % 4
            if category == "veg" and "Fries" in name:
                image_use = "fries.jpg"
            elif category == "beverages" and ("Cooler" in name or "Fizz" in name or "Tea" in name):
                image_use = "cola.jpg"
            elif category == "desserts" and ("Cake" in name or "Lava" in name):
                image_use = "cake.jpg"
            elif category == "burgers" and "Double" in name:
                image_use = "double-burger.jpg"
            elif category == "grilled" and "Skewers" in name:
                image_use = "skewers.jpg"
            elif category == "wings" and "Honey" in name:
                image_use = "honey-wings.jpg"
            else:
                image_use = image
            items.append((name, category, price, mrp, spice, veg,
                          1 if i % 9 == 0 else 0, image_use,
                          f"{flavour} style. " + DESCRIPTIONS[(i + offset) % len(DESCRIPTIONS)]))
        offset += 3
    assert len(items) == 400, len(items)
    assert len({x[0] for x in items}) == 400
    return items


EXPANSION_PRODUCTS = build_expansion()
