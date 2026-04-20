import React, { useMemo, useEffect, useRef } from "react";
import L from "leaflet";
import { MapContainer, Marker, Popup, TileLayer, useMap, CircleMarker } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

// Fix default marker icons
const defaultIcon = L.icon({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});
L.Marker.prototype.options.icon = defaultIcon;

const selectedIcon = L.icon({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
  iconSize: [32, 52],
  iconAnchor: [16, 52],
  popupAnchor: [1, -44],
  shadowSize: [52, 52],
});

// Component that flies the map to selected restaurant
function MapFlyTo({ center, zoom }) {
  const map = useMap();
  useEffect(() => {
    if (center) map.flyTo(center, zoom, { duration: 0.8 });
  }, [center, zoom]);
  return null;
}

export default function Map({ restaurants, selectedRestaurant, userLocation, onSelectRestaurant }) {
  const HUST = [21.0050, 105.8448];

  const center = useMemo(() => {
    if (selectedRestaurant?.latitude && selectedRestaurant?.longitude)
      return [selectedRestaurant.latitude, selectedRestaurant.longitude];
    if (userLocation?.latitude && userLocation?.longitude)
      return [userLocation.latitude, userLocation.longitude];
    return HUST;
  }, [selectedRestaurant, userLocation]);

  const flyZoom = selectedRestaurant ? 16 : 14;

  return (
    <div style={{ height: "100%", minHeight: "calc(100vh - 60px)", position: "relative" }}>
      <MapContainer
        center={HUST}
        zoom={14}
        style={{ height: "100%", width: "100%", minHeight: "calc(100vh - 60px)" }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        <MapFlyTo center={center} zoom={flyZoom} />

        {/* User / HUST location marker */}
        {userLocation?.latitude && userLocation?.longitude && (
          <>
            <CircleMarker
              center={[userLocation.latitude, userLocation.longitude]}
              radius={10}
              pathOptions={{ color: "#2563eb", fillColor: "#3b82f6", fillOpacity: 0.6, weight: 2 }}
            >
              <Popup>
                <strong>📍 Vị trí của bạn</strong>
                <br />
                {userLocation.latitude.toFixed(5)}, {userLocation.longitude.toFixed(5)}
              </Popup>
            </CircleMarker>
            <CircleMarker
              center={[userLocation.latitude, userLocation.longitude]}
              radius={22}
              pathOptions={{ color: "#3b82f6", fillColor: "#3b82f6", fillOpacity: 0.1, weight: 1.5, dashArray: "4 4" }}
            />
          </>
        )}

        {/* Restaurant markers */}
        {restaurants.map((r, idx) => {
          const isSelected = selectedRestaurant?.id === r.id;
          return (
            <Marker
              key={r.id}
              position={[r.latitude, r.longitude]}
              icon={isSelected ? selectedIcon : defaultIcon}
              zIndexOffset={isSelected ? 1000 : idx === 0 ? 500 : 0}
              eventHandlers={{ click: () => onSelectRestaurant?.(r) }}
            >
              <Popup maxWidth={260}>
                <div style={{ lineHeight: 1.5 }}>
                  <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 4 }}>{r.name}</div>
                  {r.cuisine && (
                    <div style={{ fontSize: 12, color: "#555", marginBottom: 3 }}>
                      🍴 {r.cuisine}
                    </div>
                  )}
                  {r.address && (
                    <div style={{ fontSize: 12, color: "#555", marginBottom: 3 }}>
                      📍 {r.address}
                    </div>
                  )}
                  <div style={{ display: "flex", gap: 10, marginTop: 5, fontSize: 12 }}>
                    {r.rating != null && <span>⭐ {r.rating.toFixed(1)}</span>}
                    {r.distance_km != null && <span>🗺 {r.distance_km.toFixed(1)} km</span>}
                    {r.price_level != null && <span>💰 {"●".repeat(r.price_level)}</span>}
                  </div>
                </div>
              </Popup>
            </Marker>
          );
        })}
      </MapContainer>

      {/* Legend overlay */}
      <div style={{
        position: "absolute",
        bottom: 24,
        left: 16,
        zIndex: 1000,
        background: "rgba(255,255,255,0.95)",
        borderRadius: 10,
        padding: "8px 14px",
        boxShadow: "0 2px 8px rgba(0,0,0,0.15)",
        fontSize: 12,
        pointerEvents: "none",
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 4 }}>
          <div style={{ width: 12, height: 12, borderRadius: "50%", background: "#3b82f6" }} />
          <span>Vị trí của bạn</span>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <img src={markerIcon} style={{ width: 10, height: 16 }} />
          <span>Nhà hàng · {restaurants.length} kết quả</span>
        </div>
      </div>
    </div>
  );
}
