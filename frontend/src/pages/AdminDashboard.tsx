import { useState, useEffect } from "react";
import {
	useWarehouses,
	usePackages,
	useCouriers,
	useOptimize,
} from "../hooks/useApi";
import type { OptimizationResult, Route } from "../types";
import RouteMap from "../components/RouteMap";
import "./AdminDashboard.css";

const AdminDashboard = () => {
	const { data: warehouses = [], isLoading: warehousesLoading } =
		useWarehouses();
	const {
		data: packages = [],
		isLoading: packagesLoading,
		refetch: refetchPackages,
	} = usePackages();
	const { data: couriers = [], isLoading: couriersLoading } = useCouriers();
	const optimizeMutation = useOptimize();

	const [optimizationResult, setOptimizationResult] =
		useState<OptimizationResult | null>(null);
	const [existingRoutes, setExistingRoutes] = useState<Route[]>([]);

	// Fetch existing routes on mount
	useEffect(() => {
		const fetchExistingRoutes = async () => {
			try {
				// Fetch routes for all couriers
				const routePromises = couriers.map(async (courier) => {
					try {
						const response = await fetch(
							`http://localhost:8000/couriers/${courier.id}/route`
						);
						if (response.ok) {
							return await response.json();
						}
						return null;
					} catch {
						return null;
					}
				});

				const routes = (await Promise.all(routePromises)).filter(
					(route) => route !== null
				) as Route[];
				setExistingRoutes(routes);
			} catch (err) {
				console.error("Failed to fetch existing routes:", err);
			}
		};

		if (couriers.length > 0) {
			fetchExistingRoutes();
		}
	}, [couriers]);

	const handleOptimize = async () => {
		try {
			const result = await optimizeMutation.mutateAsync();
			setOptimizationResult(result);
			setExistingRoutes(result.routes); // Update existing routes
			refetchPackages(); // Reload packages to see updated statuses
		} catch (err) {
			console.error("Optimization failed:", err);
		}
	};

	const isLoading = warehousesLoading || packagesLoading || couriersLoading;

	// Use optimization result routes if available, otherwise use existing routes
	const displayRoutes = optimizationResult?.routes || existingRoutes;

	if (isLoading) {
		return (
			<div className="admin-dashboard">
				<div className="loading">Loading data...</div>
			</div>
		);
	}

	return (
		<div className="admin-dashboard">
			<h1>Admin Dashboard</h1>

			{/* Optimization Section */}
			<div className="section optimization-section">
				<h2>Route Optimization</h2>
				<button
					onClick={handleOptimize}
					disabled={optimizeMutation.isPending}
					className="optimize-button"
				>
					{optimizeMutation.isPending
						? "Optimizing..."
						: "Optimize Routes"}
				</button>
				{optimizeMutation.isError && (
					<div className="error">
						{optimizeMutation.error instanceof Error
							? optimizeMutation.error.message
							: "Optimization failed"}
					</div>
				)}
			</div>

			{/* Metrics Section */}
			{optimizationResult && (
				<div className="section metrics-section">
					<h2>Optimization Metrics</h2>
					<div className="metrics-grid">
						<div className="metric-card">
							<div className="metric-value">
								{optimizationResult.metrics.num_packages}
							</div>
							<div className="metric-label">Total Packages</div>
						</div>
						<div className="metric-card">
							<div className="metric-value">
								{optimizationResult.metrics.num_couriers}
							</div>
							<div className="metric-label">
								Couriers Assigned
							</div>
						</div>
						<div className="metric-card">
							<div className="metric-value">
								{optimizationResult.metrics.total_distance.toFixed(
									2
								)}{" "}
								km
							</div>
							<div className="metric-label">Total Distance</div>
						</div>
						<div className="metric-card">
							<div className="metric-value">
								{optimizationResult.metrics.optimization_time.toFixed(
									2
								)}
								s
							</div>
							<div className="metric-label">
								Optimization Time
							</div>
						</div>
					</div>

					<h3>Packages per Courier</h3>
					<div className="courier-packages">
						{Object.entries(
							optimizationResult.metrics.packages_per_courier
						).map(([courierId, count]) => {
							const courier = couriers.find(
								(c) => c.id === courierId
							);
							return (
								<div
									key={courierId}
									className="courier-package-item"
								>
									<strong>
										{courier?.name || courierId}
									</strong>
									: {count} packages
								</div>
							);
						})}
					</div>
				</div>
			)}

			{/* Map Section - Show if routes exist (from optimization or previously saved) */}
			{displayRoutes.length > 0 && (
				<div className="section map-section">
					<h2>Routes Visualization</h2>
					<RouteMap routes={displayRoutes} height="500px" />
				</div>
			)}

			{/* Data Tables */}
			<div className="section tables-section">
				<div className="table-container">
					<h2>Warehouses ({warehouses.length})</h2>
					<table>
						<thead>
							<tr>
								<th>Name</th>
								<th>Address</th>
								<th>Coordinates</th>
							</tr>
						</thead>
						<tbody>
							{warehouses.map((warehouse) => (
								<tr key={warehouse.id}>
									<td>{warehouse.name}</td>
									<td>
										{warehouse.location.address || "N/A"}
									</td>
									<td>
										{warehouse.location.lat.toFixed(4)},{" "}
										{warehouse.location.lng.toFixed(4)}
									</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>

				<div className="table-container">
					<h2>Couriers ({couriers.length})</h2>
					<table>
						<thead>
							<tr>
								<th>Name</th>
								<th>Capacity</th>
								<th>Status</th>
								<th>Cross-Warehouse</th>
							</tr>
						</thead>
						<tbody>
							{couriers.map((courier) => (
								<tr key={courier.id}>
									<td>{courier.name}</td>
									<td>{courier.max_capacity} kg</td>
									<td>
										<span
											className={`status-badge ${courier.status}`}
										>
											{courier.status}
										</span>
									</td>
									<td>
										{courier.cross_warehouse_enabled
											? "✓"
											: "✗"}
									</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>

				<div className="table-container">
					<h2>Packages ({packages.length})</h2>
					<table>
						<thead>
							<tr>
								<th>ID</th>
								<th>Weight</th>
								<th>Status</th>
								<th>Destination</th>
							</tr>
						</thead>
						<tbody>
							{packages.map((pkg) => (
								<tr key={pkg.id}>
									<td>{pkg.id.substring(0, 8)}...</td>
									<td>{pkg.weight} kg</td>
									<td>
										<span
											className={`status-badge ${pkg.status}`}
										>
											{pkg.status}
										</span>
									</td>
									<td>{pkg.destination.address || "N/A"}</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
			</div>
		</div>
	);
};

export default AdminDashboard;
