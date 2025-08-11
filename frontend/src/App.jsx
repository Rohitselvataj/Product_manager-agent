import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Login from './pages/Login';
import Signup from './pages/Signup';
import Dashboard from './pages/Dashboard';
import Home from './pages/Home';
import Roadmap from './pages/Roadmap';
import Sidebar from './components/Sidebar';
import ProgressDashboard from './pages/ProgressDashboard';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />

        <Route
          path="/dashboard"
          element={
            <div className="flex">
              <Sidebar />
              <div className="ml-64 flex-1">
                <Dashboard />
              </div>
            </div>
          }
        />

        <Route
          path="/roadmap"
          element={
            <div className="flex">
              <Sidebar />
              <div className="ml-64 flex-1">
                <Roadmap />
              </div>
            </div>
          }
        />

        <Route
          path="/progress-dashboard/:roadmapId"
          element={
            <div className="flex">
              <Sidebar />
              <div className="ml-64 flex-1">
                <ProgressDashboard />
              </div>
            </div>
          }
        />
      </Routes>
    </Router>
  );
}

export default App;
