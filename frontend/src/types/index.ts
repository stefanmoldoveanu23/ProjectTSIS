export interface Location {
	lat: number;
	lng: number;
	address?: string;
}

export const PackageStatus = {
	PENDING: "pending",
	ASSIGNED: "assigned",
	IN_TRANSIT: "in_transit",
	DELIVERED: "delivered",
} as const;

export type PackageStatus = (typeof PackageStatus)[keyof typeof PackageStatus];

export const CourierStatus = {
	AVAILABLE: "available",
	BUSY: "busy",
} as const;

export type CourierStatus = (typeof CourierStatus)[keyof typeof CourierStatus];

export const VehicleType = {
	MOTORCYCLE: "motorcycle",
	CAR: "car",
	VAN: "van",
} as const;

export type VehicleType = (typeof VehicleType)[keyof typeof VehicleType];

export const WaypointType = {
	WAREHOUSE: "warehouse",
	DELIVERY: "delivery",
} as const;

export type WaypointType = (typeof WaypointType)[keyof typeof WaypointType];

export interface Warehouse {
	id: string;
	name: string;
	location: Location;
	created_at?: string;
}

export interface Package {
	id: string;
	warehouse_id: string;
	destination: Location;
	weight: number;
	status: PackageStatus;
	assigned_courier_id?: string;
	created_at?: string;
}

export interface Courier {
	id: string;
	name: string;
	vehicle_type: VehicleType;
	max_capacity: number;
	current_location?: Location;
	home_warehouse_id: string;
	cross_warehouse_enabled: boolean;
	status: CourierStatus;
	created_at?: string;
}

export interface Waypoint {
	location: Location;
	type: WaypointType;
	package_id?: string;
	warehouse_id?: string;
}

export interface Route {
	id: string;
	courier_id: string;
	package_ids: string[];
	waypoints: Waypoint[];
	total_distance: number;
	estimated_time: number;
	created_at?: string;
}

export interface OptimizationMetrics {
	total_distance: number;
	packages_per_courier: Record<string, number>;
	optimization_time: number;
	num_couriers: number;
	num_packages: number;
}

export interface OptimizationResult {
	routes: Route[];
	metrics: OptimizationMetrics;
	assignment_summary: Record<string, string[]>;
}

export interface ComparisonResult {
	naive: OptimizationResult;
	optimized: OptimizationResult;
}

// Request types
export interface WarehouseCreate {
	name: string;
	location: Location;
}

export interface PackageCreate {
	warehouse_id: string;
	destination: Location;
	weight: number;
}

export interface CourierCreate {
	name: string;
	vehicle_type: VehicleType;
	max_capacity: number;
	home_warehouse_id: string;
	cross_warehouse_enabled: boolean;
}
