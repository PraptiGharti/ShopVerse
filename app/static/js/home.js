
// ===================================
// SHOPVERSE - PRODUCT FILTER SYSTEM
// ===================================

const searchForm = document.getElementById("searchForm");
const searchInput = document.getElementById("searchInput");

const products = document.querySelectorAll(".product-card");
const categoryLinks = document.querySelectorAll(".category-link");

let selectedCategory = "all";

// Filter products
function filterProducts() {

    const searchValue = searchInput.value
        .trim()
        .toLowerCase();

    products.forEach(product => {

        const productName = product.dataset.name.toLowerCase();
        const productCategory = product.dataset.category;

        const matchesSearch =
            productName.includes(searchValue);

        const matchesCategory =
            selectedCategory === "all" ||
            productCategory === selectedCategory;

        if (matchesSearch && matchesCategory) {
            product.style.display = "block";
        } else {
            product.style.display = "none";
        }

    });
}


// Category selection
categoryLinks.forEach(link => {

    link.addEventListener("click", () => {

        selectedCategory = link.dataset.category;

        categoryLinks.forEach(item => {
            item.classList.remove("active");
        });

        link.classList.add("active");

        filterProducts();

    });

});


// Search functionality
searchInput.addEventListener("input", filterProducts);

searchForm.addEventListener("submit", function(event) {
    event.preventDefault();
    filterProducts();
});


// Shopping cart counter (temporary)


const cartDisplay = document.getElementById("cartCount");

document.querySelectorAll(".add-cart").forEach(button => {

    button.addEventListener("click", () => {

        cartCount++;

        cartDisplay.textContent = cartCount;

        button.textContent = "Added ✓";

        setTimeout(() => {
            button.textContent = "Add to Cart";
        }, 1000);

    });

});
