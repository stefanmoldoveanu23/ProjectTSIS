import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from 'react-router-dom';
import { useAuth, UserType } from './contexts/AuthContext';
import AdminDashboard from './pages/AdminDashboard';
import ManagerPortal from './pages/ManagerPortal';
import CourierApp from './pages/CourierApp';
import ComparisonView from './pages/ComparisonView';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import ProtectedRoute from './components/ProtectedRoute';
import './App.css';

function Navigation() {
  const { user, logout, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const isAdmin = user?.user_type === UserType.ADMIN;
  const isManager = user?.user_type === UserType.MANAGER;
  const isCourier = user?.user_type === UserType.COURIER;

  return (
    <nav className="navbar">
      <div className="nav-container">
        <h1 className="nav-logo">Delivery Optimizer</h1>
        <ul className="nav-menu">
          {isAuthenticated ? (
            <>
              {isAdmin && (
                <li className="nav-item">
                  <Link to="/" className="nav-link">
                    Admin Dashboard
                  </Link>
                </li>
              )}
              {(isAdmin || isManager) && (
                <li className="nav-item">
                  <Link to="/manager" className="nav-link">
                    Manager Portal
                  </Link>
                </li>
              )}
              {(isAdmin || isCourier) && (
                <li className="nav-item">
                  <Link to="/courier" className="nav-link">
                    Courier App
                  </Link>
                </li>
              )}
              {isAdmin && (
                <li className="nav-item">
                  <Link to="/comparison" className="nav-link">
                    Comparison
                  </Link>
                </li>
              )}
              <li className="nav-item" style={{ marginLeft: 'auto' }}>
                <button
                  onClick={handleLogout}
                  className="nav-link logout-button"
                >
                  Logout ({user?.name})
                </button>
              </li>
            </>
          ) : (
            <>
              <li className="nav-item" style={{ marginLeft: 'auto' }}>
                <Link to="/login" className="nav-link">
                  Login
                </Link>
              </li>
              <li className="nav-item">
                <Link to="/register" className="nav-link">
                  Register
                </Link>
              </li>
            </>
          )}
        </ul>
      </div>
    </nav>
  );
}

function App() {
  return (
    <Router>
      <div className="app">
        <Navigation />

        <main className="main-content">
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route
              path="/"
              element={
                <ProtectedRoute allowedRoles={[UserType.ADMIN]}>
                  <AdminDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin"
              element={
                <ProtectedRoute allowedRoles={[UserType.ADMIN]}>
                  <AdminDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/manager"
              element={
                <ProtectedRoute allowedRoles={[UserType.ADMIN, UserType.MANAGER]}>
                  <ManagerPortal />
                </ProtectedRoute>
              }
            />
            <Route
              path="/courier"
              element={
                <ProtectedRoute allowedRoles={[UserType.ADMIN, UserType.COURIER]}>
                  <CourierApp />
                </ProtectedRoute>
              }
            />
            <Route
              path="/comparison"
              element={
                <ProtectedRoute allowedRoles={[UserType.ADMIN]}>
                  <ComparisonView />
                </ProtectedRoute>
              }
            />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
