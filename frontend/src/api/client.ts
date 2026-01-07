import axios from "axios";
import type {
	Warehouse,
	Package,
	Courier,
	Route,
	OptimizationResult,
	ComparisonResult,
	WarehouseCreate,
	PackageCreate,
	CourierCreate,
} from "../types";

const API_BASE_URL = "http://localhost:8000";

const apiClient = axios.create({
	baseURL: API_BASE_URL,
	headers: {
		"Content-Type": "application/json",
	},
});

// Add auth token to all requests
apiClient.interceptors.request.use((config) => {
	const token = localStorage.getItem('auth_token');
	if (token) {
		config.headers.Authorization = `Bearer ${token}`;
	}
	return config;
});

// Handle 403 errors by clearing token and redirecting to login
apiClient.interceptors.response.use(
	(response) => response,
	(error) => {
		if (error.response?.status === 403) {
			// Token is invalid or user doesn't have permission
			localStorage.removeItem('auth_token');
			window.location.href = '/login';
		}
		return Promise.reject(error);
	}
);

// Warehouse API
export const warehouseApi = {
	create: async (data: WarehouseCreate): Promise<Warehouse> => {
		const response = await apiClient.post("/api/warehouses", data);
		return response.data;
	},

	list: async (): Promise<Warehouse[]> => {
		const response = await apiClient.get("/api/warehouses");
		return response.data;
	},

	get: async (id: string): Promise<Warehouse> => {
		const response = await apiClient.get(`/api/warehouses/${id}`);
		return response.data;
	},
};

// Package API
export const packageApi = {
	create: async (data: PackageCreate): Promise<Package> => {
		const response = await apiClient.post("/api/packages", data);
		return response.data;
	},

	list: async (filters?: {
		status?: string;
		warehouse_id?: string;
	}): Promise<Package[]> => {
		const response = await apiClient.get("/api/packages", {
			params: filters,
		});
		return response.data;
	},

	update: async (
		id: string,
		data: { status?: string; assigned_courier_id?: string }
	): Promise<Package> => {
		const response = await apiClient.patch(`/api/packages/${id}`, data);
		return response.data;
	},

	delete: async (id: string): Promise<void> => {
		await apiClient.delete(`/api/packages/${id}`);
	},
};

// Courier API
export const courierApi = {
	create: async (data: CourierCreate): Promise<Courier> => {
		const response = await apiClient.post("/api/couriers", data);
		return response.data;
	},

	list: async (): Promise<Courier[]> => {
		const response = await apiClient.get("/api/couriers");
		return response.data;
	},

	update: async (
		id: string,
		data: { cross_warehouse_enabled?: boolean; status?: string }
	): Promise<Courier> => {
		const response = await apiClient.patch(`/api/couriers/${id}`, data);
		return response.data;
	},
};

// Optimization API
export const optimizationApi = {
	optimize: async (): Promise<OptimizationResult> => {
		const response = await apiClient.post("/api/optimize");
		return response.data;
	},

	compare: async (): Promise<ComparisonResult> => {
		const response = await apiClient.post("/api/optimize/compare");
		return response.data;
	},

	getRoute: async (courierId: string): Promise<Route> => {
		const response = await apiClient.get(`/api/routes/${courierId}`);
		return response.data;
	},
};

export default apiClient;
