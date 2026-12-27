
import re

from app.models.kinzo_product_model import KinzoProductModel
from app.models.kinzo_intent_model import IntentModel
from app.service.llm_service import LLMService


class KinzoChatbotController:

    @staticmethod
    def _find_product(message, products, last_product=None):

        text = message.lower()

        # First, look for an exact product name.
        for product in sorted(
            products,
            key=lambda item: len(item["name"]),
            reverse=True
        ):
            if product["name"].lower() in text:
                return product

        # Next, look for product keywords.
        for product in products:
            for keyword in product.get("keywords", []):
                if len(keyword) >= 3 and keyword.lower() in text:
                    return product

        # Use previous conversation context.
        if last_product:
            for product in products:
                if product["name"].lower() == last_product.lower():
                    return product

        return None

    @staticmethod
    def process_message(
        message,
        last_product=None,
        shopper_id=None,
        preferences=None,
        language="en"
    ):

        if not isinstance(message, str) or not message.strip():
            return None

        products = KinzoProductModel.get_all_products()

        intent = IntentModel.detect_intent(
            message,
            last_product
        )

        product = KinzoChatbotController._find_product(
            message,
            products,
            last_product
        )

        preferences = preferences or []
        response = ""

        # Greeting
        if intent == "greeting":

            response = (
                "Hello! Welcome to ShopVerse. "
                "I'm KINZO, your AI shopping assistant. "
                "How can I help you today?"
            )

        # Customer support
        elif intent == "support":

            response = (
                "Of course! I'm here to help. "
                "Please describe the issue you're experiencing."
            )

        # Product price
        elif intent == "price":

            if product:
                response = (
                    f"The price of {product['name']} is "
                    f"NPR {product['price']}."
                )
            else:
                response = "Which product's price would you like to know?"

        # Product availability
        elif intent == "availability":

            if product:
                if product["stock"] > 0:
                    response = (
                        f"{product['name']} is in stock. "
                        f"We currently have {product['stock']} units available."
                    )
                else:
                    response = (
                        f"Sorry! {product['name']} is currently out of stock."
                    )
            else:
                response = "Which product would you like me to check?"

        # Product information
        elif intent == "product_info":

            if product:
                response = (
                    f"Here's some information about {product['name']}: "
                    f"{product['description']} "
                    f"Price: NPR {product['price']}. "
                    f"Stock: {product['stock']} units."
                )
            else:
                response = "Which product would you like to know more about?"

        # Product features
        elif intent == "features":

            if product:
                response = (
                    f"{product['name']}: {product['description']} "
                    "Detailed product feature information is not currently "
                    "available in our catalogue."
                )
            else:
                response = "Which product's features would you like to know?"

        # Product search
        elif intent == "search":

            matching_products = KinzoProductModel.search_products(message)

            available_products = [
                item for item in matching_products
                if item["stock"] > 0
            ]

            if available_products:
                names = ", ".join(
                    f"{item['name']} (NPR {item['price']})"
                    for item in available_products
                )

                response = f"I found these products for you: {names}."

            elif matching_products:
                response = (
                    "I found matching products, but they are currently "
                    "out of stock."
                )
            else:
                response = "Sorry! I couldn't find any matching products."

        # Product recommendations
        elif intent == "recommendation":

            available_products = [
                item for item in products
                if item["stock"] > 0
            ]

            if available_products:
                names = ", ".join(
                    f"{item['name']} (NPR {item['price']})"
                    for item in available_products[:5]
                )

                response = (
                    f"Here are some products available in ShopVerse: {names}."
                )
            else:
                response = "Sorry! No products are currently available."

        # Product category
        elif intent == "category":

            matched_category = next(
                (
                    category
                    for category in {
                        item["category"] for item in products
                    }
                    if category.lower() in message.lower()
                ),
                None
            )

            if matched_category:
                category_products = [
                    item for item in products
                    if item["category"] == matched_category
                    and item["stock"] > 0
                ]

                if category_products:
                    names = ", ".join(
                        item["name"] for item in category_products
                    )

                    response = (
                        f"Available products in {matched_category}: {names}."
                    )
                else:
                    response = (
                        f"No products are currently available "
                        f"in {matched_category}."
                    )
            else:
                response = "Which product category are you interested in?"

        # Product comparison
        elif intent == "comparison":

            matched_products = [
                item for item in products
                if item["name"].lower() in message.lower()
            ]

            if len(matched_products) >= 2:
                first, second = matched_products[:2]

                response = (
                    f"Here's the comparison: "
                    f"{first['name']} costs NPR {first['price']} "
                    f"and has {first['stock']} units in stock. "
                    f"{second['name']} costs NPR {second['price']} "
                    f"and has {second['stock']} units in stock."
                )
            else:
                response = (
                    "Which two products would you like me to compare?"
                )

        # Price and stock filtering
        elif intent == "filter":

            filtered_products = products.copy()

            amounts = [
                int(value.replace(",", ""))
                for value in re.findall(r"\d[\d,]*", message)
            ]

            text = message.lower()

            if "between" in text and len(amounts) >= 2:

                minimum = min(amounts)
                maximum = max(amounts)

                filtered_products = [
                    item for item in filtered_products
                    if minimum <= item["price"] <= maximum
                ]

            elif any(word in text for word in [
                "under", "below", "less than", "cheaper than"
            ]) and amounts:

                maximum = amounts[0]

                filtered_products = [
                    item for item in filtered_products
                    if item["price"] < maximum
                ]

            elif any(word in text for word in [
                "over", "above", "more than"
            ]) and amounts:

                minimum = amounts[0]

                filtered_products = [
                    item for item in filtered_products
                    if item["price"] > minimum
                ]

            elif any(word in text for word in [
                "budget", "within", "maximum price", "max price"
            ]) and amounts:

                maximum = amounts[0]

                filtered_products = [
                    item for item in filtered_products
                    if item["price"] <= maximum
                ]

            stock_filter = any(phrase in text for phrase in [
                "in stock",
                "in-stock",
                "available products",
                "available items",
                "show available"
            ])

            if stock_filter:
                filtered_products = [
                    item for item in filtered_products
                    if item["stock"] > 0
                ]

            if (
                any(word in text for word in [
                    "budget", "within", "maximum price", "max price"
                ])
                and not amounts
            ):
                response = "What is your maximum budget in NPR?"

            elif filtered_products:
                names = ", ".join(
                    f"{item['name']} (NPR {item['price']})"
                    for item in filtered_products
                )

                response = (
                    f"Here are the products matching your filters: {names}."
                )
            else:
                response = "Sorry! No products match your selected filters."

        # Alternative products
        elif intent == "alternative":

            if product:
                alternatives = [
                    item for item in products
                    if item["id"] != product["id"]
                    and item["category"] == product["category"]
                    and item["stock"] > 0
                ]

                if alternatives:
                    names = ", ".join(
                        f"{item['name']} (NPR {item['price']})"
                        for item in alternatives
                    )

                    response = (
                        f"Here are some alternatives to "
                        f"{product['name']}: {names}."
                    )
                else:
                    response = (
                        f"Sorry! No available alternatives were found "
                        f"for {product['name']}."
                    )
            else:
                response = "Which product would you like alternatives for?"

        # Explain recommendation
        elif intent == "recommendation_explanation":

            if product:
                response = (
                    f"{product['name']} is listed in the "
                    f"{product['category']} category. "
                    f"It costs NPR {product['price']}."
                )
            else:
                response = "Which product would you like me to explain?"

        # Unknown intent
        else:

            ai_response = LLMService.generate_response(
                message,
                last_product=last_product
            )

            response = ai_response or (
                "I'm KINZO, your ShopVerse shopping assistant. "
                "Tell me what kind of product you're looking for."
            )

        # Update the last discussed product.
        if product:
            last_product = product["name"]

        # Make the response natural using the existing KINZO LLM.
        if intent != "unknown" and response:

            ai_response = LLMService.generate_response(
                message,
                last_product=last_product,
                factual_response=response
            )

            if ai_response:
                response = ai_response

        return {
            "message": message,
            "intent": intent,
            "response": response,
            "product": product,
            "last_product": last_product,
            "preferences": preferences
        }
