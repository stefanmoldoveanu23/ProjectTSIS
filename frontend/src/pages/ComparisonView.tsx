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
					Compare the performance of naive (round-robin) assignment
					versus optimized (greedy with capacity constraints)
					assignment algorithms.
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
				{compareMutation.isError && (
					<div className="error">
						{compareMutation.error instanceof Error
							? compareMutation.error.message
							: "Comparison failed"}
					</div>
				)}
			</div>

			{comparisonResult && (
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
												comparisonResult.naive.metrics
													.num_couriers
											}
										</span>
									</div>
									<div className="metric-item">
										<span className="metric-label">
											Packages:
										</span>
										<span className="metric-value">
											{
												comparisonResult.naive.metrics
													.num_packages
											}
										</span>
									</div>
									<div className="metric-item">
										<span className="metric-label">
											Optimization Time:
										</span>
										<span className="metric-value">
											{comparisonResult.naive.metrics.optimization_time.toFixed(
												2
											)}
											s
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
									<div className="metric-item">
										<span className="metric-label">
											Optimization Time:
										</span>
										<span className="metric-value">
											{comparisonResult.optimized.metrics.optimization_time.toFixed(
												2
											)}
											s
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
												comparisonResult.naive.metrics
													.total_distance,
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
												comparisonResult.naive.metrics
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
												{courierId.substring(0, 8)}...
											</span>
											<div className="load-bar-container">
												<div
													className="load-bar"
													style={{
														width: `${
															(count /
																comparisonResult
																	.naive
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
												{courierId.substring(0, 8)}...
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
									routes={comparisonResult.optimized.routes}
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
