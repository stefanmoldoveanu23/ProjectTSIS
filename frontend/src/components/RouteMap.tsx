import {
	MapContainer,
	TileLayer,
	Marker,
	Popup,
	Polyline,
} from "react-leaflet";
import type { LatLngExpression } from "leaflet";
import { Icon } from "leaflet";
import "leaflet/dist/leaflet.css";
import type { Route } from "../types";
import { WaypointType } from "../types";

// Fix for default marker icons in React-Leaflet
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

delete (Icon.Default.prototype as any)._getIconUrl;
Icon.Default.mergeOptions({
	iconRetinaUrl: markerIcon2x,
	iconUrl: markerIcon,
	shadowUrl: markerShadow,
});

interface RouteMapProps {
	routes: Route[];
	center?: [number, number];
	zoom?: number;
	height?: string;
}

const COLORS = [
	"#3388ff",
	"#ff3333",
	"#33ff33",
	"#ff33ff",
	"#ffff33",
	"#33ffff",
];

const RouteMap: React.FC<RouteMapProps> = ({
	routes,
	center = [44.4268, 26.1025], // Bucharest center
	zoom = 12,
	height = "600px",
}) => {
	return (
		<MapContainer
			center={center}
			zoom={zoom}
			style={{ height, width: "100%" }}
			scrollWheelZoom={true}
		>
			<TileLayer
				attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
				url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
			/>

			{routes.map((route, routeIndex) => {
				const color = COLORS[routeIndex % COLORS.length];
				const positions: LatLngExpression[] = route.waypoints.map(
					(wp) => [wp.location.lat, wp.location.lng]
				);

				return (
					<div key={route.id}>
						{/* Draw route polyline */}
						<Polyline
							positions={positions}
							color={color}
							weight={3}
							opacity={0.7}
						/>

						{/* Draw waypoint markers */}
						{route.waypoints.map((waypoint, wpIndex) => {
							const isWarehouse =
								waypoint.type === WaypointType.WAREHOUSE;

							return (
								<Marker
									key={`${route.id}-${wpIndex}`}
									position={[
										waypoint.location.lat,
										waypoint.location.lng,
									]}
									icon={
										new Icon({
											iconUrl: isWarehouse
												? "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png"
												: "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png",
											shadowUrl: markerShadow,
											iconSize: [25, 41],
											iconAnchor: [12, 41],
											popupAnchor: [1, -34],
											shadowSize: [41, 41],
										})
									}
								>
									<Popup>
										<div>
											<strong>
												{isWarehouse
													? "Warehouse"
													: `Stop ${wpIndex}`}
											</strong>
											<br />
											{waypoint.location.address && (
												<>
													{waypoint.location.address}
													<br />
												</>
											)}
											{waypoint.package_id && (
												<>
													Package:{" "}
													{waypoint.package_id.substring(
														0,
														8
													)}
													...
													<br />
												</>
											)}
											<small style={{ color }}>
												Route: {route.courier_id}
											</small>
										</div>
									</Popup>
								</Marker>
							);
						})}
					</div>
				);
			})}
		</MapContainer>
	);
};

export default RouteMap;
