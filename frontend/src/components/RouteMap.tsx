import { useEffect, useState } from "react";
import {
	MapContainer,
	TileLayer,
	Marker,
	Popup,
	Polyline,
	CircleMarker,
	useMapEvents,
} from "react-leaflet";
import type { LatLngExpression, LatLngTuple } from "leaflet";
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
	showRealRoutes?: boolean;
}

// Vibrant, distinct colors for routes
const ROUTE_COLORS = [
	"#2563eb", // Blue
	"#dc2626", // Red
	"#16a34a", // Green
	"#9333ea", // Purple
	"#ea580c", // Orange
	"#0891b2", // Cyan
	"#ca8a04", // Yellow
	"#db2777", // Pink
	"#65a30d", // Lime
	"#0284c7", // Sky
	"#c026d3", // Fuchsia
	"#059669", // Emerald
];

// Fetch actual road route from OSRM (Open Source Routing Machine)
async function fetchRoadRoute(
	waypoints: Array<{ lat: number; lng: number }>
): Promise<LatLngExpression[]> {
	if (waypoints.length < 2) {
		return waypoints.map((wp) => [wp.lat, wp.lng] as LatLngExpression);
	}

	// Build OSRM coordinates string (lng,lat format)
	const coords = waypoints.map((wp) => `${wp.lng},${wp.lat}`).join(";");

	try {
		// Use OSRM demo server (for production, use your own OSRM instance)
		const response = await fetch(
			`https://router.project-osrm.org/route/v1/driving/${coords}?overview=full&geometries=geojson`
		);

		if (!response.ok) {
			throw new Error(`OSRM request failed: ${response.status}`);
		}

		const data = await response.json();

		if (data.code !== "Ok" || !data.routes || data.routes.length === 0) {
			throw new Error("No route found");
		}

		// Extract coordinates from GeoJSON geometry
		const geometry = data.routes[0].geometry;
		return geometry.coordinates.map(
			(coord: [number, number]) =>
				[coord[1], coord[0]] as LatLngExpression
		);
	} catch (error) {
		console.warn(
			"Failed to fetch road route, using straight lines:",
			error
		);
		// Fallback to straight lines
		return waypoints.map((wp) => [wp.lat, wp.lng] as LatLngExpression);
	}
}

// Calculate arrow positions along a polyline
function getArrowPositions(
	positions: LatLngExpression[],
	numArrows: number = 3
): Array<{ position: LatLngTuple; angle: number }> {
	if (positions.length < 2) return [];

	const arrows: Array<{ position: LatLngTuple; angle: number }> = [];

	// Calculate total path length
	let totalLength = 0;
	const segments: Array<{
		start: LatLngTuple;
		end: LatLngTuple;
		length: number;
		cumLength: number;
	}> = [];

	for (let i = 0; i < positions.length - 1; i++) {
		const start = positions[i] as LatLngTuple;
		const end = positions[i + 1] as LatLngTuple;
		const length = Math.sqrt(
			Math.pow(end[0] - start[0], 2) + Math.pow(end[1] - start[1], 2)
		);
		totalLength += length;
		segments.push({ start, end, length, cumLength: totalLength });
	}

	// Place arrows at evenly spaced intervals
	for (let i = 1; i <= numArrows; i++) {
		const targetDist = (totalLength * i) / (numArrows + 1);

		// Find the segment containing this distance
		const segment = segments.find((s) => s.cumLength >= targetDist);
		if (!segment) continue;

		// Calculate position along segment
		const prevCumLength = segment.cumLength - segment.length;
		const segmentProgress = (targetDist - prevCumLength) / segment.length;

		const lat =
			segment.start[0] +
			(segment.end[0] - segment.start[0]) * segmentProgress;
		const lng =
			segment.start[1] +
			(segment.end[1] - segment.start[1]) * segmentProgress;

		// Calculate angle in degrees
		// For map coordinates: [lat, lng] = [y, x]
		// atan2(dy, dx) where dy = lat difference, dx = lng difference
		// But on a map, "up" is north (increasing lat), "right" is east (increasing lng)
		// So we use atan2(lng_diff, lat_diff) to get bearing from north
		const angle =
			Math.atan2(
				segment.end[1] - segment.start[1], // lng difference (x)
				segment.end[0] - segment.start[0] // lat difference (y)
			) *
			(180 / Math.PI);

		arrows.push({ position: [lat, lng], angle });
	}

	return arrows;
}

