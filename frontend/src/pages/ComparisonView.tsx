import { useState } from "react";
import { useCompare } from "../hooks/useApi";
import type { ComparisonResult } from "../types";
import RouteMap from "../components/RouteMap";
import "./ComparisonView.css";

const ComparisonView = () => {
	const [comparisonResult, setComparisonResult] =
		useState<ComparisonResult | null>(null);
	const compareMutation = useCompare();

	const handleCompare = async () => {
		try {
			const result = await compareMutation.mutateAsync();
			setComparisonResult(result);
		} catch (err) {
			console.error("Comparison failed:", err);
		}
	};

	const calculateImprovement = (naive: number, optimized: number): string => {
		const improvement = ((naive - optimized) / naive) * 100;
		return improvement.toFixed(1);
	};

	return (
		<div className="comparison-view">
			<h1>Algorithm Comparison</h1>

			<div className="section intro-section">
				<p>
					Compare naive round-robin assignment with optimized routing
					using automated planning. The optimized approach finds
					provably optimal delivery routes while respecting courier
					capacity constraints.
				</p>
				<button
					onClick={handleCompare}
					disabled={compareMutation.isPending}
					className="compare-button"
				>
					{compareMutation.isPending
						? "Running Comparison..."
						: "Run Comparison"}
				</button>
				{compareMutation.isPending && (
					<div
						className="loading-message"
						style={{
							marginTop: "16px",
							padding: "12px",
							background: "#eff6ff",
							border: "1px solid #3b82f6",
							borderRadius: "8px",
							color: "#1e40af",
						}}
					>
						Optimizing routes with OPT-ENHSP... This may take 10-20
						seconds for optimal solutions.
					</div>
				)}
				{compareMutation.isError && (
					<div className="error">
						{compareMutation.error instanceof Error
							? compareMutation.error.message
							: "Comparison failed"}
					</div>
				)}
			</div>

			{comparisonResult &&
				comparisonResult.naive.metrics.num_packages === 0 && (
					<div
						className="section"
						style={{
							padding: "24px",
							background: "#fef3c7",
							border: "1px solid #f59e0b",
							borderRadius: "8px",
							marginTop: "20px",
						}}
					>
						<h3>No Packages Available</h3>
						<p>
							There are no pending packages in the system. Please
							add packages first or run the seed script:
						</p>
						<code
							style={{
								display: "block",
								padding: "8px",
								background: "rgba(0,0,0,0.1)",
								borderRadius: "4px",
								marginTop: "8px",
							}}
						>
							cd backend && python seed_data.py
						</code>
					</div>
				)}

			{comparisonResult &&
				comparisonResult.naive.metrics.num_packages > 0 && (
					<>
						{/* Metrics Comparison */}
						<div className="section metrics-comparison">
							<h2>Performance Metrics</h2>
							<div className="comparison-grid">
								<div className="comparison-column">
									<h3>Naive Assignment</h3>
									<div className="metric-list">
										<div className="metric-item">
											<span className="metric-label">
												Total Distance:
											</span>
											<span className="metric-value">
												{comparisonResult.naive.metrics.total_distance.toFixed(
													2
												)}{" "}
												km
											</span>
										</div>
										<div className="metric-item">
											<span className="metric-label">
												Couriers Used:
											</span>
											<span className="metric-value">
												{
													comparisonResult.naive
														.metrics.num_couriers
												}
											</span>
										</div>
										<div className="metric-item">
											<span className="metric-label">
												Packages:
											</span>
											<span className="metric-value">
												{
													comparisonResult.naive
														.metrics.num_packages
												}
											</span>
										</div>
									</div>
								</div>

								<div className="comparison-column">
									<h3>Optimized Assignment</h3>
									<div className="metric-list">
										<div className="metric-item">
											<span className="metric-label">
												Total Distance:
											</span>
											<span className="metric-value">
												{comparisonResult.optimized.metrics.total_distance.toFixed(
													2
												)}{" "}
												km
											</span>
										</div>
										<div className="metric-item">
											<span className="metric-label">
												Couriers Used:
											</span>
											<span className="metric-value">
												{
													comparisonResult.optimized
														.metrics.num_couriers
												}
											</span>
										</div>
										<div className="metric-item">
											<span className="metric-label">
												Packages:
											</span>
											<span className="metric-value">
												{
													comparisonResult.optimized
														.metrics.num_packages
												}
											</span>
										</div>
									</div>
								</div>

								<div className="comparison-column improvement-column">
									<h3>Improvement</h3>
									<div className="metric-list">
										<div className="metric-item">
											<span className="metric-label">
												Distance Saved:
											</span>
											<span className="metric-value improvement">
												{calculateImprovement(
													comparisonResult.naive
														.metrics.total_distance,
													comparisonResult.optimized
														.metrics.total_distance
												)}
												%
											</span>
										</div>
										<div className="metric-item">
											<span className="metric-label">
												Total Savings:
											</span>
											<span className="metric-value improvement">
												{(
													comparisonResult.naive
														.metrics
														.total_distance -
													comparisonResult.optimized
														.metrics.total_distance
												).toFixed(2)}{" "}
												km
											</span>
										</div>
									</div>
								</div>
							</div>
						</div>

						{/* Load Distribution */}
						<div className="section distribution-section">
							<h2>Load Distribution</h2>
							<div className="distribution-grid">
								<div className="distribution-column">
									<h3>Naive Assignment</h3>
									<div className="load-bars">
										{Object.entries(
											comparisonResult.naive.metrics
												.packages_per_courier
										).map(([courierId, count]) => (
											<div
												key={courierId}
												className="load-bar-item"
											>
												<span className="courier-id">
													{courierId.substring(0, 8)}
													...
												</span>
												<div className="load-bar-container">
													<div
														className="load-bar"
														style={{
															width: `${
																comparisonResult
																	.naive
																	.metrics
																	.num_packages >
																0
																	? (count /
																			comparisonResult
																				.naive
																				.metrics
																				.num_packages) *
																	  100
																	: 0
															}%`,
														}}
													/>
												</div>
												<span className="load-count">
													{count}
												</span>
											</div>
										))}
									</div>
								</div>

								<div className="distribution-column">
									<h3>Optimized Assignment</h3>
									<div className="load-bars">
										{Object.entries(
											comparisonResult.optimized.metrics
												.packages_per_courier
										).map(([courierId, count]) => (
											<div
												key={courierId}
												className="load-bar-item"
											>
												<span className="courier-id">
													{courierId.substring(0, 8)}
													...
												</span>
												<div className="load-bar-container">
													<div
														className="load-bar optimized"
														style={{
															width: `${
																(count /
																	comparisonResult
																		.optimized
																		.metrics
																		.num_packages) *
																100
															}%`,
														}}
													/>
												</div>
												<span className="load-count">
													{count}
												</span>
											</div>
										))}
									</div>
								</div>
							</div>
						</div>

						{/* Maps Comparison */}
						<div className="section maps-comparison">
							<h2>Route Visualization</h2>
							<div className="maps-grid">
								<div className="map-column">
									<h3>Naive Assignment Routes</h3>
									<RouteMap
										routes={comparisonResult.naive.routes}
										height="400px"
									/>
								</div>
								<div className="map-column">
									<h3>Optimized Assignment Routes</h3>
									<RouteMap
										routes={
											comparisonResult.optimized.routes
										}
										height="400px"
									/>
								</div>
							</div>
						</div>
					</>
				)}
		</div>
	);
};

export default ComparisonView;
