import React, { useState, useEffect } from "react";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [jobTitle, setJobTitle] = useState("");
  const [allJobs, setAllJobs] = useState([]);
  const [filteredJobs, setFilteredJobs] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);

  const [resumeSkills, setResumeSkills] = useState([]);
  const [missingSkills, setMissingSkills] = useState([]);
  const [score, setScore] = useState(0);
  const [feedback, setFeedback] = useState("");
  const [bestJob, setBestJob] = useState("");
  const [loading, setLoading] = useState(false);

  // Load job titles
  useEffect(() => {
    fetch("http://127.0.0.1:8000/api/job-titles/")
      .then(res => res.json())
      .then(data => setAllJobs(data));
  }, []);

  // Close dropdown when clicking outside
  useEffect(() => {
    const close = () => setShowDropdown(false);
    document.addEventListener("click", close);
    return () => document.removeEventListener("click", close);
  }, []);

  const handleJobChange = (e) => {
    const value = e.target.value;
    setJobTitle(value);

    if (value.length > 0) {
      const filtered = allJobs.filter((job) =>
        job.toLowerCase().includes(value.toLowerCase())
      );
      setFilteredJobs(filtered.slice(0, 8));
      setShowDropdown(true);
    } else {
      setShowDropdown(false);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      alert("Please upload a resume");
      return;
   }

    setLoading(true);

    const formData = new FormData();
    formData.append("file", file);
    formData.append("job_title", jobTitle);

    const response = await fetch("http://127.0.0.1:8000/api/upload/", {
      method: "POST",
      body: formData,
   });

    const data = await response.json();

    setResumeSkills(data.resume_skills || []);
    setMissingSkills(data.missing_skills || []);
    setScore(data.score || 0);
    setFeedback(data.feedback || "");
    setBestJob(data.best_job || "");

    setLoading(false);
 };

  return (
  <div className="app">
    <div className="glass-card">

      <h1 className="title">AI Resume Intelligence</h1>

      <div className="input-group">

        <input
          type="file"
          onChange={(e) => setFile(e.target.files[0])}
        />

        <div
          className="job-input-wrapper"
          onClick={(e) => e.stopPropagation()}
        >
          <input
            type="text"
            placeholder="Search job title..."
            value={jobTitle}
            onChange={handleJobChange}
            onFocus={() => jobTitle && setShowDropdown(true)}
          />

          {showDropdown && filteredJobs.length > 0 && (
            <div className="dropdown">
              {filteredJobs.map((job, index) => (
                <div
                  key={index}
                  className="dropdown-item"
                  onClick={() => {
                    setJobTitle(job);
                    setShowDropdown(false);
                  }}
                >
                  {job}
                </div>
              ))}
            </div>
          )}
        </div>

        <button onClick={handleUpload} disabled={loading}>
          {loading ? "Analyzing..." : "Analyze"}
        </button>
      </div>
      {score > 0 && (
        <p className="score-label">
          {score >= 80
        ? "Excellent Match"
        : score >= 50
        ? "Moderate Match"
        : "Needs Improvement"}
        </p>
      )}
      {loading && <div className="loader"></div>}

      {bestJob && (
        <div className="section">
          <h3>Best Matched Role</h3>
          <p>{bestJob}</p>
        </div>
      )}

      {score > 0 && (
        <div className="score-container">
          <div
            className="circular-progress"
            style={{
              background: `conic-gradient(#4ade80 ${score * 3.6}deg, #ffffff20 0deg)`
            }}
          >
            {score}%
          </div>
        </div>
      )}

      {feedback && (
        <div className="section">
          <h3>AI Feedback</h3>
          <p>This analysis is based on skill similarity matching against real job market data. Improve missing skills to increase hiring probability.</p>
        </div>
      )}

      {resumeSkills.length > 0 && (
        <div className="section">
          <h3>Detected Resume Skills</h3>
          <div className="badge-container">
            {resumeSkills.map((skill, index) => (
              <span key={index} className="badge good">
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}

      {missingSkills.length > 0 && (
        <div className="section">
          <h3>Skills To Improve</h3>
          <div className="badge-container">
            {missingSkills.map((skill, index) => (
              <span key={index} className="badge warning">
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}

    </div>
  </div>
);
}

export default App;      