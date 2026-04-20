import React, { useState, useRef, useEffect } from "react";

// ── Runtime API base URL ─────────────────────────────────────────────────────
// Priority:
//   1. VITE_API_URL build-time env var  (set in .env.local or exported before npm run dev)
//   2. window.__API_BASE__ runtime injection (optional)
//   3. Empty string = same origin — works when Vite proxy forwards /api → backend
const API_BASE =
  import.meta.env.VITE_API_URL ||
  window.__API_BASE__ ||
  "";
// ─────────────────────────────────────────────────────────────────────────────

const BTN = {
  background: "linear-gradient(135deg, #e05a2b 0%, #c0392b 100%)",
  color: "#fff",
  border: "none",
  borderRadius: 8,
  padding: "10px 20px",
  fontWeight: 700,
  fontSize: 14,
  cursor: "pointer",
  transition: "opacity 0.15s",
};

const INPUT = {
  width: "100%",
  border: "1px solid #dde1e7",
  borderRadius: 8,
  padding: "9px 12px",
  fontSize: 14,
  outline: "none",
  boxSizing: "border-box",
  background: "#f9fafb",
};

export default function Chat({ onResults, onLocationChange, defaultLocation }) {
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [answer, setAnswer] = useState("");
  const [latitude, setLatitude] = useState(defaultLocation?.latitude ?? "");
  const [longitude, setLongitude] = useState(defaultLocation?.longitude ?? "");
  const [maxDistanceKm, setMaxDistanceKm] = useState(5);
  const [locLabel, setLocLabel] = useState("HUST (default)");
  const [error, setError] = useState("");
  const textareaRef = useRef(null);

  useEffect(() => {
    if (defaultLocation) {
      setLatitude(defaultLocation.latitude);
      setLongitude(defaultLocation.longitude);
    }
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!message.trim()) return;
    setLoading(true);
    setError("");
    setAnswer("");
    try {
      const token = localStorage.getItem("access_token") || "";
      const payload = {
        message,
        max_distance_km: Number(maxDistanceKm) || 5,
      };
      if (latitude !== "" && longitude !== "") {
        payload.user_latitude = Number(latitude);
        payload.user_longitude = Number(longitude);
      }
      const res = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `HTTP ${res.status}`);
      }
      const data = await res.json();
      setAnswer(data.answer || "No answer received.");
      onResults?.(data.restaurants || []);
    } catch (err) {
      setError("⚠️ " + (err.message || "Request failed. Is the backend running?"));
    } finally {
      setLoading(false);
    }
  }

  function useMyLocation() {
    if (!navigator.geolocation) {
      setError("Geolocation is not supported by this browser.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const lat = pos.coords.latitude.toFixed(6);
        const lon = pos.coords.longitude.toFixed(6);
        setLatitude(lat);
        setLongitude(lon);
        setLocLabel("My location");
        onLocationChange?.({ latitude: Number(lat), longitude: Number(lon) });
      },
      () => setError("Could not access your location. Please allow location access."),
      { enableHighAccuracy: true, timeout: 10000 }
    );
  }

  function useHUST() {
    setLatitude(21.005);
    setLongitude(105.8448);
    setLocLabel("HUST");
    onLocationChange?.({ latitude: 21.005, longitude: 105.8448 });
  }

  const suggestions = [
    "Pho restaurant near me",
    "Seafood restaurant",
    "Affordable local eatery",
    "Coffee shop near campus",
  ];

  return (
    <div>
      <div style={{ marginBottom: 14 }}>
        <div style={{ fontWeight: 700, fontSize: 16, color: "#1a1a2e", marginBottom: 6 }}>
          🔍 Hỏi AI về ẩm thực
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 10 }}>
          {suggestions.map((s) => (
            <button
              key={s}
              onClick={() => setMessage(s)}
              style={{
                background: "#fff5f2",
                color: "#c0392b",
                border: "1px solid #f2b8a0",
                borderRadius: 20,
                padding: "4px 12px",
                fontSize: 12,
                cursor: "pointer",
                fontWeight: 500,
              }}
            >
              {s}
            </button>
          ))}
        </div>
        <textarea
          ref={textareaRef}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSubmit(e); } }}
          placeholder="Ví dụ: Tìm quán phở ngon, giá rẻ, gần Bách Khoa..."
          rows={3}
          style={{ ...INPUT, resize: "vertical", lineHeight: 1.5 }}
        />
      </div>

      {/* Location */}
      <div style={{ background: "#f5f6fa", borderRadius: 10, padding: 12, marginBottom: 12 }}>
        <div style={{ fontSize: 12, fontWeight: 600, color: "#555", marginBottom: 8 }}>
          📍 Vị trí của bạn
        </div>
        <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
          <button
            type="button"
            onClick={useHUST}
            style={{
              ...BTN,
              background: "#fff",
              color: "#c0392b",
              border: "1.5px solid #c0392b",
              padding: "7px 12px",
              fontSize: 12,
              flex: 1,
            }}
          >
            🏫 HUST
          </button>
          <button
            type="button"
            onClick={useMyLocation}
            style={{
              ...BTN,
              background: "#fff",
              color: "#2563eb",
              border: "1.5px solid #2563eb",
              padding: "7px 12px",
              fontSize: 12,
              flex: 1,
            }}
          >
            📡 Vị trí của tôi
          </button>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginBottom: 8 }}>
          <div>
            <div style={{ fontSize: 11, color: "#888", marginBottom: 3 }}>Latitude</div>
            <input
              value={latitude}
              onChange={(e) => setLatitude(e.target.value)}
              placeholder="21.0050"
              style={{ ...INPUT, fontSize: 13 }}
            />
          </div>
          <div>
            <div style={{ fontSize: 11, color: "#888", marginBottom: 3 }}>Longitude</div>
            <input
              value={longitude}
              onChange={(e) => setLongitude(e.target.value)}
              placeholder="105.8448"
              style={{ ...INPUT, fontSize: 13 }}
            />
          </div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div style={{ fontSize: 11, color: "#888", whiteSpace: "nowrap" }}>Bán kính (km)</div>
          <input
            type="range"
            min="0.5"
            max="10"
            step="0.5"
            value={maxDistanceKm}
            onChange={(e) => setMaxDistanceKm(e.target.value)}
            style={{ flex: 1 }}
          />
          <div style={{
            minWidth: 36,
            textAlign: "center",
            fontWeight: 700,
            fontSize: 14,
            color: "#c0392b",
            background: "#fff5f2",
            borderRadius: 6,
            padding: "2px 6px",
          }}>
            {maxDistanceKm}
          </div>
        </div>
        {locLabel && (
          <div style={{ fontSize: 11, color: "#27ae60", marginTop: 6 }}>
            ✓ {locLabel} · {latitude} , {longitude}
          </div>
        )}
      </div>

      <button
        onClick={handleSubmit}
        disabled={loading || !message.trim()}
        style={{
          ...BTN,
          width: "100%",
          padding: "11px",
          fontSize: 15,
          opacity: loading || !message.trim() ? 0.6 : 1,
          marginBottom: 12,
        }}
      >
        {loading ? "⏳ Đang tìm kiếm..." : "🚀 Tìm kiếm"}
      </button>

      {error && (
        <div style={{
          background: "#fff5f5",
          border: "1px solid #fca5a5",
          borderRadius: 8,
          padding: "10px 12px",
          color: "#dc2626",
          fontSize: 13,
          marginBottom: 10,
        }}>
          {error}
        </div>
      )}

      {answer && (
        <div style={{
          background: "#f0fdf4",
          border: "1px solid #86efac",
          borderRadius: 10,
          padding: "12px 14px",
          fontSize: 14,
          color: "#166534",
          lineHeight: 1.6,
          whiteSpace: "pre-wrap",
          marginBottom: 8,
        }}>
          <div style={{ fontWeight: 700, marginBottom: 6, fontSize: 13, color: "#15803d" }}>
            💬 Gợi ý từ AI
          </div>
          {answer}
        </div>
      )}
    </div>
  );
}
