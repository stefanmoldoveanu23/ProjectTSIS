import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  warehouseApi,
  packageApi,
  courierApi,
  optimizationApi,
} from '../api/client';
import type {
  WarehouseCreate,
  PackageCreate,
  CourierCreate,
} from '../types';

// Query keys
export const queryKeys = {
  warehouses: ['warehouses'] as const,
  packages: (filters?: { status?: string; warehouse_id?: string }) =>
    ['packages', filters] as const,
  couriers: ['couriers'] as const,
  route: (courierId: string) => ['route', courierId] as const,
};

// Warehouse hooks
export const useWarehouses = () => {
  return useQuery({
    queryKey: queryKeys.warehouses,
    queryFn: warehouseApi.list,
  });
};

export const useCreateWarehouse = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: WarehouseCreate) => warehouseApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.warehouses });
    },
  });
};

// Package hooks
export const usePackages = (filters?: { status?: string; warehouse_id?: string }) => {
  return useQuery({
    queryKey: queryKeys.packages(filters),
    queryFn: () => packageApi.list(filters),
  });
};

export const useCreatePackage = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: PackageCreate) => packageApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['packages'] });
    },
  });
};

export const useUpdatePackage = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({
      id,
      data,
    }: {
      id: string;
      data: { status?: string; assigned_courier_id?: string };
    }) => packageApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['packages'] });
    },
  });
};

export const useDeletePackage = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => packageApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['packages'] });
    },
  });
};

// Courier hooks
export const useCouriers = () => {
  return useQuery({
    queryKey: queryKeys.couriers,
    queryFn: courierApi.list,
  });
};

export const useCreateCourier = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: CourierCreate) => courierApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.couriers });
    },
  });
};

export const useUpdateCourier = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({
      id,
      data,
    }: {
      id: string;
      data: { cross_depot_enabled?: boolean; status?: string };
    }) => courierApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.couriers });
    },
  });
};

// Optimization hooks
export const useOptimize = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: optimizationApi.optimize,
    onSuccess: () => {
      // Invalidate packages and routes after optimization
      queryClient.invalidateQueries({ queryKey: ['packages'] });
      queryClient.invalidateQueries({ queryKey: ['route'] });
    },
  });
};

export const useCompare = () => {
  return useMutation({
    mutationFn: optimizationApi.compare,
  });
};

export const useCourierRoute = (courierId: string, enabled: boolean = true) => {
  return useQuery({
    queryKey: queryKeys.route(courierId),
    queryFn: () => optimizationApi.getRoute(courierId),
    enabled: enabled && !!courierId,
  });
};

