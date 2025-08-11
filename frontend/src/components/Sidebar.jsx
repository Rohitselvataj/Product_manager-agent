import React from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, Target } from 'lucide-react';

const Sidebar = () => {
  return (
    <div className="w-64 bg-white h-screen shadow-lg fixed">
      <div className="p-4">
        <h1 className="text-2xl font-bold text-gray-800">My App</h1>
      </div>
      <nav className="mt-6">
        <Link
          to="/dashboard"
          className="flex items-center px-4 py-2 text-gray-700 hover:bg-gray-200"
        >
          <Briefcase className="w-5 h-5 mr-3" />
          Dashboard
        </Link>
        <Link
          to="/roadmap"
          className="flex items-center px-4 py-2 text-gray-700 hover:bg-gray-200"
        >
          <Target className="w-5 h-5 mr-3" />
          Roadmap
        </Link>
      </nav>
    </div>
  );
};

export default Sidebar;
