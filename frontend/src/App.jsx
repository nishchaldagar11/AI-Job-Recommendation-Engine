
import './App.css'

const stats = [
  {
    label: 'Total Applications',
    value: '12',
    change: '+3 this week',
    icon: '↗',
  },
  {
    label: 'Shortlisted',
    value: '4',
    change: '33.3% of applications',
    icon: '✦',
  },
  {
    label: 'Interviews',
    value: '2',
    change: '16.7% conversion',
    icon: '◎',
  },
  {
    label: 'AI Match Score',
    value: '93%',
    change: 'Based on your resume',
    icon: '✧',
  },
]

const jobs = [
  {
    role: 'Machine Learning Engineer',
    company: 'TechNova Solutions',
    location: 'Bangalore, India',
    match: 96,
    type: 'Full-time',
    color: 'purple',
  },
  {
    role: 'Data Scientist',
    company: 'Analytics Labs',
    location: 'Hyderabad, India',
    match: 92,
    type: 'Full-time',
    color: 'blue',
  },
  {
    role: 'Python Backend Developer',
    company: 'CloudScale Technologies',
    location: 'Remote',
    match: 89,
    type: 'Hybrid',
    color: 'orange',
  },
]

function App() {
  return (
    <div className="app-shell">

      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">✦</div>
          <span>
            Career<span className="brand-highlight">Pilot</span>
          </span>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav className="navigation">
          <a className="nav-item active" href="#dashboard">
            <span>▦</span> Dashboard
          </a>

          <a className="nav-item" href="#recommendations">
            <span>✧</span> AI Recommendations
          </a>

          <a className="nav-item" href="#search">
            <span>⌕</span> Find Jobs
          </a>

          <a className="nav-item" href="#saved">
            <span>♡</span> Saved Jobs
          </a>

          <a className="nav-item" href="#applications">
            <span>▤</span> My Applications
          </a>

          <a className="nav-item" href="#analytics">
            <span>▥</span> Analytics
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="nav-label">ACCOUNT</div>

          <a className="nav-item" href="#profile">
            <span>◉</span> My Profile
          </a>

          <a className="nav-item" href="#settings">
            <span>⚙</span> Settings
          </a>

          <div className="profile-mini">
            <div className="avatar">ND</div>

            <div>
              <strong>Nishchal Dagar</strong>
              <small>Job Seeker</small>
            </div>

            <span className="profile-more">···</span>
          </div>
        </div>
      </aside>

      {/* Main Dashboard */}
      <main className="main-content" id="dashboard">

        {/* Topbar */}
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> Dashboard
          </div>

          <div className="topbar-right">
            <div className="search-box">
              <span>⌕</span>
              <input placeholder="Search anything..." />
            </div>

            <button className="notification" aria-label="Notifications">
              ♧<i />
            </button>

            <div className="avatar">ND</div>
          </div>
        </header>

        {/* Welcome */}
        <section className="welcome-section">
          <div>
            <div className="eyebrow">
              <span className="status-dot" />
              YOUR CAREER COMMAND CENTER
            </div>

            <h1>
              Good afternoon, Nishchal <span>✦</span>
            </h1>

            <p>
              Here's what's happening with your job search today.
            </p>
          </div>

          <button className="primary-button">
            ＋ Upload Resume
          </button>
        </section>

        {/* Statistics */}
        <section className="stats-grid">
          {stats.map((stat) => (
            <article className="stat-card" key={stat.label}>
              <div className="stat-top">
                <span>{stat.label}</span>
                <div className="stat-icon">{stat.icon}</div>
              </div>

              <h2>{stat.value}</h2>

              <div className="stat-change">
                {stat.change}
              </div>
            </article>
          ))}
        </section>

        {/* Main Content */}
        <section className="content-grid">

          {/* Recommendations */}
          <div className="panel recommendations-panel" id="recommendations">
            <div className="panel-heading">
              <div>
                <div className="section-kicker">AI POWERED</div>
                <h3>Recommended for you</h3>
                <p>Opportunities matched to your profile</p>
              </div>

              <a href="#search">View all →</a>
            </div>

            <div className="job-list">
              {jobs.map((job) => (
                <article className="job-card" key={job.role}>
                  <div className={`company-icon ${job.color}`}>
                    {job.company.charAt(0)}
                  </div>

                  <div className="job-info">
                    <h4>{job.role}</h4>

                    <p>
                      {job.company} <span>·</span> {job.location}
                    </p>

                    <div className="job-tags">
                      <span>{job.type}</span>
                      <span>AI matched</span>
                    </div>
                  </div>

                  <div className="match-score">
                    <strong>{job.match}%</strong>
                    <small>Match</small>
                  </div>
                </article>
              ))}
            </div>
          </div>

          {/* Activity */}
          <div className="panel activity-panel" id="applications">
            <div className="panel-heading">
              <div>
                <div className="section-kicker">YOUR PROGRESS</div>
                <h3>Application activity</h3>
                <p>Keep track of your journey</p>
              </div>

              <button className="more-button" aria-label="More options">
                ···
              </button>
            </div>

            <div className="activity-total">
              <strong>12</strong>
              <span>total applications</span>
            </div>

            <div className="activity-bars">
              {[35, 55, 42, 75, 50, 90, 65].map((height, index) => (
                <div className="bar-column" key={index}>
                  <div className="bar-track">
                    <div
                      className={`bar-fill ${index === 5 ? 'highlight' : ''}`}
                      style={{ height: `${height}%` }}
                    />
                  </div>

                  <small>
                    {['M', 'T', 'W', 'T', 'F', 'S', 'S'][index]}
                  </small>
                </div>
              ))}
            </div>

            <div className="activity-legend">
              <span><i /> Applications this week</span>
              <strong>+3</strong>
            </div>
          </div>
        </section>

        {/* Bottom Banner */}
        <section className="panel bottom-panel" id="analytics">
          <div className="bottom-message">
            <div className="bottom-icon">✧</div>

            <div>
              <h3>Your next opportunity is closer.</h3>
              <p>
                Upload your latest resume to get smarter AI-powered job matches.
              </p>
            </div>
          </div>

          <button className="secondary-button">
            Explore recommendations →
          </button>
        </section>

        <footer>
          © 2026 CareerPilot
          <span>Built to move your career forward.</span>
        </footer>

      </main>
    </div>
  )
}

export default App
