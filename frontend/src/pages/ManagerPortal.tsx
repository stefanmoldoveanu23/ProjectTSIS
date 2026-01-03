import { useState } from "react";
import {
	useWarehouses,
	usePackages,
	useCreatePackage,
	useDeletePackage,
} from "../hooks/useApi";
import type { PackageCreate } from "../types";
import "./ManagerPortal.css";

const ManagerPortal = () => {
	const { data: warehouses = [] } = useWarehouses();
	const [selectedWarehouse, setSelectedWarehouse] = useState<string>("");
	const { data: packages = [] } = usePackages({ status: "pending" });
	const createPackageMutation = useCreatePackage();
	const deletePackageMutation = useDeletePackage();

	const [success, setSuccess] = useState<string | null>(null);

	// Form state
	const [formData, setFormData] = useState({
		warehouse_id: "",
		destination_lat: "",
		destination_lng: "",
		destination_address: "",
		weight: "",
	});

	const handleSubmit = async (e: React.FormEvent) => {
		e.preventDefault();
		setSuccess(null);

		try {
			const packageData: PackageCreate = {
				warehouse_id: formData.warehouse_id,
				destination: {
					lat: parseFloat(formData.destination_lat),
					lng: parseFloat(formData.destination_lng),
					address: formData.destination_address || undefined,
				},
				weight: parseFloat(formData.weight),
			};

			await createPackageMutation.mutateAsync(packageData);
			setSuccess("Package created successfully!");

			// Reset form
			setFormData({
				warehouse_id: "",
				destination_lat: "",
				destination_lng: "",
				destination_address: "",
				weight: "",
			});
		} catch (err) {
			console.error("Failed to create package:", err);
		}
	};

	const handleDelete = async (packageId: string) => {
		if (!confirm("Are you sure you want to delete this package?")) return;

		try {
			await deletePackageMutation.mutateAsync(packageId);
			setSuccess("Package deleted successfully!");
		} catch (err) {
			console.error("Failed to delete package:", err);
		}
	};

	const filteredPackages = selectedWarehouse
		? packages.filter((pkg) => pkg.warehouse_id === selectedWarehouse)
		: packages;

	return (
		<div className="manager-portal">
			<h1>Manager Portal</h1>

			{/* Create Package Form */}
			<div className="section form-section">
				<h2>Create New Package</h2>
				{createPackageMutation.isError && (
					<div className="error">
						{createPackageMutation.error instanceof Error
							? createPackageMutation.error.message
							: "Failed to create package"}
					</div>
				)}
				{success && <div className="success">{success}</div>}

				<form onSubmit={handleSubmit}>
					<div className="form-group">
						<label>Warehouse *</label>
						<select
							value={formData.warehouse_id}
							onChange={(e) =>
								setFormData({
									...formData,
									warehouse_id: e.target.value,
								})
							}
							required
						>
							<option value="">Select warehouse</option>
							{warehouses.map((warehouse) => (
								<option key={warehouse.id} value={warehouse.id}>
									{warehouse.name}
								</option>
							))}
						</select>
					</div>

					<div className="form-row">
						<div className="form-group">
							<label>Destination Latitude *</label>
							<input
								type="number"
								step="any"
								value={formData.destination_lat}
								onChange={(e) =>
									setFormData({
										...formData,
										destination_lat: e.target.value,
									})
								}
								placeholder="44.4268"
								required
							/>
						</div>

						<div className="form-group">
							<label>Destination Longitude *</label>
							<input
								type="number"
								step="any"
								value={formData.destination_lng}
								onChange={(e) =>
									setFormData({
										...formData,
										destination_lng: e.target.value,
									})
								}
								placeholder="26.1025"
								required
							/>
						</div>
					</div>

					<div className="form-group">
						<label>Destination Address</label>
						<input
							type="text"
							value={formData.destination_address}
							onChange={(e) =>
								setFormData({
									...formData,
									destination_address: e.target.value,
								})
							}
							placeholder="Strada Exemplu 123, București"
						/>
					</div>

					<div className="form-group">
						<label>Weight (kg) *</label>
						<input
							type="number"
							step="0.1"
							min="0.1"
							value={formData.weight}
							onChange={(e) =>
								setFormData({
									...formData,
									weight: e.target.value,
								})
							}
							placeholder="2.5"
							required
						/>
					</div>

					<button
						type="submit"
						disabled={createPackageMutation.isPending}
						className="submit-button"
					>
						{createPackageMutation.isPending
							? "Creating..."
							: "Create Package"}
					</button>
				</form>
			</div>

			{/* Pending Packages List */}
			<div className="section packages-section">
				<div className="section-header">
					<h2>Pending Packages ({filteredPackages.length})</h2>
					<div className="filter-group">
						<label>Filter by Warehouse:</label>
						<select
							value={selectedWarehouse}
							onChange={(e) =>
								setSelectedWarehouse(e.target.value)
							}
						>
							<option value="">All Warehouses</option>
							{warehouses.map((warehouse) => (
								<option key={warehouse.id} value={warehouse.id}>
									{warehouse.name}
								</option>
							))}
						</select>
					</div>
				</div>

				<div className="packages-table">
					<table>
						<thead>
							<tr>
								<th>ID</th>
								<th>Warehouse</th>
								<th>Destination</th>
								<th>Weight</th>
								<th>Status</th>
								<th>Actions</th>
							</tr>
						</thead>
						<tbody>
							{filteredPackages.length === 0 ? (
								<tr>
									<td
										colSpan={6}
										style={{ textAlign: "center" }}
									>
										No pending packages
									</td>
								</tr>
							) : (
								filteredPackages.map((pkg) => {
									const warehouse = warehouses.find(
										(w) => w.id === pkg.warehouse_id
									);
									return (
										<tr key={pkg.id}>
											<td>{pkg.id.substring(0, 8)}...</td>
											<td>
												{warehouse?.name || "Unknown"}
											</td>
											<td>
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
											</td>
											<td>{pkg.weight} kg</td>
											<td>
												<span
													className={`status-badge ${pkg.status}`}
												>
													{pkg.status}
												</span>
											</td>
											<td>
												<button
													onClick={() =>
														handleDelete(pkg.id)
													}
													className="delete-button"
													disabled={
														deletePackageMutation.isPending
													}
												>
													Delete
												</button>
											</td>
										</tr>
									);
								})
							)}
						</tbody>
					</table>
				</div>
			</div>
		</div>
	);
};

export default ManagerPortal;
