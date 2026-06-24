/*
 * © 2026 Вахнин А. Н.
 * Система прогнозирования цен на недвижимость
 * Разработано в рамках выпускной квалификационной работы
 */

import L from "leaflet";
import { useEffect } from "react";
import {
  Circle,
  MapContainer,
  Marker,
  TileLayer,
  useMap,
  useMapEvents,
} from "react-leaflet";
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";
import "leaflet/dist/leaflet.css";

type Props = {
  lat: number;
  lon: number;
  onChange: (lat: number, lon: number) => void;
};

const nizhnyNovgorod: [number, number] = [56.2965, 43.9361];

const selectedMarkerIcon = L.icon({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

function ClickHandler({ onChange }: { onChange: Props["onChange"] }) {
  useMapEvents({
    click(event) {
      onChange(event.latlng.lat, event.latlng.lng);
    },
  });

  return null;
}

function KeepMarkerInView({ lat, lon }: Pick<Props, "lat" | "lon">) {
  const map = useMap();

  useEffect(() => {
    map.panTo([lat, lon], { animate: true });
  }, [lat, lon, map]);

  return null;
}

export function NnMap({ lat, lon, onChange }: Props) {
  const position: [number, number] = [lat, lon];

  return (
    <>
      <div className="mapShell">
        <MapContainer
          center={nizhnyNovgorod}
          zoom={11}
          minZoom={7}
          maxZoom={18}
          className="map"
          scrollWheelZoom
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          <ClickHandler onChange={onChange} />
          <KeepMarkerInView lat={lat} lon={lon} />

          <Circle
            center={position}
            radius={1000}
            pathOptions={{
              color: "#38bdf8",
              fillColor: "#38bdf8",
              fillOpacity: 0.14,
              opacity: 0.72,
              weight: 2,
            }}
          />
          <Marker position={position} icon={selectedMarkerIcon} />
        </MapContainer>
        <div className="mapBottomOverlay" aria-hidden="true" />
      </div>

      <div className="mapFooter">
        <span>Выбранная точка</span>
        <strong>
          {lat.toFixed(6)}, {lon.toFixed(6)}
        </strong>
      </div>
      <p className="mapHint">
        Координаты используются сервером для расчёта геопризнаков и инфраструктуры.
      </p>
    </>
  );
}
