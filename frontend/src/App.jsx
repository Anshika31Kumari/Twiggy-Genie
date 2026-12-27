
import { useState, useEffect } from "react";
import "./App.css";

import {
  loginUser,
  signupUser,
  logoutUser,
  getCart,
  previewOrder,
  placeOrder,
  trackOrder,
  cancelOrder,
  sendChatMessage,
} from "./api";

function App() {
  const [authMode, setAuthMode] = useState("login");

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [city, setCity] = useState("");
  const [address, setAddress] = useState("");
  const [diet, setDiet] = useState("veg");
  const [allergens, setAllergens] = useState("");
  const [budget, setBudget] = useState("500");

  const [loggedIn, setLoggedIn] = useState(
    Boolean(localStorage.getItem("access_token"))
  );

  const [userName, setUserName] = useState("Food Explorer");
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [cart, setCart] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [pendingConfirmation, setPendingConfirmation] = useState(null);

  const addMessage = (role, text, extra = {}) => {
    setMessages((previous) => [
      ...previous,
      { role, text, ...extra },
    ]);
  };

  const refreshCart = async () => {
    const data = await getCart();
    const items = data.items || [];
    const amount = data.total_amount || 0;

    setCart(items);
    setTotal(amount);

    return { items, amount };
  };

  useEffect(() => {
    if (loggedIn) {
      refreshCart().catch((error) => {
        addMessage("assistant", `⚠️ ${error.message}`);
      });
    }
  }, [loggedIn]);

  const handleAuth = async (event) => {
    event.preventDefault();
    setLoading(true);

    try {
      if (authMode === "login") {
        await loginUser(email, password);
        setUserName(email.split("@")[0]);
      } else {
        const userDetails = {
          name: name.trim(),
          email: email.trim(),
          password,
          city: city.trim(),
          address: address.trim(),
          diet,
          allergens: allergens
            .split(",")
            .map((item) => item.trim().toLowerCase())
            .filter(Boolean),
          default_budget: Number(budget),
        };

        await signupUser(userDetails);
        setUserName(name.trim());
      }

      setLoggedIn(true);
      setMessages([
        {
          role: "assistant",
          text: "Welcome to Twiggy Genie! 👋 Tell me what you would like to eat.",
        },
      ]);
    } catch (error) {
      alert(error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logoutUser();
    setLoggedIn(false);
    setCart([]);
    setTotal(0);
    setMessages([]);
    setPendingConfirmation(null);
    setEmail("");
    setPassword("");
  };

  const handleNewChat = () => {
    setMessages([]);
    setPendingConfirmation(null);
    setMessage("");
  };

  const handlePreview = async () => {
    try {
      const data = await previewOrder();

      if (!data.confirmation_id) {
        addMessage("assistant", "⚠️ Could not generate order confirmation.");
        return;
      }

      setPendingConfirmation(data.confirmation_id);

      const itemText = (data.items || [])
        .map((item) => `${item.dish_name} × ${item.quantity} = ₹${item.subtotal}`)
        .join("\n");

      addMessage(
        "assistant",
        `📋 Order Preview\n\nRestaurant: ${data.restaurant}\n\n${itemText}\n\nTotal: ₹${data.total_amount}\nDelivery address: ${data.delivery_address}\n\nReply YES to confirm your order, or NO to cancel.`
      );
    } catch (error) {
      addMessage("assistant", `⚠️ ${error.message}`);
    }
  };

  const handleSend = async () => {
    const text = message.trim();
    if (!text || loading) return;

    const conversationHistory = messages.map((item) => ({
      role: item.role,
      text: item.text,
      toolResults: item.toolResults || [],
    }));

    addMessage("user", text);
    setMessage("");
    setLoading(true);

    try {
      const lower = text.toLowerCase().trim();
      const normalized = lower.replace(/[.,!?]/g, "");

      if (
        pendingConfirmation &&
        ["yes", "confirm", "place order", "yes place my order"].includes(normalized)
      ) {
        const result = await placeOrder(pendingConfirmation);
        setPendingConfirmation(null);
        await refreshCart();

        addMessage(
          "assistant",
          `🎉 Order placed successfully!\nOrder ID: ${result.order_id}\nStatus: ${result.status}\nTotal: ₹${result.total_amount}`
        );
      } else if (
        pendingConfirmation &&
        ["no", "cancel"].includes(normalized)
      ) {
        setPendingConfirmation(null);
        addMessage("assistant", "Order confirmation cancelled. Your cart has not been ordered.");
      } else if (lower.includes("track")) {
        const match = text.match(/\b\d+\b/);

        if (!match) {
          addMessage("assistant", "Please provide your order ID. Example: Track order 4.");
        } else {
          const result = await trackOrder(match[0]);
          addMessage(
            "assistant",
            `📦 Order Tracking\n\nOrder ID: ${result.order_id}\nStatus: ${result.status}\nTotal: ₹${result.total_amount ?? "Not available"}`
          );
        }
      } else if (
        lower.includes("cancel order") ||
        lower.includes("cancel my order")
      ) {
        const match = text.match(/\b\d+\b/);

        if (!match) {
          addMessage("assistant", "Please provide your order ID. Example: Cancel order 4.");
        } else {
          const result = await cancelOrder(match[0]);
          addMessage(
            "assistant",
            `Order cancellation response:\nOrder ID: ${match[0]}\n${result.message || result.status || "Request processed successfully."}`
          );
        }
      } else {
        const data = await sendChatMessage(text, conversationHistory);
        const toolResults = data.tool_results || [];

        const cartWasChanged = toolResults.some(
          (item) => item.tool === "add_to_cart" && !item.result?.error
        );

        const previewResult = toolResults.find(
          (item) => item.tool === "preview_order" && item.result?.confirmation_id
        );

        if (previewResult) {
          setPendingConfirmation(previewResult.result.confirmation_id);
        }

        if (
          toolResults.some(
            (item) => item.tool === "preview_order" && item.result?.error
          )
        ) {
          setPendingConfirmation(null);
        }

        const cartWasViewed = toolResults.some(
          (item) => item.tool === "view_cart"
        );

        if (cartWasChanged || cartWasViewed) {
          await refreshCart();
        }

        const toolNames = [
          ...new Set(toolResults.map((item) => item.tool)),
        ];

        const toolTrace = toolNames.length
          ? `\n\nTools used: ${toolNames.join(", ")}`
          : "";

        addMessage(
          "assistant",
          `${data.reply || "I could not generate a response."}${toolTrace}`,
          { toolResults }
        );
      }
    } catch (error) {
      addMessage("assistant", `⚠️ ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  if (!loggedIn) {
    return (
      <div className="app auth-screen">
        <main className="auth-main">
          <form className="auth-card" onSubmit={handleAuth}>
            <div className="brand auth-brand">
              <div className="brand-icon">🍜</div>
              <div>
                <h2>Twiggy Genie</h2>
                <span>YOUR AI FOOD COMPANION</span>
              </div>
            </div>

            <div className="auth-heading">
              <span>WELCOME {authMode === "login" ? "BACK" : "ABOARD"}</span>
              <h1>
                {authMode === "login"
                  ? "Good food starts here."
                  : "Create your account."}
              </h1>
              <p>
                {authMode === "login"
                  ? "Sign in and let your cravings lead the way."
                  : "Join Twiggy Genie and discover your next favourite meal."}
              </p>
            </div>

            <div className="auth-tabs">
              <button
                type="button"
                className={authMode === "login" ? "selected" : ""}
                onClick={() => setAuthMode("login")}
              >
                Sign In
              </button>
              <button
                type="button"
                className={authMode === "signup" ? "selected" : ""}
                onClick={() => setAuthMode("signup")}
              >
                Create Account
              </button>
            </div>

            {authMode === "signup" && (
              <>
                <label>Full name</label>
                <input
                  required
                  minLength={2}
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Enter your full name"
                />
              </>
            )}

            <label>Email address</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
            />

            <label>Password</label>
            <input
              type="password"
              required
              minLength={authMode === "signup" ? 8 : undefined}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
            />

            {authMode === "signup" && (
              <>
                <label>City</label>
                <input
                  required
                  value={city}
                  onChange={(e) => setCity(e.target.value)}
                  placeholder="e.g. Bengaluru"
                />

                <label>Delivery address</label>
                <textarea
                  required
                  value={address}
                  onChange={(e) => setAddress(e.target.value)}
                  placeholder="Enter your delivery address"
                  rows={2}
                />

                <label>Food preference</label>
                <select value={diet} onChange={(e) => setDiet(e.target.value)}>
                  <option value="veg">Vegetarian</option>
                  <option value="nonveg">Non-Vegetarian</option>
                  <option value="jain">Jain</option>
                  <option value="eggetarian">Eggetarian</option>
                </select>

                <label>Allergies (optional)</label>
                <input
                  value={allergens}
                  onChange={(e) => setAllergens(e.target.value)}
                  placeholder="e.g. peanuts, dairy"
                />

                <label>Default budget (₹)</label>
                <input
                  type="number"
                  min="1"
                  required
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                />
              </>
            )}

            <button className="auth-submit" type="submit" disabled={loading}>
              {loading
                ? "Please wait..."
                : authMode === "login"
                ? "Sign in to Twiggy →"
                : "Create my account →"}
            </button>

            <p className="auth-switch">
              {authMode === "login"
                ? "New to Twiggy Genie? "
                : "Already have an account? "}
              <button
                type="button"
                onClick={() => setAuthMode(authMode === "login" ? "signup" : "login")}
              >
                {authMode === "login" ? "Create account" : "Sign in"}
              </button>
            </p>

            <div className="auth-footnote">✦ Smart ordering, powered by AI</div>
          </form>
        </main>
      </div>
    );
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">🍜</div>
          <div>
            <h2>Twiggy Genie</h2>
            <span>AI FOOD ASSISTANT</span>
          </div>
        </div>

        <button className="new-chat" onClick={handleNewChat}>
          + New Chat
        </button>

        <div className="sidebar-label">YOUR SPACE</div>
        <div className="sidebar-link active">✦ AI Food Assistant</div>

        <div className="sidebar-bottom">
          <div className="profile-avatar">A</div>
          <div>
            <strong>{userName}</strong>
            <span>Logged in</span>
          </div>
          <button className="logout-button" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h3>AI Food Assistant</h3>
            <span>Order food through natural conversation</span>
          </div>
          <div className="connection-status">
            <span className="status-dot"></span>
            Connected
          </div>
        </header>

        <section className="chat-area">
          {messages.length === 0 && (
            <div className="welcome">
              <div className="welcome-icon">🍽️</div>
              <h1>Your cravings, <span>our command.</span></h1>
              <p>Tell me what you're hungry for. I'll help you find it.</p>

              <div className="suggestions">
                {[
                  "Find vegetarian restaurants in Bengaluru",
                  "Show me the menu of R001",
                  "I want something spicy",
                  "Show my cart",
                ].map((item) => (
                  <button key={item} onClick={() => setMessage(item)}>
                    {item}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="messages">
            {messages.map((item, index) => (
              <div className={`message-row ${item.role}`} key={index}>
                <div className="message-avatar">
                  {item.role === "assistant" ? "🍜" : "A"}
                </div>
                <div className="message-bubble" style={{ whiteSpace: "pre-wrap" }}>
                  {item.text}
                </div>
              </div>
            ))}

            {loading && (
              <div className="message-row assistant">
                <div className="message-avatar">🍜</div>
                <div className="message-bubble">Twiggy Genie is thinking...</div>
              </div>
            )}
          </div>

          <div className="chat-input-area">
            <div className="chat-input">
              <input
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") handleSend();
                }}
                placeholder="Try: Find spicy vegetarian food..."
              />
              <button onClick={handleSend} disabled={!message.trim() || loading}>
                {loading ? "…" : "↑"}
              </button>
            </div>
            <p>Powered by Gemini AI · Twiggy Commerce API</p>
          </div>
        </section>
      </main>

      <aside className="cart-panel">
        <div className="cart-heading">
          <div>
            <h3>Your Cart</h3>
            <span>{cart.length} item types</span>
          </div>
          <span className="cart-icon">🛒</span>
        </div>

        {cart.length === 0 ? (
          <div className="empty-cart">
            <div>🛍️</div>
            <h4>Your cart is empty</h4>
            <p>Your delicious discoveries will appear here.</p>
          </div>
        ) : (
          <div className="cart-items">
            {cart.map((item) => (
              <div className="cart-item" key={item.dish_id}>
                <div>
                  <strong>{item.dish_name}</strong>
                  <span>₹{item.unit_price} × {item.quantity}</span>
                </div>
                <b>₹{item.subtotal}</b>
              </div>
            ))}

            <div className="cart-total">
              <span>Total</span>
              <strong>₹{total}</strong>
            </div>

            <button
              className="preview-button"
              onClick={handlePreview}
              disabled={loading}
            >
              Preview Order
            </button>
          </div>
        )}

        <div className="cart-footer">
          <span>SECURE ORDERING</span>
          <p>Powered by Twiggy Commerce API</p>
        </div>
      </aside>
    </div>
  );
}

export default App;
