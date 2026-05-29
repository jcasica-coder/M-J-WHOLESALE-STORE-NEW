"""
Populate the database with sari-sari store categories and products.

The command is idempotent. Running it multiple times updates existing products
by name instead of creating duplicates.
"""

from typing import Any, Dict, List
from urllib.parse import quote

from django.core.management.base import BaseCommand

from system.models import Category, Product


CATEGORIES: List[Dict[str, str]] = [
    {
        "name": "Staple Foods",
        "slug": "staple-foods",
        "description": "Basic daily food needs such as rice, sugar, salt, oil, flour, coffee, and milk.",
    },
    {
        "name": "Instant & Ready-to-Eat",
        "slug": "instant-ready-to-eat",
        "description": "Instant noodles, canned goods, pancit canton, soup, and quick meals.",
    },
    {
        "name": "Snacks & Biscuits",
        "slug": "snacks-biscuits",
        "description": "Biscuits, crackers, chips, chocolates, candies, wafers, and other merienda items.",
    },
    {
        "name": "Beverages",
        "slug": "beverages",
        "description": "Soft drinks, bottled water, juice, powdered drinks, energy drinks, coffee drinks, and milk drinks.",
    },
    {
        "name": "Bread & Bakery",
        "slug": "bread-bakery",
        "description": "Loaf bread, pandesal, buns, and small packed cakes.",
    },
    {
        "name": "Condiments & Cooking Needs",
        "slug": "condiments-cooking-needs",
        "description": "Soy sauce, vinegar, patis, ketchup, chili sauce, seasoning mix, and oyster sauce.",
    },
    {
        "name": "Household & Cleaning",
        "slug": "household-cleaning",
        "description": "Laundry detergent, fabric conditioner, dishwashing liquid, bleach, cleaners, sponges, and trash bags.",
    },
    {
        "name": "Personal Care",
        "slug": "personal-care",
        "description": "Shampoo, conditioner, soap, toothpaste, toothbrush, deodorant, lotion, napkins, and razors.",
    },
    {
        "name": "School & Misc Items",
        "slug": "school-misc-items",
        "description": "Notebooks, ballpens, pencils, erasers, crayons, envelopes, and useful daily items.",
    },
    {
        "name": "Frozen & Ice Cream",
        "slug": "frozen-ice-cream",
        "description": "Ice cream, frozen hotdog, tocino, longganisa, and other frozen goods.",
    },
]


