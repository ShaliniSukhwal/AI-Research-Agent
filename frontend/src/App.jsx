import { useState, useEffect } from "react";
import "./App.css";
import {
  Routes,
  Route,
  Navigate,
  useNavigate,
} from "react-router-dom";

import Chat from "./Chat";
import AdminDashboard from "./AdminDashboard";

function Login() {
  // React State
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const navigate = useNavigate();

  // Login API Function
  const handleLogin = async (event) => {
    event.preventDefault();
    setMessage("");
    

    try {
      const response = await fetch(
        "http://127.0.0.1:8001/auth/login",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            email,
            password,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        setMessage(
          typeof data.detail === "string"
            ? data.detail
            : "Login failed"
        );
        return;
      }

      localStorage.setItem("token", data.access_token);

      setMessage("Login successful");
      window.location.replace("/");
    } catch (error) {
      console.error(error);
      setMessage("Unable to connect to server");
    }
  };

  // Login UI
  return (
    <div className="login-page">
      <div className="login-card">
        <h1>AI Research Agent</h1>
        <p>Sign in to continue</p>

        <form onSubmit={handleLogin}>
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button type="submit">
            Sign In
          </button>
        </form>

        {message && (
          <p className="login-message">{message}</p>
        )}
      </div>
    </div>
  );
}

function App() {
  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("token");

    if (!token) {
      setChecking(false);
      return;
    }

    fetch("http://127.0.0.1:8001/auth/me", {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })
      .then((response) => {
        if (!response.ok) throw new Error("Unauthorized");
        return response.json();
      })
      .then((data) => {
        localStorage.setItem("user_id", String(data.id));
        setUser(data);
      })
      .catch(() => {
        localStorage.removeItem("token");
        localStorage.removeItem("user_id");
        setUser(null);
      })
      .finally(() => setChecking(false));
  }, []);

  if (checking) return <p>Loading...</p>;

  return (
    <Routes>
      <Route
        path="/"
        element={
          <Navigate
            to={user?.role === "admin" ? "/admin" : user ? "/chat" : "/login"}
            replace
          />
        }
      />

      <Route path="/login" element={<Login />} />

      <Route
        path="/chat"
        element={
          user ? (
            <Chat key={user.id} userId={user.id} userRole={user.role} />
          ) : (
            <Navigate to="/login" replace />
          )
        }
      />

      <Route
        path="/admin"
        element={
          user?.role === "admin"
            ? <AdminDashboard />
            : <Navigate to={user ? "/chat" : "/login"} replace />
        }
      />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;