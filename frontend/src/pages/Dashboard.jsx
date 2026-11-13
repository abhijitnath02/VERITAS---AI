import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

function Dashboard() {
  const [analyses, setAnalyses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    const fetchHistory = async () => {
      try {
        const res = await fetch(
          "http://127.0.0.1:8000/api/history/"
        );

        if (!res.ok) {
          throw new Error(`Server error: ${res.status}`);
        }

        const data = await res.json();

        if (!cancelled) {
          setAnalyses(data.analyses || []);
          setError("");
          setLoading(false);
        }
      } catch (err) {
        console.error(err);

        if (!cancelled) {
          setError(
            "Unable to load dashboard data. Make sure the VeritasAI backend is running."
          );
          setLoading(false);
        }
      }
    };

    fetchHistory();

    return () => {
      cancelled = true;
    };
  }, []);

  /* =====================================================
     STATISTICS
     ===================================================== */

  const totalAnalyses = analyses.length;

  const supported = analyses.filter(
    (item) => item.overall_status === "SUPPORTED"
  ).length;

  const contradicted = analyses.filter(
    (item) => item.overall_status === "CONTRADICTED"
  ).length;

  const partiallySupported = analyses.filter(
    (item) => item.overall_status === "PARTIALLY_SUPPORTED"
  ).length;

  const insufficient = analyses.filter(
    (item) => item.overall_status === "INSUFFICIENT_EVIDENCE"
  ).length;

  const totalClaims = analyses.reduce(
    (total, item) => total + (item.claim_count || 0),
    0
  );

  /* =====================================================
     STATUS CLASS
     ===================================================== */

  const getStatusClass = (status) => {
    switch (status) {
      case "SUPPORTED":
        return "supported";

      case "CONTRADICTED":
        return "contradicted";

      case "PARTIALLY_SUPPORTED":
        return "partially";

      case "INSUFFICIENT_EVIDENCE":
        return "insufficient";

      default:
        return "insufficient";
    }
  };

  /* =====================================================
     DATE FORMAT
     ===================================================== */

  const formatDate = (date) => {
    if (!date) return "Unknown date";

    const parsedDate = new Date(date);

    if (Number.isNaN(parsedDate.getTime())) {
      return "Unknown date";
    }

    return parsedDate.toLocaleString("en-IN", {
      dateStyle: "medium",
      timeStyle: "short",
    });
  };

  /* =====================================================
     RESPONSE PREVIEW
     ===================================================== */

  const getPreview = (text) => {
    if (!text) {
      return "No response available.";
    }

    if (text.length <= 150) {
      return text;
    }

    return text.substring(0, 150) + "...";
  };

  /* =====================================================
     LOADING
     ===================================================== */

  if (loading) {
    return (
      <main className="main">
        <div className="history-message">
          Loading VeritasAI dashboard...
        </div>
      </main>
    );
  }

  /* =====================================================
     ERROR
     ===================================================== */

  if (error) {
    return (
      <main className="main">
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      </main>
    );
  }

  /* =====================================================
     DASHBOARD
     ===================================================== */

  return (
    <main className="main">

      {/* =================================================
          HERO
          ================================================= */}

      <section className="hero-section">

        <div className="hero-badge">
          VERITASAI DASHBOARD
        </div>

        <h2>
          Verification
          <span> overview.</span>
        </h2>

        <p>
          Monitor AI response verification activity and review
          evidence-based analysis statistics.
        </p>

      </section>


      {/* =================================================
          STATISTICS
          ================================================= */}

      <section className="dashboard-stats">

        {/* TOTAL ANALYSES */}

        <div className="dashboard-stat-card">

          <span className="summary-label">
            TOTAL ANALYSES
          </span>

          <strong>
            {totalAnalyses}
          </strong>

          <p>
            AI responses analyzed
          </p>

        </div>


        {/* SUPPORTED */}

        <div className="dashboard-stat-card">

          <span className="summary-label">
            SUPPORTED
          </span>

          <strong className="dashboard-supported">
            {supported}
          </strong>

          <p>
            Responses supported by evidence
          </p>

        </div>


        {/* CONTRADICTED */}

        <div className="dashboard-stat-card">

          <span className="summary-label">
            CONTRADICTED
          </span>

          <strong className="dashboard-contradicted">
            {contradicted}
          </strong>

          <p>
            Responses containing contradictions
          </p>

        </div>


        {/* PARTIALLY SUPPORTED */}

        <div className="dashboard-stat-card">

          <span className="summary-label">
            PARTIALLY SUPPORTED
          </span>

          <strong className="dashboard-partially">
            {partiallySupported}
          </strong>

          <p>
            Analyses with mixed verification results
          </p>

        </div>


        {/* INSUFFICIENT EVIDENCE */}

        <div className="dashboard-stat-card">

          <span className="summary-label">
            INSUFFICIENT EVIDENCE
          </span>

          <strong className="dashboard-insufficient">
            {insufficient}
          </strong>

          <p>
            Analyses requiring more evidence
          </p>

        </div>

      </section>


      {/* =================================================
          CLAIM STATISTICS
          ================================================= */}

      <section className="dashboard-overview">

        <div className="dashboard-overview-card">

          <span className="summary-label">
            TOTAL CLAIMS VERIFIED
          </span>

          <strong>
            {totalClaims}
          </strong>

          <p>
            Factual claims processed across all analyses.
          </p>

        </div>


        <div className="dashboard-overview-card">

          <span className="summary-label">
            LATEST ANALYSIS
          </span>

          <strong>
            {analyses.length > 0
              ? formatDate(analyses[0].created_at)
              : "No analyses"}
          </strong>

          <p>
            Most recent verification activity.
          </p>

        </div>

      </section>


      {/* =================================================
          RECENT ACTIVITY
          ================================================= */}

      <section className="dashboard-activity">

        <div className="dashboard-section-header">

          <div>

            <div className="hero-badge">
              RECENT ACTIVITY
            </div>

            <h2>
              Recent
              <span> analyses.</span>
            </h2>

          </div>

          <Link
            to="/history"
            className="history-view-button"
          >
            View Full History →
          </Link>

        </div>


        {analyses.length === 0 ? (

          <div className="history-message">

            <strong>
              No analyses yet.
            </strong>

            <p>
              Start your first fact check to populate the dashboard.
            </p>

            <Link
              to="/"
              className="history-action-button"
            >
              Start Fact Checking →
            </Link>

          </div>

        ) : (

          <div className="dashboard-analysis-list">

            {analyses.slice(0, 5).map((analysis, index) => (

              <article
                className="dashboard-analysis-card"
                key={analysis.analysis_id}
              >

                {/* ANALYSIS NUMBER + DATE */}

                <div className="dashboard-analysis-number">

                  <span className="claim-number">
                    ANALYSIS {analyses.length - index}
                  </span>

                  <span className="history-date">
                    {formatDate(analysis.created_at)}
                  </span>

                </div>


                {/* ANALYSIS CONTENT */}

                <div className="dashboard-analysis-content">

                  <h3>
                    {getPreview(analysis.response)}
                  </h3>

                  <div className="dashboard-analysis-meta">

                    <span>
                      {analysis.claim_count || 0}{" "}
                      {(analysis.claim_count || 0) === 1
                        ? "claim"
                        : "claims"}
                    </span>

                    <span>
                      {analysis.status || "Completed"}
                    </span>

                  </div>

                </div>


                {/* VERDICT */}

                <div className="dashboard-analysis-right">

                  <span
                    className={`verdict ${getStatusClass(
                      analysis.overall_status
                    )}`}
                  >
                    {analysis.overall_status}
                  </span>

                  <Link
                    to={`/history/${analysis.analysis_id}`}
                    className="dashboard-view-link"
                  >
                    View →
                  </Link>

                </div>

              </article>

            ))}

          </div>

        )}

      </section>


      {/* =================================================
          QUICK ACTIONS
          ================================================= */}

      <section className="dashboard-actions">

        <Link
          to="/"
          className="dashboard-action-card"
        >

          <span className="dashboard-action-icon">
            +
          </span>

          <div>

            <h3>
              New Fact Check
            </h3>

            <p>
              Verify a new AI-generated response.
            </p>

          </div>

          <span className="dashboard-action-arrow">
            →
          </span>

        </Link>


        <Link
          to="/history"
          className="dashboard-action-card"
        >

          <span className="dashboard-action-icon">
            ≡
          </span>

          <div>

            <h3>
              Analysis History
            </h3>

            <p>
              Review all previous verification results.
            </p>

          </div>

          <span className="dashboard-action-arrow">
            →
          </span>

        </Link>

      </section>

    </main>
  );
}

export default Dashboard;