// Component to handle map background clicks
const MapClickHandler: React.FC<{ onMapClick: () => void }> = ({
	onMapClick,
}) => {
	useMapEvents({
		click: (e) => {
			// Only trigger if clicking on the map itself (not markers/polylines)
			const target = e.originalEvent.target as HTMLElement;
			if (
				target &&
				target.classList &&
				target.classList.contains("leaflet-container")
			) {
				onMapClick();
			}
		},
	});
	return null;
};

// Arrow marker component using SVG
const ArrowMarker: React.FC<{
	position: LatLngTuple;
	angle: number;
	color: string;
}> = ({ position, angle, color }) => {
	// The SVG arrow points UP (north) by default
	// angle is calculated as bearing from north, clockwise
	// So we rotate directly by the angle
	return (
		<Marker
			position={position}
			icon={
				new Icon({
					iconUrl: `data:image/svg+xml;base64,${btoa(`
						<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
							<polygon 
								points="12,2 20,22 12,17 4,22" 
								fill="${color}" 
								stroke="white" 
								stroke-width="1.5"
								transform="rotate(${angle}, 12, 12)"
							/>
						</svg>
					`)}`,
					iconSize: [24, 24],
					iconAnchor: [12, 12],
				})
			}
		/>
	);
};

const RouteMap: React.FC<RouteMapProps> = ({
	routes,
	center = [44.4268, 26.1025], // Bucharest center
	zoom = 12,
	height = "600px",
	showRealRoutes = true,
}) => {
	// State to hold the actual road geometries for each route
	const [roadGeometries, setRoadGeometries] = useState<
		Map<string, LatLngExpression[]>
	>(new Map());
	const [loading, setLoading] = useState(false);
	const [selectedRouteId, setSelectedRouteId] = useState<string | null>(null);
	const [isRouteSelectorOpen, setIsRouteSelectorOpen] = useState(false);

	// Fetch road routes when routes change
	useEffect(() => {
		if (!showRealRoutes || routes.length === 0) {
			return;
		}

		const fetchAllRoutes = async () => {
			setLoading(true);
			const newGeometries = new Map<string, LatLngExpression[]>();

			// Fetch routes sequentially to avoid rate limiting
			for (const route of routes) {
				const waypoints = route.waypoints.map((wp) => ({
					lat: wp.location.lat,
					lng: wp.location.lng,
				}));

				const geometry = await fetchRoadRoute(waypoints);
				newGeometries.set(route.id, geometry);

				// Small delay between requests to avoid rate limiting
				await new Promise((resolve) => setTimeout(resolve, 100));
			}

			setRoadGeometries(newGeometries);
			setLoading(false);
		};

		fetchAllRoutes();
	}, [routes, showRealRoutes]);

	// Don't render map until road routes are loaded (if enabled)
	if (showRealRoutes && loading && roadGeometries.size === 0) {
		return (
			<div
				style={{
					position: "relative",
					height,
					width: "100%",
					display: "flex",
					alignItems: "center",
					justifyContent: "center",
					background: "#f3f4f6",
				}}
			>
				<div
					style={{
						padding: "20px",
						background: "white",
						borderRadius: "8px",
						boxShadow: "0 2px 8px rgba(0,0,0,0.1)",
						textAlign: "center",
					}}
				>
					<div
						style={{
							fontSize: "14px",
							color: "#6b7280",
							marginBottom: "8px",
						}}
					>
						Loading road routes...
					</div>
					<div style={{ fontSize: "12px", color: "#9ca3af" }}>
						Fetching realistic paths from OpenStreetMap
					</div>
				</div>
			</div>
		);
	}

	return (
		<div style={{ position: "relative" }}>
			{loading && roadGeometries.size > 0 && (
				<div
					style={{
						position: "absolute",
						top: 10,
						left: 10,
						zIndex: 1000,
						background: "rgba(255,255,255,0.9)",
						padding: "8px 12px",
						borderRadius: "4px",
						fontSize: "12px",
						boxShadow: "0 2px 4px rgba(0,0,0,0.2)",
					}}
				>
					Updating routes...
				</div>
			)}

			{/* Route selector - collapsible */}
			<div
				style={{
					position: "absolute",
					top: 10,
					right: 10,
					zIndex: 1000,
					background: "rgba(255,255,255,0.95)",
					borderRadius: "8px",
					boxShadow: "0 2px 8px rgba(0,0,0,0.15)",
					maxWidth: "250px",
				}}
			>
				<div
					onClick={() => setIsRouteSelectorOpen(!isRouteSelectorOpen)}
					style={{
						padding: "12px",
						cursor: "pointer",
						display: "flex",
						alignItems: "center",
						justifyContent: "space-between",
						fontWeight: "600",
						fontSize: "14px",
						userSelect: "none",
					}}
				>
					<span>Routes ({routes.length})</span>
					<span
						style={{
							fontSize: "18px",
							transition: "transform 0.2s",
							transform: isRouteSelectorOpen
								? "rotate(180deg)"
								: "rotate(0deg)",
						}}
					>
						▼
					</span>
				</div>
				{isRouteSelectorOpen && (
					<div
						style={{
							padding: "0 12px 12px 12px",
							display: "flex",
							flexDirection: "column",
							gap: "6px",
							maxHeight: "400px",
							overflowY: "auto",
						}}
					>
						<button
							onClick={() => setSelectedRouteId(null)}
							style={{
								padding: "6px 10px",
								border:
									selectedRouteId === null
										? "2px solid #2563eb"
										: "1px solid #d1d5db",
								borderRadius: "6px",
								background:
									selectedRouteId === null
										? "#2563eb"
										: "white",
								color:
									selectedRouteId === null
										? "white"
										: "#374151",
								cursor: "pointer",
								fontSize: "12px",
								fontWeight:
									selectedRouteId === null ? "600" : "400",
								transition: "all 0.2s",
							}}
						>
							Show All Routes
						</button>
						{routes.map((route, index) => {
							const color =
								ROUTE_COLORS[index % ROUTE_COLORS.length];
							const isSelected = selectedRouteId === route.id;
							return (
								<button
									key={route.id}
									onClick={() => setSelectedRouteId(route.id)}
									style={{
										padding: "6px 10px",
										border: isSelected
											? `2px solid ${color}`
											: "1px solid #d1d5db",
										borderRadius: "6px",
										background: isSelected
											? color
											: "white",
										color: isSelected ? "white" : "#374151",
										cursor: "pointer",
										fontSize: "12px",
										display: "flex",
										alignItems: "center",
										gap: "8px",
										fontWeight: isSelected ? "600" : "400",
										transition: "all 0.2s",
									}}
								>
									<div
										style={{
											width: "16px",
											height: "16px",
											borderRadius: "50%",
											background: color,
											border: "2px solid white",
											boxShadow:
												"0 0 0 1px rgba(0,0,0,0.1)",
										}}
									/>
									<span>Route {index + 1}</span>
									<span
										style={{
											marginLeft: "auto",
											fontSize: "11px",
											color: "#6b7280",
										}}
									>
										{route.waypoints.length} stops
									</span>
								</button>
							);
						})}
					</div>
				)}
			</div>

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

				<MapClickHandler onMapClick={() => setSelectedRouteId(null)} />

				{routes.map((route, routeIndex) => {
					const color =
						ROUTE_COLORS[routeIndex % ROUTE_COLORS.length];
					const isSelected = selectedRouteId === route.id;
					const isVisible = selectedRouteId === null || isSelected;

					if (!isVisible) return null;

					// Use road geometry if available, otherwise fall back to straight lines
					const positions: LatLngExpression[] =
						showRealRoutes && roadGeometries.has(route.id)
							? roadGeometries.get(route.id)!
							: route.waypoints.map(
									(wp) =>
										[
											wp.location.lat,
											wp.location.lng,
										] as LatLngExpression
							  );

					// Calculate arrow positions
					const arrows = getArrowPositions(
						positions,
						Math.min(5, Math.floor(positions.length / 10) + 1)
					);

					return (
						<div key={route.id}>
							{/* Draw route polyline */}
							<Polyline
								positions={positions}
								color={color}
								weight={isSelected ? 6 : 4}
								opacity={isSelected ? 1 : 0.7}
								eventHandlers={{
									click: () => setSelectedRouteId(route.id),
								}}
							/>

							{/* Draw directional arrows */}
							{arrows.map((arrow, arrowIndex) => (
								<ArrowMarker
									key={`arrow-${route.id}-${arrowIndex}`}
									position={arrow.position}
									angle={arrow.angle}
									color={color}
								/>
							))}

							{/* Draw numbered waypoint markers */}
							{route.waypoints.map((waypoint, wpIndex) => {
								const isWarehouse =
									waypoint.type === WaypointType.WAREHOUSE;
								const isStart = wpIndex === 0;
								const isEnd =
									wpIndex === route.waypoints.length - 1;
								const isIntermediateWarehouse =
									isWarehouse && !isStart && !isEnd;

								// Check if start and end are at the same location (round trip to home warehouse)
								const firstWaypoint = route.waypoints[0];
								const lastWaypoint =
									route.waypoints[route.waypoints.length - 1];
								const startEndSameLocation =
									firstWaypoint.location.lat ===
										lastWaypoint.location.lat &&
									firstWaypoint.location.lng ===
										lastWaypoint.location.lng;

								// Show split marker only at the START if start/end are same location
								const isSameStartEnd =
									isStart &&
									isWarehouse &&
									startEndSameLocation;

								// Skip rendering the END waypoint if it's the same location as START (already shown as split)
								if (isEnd && startEndSameLocation) {
									return null;
								}

								// Build SVG with evaluated colors
								const startColor = isSelected
									? "#22c55e"
									: "#6b7280";
								const endColor = isSelected
									? "#ef4444"
									: "#6b7280";
								// Draw a circle split vertically: left half green (start), right half red (end)
								const splitMarkerSvg = `
									<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">
										<!-- Left half (start/green) -->
										<path d="M 16 16 L 16 4 A 12 12 0 0 0 16 28 Z" fill="${startColor}" stroke="white" stroke-width="2"/>
										<!-- Right half (end/red) -->
										<path d="M 16 16 L 16 4 A 12 12 0 0 1 16 28 Z" fill="${endColor}" stroke="white" stroke-width="2"/>
										<!-- Center line -->
										<line x1="16" y1="4" x2="16" y2="28" stroke="white" stroke-width="2"/>
									</svg>
								`;

								return (
									<div
										key={`${route.id}-${wpIndex}-${
											isSelected
												? "selected"
												: "unselected"
										}`}
									>
										{/* For home warehouse (start/end same location), always use split marker */}
										{isSameStartEnd ? (
											<Marker
												key={`split-${route.id}-${wpIndex}-${isSelected}`}
												position={[
													waypoint.location.lat,
													waypoint.location.lng,
												]}
												icon={
													new Icon({
														iconUrl: `data:image/svg+xml;base64,${btoa(
															splitMarkerSvg
														)}`,
														iconSize: [32, 32],
														iconAnchor: [16, 16],
													})
												}
												eventHandlers={{
													click: () =>
														setSelectedRouteId(
															route.id
														),
												}}
											>
												<Popup>
													<div
														style={{
															minWidth: "180px",
														}}
													>
														<div
															style={{
																fontSize:
																	"15px",
																fontWeight:
																	"700",
																marginBottom:
																	"8px",
																color: "#7c3aed",
																display: "flex",
																alignItems:
																	"center",
																gap: "6px",
															}}
														>
															START & END (Home
															Warehouse)
														</div>
														<div
															style={{
																fontSize:
																	"13px",
																color: "#4b5563",
																marginBottom:
																	"6px",
																padding:
																	"4px 8px",
																background:
																	"#f3f4f6",
																borderRadius:
																	"4px",
															}}
														>
															Round trip starts
															and ends here
														</div>
														{waypoint.location
															.address && (
															<div
																style={{
																	fontSize:
																		"12px",
																	marginBottom:
																		"6px",
																	color: "#374151",
																}}
															>
																{
																	waypoint
																		.location
																		.address
																}
															</div>
														)}
														<div
															style={{
																fontSize:
																	"11px",
																color: "#9ca3af",
																marginTop:
																	"8px",
																borderTop:
																	"1px solid #e5e7eb",
																paddingTop:
																	"6px",
																fontWeight:
																	"600",
															}}
														>
															Route{" "}
															{routeIndex + 1}
														</div>
													</div>
												</Popup>
											</Marker>
										) : (
											<>
												{/* Regular circle marker for other waypoints */}
												<CircleMarker
													key={`circle-${route.id}-${wpIndex}-${isSelected}`}
													center={[
														waypoint.location.lat,
														waypoint.location.lng,
													]}
													radius={
														isWarehouse
															? 14
															: isStart || isEnd
															? 12
															: 8
													}
													fillColor={
														// When route is selected, show distinct colors
														isSelected
															? isStart && !isEnd
																? "#22c55e" // Green for start only
																: isEnd &&
																  !isStart
																? "#ef4444" // Red for end only
																: isIntermediateWarehouse
																? "#f59e0b" // Orange for intermediate warehouse
																: color // Route color for deliveries
															: // When route is NOT selected, use neutral colors
															isWarehouse
															? "#6b7280" // Gray for all warehouses
															: color // Route color for deliveries
													}
													fillOpacity={
														isSelected ? 0.95 : 0.6
													}
													color="white"
													weight={isWarehouse ? 4 : 3}
													eventHandlers={{
														click: () =>
															setSelectedRouteId(
																route.id
															),
													}}
												>
													<Popup>
														<div
															style={{
																minWidth:
																	"180px",
															}}
														>
															<div
																style={{
																	fontSize:
																		"15px",
																	fontWeight:
																		"700",
																	marginBottom:
																		"8px",
																	color: isStart
																		? "#22c55e"
																		: isEnd
																		? "#ef4444"
																		: isIntermediateWarehouse
																		? "#f59e0b"
																		: color,
																	display:
																		"flex",
																	alignItems:
																		"center",
																	gap: "6px",
																}}
															>
																{isStart && (
																	<>
																		START
																		(Home
																		Warehouse)
																	</>
																)}
																{isEnd &&
																	!isStart && (
																		<>
																			END
																			(Home
																			Warehouse)
																		</>
																	)}
																{isIntermediateWarehouse && (
																	<>
																		Warehouse
																		Pickup #
																		{
																			wpIndex
																		}
																	</>
																)}
																{!isStart &&
																	!isEnd &&
																	!isWarehouse && (
																		<>
																			Delivery
																			Stop
																			#
																			{
																				wpIndex
																			}
																		</>
																	)}
															</div>
															{isIntermediateWarehouse && (
																<div
																	style={{
																		fontSize:
																			"13px",
																		color: "#92400e",
																		marginBottom:
																			"6px",
																		padding:
																			"4px 8px",
																		background:
																			"#fef3c7",
																		borderRadius:
																			"4px",
																		fontWeight:
																			"600",
																	}}
																>
																	Pick up
																	packages
																	from this
																	warehouse
																</div>
															)}
															{waypoint.location
																.address && (
																<div
																	style={{
																		fontSize:
																			"12px",
																		marginBottom:
																			"6px",
																		color: "#374151",
																	}}
																>
																	{
																		waypoint
																			.location
																			.address
																	}
																</div>
															)}
															{waypoint.package_id && (
																<div
																	style={{
																		fontSize:
																			"11px",
																		color: "#6b7280",
																		fontFamily:
																			"monospace",
																		background:
																			"#f9fafb",
																		padding:
																			"3px 6px",
																		borderRadius:
																			"3px",
																		marginBottom:
																			"6px",
																	}}
																>
																	Package:{" "}
																	{waypoint.package_id.substring(
																		0,
																		12
																	)}
																	...
																</div>
															)}
															<div
																style={{
																	fontSize:
																		"11px",
																	color: "#9ca3af",
																	marginTop:
																		"8px",
																	borderTop:
																		"1px solid #e5e7eb",
																	paddingTop:
																		"6px",
																	fontWeight:
																		"600",
																}}
															>
																Route{" "}
																{routeIndex + 1}{" "}
																• Stop{" "}
																{wpIndex + 1}/
																{
																	route
																		.waypoints
																		.length
																}
															</div>
														</div>
													</Popup>
												</CircleMarker>

												{/* Number labels for intermediate stops */}
												{!isStart && !isEnd && (
													<Marker
														position={[
															waypoint.location
																.lat,
															waypoint.location
																.lng,
														]}
														icon={
															new Icon({
																iconUrl: `data:image/svg+xml;base64,${btoa(`
																	<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
																		<text 
																			x="12" 
																			y="16" 
																			text-anchor="middle" 
																			font-size="13" 
																			font-weight="bold" 
																			fill="white"
																			stroke="rgba(0,0,0,0.3)"
																			stroke-width="0.5"
																		>
																			${wpIndex}
																		</text>
																	</svg>
																`)}`,
																iconSize: [
																	24, 24,
																],
																iconAnchor: [
																	12, 12,
																],
															})
														}
														eventHandlers={{
															click: () =>
																setSelectedRouteId(
																	route.id
																),
														}}
													/>
												)}
											</>
										)}

										{/* Warehouse icon */}
										{isWarehouse && (
											<Marker
												position={[
													waypoint.location.lat,
													waypoint.location.lng,
												]}
												icon={
													new Icon({
														iconUrl: `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(`
															<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 28 28">
																<rect x="6" y="10" width="16" height="12" fill="#3b82f6" stroke="white" stroke-width="2"/>
																<polygon points="14,4 24,10 4,10" fill="#3b82f6" stroke="white" stroke-width="2"/>
																<rect x="10" y="14" width="3" height="4" fill="white"/>
																<rect x="15" y="14" width="3" height="4" fill="white"/>
																<rect x="10" y="19" width="3" height="3" fill="white"/>
																<rect x="15" y="19" width="3" height="3" fill="white"/>
															</svg>
														`)}`,
														iconSize: [28, 28],
														iconAnchor: [14, 14],
													})
												}
												eventHandlers={{
													click: () =>
														setSelectedRouteId(
															route.id
														),
												}}
											/>
										)}
									</div>
								);
							})}
						</div>
					);
				})}
			</MapContainer>

			{/* Legend */}
			<div
				style={{
					position: "absolute",
					bottom: 10,
					left: 10,
					zIndex: 1000,
					background: "rgba(255,255,255,0.98)",
					padding: "12px",
					borderRadius: "8px",
					fontSize: "12px",
					boxShadow: "0 2px 8px rgba(0,0,0,0.15)",
					border: "1px solid #e5e7eb",
				}}
			>
				<div
					style={{
						fontWeight: "700",
						marginBottom: 8,
						fontSize: "13px",
						color: "#1f2937",
					}}
				>
					Legend
				</div>
				<div
					style={{
						fontSize: "11px",
						color: "#6b7280",
						marginBottom: 8,
						fontStyle: "italic",
					}}
				>
					Click a route to see details
				</div>
				<div
					style={{
						display: "flex",
						alignItems: "center",
						gap: 8,
						marginBottom: 6,
					}}
				>
					<div
						style={{
							width: 14,
							height: 14,
							borderRadius: "50%",
							background: "#6b7280",
							border: "2px solid white",
							boxShadow: "0 0 0 1px rgba(0,0,0,0.1)",
						}}
					/>
					<span style={{ color: "#374151", fontWeight: "500" }}>
						Warehouse (unselected)
					</span>
				</div>
				<div
					style={{
						display: "flex",
						alignItems: "center",
						gap: 8,
						marginBottom: 6,
					}}
				>
					<div
						style={{
							width: 14,
							height: 14,
							borderRadius: "50%",
							background: "#22c55e",
							border: "2px solid white",
							boxShadow: "0 0 0 1px rgba(0,0,0,0.1)",
						}}
					/>
					<span style={{ color: "#374151", fontWeight: "500" }}>
						Start (when selected)
					</span>
				</div>
				<div
					style={{
						display: "flex",
						alignItems: "center",
						gap: 8,
						marginBottom: 6,
					}}
				>
					<div
						style={{
							width: 14,
							height: 14,
							borderRadius: "50%",
							background: "#f59e0b",
							border: "2px solid white",
							boxShadow: "0 0 0 1px rgba(0,0,0,0.1)",
						}}
					/>
					<span style={{ color: "#374151", fontWeight: "500" }}>
						Warehouse Pickup
					</span>
				</div>
				<div
					style={{
						display: "flex",
						alignItems: "center",
						gap: 8,
						marginBottom: 6,
					}}
				>
					<div
						style={{
							width: 14,
							height: 14,
							borderRadius: "50%",
							background: "#ef4444",
							border: "2px solid white",
							boxShadow: "0 0 0 1px rgba(0,0,0,0.1)",
						}}
					/>
					<span style={{ color: "#374151", fontWeight: "500" }}>
						End (when selected)
					</span>
				</div>
				<div
					style={{
						display: "flex",
						alignItems: "center",
						gap: 8,
						marginBottom: 6,
					}}
				>
					<svg width="20" height="20" viewBox="0 0 20 20">
						<path
							d="M 10 2 A 8 8 0 0 1 10 18 Z"
							fill="#22c55e"
							stroke="white"
							strokeWidth="2"
						/>
						<path
							d="M 10 2 A 8 8 0 0 0 10 18 Z"
							fill="#ef4444"
							stroke="white"
							strokeWidth="2"
						/>
					</svg>
					<span style={{ color: "#374151", fontWeight: "500" }}>
						Start & End (same location)
					</span>
				</div>
				<div
					style={{
						display: "flex",
						alignItems: "center",
						gap: 8,
						paddingTop: 6,
						borderTop: "1px solid #e5e7eb",
					}}
				>
					<div
						style={{
							width: 24,
							height: 4,
							background: "#2563eb",
							borderRadius: "2px",
						}}
					/>
					<span style={{ color: "#6b7280", fontSize: "11px" }}>
						Route direction →
					</span>
				</div>
			</div>
		</div>
	);
};

export default RouteMap;
