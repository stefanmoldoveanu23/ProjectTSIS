import { useState } from "react";
import {
	useCouriers,
	usePackages,
	useCourierRoute,
	useUpdatePackage,
} from "../hooks/useApi";
import RouteMap from "../components/RouteMap";
import "./CourierApp.css";

const CourierApp = () => {
	const [selectedCourierId, setSelectedCourierId] = useState<string>("");

	const { data: couriers = [] } = useCouriers();
	const {
		data: route,
		isLoading,
		isError,
		error,
	} = useCourierRoute(selectedCourierId, !!selectedCourierId);
	const { data: allPackages = [] } = usePackages();
	const updatePackageMutation = useUpdatePackage();

	const handleMarkDelivered = async (packageId: string) => {
		try {
			await updatePackageMutation.mutateAsync({
				id: packageId,
				data: { status: "delivered" },
			});
		} catch (err) {
			console.error("Failed to update package:", err);
		}
	};

	const selectedCourier = couriers.find((c) => c.id === selectedCourierId);
	const packages = route
		? allPackages.filter((pkg) => route.package_ids.includes(pkg.id))
		: [];

	return (
		<div className="courier-app">
			<h1>Courier App</h1>

			{/* Courier Selection */}
			<div className="section selection-section">
				<h2>Select Courier</h2>
				<select
					value={selectedCourierId}
					onChange={(e) => setSelectedCourierId(e.target.value)}
					className="courier-select"
				>
					<option value="">Choose a courier...</option>
					{couriers.map((courier) => (
						<option key={courier.id} value={courier.id}>
							{courier.name} - {courier.status}
						</option>
					))}
				</select>
			</div>

			{isError && (
				<div className="error">
					{error instanceof Error && error.message.includes("404")
						? "No route assigned to this courier. Either optimization hasn't been run yet, or this courier wasn't assigned any packages."
						: "Failed to load route"}
				</div>
			)}

			{isLoading && <div className="loading">Loading route...</div>}

			{/* Courier Info */}
			{selectedCourier && (
				<div className="section courier-info-section">
					<h2>Courier Information</h2>
					<div className="info-grid">
						<div className="info-item">
							<span className="info-label">Name:</span>
							<span className="info-value">
								{selectedCourier.name}
							</span>
						</div>
						<div className="info-item">
							<span className="info-label">Max Capacity:</span>
							<span className="info-value">
								{selectedCourier.max_capacity} kg
							</span>
						</div>
						<div className="info-item">
							<span className="info-label">Status:</span>
							<span
								className={`status-badge ${selectedCourier.status}`}
							>
								{selectedCourier.status}
							</span>
						</div>
						<div className="info-item">
							<span className="info-label">Cross-Warehouse:</span>
							<span className="info-value">
								{selectedCourier.cross_warehouse_enabled
									? "Yes"
									: "No"}
							</span>
						</div>
					</div>
				</div>
			)}

			{/* Route Details */}
			{route && (
				<>
					<div className="section route-details-section">
						<h2>Route Details</h2>
						<div className="route-stats">
							<div className="stat-card">
								<div className="stat-value">
									{route.package_ids.length}
								</div>
								<div className="stat-label">Total Packages</div>
							</div>
							<div className="stat-card">
								<div className="stat-value">
									{route.total_distance.toFixed(2)} km
								</div>
								<div className="stat-label">Total Distance</div>
							</div>
							<div className="stat-card">
								<div className="stat-value">
									{Math.round(route.estimated_time)} min
								</div>
								<div className="stat-label">Estimated Time</div>
							</div>
							<div className="stat-card">
								<div className="stat-value">
									{route.waypoints.length - 1}
								</div>
								<div className="stat-label">Delivery Stops</div>
							</div>
						</div>
					</div>

					{/* Map */}
					<div className="section map-section">
						<h2>Route Map</h2>
						<RouteMap routes={[route]} height="500px" />
					</div>

					{/* Package List */}
					<div className="section packages-section">
						<h2>Packages to Deliver</h2>
						<div className="packages-list">
							{packages.map((pkg, index) => (
								<div key={pkg.id} className="package-card">
									<div className="package-header">
										<span className="package-number">
											#{index + 1}
										</span>
										<span
											className={`status-badge ${pkg.status}`}
										>
											{pkg.status}
										</span>
									</div>
									<div className="package-details">
										<div className="detail-row">
											<span className="detail-label">
												Package ID:
											</span>
											<span className="detail-value">
												{pkg.id.substring(0, 12)}...
											</span>
										</div>
										<div className="detail-row">
											<span className="detail-label">
												Weight:
											</span>
											<span className="detail-value">
												{pkg.weight} kg
											</span>
										</div>
										<div className="detail-row">
											<span className="detail-label">
												Destination:
											</span>
											<span className="detail-value">
												{pkg.destination.address || (
													<small>
														{pkg.destination.lat.toFixed(
															4
														)}
														,{" "}
														{pkg.destination.lng.toFixed(
															4
														)}
													</small>
												)}
											</span>
										</div>
									</div>
									{pkg.status !== "delivered" && (
										<button
											onClick={() =>
												handleMarkDelivered(pkg.id)
											}
											className="deliver-button"
											disabled={
												updatePackageMutation.isPending
											}
										>
											Mark as Delivered
										</button>
									)}
								</div>
							))}
						</div>
					</div>
				</>
			)}
		</div>
	);
};

export default CourierApp;
