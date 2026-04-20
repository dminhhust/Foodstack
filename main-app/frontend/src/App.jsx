import React, { useState } from "react";
import Chat from "./components/Chat";
import Map from "./components/Map";
import RestaurantList from "./components/RestaurantList";

const HUST = { latitude: 21.0050, longitude: 105.8448 };

export default function App() {
  const [restaurants, setRestaurants] = useState([]);
  const [selectedRestaurant, setSelectedRestaurant] = useState(null);
  const [userLocation, setUserLocation] = useState(HUST);

  return (
    <div style={{ minHeight: "100vh", background: "#f5f6fa", fontFamily: "'Segoe UI', Arial, sans-serif" }}>
      {/* Header */}
      <header style={{
        background: "linear-gradient(135deg, #e05a2b 0%, #c0392b 100%)",
        color: "#fff",
        padding: "14px 24px",
        display: "flex",
        alignItems: "center",
        gap: 12,
        boxShadow: "0 2px 8px rgba(0,0,0,0.18)"
      }}>
        <span style={{ fontSize: 28 }}>🍜</span>
        <div>
          <div style={{ fontWeight: 800, fontSize: 22, letterSpacing: 0.5 }}>FoodStack</div>
          <div style={{ fontSize: 12, opacity: 0.85 }}>AI Restaurant Finder · Hanoi University of Science & Technology</div>
        </div>
      </header>

      {/* Main layout */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "minmax(340px, 420px) 1fr",
        gap: 0,
        minHeight: "calc(100vh - 60px)",
      }}>
        {/* Left sidebar */}
        <aside style={{
          background: "#fff",
          borderRight: "1px solid #e8eaed",
          display: "flex",
          flexDirection: "column",
          overflow: "hidden",
        }}>
          <div style={{ padding: "16px 16px 0", flex: "0 0 auto" }}>
            <Chat
              onResults={(rows) => {
                setRestaurants(rows);
                if (rows.length) setSelectedRestaurant(rows[0]);
              }}
              onLocationChange={setUserLocation}
              defaultLocation={HUST}
            />
          </div>
          <div style={{ flex: 1, overflowY: "auto", padding: "0 16px 16px" }}>
            <RestaurantList
              restaurants={restaurants}
              selected={selectedRestaurant}
              onSelect={setSelectedRestaurant}
            />
          </div>
        </aside>

        {/* Map panel */}
        <main style={{ position: "relative", background: "#e8eaed" }}>
          <Map
            restaurants={restaurants}
            selectedRestaurant={selectedRestaurant}
            userLocation={userLocation}
            onSelectRestaurant={setSelectedRestaurant}
          />
        </main>
      </div>
    </div>
  );
}
