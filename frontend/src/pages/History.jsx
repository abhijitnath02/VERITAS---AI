import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

function History() {
  const [analyses, setAnalyses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const res = await fetch(
            "http://127.0.0.1:8000/api/factcheck/history"
        );

        if (!res.ok) {
          throw new Error(`Server error: ${res.status}`);
        }

        const data = await res.json();

        setAnalyses(data.analyses || []);
        setError("");

      } catch (err) {
        console.error(err);

        setError(
          "Unable to load analysis history. Make sure the VeritasAI backend is running."
        );

      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, []);


  /* =====================================================
     STATUS
     ===================================================== */

  const getStatusClass = (status) => {
    if (status === "SUPPORTED") {
        return "supported";
    }

    if (status === "CONTRADICTED") {
        return "contradicted";
    }

    if (status === "PARTIALLY_SUPPORTED") {
        return "partially-supported";
    }

    return "insufficient";
};


  /* =====================================================
     DATE
     ===================================================== */

  const formatDate = (date) => {
    if (!date) {
      return "Unknown date";
    }

    return new Date(date).toLocaleString("en-IN", {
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

    if (text.length <= 220) {
      return text;
    }

    return text.substring(0, 220) + "...";
  };


  return (
    <main className="main">

      {/* =================================================
          HERO
          ================================================= */}

      <section className="hero-section">

        <div className="hero-badge">
          ANALYSIS HISTORY
        </div>

        <h2>
          Your verification
          <span> history.</span>
        </h2>

        <p>
          Review previous AI responses analyzed by VeritasAI
          and inspect their verification status.
        </p>

      </section>


      {/* =================================================
          LOADING
          ================================================= */}

      {loading && (
        <div className="history-message">
          <div className="history-loading-dot"></div>

          Loading analysis history...
        </div>
      )}


      {/* =================================================
          ERROR
          ================================================= */}

      {error && (
        <div className="error-message">

          <strong>Error:</strong>{" "}

          {error}

        </div>
      )}


      {/* =================================================
          EMPTY
          ================================================= */}

      {!loading &&
        !error &&
        analyses.length === 0 && (

          <div className="history-message">

            <strong>
              No analysis history found.
            </strong>

            <p>
              Run your first fact check to create
              an analysis.
            </p>

            <Link
              to="/"
              className="history-action-button"
            >
              Start Fact Checking →
            </Link>

          </div>
        )}


      {/* =================================================
          HISTORY LIST
          ================================================= */}

      {!loading &&
        !error &&
        analyses.length > 0 && (

          <section className="history-list">

            {/* History summary */}

            <div className="history-summary">

              <div>
                <span className="summary-label">
                  TOTAL ANALYSES
                </span>

                <strong>
                  {analyses.length}
                </strong>
              </div>

              <div>
                <span className="summary-label">
                  LATEST STATUS
                </span>

                <strong
                  className={`history-summary-status ${getStatusClass(
                    analyses[0]?.overall_status
                  )}`}
                >
                  {analyses[0]?.overall_status}
                </strong>
              </div>

            </div>


            {/* Cards */}

            {analyses.map((analysis, index) => (

              <article
                className="history-card"
                key={analysis.analysis_id}
              >

                {/* Top */}

                <div className="history-card-top">

                  <div className="history-card-number">

                    <span className="claim-number">
                      ANALYSIS {analyses.length - index}
                    </span>

                    <span className="history-date">
                      {formatDate(
                        analysis.created_at
                      )}
                    </span>

                  </div>


                  <span
                    className={`verdict ${getStatusClass(
                      analysis.overall_status
                    )}`}
                  >
                    {analysis.overall_status}
                  </span>

                </div>


                {/* Response */}

                <h3 className="history-response">
                  {getPreview(
                    analysis.response
                  )}
                </h3>


                {/* Information */}

                <div className="history-card-info">

                  <div className="history-info-item">

                    <span>
                      CLAIMS
                    </span>

                    <strong>
                      {analysis.claim_count}
                    </strong>

                  </div>


                  <div className="history-info-item">

                    <span>
                      STATUS
                    </span>

                    <strong>
                      {analysis.status}
                    </strong>

                  </div>


                  <div className="history-info-item history-id">

                    <span>
                      ANALYSIS ID
                    </span>

                    <strong>
                      {analysis.analysis_id}
                    </strong>

                  </div>

                </div>


                {/* Footer */}

                <div className="history-card-footer">
                    <span>{formatDate(analysis.created_at)}</span>

                    <span className="history-id">
                        ID: {analysis.analysis_id}
                    </span>
                </div>

                <div className="history-card-action">
                    <Link
                        to={`/history/${analysis.analysis_id}`}
                        className="history-view-button"
                    >
                        View Analysis →
                    </Link>
                </div>

              </article>

            ))}

          </section>
        )}

    </main>
  );
}

export default History;