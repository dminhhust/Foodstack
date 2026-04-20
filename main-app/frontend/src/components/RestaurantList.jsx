import React from "react";

const CUISINE_EMOJI = {
  vietnamese: "🇻🇳",
  pho: "🍜",
  noodle: "🍜",
  japanese: "🍱",
  ramen: "🍜",
  korean: "🥘",
  chinese: "🥢",
  pizza: "🍕",
  italian: "🍝",
  thai: "🌶️",
  seafood: "🦞",
  hotpot: "🫕",
  buffet: "🍽️",
  barbecue: "🔥",
  grill: "🔥",
  cafe: "☕",
  coffee: "☕",
  drinks: "🧋",
  dessert: "🍮",
  salad: "🥗",
  healthy: "🥗",
  vegan: "🌿",
  vegetarian: "🌿",
  fast_food: "🍔",
  american: "🍔",
  chicken: "🍗",
  steak_house: "🥩",
  western: "🥩",
  sandwich: "🥪",
  indian: "🍛",
  french: "🥐",
  regional: "🍲",
};

function cuisineEmoji(cuisine) {
  if (!cuisine) return "🍴";
  const lower = cuisine.toLowerCase();
  for (const [key, emoji] of Object.entries(CUISINE_EMOJI)) {
    if (lower.includes(key)) return emoji;
  }
  return "🍴";
}

function PriceDots({ level }) {
  if (level == null) return <span style={{ color: "#aaa", fontSize: 12 }}>–</span>;
  const filled = Math.min(Math.max(parseInt(level), 0), 4);
  return (
    <span title={`Price level ${filled}/4`}>
      {"●".repeat(filled)}<span style={{ color: "#ddd" }}>{"●".repeat(4 - filled)}</span>
    </span>
  );
}

function Stars({ rating }) {
  if (rating == null) return <span style={{ color: "#aaa", fontSize: 12 }}>No rating</span>;
  const r = Math.round(rating * 2) / 2;
  return (
    <span title={`${rating.toFixed(1)} / 5`} style={{ color: "#f59e0b" }}>
      {"★".repeat(Math.floor(r))}
      {r % 1 ? "½" : ""}
      <span style={{ color: "#e5e7eb" }}>{"★".repeat(5 - Math.ceil(r))}</span>
      <span style={{ color: "#555", fontSize: 11, marginLeft: 4 }}>{rating.toFixed(1)}</span>
    </span>
  );
}

export default function RestaurantList({ restaurants, selected, onSelect }) {
  if (!restaurants.length) {
    return (
      <div style={{
        marginTop: 16,
        padding: "20px 0",
        textAlign: "center",
        color: "#aaa",
        fontSize: 14,
      }}>
        <div style={{ fontSize: 36, marginBottom: 8 }}>🍽️</div>
        <div>Hỏi AI để tìm nhà hàng gần bạn</div>
      </div>
    );
  }

  return (
    <div style={{ marginTop: 12 }}>
      <div style={{
        fontWeight: 700,
        fontSize: 14,
        color: "#444",
        marginBottom: 10,
        display: "flex",
        alignItems: "center",
        gap: 6,
      }}>
        📋 Kết quả ({restaurants.length})
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {restaurants.map((r, idx) => {
          const isSelected = selected?.id === r.id;
          return (
            <button
              key={r.id}
              onClick={() => onSelect?.(r)}
              style={{
                textAlign: "left",
                padding: "12px 14px",
                borderRadius: 12,
                border: isSelected ? "2px solid #e05a2b" : "1.5px solid #e8eaed",
                background: isSelected ? "#fff5f2" : "#fff",
                cursor: "pointer",
                transition: "all 0.15s",
                boxShadow: isSelected ? "0 2px 12px rgba(224,90,43,0.12)" : "0 1px 3px rgba(0,0,0,0.05)",
              }}
            >
              <div style={{ display: "flex", alignItems: "flex-start", gap: 10 }}>
                {/* Rank badge */}
                <div style={{
                  minWidth: 28,
                  height: 28,
                  borderRadius: "50%",
                  background: idx === 0 ? "#e05a2b" : idx === 1 ? "#f59e0b" : "#e5e7eb",
                  color: idx < 2 ? "#fff" : "#555",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontWeight: 800,
                  fontSize: 13,
                  flexShrink: 0,
                  marginTop: 1,
                }}>
                  {idx + 1}
                </div>
                <div style={{ flex: 1, minWidth: 0 }}>
                  {/* Name + emoji */}
                  <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 3 }}>
                    <span style={{ fontSize: 18 }}>{cuisineEmoji(r.cuisine)}</span>
                    <span style={{
                      fontWeight: 700,
                      fontSize: 14,
                      color: "#1a1a2e",
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                      whiteSpace: "nowrap",
                    }}>
                      {r.name}
                    </span>
                  </div>

                  {/* Cuisine tags */}
                  {r.cuisine && (
                    <div style={{ display: "flex", flexWrap: "wrap", gap: 4, marginBottom: 5 }}>
                      {r.cuisine.split(",").map((c) => c.trim()).filter(Boolean).map((c) => (
                        <span key={c} style={{
                          background: "#f0f4ff",
                          color: "#3730a3",
                          borderRadius: 12,
                          padding: "1px 8px",
                          fontSize: 11,
                          fontWeight: 500,
                        }}>
                          {c}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Address */}
                  {r.address && (
                    <div style={{
                      fontSize: 12,
                      color: "#666",
                      marginBottom: 5,
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                      whiteSpace: "nowrap",
                    }}>
                      📍 {r.address}
                    </div>
                  )}

                  {/* Stats row */}
                  <div style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
                    <Stars rating={r.rating} />
                    <span style={{ color: "#555", fontSize: 12 }}>
                      💰 <PriceDots level={r.price_level} />
                    </span>
                    {r.distance_km != null && (
                      <span style={{ color: "#27ae60", fontSize: 12, fontWeight: 600 }}>
                        🗺 {r.distance_km.toFixed(1)} km
                      </span>
                    )}
                    {r.score != null && (
                      <span style={{
                        background: "#e8f5e9",
                        color: "#2e7d32",
                        borderRadius: 6,
                        padding: "1px 7px",
                        fontSize: 11,
                        fontWeight: 700,
                      }}>
                        ⭐ {(r.score * 100).toFixed(0)}pts
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
