
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem("access_token");

  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Something went wrong"
    );
  }

  return data;
}

// Authentication
export async function loginUser(email, password) {
  const data = await apiRequest("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });

  localStorage.setItem("access_token", data.access_token);
  return data;
}

export async function signupUser(userDetails) {
  const data = await apiRequest("/auth/signup", {
    method: "POST",
    body: JSON.stringify(userDetails),
  });

  localStorage.setItem("access_token", data.access_token);
  return data;
}

export function logoutUser() {
  localStorage.removeItem("access_token");
}

// Restaurants and menu
export async function getRestaurants(city = "") {
  const query = city
    ? `?city=${encodeURIComponent(city)}`
    : "";

  return apiRequest(`/restaurants/${query}`);
}

export async function getMenu(restaurantId) {
  return apiRequest(`/menu/${restaurantId}`);
}

// Cart
export async function addToCart(dishId, quantity = 1) {
  return apiRequest("/cart/add", {
    method: "POST",
    body: JSON.stringify({
      dish_id: dishId,
      quantity,
    }),
  });
}

export async function getCart() {
  return apiRequest("/cart/");
}

export async function updateCartItem(dishId, quantity) {
  return apiRequest(`/cart/update/${dishId}`, {
    method: "PUT",
    body: JSON.stringify({ quantity }),
  });
}

// Orders
export async function previewOrder() {
  return apiRequest("/orders/preview", {
    method: "POST",
  });
}

export async function placeOrder(confirmationId) {
  return apiRequest("/orders/place", {
    method: "POST",
    body: JSON.stringify({
      confirmation_id: confirmationId,
    }),
  });
}

export async function trackOrder(orderId) {
  return apiRequest(`/orders/track/${orderId}`);
}

export async function cancelOrder(orderId) {
  return apiRequest(`/orders/cancel/${orderId}`, {
    method: "POST",
  });
}

// Gemini AI Chat with conversation history
export async function sendChatMessage(message, history = []) {
  const conversationHistory = history.map((item) => ({
    role: item.role,
    content: item.text,
    tool_results: item.toolResults || [],
  }));

  return apiRequest("/chat/", {
    method: "POST",
    body: JSON.stringify({
      message,
      history: conversationHistory,
    }),
  });
}
