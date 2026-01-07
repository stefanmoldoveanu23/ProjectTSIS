import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { warehouseApi } from '../api/client';
import type { Warehouse } from '../types';
import './LoginPage.css';

export default function RegisterPage() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
    userType: 'manager' as 'manager' | 'courier',
    vehicle_type: 'car',
    max_capacity: 200,
    home_warehouse_id: '',
    cross_warehouse_enabled: false,
  });
  const [warehouses, setWarehouses] = useState<Warehouse[]>([]);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    // Fetch warehouses for courier registration
    const fetchWarehouses = async () => {
      try {
        const data = await warehouseApi.list();
        setWarehouses(data);
        if (data.length > 0) {
          setFormData(prev => ({ ...prev, home_warehouse_id: data[0].id }));
        }
      } catch (err) {
        console.error('Failed to fetch warehouses:', err);
      }
    };
    fetchWarehouses();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess(false);

    // Validation
    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    if (formData.password.length < 8) {
      setError('Password must be at least 8 characters');
      return;
    }

    if (!/[A-Z]/.test(formData.password)) {
      setError('Password must contain at least one uppercase letter');
      return;
    }

    if (!/[0-9]/.test(formData.password)) {
      setError('Password must contain at least one digit');
      return;
    }

    if (!/[^A-Za-z0-9\s]/.test(formData.password)) {
      setError('Password must contain at least one special character');
      return;
    }

    if (formData.userType === 'courier' && !formData.home_warehouse_id) {
      setError('Please select a home warehouse');
      return;
    }

    setIsLoading(true);

    try {
      await register(formData);
      setSuccess(true);
      setTimeout(() => {
        navigate('/login');
      }, 3000);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h2>Register</h2>
        
        {success && (
          <div className="success-message">
            Registration successful! Please check your email to verify your account.
            Redirecting to login...
          </div>
        )}

        <form onSubmit={handleSubmit}>
          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          {/* User Type Selector */}
          <div className="user-type-selector">
            <button
              type="button"
              className={`user-type-button ${formData.userType === 'manager' ? 'active' : ''}`}
              onClick={() => setFormData({ ...formData, userType: 'manager' })}
            >
              Manager
            </button>
            <button
              type="button"
              className={`user-type-button ${formData.userType === 'courier' ? 'active' : ''}`}
              onClick={() => setFormData({ ...formData, userType: 'courier' })}
            >
              Courier
            </button>
          </div>
          
          <div className="form-group">
            <label htmlFor="name">Name:</label>
            <input
              id="name"
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              required
              placeholder="John Doe"
            />
          </div>

          <div className="form-group">
            <label htmlFor="email">Email:</label>
            <input
              id="email"
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              required
              placeholder="your@email.com"
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password:</label>
            <input
              id="password"
              type="password"
              value={formData.password}
              onChange={(e) => setFormData({ ...formData, password: e.target.value })}
              required
              placeholder="Enter password"
            />
            <small>Min 8 characters, 1 uppercase, 1 digit, 1 special character</small>
          </div>

          <div className="form-group">
            <label htmlFor="confirmPassword">Confirm Password:</label>
            <input
              id="confirmPassword"
              type="password"
              value={formData.confirmPassword}
              onChange={(e) => setFormData({ ...formData, confirmPassword: e.target.value })}
              required
              placeholder="Confirm password"
            />
          </div>

          {/* Courier-specific fields */}
          {formData.userType === 'courier' && (
            <>
              <div className="form-group">
                <label htmlFor="vehicle_type">Vehicle Type:</label>
                <select
                  id="vehicle_type"
                  value={formData.vehicle_type}
                  onChange={(e) => setFormData({ ...formData, vehicle_type: e.target.value })}
                >
                  <option value="motorcycle">Motorcycle</option>
                  <option value="car">Car</option>
                  <option value="van">Van</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="max_capacity">Max Capacity (kg):</label>
                <input
                  id="max_capacity"
                  type="number"
                  value={formData.max_capacity}
                  onChange={(e) => setFormData({ ...formData, max_capacity: Number(e.target.value) })}
                  required
                  min="1"
                />
              </div>

              <div className="form-group">
                <label htmlFor="home_warehouse_id">Home Warehouse:</label>
                <select
                  id="home_warehouse_id"
                  value={formData.home_warehouse_id}
                  onChange={(e) => setFormData({ ...formData, home_warehouse_id: e.target.value })}
                  required
                >
                  <option value="">Select warehouse...</option>
                  {warehouses.map(warehouse => (
                    <option key={warehouse.id} value={warehouse.id}>
                      {warehouse.name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <input
                    type="checkbox"
                    checked={formData.cross_warehouse_enabled}
                    onChange={(e) => setFormData({ ...formData, cross_warehouse_enabled: e.target.checked })}
                    style={{ width: 'auto' }}
                  />
                  Enable cross-warehouse deliveries
                </label>
              </div>
            </>
          )}

          <button
            type="submit"
            disabled={isLoading}
            className="auth-button"
          >
            {isLoading ? 'Registering...' : 'Register'}
          </button>
        </form>

        <p className="auth-footer">
          Already have an account? <Link to="/login">Login</Link>
        </p>
      </div>
    </div>
  );
}

