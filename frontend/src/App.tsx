import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import AdminDashboard from './pages/AdminDashboard';
import ManagerPortal from './pages/ManagerPortal';
import CourierApp from './pages/CourierApp';
import ComparisonView from './pages/ComparisonView';
import './App.css';

function App() {
  return (
    <Router>
      <div className="app">
        <nav className="navbar">
          <div className="nav-container">
            <h1 className="nav-logo">Delivery Optimizer</h1>
            <ul className="nav-menu">
              <li className="nav-item">
                <Link to="/" className="nav-link">
                  Admin
                </Link>
              </li>
              <li className="nav-item">
                <Link to="/manager" className="nav-link">
                  Manager
                </Link>
              </li>
              <li className="nav-item">
                <Link to="/courier" className="nav-link">
                  Courier
                </Link>
              </li>
              <li className="nav-item">
                <Link to="/comparison" className="nav-link">
                  Comparison
                </Link>
              </li>
            </ul>
          </div>
        </nav>

        <main className="main-content">
          <Routes>
            <Route path="/" element={<AdminDashboard />} />
            <Route path="/manager" element={<ManagerPortal />} />
            <Route path="/courier" element={<CourierApp />} />
            <Route path="/comparison" element={<ComparisonView />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