PRODUCTS: List[Dict[str, Any]] = [
    # Staple Foods
    {"category": "staple-foods", "name": "Regular Rice", "description": "Affordable everyday rice for family meals.", "price": "58.00", "stock": 120, "image_query": "sack of rice"},
    {"category": "staple-foods", "name": "Premium Rice", "description": "Quality rice with soft texture and clean grains.", "price": "68.00", "stock": 90, "image_query": "premium rice grains"},
    {"category": "staple-foods", "name": "NFA Rice", "description": "Budget-friendly rice option for basic household needs.", "price": "45.00", "stock": 80, "image_query": "white rice sack"},
    {"category": "staple-foods", "name": "White Sugar", "description": "Refined sugar for coffee, desserts, and cooking.", "price": "78.00", "stock": 60, "image_query": "white sugar"},
    {"category": "staple-foods", "name": "Brown Sugar", "description": "Brown sugar for cooking, drinks, and desserts.", "price": "72.00", "stock": 55, "image_query": "brown sugar"},
    {"category": "staple-foods", "name": "Iodized Salt", "description": "Fine iodized salt for daily cooking.", "price": "15.00", "stock": 100, "image_query": "iodized salt pack"},
    {"category": "staple-foods", "name": "Cooking Oil Sachet", "description": "Small cooking oil pack for daily frying and sauteing.", "price": "12.00", "stock": 160, "image_query": "cooking oil sachet"},
    {"category": "staple-foods", "name": "Cooking Oil Bottle", "description": "Bottled vegetable cooking oil for household use.", "price": "95.00", "stock": 45, "image_query": "vegetable cooking oil bottle"},
    {"category": "staple-foods", "name": "All-Purpose Flour", "description": "Flour for baking, frying, and cooking recipes.", "price": "48.00", "stock": 45, "image_query": "all purpose flour"},
    {"category": "staple-foods", "name": "Bread Flour", "description": "High-protein flour for bread and bakery recipes.", "price": "58.00", "stock": 35, "image_query": "bread flour"},
    {"category": "staple-foods", "name": "Cornstarch", "description": "Cornstarch for thickening sauces and cooking.", "price": "22.00", "stock": 50, "image_query": "cornstarch"},
    {"category": "staple-foods", "name": "Coffee Sachet", "description": "Single-serve instant coffee sachet.", "price": "8.00", "stock": 200, "image_query": "instant coffee sachet"},
    {"category": "staple-foods", "name": "Coffee Stick", "description": "Instant coffee stick for quick hot coffee.", "price": "7.00", "stock": 200, "image_query": "coffee sticks"},
    {"category": "staple-foods", "name": "Powdered Milk", "description": "Powdered milk for drinks and cooking.", "price": "14.00", "stock": 120, "image_query": "powdered milk sachet"},
    {"category": "staple-foods", "name": "Condensed Milk", "description": "Sweetened condensed milk for desserts and drinks.", "price": "42.00", "stock": 45, "image_query": "condensed milk can"},
    {"category": "staple-foods", "name": "Evaporated Milk", "description": "Evaporated milk for cooking, desserts, and coffee.", "price": "38.00", "stock": 45, "image_query": "evaporated milk can"},

    # Instant & Ready-to-Eat
    {"category": "instant-ready-to-eat", "name": "Lucky Me Instant Noodles", "description": "Classic instant noodle pack for quick meals.", "price": "15.00", "stock": 150, "image_query": "instant noodles pack"},
    {"category": "instant-ready-to-eat", "name": "Payless Instant Noodles", "description": "Budget instant noodles in assorted flavors.", "price": "13.00", "stock": 130, "image_query": "instant noodles"},
    {"category": "instant-ready-to-eat", "name": "Cup Noodles", "description": "Ready-to-prepare cup noodles for snacks or meals.", "price": "32.00", "stock": 80, "image_query": "cup noodles"},
    {"category": "instant-ready-to-eat", "name": "Canned Sardines", "description": "Canned sardines in tomato sauce.", "price": "28.00", "stock": 90, "image_query": "canned sardines"},
    {"category": "instant-ready-to-eat", "name": "Canned Tuna", "description": "Ready-to-eat canned tuna flakes.", "price": "42.00", "stock": 70, "image_query": "canned tuna"},
    {"category": "instant-ready-to-eat", "name": "Corned Beef", "description": "Canned corned beef for quick breakfast or meals.", "price": "55.00", "stock": 65, "image_query": "corned beef can"},
    {"category": "instant-ready-to-eat", "name": "Meat Loaf", "description": "Canned meat loaf for easy meals.", "price": "38.00", "stock": 60, "image_query": "canned meat loaf"},
    {"category": "instant-ready-to-eat", "name": "Vienna Sausage", "description": "Canned Vienna sausage for snacks or meals.", "price": "36.00", "stock": 55, "image_query": "vienna sausage can"},
    {"category": "instant-ready-to-eat", "name": "Instant Soup", "description": "Easy soup mix for quick hot meals.", "price": "18.00", "stock": 70, "image_query": "instant soup packet"},
    {"category": "instant-ready-to-eat", "name": "Pancit Canton", "description": "Instant stir-fried noodles in assorted flavors.", "price": "17.00", "stock": 160, "image_query": "pancit canton noodles"},
    {"category": "instant-ready-to-eat", "name": "Oatmeal", "description": "Quick oatmeal for breakfast and snacks.", "price": "16.00", "stock": 65, "image_query": "oatmeal pack"},

    # Snacks & Biscuits
    {"category": "snacks-biscuits", "name": "Skyflakes Crackers", "description": "Classic crackers for snacks and light meals.", "price": "9.00", "stock": 150, "image_query": "saltine crackers"},
    {"category": "snacks-biscuits", "name": "Fita Crackers", "description": "Crunchy crackers for merienda.", "price": "9.00", "stock": 140, "image_query": "crackers pack"},
    {"category": "snacks-biscuits", "name": "Cookies", "description": "Sweet cookies for snacks and lunch boxes.", "price": "12.00", "stock": 120, "image_query": "cookies pack"},
    {"category": "snacks-biscuits", "name": "Wafers", "description": "Crispy wafer snacks in assorted flavors.", "price": "10.00", "stock": 130, "image_query": "wafer biscuits"},
    {"category": "snacks-biscuits", "name": "Piattos Chips", "description": "Crispy potato chips in assorted flavors.", "price": "18.00", "stock": 100, "image_query": "potato chips bag"},
    {"category": "snacks-biscuits", "name": "Nova Chips", "description": "Multigrain chips for crunchy snacks.", "price": "18.00", "stock": 100, "image_query": "chips bag"},
    {"category": "snacks-biscuits", "name": "Popcorn", "description": "Ready-to-eat popcorn snack.", "price": "15.00", "stock": 80, "image_query": "popcorn bag"},
    {"category": "snacks-biscuits", "name": "Chocolate Bar", "description": "Chocolate bar for sweet cravings.", "price": "20.00", "stock": 80, "image_query": "chocolate bar"},
    {"category": "snacks-biscuits", "name": "Hard Candy", "description": "Assorted hard candy pieces.", "price": "2.00", "stock": 300, "image_query": "hard candy"},
    {"category": "snacks-biscuits", "name": "Gummy Candy", "description": "Chewy gummy candy packs.", "price": "10.00", "stock": 90, "image_query": "gummy candy"},
    {"category": "snacks-biscuits", "name": "Lollipop", "description": "Colorful lollipop candy.", "price": "5.00", "stock": 150, "image_query": "lollipop candy"},

    # Beverages
    {"category": "beverages", "name": "Coke Soft Drink", "description": "Popular cola soft drink.", "price": "20.00", "stock": 120, "image_query": "cola bottle"},
    {"category": "beverages", "name": "Pepsi Soft Drink", "description": "Refreshing cola soft drink.", "price": "20.00", "stock": 100, "image_query": "cola soda bottle"},
    {"category": "beverages", "name": "Sprite Soft Drink", "description": "Lemon-lime soft drink.", "price": "20.00", "stock": 100, "image_query": "lemon lime soda bottle"},
    {"category": "beverages", "name": "Bottled Water", "description": "Clean bottled drinking water.", "price": "15.00", "stock": 160, "image_query": "bottled water"},
    {"category": "beverages", "name": "Zest-O Juice Drink", "description": "Ready-to-drink juice in pouch pack.", "price": "12.00", "stock": 120, "image_query": "juice drink pouch"},
    {"category": "beverages", "name": "Tang Powdered Drink", "description": "Powdered juice drink mix.", "price": "20.00", "stock": 80, "image_query": "powdered drink sachet"},
    {"category": "beverages", "name": "Energy Drink", "description": "Energy drink for an instant boost.", "price": "25.00", "stock": 70, "image_query": "energy drink bottle"},
    {"category": "beverages", "name": "Ready-to-Drink Coffee", "description": "Chilled coffee drink in bottle or can.", "price": "35.00", "stock": 60, "image_query": "ready to drink coffee"},
    {"category": "beverages", "name": "Milk Drink", "description": "Ready-to-drink milk beverage.", "price": "25.00", "stock": 70, "image_query": "milk drink bottle"},

    # Bread & Bakery
    {"category": "bread-bakery", "name": "Loaf Bread", "description": "Fresh sliced loaf bread.", "price": "65.00", "stock": 35, "image_query": "loaf bread"},
    {"category": "bread-bakery", "name": "Pandesal", "description": "Soft Filipino bread rolls.", "price": "3.00", "stock": 200, "image_query": "pandesal bread"},
    {"category": "bread-bakery", "name": "Buns", "description": "Soft buns for snacks and breakfast.", "price": "12.00", "stock": 80, "image_query": "bread buns"},
    {"category": "bread-bakery", "name": "Small Packed Cakes", "description": "Small cake packs for snacks.", "price": "15.00", "stock": 75, "image_query": "small packaged cake"},

    # Condiments & Cooking Needs
    {"category": "condiments-cooking-needs", "name": "Soy Sauce", "description": "Soy sauce for cooking and dipping.", "price": "18.00", "stock": 80, "image_query": "soy sauce bottle"},
    {"category": "condiments-cooking-needs", "name": "Vinegar", "description": "Cooking vinegar for sauces and marinades.", "price": "18.00", "stock": 80, "image_query": "vinegar bottle"},
    {"category": "condiments-cooking-needs", "name": "Fish Sauce Patis", "description": "Fish sauce for Filipino dishes.", "price": "20.00", "stock": 70, "image_query": "fish sauce bottle"},
    {"category": "condiments-cooking-needs", "name": "Banana Ketchup", "description": "Sweet Filipino banana ketchup.", "price": "25.00", "stock": 70, "image_query": "banana ketchup bottle"},
    {"category": "condiments-cooking-needs", "name": "Tomato Ketchup", "description": "Tomato ketchup for snacks and cooking.", "price": "28.00", "stock": 60, "image_query": "tomato ketchup bottle"},
    {"category": "condiments-cooking-needs", "name": "Chili Sauce", "description": "Spicy chili sauce for dipping and cooking.", "price": "30.00", "stock": 55, "image_query": "chili sauce bottle"},
    {"category": "condiments-cooking-needs", "name": "Magic Sarap Seasoning", "description": "All-in-one seasoning granules for everyday dishes.", "price": "6.00", "stock": 180, "image_query": "seasoning sachet"},
    {"category": "condiments-cooking-needs", "name": "Knorr Cubes", "description": "Bouillon cubes for soups and dishes.", "price": "8.00", "stock": 160, "image_query": "bouillon cubes"},
    {"category": "condiments-cooking-needs", "name": "Oyster Sauce", "description": "Oyster sauce for stir-fry and savory dishes.", "price": "45.00", "stock": 45, "image_query": "oyster sauce bottle"},

    # Household & Cleaning
    {"category": "household-cleaning", "name": "Laundry Detergent Powder", "description": "Powder detergent for laundry washing.", "price": "12.00", "stock": 150, "image_query": "laundry detergent powder"},
    {"category": "household-cleaning", "name": "Laundry Detergent Liquid", "description": "Liquid laundry detergent for clean clothes.", "price": "18.00", "stock": 90, "image_query": "liquid laundry detergent"},
    {"category": "household-cleaning", "name": "Fabric Conditioner", "description": "Fabric conditioner sachet for soft, fragrant clothes.", "price": "10.00", "stock": 130, "image_query": "fabric conditioner sachet"},
    {"category": "household-cleaning", "name": "Dishwashing Liquid", "description": "Dishwashing liquid for plates, pans, and utensils.", "price": "15.00", "stock": 110, "image_query": "dishwashing liquid"},
    {"category": "household-cleaning", "name": "Bleach", "description": "Household bleach for cleaning and whitening.", "price": "25.00", "stock": 65, "image_query": "bleach bottle"},
    {"category": "household-cleaning", "name": "Floor Cleaner", "description": "Floor cleaner for fresh and clean surfaces.", "price": "35.00", "stock": 55, "image_query": "floor cleaner bottle"},
    {"category": "household-cleaning", "name": "Scrub Sponge", "description": "Cleaning sponge for dishes and surfaces.", "price": "12.00", "stock": 80, "image_query": "scrub sponge"},
    {"category": "household-cleaning", "name": "Trash Bags", "description": "Plastic trash bags for household waste.", "price": "35.00", "stock": 60, "image_query": "trash bags roll"},

    # Personal Care
    {"category": "personal-care", "name": "Shampoo Sachet", "description": "Single-use shampoo sachet in assorted variants.", "price": "8.00", "stock": 200, "image_query": "shampoo sachet"},
    {"category": "personal-care", "name": "Shampoo Bottle", "description": "Bottled shampoo for daily hair care.", "price": "95.00", "stock": 40, "image_query": "shampoo bottle"},
    {"category": "personal-care", "name": "Conditioner", "description": "Hair conditioner for smooth and manageable hair.", "price": "9.00", "stock": 140, "image_query": "conditioner sachet"},
    {"category": "personal-care", "name": "Bath Soap", "description": "Bath soap for daily personal hygiene.", "price": "25.00", "stock": 90, "image_query": "bath soap bar"},
    {"category": "personal-care", "name": "Antibacterial Soap", "description": "Antibacterial soap for extra protection.", "price": "35.00", "stock": 70, "image_query": "antibacterial soap"},
    {"category": "personal-care", "name": "Toothpaste", "description": "Fluoride toothpaste for daily brushing.", "price": "35.00", "stock": 80, "image_query": "toothpaste tube"},
    {"category": "personal-care", "name": "Toothbrush", "description": "Manual toothbrush for oral care.", "price": "25.00", "stock": 75, "image_query": "toothbrush"},
    {"category": "personal-care", "name": "Deodorant", "description": "Deodorant for daily freshness.", "price": "55.00", "stock": 50, "image_query": "deodorant roll on"},
    {"category": "personal-care", "name": "Lotion", "description": "Body lotion for skin care.", "price": "60.00", "stock": 45, "image_query": "body lotion bottle"},
    {"category": "personal-care", "name": "Sanitary Napkins", "description": "Feminine sanitary napkins.", "price": "45.00", "stock": 70, "image_query": "sanitary napkins pack"},
    {"category": "personal-care", "name": "Pantyliners", "description": "Pantyliners for daily feminine care.", "price": "35.00", "stock": 60, "image_query": "pantyliners pack"},
    {"category": "personal-care", "name": "Razor", "description": "Disposable razor for personal grooming.", "price": "20.00", "stock": 60, "image_query": "disposable razor"},

    # School & Misc
    {"category": "school-misc-items", "name": "Notebook", "description": "Notebook for school notes and assignments.", "price": "25.00", "stock": 80, "image_query": "school notebook"},
    {"category": "school-misc-items", "name": "Ballpen", "description": "Ballpen for school and office writing.", "price": "10.00", "stock": 150, "image_query": "ballpoint pen"},
    {"category": "school-misc-items", "name": "Pencil", "description": "Pencil for school writing and drawing.", "price": "8.00", "stock": 120, "image_query": "school pencil"},
    {"category": "school-misc-items", "name": "Eraser", "description": "Eraser for pencil writing corrections.", "price": "5.00", "stock": 100, "image_query": "pencil eraser"},
    {"category": "school-misc-items", "name": "Crayons", "description": "Crayon pack for school art activities.", "price": "35.00", "stock": 50, "image_query": "crayons pack"},
    {"category": "school-misc-items", "name": "Envelopes", "description": "Paper envelopes for documents and school use.", "price": "5.00", "stock": 120, "image_query": "paper envelopes"},
    {"category": "school-misc-items", "name": "Candles", "description": "Household candles for emergency lighting.", "price": "12.00", "stock": 80, "image_query": "white candles"},
    {"category": "school-misc-items", "name": "Matches", "description": "Matchbox for household use.", "price": "5.00", "stock": 100, "image_query": "matchbox"},
    {"category": "school-misc-items", "name": "AA Batteries", "description": "AA batteries for clocks, remotes, and toys.", "price": "25.00", "stock": 60, "image_query": "aa batteries"},

    # Frozen & Ice Cream
    {"category": "frozen-ice-cream", "name": "Ice Cream", "description": "Frozen ice cream treats in assorted flavors.", "price": "25.00", "stock": 80, "image_query": "ice cream cup"},
    {"category": "frozen-ice-cream", "name": "Frozen Hotdog", "description": "Frozen hotdog pack for breakfast and snacks.", "price": "95.00", "stock": 40, "image_query": "frozen hotdogs"},
    {"category": "frozen-ice-cream", "name": "Frozen Tocino", "description": "Sweet cured pork tocino for Filipino breakfast.", "price": "120.00", "stock": 35, "image_query": "pork tocino"},
    {"category": "frozen-ice-cream", "name": "Frozen Longganisa", "description": "Frozen Filipino sausage for breakfast meals.", "price": "115.00", "stock": 35, "image_query": "longganisa sausage"},
]


