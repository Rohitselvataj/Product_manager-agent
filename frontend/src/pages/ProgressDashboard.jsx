import { useParams } from "react-router-dom";
import { useEffect, useState } from "react";
import axios from "axios";
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend } from "recharts";

export default function ProgressDashboard() {
  const { roadmapId } = useParams();
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

useEffect(() => {
  if (!roadmapId) return;

  setLoading(true);
  axios.get(<Link to={`/progress-dashboard/${roadmapId}`}>View Progress</Link>)
    .then(res => {
      setReports(res.data);
      setLoading(false);
    })
    .catch(err => {
      console.error(err);
      setError(err.message);
      setLoading(false);
    });
}, [roadmapId]);


  if (loading) {
    return <div>Loading...</div>;
  }

  if (error) {
    return <div>Error: {error}</div>;
  }

  return (
    <div>
      <h1>Progress Dashboard for {roadmapId}</h1>
      {reports.length > 0 ? (
        <BarChart width={600} height={300} data={reports}>
          <XAxis dataKey="sprint_name" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="completed_tasks" fill="#82ca9d" />
          <Bar dataKey="pending_tasks" fill="#8884d8" />
        </BarChart>
      ) : (
        <div>No data available</div>
      )}
    </div>
  );
}
