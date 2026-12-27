
import re

from app.models.product_model import ProductModel as ShopVerseProductModel


class KinzoProductModel:

    @staticmethod
    def _adapt_product(product):

        if not product:
            return None

        name = product.get("product_name") or ""
        description = product.get("description") or ""
        category = product.get("category_name") or "Uncategorized"

        price = float(product.get("price") or 0)

        if price.is_integer():
            price = int(price)

        stock = int(product.get("stock") or 0)

        searchable_text = f"{name} {category} {description}"

        keywords = {
            word.lower()
            for word in re.findall(r"[a-zA-Z0-9]+", searchable_text)
            if len(word) >= 3
        }

        keywords.add(name.lower())
        keywords.add(category.lower())

        return {
            "id": int(product["product_id"]),
            "name": name,
            "category": category,
            "description": description,
            "price": price,
            "stock": stock,
            "features": [],
            "keywords": list(keywords),
            "image_url": product.get("image_url")
        }

    @classmethod
    def get_all_products(cls):

        products = ShopVerseProductModel.get_all_products()

        return [
            cls._adapt_product(product)
            for product in products
        ]

    @classmethod
    def get_product_by_id(cls, product_id):

        product = ShopVerseProductModel.get_product_by_id(
            product_id
        )

        return cls._adapt_product(product)

    @classmethod
    def search_products(cls, message):

        text = message.lower().strip()

        stop_words = {
            "the", "and", "for", "with", "show",
            "find", "some", "want", "need", "looking",
            "have", "please", "me", "what", "which",
            "can", "you", "get"
        }

        search_terms = [
            word for word in re.findall(r"[a-zA-Z0-9]+", text)
            if len(word) >= 2 and word not in stop_words
        ]

        products = cls.get_all_products()

        if not search_terms:
            return []

        matched_products = []

        for product in products:

            searchable_text = (
                f"{product['name']} "
                f"{product['category']} "
                f"{product['description']} "
                f"{' '.join(product['keywords'])}"
            ).lower()

            if any(term in searchable_text for term in search_terms):
                matched_products.append(product)

        return matched_products

