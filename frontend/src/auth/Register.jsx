
import { useState } from "react";
import { supabase } from "../lib/supabase";

function Register() {
  const [formData, setFormData] = useState({
    displayName: "",
    email: "",
    password: "",
  });

  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setMessage("");

    if (formData.password.length < 8) {
      setMessage("Password must contain at least 8 characters.");
      return;
    }

    setLoading(true);

    try {
      const { data, error } = await supabase.auth.signUp({
        email: formData.email,
        password: formData.password,
        options: {
          data: {
            display_name: formData.displayName,
          },
        },
      });

      if (error) throw error;

      setMessage(
        data.session
          ? "Account created successfully! Welcome to TrustAI 360."
          : "Account created! Please verify your email before logging in."
      );

      setFormData({
        displayName: "",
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
    <div className="register-form">

      <form onSubmit={handleRegister}>
        <input
          type="text"
          name="displayName"
          placeholder="Full Name"
          value={formData.displayName}
          onChange={handleChange}
          autoComplete="name"
          required
        />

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
          placeholder="Password (minimum 8 characters)"
          value={formData.password}
          onChange={handleChange}
          autoComplete="new-password"
          minLength={8}
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? "Creating Account..." : "Create Account →"}
        </button>
      </form>

      {message && (
        <p className="register-message" role="status">
          {message}
        </p>
      )}
    </div>
  );
}

export default Register;