SACK_KEYWORDS = (
    "rice",
    "sugar",
    "flour",
)
CAN_KEYWORDS = (
    "can",
    "canned",
    "condensed milk",
    "evaporated milk",
    "corned beef",
    "meat loaf",
    "vienna sausage",
    "sardines",
    "tuna",
)
BOTTLE_KEYWORDS = (
    "bottle",
    "bottled",
    "soft drink",
    "water",
    "soy sauce",
    "vinegar",
    "fish sauce",
    "ketchup",
    "chili sauce",
    "oyster sauce",
    "bleach",
    "floor cleaner",
    "dishwashing liquid",
    "laundry detergent liquid",
    "shampoo bottle",
    "lotion",
    "deodorant",
    "energy drink",
    "milk drink",
    "ready-to-drink coffee",
)
INDIVIDUAL_KEYWORDS = (
    "pandesal",
    "buns",
    "hard candy",
    "lollipop",
    "notebook",
    "ballpen",
    "pencil",
    "eraser",
    "envelopes",
    "candles",
    "matches",
    "batteries",
    "toothbrush",
    "razor",
    "bath soap",
    "antibacterial soap",
    "scrub sponge",
    "ice cream",
)


def infer_package_unit(data: Dict[str, Any]) -> str:
    text = " ".join(
        str(data.get(field, "")).lower()
        for field in ("name", "description", "image_query")
    )
    if any(keyword in text for keyword in CAN_KEYWORDS):
        return "can"
    if any(keyword in text for keyword in BOTTLE_KEYWORDS):
        return "bottle"
    if any(keyword in text for keyword in SACK_KEYWORDS):
        return "sack"
    if any(keyword in text for keyword in INDIVIDUAL_KEYWORDS):
        return "individual"
    return "pack"


