
from app.models.product_model import ProductModel

products = ProductModel.get_all_products()

if products:
    print("Products retrieved successfully!")

    for product in products:
        print(product)

else:
    print("No products found.")
