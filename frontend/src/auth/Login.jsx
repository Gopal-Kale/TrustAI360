
import { useState } from "react";
import { supabase } from "../lib/supabase";

function Login() {
  const [formData, setFormData] = useState({
    email: "",
    password: "",
  });

  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [isPasswordFocused, setIsPasswordFocused] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setMessage("");
    setLoading(true);

    try {
      const { error } = await supabase.auth.signInWithPassword({
        email: formData.email,
        password: formData.password,
      });

      if (error) throw error;

      setMessage("Login successful! Welcome to TrustAI 360.");

      setFormData({
        email: "",
        password: "",
      });
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-form">

      <div
        className={`panda-container ${
          isPasswordFocused ? "panda-covering" : "panda-watching"
        }`}
        aria-hidden="true"
      >
        <div className="panda">
          <div className="panda-ear panda-ear-left" />
          <div className="panda-ear panda-ear-right" />

          <div className="panda-face">
            <div className="panda-eye-patch panda-eye-left">
              <span className="panda-eye" />
            </div>

            <div className="panda-eye-patch panda-eye-right">
              <span className="panda-eye" />
            </div>

            <div className="panda-nose" />
            <div className="panda-mouth" />

            <div className="panda-hand panda-hand-left" />
            <div className="panda-hand panda-hand-right" />
          </div>
        </div>

        <span className="panda-caption">
          {isPasswordFocused
            ? "Privacy mode 🙈"
            : "Hello! Welcome back"}
        </span>
      </div>

      <form onSubmit={handleLogin}>
        <input
          type="email"
          name="email"
          placeholder="Email Address"
          value={formData.email}
          onChange={handleChange}
          autoComplete="email"
          required
        />

        <input
          type="password"
          name="password"
          placeholder="Password"
          value={formData.password}
          onChange={handleChange}
          onFocus={() => setIsPasswordFocused(true)}
          onBlur={() => setIsPasswordFocused(false)}
          autoComplete="current-password"
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? "Signing in..." : "Sign In →"}
        </button>
      </form>

      {message && (
        <p className="login-message" role="status">
          {message}
        </p>
      )}
    </div>
  );
}

export default Login;