class Command(BaseCommand):
    help = "Populate the database with sari-sari store categories and products"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing products and categories before populating.",
        )

    def handle(self, *args, **options):
        if options["reset"]:
            self._delete_existing_data()

        categories = self._populate_categories()
        created_count, updated_count = self._populate_products(categories)

        self.stdout.write(
            self.style.SUCCESS(
                f"Sample data populated successfully: {len(categories)} categories, "
                f"{created_count} products created, {updated_count} products updated."
            )
        )

    def _delete_existing_data(self) -> None:
        product_count = Product.objects.count()
        category_count = Category.objects.count()
        Product.objects.all().delete()
        Category.objects.all().delete()
        self.stdout.write(
            self.style.WARNING(
                f"Deleted {product_count} products and {category_count} categories."
            )
        )

    def _populate_categories(self) -> Dict[str, Category]:
        categories: Dict[str, Category] = {}
        for data in CATEGORIES:
            category, created = Category.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "name": data["name"],
                    "description": data["description"],
                },
            )
            categories[data["slug"]] = category
            status = "Created" if created else "Updated"
            self.stdout.write(f"  {status} category: {category.name}")
        return categories

    def _populate_products(self, categories: Dict[str, Category]) -> tuple[int, int]:
        created_count = 0
        updated_count = 0

        for data in PRODUCTS:
            image_url = self._image_url(data["image_query"])
            product, created = Product.objects.update_or_create(
                name=data["name"],
                defaults={
                    "category": categories[data["category"]],
                    "description": data["description"],
                    "price": data["price"],
                    "package_unit": data.get("package_unit", infer_package_unit(data)),
                    "pack_size": data.get("pack_size", 1),
                    "stock": data["stock"],
                    "image_url": image_url,
                    "is_active": True,
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

            status = "Created" if created else "Updated"
            self.stdout.write(f"  {status} product: {product.name}")

        return created_count, updated_count

    def _image_url(self, query: str) -> str:
        # LoremFlickr returns product photos by keyword and `lock` keeps each
        # product image stable across reloads.
        keywords = quote(query.replace(" ", ","), safe=",")
        lock = abs(hash(query)) % 10000
        return f"https://loremflickr.com/600/600/{keywords}?lock={lock}"
