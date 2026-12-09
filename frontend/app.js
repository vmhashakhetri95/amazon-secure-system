
const API_URL = "http://127.0.0.1:8000";

let currentUser = null;
let accessToken = null;
let refreshToken = null;

const message = document.getElementById("message");
const logoutBtn = document.getElementById("logoutBtn");
const accountSection = document.getElementById("accountSection");
const accountInfo = document.getElementById("accountInfo");
const sellerSection = document.getElementById("sellerSection");
const productsList = document.getElementById("productsList");

const params = new URLSearchParams(window.location.search);
const resetToken = params.get("token");

const form = document.getElementById("resetPasswordForm");
// const message = document.getElementById("message");

function showMessage(text, isError = false) {
    message.textContent = text;
    message.style.color = isError ? "red" : "green";
}

// reset password
if (!resetToken) {
    message.textContent = "Reset link is missing or invalid.";
    form.hidden = true;
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const newPassword =
        document.getElementById("newPassword").value;

    try {
        const response = await fetch(
            `${API_URL}/auth/reset-password`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    token: resetToken,
                    new_password: newPassword
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Password reset failed");
        }

        message.textContent = data.message;
        form.reset();

    } catch (error) {
        message.textContent = error.message;
    }
});

// Save the token pair in memory for this learning exercise
function saveTokens(access, refresh) {
    accessToken = access;
    refreshToken = refresh;
}


function clearTokens() {
    accessToken = null;
    refreshToken = null;
}


// Refresh the access token
async function refreshAccessToken() {
    if (!refreshToken) {
        throw new Error("Please log in again");
    }

    const response = await fetch(`${API_URL}/auth/refresh`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            refresh_token: refreshToken
        })
    });

    const data = await response.json();

    if (!response.ok) {
        clearTokens();
        throw new Error(data.detail || "Session expired. Please log in again.");
    }

    saveTokens(data.access_token, data.refresh_token);

    return accessToken;
}


// Common API request function with one refresh retry
async function apiRequest(path, options = {}) {

    async function sendRequest() {
        const headers = {
            "Content-Type": "application/json",
            ...options.headers
        };

        if (accessToken) {
            headers.Authorization = `Bearer ${accessToken}`;
        }

        return fetch(`${API_URL}${path}`, {
            ...options,
            headers
        });
    }

    let response = await sendRequest();

    if (response.status === 401 && refreshToken) {
        await refreshAccessToken();
        response = await sendRequest();
    }

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || "Request failed");
    }

    return data;
}



// 1. Register customer or seller
document.getElementById("registerForm")
    .addEventListener("submit", async (event) => {

        event.preventDefault();

        const role = document.getElementById("regRole").value;

        const userData = {
            name: document.getElementById("regName").value,
            email: document.getElementById("regEmail").value,
            password: document.getElementById("regPassword").value
        };

        const endpoint = role === "seller"
            ? "/auth/register-seller"
            : "/auth/register";

        try {
            const result = await apiRequest(endpoint, {
                method: "POST",
                body: JSON.stringify(userData)
            });

            showMessage(result.message || "Registration successful. Please log in.");

            event.target.reset();

        } catch (error) {
            showMessage(error.message, true);
        }
    });


// 2. Login

document.getElementById("loginForm")
    .addEventListener("submit", async (event) => {

        event.preventDefault();

        const loginData = {
            email: document.getElementById("loginEmail").value,
            password: document.getElementById("loginPassword").value
        };

        try {
            const result = await apiRequest("/auth/login", {
                method: "POST",
                body: JSON.stringify(loginData)
            });

            // Save both tokens in memory
            saveTokens(
                result.access_token,
                result.refresh_token
            );

            showMessage("Login successful!");

            event.target.reset();

            await loadAccount();

        } catch (error) {
            showMessage(error.message, true);
        }
    });



// 3. Get logged-in user
async function loadAccount() {
    try {
        currentUser = await apiRequest("/auth/me");

        accountInfo.textContent =
            `Name: ${currentUser.name} | Email: ${currentUser.email} | Role: ${currentUser.role}`;

        accountSection.hidden = false;
        logoutBtn.hidden = false;

        sellerSection.hidden =
            !["seller", "admin"].includes(currentUser.role);

    } catch (error) {
        clearTokens();
        currentUser = null;

        accountSection.hidden = true;
        sellerSection.hidden = true;
        logoutBtn.hidden = true;

        showMessage("Please log in again.", true);
    }
}


// 4. Load products
async function loadProducts() {
    try {
        const products = await apiRequest("/products/");

        productsList.replaceChildren();

        if (products.length === 0) {
            productsList.textContent = "No products available.";
            return;
        }

        products.forEach(product => {
            const card = document.createElement("div");
            card.className = "product-card";

            const name = document.createElement("h3");
            name.textContent = product.name;

            const description = document.createElement("p");
            description.textContent = product.description || "No description";

            const price = document.createElement("p");
            price.textContent = `Price: ₹${product.price}`;

            const stock = document.createElement("p");
            stock.textContent = `Stock: ${product.stock}`;

            card.append(name, description, price, stock);
            productsList.appendChild(card);
        });

    } catch (error) {
        showMessage(error.message, true);
    }
}

document.getElementById("loadProductsBtn")
    .addEventListener("click", loadProducts);


// 5. Seller adds a product
document.getElementById("productForm")
    .addEventListener("submit", async (event) => {

        event.preventDefault();

        const productData = {
            name: document.getElementById("productName").value,
            description: document.getElementById("productDescription").value,
            price: Number(document.getElementById("productPrice").value),
            stock: Number(document.getElementById("productStock").value)
        };

        try {
            await apiRequest("/products/", {
                method: "POST",
                body: JSON.stringify(productData)
            });

            showMessage("Product added successfully!");

            event.target.reset();

            await loadProducts();

        } catch (error) {
            showMessage(error.message, true);
        }
    });


// 6. Logout

logoutBtn.addEventListener("click", async () => {

    try {
        if (refreshToken) {
            await apiRequest("/auth/logout", {
                method: "POST",
                body: JSON.stringify({
                    refresh_token: refreshToken
                })
            });
        }

        showMessage("Logged out successfully.");

    } catch (error) {
        showMessage(
            "Could not confirm server logout. Local session cleared.",
            true
        );

    } finally {
        clearTokens();

        currentUser = null;

        accountSection.hidden = true;
        sellerSection.hidden = true;
        logoutBtn.hidden = true;
    }
});


// Load products and restore account when page opens
loadProducts();
